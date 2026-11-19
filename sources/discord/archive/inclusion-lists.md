# #inclusion-lists

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2024-02-23

**terencechain** 14:42
First 👋🏻

**sky.cactus** 15:17
<@755590043632140352> What is the "free data availability" that you are referring to in your latest response to Unconditional Inclusion Lists?

**sky.cactus** 15:19
> We want to prevent censoring even if the builder decides to avoid and miss the block, by making the IL remain in place until eventually one builder includes the censored txs.
This is an interesting debate worth having.  There are two options it seems:
1. Let the builder know in advance that they will have to publish a censored transaction.
2. Surprise the builder after they have committed to building (and put up whatever bond) that they need to publish a censored transaction.
For (1), builders can just choose to not participate when they see they would be forced to include a censored transaction.  For (2), builders have to either not censor or be financially penalized.

**sky.cactus** 15:20
(2) has the potential to completely drive censoring builders out of the ecosystem because they'll go broke if they routinely get penalized for censorship.  However, until that happens you may end up with longer runs of censorship while we beat the censorious builders into submission.

**tersec** 15:23
How ... firm, I guess, are these preferences? I want to avoid turning this too much into a legal/political policy question, as that's largely outside the scope of this Discord server and those specifics should be decoupled from a technical design anyway.

But for
> However, until that happens you may end up with longer runs of censorship while we beat the censorious builders into submission.

that's a very specific goal, and if for `${DELIBERATELY_UNSPECIFIED_HERE}` reasons, builders absolutely just will not stop censoring, whether you agree with those reasons or not, and would rather not exist than not censor, is the preferred outcome here to not have those builders even be a choice?

**tersec** 15:24
If builders choose not to participate and refrain from bidding, the EL fallback already exists, no?

**sky.cactus** 15:25
Yes, that is the preferred outcome.  Drive censorious participants out of the Ethereum ecosystem.  There are lots of blockchains out there that are friendly to censorship, Ethereum and Bitcoin are designed specifically to fight censorship.

**tersec** 15:26
Ok

**sky.cactus** 15:26
The question I have is which option (1 or 2) is more likely to drive them away entirely?

**sky.cactus** 15:27
I suspect 2, but I could see an argument that (1) will be just as effective long term because censorious builders will not be able to compete financially with non-censoring builders who get more opportunities to produce blocks.

**tersec** 15:27
(2) seems more complex and finnicky timewise, no?

**tersec** 15:28
it requires more moving parts to function in a baseline way, while (1) is sort of passive-failure-mode-safe

**potuz** 15:28
The IL can have garbage tx, that the proposer includes and at the same time he has a much cheaper tx that gets included in the main body. Then the block has forever a transaction that could not have been executed (say for example because of nonce) and didn't pay gas, but it's there in the nodes forever. That's the free DA issue. I can build a rollup with zero fees over this

**sky.cactus** 15:29
Unfortunately, I have a sneaking suspicion that they will still censor their blocks, but they'll publish the IL with censored transactions or the block with censored transactions.  The whole "block builders must censor but can build on blocks that don't censor" thing is built on nonsensical legal gymnastics in the first place, and adding another backflip in I don't think will phase them.

**sky.cactus** 15:29
Ah, I see it.  Thanks!

**sky.cactus** 15:29
Next-block IL doesn't have that same problem?

**potuz** 15:30
In the above regards I think the current approach is quite solid

**potuz** 15:31
even this block IL wouldn't have any problem <@301186049323958275> what I am pointing out is that to avoid this problem you never commit actual txs to the block, only their summary. So censoring builders won't have any trouble including these since they aren't committing to a transaction they want to censor.

**tersec** 15:31
In general, I'm sympathetic to this feature; I'm mostly concerned about the technical complexity and increased design coupling this creates, so that's my general metric for evaluating different options. Furthermore, haven't checked (and I should/will) the last 2-3 weeks of progress on this, but at least in the last few months some proposals have included kind of "advisory" approaches, which seems like the worst compromise: technical complexity while still relying on some nonexistent social contract to enforce.

**potuz** 15:32
what are you referring to about this "advisory"?

**sky.cactus** 15:32
You convinced me the free DA issue is a problem and now you say that it isn't a problem.  Consider me sufficiently confused.  😅

**tersec** 15:33
non-enforced, at least according to one summary of some options (which included a discussion of spilling into next block, etc) about 3 weeks ago

**tersec** 15:33
that was one distinction/category drawn

**potuz** 15:33
and yes, while I think the design for ILs is quite solid and the things that need to be meassured and finished up are very minor issues, I do believe that the technical difficulty of implementing this and testing it will prove them impossible for this year fork, thus I would advocate for more research in ePBS that includes this.

**potuz** 15:34
Nah, I think there is quite some consensus about enforced lists, If the discussion goes back to non-enforced vs enforced then at the very least we will be up in arms

**tersec** 15:35
> thus I would advocate for more research in ePBS that includes this.

this as well. Much, though not all to be fair, of the complexity is involved with how to make this interact with the Builder API specifically. So part of my hesitance in more full-throatedly supporting prioritizing this in a builder API context is, how much of this could be resolved in a more simple/elegant way by tying it with ePBS

**tersec** 15:35
ok

**potuz** 15:36
The problem of free DA was solved by Vitalik's idea: not sign and commit to transactions, just to their list of addresses. What I pointed in your ethresear.ch post is that you wanted to force the builder to broadcast censored ILs, but that will never happen, cause the IL that gets broadcast with the block is not the full list of txs, just the list of addresses. The txs go in a sidecar signed by the proposer, not the builder.

**sky.cactus** 15:37
The idea being that the transaction bodies are not stored in the network long term, they are transient, just long enough to come to consensus, and then discarded?

**potuz** 15:38
Definitely, ILs are an integral part of any serious ePBS proposal, and in particular these ones are completely compatible as of today, with ePBS. If we are admitting that this goes into next year, then I would advocate for ePBS instead of this

**sky.cactus** 15:38
So any non-included IL transactions aren't required to validate history, instead only required as part of the consensus algorithm for deciding in the moment whether to attest to a slot or not?

**potuz** 15:39
Yes and no, if the proposer so decides, he can broadcast different txs and then they will be discarded. But the main idea is simply that even if the proposer only sends one set of valid txs, they are not committed anywhere, so you cannot rely on their DA, unless they have actually been included and therefore paid gas already. But yes you are right, these txs, those that are invalid or those that aren't included because some other tx got included with the same nonce, will be dropped

**potuz** 15:40
exactly yes: attesters must attest that they saw at least one valid IL

**potuz** 15:40
but they don't say which txs they saw

**sky.cactus** 15:41
What is the penalty for claiming that you never saw the inclusion list?

**mikeneuder** 15:43
the block is not valid in the fork-choice view without an accompanying IL

**mikeneuder** 15:43
so it would be equivalent to voting for an invalid block

**sky.cactus** 15:44
Ah, an IL is required even if empty?

**mikeneuder** 15:46
right

**sky.cactus** 15:51
```
1. The slot n proposer builds an inclusion list published alongside their block.
2. The transactions in the inclusion list are either:
    a) included in the slot n execution payload,
    b) included in the slot n+1 execution payload, or
    c) appended (in order) to the end of the slot n+1 execution payload.
3. The validity of the slot n+1 block depends on the existence and satisfaction of a signed inclusion list summary.
```The IL mentioned in (1) is just the transaction hashes, no transaction preimages published?

**potuz** 15:53
Is a little more involved than this

**potuz** 15:53
For slot n:

**potuz** 15:56
the proposer builds a block and broadcast a sidecar with an IL, the IL contains a list of addresses only and a full list of transactions from those addresses, he signs only the list of addresses. 

Let's forget about the payload of this block for a minute, validity of the consensus part of this block is subject to having seen at least one such sidecar, such that 1) the transactions addresses actually match up the addresses in the signed list, 2) the transactions are currently valid, they can be executed right now at the beginning of the block in slot n, 3) they have enough funds to pay gas even if this block would increase the base fee by the maximum.

**potuz** 15:56
Now for slot n+1

**sky.cactus** 15:56
What do you mean by "addresses" here?  Sender addresses?

**potuz** 15:57
the builder of the payload for slot n+1 has seen such a full IL, both transactions and list of addresses. Therefore we now know that those tx are available. The validity of the execution part of the block in n+1 (the payload) is subject to having included all transactions in the IL that weren't already included in the previous block

**potuz** 15:57
yes

**sky.cactus** 15:58
Why sender addresses rather than transaction hashes?

**potuz** 15:58
because tx hashes commits to a particular tx and you can use that for DA

**potuz** 15:59
we do not want to commit to transactions

**sky.cactus** 15:59
Would the system work just as well if you commit to recipient address?

**sky.cactus** 15:59
Why commit at al if you aren't going to commit to something specific?

**potuz** 16:00
No, sender address is what makes the system work, a tx from a given address that was valid now, may not be valid in n+1 only if there was another from the same address already included in the block n

**potuz** 16:00
Ahh this is an interesting question, there are two approaches

**sky.cactus** 16:01
That feels fragile because we have discussed proposals in the past (and there remain open EIPs) that propose other things that can make a transaction become invalid.  This is further complicated by AA where external changes may cause a transaction to become invalid.

**potuz** 16:01
in the first approach I had for my ePBS PR, there was zero commitment in the beacon block, the proposer is free to send completely disparate list of addresses and txs, and then the builder will include whatever he wants in the next slot as long as it satisfies one of the available ILs

**sky.cactus** 16:01
It feels like we should not *depend* on transactions only being able to become invalid if the signer signs a second transaction.

**potuz** 16:02
I'll repost here something I just wrote on TG cause we are repeating more or less the same things

**potuz** 16:02
So for those that are new in the channel: The reason we commit to one summary is that otherwise the proposer can extract MEV during his own slot and sell an IL to the next builder to include in his own block. 

On the other hand, this makes a problem that when checking IL availability the attester needs to know that it  has a valid IL for the summary committed in the block. 

Conversely, if we didn't commit anything, then the summary and IL would go in a sidecar that can be self-checked, and then the builder can choose whatever summary he wants to include in the next block. This is much easier to verify. It has some market advantages in that the proposer can't sell access to his IL, since no one can actually trust him. But has the problem that the proposer can negotiate off-band with the next builder as described above. 

The attack that I am worried now is that validators have received an IL, kept it, and then when the block arrives it comes with a different summary. This forces validators to start requesting ILs from peers and this may lead to re-requesting the block by not importing it on time with a valid IL

**sky.cactus** 16:02
I will never understand why people like to use Telegram.  🤯

**potuz** 16:02
I am arguing the same on TG Lol

**sky.cactus** 16:06
Hypothetically, could a proposer create two transactions from the same address, one that they know will be censored and one that they know won't be censored, and sell the IL with the uncensored transaction in it to censoring builders, while broadcasting the IL with the censored transaction publicly?

**potuz** 16:07
yes

**terencechain** 16:30
Interesting. What would be the motivation behind this? We assume `cTX` has a higher price than `ucTX`, proposer collects the profit and the builder doesn't get in trouble,  but why would the transaction sender do this

**sky.cactus** 16:31
The proposer can just construct both transactions themselves as a way to essentially run a racket against censorious builders.  This doesn't bother me, I just wanted to make sure I understood.

**terencechain** 16:34
Yes. I think the proposer can use this strategy to mess with the builder. Like point 2 you mentioned above. It also doesnt bother me. I think it's a feature, not a bug

**potuz** 17:27
well, if it still allows this sort of markets then it furthers the point that not committing to the beacon block is probably better

**potuz** 17:27
it has less block-splitting issues and is much easier to pipeline IL availability validation

**potuz** 17:29
<@415109946682769408> can we move <#874767108809031740> to cross-layer as well? Actually there's a few that should be cross-layer

**terencechain** 18:49
Thinking more... I'm more worried about splitting than not committing to the summary. We know what will happen by not committing to the summary, but splitting is a big unknown. Remember, that's what motivated the blob sidecar to include header at the first place


### 2024-02-24

**hsiaowei** 15:06
done. + `polynomial-commitments`


### 2024-02-25

**g11tech** 14:12
the gossiped ILs of the current slot can be discarded as soon as next block is minted  ( i think) i.e. summary is satisfied by the payload, for non proposers, it doesnt even matter because they next block will carry the summary signed by parent and statisfied by the block

**g11tech** 14:15
right, if the summary not committed with the block, then the network needs to separately come in consensus for a valid summary existing for block validity purposes, here attesting on block is also attesting on such a summary

**g11tech** 14:17
yup 💯 a feature, so builder's can no longer determine that if the block will or will not commit to censoring txs although, they can also transmit their summaries on the basis of which they build block and it would be upto the next proposer to see what to include

**g11tech** 14:18
this would either make them claim that they are not liable for the IL or might actually shut shop which is what you <@301186049323958275>  originally envisioned 😆


### 2024-02-26

**.paulharris** 00:26
you'd have to keep gossiped IL around for longer than 1 block for cases like late block reorg (in which case it'd be 2 blocks, not awful) and potentially tracking other chains in case they get votes but it won't be a huge number ...

**.paulharris** 00:33
I know there's a desire to not give free block space, i just wonder if we could do something like store a hash or something that identifies the tx without storing the whole tx with forced inclusion? not sure if that makes life harder...

**potuz** 00:35
You don't need to keep any IL at all except to serve other peers requesting  them. You **only** care that you have already seen a valid one and that's it. Your EL may keep the txs in the mempool cause if you're proposing it will have to honor it. But the CL does not care about the IL after it has validated that it's available

**.paulharris** 00:36
so we're just passing messages and don't care, the EL has to do stuff with the messages...

**.paulharris** 00:37
ugh clearly i've skipped the important bits sorry, will go back to hitting the books after i finish the bug im on

**potuz** 00:37
Correct, you get an IL send it to the EL to validate it, and if it tells you that is good you don't need to remember anything except the fact that you have seen a good one

**g11tech** 07:34
can we also discuss <@360491619402776577> 's proposal here :

my understanding is it has three flaws which have been pointed out but here is my understanding of them

1. JIT availability of txs to builders: 

   - If the getHeader  or newILTxs  call goes out to relays earlier than slot boundary (signed by the proposer of the incoming slot), then builders can pull it from relays and include it in their block if they want. we can also limit the num txs to 16 as well as cumulative gas consumption

2. Builder might actually censor the txs by giving you an invalid payload which the proposer will only figure out when it signs the blindedblock and gives it to builder to reveal its payload : 

  - If the builder causes a missed proposal soon enough they/or relay will be blacklisted by proposers

3. Builders might not build optimal blocks:

  - including the txs towards end of block doesn't constraint builder if the IL order is not forced on builder, which anyway is not the intend of the current task. censoring builders not responding with any bid, might be net postive for the ecosystem?

I also understand that this could be incompatible with the ePBS design but I need to dig through that to make that determination for myself. so am keeping myself open ended about that

**potuz** 10:52
Same slot ILs have been widely studied, seems like we need to have a better way of indexing the literature and a more centralized way of finding them, something akin to mathscinet, that would prevent these episodes I believe

**sky.cactus** 11:18
The problem I have at the moment is that there are a bunch of proposals from different people on the forums, and it is not always clear which one is the current "popular" one, and which are still being advocated for, and which are superseded (in the authors eyes, and/or in the eyes of other readers) by one of the other proposals.

**sky.cactus** 11:19
e.g., if Potuz posts a proposal for X on ethresear.ch, then G11tech posts a proposal for Y on ethresear.ch, it is not clear that Potuz is now an advocate for proposal Y because they are convinced it is better than X.  X still exists with Potuz's name on it and the discussion shows Potuz advocating for X, while Y may not have a single comment by Potuz.

**sky.cactus** 11:20
Multiple this problem by 100 different people advocating/commenting on various proposals and it rapidly becomes impossible to tell what is the "latest thinking by various people and the group as a whole".

**potuz** 11:30
Afaik the current proposal being discussed in ACD is EIP-7547 and the only arguments now are for minor nuances over the design, and not the design itself, that is:
- should the summary be committed to the block or not
- should the proposer be allowed to send different summaries or just different txs for the same summary.
- should the builder decide which summary to include or should the proposer

All these three are the same choice. When this EIP went up for discussion people started offering very different approaches, Marius' for example is based in his not liking that the proposer for N forces inclusion to the proposer of N+1. 

I believe a large part of these problems arise because R&D is carried in closed channels in telegram or in small EF research retreats. This has been always a grudge with Ethereum research: we changed substantially the way withdrawals are handled just a few months before the Capella fork. We complained about sync committee variance just before Altair, etc.

**potuz** 11:34
If the whole IL channel would have been visible here, it wouldn't have deterred discussions since anyway people don't really participate from technical discussions, and it would have been now much easier to point to new proposers of points in the past where those designs were already discussed. This is why I've advocated for an ePBS channel here, hoping to not be the only voice constantly pushing to have that in soon

**g11tech** 12:04
I understand your pain <@755590043632140352> 😆  but now that we have this channel, can someone posts list of links to go through

**g11tech** 12:06
yea design space being so large on this has caused this thrashing ... may be the EIP can address/catalog all competing proposals in its `rationale` part

**g11tech** 12:06
lemme go through the EIP to see if it has answer to the new proposal design's viability (or not)

**potuz** 12:10
I think this post by <@750824368438771842> does a fairly decent job for the higher level design decisions https://ethresear.ch/t/unconditional-inclusion-lists/18500

**g11tech** 12:12
have already been through this, may be need to dig through the followup discussion

**terencechain** 14:36
Some thoughts on builder API with the current design 

- With `submitBlindBlock`, what are the disadvantages of not returning the signed inclusion list to the relayer for verification against the block.summary_root? Is it feasible for a proposer to employ the same unbundling strategy against the builder? For instance, the proposer could provide an incorrect summary root to the builder, wait for the builder to gossip the block, and then unbundle it using the correct summary root. This strategy seems impractical within a 4s but might be acceptable if all clients mandatorily reorg late blocks...
- It is crucial that a client can import more than one IL to prevent the previously mentioned attack. A proposer can create two valid inclusion lists, IL#1 and IL#2, that match the same summary. The proposer broadcasts IL#1 and sends IL#2 along with submitBuildBlock. A consensus node will import IL#1, gossip it, and then import IL#2...
- Considering all of this, would it be more effective to couple the block directly with its inclusion list as a p2p object? (not consensus object). Still thinking...

**terencechain** 14:40
This one is also good to refer to: https://ethresear.ch/t/no-free-lunch-a-new-inclusion-list-design/16389

**g11tech** 17:05
> an incorrect summary root
you mean incorrect or alternate? I guess you mean later as builder might not even reveal or gossip block with an incorrect IL and error, if its alternate IL, then builder will gossip it(the IL submitted to builder) first so most likely thats the IL proposer will pickup and include in block (network will see multiple valid ILs)

**g11tech** 17:07
Also the logic of alternate ILs but same summary committed in block to thwart censorship might not even work as `from` address is likely to be censored

**g11tech** 17:09
summary only helps against DA but not against fooling builder, the only way this works is that builder doesn't see summary till it has revealed the block which means one can't commit to in block

**g11tech** 17:11
if one has to commit to a summary in block, one will need to declare it upfront to the builder, else they will holdout on publishing the block if they don't wanna include a censorring IL

**g11tech** 17:12
its very likely they can be held responsible for adding  a censoring summary even if its the next proposer who has to include the censoring txs

**g11tech** 17:16
the current summary can help in preconfirming some tx, but not revealing it yet to prevent front running or DOS attack for non-censorship purposes (for e.g. mev sniping)


### 2024-02-27

**fradamt** 07:40
I think this is a somewhat unfair complaint in this case. IL research has been public since all the way back in 2021, with most meaningful research outputs being immediately put on ethresearch for discussion. Someone wishing to follow the conversation can almost pick any ethresearch post and find the linked material there. There doesn't need to be a discord channel for people to be informed and/or participate, nor does there need to be (imho) a public history of all discussions, as long as design decisions are sufficiently documented in what is published (which I believe to be the case here)

**fradamt** 07:56
The full IL has to be returned to the relay together with the SignedBlindedBeaconBlock, or at least gossiped in advance. Either way, the relay *has to* have a valid IL before releasing the block, or it just cannot guarantee that releasing the block will lead to it becoming canonical

**sky.cactus** 08:21
What is the argument in favor for keeping the discussion private and just publishing results/updates periodically?  That *feels* strictly worse than just having the discussion in public, but maybe I'm missing something.

**fradamt** 08:25
If we want to preserve the fact that the mev-boost commitment from the proposer can only be reneged through a slashable fault, we should couple IL and beacon block as p2p objects, otherwise this attack is possible:
- proposer correctly returns a valid signed blinded beacon block and a valid matching IL to the relay, which gossips both
- meanwhile, the proposer has separately gossiped a different *invalid* IL. Most validators see that first (since they don't check validity for propagation) and don't accept/forward the valid IL gossiped by the relay. Once their EL fails to validate it, they conclude there's no valid IL and do not vote for the block. 

It does not lead to same-slot unbundling, and it's not an attack that makes much sense for the proposer tbh, but still worse than the status quo, where to do this you actually have to do block equivocation and get slashed

**fradamt** 08:45
I don't find it strictly better to force people to work in a noisy discord channel, particularly at research stages where only a few people are actively involved. Should we be recording and publishing every call with 2 people too? 
As far as ILs specifically, there has never been even a telegram channel for it for the longest time, just sporadic work done mostly by individuals. There has been a telegram channel for the EIP just as of October, which maybe could have been a discord channel since the beginning (even then, Mike has published multiple updates and talked about them on ACD, and we have had a breakout call for it). Other than that, I don't think there is any ground to claim that IL research has been done in secret. People that wish to participate should not be required to read years of message history, but they should be expected to read a few ethresearch posts or other relevant resources that are easily available, and I don't see anything wrong with that

**fradamt** 08:47
Of all the things you can claim about the Ethereum research ecosystem, saying that research is not done in public seems quite the reach tbh

**potuz** 09:01
The relay can easily protect himself from this by listening for ILs even if he has one. If he sees a signed one that is invalid he just doesn't reveal

**fradamt** 09:03
the proposer can time the release of the invalid IL to make it hard for the relay to see it before it releases. It's not much of an attack and not easy but possible

**potuz** 09:07
I don't think that's possible since the relay can immediately gossip the IL and still not assemble the block. If he hasn't seen another IL in say 200ms then he knows his IL is the first one. But yeah adding another delay sucks, but I thought relays already do this for equivocations anyway

**fradamt** 09:12
ah that's a good point. You also wouldn't actually need the extra delay in the good case where the proposer just gossips the IL in advance

**potuz** 09:19
The thing that is worrying me most currently is committing the summary to the block. It seems that the proposer can easily get clients to re-request blocks or ILs over RPC and cause a hard split in the head view (instead of just an LMD one). The main advantage was that the proposer couldn't sell an IL to the next builder, but it seems it can if he wants to enable censoring builders. To me this opens a can of worms cause if we don't commit then there's no argument for not being top of n+1 enforced.

**mariusvanderwijden** 16:35
For anyone wanting to prototype ILs, I implemented two basic functions in geth `engine_setLocalAccounts` and `engine_getLocalTransactions` 
which can be used to construct ILs by the local EL. 

Note: this does not include any logic for validating Inclusion Lists or Proofs etc.
https://github.com/ethereum/go-ethereum/pull/29102

**mariusvanderwijden** 16:40
I am aware that this was proposed way earlier, 
I just think that none of the drawbacks outweigh the benefits (no hard fork necessary, easy to implement, builders can opt-out, censoring builders will loose market-share, no benefit of multiple proposals in a row, no free data availability)

**mariusvanderwijden** 16:52
I just don't see the benefit of EIP-7547 over a simple design since:
- Validators can opt out of the scheme (by not including ILs)
- Block-producers/Relays can opt out of it  (by not bidding on blocks, which will result in the rational choice for validators to not use it)
- Producers that produce multiple blocks in a row can include high-paying or valuable transactions in the IL and low paying transactions for the next producer
- The EIP requires extensive changes to the EL and CL consensus and P2P
- The transactions are "tagged on" which means they do not act to the gas limit, which allows validators that control the list to reap outsized rewards

Essentially from my point of view we're adding a bunch of new mechanisms that might or might not work, since the equillibrium is to just not use the mechanism, but the mechanism itself requires significant changes to both EL and CL

**sky.cactus** 17:01
Block producers/relays can opt-out, but the people they are engaged with aren't the ones who generate the IL so their opting out doesn't apply pressure to those producers who use it.

**sky.cactus** 17:03
If I'm an annoying altruistic anti-censorship solo staker, I can generate an inclusion list and force whoever comes after me has to include censored transactions.  Block producers/relays not bidding on the next guy's block makes me happy and want to validate harder.

**terencechain** 17:16
It's a double-edged sword, an entity running validators and got assigned for slots `n` and `n+2` could also take advantage of this to increase profitability for `n+2` block by filtering builder options of `n+1` and take it for `n+2`. But again, some of us would argue this is a feature, not a bug

**terencechain** 17:29
https://ethresear.ch/t/inclusion-list-eip-7547-end-to-end-workflow/18810

Sorry to change the topic. I posted some diagrams for the currently committed version. Im more leanings towards the non-committed version due to the splitting attack mentioned above. How likely would we see the `n` proposer and `n+1` builder colluding? We are talking about non-client software here. The support is really hard both practically and technically imo

**potuz** 17:33
<@520034910149410861> what's the latest to avoid the need for the previous block in the EL, are you still keeping the list of addresses in the EL state?

**potuz** 17:34
So there's a contract that keeps them, are we keeping only the last block right?

**rjected** 19:14
why does this seem like it would require extensive changes to the EL? I can see the CL/CL p2p side, but the EL side seems simple and isolated to the engine


### 2024-02-28

**potuz** 03:19
The EL requires  a paradigm change (although I'm told it's not a change in fact) in that you need the previous block (in addition to the current state) to validate the current block. Yeah I'm aware you may already need many of them, but nonetheless. In addition it requires two new endpoints: to validate the IL and to give you a new one. I don't think either is hard, testing across 6 different clients and 30b different combinations may be problematic

**rjected** 03:37
Yeah, idk that doesn't seem that complex

**rjected** 03:38
it's one more block

**rjected** 03:39
6 different clients, many combinations is also a difficulty shared across any protocol change, that's why client tests, hive, kurtosis, pyspec, devnets, shadow forks exist

**rjected** 03:41
a good set of test vectors goes a long way if that's the biggest concern


### 2024-02-29

**nc1234** 08:26
Is there anything in https://eips.ethereum.org/EIPS/eip-7547#rationale being actively discussed? I see 3 is being argued via conditional/unconditional IL, anything else?

**fradamt** 14:58
yeah, just keeping the addresses from the last block in a system contract

**paulj** 19:42
bridge is up

**bridge-bot** 19:43
<potuz0> test 2

**terencechain** 19:45
Nice!

**bridge-bot** 19:47
<mikeneuder> gm

**rjected** 20:01
gm


### 2024-03-01

**sky.cactus** 11:43
Do we have evidence that miners were censoring transactions at scale prior to the introduction of Flashbots/MEV Boost?  Part of me wonders if this is one of those situations where if the default tools don't censor, most people won't censor and it is only a problem when someone goes out of their way to build censorship into default/popular/common tooling that we have a problem.

**sky.cactus** 11:44
If we move to ePBS and get rid of Flashbots/MEVBoost, and ePBS and all of the Ethereum clients *don't* censor, will perhaps we see the censorship just stop on its own?

**sky.cactus** 11:45
Maybe the solution to censorship resistance is as simple as making the best tools available not censor by default, and very few people will go out of their way to build and advertise censorious software.

**sky.cactus** 11:45
If so, perhaps we should focus on ePBS first and ILs only if we see censorship continue afterwards?

**potuz** 11:48
I mostly agree with the above, and that's one of the reasons I push for ePBS as a bug fix, not trying to find the ultimate design while leaving the status quo entrench itself for years. However, in regards to censoring, I believe that by moving to a "sane default" we will avoid most of the censoring of txs like those from tornado cash or OFAC listed addresses, we will still need to deal separately with focused censoring like a optimistic rollup operator trying to rug the L2 by censoring the fraud proof mechanism, or a trader trying to do a toxic arbitrage on a ZK rollup delaying by censoring the batch poster

**bridge-bot** 11:51
<fradamt> ePBS does nothing to solve this problem. The auction would work exactly in the same way (re @InclusionList_bot: <sky.cactus> If so, perhaps we should focus on ePBS first and ILs only if we see censorship continue afterwards?)

**sky.cactus** 11:51
Philisophical vs profitable censorship essentially?

**sky.cactus** 11:52
But would it use the same software?

**bridge-bot** 11:53
<fradamt> Blocks would be built by external parties, presumably the same ones, without input from validators. It's PBS, regardless of whether "e" or not.

**sky.cactus** 11:54
The argument here is basically that the core devs should build and publish non-censoring software as part of ePBS launch to keep censorious software from getting written in the first place.

**potuz** 11:54
This is false with regards of what <@301186049323958275>  is mentioning, by not having to bottleneck on the 5 relays and being able to contact "by default" builder's endpoints directly, we remove relay censoring as a default just by moving to ePBS. I understand that ePBS does not remove censoring at all and that you still need CR lists or the such, but Micah is talking about default software, not protocol enforced lack of censorship

**bridge-bot** 11:55
<fradamt> "'censorius software" in this case is just a builder deciding not to include transactions from certain addresses, and we can't prevent that from existing

**potuz** 11:55
yes, but currently a non-censoring builder has no way of entering the market except to deal and trust exactly one relay

**sky.cactus** 11:56
Correct, we wouldn't prevent.  But how many of them will go out of their way to write custom censorship code that they have to maintain vs just using the stuff core devs wrote for free and everyone uses and is easy to get support for?

**potuz** 11:56
And validators have **no way** of choosing them

**bridge-bot** 11:56
<fradamt> Relay censoring is much less of a problem than builder censorship, both currently and in any foreseeable future, given that public good relays can always exist

**potuz** 11:57
More of a reason: currently a validator **cannot** chose to only take non-censoring builders

**potuz** 11:57
ePBS enables this

**bridge-bot** 11:59
<fradamt> A relay can just offer to connect to only some chosen builders. The issue is that then you will lose access to all main builders and people that use mev-boost presumably don't want that. (re @InclusionList_bot: <potuz> [reply]: More of a reason: currently a validator **cannot** chose to only take non-censoring builders)

**bridge-bot** 11:59
<fradamt> How many of who? Builders? (re @InclusionList_bot: <sky.cactus> [reply]: Correct, we wouldn't prevent.  But how many of them will go out of their way to write custom censorship code that they have to maintain vs just using the stuff core devs wrote for free and everyone uses and is easy to get support for?)

**bridge-bot** 12:00
<fradamt> They will keep filtering transactions no matter whether they send their blocks through mev boost or through ePBS, it's completely the same to them

**sky.cactus** 12:02
Do builders largely use software produced by someone else, or do they all have custom stuff?

**potuz** 12:02
If you are a validator today, that wants to propose blocks such that 
1) It does not forfeit MEV extraction
2) It is not built by a publicly censoring builder. 

There is no way of doing this, none even trusting a relay. ePBS allows for this and this is a net positive for censor resistance. Dismissing this point is far fetched

**bridge-bot** 12:03
<fradamt> This would be an argument for not having PBS at all. It is not an argument for having ePBS. (re @InclusionList_bot: <sky.cactus> [reply]: Correct, we wouldn't prevent.  But how many of them will go out of their way to write custom censorship code that they have to maintain vs just using the stuff core devs wrote for free and everyone uses and is easy to get support for?)

**sky.cactus** 12:03
How hard would it be to have the bridge bot correctly bridge replies?

**bridge-bot** 12:04
<fradamt> It's trivial to filter transactions and we certainly didn't build software for them to do so today (re @InclusionList_bot: <sky.cactus> Do builders largely use software produced by someone else, or do they all have custom stuff?)

**potuz** 12:04
lol, yeah this is unreadable, and I keep getting notifications on TG 🙂

**sky.cactus** 12:04
E.g., when fradamt replies to me on Telegram. The bot would notice that, strip my reply text from their message, and then reply to my message on Discord.

**sky.cactus** 12:05
This seems quite possible in theory, but I don't know if the bridge bot is custom, or maintained, or has the feature already or what.

**bridge-bot** 12:07
<fradamt> This kind of choice can be exposed through MEV-boost as well, it's just not the case today. (re @InclusionList_bot: <potuz> [reply]: If you are a validator today, that wants to propose blocks such that 
1) It does not forfeit MEV extraction
2) It is not built by a publicly censoring builder. 

There is no way of doing this, none even trusting a relay. ePBS allows for this and this is a net positive for censor resistance. Dismissing this point is far fetched)

**potuz** 12:08
yes I agree, for most things (except the trust assumption itself or changing the whole mechanism) we can continue patching forever the current MEV-Boost and keep the status quo

**bridge-bot** 12:08
<fradamt> Either way, this is very different from claiming that ePBS prevents censorship through software defaults. The default is and would be just getting whatever block pays most, and that does not prevent censorship

**bridge-bot** 12:09
<fradamt> Sorry but I am on a plane with limited WiFi and telegram barely works, not trying to use discord

**potuz** 12:10
I disagree: the current default is, get me the highest paying block from this list of relays. On ePBS the default will be "get me the highest paying block from this list of builders" and this difference of defaults is substantial

**potuz** 12:11
there are quite a few validators that only register to the non-censoring relay, out of those validators it is safe to assume that will only register to non-censoring builders

**bridge-bot** 12:11
<fradamt> Again, that's just the current default. If that's thought to make a big difference, it can be changed

**potuz** 12:11
it cannot be changed without changes to MEV-Boost itself

**bridge-bot** 12:12
<fradamt> Ultimately here I don't  even care about arguing for ePBS or not, I am just saying that ePBS is not a silver bullet for censorship resistance and we shouldn't just throw away inclusion lists or some other censorship resistance gadgets (re @InclusionList_bot: <potuz> [reply]: yes I agree, for most things (except the trust assumption itself or changing the whole mechanism) we can continue patching forever the current MEV-Boost and keep the status quo)

**bridge-bot** 12:12
<fradamt> (which is how the discussion started)

**potuz** 12:13
Ah with this I completely agree

**sky.cactus** 12:15
Same.  I am merely proposing that *perhaps* we should focus on ePBS first, then see what the situation is like after that and implement ILs if they are still needed.

**potuz** 12:17
ePBS requires ILs

**sky.cactus** 12:17
Oh, hmm... really?

**sky.cactus** 12:17
Why?

**potuz** 12:17
well, depends on the form of ePBS actually

**potuz** 12:17
but I consider ILs more essential than ePBS

**sky.cactus** 12:17
I thought ePBS was just "bring the builder concept into the protocol"?

**potuz** 12:19
yeah, but in systems where the builder needs to be collateralized to pay for the bid, then a validator will either forfeit large blocks and construct locally, or will have to allow someone else to sign their blocks. If all blocks are valuable, you completely leave censor resistance to the builders which is a centralized set. ILs are not bullet proof, but are much more effective in guaranteeing inclusion

**potuz** 12:19
So I wouldn't even think of ePBS without ILs

**sky.cactus** 12:39
How is that situation different from now?

**potuz** 12:39
that you don't need to trust anyone, you can directly access the builder, not the relay

**sky.cactus** 12:40
Ah, you think PBS will attract people to using a third party builder who previously didn't use MEV Boost?

**potuz** 12:43
It may be, it may be that anyway block production becomes impossible on regular hardware, the only point of ePBS is to let builders and proposers transact without any trusted intermediary. This enables proposers to choose their own builder (something they can't today) and enables builders to advertise directly. We are seeing crazy games played by relays in which they lower the bid offered to the validator to pay back the builder... we are enabling these games... but anyway, this has nothing to do with the topic of this channel


### 2024-03-05

**mikeneuder** 21:08
hello! circling back here post-ethDenver. trying to get a pulse check on how the channel feels on the viability of IL inclusion in electra. from the breakout call we had a few weeks ago it feels like the technical details are well understood and that most of what is needed is just a decision on if we are going for it or not. what can i do in the coming weeks to help us come to a decision on that front ? does it make sense to prototype in a client? do we need to finalize the specs first? just trying to fill any gaps!


### 2024-03-06

**nc1234** 06:18
Given many IL designs floating around, I think it will be hard to get everyone to agree on a finalized spec at this point without prototyping any of the designs. On the other hand, we can't just prototype every designs, so narrowing down to several promising ones and prototype them would be cool. Curious what others think

**bridge-bot** 14:02
<fradamt> I wouldn't say there are many IL designs floating around. There is one design that has been fairly stable at a high level for a while, and where I think the main point of contention at this point is whether the IL sidecar should be gossiped separately or with the block. (re @InclusionList_bot: <nc1234> [reply]: Given many IL designs floating around, I think it will be hard to get everyone to agree on a finalized spec at this point without prototyping any of the designs. On the other hand, we can't just prototype every designs, so narrowing down to several promising ones and prototype them would be cool. Curious what others think)

**bridge-bot** 14:04
<fradamt> I would feel comfortable going ahead with that design, with the IL coupled with the block for the time being

**terencechain** 14:05
Have we decided whether to commit the summary in block or not? I think that's another major design decision

**potuz** 14:07
I thought Francesco was referring to this although on a second read he was referring to something else, yeah, I think my current preference would be like the original design without committing the summary to the block and broadcasting a completely independent sidecar.

**terencechain** 14:08
Same. I think I like:
- Not commit
- Order: top of next block
- Network: independent sidecar

**bridge-bot** 14:09
<fradamt> Yeah I was referring to this. Going ahead with either option is ok with me.

**potuz** 14:09
This is the simplest design, and at the same time I think is the lesser of evils

**terencechain** 14:10
<@750824368438771842> I think we'll need to update the specs to reflect them

**bridge-bot** 14:15
<fradamt> Why top of block? (re @InclusionList_bot: <terence0083> Same. I think I like:
- Not commit
- Order: top of next block
- Network: independent sidecar)

**bridge-bot** 14:26
<mikeneuder> ya i think the top of block is not good personally

**bridge-bot** 14:26
<mikeneuder> since thats an el specific change we could maybe prototype both easily tho ?

**terencechain** 15:04
I'm thinking ToB `n+1` in the context that these txs should really be bottom of `n`. The ability to front run `n+1` is much less concern imo. It's hard to do because they need to trust the proposer of `n`, then it needs additional software support... etc

What is the main reason to not to ToB in you guys imo?

**bridge-bot** 15:08
<fradamt> I don't see what it achieves, and it introduces needless MEV considerations

**terencechain** 15:17
But there is also MEV consideration not to do ToB right? `n+1` builder can now front run `n` 's inclusion list

**bridge-bot** 15:20
<fradamt> the inclusion list isn't frontrunning protection

**bridge-bot** 15:22
<fradamt> I really think we should stick with the original principle of making it as "useless" as possible, except for censored transactions. We are already compromising on this with the unconditional design

**bridge-bot** 15:24
<fradamt> (it also just won't be any good at this regardless, for transactions from the public mempool) (re @fradamt: the inclusion list isn't frontrunning protection)

**potuz** 15:27
I also like ToB better because it is much simpler to specify: you just loop once for transactions in order and a single if-else: the address is in the summary or is in the contract. And that' s it. But I don't feel as strong on this as the other design conditions (I do think that not committing to the block is strictly better), so I don't mind if this is left out and only colloquially written as (check that all tx in the summary are there or in the contract list), frontrunning of censored transactions is not much of a worry unless a frontrunner can alter their execution pre-state  in exploitable manner (I'm not thinking in MEV here).

**rjected** 15:43
With ToB vs non-ToB, MEV risk is too broad and opaque of a term. You could front-run an IL, sure, but with ToB, isn't the risk that the space much more valuable? Two very different failure modes

**rjected** 15:49
IL space being valuable "enough" (whatever enough is) leads to proposers giving up their newfound agency for profit, in comparison ability to frontrun seems like a better tradeoff

**potuz** 17:00
The point is that by not committing to any summary at all, this interaction with the proposer can never be trustless in any way.  The "buyer"  of the IL space has zero guarantees that his tx will be included, even if he obtains a signed summary with his tx.

**potuz** 17:01
At anyrate these are really minor issues and can be implemented either way in the EL and contained to a simple change

**potuz** 17:01
so I think this is not a deterrent to implement and have PoC right now, as long as we agree on the other design decisions that do require spec changes

**bridge-bot** 17:11
<fradamt> Made what I think are the needed changes to the CL spec https://github.com/ethereum/consensus-specs/commit/bca66b05a21dd02871bf1edf1fffc664d171990c

**bridge-bot** 17:13
<fradamt> The CL verification is back to just checking the previous proposer signature on the summary included in the payload (with the previous proposer index save in the beacon state)

**bridge-bot** 17:14
<fradamt> The IL sidecar needs to explicitly contain the summary since the EL can't verify the signature, but there's no CL check about the summary being consistent with the actual IL, that would be part of EL validation

**bridge-bot** 17:14
<fradamt> Let me know if it seems reasonable given what we discussed

**potuz** 17:21
Yes these look reasonable to me, what I had in the ePBS branch is to not include the signed summary in the payload to avoid the EL storing something useless in their block, rather include the summary itself and the signature in the envelope

**potuz** 17:21
the CL then assembles the object and verifies signature before sending to the EL

**bridge-bot** 18:15
<terencechain> @fradamt, the changes look good to me
- we probably want to define what domain to use to sign `SignedInclusionListSidecar.Signature`, I think that's part of validator spec which we need to update anyway
- I think you can get away from from caching the prev slot preoposer index by verifying `previous_inclusion_list_summary` before header. That's ugly though. I think what you are doing is much better...

**bridge-bot** 18:22
<fradamt> - right, I only defined one for the summary
- I didn't really want to make this check in process_block_header because it seems like a weird place to do it 😄 (re @terencechain: @fradamt, the changes look good to me
- we probably want to define what domain to use to sign SignedInclusionListSidecar.Signature, I think that's part of validator spec which we need to update anyway
- I think you can get away from from caching the prev slot preoposer index by verifying previous_inclusion_list_summary before header. That's ugly though. I think what you are doing is much better...)

**rjected** 18:28
i see, makes sense


### 2024-03-07

**bridge-bot** 05:51
<mikeneuder> agree this all looks like minor design differences that shouldn’t impact the PoC/scoping process

**bridge-bot** 05:54
<mikeneuder> also added an agenda item to plan another IL breakout room: https://github.com/ethereum/pm/issues/973#issuecomment-1982454614

**bridge-bot** 13:00
<tbenr> A nit: 
`previous_proposer_index` should be set when `Upgrading the state` (re @fradamt: Made what I think are the needed changes to the CL spec https://github.com/ethereum/consensus-specs/commit/bca66b05a21dd02871bf1edf1fffc664d171990c)

**bridge-bot** 20:16
<mikeneuder> heyo! based on the ACDC today, i made an upstream PR in the consensus spec repo: https://github.com/ethereum/consensus-specs/pull/3617. this pulls moslty from fradamts latest version incorporating hsiao-wei’s portions too! will keep editing from here, but hoping this can be the source of truth (re @tbenr: A nit: 
previous_proposer_index should be set when Upgrading the state)

**bridge-bot** 20:17
<mikeneuder> i tried to make the description comprehensive, and will update it if/when the spec moves

**tersec** 20:24
link to current IL specs/proposals?

**tersec** 20:25
or is it all in that PR

**bridge-bot** 20:29
<mikeneuder> i think fradamts summary captures it well
[attachment: file_0.jpg]

**bridge-bot** 20:29
<mikeneuder> fwiw, these small modifications arent really “different designs”. just small differences

**bridge-bot** 20:30
<mikeneuder> https://ethresear.ch/t/unconditional-inclusion-lists/18500

**tersec** 20:30
so it doesn't create a condition where previous proposer broadcasts block + (list of ILs) and if next proposer doesn't get them for whatever reason in time (latency, gossip failures, etc) can't propose, or?

**tersec** 20:31
second bullet point

**tersec** 20:31
or the IL has to be there but the split views just related to the block header

**bridge-bot** 20:31
<mikeneuder> i mean this is why i think its easier to broadcast them together

**bridge-bot** 20:32
<mikeneuder> i prefer commit in block and gossip il together with beacon block

**tersec** 20:32
yes, so far that's my main instinctive skepticism here. blobs being separate was ... probably warranted? anyway, separated discussion from a year ago. but point being that even if justified that created a lot of network deadlocks/races/processing inconsistency/testing difficulty

**tersec** 20:33
and created a need for a quarantine for "almost valid" blocks

**bridge-bot** 20:33
<mikeneuder> right. why not do them together? to avoid all races

**tersec** 20:33
i.e. blocks without blobs yet arrived

**tersec** 20:34
I do not want yet another such quarantine absent a strong argument for it

**tersec** 20:34
they're attack surfaces in various ways

**tersec** 20:34
okay, well, that's my first specific/concrete feedback then, on the current IL design

**bridge-bot** 20:35
<mikeneuder> commit and gossip IL and block together was my initial version hehe

**tersec** 20:35
ok, why did it get separated then?

**bridge-bot** 20:36
<mikeneuder> not sure. ig i thought you all preferred them gossiped separately

**tersec** 20:36
the general argument with blobs is they're big and there are several of them

**tersec** 20:37
in last interop meeting

**tersec** 20:37
can send multiple in parallel

**bridge-bot** 20:37
<mikeneuder> right. ils feel simpler to bundle with block

**tersec** 20:37
yes, ILs are presumably small?

**bridge-bot** 20:37
<mikeneuder> and it doesnt compromise on fixing the free da problem

**bridge-bot** 20:37
<mikeneuder> ya (re @InclusionList_bot: <tersec> yes, ILs are presumably small?)

**tersec** 20:39
if there are IL-specific reasons to want separate broadcasting, alright, but I think it'd be lower-risk and to bundle them. the reasons for the blobs being separated can be further discussed if that's of interest, but those began as bundled until it was convincing enough in that specific case it was worth splitting. would suggest same course here, not cargo-culting that one

**tersec** 20:39
as some kind of general principle

**tersec** 20:41
how many transactions, order of magnitude, are anticipated in
```python

class InclusionListSidecar(Container):
    transactions: List[Transaction, MAX_TRANSACTIONS_PER_INCLUSION_LIST]
    proposer_index: ValidatorIndex
    parent_root: Root
    slot: Slot
    signed_inclusion_list_summary: SignedInclusionListSummary
```
?

**bridge-bot** 20:41
<mikeneuder> cool! sounds good to me. will wait for @potuz0 to comment too

**tersec** 20:42
yeah he was around for the blob discussions too

**bridge-bot** 20:42
<mikeneuder> ya i prefer limiting by gas consumption (eg 2mm gas) rather than number of txns. we set the const to 16 to start (re @InclusionList_bot: <tersec> how many transactions, order of magnitude, are anticipated in
```python

class InclusionListSidecar(Container):
    transactions: List[Transaction, MAX_TRANSACTIONS_PER_INCLUSION_LIST]
    proposer_index: ValidatorIndex
    parent_root: Root
    slot: Slot
    signed_inclusion_list_summary: SignedInclusionListSummary
```
?)

**bridge-bot** 20:42
<mikeneuder> i like the general 1/10 size of full block idea

**bridge-bot** 20:42
<mikeneuder> just as a gut check

**tersec** 20:43
small enough to start with not-separate-broadcast then, yes

**bridge-bot** 20:43
<mikeneuder> for sure

**tersec** 20:46
```python

class PayloadAttributes(object):
    timestamp: uint64
    prev_randao: Bytes32
    suggested_fee_recipient: ExecutionAddress
    withdrawals: Sequence[Withdrawal]
    parent_beacon_block_root: Root
    inclusion_list_transactions: List[Transaction, MAX_TRANSACTIONS_PER_INCLUSION_LIST]  # [New in EIP7547]
```
will be another constraint on that size anyway

**tersec** 20:47
i.e. it's easily doubling the size or more of that structure

**tersec** 20:47
usually that's a localhost arrangement, but not always

**bridge-bot** 20:47
<fradamt> This needs to be updated, the payload attributes do not need to be changed

**terencechain** 20:48
I think we need to update the validator spec for this, last time I checked, it's slightly behind. Happy to look more into it tonight

**bridge-bot** 20:48
<fradamt> The EL will have the IL already

**bridge-bot** 20:48
<potuz0> The payload attributes should not include the IL

**bridge-bot** 20:48
<fradamt> Yes the PR mentions that validator.md and fork-choice.md have to be updated (re @InclusionList_bot: <terence0083> I think we need to update the validator spec for this, last time I checked, it's slightly behind. Happy to look more into it tonight)

**bridge-bot** 20:48
<terencechain> Yeah. We really should update the execution API

**tersec** 20:50
another question is, these are all CL/EL interactions. but the whole point of these, I thought, was to react to builder/MEV/etc. Does this EIP address that per se at all?

**tersec** 20:50
it mainly defines beacon chain mechanics

**tersec** 20:53
historically, the pure CL/EL system hasn't had broad-based censorship challenges of which I'm aware

**potuz** 20:53
<@654267572107083777> the reason I want the list to be sent separately is to not have to tweak external p2p libraries for dos protection. That is, we rely on a hash to quickly see a block that we have already received and drop it. By binding the two messages an honest proposer can send different P2P messages that are strictly the same block. This is something new. It's not a blocker but I think it's more of a headache to work with than the already tested path of blobs. Secondly it allows the proposer to send the IL almost a slot in advance, which makes for the builder of N also to be aware of this and make become more execution efficient

**tersec** 20:54
because of the multiple ILs-per-block possibility?

**potuz** 20:54
Yes

**potuz** 20:55
The ability to send the IL before hand makes it easy for propagation and better usage of the CPU

**tersec** 20:55
okay, well, will look into this, but it's my biggest please, no, veto reaction so far to anything of this, I'll say that

**tersec** 20:56
integrating separate blob broadcast in a robust way has absolutely not been simple

**potuz** 20:56
Agree

**tersec** 20:56
it was months of fuzzing finding endless-seeming edge cases

**potuz** 20:56
But there's only one set of blobs for a block

**tersec** 20:57
yeah, so there is some motivation

**tersec** 20:59
I'm partly viewing this based on experiences, too, with sync committee/aggregate messages, which don't block the next block but one can see as a sort of casual simulation of sorts how many get in, and, on mainnet, it's typically high 90s-% but it's not 100%

**tersec** 20:59
they're sent a bit later in the slot, to be fair

**rjected** 21:03
noob q: why can there be multiple ILs per block?

**tersec** 21:03
explained by https://ethresear.ch/t/no-free-lunch-a-new-inclusion-list-design/16389 (just now reading)

**tersec** 21:03
but I'm not convinced yet it has to be unbounded numbers of ILs

**tersec** 21:06
another thing that probably is handled fine but the NFL design description is odd about is handling of missed slots:
> By signing over the list of (`address`, `gasLimit`) pairs, the proposer is saying: “I commit that during slot `n` or slot `n+1`, a transaction from address will be included as long as the remaining gas in the slot `n+1` payload is less than `gasLimit`.”

**tersec** 21:06
is it really only slot `n+1` or is it the next block

**tersec** 21:07
it seems like the basic claims of the ethresear.ch post, the plausible deniability, are satisfiable with two ILs

**tersec** 21:10
more generally, this all requires CLs to be significantly more aware of transactions as non-block-boxes than currently. not sure that's necessarily bad, but it ties into the questions about using SSZ (or some other format) for transactions. right now CLs don't know/care, and this adds another dependency

**tersec** 21:13
at least based on https://ethresear.ch/t/no-free-lunch-a-new-inclusion-list-design/16389#appendix-1-rebuilder-encoding-strategy-11

**potuz** 21:31
Yeah but now the IL can even be sent 10 seconds before the slot starts

**potuz** 21:31
It's a substantial difference

**terencechain** 21:36
Note: The proposer can send multiple ILs but it's important node only re-gossip one & import one IL or it becomes a cheap dos vector

**tersec** 21:38
yeah, sure, but doesn't even two ILs allow plausible deniability?

**bridge-bot** 21:39
<potuz0> Even one

**bridge-bot** 21:40
<potuz0> That's one of the things I like about not committing, even if you get an IL with your tx, you can't trust the proposer that it will be included

**tersec** 21:40
which means it's not critical that they be sent separate just in case one wants to send 10 of them

**bridge-bot** 21:41
<potuz0> It's not critical, as I said above I believe it's just easier to deal with this and allow them to be sent and verified in the dead part of the slot, and having to tweak the P2P libraries to consider different hashes for the same message

**bridge-bot** 21:42
<fradamt> Yes, this doesn't matter. Even if an IL is sent with the block, you could always also send the same block with a different IL (re @InclusionList_bot: <tersec> which means it's not critical that they be sent separate just in case one wants to send 10 of them)

**tersec** 21:42
I don't believe for a moment the "just easier" for separate block-to-block critical things

**bridge-bot** 21:42
<potuz0> Yeah, so dealing with this, even if it doesn't happen, is what I think it's a bit of a headache (re @fradamt: Yes, this doesn't matter. Even if an IL is sent with the block, you could always also send the same block with a different IL)

**bridge-bot** 21:42
<potuz0> But it may be fine too

**terencechain** 21:43
It's not ideal to tweak p2p block's validation step to allow the same block with different inclusion lists. Maybe it's easier than I thought. Haven't looked...

**potuz** 21:44
I am not sure pinging <@476250636548308992>, will this involve libp2p for us?

**tersec** 21:45
I guess, I saw the same argument early on with blobs. but it was not true, and lots of edge cases hadn't been anticipated, and by the time it was clear, even though maybe it would have been worthwhile anyway, that was underestimated

**tersec** 21:45
oh, it's just like optimistic sync and we know how to do that

**tersec** 21:45
but it's not.

**tersec** 21:48
but the different hashes for same messages, I guess maybe I don't understand this part. the block is what it is

**potuz** 21:49
So fwiw, if we go with separated, prysm will send this list together with FCU, which happens at around 2-3 seconds in the happy case

**tersec** 21:49
so it's possible I'm underestimating that difficulty too, the bundled case difficulty

**potuz** 21:50
The bundled case is fine too IMO, it's definitely easier to deal with validation in a synchronous way, bad thing is that the EL needs to execute N while validating the IL for N+1

**terencechain** 21:51
Has anyone measured the performance penality for such?

**nishant0** 21:54
If i understand the conversation correctly, it is simply about maintaining a gossip validation cache for  particular slot + proposer index to verify that the node has only seen 1 IL. That is easy enough to do, we do something very similar for other gossip messages

**potuz** 22:05
Nah it's a different issue, it's that different messages will be sending the same block, it's probably fine but I'm guessing we will have two tweak libp2p

**tersec** 22:06
i.e. block+IL1 and block+IL2

**tersec** 22:06
what about block+List[IL,max 2]

**terencechain** 22:07
but isn't the point to gossip IL1 to some peers and gossip IL2 to some peers?

**tersec** 22:07
the plausible deniability, fair enough, yeah

**tersec** 22:07
this breaks that

**nishant0** 22:08
That is fine too, you can just drop a message if you have already seen block + IL1 first and you receive a new message sith the same block

**tersec** 22:08
I guess, `block+IL1` and `block+IL2` are just separate messages, for libp2p

**tersec** 22:09
I don't see why it'd need special-casing

**nishant0** 22:10
Yeah i dont think we do need to special case it here

**potuz** 22:10
The issue is that we won't drop it immediately at the libp2p level

**potuz** 22:10
We will have to process the message to find out and drop

**nishant0** 22:10
Its not the only gossip topic where you could receive 2 distinct libp2p message and only propagate 1

**nishant0** 22:10
Ex: att aggregates

**tersec** 22:11
yeah, I see now what you're getting at at least

**tersec** 22:11
but that's one reason there are reject/ignores at different levels

**tersec** 22:11
one could already spam the block channel with blocks which aren't gossip-valid but which aren't libp2p dups

**tersec** 22:12
and then the reject/ignore provide the feedback mechanism for that peer

**tersec** 22:12
exactly, yeah

**tersec** 22:17
well, this is already true for malicious near-but-not-exact-copies, and for cases of not-actually-many-ILs, it's very bounded

**tersec** 22:18
instead of remembering one hash per block it's 2 or 3 or 5

**tersec** 22:18
(in libp2p)

**bridge-bot** 23:07
<mikeneuder> for simplicity of the Proof-of-Concept version, can we all get behind:

1. unconditional (guaranteed inclusion with a 3mm gas limit on the IL)
2. anywhere-in-block (the transactions in the slot N IL must appear anywhere in either the slot N payload or the slot N+1 payload) 
3. committed to in beacon block (the slot N beacon block contains a slot N IL summary)
4. gossiped-with-block (the IL is part of the beacon block p2p object, same topic)

**bridge-bot** 23:08
<mikeneuder> to me, this seems like the simplest thing to do for the PoC. when the convo splinters around technical details, it feels like we are running in circles, so to try and end that i propose we just nail down the scope of the PoC and run with that for the next two weeks

**bridge-bot** 23:09
<mikeneuder> happy to get pushback on any of those 4 core features, just want us to define something so we can finalize the PoC spec ASAP

**tersec** 23:09
ok with me

**tersec** 23:10
(but I wasn't involved with discussions as much around (1)-(3), so maybe I'm opinionated about those and just don't know it yet. but looks reasonable so far)

**terencechain** 23:12
I dont think we are doing 3 anymore. cc <@520034910149410861> and <@755590043632140352> 
The splitting attack and having to request sidecar through RPC is a greater evil of the two

**terencechain** 23:13
✅ 1,2,4  and ❌ 3 for me

**bridge-bot** 23:15
<mikeneuder> if you gossip with the IL, where is the splitting attack coming in

**bridge-bot** 23:15
<mikeneuder> no sidecar

**bridge-bot** 23:17
<terencechain> Oh I missed 4. If it's gossip'ed together then it's probably fine. Thinking more about this tonight...

**bridge-bot** 23:18
<terencechain> I retract my prev statement about 3

**bridge-bot** 23:19
<mikeneuder> nifty

**bridge-bot** 23:19
<mikeneuder> just dont want us to miss the forest for the trees :D

**tersec** 23:36
and with `PayloadAttributes` changes noted above?

**tersec** 23:36
or reversions of changes I guess

**bridge-bot** 23:40
<mikeneuder> yup will remove that from the payload attributes (re @fradamt: This needs to be updated, the payload attributes do not need to be changed)

**bridge-bot** 23:58
<mikeneuder> FWIW, these four decisions are reflected as “design considerations” in this doc: https://notes.ethereum.org/@mikeneuder/il-spec-overview#Key-design-considerations


### 2024-03-08

**potuz** 00:14
I am against committing to the block so 1,2 ✅ ,  and 3 ❌ and 4  I lean no but I don't mind sending them together as a start point.

**potuz** 00:14
I dislike the market that 3 brings

**potuz** 00:14
among all the other cases that were debated above

**potuz** 00:15
And by the way: it's much simpler, no need to add extra handling of a field that is not used

**bridge-bot** 00:16
<mikeneuder> ok sure, lets go with 

1. unconditional (guaranteed inclusion with a 3mm gas limit on the IL)
2. anywhere-in-block (the transactions in the slot N IL must appear anywhere in either the slot N payload or the slot N+1 payload) 
3. not committed to in beacon block
4. gossiped-with-block (the IL is part of the beacon block p2p object, same topic)

**bridge-bot** 00:16
<potuz0> 3 still needs to be edited

**tersec** 00:16
well, good to be aware of. I don't ... deeply care about most details of this, except (4).

**bridge-bot** 00:17
<mikeneuder> done (re @potuz0: 3 still needs to be edited)

**bridge-bot** 00:17
<mikeneuder> sure (re @InclusionList_bot: <tersec> [reply]: well, good to be aware of. I don't ... deeply care about most details of this, except (4).)

**bridge-bot** 00:17
<mikeneuder> working on a doc pulling this all together

**bridge-bot** 00:17
<mikeneuder>
[attachment: file_1.jpg]

**tersec** 00:17
the rest stay kind of localized to the IL code

**tersec** 00:17
(4) does not

**potuz** 00:17
This sounds good to me to have a PoC, I need to make some changes in my working spec (I have something in parallel for ePBS) but I can work in implementing this on Prysm

**bridge-bot** 00:18
<mikeneuder> am trying to get the minimal viable spec together into a single doc

**tersec** 00:18
as in, I don't care at some level, how many seconds of earlier it might send something. if it _can_ miss arrival, it will, and all the same infrastucture has to be built. does not matter. 1 second or 60 seconds.

**potuz** 00:20
<@654267572107083777> missing the IL is not that critical either though... you would simply not attest on the block, but it will be canonical anyway and you'll request it by RPC,  it's exactly the same as missing the block (which becomes more likely by having a larger block sent now together) but anyway I agree it may be simpler to start with them coupled, we can always decouple later if we think it causes trouble

**tersec** 00:21
okay, so the block is still valid, for fork choice considerations?

**tersec** 00:21
better but not by enough

**tersec** 00:21
but, would you consider it 100% fully a "valid" block, except for ... what?

**tersec** 00:23
I just don't want this to become a weird source of glitchy slot-by-slot behavior we all end up debugging for years

**tersec** 00:24
> you would simply not attest on the block

gets people DM'ing us on Discord and telegram

**tersec** 00:24
that's not "simply"

**potuz** 00:39
No no the block is not inserted in forkchoice until you've validated a single IL, it's just like blobs. If you didn't get the blobs on time and others did, you'll request them when you see the block is canonical. I agree with you that this is critical in the sense that you miss syncing the block, but this is something that also happens with the single message scenario: if you don't get the IL you also don't get the block

**tersec** 00:40
meh then no

**potuz** 00:40
I sympathize with this

**potuz** 00:40
Bah it was the discord part:)

**potuz** 00:43
<@520034910149410861> thinking about the above: if we let the block be synced but not attested, shouldn't this be fine? The next proposer can base in it if he has an IL or can reorg it if it doesn't, what's the risk? I guess if there are enough dishonest parties that attest to it without a valid IL but this happens anyway right?

**bridge-bot** 00:59
<mikeneuder> ok, have a draft doc started here: https://notes.ethereum.org/@mikeneuder/il-poc-spec

took a stab at our feature set for beacon-chain, p2p-networking, and validator. trying to keep it simple as possible. also updated the files and description of https://github.com/ethereum/consensus-specs/pull/3617 to reflect.

**bridge-bot** 01:01
<mikeneuder> will work on engine api and execution specs tomorrow. those will largely be the same as https://notes.ethereum.org/@mikeneuder/il-spec-overview i believe. but will double check

**bridge-bot** 01:05
<potuz0> I haven't yet even looked at these specs since we had ours, but from this doc I don't see any mention of a `notify_newInclusionList` engine method that the CL should pass to the EL for IL validation before attesting the block. I would not want to have this be handled by `notify_NewPayload` and send at the same time the IL proposed on N with the payload of N

**bridge-bot** 01:07
<terencechain> Another quick feedback, IL txs shouldn't be part of payload attribute object. EL client already has this info

**bridge-bot** 01:09
<mikeneuder> its not in the payload attributes anymore! removed it (re @terencechain: Another quick feedback, IL txs shouldn't be part of payload attribute object. EL client already has this info)

**bridge-bot** 01:11
<mikeneuder> @potuz0 wouldnt engine_newPayloadV4 cover this ideally? b/c the IL is gossiped with the beacon_block
[attachment: file_2.jpg]

**bridge-bot** 01:12
<terencechain> Is https://github.com/michaelneuder/execution-apis/pull/1 the latest?

**bridge-bot** 01:12
<mikeneuder> sorry, have been focused on beacon specs. https://github.com/ethereum/consensus-specs/pull/3617

**bridge-bot** 01:12
<mikeneuder> will work on engine api and execution specs tomorrow.

**potuz** 01:18
I really don't want this to happen because it's openly breaking ePBS, I would want to keep CL validity independent of the presence of the payload

**terencechain** 01:22
I think it's good to have them separated. It's a cleaner separation and makes it future-proof. Another example: execution ticket where it would be separated

**bridge-bot** 01:33
<mikeneuder> ok sounds good! will separate them in the engine apis tomorrow! (re @InclusionList_bot: <potuz> [reply]: I really don't want this to happen because it's openly breaking ePBS, I would want to keep CL validity independent of the presence of the payload)

**bridge-bot** 01:33
<mikeneuder> first on my list :)

**tersec** 01:34
question: are any changes in the builder API necessary for this to work?

**tersec** 01:34
or does that automatically follow from, the builder API relies on, well, builders using the engine API

**potuz** 01:35
I don't think the builder API needs to change in this version

**bridge-bot** 01:35
<fradamt> Take a look at this, because it is the latest version I think

**potuz** 01:36
Oh interesting the bot doesn't work well for this

**tersec** 01:36
what's supposed to be there?

**potuz** 01:37
https://github.com/fradamt/execution-apis/blob/d0e03f045fc368d918aa62ca83dc44e3b59baa37/src/engine/experimental/eip7547.md

**potuz** 01:37
That's what <@520034910149410861> was linking

**bridge-bot** 13:32
<potuz0> @fradamt did you have a look at this? (re @InclusionList_bot: <potuz> @fradamt thinking about the above: if we let the block be synced but not attested, shouldn't this be fine? The next proposer can base in it if he has an IL or can reorg it if it doesn't, what's the risk? I guess if there are enough dishonest parties that attest to it without a valid IL but this happens anyway right?)

**bridge-bot** 13:32
<potuz0> Seems to make life easier if possible

**bridge-bot** 14:44
<fradamt> Do you mean import the block and just have the inclusion list availability and validity be a condition for it to be considered in the fork-choice?

**terencechain** 14:47
Re builder API <@654267572107083777> <@755590043632140352> 
It willl change if we couple IL and block as a single gossip object.

Decoupled version:
- Proposer submits IL
- Builder sumits blocks

Coupled version:
- Proposer returns IL to relayer via getHeader or submitBlindBlock
-Relayer needs to assemble everything together
- More work for the relayer and builder API, another downside to consider

**bridge-bot** 14:47
<potuz0> I mean let a validator import the block but not attest to it if it hasn't seen an IL (specifically attest for the parent) and propose on top of the parent if it hasn't seen the IL, but let it be in forkchoice. (re @fradamt: Do you mean import the block and just have the inclusion list availability and validity be a condition for it to be considered in the fork-choice?)

**tersec** 14:47
interesting, can see it. Will consider how hardline my opposition to the decoupled version is, but it's so far still there.

**tersec** 14:48
the distinction is random flakiness vs deterministically/locally testable additional parameters

**bridge-bot** 14:50
<potuz0> I think most of Dustin's complains should be gone if we let the block be in forkchoice, anyway the next proposer resolves the existence of the IL

**tersec** 14:51
maybe? there's still the additional block quarantine thing. I'm envisioning how this would work

**bridge-bot** 14:51
<fradamt> What’s the advantage of having some ad-hoc attestation and proposal logic instead of just doing this filtering when running the fork-choice?


`children = [
   root for (root, block) in blocks.items()
      if block.parent_root == head
      and is_inclusion_list_available(root)
]` (re @potuz0: I mean let a validator import the block but not attest to it if it hasn't seen an IL (specifically attest for the parent) and propose on top of the parent if it hasn't seen the IL, but let it be in forkchoice.)

**tersec** 14:52
because in principle the Nimbus BN (or other BNs) don't know until almost the slot itself if REST beacon API users will want to propose

**bridge-bot** 14:52
<potuz0> None, they are equivalent, I'm proposing exactly this (re @fradamt: What’s the advantage of having some ad-hoc attestation and proposal logic instead of just doing this filtering when running the fork-choice?

```
children = [
   root for (root, block) in blocks.items()
      if block.parent_root == head
      and is_inclusion_list_available(root)
]
```)

**bridge-bot** 14:52
<potuz0> what is this block quarantine? (re @InclusionList_bot: <tersec> maybe? there's still the additional block quarantine thing. I'm envisioning how this would work)

**tersec** 14:52
so one will have more ... degrees of half-trustedness which have to be tracked

**tersec** 14:53
right, a Nimbus-specific idea though other clients might have some notion which maps

**tersec** 14:53
it's where, e.g., Nimbus gets a block which needs blobs but the blobs have not been received. or a block which looks valid but the parents haven't been received. etc.

**tersec** 14:53
so it can't actually be checked yet

**tersec** 14:54
there's the specific Nimbus data structures, etc, but there's the general idea of a received-but-half-trusted-block which has to be locally tracked

**bridge-bot** 14:54
<potuz0> I am proposing that you do not need this at all, you just import the block and act as normal, add a bool to the forkchoice node and whenever you import the IL you set it to true.

**tersec** 14:54
there's just a fundamental difference between having that and not

**tersec** 14:54
proposal only or otherwise

**tersec** 14:54
and 1s or 1h latency tolerance or not

**bridge-bot** 14:55
<fradamt> Oh ok then yeah I think this is the correct way to do it. I also think it would be preferable to do it for blobs, because that way if we have B with some children B’ whose blobs are seen as available by some but not all validators, the attestations to B’ count for B even for validators that see B’ as unavailable temporarily (re @potuz0: None, they are equivalent, I'm proposing exactly this)

**tersec** 14:55
so "optimistic sync" part 2

**bridge-bot** 14:55
<potuz0> yes, this implies having an extra boolean in forkchoice which should not affect block processing and only head computing... I'm not really following now (re @InclusionList_bot: <tersec> and 1s or 1h latency tolerance or not)

**bridge-bot** 14:55
<potuz0> no, this is not about validity (re @InclusionList_bot: <tersec> [reply]: so "optimistic sync" part 2)

**tersec** 14:55
well, it's a kind of validity

**bridge-bot** 14:56
<potuz0> right, I think this works as well for blobs (re @fradamt: Oh ok then yeah I think this is the correct way to do it. I also think it would be preferable to do it for blobs, because that way if we have B with some children B’ whose blobs are seen as available by some but not all validators, the attestations to B’ count for B even for validators that see B’ as unavailable temporarily)

**tersec** 14:56
"I'm not really following now (re @InclusionList_bot: <tersec> and 1s or 1h latency tolerance or not)" well, in general the idea that there are all these mitigating conditions, that it's unlikely things can go wrong very often etc

**tersec** 14:56
and from my perspective it doesn't really matter how mitigated it is, all edge cases must be handled

**tersec** 14:57
it just makes them harder to find

**tersec** 14:57
so the only true solution is a structural one where the failure mode literally does not exist

**bridge-bot** 15:00
<fradamt> Which failure mode do you see arising from importing a block with an unavailable blob/IL but not considering blocks in its subtree as head candidates? Versus the status quo of not importing the block at all

**bridge-bot** 15:00
<potuz0> Even if everything goes wrong and you never see any IL, what is the problem/complication that you are seeing? I am giving very concrete examples of advantages to decoupling them. There is one concrete advantage of coupling them that I see in that you can synchronously set the forkchoice node and you know that the IL was valid when you imported the block, other than that I see the list of advantages to decoupling vastly outweigh this: 
- Better pipelining (can use CPU and broadcast 10 seconds before your slot)
- Lighter blocks (you don't need to send the IL with them and you don't need to validate it at the same time as the payload)
- Better gossip validation (you do not need to enter the message to check that it was a block that you already imported) 
- Better Builder API (no changes) 

I would agree with you that falling back to RPC to request the IL would actually make me think twice, but if you don't I don't see how the list above is not contundent

**tersec** 15:02
no, the status quo (right now. I mean, pre-IL) is importing the block

**tersec** 15:02
maybe that's the disconnect?

**bridge-bot** 15:02
<potuz0> Probably better to keep the discussion separate but for blobs the next proposer being malicious and a collusion with some stake can cause a block to be canonical without DA. This doesn't happen with ILs since if a block is included later it will have to produce the IL (re @fradamt: Which failure mode do you see arising from importing a block with an unavailable blob/IL but not considering blocks in its subtree as head candidates? Versus the status quo of not importing the block at all)

**tersec** 15:02
I'm starting from no-IL scenario, and seeing liveness reduction

**bridge-bot** 15:02
<potuz0> I'm saying import the block, with or without an IL (re @InclusionList_bot: <tersec> maybe that's the disconnect?)

**tersec** 15:04
where attesting is fine

**bridge-bot** 15:04
<fradamt> By status quo I meant to use is_inclusion_list_available as we do now for blobs, i.e., in on_block (re @InclusionList_bot: <tersec> [reply]: no, the status quo (right now. I mean, pre-IL) is importing the block)

**tersec** 15:04
and sync committee is fine

**tersec** 15:04
yeah I don't care about that status quo because it doesn't exist

**bridge-bot** 15:05
<fradamt> It’s not clear to me if you are arguing against potuz’s proposal or against ILs in general

**tersec** 15:05
broadly: to the extent all of this is additional beacon chain logic, it's just some beacon chain logic, it can be added/tested, not ultimately a problem

**tersec** 15:05
not against ILs here

**tersec** 15:07
there are a couple versions of "potuz's proposal":
- decoupled with validity for attesting (and sync committee too maybe) dependent on ILs every block, in time; and
- decoupled with validity for only proposing dependent on ILs this way

if I understand correctly?

**tersec** 15:12
for the second case, are ILs sufficiently specified that one can either apply them to a block or throw them away within a slot or two? or avoid unbounded buffers for maybe-valid-ILs which point to maybe-valid-blocks which might not have yet come in?

**bridge-bot** 15:14
<potuz0> Since I don't follow let me rephrase in the sense that Franceso put it cause it's more readable: 

- A block comes, you do everything exactly as you do today, you import it and add it to forkchoice
- An IL comes you look/add for the node in forkchoice and add the il_present = true. 
- When calling get_head in forkchoice, it will filter out the leaves that don't have an IL. 

Your main concern was the fact that you couldn't consider the blocks valid until you had the blobs, this is no longer an issue here, blocks are valid, you can gossip them, act on them etc.. only thing is that get_head will filter out some leaves if they don't have a validated IL (re @InclusionList_bot: <tersec> there are a couple versions of "potuz's proposal":
- decoupled with validity for attesting (and sync committee too maybe) dependent on ILs every block, in time; and
- decoupled with validity for only proposing dependent on ILs this way

if I understand correctly?)

**bridge-bot** 15:15
<potuz0> As for this, ILs can be thrown out just after one slot (re @InclusionList_bot: <tersec> for the second case, are ILs sufficiently specified that one can either apply them to a block or throw them away within a slot or two? or avoid unbounded buffers for maybe-valid-ILs which point to maybe-valid-blocks which might not have yet come in?)

**bridge-bot** 15:15
<potuz0> in fact the CL should not ever keep them

**bridge-bot** 15:15
<potuz0> and it's up to the EL to keep them and they can throw them after one slot

**tersec** 15:16
say, one gets, in sequence as a CL:
- IL 1 (to block one hasn't seen)
- IL 2 (to block one hasn't seen)
- ...
- IL 1000 (to block one hasn't seen)

for correct slot. those don't have to be kept until a block might come in?

**bridge-bot** 15:17
<potuz0> you discard all ILs after the first one

**bridge-bot** 15:17
<fradamt> which slot/parent root are these for? All for the same/current slot?

**bridge-bot** 15:17
<potuz0> and you pass the first one to the EL

**bridge-bot** 15:18
<potuz0> I'm assuming you are seeing ILs for the same slot/proposer index

**bridge-bot** 15:20
<fradamt> This would depend on whether we allow missed slots to "deactivate  the IL", meaning if you build B at slot n+1 on B' at slot n-1 you don't have to satisfy the IL of B'. Right? (re @potuz0: As for this, ILs can be thrown out just after one slot)

**bridge-bot** 15:21
<fradamt> otherwise you might have to keep one IL per non-finalized block, both in case you need to propose on top of it or in case someone asks you about it, no?

**bridge-bot** 15:23
<potuz0> The EL keeps them, so the EL only needs to keep the last one (re @fradamt: This would depend on whether we allow missed slots to "deactivate  the IL", meaning if you build B at slot n+1 on B' at slot n-1 you don't have to satisfy the IL of B'. Right?)

**bridge-bot** 15:23
<potuz0> It will be an implementation detail of keeping a few ones in case it gets an FCU to an old head/fork to be able to build a block on top of that IL

**bridge-bot** 15:25
<fradamt> Right. What do you do if you are syncing and you need to request it though? (re @potuz0: The EL keeps them, so the EL only needs to keep the last one)

**bridge-bot** 15:27
<potuz0> In our original ePBS branch we considered is_il_available == true for every past slot. Importing a child guarantees the availability of the IL

**tersec** 15:27
it could be for multiple parent roots in a forked network

**bridge-bot** 15:29
<potuz0> then you are getting very different ILs for different roots, if all these are proposers that are supposed to propose in the current slot according to your view you can save them for the current slot. If this happens however, a node will simply take the unique one in its head view, and ignore the others (re @InclusionList_bot: <tersec> [reply]: it could be for multiple parent roots in a forked network)

**bridge-bot** 15:30
<potuz0> if the other branch actually becomes canonical it's fine cause any block that builds will have to include the IL

**bridge-bot** 15:30
<fradamt> If you then have to build a block on top of one of these blocks where you marked the IL to be available, you'd need to extract the IL from the block + child essentially (re @potuz0: In our original ePBS branch we considered is_il_available == true for every past slot. Importing a child guarantees the availability of the IL)

**bridge-bot** 15:30
<potuz0> you mean you were syncing and suddenly caught up to head and realize that you need to reorg it? yeah this seems true (re @fradamt: If you then have to build a block on top of one of these blocks where you marked the IL to be available, you'd need to extract the IL from the block + child essentially)

**bridge-bot** 15:31
<fradamt> Yeah. Someone that actually has the IL in their EL would be ok, but you don't and need to get one, even if you know it is in principle available (re @potuz0: you mean you were syncing and suddenly caught up to head and realize that you need to reorg it? yeah this seems true)

**bridge-bot** 15:31
<fradamt> What's wrong with just keeping the IL associated with non-finalized blocks? Other than a bit of extra redundant storage

**bridge-bot** 15:32
<potuz0> I don't think there's any problem at all (re @fradamt: What's wrong with just keeping the IL associated with non-finalized blocks? Other than a bit of extra redundant storage)

**bridge-bot** 15:32
<potuz0> but another thing I like about decoupling is that you don't need to be getting the IL in the block to serve ranges for example

**bridge-bot** 15:33
<potuz0> syncing is much harder if it's coupled cause then the CL will need to keep them

**bridge-bot** 15:33
<potuz0> I think we should just serve the bare blocks

**bridge-bot** 15:33
<potuz0> and have an RPC requests for ILs

**bridge-bot** 15:33
<potuz0> in addition with the condition that the EL keeps the unfinalized ILs, this should cover all cases

**bridge-bot** 15:36
<terencechain> didn't read everything so sorry if this was already discussed...
quick question: `n` block is in fork choice `has_il` is `false`, `n+1` block builds on `n`, and `has_il` is `true`. Can `n+1` be head? or it need the `n`'s' IL

**bridge-bot** 15:39
<potuz0> N+1 builds in n including its il

**bridge-bot** 15:39
<potuz0> So n has a valid IL by definition

**bridge-bot** 15:39
<mikeneuder>
[attachment: file_3.jpg]

**bridge-bot** 15:39
<mikeneuder> ok this is what im thinking for engine apis for POC spec

**bridge-bot** 15:39
<mikeneuder> https://notes.ethereum.org/@mikeneuder/il-poc-spec#Execution-API-%E2%80%93-link-to-draft-PR

**bridge-bot** 15:40
<mikeneuder>
[attachment: file_4.jpg]

**bridge-bot** 15:40
<mikeneuder> super simple

**bridge-bot** 15:41
<mikeneuder> nice b/c it decouples the IL stuff from other APIs making it just the two new APIs. that look like what you expected?

**bridge-bot** 15:41
<terencechain> lgtm, likely the node will call `newIL` before `newPayload` but that's just cosmetic

**bridge-bot** 15:41
<terencechain> I think we are still debating coupling or not coupling for p2p

**bridge-bot** 15:42
<mikeneuder> sure

**bridge-bot** 15:43
<mikeneuder> but for PoC im going for
[attachment: file_5.jpg]

**bridge-bot** 15:43
<mikeneuder> we can debate till we are blue in face lol

**bridge-bot** 15:43
<mikeneuder> my goal is to make the full minimal spec good enough for the poc

**bridge-bot** 15:43
<mikeneuder> i dont see value in debating more

**bridge-bot** 15:43
<terencechain> that's fine as long as PoC doens't involve builder API

**tersec** 15:43
I guess to say generally, my view is that the coupled version has relatively bounded costs, and the uncoupled version more potential for surprise.

to pick up this, at least some of those are real advantages, to acknowledge this

**bridge-bot** 15:44
<terencechain> it'll suck to work on builder API for coupled version then having to revert back to de-coupled version, wasted work

**tersec** 15:44
but yeah, agree for PoC, I'd frame those as generally optimizations

**bridge-bot** 15:44
<mikeneuder>
[attachment: file_6.jpg]

**bridge-bot** 15:44
<potuz0> Well, I'm increasingly convinced that it's much simpler to have them separated and from the looks of it it seems that we need to convince only you Mike and Dustin

**bridge-bot** 15:44
<mikeneuder> reordered, this look right @terencechain ?

**bridge-bot** 15:44
<fradamt> This still seems weird to me, because it might be that the IL wasn't available (in the normal format) except to the proposer of n+1, and after a reorg no one can build on n without extracting the IL. I think it makes sense to not output as head a block which has ancestor with has_il = false, regardless of whether it has valid children or not (re @potuz0: So n has a valid IL by definition)

**bridge-bot** 15:44
<potuz0> Specially since forkchoice deals with presence at filtering

**bridge-bot** 15:45
<mikeneuder> ive gone back and forth too many times lol. the PoC spec im making will have them coupled (re @potuz0: Well, I'm increasingly convinced that it's much simpler to have them separated and from the looks of it it seems that we need to convince only you Mike and Dustin)

**bridge-bot** 15:45
<mikeneuder> can use or not use based on your preference, but this is what im going with for now!

**tersec** 15:45
and one premise from before which I asked about was about size of an individual IL. relatively small, apparently, 16 transactions at the moment

**bridge-bot** 15:45
<mikeneuder> i changed that

**tersec** 15:45
oh, what is it now

**bridge-bot** 15:46
<mikeneuder>
[attachment: file_7.jpg]

**bridge-bot** 15:46
<mikeneuder> the const is just to specify the max length of the array right?

**bridge-bot** 15:46
<potuz0> hmm this is a good point, a collusion like this would force the EL to extract an IL from the last two blocks :( (re @fradamt: This still seems weird to me, because it might be that the IL wasn't available (in the normal format) except to the proposer of n+1, and after a reorg no one can build on n without extracting the IL. I think it makes sense to not output as head a block which has ancestor with has_il = false, regardless of whether it has valid children or not)

**bridge-bot** 15:46
<mikeneuder> so it should be the max number of txns that can fit in 3mm

**bridge-bot** 15:46
<potuz0> <@750824368438771842> the max length could be millions

**bridge-bot** 15:46
<potuz0> it's just for SSZ

**tersec** 15:46
as in, stuff the entire block with forced transactions?

**tersec** 15:46
what's the use case?

**bridge-bot** 15:47
<mikeneuder> im just trying to bound the size of the IL by the max number of valid transactions that could be in 3mm gas

**bridge-bot** 15:47
<mikeneuder> which seems to be 143 to me

**bridge-bot** 15:47
<mikeneuder> is that not correct ?

**bridge-bot** 15:48
<potuz0> You want to bound the message size tightly but this may not be good in future forks. It's already incentive aligned to send a valid IL, the proposer can already flood with very long blocks if it wants

**bridge-bot** 15:48
<potuz0> so it's safer to just set that limit to 2²0

**bridge-bot** 15:48
<potuz0> 2^20

**bridge-bot** 15:48
<potuz0> or something like that, it's just for hashing

**bridge-bot** 15:50
<mikeneuder> interesting. why was it set to 16 in the previous versions ? just for convenience ?

**tersec** 15:52
hm, this changes the coupled/decoupled thing a bit. would still question the value of a million-length IL, but also, the longer the IL, the more "blob-like" the network use case is. which, for blobs is unavoidable

**tersec** 15:52
for this it's not

**tersec** 15:53
but as Potuz notes, it's in control of the proposer, so a proposer can just send a short list

**bridge-bot** 15:55
<mikeneuder> happy to set it back to 16 if we think thats more reasonable

**bridge-bot** 15:55
<potuz0> you mean the ePBS spec? we were checking this as a CL validity and enforcing a small size based on txs instead of only gas. Gas only and up to the EL seems a simpler and easier design (re @mikeneuder: interesting. why was it set to 16 in the previous versions ? just for convenience ?)

**bridge-bot** 15:57
<mikeneuder> but setting it to 16 could not be big enough for 3mm gas

**bridge-bot** 15:58
<mikeneuder> if e.g., 17,  21k gas  transactions are being censored

**potuz** 15:59
I think you are right here <@520034910149410861>, are there EL devs paying attention here? <@122421399213047814> would it be hard on the EL  from a valid payload and summary (satisfied in this payload and its parent) to give me the full IL that was satisfied? reason being that the alternative is tweaking forkchoice to not consider for forkchoice these payloads either and then it starts smelling like invasive to forkchoice.

**bridge-bot** 16:01
<potuz0> yep, we had a combination that would bound tighter the payload. Those numbers were mostly placeholders, my rationale was that I am not sure how much "byte data" becomes a problem for the next proposer to include in his block if it is forced to send larger blocks (re @mikeneuder: if e.g., 17,  21k gas  transactions are being censored)

**bridge-bot** 16:02
<potuz0> wasn't sure if this could be an attack vector

**bridge-bot** 16:02
<fradamt> (sidenote: I am leaving now for vacation and will only sporadically check here for the next 12 days)

**bridge-bot** 16:03
<fradamt> (fwiw decoupled seems simpler to me)

**bridge-bot** 16:04
<potuz0> before you go, a quick comment, the edge case you mention is pretty weird still: you wouldn't consider the parent for head normally since it has no il available, so why would you even need to reorg the incoming block? (re @fradamt: (sidenote: I am leaving now for vacation and will only sporadically check here for the next 12 days))

**bridge-bot** 16:05
<mikeneuder> he is on a plane lol

**bridge-bot** 16:05
<mikeneuder> bye bye king fra

**bridge-bot** 16:05
<potuz0> lol

**bridge-bot** 16:05
<potuz0> enjoy vacations Francesco

**bridge-bot** 16:05
<terencechain> Have fun francesco!

**bridge-bot** 16:08
<fradamt> Yeah I think you shouldn't consider reorging to the parent (re @potuz0: before you go, a quick comment, the edge case you mention is pretty weird still: you wouldn't consider the parent for head normally since it has no il available, so why would you even need to reorg the incoming block?)

**bridge-bot** 16:09
<fradamt> You shouldn't mark the parent has having IL available because it has a valid child

**bridge-bot** 16:09
<fradamt> But you can consider the child to be ok

**bridge-bot** 16:09
<potuz0> yeah ok, so we are on the same boat here

**bridge-bot** 16:09
<fradamt> Ok

**bridge-bot** 16:09
<fradamt> Bye!

**bridge-bot** 16:09
<potuz0> enjoy

**bridge-bot** 16:10
<mikeneuder> ok i have all the links in place in https://notes.ethereum.org/@mikeneuder/il-poc-spec. just need to remember how to avoid the chain[-1] ref in the EELS spec

**rjected** 16:21
seems fairly easy, you just iterate through the parent+current block

**bridge-bot** 18:20
<fradamt> Danny didn't  really like this and preferred something like storing the transaction addresses in the state, to not introduce extra dependencies on the parent in the state transition

**bridge-bot** 18:23
<fradamt> See here for an attempt at doing this: https://github.com/ethereum/execution-specs/compare/master...fradamt:execution-specs:eip-7547

**bridge-bot** 18:38
<potuz0> Yeah with this I agree, but still the issue is if it's worth to have an endpoint in the EL to retrieve it from the last block and the contract vs complicating forkchoice to avoid the reorg (re @fradamt: Danny didn't  really like this and preferred something like storing the transaction addresses in the state, to not introduce extra dependencies on the parent in the state transition)


### 2024-03-09

**bridge-bot** 02:54
<dapplion> Can inclusion lists include blob transactions? If so, the IL will include the networking serialization with the sidecar?

**bridge-bot** 03:06
<terencechain> No blob transaction at this moment (re @dapplion: Can inclusion lists include blob transactions? If so, the IL will include the networking serialization with the sidecar?)

**bridge-bot** 03:21
<dapplion> This should inform the coupling or not debate, if ILs will include blob txs in the future having to redesign the implementation is suboptimal. If Ethereum moves to being a settlment layer, ILs should cover blob transactiona (re @terencechain: No blob transaction at this moment)

**bridge-bot** 03:23
<fradamt> I don't think they ever can

**bridge-bot** 03:24
<fradamt> Blob CR will need something else

**bridge-bot** 03:24
<terencechain> This is why I've been anti raising call data cost for this exact reason

**bridge-bot** 06:44
<nero_eth> That doesn't make sense, imo. Censoring is binary, costs not.
If you're censored from using blobs, the costs of using calldata for DA should be only little more expensive but close to the blob costs.

Also, it's not obvious that a rollup would be sanctioned in the next, say 2 years (we don't even have privacy rollups live yet).
Finally, with a 3m gas limit on the IL, it makes no sense for rollups. 1MB rollup data costs ~16 mio gas. All rollups together, could maximally post ~183 kb per slot, filling the IL with one txs. (re @terencechain: This is why I've been anti raising call data cost for this exact reason)

**bridge-bot** 06:54
<nero_eth> I agree with the importantce to have CR for blobs though

**bridge-bot** 10:05
<potuz0> I think the risk of censoring blobs from rollups is not regulatory but simply it may be lucrative for the censor. (re @nero_eth: That doesn't make sense, imo. Censoring is binary, costs not.
If you're censored from using blobs, the costs of using calldata for DA should be only little more expensive but close to the blob costs.

Also, it's not obvious that a rollup would be sanctioned in the next, say 2 years (we don't even have privacy rollups live yet).
Finally, with a 3m gas limit on the IL, it makes no sense for rollups. 1MB rollup data costs ~16 mio gas. All rollups together, could maximally post ~183 kb per slot, filling the IL with one txs.)

**bridge-bot** 13:38
<nero_eth> Yeah, I agree. Though, if that's the case, why would a validator/builder put it on his IL and risk being reorged without economic incentives. (re @potuz0: I think the risk of censoring blobs from rollups is not regulatory but simply it may be lucrative for the censor.)

**bridge-bot** 16:54
<terencechain> <@750824368438771842> I looked at the specs again. I think we are 90% there. Thanks for putting everything together. Some notes:

- We're lacking the fork choice component, as previously discussed by Francesco and potuz. A leaf fork choice node cannot be considered viable for the head if the IL is unavailable. However, we could import the block into the fork choice store.
- Regarding gossip block validation, should we be more cautious with cases like (block, IL1) and (block, IL2)? Currently, if they share the same slot and proposer index, they're disregarded. Although importing them might not be the best approach, should we consider re-gossiping to other peers? My concern lies with potential DDoS risks

**bridge-bot** 17:44
<mikeneuder> nice! pulled that state storage stuff from that pr (re @fradamt: See here for an attempt at doing this: https://github.com/ethereum/execution-specs/compare/master...fradamt:execution-specs:eip-7547)

**bridge-bot** 17:44
<mikeneuder> updated https://notes.ethereum.org/@mikeneuder/il-poc-spec

**bridge-bot** 17:45
<mikeneuder> re: "- We're lacking the fork choice component, as previously discussed by Francesco and potuz. A leaf fork choice node cannot be considered viable for the head if the IL is unavailable. However, we could import the block into the fork choice store.”

does the paired gossip not address this? wouldn’t the p2p rejct it if the IL is unavailable.

**bridge-bot** 17:47
<mikeneuder> re: “- Regarding gossip block validation, should we be more cautious with cases like (block, IL1) and (block, IL2)? Currently, if they share the same slot and proposer index, they're disregarded. Although importing them might not be the best approach, should we consider re-gossiping to other peers? My concern lies with potential DDoS risks”

for the PoC spec, i think just ignoring the (block,IL2) seems fine right? in my mind the is equivalent to receiving the same block from multiple peers today. in that case it is not rebroadcast right ?

**bridge-bot** 17:50
<terencechain> I think the correct thing is to ignore. Just wanted to double check. If yes then we should be good. Maybe we need to check libp2p internal to be 100% but that's not POC-urgent

**bridge-bot** 17:50
<terencechain> Another question regarding execution-spec before I sign off...
At `n-2`: My tx `A` lands in IL
At `n-1`: My tx `B` lands in IL, and the previous tx `A `lands in the execution block
At `n`: My tx `B` should land in the execution block as a validity condition but as currently stated in the execution spec, it will get filtered out because `A` is included in the previous block (same address) therefore it's no longer a validity condition. 

I think this is a bug?

**bridge-bot** 17:53
<mikeneuder> thinking through this… if txn A and B have same nonce, we have. 
- slot n-1 block must contain txn A 
- slot n-1 IL summary will contain a from address and txn B 
- slot n-1 summary entry will be satisfied by txn A.
- txn B is discarded

i think it still works, no?

**bridge-bot** 18:07
<terencechain> Oh the question is more assuming they are different nounces. Can A be included in n-1 and B be included in n? Not sure they can by looking at the exec-spec

**bridge-bot** 18:10
<mikeneuder> ok if they are different nonces, then ya i guess txn B summary could appear to be satisfied by txn A

**bridge-bot** 18:11
<mikeneuder> maybe the summary entry should also commit to the nonce in that case

**bridge-bot** 18:11
<mikeneuder> hmm ill think more on this

**bridge-bot** 21:12
<mikeneuder> howdy :D wrote up a very short doc called “The case for ILECTRA” https://notes.ethereum.org/@mikeneuder/the-case-for-ilectra

would love any comments!

**bridge-bot** 22:21
<rolfyone> clever name lol (re @mikeneuder: howdy :D wrote up a very short doc called “The case for ILECTRA” https://notes.ethereum.org/@mikeneuder/the-case-for-ilectra

would love any comments!)


### 2024-03-10

**bridge-bot** 02:29
<dapplion> Good read! I would like if you can add points discussing:
- which parties will actually fill the ILs with censored transactions? Can your coinbases use them? Otherwise which% of the val set will use them
- what's the risk of ILs devolving into a IL-boost market? Again what percent of the val set would use them properly in that case? 
- based on the answers above, what's the delta in blocks with non censoring block space compared to today will ocasional self building (re @mikeneuder: howdy :D wrote up a very short doc called “The case for ILECTRA” https://notes.ethereum.org/@mikeneuder/the-case-for-ilectra

would love any comments!)

**bridge-bot** 07:10
<nero_eth> Great doc, I left a few comments.
I personally like the phrasing of ILs as an extension to PBS that re-balances the incentives for non-censoring vs. censoring parties. Currently, if I don't want to participate in censorship, I must do local block building. With ILs, I can finally make MEV profits without worsening censorship. Thus, it's basically improving the status quo for non-mevboost users, finally putting them into a adequate position in terms of profitability. (re @mikeneuder: howdy :D wrote up a very short doc called “The case for ILECTRA” https://notes.ethereum.org/@mikeneuder/the-case-for-ilectra

would love any comments!)

**potuz** 11:29
The transaction B cannot be included in the IL because the IL would not pass validation: we check the execution of B before the execution of N-1, and B cannot be executed at this time

**bridge-bot** 12:47
<mikeneuder> ah right nice! bc the nonce would be out of order. (re @InclusionList_bot: <potuz> [reply]: The transaction B cannot be included in the IL because the IL would not pass validation: we check the execution of B before the execution of N-1, and B cannot be executed at this time)

**bridge-bot** 12:47
<mikeneuder> neat :D

**terencechain** 13:31
Makes sense. That should be part of the execution spec

**bridge-bot** 14:22
<potuz0> oh lol we're having these conversations in parallel, no this is not part of the execution spec

**bridge-bot** 14:23
<potuz0> this is the fact that you call `notify_NewInclusionList` before `notify_NewPayload`

**bridge-bot** 14:25
<potuz0> I haven't read the spec still, but definitely this was the ordering in my ePBS one

**bridge-bot** 14:36
<terencechain> Agree. We should reference the execution api calls in the block processing spec

**bridge-bot** 15:05
<terencechain> The behavior of how to verify an IL from EL's perspective. Where should that be spec'ed?

**bridge-bot** 15:26
<potuz0> That's in the execution spec

**bridge-bot** 15:32
<terencechain> You just said it's not 😂 (re @potuz0: oh lol we're having these conversations in parallel, no this is not part of the execution spec)

**bridge-bot** 15:34
<potuz0> These are divergent things

**bridge-bot** 15:36
<potuz0> The fact that the CL validation needs to notify the IL before the payload is part of consensus Blockchain package (forkchoice + Blockchain in ePBS) is what solves the question you raised yesterday.

**bridge-bot** 15:37
<potuz0> The logic of how to validate the IL based on the head state for the EL is part of the execution spec, but that's irrelevant for the problem raised of the tx B not being included


### 2024-03-11

**pawandhananjay** 14:18
Heyo 👋  just started looking into implementing ILs for lighthouse. 
Was going through this https://ethresear.ch/t/no-free-lunch-a-new-inclusion-list-design/16389#h-2-core-mechanics-3
I don't understand what the 3rd entry satisfaction condition does 
> 3. the gas remaining (i.e., the block.gasLimit minus gas used) in the slot n+1 payload is less than the gasLimit.

**mariusvanderwijden** 14:20
<@1000001410538151996> and I are also looking into implementing it in LH-Geth

**potuz** 14:22
I think this is pretty outdated, we are alloting dedicated gas space for the IL now

**tbenr** 14:22
WIP on teku too

**pawandhananjay** 14:23
yeah gonna be collaborating with daniel 🙂 i'm just reading up right now, he already started implementing stuff

**mariusvanderwijden** 14:23
Ah nice, I started implementing the endpoints for geth here: https://github.com/MariusVanDerWijden/go-ethereum/tree/7547-exp

**terencechain** 14:23
We are working on it from Prysm side. More from ePBS's perspective but can be extracted to a standalone IL branch if needed

**pawandhananjay** 14:24
ohh this was before we had dedicated gas space for ILs, then it makes sense.

**bridge-bot** 15:39
<mikeneuder> Forwarded from mikeneuder: https://notes.ethereum.org/@mikeneuder/il-poc-spec

**bridge-bot** 15:39
<mikeneuder> this is what im iterating on as the minimal spec for the poc!

**bridge-bot** 15:40
<mikeneuder> think its getting close! will be making a small update tonight

**bridge-bot** 15:40
<mikeneuder> ya this is pretty old, but the theme is mostly the same! (re @InclusionList_bot: <pawandhananjay> Heyo 👋  just started looking into implementing ILs for lighthouse. 
Was going through this https://ethresear.ch/t/no-free-lunch-a-new-inclusion-list-design/16389#h-2-core-mechanics-3
I don't understand what the 3rd entry satisfaction condition does 
> 3. the gas remaining (i.e., the block.gasLimit minus gas used) in the slot n+1 payload is less than the gasLimit.)

**danielknopik** 15:45
hey mike, short question regarding these specs: `engine_newInclusionListV1` takes an `inclusionListSummary` as argument, which is an array of `InclusionListEntryV1`, which consists of an `address` and the `gasLimit`. However, the consensus specs seem to define the summary as only the `address`. Is that correct?

**bridge-bot** 16:59
<potuz0> That's also outdated (re @InclusionList_bot: <danielknopik> [reply]: hey mike, short question regarding these specs: `engine_newInclusionListV1` takes an `inclusionListSummary` as argument, which is an array of `InclusionListEntryV1`, which consists of an `address` and the `gasLimit`. However, the consensus specs seem to define the summary as only the `address`. Is that correct?)

**bridge-bot** 16:59
<potuz0> The summary should be just a list of addresses

**bridge-bot** 18:30
<gr3999> we will also start implementing the IL spec tomorrow onwards

**bridge-bot** 18:34
<gr3999> are we doing IL POC on top of 6110/7002, or just standalone?

**bridge-bot** 18:49
<terencechain> I think the plan is to do this standalone, we have not commited this to Electra yet

**bridge-bot** 18:51
<gr3999> ok super, any EL impl which has this already going?

**danielknopik** 19:25
Marius is working on geth


### 2024-03-12

**bridge-bot** 15:19
<vb271828> Heretical shower thought:

If we have blobs, and we have this EIP to increase calldata gas costs a lot https://ethereum-magicians.org/t/eip-7623-increase-calldata-cost/18647/6?u=nerolation , is free DA even that big a deal? We could dump the no-free-DA desideratum to considerably simplify things

**bridge-bot** 15:23
<vb271828> to get into an IL, a tx needs to be valid, so you can at most get 2x DA savings? a bad deal esp with blobs and more expensive calldata

**bridge-bot** 15:26
<vb271828> you can even add gas cost rules that make the tx pay for the gas

**bridge-bot** 15:26
<vb271828> Have we tried going down that path? Especially with some of these "mandatory-inclusion IL" ideas

**rjected** 15:27
iirc that's what the IL poc spec is proposing

**rjected** 15:27
unconditional inclusion lists

**bridge-bot** 15:28
<vb271828> right

**bridge-bot** 15:28
<vb271828> so I'm wondering if all these things together let us dump the no-free-DA desideratum

**rjected** 15:29
seems reasonable to me, idt it's too heretical

**bridge-bot** 15:31
<vb271828> heretical because half the conceptual complexity of the proposal comes from the weird sidecar design 😁

**bridge-bot** 15:33
<potuz0> I think having a sidecar is good for other reasons. It allows for better pipelining broadcasting the IL before the slot and using the EL to validate it in the dead part of the slot, so I'd expect that the increase in complexity due to the non free DA thing is only related to the existence of the summary, which I'd say is minor

**bridge-bot** 15:34
<vb271828> hmmm

**bridge-bot** 15:35
<vb271828> but in exec tickets every second slot is an exec slot so do we really need pipelining if we put ILs into the consensus slots?

**bridge-bot** 15:36
<potuz0> I'm thinking in ePBS which is similar in this regard and it's still good to have the CL validation decoupled from the IL validation

**bridge-bot** 15:38
<potuz0> And another advantage of the current design is that it doesn't really open a good (trustless) market for IL inclusion

**tbenr** 16:46
question: on the engine API spec i see gasLimit in `InclusionListEntryV1`, but I don't see gasLimit in the CL datastructures. What am I missing?

**terencechain** 16:47
I dont think the engine API spec is updated

**bridge-bot** 16:47
<potuz0> Take a look a little above, those specs seem a bit outdated, the summary should be just a list of addresses (re @InclusionList_bot: <tbenr> question: on the engine API spec i see gasLimit in `InclusionListEntryV1`, but I don't see gasLimit in the CL datastructures. What am I missing?)

**bridge-bot** 16:53
<tbenr> ok great

**bridge-bot** 16:57
<mikeneuder> it feels like we do need to commit to the gas limit though right ? in order to ensure that the IL txns don’t exceed some threshold (re @InclusionList_bot: <danielknopik> [reply]: hey mike, short question regarding these specs: `engine_newInclusionListV1` takes an `inclusionListSummary` as argument, which is an array of `InclusionListEntryV1`, which consists of an `address` and the `gasLimit`. However, the consensus specs seem to define the summary as only the `address`. Is that correct?)

**bridge-bot** 17:00
<mikeneuder> looking at the spec ya i see what you are saying with the mistmatch 

this is the CL spec
[attachment: file_8.jpg]

**bridge-bot** 17:00
<potuz0> I think the EL can check this directly from the IL doesn't it? I agree that it becomes a little trickier with the next block when the builder actually includes the txs but as long as the total gas limit counts for the block then it's fine (re @mikeneuder: it feels like we do need to commit to the gas limit though right ? in order to ensure that the IL txns don’t exceed some threshold)

**bridge-bot** 17:00
<mikeneuder> and exec API has gas limit
[attachment: file_9.jpg]

**bridge-bot** 17:01
<mikeneuder> ya i guess the EL can look at the list of txns to confirm it is below (re @potuz0: I think the EL can check this directly from the IL doesn't it? I agree that it becomes a little trickier with the next block when the builder actually includes the txs but as long as the total gas limit counts for the block then it's fine)

**bridge-bot** 17:01
<potuz0> Right, this doesn't forbid the builder from including beefier txs if he has some, but I don't see anything wrong with this

**bridge-bot** 17:02
<mikeneuder> and the next block gas is extended by the amount of gas in the IL txns, that happens in the EELS spec
[attachment: Screen_Shot_2024-03-12_at_11.01.57_AM.png]

**bridge-bot** 17:02
<mikeneuder> cool! let me update the engine API spec. (re @potuz0: Right, this doesn't forbid the builder from including beefier txs if he has some, but I don't see anything wrong with this)

**bridge-bot** 17:02
<tbenr> don't we suggest the gasLimit from the validator registration, though? (re @potuz0: Right, this doesn't forbid the builder from including beefier txs if he has some, but I don't see anything wrong with this)

**bridge-bot** 17:02
<mikeneuder> i saw all your comments @terencechain! ty :D responding to them now

**bridge-bot** 17:02
<mikeneuder> thats in the relay api (re @tbenr: don't we suggest the gasLimit from the validator registration, though?)

**bridge-bot** 17:03
<tbenr> yes, thinking about that

**bridge-bot** 17:03
<mikeneuder> gotcha, just focusing on CL, EELS, and engine specs right now

**bridge-bot** 17:03
<potuz0> Yes, but the issue would be to put out a block with 20M of gas consumption and 10 from the IL, I don't see anything wrong though (re @tbenr: don't we suggest the gasLimit from the validator registration, though?)

**bridge-bot** 17:05
<tbenr> ah yes, IL will be subject to the cumulative gas limit (the one we are currently suggesting)

**bridge-bot** 17:06
<tbenr> so I'll go for removing gasLimit on the engine api side

**bridge-bot** 17:23
<mikeneuder> ok here is a commit: https://github.com/michaelneuder/execution-apis/pull/1/commits/c9d90d2db8646129bfb285fad85a34fe831162a1

this has some additional checks specified based on some feedback from Marius

**bridge-bot** 17:45
<mikeneuder> ok addressed all open comments on the PRs, made small updates, and tweaked the descriptions. now: https://notes.ethereum.org/@mikeneuder/il-poc-spec should be fresh and links to 3 spec PRs.

happy to get any more comments! also let me know what else i can do to help the implementation PoC efforts.

**bridge-bot** 18:06
<tbenr> I think i can have a kind of working branch in 1-2 days (depends by dencun on mainnet:) )

**bridge-bot** 18:12
<tbenr> Ah one question, do we need to enforce a particular sequence of newIL and newPayload engine calls. I guess they are independent

**bridge-bot** 18:14
<tbenr> Or newPayload strongly before newIL?

**bridge-bot** 18:14
<terencechain> Need to call newIL before newPayload or you can run into this case

https://t.me/c/2129551898/1415

**bridge-bot** 18:14
<terencechain> that needs to specified in the beacon chain spec

**bridge-bot** 18:15
<tbenr> Oh.. ok.. call and wait response i guess

**bridge-bot** 18:18
<mikeneuder> let me tweak that (re @terencechain: that needs to specified in the beacon chain spec)

**bridge-bot** 18:24
<mikeneuder> king (re @tbenr: I think i can have a kind of working branch in 1-2 days (depends by dencun on mainnet:) ))

**bridge-bot** 18:24
<mikeneuder> actually my latest commit kinda already covers this in `validator.md` (re @terencechain: that needs to specified in the beacon chain spec)

**bridge-bot** 18:24
<mikeneuder> https://github.com/ethereum/consensus-specs/pull/3617/commits/8970f6b6af3f74a8a7abec298f37cd1e7af220ad

**bridge-bot** 18:26
<mikeneuder> might need something in “process_execution_payload”, because we explicitly call “execution_engine.verify_and_notify_new_payload” there…

**bridge-bot** 18:34
<mikeneuder> hmm actually it doesn’t feel like it belongs in `process_execution_payload`, because the IL verification should happen before that function is called. i am going to leave it in the validator.md as is.

**bridge-bot** 18:35
<potuz0> how can you specify this in validator.md? (re @mikeneuder: actually my latest commit kinda already covers this in validator.md)

**bridge-bot** 18:36
<potuz0> This is part of block processing, why would it have anything to do with the honest validator behavior? (re @mikeneuder: hmm actually it doesn’t feel like it belongs in process_execution_payload, because the IL verification should happen before that function is called. i am going to leave it in the validator.md as is.)

**bridge-bot** 18:37
<potuz0> The most natural place for the call to `notify_NewInclusionList` would be in forkchoice, as a handler for this receipt

**bridge-bot** 18:37
<potuz0> and you just need to add in forkchoice another handler to `on_block` that checks that you have a valid IL, therefore you have already called

**bridge-bot** 18:39
<potuz0> There is a caveat in what we talked with Francesco the other day that it makes sense to allow blocks to be processed even if you didn't call to check if there was a valid IL, but anyway... but that can easily be a note in forkchoice

**bridge-bot** 18:44
<mikeneuder> well the honest validator would ensure that there is a valid IL before validating the block. that was my thinking (re @potuz0: This is part of block processing, why would it have anything to do with the honest validator behavior?)

**bridge-bot** 18:45
<mikeneuder> just feels like the IL verification should happen outside of the process_execution_payload function, which it seems like you agree with in the fork-choice.md being the right place! (re @potuz0: This is part of block processing, why would it have anything to do with the honest validator behavior?)

**bridge-bot** 18:45
<mikeneuder> will take a swing at that now (re @potuz0: and you just need to add in forkchoice another handler to on_block that checks that you have a valid IL, therefore you have already called)

**bridge-bot** 18:46
<mikeneuder> this is where the bundling seems to simplify things right ? (re @potuz0: There is a caveat in what we talked with Francesco the other day that it makes sense to allow blocks to be processed even if you didn't call to check if there was a valid IL, but anyway... but that can easily be a note in forkchoice)

**bridge-bot** 18:46
<potuz0> handlers are typically in forkchoice, these are currently on_attestation and on_block, I'd say we need to keep the handlers there. Also because the handler itself has non-trivial Python code (re @mikeneuder: well the honest validator would ensure that there is a valid IL before validating the block. that was my thinking)

**bridge-bot** 18:46
<mikeneuder> like “on_block” can be modified to check the IL validity

**bridge-bot** 18:46
<potuz0> the handler for notify_NewInclusionList needs to verify the signature and a couple of lists lengths and then forward to the EL

**bridge-bot** 18:47
<potuz0> and on_block IMO should probably not check for the IL validity but we should add the boolean to forkchoice

**bridge-bot** 18:47
<potuz0> so notify_NewInclusionList sets this boolean and that's it, we then later filter on this boolean

**bridge-bot** 18:48
<potuz0> also `notify_NewOnlcusionList` should check for the parent blockhash. Where is the current spec to check if you guys added these structures to the IL message itself?

**bridge-bot** 18:49
<mikeneuder> discussing with Marius and another thing that feels like might need adding is the header of the block that the IL validity will be run against!

**bridge-bot** 18:49
<mikeneuder> haha was just typing that message (re @potuz0: also notify_NewOnlcusionList should check for the parent blockhash. Where is the current spec to check if you guys added these structures to the IL message itself?)

**bridge-bot** 18:49
<potuz0> ok, here's my function to verify on forkchoice:

**bridge-bot** 18:49
<mikeneuder> added the parent hash to the IL message ? (re @potuz0: also notify_NewOnlcusionList should check for the parent blockhash. Where is the current spec to check if you guys added these structures to the IL message itself?)

**bridge-bot** 18:50
<potuz0> https://github.com/potuz/consensus-specs/pull/1/files#diff-0ddcf2b547224115db60b4f4a12b05185c6647ea81de9b65303c6e49ecf17b2cR95-R147

**bridge-bot** 18:50
<potuz0> These have changed in your newer design, but the list of checks should not have changed much

**bridge-bot** 18:51
<mikeneuder> the engine API should have the parent blockhash that the IL needs to be checked against, right ?

**bridge-bot** 18:52
<mikeneuder> and when is “verify_inclusion_list” called in your version ? (re @potuz0: https://github.com/potuz/consensus-specs/pull/1/files#diff-0ddcf2b547224115db60b4f4a12b05185c6647ea81de9b65303c6e49ecf17b2cR95-R147)

**bridge-bot** 18:52
<potuz0> Yes, the way I was doing this in that PR is to send it from the current state

**bridge-bot** 18:52
<potuz0> > `   parent_block_hash = state.latest_execution_payload_header.block_hash)`

**bridge-bot** 18:52
<mikeneuder>
[attachment: file_11.jpg]

**bridge-bot** 18:52
<mikeneuder> ah nice

**bridge-bot** 18:54
<mikeneuder> this is called `on_inclusion_list`? but if we are bundling the message, then could it just be called `on_block` (re @mikeneuder: and when is “verify_inclusion_list” called in your version ?)

**bridge-bot** 18:54
<potuz0> In my version I had a context specific function that retrieves the inclusion list: `retrieve_inclusion_list` and gets it right before returning from `is_inclusion_list_available` but there's no need to go with that design (re @mikeneuder: and when is “verify_inclusion_list” called in your version ?)

**bridge-bot** 18:55
<potuz0> correct, if you go with `on_block` then you'd go with the design as of my PR: you keep the IL and then you retrieve it as above in the `on_block` path (re @mikeneuder: this is called on_inclusion_list? but if we are bundling the message, then could it just be called on_block)

**bridge-bot** 18:56
<potuz0>
[attachment: file_12.jpg]

**bridge-bot** 18:56
<potuz0> this is in on_block in my PR

**bridge-bot** 18:56
<potuz0> that ultimately calls the paths above

**bridge-bot** 18:57
<potuz0> you can change that to instead of verifying, just setting the boolean and continue

**bridge-bot** 18:57
<mikeneuder> sick ya perfect

**bridge-bot** 18:59
<potuz0> FWIW, I'm working on a minimal spec for ePBS that only includes ePBS + ILs so that it's more readable than my current one. I'm stuck in forkchoice at the moment on how to correctly implement (block, slot) with payload boosts, but should be ready soonish

**bridge-bot** 18:59
<mikeneuder> actually i like verifying on_block. ill do that

**bridge-bot** 19:53
<mikeneuder> ok here is the commit for that: https://github.com/ethereum/consensus-specs/pull/3617/commits/d25b5d6b8914d233d097befb75b26e05d82aa083

**bridge-bot** 21:49
<mikeneuder> hmm we use the entry gas limit thing in the EELS spec too.
[attachment: file_13.jpg]

**bridge-bot** 21:49
<mikeneuder> https://github.com/michaelneuder/execution-specs/pull/1/files

**bridge-bot** 21:49
<mikeneuder> let me see if i can get that from the txns themselves

**bridge-bot** 21:59
<mikeneuder> one fix in the EELS spec, removing the gas limit from the summary: https://github.com/michaelneuder/execution-specs/pull/1/commits/42e247c9507e36331e387e9a3440266bf833e3e8

**bridge-bot** 22:00
<mikeneuder> little janky, but just an idea to avoid the unnecessary data

**bridge-bot** 22:50
<mikeneuder> might go thru and get rid of all the “Entry” data types and just replace them with “Address”. just cleaner and no need for a single item struct lol

**bridge-bot** 23:01
<potuz0> yes, the summary better be a straight list of addresses, I'm doing that in the cleaned up version for ePBS, hopefully we're not doing very different things lol

**bridge-bot** 23:01
<potuz0> So just for clarity, SSZ type should be List[ExecutionAddress, MAX_TX_PER_PAYLOAD]

**bridge-bot** 23:06
<mikeneuder> i made the commits but they arent showing up in the prs yet lol :D

**bridge-bot** 23:06
<mikeneuder> wouldnt this be MAX_TX_PER_IL ? (re @potuz0: So just for clarity, SSZ type should be List[ExecutionAddress, MAX_TX_PER_PAYLOAD])

**bridge-bot** 23:06
<mikeneuder> or similar

**bridge-bot** 23:07
<potuz0> yeah sorry, that's right

**bridge-bot** 23:07
<potuz0> whatever I had at 16 previously :)

**bridge-bot** 23:07
<mikeneuder> im still leaving mine at 143 b/c i like the number

**bridge-bot** 23:07
<potuz0> 143 is not a valid limit

**bridge-bot** 23:08
<potuz0> so please put that  to 256 at the least

**bridge-bot** 23:08
<mikeneuder> lol invalid b/c not a power of 2?

**bridge-bot** 23:08
<potuz0> yes, we hash things as binary merkle trees

**bridge-bot** 23:08
<mikeneuder> mk ill make it 256


### 2024-03-13

**pintail_xyz** 00:04
Hey <@750824368438771842> thanks for all your work on ILs. Apologies if you've already been over this a lot, but what's the rationale behind the 3M gas limit for ILs? I would have thought it would be beneficial to give the IL the full 30M gas to allow proposers to treat it as a template block and maximise their chances of picking up tips for any tx omitted by the builder.

**bridge-bot** 00:05
<potuz0> Proposers of ILs do not get a single dime from it (re @InclusionList_bot: <pintail_xyz> Hey <@750824368438771842> thanks for all your work on ILs. Apologies if you've already been over this a lot, but what's the rationale behind the 3M gas limit for ILs? I would have thought it would be beneficial to give the IL the full 30M gas to allow proposers to treat it as a template block and maximise their chances of picking up tips for any tx omitted by the builder.)

**pintail_xyz** 00:12
Oh perhaps I'm thinking about a previous version... I thought proposers were to receive the tips from any transactions they force include into the N+1 block. Is there a reason why this is not the case?

**bridge-bot** 00:13
<potuz0> Because this is not incentive aligned, that would make it so that proposers would be rationally inclined to include MEV transactions instead of censored ones

**pintail_xyz** 00:16
Except of course the MEV transactions will be included by the builder anyway so the proposer will never see that tip (except whatever the builder passes on to them). On the other hand, transactions prone to censorship will likely pay a higher tip, so it would be incentive aligned for that to go to the proposer that puts them in the IL

**potuz** 00:17
This is someone else's block, if you can stuff it in completely then every proposer will be sending 30M ILs trying to stuff as much as possible from the next block

**pintail_xyz** 00:18
If there's 30M gas worth of transactions available to pay basefee+12.5% then they should be included!

**potuz** 00:19
This quickly devolves into a market where the proposer simply uses MEV-boost like auctions to auction out it's IL

**potuz** 00:19
Since the block has now zero space

**potuz** 00:19
since every proposer can fill it out in the previous slot

**pintail_xyz** 00:19
That would be a transient thing during demand spikes

**potuz** 00:20
Not really, every proposer will try to fill entirely the next slot every single slot, as much as it can

**pintail_xyz** 00:21
Sure but the proposer won't be able to because the vast majority of the time there simply aren't 30M gas worth of tx in the mempool at basefee+12.5%

**potuz** 00:21
Your argument is that if there is no demand then we won't have 30M blocks, may be true, but still, the builder's space is either zero (because everything is already filled by the previous proposer) or just private order flows, in which case anyway the proposer of the previous slot could've auctioned it off and be safer since that is surely included

**pintail_xyz** 00:22
In fact the entire mempool is normally included in the current block, so all the proposer gets is whatever the builder leaves out, as intended

**pintail_xyz** 00:32
Not sure it would help to sketch this out in a diagram or something but basically my argument is that the builder will include whatever they don't want to censor, so most of the IL is redundant. We don't want proposers to have to do anything complex to identify transactions to put in the IL. They should just put all valid transactions into the IL, most of which will be captured by the builder for block N. But if some transactions are omitted by the builder and therefore forced into block N+1 by the IL then the IL proposer should be rewarded for that, using the tips from those transactions.

**bridge-bot** 01:02
<potuz0> I honestly don't understand why do you think this is better when it's doubling the block size for no reason (every proposer will stuff in the IL everything it sees) in the happy case and it will result in secondary market of ILs in the unhappy one

**bridge-bot** 02:06
<mikeneuder> ya i see what you are saying! (re @InclusionList_bot: <pintail_xyz> Not sure it would help to sketch this out in a diagram or something but basically my argument is that the builder will include whatever they don't want to censor, so most of the IL is redundant. We don't want proposers to have to do anything complex to identify transactions to put in the IL. They should just put all valid transactions into the IL, most of which will be captured by the builder for block N. But if some transactions are omitted by the builder and therefore forced into block N+1 by the IL then the IL proposer should be rewarded for that, using the tips from those transactions.)

**bridge-bot** 02:07
<mikeneuder> the way the spec is written, the proposer for slot n who constructs the IL doesn’t get the tip from the transactions that get included in slot n+1 (re @InclusionList_bot: <pintail_xyz> Not sure it would help to sketch this out in a diagram or something but basically my argument is that the builder will include whatever they don't want to censor, so most of the IL is redundant. We don't want proposers to have to do anything complex to identify transactions to put in the IL. They should just put all valid transactions into the IL, most of which will be captured by the builder for block N. But if some transactions are omitted by the builder and therefore forced into block N+1 by the IL then the IL proposer should be rewarded for that, using the tips from those transactions.)

**bridge-bot** 02:08
<mikeneuder> (i agree that would be a cool way to incentivize usage, but it makes things much more complex)

**bridge-bot** 02:09
<mikeneuder> i was thinking about the full 30mm IL size too actually. or you could just make it 15mm (the target block size). i think potuz is trying to argue that higher gas limit increases the MEV-ability of an IL, but i dont think i agree (re @InclusionList_bot: <pintail_xyz> Not sure it would help to sketch this out in a diagram or something but basically my argument is that the builder will include whatever they don't want to censor, so most of the IL is redundant. We don't want proposers to have to do anything complex to identify transactions to put in the IL. They should just put all valid transactions into the IL, most of which will be captured by the builder for block N. But if some transactions are omitted by the builder and therefore forced into block N+1 by the IL then the IL proposer should be rewarded for that, using the tips from those transactions.)

**bridge-bot** 02:09
<mikeneuder> if anything it seems like the higher IL size makes it so the space is more plentiful and thus less desirable

**bridge-bot** 02:10
<mikeneuder> i also totally agree pintail that deciding which transactions go in the IL seems like a bad thing. for the PoC i think its nice to bound it smaller, but especially with the max block size reduction from toni and vitaliks new EIP, i think id support a 15mm gas limit on the IL

**bridge-bot** 02:11
<mikeneuder> https://ethresear.ch/t/on-increasing-the-block-gas-limit/18567

**bridge-bot** 02:11
<mikeneuder> ^ this is the thing that reduces the max size of a block by adjusting the fees of CALLDATA

**pintail_xyz** 04:47
Thanks <@750824368438771842> and <@755590043632140352> . I guess it's also worth pointing out that a larger IL gas limit size isn't the same as a gas limit increase in almost every sense - since every tx in the IL will be executed anyway as part of the normal part of block N or block N+1 there's no increase in state, history, or execution throughput. There may be some increase in network bandwidth depending how it's implemented. So I would still argue for maximum flexibility by giving the IL the full gas limit, but understand there may be other reasons (like bandwidth) for wishing to choose something lower.

**bridge-bot** 10:44
<potuz0> If we had same slot ILs this would make all the sense, but if we don't, I think this effectively doubles the block size

**bridge-bot** 10:57
<nero_eth> not really as only the summary makes it into the block, right?
In terms of "everything that gets propagated" (block + sidecars), I agree, yeah, but current block size should only be increased by the summary (with the txs separately in the sidecar)? (re @potuz0: If we had same slot ILs this would make all the sense, but if we don't, I think this effectively doubles the block size)

**bridge-bot** 10:59
<potuz0> I meant each slot we will have to propagate the full IL only to see most of it again propagated with the block itself

**bridge-bot** 11:00
<potuz0> That effectively doubles the size. If we went with bundling the IL with the block it would literally be in the block

**bridge-bot** 11:03
<nero_eth> Ah yeah, agree.

**bridge-bot** 11:04
<nero_eth> are there any other limits? e.g. geth mempool limits tx to 125 kb. Could larger DA transaction be put in the IL?

**pintail_xyz** 11:36
It doesn't really double the block size because the vast bulk of the IL is duplicated and will therefore be stored efficiently.

**pintail_xyz** 11:36
So it will somewhat increase overall bandwidth usage but won't have any other impact

**bridge-bot** 11:39
<potuz0> Yes at all points I was referring to the amount of data that we need to broadcast per block, doubling it for no reason is a no go

**pintail_xyz** 11:44
It's not no reason though?

**pintail_xyz** 11:45
And it also doesn't change the bandwidth for attestations so overall the impact would be modest

**bridge-bot** 11:47
<potuz0> What do you mean, we already have meassured that including blobs make your block to be more likely to be reorged. So there's an expectation that builders either will get paid more or won't include blob txs. What you are suggesting makes the block for N to be heavier to process so again there is a tradeoff that needs to offset the delay in broadcasting with the corresponding likelihood to be reorged. 

If the overall gain from this is usage, then I say we first check if client defaults are not enough before doubling the block size (in the above sense).

**pintail_xyz** 12:10
To me it's important to create the simplest possible system and require the bare minimum from proposers. They shouldn't have to identify possibly-censored transactions in order to include them, an honestly acting proposer should be able to include all valid transactions from the mempool. It's all very well to suggest a half-way system as a starting point but of course that can become a Schelling point and then we get stuck with much less effective censorship resistance. Requiring lots of tinkering with ever more parameters is a recipe for failure

**pintail_xyz** 12:12
I'm interested to know how significant the reorg impact is. But for me censorship resistance is one of the most important properties, and the hardest to achieve, so I would prefer the strongest possible system be implemented

**bridge-bot** 12:41
<nero_eth> The impact is quite significant. One can observe a clear correlation between block size in bytes and the reorg probability (with blocks ranging between 0.1 - 0.6MB) on mainnet already. Also, one cannot really compress the plain transactions in the side car much more, at least not without introducing some new compression that replaces snappy. The worst case scenario would be including 1 big 2.8 MB (already compressed) transaction and also putting it on the IL. (re @InclusionList_bot: <pintail_xyz> I'm interested to know how significant the reorg impact is. But for me censorship resistance is one of the most important properties, and the hardest to achieve, so I would prefer the strongest possible system be implemented)

**bridge-bot** 12:44
<gr3999> Within the prescribed gas limit, what stops a proposer to do exactly as you said (re @InclusionList_bot: <pintail_xyz> I'm interested to know how significant the reorg impact is. But for me censorship resistance is one of the most important properties, and the hardest to achieve, so I would prefer the strongest possible system be implemented)

**bridge-bot** 13:09
<gr3999> Also have we decided on the treatment of blob txs ?

**mariusvanderwijden** 13:11
I skipped blob transactions in my prototype

**bridge-bot** 13:12
<potuz0> Blob transactions cannot be included

**bridge-bot** 15:03
<gr3999> also now that we don't wanna worry about DA, will the summary N be committed in block N? (reading the <@750824368438771842> 's IL spec hack MD) ? or have we not decided this yet

**bridge-bot** 15:05
<potuz0> Why is that? Afaik Vitalik was the only one that mentioned this (re @gr3999: also now that we don't wanna worry about DA, will the summary N be committed in block N? (reading the <@750824368438771842> 's IL spec hack MD) ? or have we not decided this yet)

**bridge-bot** 15:06
<gr3999> yea I got confused between stream of messages and wanted to confirm before i start coding it up

**terencechain** 19:51
The max gas limit per IL is a configuration parameter that can be tuned. I think it's safe to start with a maximally safe yet practical limit and observe and adapt. I do worry as the gas limit increases, there exists more incentive to open a secondary market for something like IL boost.

**pintail_xyz** 20:00
I would say that in MEV terms ILs have very little to offer. In the middle of demand spikes where the basefee is too low there will be brief period where there may be a premium for guaranteed inclusion in the N or N+1 block. But since all the IL gives you is inclusion in one of two blocks, and not any guaranteed ordering, there is no stat arb, front running, back running, sandwiching or liquidations or really any of the sources of MEV that make block building so valuable. I really don't see any value in complex strategies here - it just briefly degenerates into a first price auction, which is already what happens.

**pintail_xyz** 20:44
Actually I would add that this is an argument _for_ proposers receiving the tips for transactions that get forced into the N+1 block. If they don't receive those tips then they are more likely to attract out-of-band payments, circumventing the public fee market.

**bridge-bot** 20:55
<potuz0> I dislike this for all the reasons I mentioned above so won't repeat but I'll give you an argument against a small gas limit in case we go with the proposer getting the tips: it makes it linear cost in time to censor transactions. If we do go with proposers getting the tips then the IL has to be allowed to be the full block

**bridge-bot** 21:02
<mikeneuder> i agree with this honestly. even with a 3mm gas limit IL, we could still have the honest proposer build a smol “template block”. eg. greedily choose the top 3mm gas paying transactions, just to make the default simple and sticky (re @InclusionList_bot: <pintail_xyz> To me it's important to create the simplest possible system and require the bare minimum from proposers. They shouldn't have to identify possibly-censored transactions in order to include them, an honestly acting proposer should be able to include all valid transactions from the mempool. It's all very well to suggest a half-way system as a starting point but of course that can become a Schelling point and then we get stuck with much less effective censorship resistance. Requiring lots of tinkering with ever more parameters is a recipe for failure)

**bridge-bot** 21:03
<mikeneuder> totally agree with this. with tonis max block size decrease with a CALLDATA change, id be super curious to see if we could make the IL gas limit quite high (re @InclusionList_bot: <pintail_xyz> I'm interested to know how significant the reorg impact is. But for me censorship resistance is one of the most important properties, and the hardest to achieve, so I would prefer the strongest possible system be implemented)

**bridge-bot** 21:04
<mikeneuder> this^! i think the proposer should locally build their best template block within the constraints of the gas limit of the IL (re @gr3999: Within the prescribed gas limit, what stops a proposer to do exactly as you said)

**bridge-bot** 21:04
<mikeneuder> i think the no free DA approach (using a summary) doesnt add much complexity right ? i still like it for its elegance! (re @potuz0: Why is that? Afaik Vitalik was the only one that mentioned this)

**bridge-bot** 21:05
<mikeneuder> summary commitment is not about free DA actually. that is just whether or not we want the slot n summary to be committed to in the slot n block or not. we decided not in the PoC spec (re @gr3999: also now that we don't wanna worry about DA, will the summary N be committed in block N? (reading the <@750824368438771842> 's IL spec hack MD) ? or have we not decided this yet)

**bridge-bot** 21:06
<mikeneuder> #3 here
[attachment: file_14.jpg]

**bridge-bot** 21:06
<mikeneuder> the summary is included (and sig verified) in the slot n+1 block

**bridge-bot** 21:06
<mikeneuder> also agree with this (re @InclusionList_bot: <terence0083> [reply]: The max gas limit per IL is a configuration parameter that can be tuned. I think it's safe to start with a maximally safe yet practical limit and observe and adapt. I do worry as the gas limit increases, there exists more incentive to open a secondary market for something like IL boost.)

**bridge-bot** 21:06
<mikeneuder> though i don’t think higher gas \implies more market for IL txns (re @InclusionList_bot: <terence0083> [reply]: The max gas limit per IL is a configuration parameter that can be tuned. I think it's safe to start with a maximally safe yet practical limit and observe and adapt. I do worry as the gas limit increases, there exists more incentive to open a secondary market for something like IL boost.)

**bridge-bot** 21:07
<mikeneuder> ya i think this improves the incentives for IL usage, but makes the implementation a lot harder (re @InclusionList_bot: <pintail_xyz> Actually I would add that this is an argument _for_ proposers receiving the tips for transactions that get forced into the N+1 block. If they don't receive those tips then they are more likely to attract out-of-band payments, circumventing the public fee market.)

**bridge-bot** 21:07
<potuz0> I think I just gave an argument against this right above your message (re @mikeneuder: i agree with this honestly. even with a 3mm gas limit IL, we could still have the honest proposer build a smol “template block”. eg. greedily choose the top 3mm gas paying transactions, just to make the default simple and sticky)

**bridge-bot** 21:09
<mikeneuder> just to make sure we are saying same thing:

15mm IL: cost to censor is linear in the base fee (i need to fill up to 15mm of higher tipping txns)
3mm IL: same argument, just only up to 3mm

**bridge-bot** 21:10
<mikeneuder> so you are saying, if we give the tips of slot n IL txns to the slot n proposer, we should use 15mm IL, to make cost of cship higher

**bridge-bot** 21:10
<potuz0> If the IL is free to grow up to the block size then 1559 takes care of making the cost of censoring exponential

**bridge-bot** 21:10
<potuz0> Or at least keeping the full base fee above the

**bridge-bot** 21:10
<potuz0> Tip

**bridge-bot** 21:11
<potuz0> If it's only 3MM then the censor only needs to include up to 3MM in txs regardless of base fee

**bridge-bot** 21:12
<mikeneuder> agree

**bridge-bot** 21:12
<mikeneuder> so maybe 30mm max gas blocks and 30mm max gas ILs xD

**bridge-bot** 21:13
<potuz0> One could argue that keeping the base fee out pricing the censored tx is linear (it almost is) but still it's much more than just paying constant per block above the tip of the censored tx

**bridge-bot** 21:13
<mikeneuder> agree also (re @potuz0: One could argue that keeping the base fee out pricing the censored tx is linear (it almost is) but still it's much more than just paying constant per block above the tip of the censored tx)

**bridge-bot** 21:13
<mikeneuder> main concern here is bandwidth hit. e.g., 2x because most transactions are in the IL and the block right ? (re @mikeneuder: so maybe 30mm max gas blocks and 30mm max gas ILs xD)

**bridge-bot** 21:17
<potuz0> Barnabé would also argue about passive vs active actions regarding this

**bridge-bot** 21:18
<potuz0> He has already talked about these effects and he has good arguments against this from an economic perspective

**bridge-bot** 21:19
<mikeneuder> active being more likely to ellicit a market ? (re @potuz0: Barnabé would also argue about passive vs active actions regarding this)

**bridge-bot** 21:20
<potuz0> No, in that sending the censored tx is something that someone already did for you (re @mikeneuder: active being more likely to ellicit a market ?)

**bridge-bot** 21:21
<potuz0> But I'm mixing and interpolating two separate discussions

**bridge-bot** 21:23
<mikeneuder> ok fair xD still a bit point of discussion it seems! but doesn’t change the overall PoC at all IMO

**bridge-bot** 21:31
<gr3999> There is some bandwidth law which says same money buy 150% more bandwith every year (may be on average as upgrades might happen on multi year timeline) (re @mikeneuder: main concern here is bandwidth hit. e.g., 2x because most transactions are in the IL and the block right ?)

**bridge-bot** 21:32
<potuz0> If we have any lenience in bandwidth it's surely better spent than doubling txs (re @gr3999: There is some bandwidth law which says same money buy 150% more bandwith every year (may be on average as upgrades might happen on multi year timeline))

**bridge-bot** 21:32
<mikeneuder> idk, i feel like getting strong CR is totally worth the bandwidth

**bridge-bot** 21:33
<mikeneuder> and i do think the defaults being as simple as possible is super important

**bridge-bot** 21:34
<gr3999> If we do this i.e full eligible tx dump in IL, it will solve the builder problem of not fully packing the block as well

**bridge-bot** 21:34
<potuz0> It's not a given that getting tips guarantees much stronger CR  than the default client sending ILs (re @mikeneuder: idk, i feel like getting strong CR is totally worth the bandwidth)

**bridge-bot** 21:34
<gr3999> So I am slightly in favour of the tx dump in IL

**bridge-bot** 21:35
<potuz0> Why don't we fall back to local building and just disable MEV boost from clients 😝

**bridge-bot** 21:35
<gr3999> And if the ordering is not guaranteed, then it can't become another mev market

**bridge-bot** 21:36
<mikeneuder> well it can be MEV-able for inclusion (re @gr3999: And if the ordering is not guaranteed, then it can't become another mev market)

**bridge-bot** 21:36
<gr3999> So that builders can make Max money for proposer 🙃 (re @potuz0: Why don't we fall back to local building and just disable MEV boost from clients 😝)

**bridge-bot** 21:36
<mikeneuder> iNcEnTiVe AlIgNeD (re @gr3999: So that builders can make Max money for proposer 🙃)

**bridge-bot** 21:36
<mikeneuder> xD

**bridge-bot** 21:39
<gr3999> Also I haven't put much thought into it but I had a feeling of we included summary N in block N, validators would have just got away with not bothering about IL for block validation , only proposers would actively seek IL 

May be it's still true without summary in block but I haven't thought about it yet

**bridge-bot** 21:40
<mikeneuder> oh interesting. you mean attesters would ignore the validity check for an il not committed to in the block

**bridge-bot** 21:41
<potuz0> Attesters would (re @gr3999: Also I haven't put much thought into it but I had a feeling of we included summary N in block N, validators would have just got away with not bothering about IL for block validation , only proposers would actively seek IL 

May be it's still true without summary in block but I haven't thought about it yet)

**bridge-bot** 21:44
<gr3999> Yea for attesters , previous summary should be fully satisfied which is in payload, and current summary could be partially satisfied

**bridge-bot** 21:44
<gr3999> Also if the summary is in block, even if proposer hasn't received IL, but has txs in mem pool which can satisfy IL, he can build the block

**bridge-bot** 21:45
<gr3999> So may be it's a bit more robust ?

**bridge-bot** 21:49
<mikeneuder> i still like gossiping them together :)

**bridge-bot** 21:53
<terencechain> I think two immediate downsides are no pipelining and more complications with builder api and relayer needs to do more

**bridge-bot** 21:53
<terencechain> Anything that touches builder api and relayer is another 1-2 months delay and testing imo

**bridge-bot** 21:56
<terencechain> Do we have a break out call soon? We can chat more there. I don't see it under https://github.com/ethereum/pm/issues

**bridge-bot** 22:04
<potuz0> Francesco and I were against (re @mikeneuder: i still like gossiping them together :))

**bridge-bot** 22:04
<mikeneuder> ya! this was my fault for not opening a pr (re @terencechain: Do we have a break out call soon? We can chat more there. I don't see it under https://github.com/ethereum/pm/issues)

**bridge-bot** 22:04
<mikeneuder> im gonna bring it up on tomorrows acde to get a temp check!

**bridge-bot** 22:05
<mikeneuder> that sound good ? (re @terencechain: Do we have a break out call soon? We can chat more there. I don't see it under https://github.com/ethereum/pm/issues)

**bridge-bot** 22:05
<mikeneuder> probably makes sense early next week before the acdc

**bridge-bot** 22:07
<gr3999> This would quite simplify the block import and engine end points won't need to multiply as well along with goissip (re @mikeneuder: i still like gossiping them together :))

**bridge-bot** 22:10
<potuz0> We are discussing things forever in rounds (re @gr3999: This would quite simplify the block import and engine end points won't need to multiply as well along with goissip)

**bridge-bot** 22:10
<mikeneuder> hehe

**bridge-bot** 22:10
<mikeneuder> bike.shed.

**bridge-bot** 22:11
<potuz0> Yeah I refuse to make yet again the long list of pros/cons

**bridge-bot** 22:12
<gr3999> Can we use the doctrine of maximum simplification?

**bridge-bot** 22:14
<gr3999> Or we can freeze POC spec and open it for iteration later to prevent bike shedding

**bridge-bot** 22:14
<mikeneuder> thats def my goal with poc spec (re @gr3999: Or we can freeze POC spec and open it for iteration later to prevent bike shedding)

**bridge-bot** 22:15
<gr3999> So am targetting the current spec for now

**bridge-bot** 22:15
<gr3999> Goal is to have something testable by weekend

**bridge-bot** 22:19
<mikeneuder> lmk if anything needs adjusting!!

**bridge-bot** 22:45
<potuz0> We can argue about what simpler means, this is what led ultimately to separate (re @gr3999: Can we use the doctrine of maximum simplification?)

**potuz** 22:58
If you claim combining them is better and simplification is a goal, then let's bring back <@273808422753796097>'s idea and just get rid of the summary altogether

**bridge-bot** 22:59
<mikeneuder> lol dont tempt me with a good time

**bridge-bot** 23:03
<potuz0> Well, the point is that a few days ago we were arguing precisely this and after not committing for a ton of reasons Terence, Francesco and myself were arguing for separation with only Dustin against it, and the main reason against kinda died with allowing the block to be in forkchoice. We're now back to the board without any explanation

**bridge-bot** 23:03
<terencechain> you should upload them as blob today while it's still free and we just have to remind ourselves every 18 days (re @potuz0: Yeah I refuse to make yet again the long list of pros/cons)

**bridge-bot** 23:03
<potuz0> This to me is the definition of bike shedding

**bridge-bot** 23:04
<vb271828> if there are other good reasons to have IL outside the block, then better not change anything

**bridge-bot** 23:04
<vb271828> rearchitecting only seems worth it if you can actually get the simplicity gains of IL in the block

**bridge-bot** 23:05
<mikeneuder> ig if you stuff the whole IL in the block, you dont have a choice but to gossip it all together

**bridge-bot** 23:06
<mikeneuder> but i still dont love the admission of free da. (acking that i could be biased bc im attached to summary designs)


### 2024-03-14

**bridge-bot** 03:43
<gr3999> I guess we should talk about iterating once POC is done, if we feel the need to get rid of the extra plumbing, we can

**tersec** 07:03
yes, still need to look at this in detail now that one issue is addressed. but still wary (and, yes, that needs to be substantiated more) of creating another blob/block like separation where they're actually joined and need tracking/etc. it's possible allowing it in fc (and attesting to it? sync comittee-contributing to it?) mostly resolves things

**tersec** 07:05
but it only takes one unanticipated edge case to get back to that situation

**tersec** 07:13
another observation is that there seems to be an entirely different conception of ILs between, well, make sure a few censored tx's can get in, and why not just allow ILs as a backdoor mechanism to for CLs to specify entire blocks of transactions, per <@466048602326695938> 's proposals

**tersec** 07:14
and, while technically it's an "inclusion list" being used to "include" transactions, it doesn't line up with how I've seen ILs sold in general

**tersec** 07:15
a system which is optimized for an "IL" containing all txes for the next block worth of gas necessarily changes bandwidth optimization concerns, vs an "IL" constrained to prevent censorship but no more. at the limit, one could even imagine the latter being a single "poison" tx, though there's no real reason to constrain things that tightly

**pintail_xyz** 07:28
The goal is exactly the same. The only reason to favour a larger inclusion list is to minimise the burden on proposers thereby making the censorship resistance more effective. If proposers have to monitor the mempool proactively to identify censored transactions then they are less likely to do so. If the rule is just "commit all the transactions you see" then that is much easier to follow. In practice builders still retain almost all control and the only practical difference is that transactions that they would have left out get force-included. I accept there will be some bandwidth cost for any IL but I wonder if there are options to minimise the impact while still allowing for the most powerful CR that we can (as Mike had already referenced, the earlier proposal to address the "no free DA" problem might help here)

**tersec** 07:30
My understanding is that there have been discussions around as well allowing a kind of engine API access to ask the EL for such information. It's already the part of the infrastructure with the most insight here

**tersec** 07:35
> If the rule is just "commit all the transactions you see" then that is much easier to follow

presumably there'd still be some way desired of prioritizing transactions by the CL, censorship aside?

**pintail_xyz** 07:55
No. The point is that they have guaranteed inclusion but ordering is still up to the builder

**potuz** 10:43
I think you allow it in forkchoice but you don't attest to it: you add a bool to the forkchoice node. When you validate an IL you set it to true. `get_head` filters out tips with the boolean set to false.

**bridge-bot** 12:22
<gr3999> i would like to avoid the extra complications of having unavailable IL block in forkchoice, we would just wait for availability like how we do for blobs (along with blobs) and resort to req/resp if we don't see it in some cutoff time

but i guess each client can implement their way as long as both the ways are immaterial to consensus

**bridge-bot** 12:23
<vb271828> yeah reusing existing machinery (or making close copies of existing machinery) is always best

**bridge-bot** 12:25
<potuz0> This is fine to do, I would rather avoid RPC requests as much as possible so most probably import the block and simply not attest to it. Don't want to tie validity to availability (re @gr3999: i would like to avoid the extra complications of having unavailable IL block in forkchoice, we would just wait for availability like how we do for blobs (along with blobs) and resort to req/resp if we don't see it in some cutoff time

but i guess each client can implement their way as long as both the ways are immaterial to consensus)

**bridge-bot** 12:25
<potuz0> The next proposer resolves this anyway

**bridge-bot** 12:27
<gr3999> Yea so next (gossip or otherwise) block can resolve availability of summary as well for the previous block, good point , thanks 🙏

**bridge-bot** 12:29
<potuz0> The next proposer solves this regardless of availability: if it builds on top of it it gives you the IL, if it reorgs it, you don't need to worry about it (re @gr3999: Yea so next (gossip or otherwise) block can resolve availability of summary as well for the previous block, good point , thanks 🙏)

**bridge-bot** 12:29
<potuz0> So this is much simpler IMO than the blob machinery

**bridge-bot** 12:30
<mikeneuder> i am planning on bringing ILs up in the ACDE in 1.5 hours. is there anything specific we should discuss? 

tentative plan thus far
- share IL rationale
- share link to PoC spec
- discuss implementation progress

anything else ?

**bridge-bot** 12:32
<gr3999> yes but complexity doesn't go down for proposers ...they gotta try req/resp in case they are the ones who haven't seen it

**bridge-bot** 12:35
<tbenr> Don't they build on top of last available IL? (re @gr3999: yes but complexity doesn't go down for proposers ...they gotta try req/resp in case they are the ones who haven't seen it)

**bridge-bot** 12:37
<gr3999> yes, but would it not increase their block orphan chance if most of the network has seen the last head IL which they haven't?

**bridge-bot** 12:37
<tbenr> true, if they realize that previous block have enough votes (re @gr3999: yes, but would it not increase their block orphan chance if most of the network has seen the last head IL which they haven't?)

**bridge-bot** 12:40
<gr3999> so on best effort basis, it makes sense for beacon to try pulling each time though one could probably optimize for pulling it whenever its linked validator's turn to propose, but that means even more lines of code

**bridge-bot** 12:40
<tbenr> I'd probably end up reusing the same blob machinery we have, including RPC call

**bridge-bot** 12:40
<mikeneuder> also, id love to shout out the core devs in this channel who has been jamming on this together. so far my list (clustered by team)

- potuz and terence
- dustin
- pawan and daniel
- gajinder
- enrico
- marius
- dan and roman 

hope this is ok! (also lmk if i missed anyone, did a quick scan of the history of this channel) (re @mikeneuder: i am planning on bringing ILs up in the ACDE in 1.5 hours. is there anything specific we should discuss? 

tentative plan thus far
- share IL rationale
- share link to PoC spec
- discuss implementation progress

anything else ?)

**bridge-bot** 12:43
<tbenr> but generalizing it will be a nice work. What we have now it is pretty tailored around blobs. (re @tbenr: I'd probably end up reusing the same blob machinery we have, including RPC call)

**bridge-bot** 12:44
<potuz0> No, that's only in the degenerate case they see the block heavily attested for, for this to happen they have to be isolated or the proposer trying to cause a split view without any incentive since it can't cause an ex anti by this, he can only reorg his own block (re @gr3999: yes but complexity doesn't go down for proposers ...they gotta try req/resp in case they are the ones who haven't seen it)

**bridge-bot** 12:44
<tbenr> so you wouldn't try to recover in that case? (re @potuz0: No, that's only in the degenerate case they see the block heavily attested for, for this to happen they have to be isolated or the proposer trying to cause a split view without any incentive since it can't cause an ex anti by this, he can only reorg his own block)

**bridge-bot** 12:45
<potuz0> If the previous block is heavily attested sure, but this shouldn't happen nearly ever: it means you got a block with everyone but you're the minority that didn't get an IL (re @tbenr: so you wouldn't try to recover in that case?)

**bridge-bot** 12:46
<tbenr> ok but if you have to handle the case, complexity remains

**bridge-bot** 12:46
<potuz0> Remember also that ILs can (and at least prysm would) be gossiped 10 seconds before the slot

**bridge-bot** 12:46
<potuz0> Fair (re @tbenr: ok but if you have to handle the case, complexity remains)

**bridge-bot** 12:46
<potuz0> But it's not a fail situation as with blobs

**bridge-bot** 12:47
<potuz0> In which you can't process the next block if you haven't seen the blobs

**bridge-bot** 12:51
<tbenr> to me this adds another complexity: we will have non-imported blocks (due to DA unavailable), optimistically imported blocks (EL sync), missing IL imported block (only head i guess)

**bridge-bot** 12:55
<potuz0> I don't think this is comparable to optimistic syncing, you're not forbidden from acting. This is literally a one liner in prysm: is_viable_for_head simply adds a boolean check in the node (re @tbenr: to me this adds another complexity: we will have non-imported blocks (due to DA unavailable), optimistically imported blocks (EL sync), missing IL imported block (only head i guess))

**bridge-bot** 12:58
<potuz0> At any case clients are free to do whatever they want here, reusing the blob machinery is perfectly valid, and I even suspect that it's equivalent cause most probably you keep your pre-validated blocks in some cache

**bridge-bot** 12:59
<potuz0> Only difference is that you're not going to be counting attestations for those blocks that you didn't see an IL

**bridge-bot** 13:07
<mikeneuder> any objections to this rundown for the ACDE ?

- IL rationale
  + MEV landscape is continuing to evolve super quickly
     * without addressing it in electra, we commit to another 1.5+ years of not doing anything
     * overton window for in-protocol CR may shrink 
  + scope is well contained, share link to poc spec
     * https://notes.ethereum.org/@mikeneuder/il-poc-spec
  + problems with out of protocol solutions
     * all are “same slot” rather than “next slot” (all revert to some form of altruism/min-bid)
     * added complexity and dependency on relays 
     * https://ethresear.ch/t/resistance-is-not-futile-cr-in-mev-boost/16762 
  + roadmap compatability
     * part of endgame
     * compatible with epbs, exec. tickets, committee-enforced ILs, multiple IL proposers

- technical details (as questions arise, mostly link to spec docs)
  + https://gist.github.com/michaelneuder/ba32e608c75d48719a7ecba29ec3d64b 

shout out to folks in the channel
- potuz and terence
- dustin
- pawan and daniel
- gajinder
- enrico
- marius
- dan and roman 
- francesco, vitalik, toni, hsiao-wei
- pintail

**bridge-bot** 13:09
<gr3999> Yes with incoming peerDAS as well though there currently availability check of data columns have been shifted to parent block one (re @tbenr: but generalizing it will be a nice work. What we have now it is pretty tailored around blobs.)

**bridge-bot** 13:10
<mikeneuder> oh and 

- temperature check on breakout room early next week (suggest Monday, 3/18)

**bridge-bot** 15:26
<mikeneuder> hey KB :-) Willkommen

**bridge-bot** 15:31
<mikeneuder> https://github.com/ethereum/pm/issues/981

**terencechain** 15:48
I think I captured all the reason for de-couple, Would love to hear if I miss anything for couple: https://github.com/ethereum/pm/issues/981#issuecomment-1997766003

**bridge-bot** 17:17
<potuz0> Hadn't we agreed on gossiping "separate" instead of together? (re @InclusionList_bot: <terence0083> I think I captured all the reason for de-couple, Would love to hear if I miss anything for couple: https://github.com/ethereum/pm/issues/981#issuecomment-1997766003)

**bridge-bot** 17:17
<potuz0> At any case, I think gossiping together generates more edge cases rather than fewer

**bridge-bot** 17:18
<potuz0> One last comment, in the "reason for gossiping together" section you list ePBS and ET, but actually those two are compatible with either system

**bridge-bot** 17:19
<potuz0> in ePBS and ET you just need the IL to be separate from the payload, but it can be included in the block

**bridge-bot** 17:20
<terencechain> True. It can be included in the consensus block. I'll edit. Thanks

**bridge-bot** 17:20
<terencechain> https://notes.ethereum.org/@mikeneuder/il-poc-spec <- still says "together", I'm trying to find out who I have to convince to change it to de-couple. Perhaps we can come to a conlusion during the break out call

**bridge-bot** 17:21
<potuz0> yeah, "Mike" agreed

**bridge-bot** 17:21
<potuz0> give me write access to that repo :P

**bridge-bot** 17:27
<mikeneuder> no i always have been in the together camp :-)

**bridge-bot** 17:27
<mikeneuder> why quotes lol (re @potuz0: yeah, "Mike" agreed)

**bridge-bot** 17:27
<potuz0> That there was never such an agreement AFAIK

**bridge-bot** 17:28
<potuz0> ah why the quotes? lol don't know, I don't know how the @ renders across the bot

**bridge-bot** 17:37
<mikeneuder> lets discuss on monday :)

**rjected** 17:52
I see "fewer edge cases" as a pro for ILs, but I also see <@755590043632140352> mentioning that gossiping together generates more, it would be super helpful to expand both arguments in the comments

**rjected** 17:54
arguments in text / comments mainly because idk if I'll be able to make the call

**terencechain** 17:54
Sure. I'll further expand on my comment before the call

**rjected** 17:56
<@755590043632140352> if you could expand for the other side that would be super useful!

**terencechain** 17:58
Potuz and myself are both on the de-couple side

**terencechain** 17:58
We need the couple side to expand their positions

**bridge-bot** 17:58
<potuz0> I'll write something up after putting out a Prysm PR, we've gone in circles over this for a while, will write my thoughts and will quote the discussions with Francesco that's on vacations there as well (re @InclusionList_bot: <rjected> @potuz if you could expand for the other side that would be super useful!)

**terencechain** 18:06
I expanded on my points. 

**Improved Pipelining**
The period between seconds 2 and 4 is considered the busiest and most critical for a node to verify, process a block, and determine the head. We should avoid any additional processing during this time at all costs. Separating IL enables a proposer to broadcast IL at the 11-second mark of the previous slot, allowing for the processing of IL between seconds 0-1 or 0-2, and possibly even 10-12 in the previous slot.

**Lighter Block**
A block without IL will be lighter to handle, resulting in less bandwidth spikes and faster dissemination across the p2p network.

**No Beacon Block Gossip Changes**
If the beacon block gossips together with IL, we would need to modify the block gossip validation steps or even libp2p to accommodate scenarios where the same block could have multiple ILs for different peers. This introduces unnecessary complexity.

**No Builder API Changes**
If the beacon block gossips together with IL, validators would need to send the IL to the relayer either during the `getHeader` or `getPayload` phase. This adds complexity, and ideally, we want the relayer to have fewer tasks, not more.

**rjected** 18:12
mind posting on gh? i will forget that this is here haha

**potuz** 20:19
Here are my thoughts on the matter, couldn't finish up cause I got to run to school pick up the kids, but I believe that the argument about split views alone should be more than enough to make it obvious that separation is better. CC <@654267572107083777> <@792822129019584562> <@504202741933932544>  
https://hackmd.io/@potuz/Sk_Xg0x06


### 2024-03-15

**terencechain** 02:49
I think even if we are 60% confident that decoupling is the future, we really should do it the right way, which is decoupling for poc and devnet. Writing the prysm gossip sync code will likely be me. It would be unfortunate to spend time on a coupled version to redo everything for a decoupled one.

**mariusvanderwijden** 08:49
Re the api: Are we anticipating more configuration options than the maxILGasLimit? I think we can't change that either way without a hardfork, so it makes more sense for me to hardcode it as a parameter and drop it from the api

**bridge-bot** 09:10
<gr3999> Ok super will go through them in couple of hours , trying to wire up the new types right now (re @InclusionList_bot: <potuz> [reply]: Here are my thoughts on the matter, couldn't finish up cause I got to run to school pick up the kids, but I believe that the argument about split views alone should be more than enough to make it obvious that separation is better. CC <@654267572107083777> @g11tech @tbenr  
https://hackmd.io/@potuz/Sk_Xg0x06)

**bridge-bot** 10:42
<tbenr> I have a doubt: executionPayload brings ILSummary (according to current poc spec), how next proposer provides the full IL? (re @potuz0: The next proposer solves this regardless of availability: if it builds on top of it it gives you the IL, if it reorgs it, you don't need to worry about it)

**bridge-bot** 10:43
<tbenr> I'm missing something :)

**bridge-bot** 10:48
<potuz0> The full IL is extractable from the last two full blocks

**bridge-bot** 10:48
<potuz0> But most importantly you don't need it, you only need to know that it's there, and your EL can tell you this without you requesting to extract the full IL

**bridge-bot** 10:51
<tbenr> so is a successfull newPayload call on n+1 that guarantees CL that IL at n was there?

**bridge-bot** 10:55
<tbenr> so EL just checks that included txs at n satisfy ILSummary of n+1, and doesn't need to explicitly have the full IL?

**bridge-bot** 11:07
<potuz0> Exactly

**bridge-bot** 11:08
<potuz0> The satisfaction of the summary guaranteed existence of a valid IL

**bridge-bot** 11:08
<potuz0> However, as discussed above, we believe that you still shouldn't consider the parent as head, that is, you should not reorg the incoming block

**bridge-bot** 11:15
<tbenr> this is unclear to me. As per my understanding:
1- we receive a block at n, we don't see the IL
2- we import that block successfully, marking the node in protoarray as `missing_IL`
3- we receive block at n+1 and we have an IL for it, we newPayload doesn't complain, we put it in protoarray as child of n with no `missing_IL` mark, we remove the `missing_IL` mark from the parent


if we are proposer of n+1, we reorg n (re @potuz0: However, as discussed above, we believe that you still shouldn't consider the parent as head, that is, you should not reorg the incoming block)

**bridge-bot** 11:25
<potuz0> This is an implementation detail but I wouldn't remove the missing IL from the parent (re @tbenr: this is unclear to me. As per my understanding:
1- we receive a block at n, we don't see the IL
2- we import that block successfully, marking the node in protoarray as missing_IL
3- we receive block at n+1 and we have an IL for it, we newPayload doesn't complain, we put it in protoarray as child of n with no missing_IL mark, we remove the missing_IL mark from the parent


if we are proposer of n+1, we reorg n)

**bridge-bot** 11:25
<potuz0> So that you still don't consider it as head

**bridge-bot** 11:27
<potuz0> The point I'm making is that if you're a validator that didn't see the IL for n, you need not to worry, the proposer of n+1 will decide for you. If the majority didn't see the IL and neither did he, he will reorg n, on the other case he will base in n and show you the IL

**bridge-bot** 11:31
<tbenr> mm.. but if a successfull newPayload guarantees that a valid IL has existed, I don't see why I should not do that. So if building n+2 I can decide to rerog n+1 (the one who gave me the proof for n) and build on n

**bridge-bot** 11:35
<tbenr> if we consider that risky, we don't consider a successfull newPayload as strong as actually a received IL

**potuz** 13:14
Why?

**potuz** 13:15
The issue here is not to rely on non consensus objects

**potuz** 13:15
We could easily add an endpoint to the engine that requests to reconstruct an IL from the previous two blocks but that adds unnecessary complexity

**bridge-bot** 13:48
<mikeneuder> this is totally fair. (re @InclusionList_bot: <terence0083> I think even if we are 60% confident that decoupling is the future, we really should do it the right way, which is decoupling for poc and devnet. Writing the prysm gossip sync code will likely be me. It would be unfortunate to spend time on a coupled version to redo everything for a decoupled one.)

**bridge-bot** 13:48
<mikeneuder> reading potuz’s doc now

**bridge-bot** 13:49
<mikeneuder> and open to having my mind changed and being pro-decoupling!

**tbenr** 14:12
But we don't need to have the actual IL, we just need a guarantee from the EL. Per my initial understanding a succesfull newPayload call on top of the missing IL block should be fine. If not enough, to fully verify we should get it from RPC or ask EL to do extra work. If we don't do that we are saying that we simply trust the majority. Am I right?

**potuz** 14:17
if you want to reorg N+1 and base on top of N, you need the actual full IL from N to satisfy its summary.

**potuz** 14:18
This is not about verifying that there was an available IL or not, you can assume there was one, but if you use that block as head, you actually need it

**tbenr** 14:19
ah yes, ok

**tbenr** 14:23
so, the "missing_IL" in the "isViableForHead" is not required to be satisfied for the ancestors.
When is present on head means "i cant build on it and I dont know if IL was available". When on ancestor of a tip means "i know that an IL was there but I can't build on top of it"

**potuz** 14:24
that seems right to me

**potuz** 14:24
we could always go back and add the EL method and recover the IL, but seems unnecessary overkill, at least I can't think of an effective attack regarding this

**tbenr** 14:27
but this affects late block reorg btw, adds another case in which you cant reorg

**potuz** 14:27
Not really, it's treated the same

**potuz** 14:28
Cause you can reorg to the grandparent if it's late and no one attested to the IL

**tbenr** 14:28
I mean indirectly. The parend is not viable, so you swallow the late block

**tbenr** 14:29
ye if you do a 2 slot reorg. but is it viable currently?

**potuz** 14:29
Yeah the way we do now with dept one reorgs that is technically correct

**potuz** 14:29
Perhaps it's something to keep in mind

**tbenr** 14:31
so. I'm ok to migrate to decoupled. I think we could leave the RPC call as optional

**tbenr** 14:31
(for the poc, I mean)

**tbenr** 14:44
(even if I already implemented the coupled one)

**potuz** 14:57
Lol I haven't written a single line of code yet 🙂

**bridge-bot** 15:09
<potuz0> @mikeneuder can you point me to the latest version of the python spec I'll start reviewing it?

**bridge-bot** 15:10
<mikeneuder> its all linked in https://notes.ethereum.org/@mikeneuder/il-poc-spec

**bridge-bot** 15:10
<mikeneuder> hasnt been updated for coupled

**bridge-bot** 15:12
<terencechain> Prob best to wait for the de coupled version before reviewing it

**bridge-bot** 15:12
<mikeneuder> only changes the p2p spec right? (re @terencechain: Prob best to wait for the de coupled version before reviewing it)

**bridge-bot** 15:13
<potuz0> you mean decoupled?

**bridge-bot** 15:13
<potuz0> it changes forkchoice and blockchain

**bridge-bot** 15:14
<mikeneuder> fair ! working on the ILECTRA doc today, so will be able to update spec early next week

**bridge-bot** 15:16
<terencechain> Changes validator spec too. Pretty much everything lol. So it was important to settle that before implementation

**bridge-bot** 15:16
<potuz0> yeah I won't write a line of code until this settles lol

**bridge-bot** 15:16
<potuz0> but I'm going to do a pass on blockchain.md and forkchoice.md today

**bridge-bot** 15:17
<terencechain> I'll do the same for sync and validator

**rjected** 15:18
parameter / const in the EL you mean?

**mariusvanderwijden** 15:22
yes

**rjected** 15:23
makes sense to me

**potuz** 15:23
I agree with this, it seems weird to even mention this constant in the CL spec now

**potuz** 15:23
it made sense before when the CL could check for this on gossip

**bridge-bot** 15:39
<potuz0> Made a quick pass @mikeneuder and stopped cause forkchoice needs to be changed for the decoupling, but pointed to an inconsistency between the classes in blockchain and the ones used in forkchoice. I think it's better to keep the proposer index in the message

**bridge-bot** 15:40
<potuz0> which was something removed when I guess the summary would be committed to the block

**bridge-bot** 15:40
<potuz0> but needs to be added back once we removed the commitment of the summary to the block

**jgm** 17:13
Just finding time to look at these specs now.  First think I'm trying to understand is how the inclusion list generated by a proposer is validated.  Or to put it another way: what protections are in place to stop the proposer for slot N building an inclusion list summary that cannot be met by the proposer for slot N+!, and hence causing the block to be invalid?

**bridge-bot** 17:40
<potuz0> Validators do not attest to a block that they haven't seen a valid IL (re @InclusionList_bot: <jgm> Just finding time to look at these specs now.  First think I'm trying to understand is how the inclusion list generated by a proposer is validated.  Or to put it another way: what protections are in place to stop the proposer for slot N building an inclusion list summary that cannot be met by the proposer for slot N+!, and hence causing the block to be invalid?)

**jgm** 18:11
Could you define "valid" in this situation?  Does this mean that the attesters need to verify that they have the transactions in the inclusion list before they attest to the block?

**bridge-bot** 18:19
<potuz0> Yes

**bridge-bot** 19:52
<mikeneuder> btw published the case for electra here: https://twitter.com/mikeneuder/status/1768717158362595525

**jgm** 21:56
Next question on transactions in inclusion lists: is there any restrictions on what transactions they can be?  Seems like someone could put type 3 transactions in here and blow out the block blob limit.

**jgm** 21:57
And another, just to keep busy: what base fee is used for transactions in the inclusion list for slot N?  Is it the base fee at slot N-1?  And if not, what happens if the transactions are not eligible for inclusion in slot N due to an increased base fee?

**bridge-bot** 22:06
<potuz0> Type 3 txs are not supported, it needs to be explicitly checked

**bridge-bot** 22:07
<potuz0> This is explicitly checked: they need to be valid for N and N+1 (re @InclusionList_bot: <jgm> And another, just to keep busy: what base fee is used for transactions in the inclusion list for slot N?  Is it the base fee at slot N-1?  And if not, what happens if the transactions are not eligible for inclusion in slot N due to an increased base fee?)

**jgm** 22:20
Can a proposer know for sure when its building an inclusion list that the transactions it selects will be valid for the next block?  Outside of the degenerate condition of  "they have to have a high enough base fee to still be valid if this is a 100% full block", the proposer will commonly not know how much gas is used in the execution payload so won't know what the next base fee will be.

**bridge-bot** 22:25
<potuz0> we require the txs pay more than the maximum that 1559 will require

**bridge-bot** 22:26
<potuz0> that is, the tx should have a max base fee higher than the current one plus the maximum that 1559 could increase for the next block

**jgm** 22:37
So the degenerate case then 🙂

Are these restrictions and requirements listed anywhere in the spec?

**bridge-bot** 22:38
<potuz0> Yes they are in the conditions for validity of an IL

**bridge-bot** 22:39
<potuz0> In my PR these were in a comment in the engine API call, I assume it's there in this spec too

**bridge-bot** 22:39
<potuz0> But it will be explicit in the execution spec for sure

**jgm** 22:58
Is the fact that inclusion lists can't include type 3 transactions concerning?  Is potential censorship of an entire L2 chain not considered an issue?

**potuz** 22:59
I agree, and my employers would most definitely agree 😆 but we don't have any good design yet for this

**potuz** 23:02
At the very least it would include a slashing condition or similar to the proposer if the blob is not available I think. I don't really know. If we are in a world where all clients submit their ILs as soon as the parent block arrives then perhaps this is doable even without slashing, the proposer has to broadcast the blobs in advance


### 2024-03-18

**pawandhananjay** 09:19
This might be a dumb question, but why not include the `summary` and `inclusion_list_txs` in the `BeaconBlockBody` instead of in separate containers?

**potuz** 09:30
There are three questions here:
1. Why do we not commit to a Summary in the block?
2. Why do we not commit to txs in the block?
3. Why do we not send them jointly with the block?

2) is because that would provide free DA (see the design docs on the matter). For 3) I argue this https://hackmd.io/@potuz/Sk_Xg0x06

For 1) the main reason is the ease to generate split views on head which is also the main reason I'm giving to separate them

**bridge-bot** 12:46
<mikeneuder> hello! looking forward to the call in a bit –– https://github.com/ethereum/pm/issues/981#issuecomment-2003812773

i put together a little more explicit agenda ^ is there anything there we can add ?

**bridge-bot** 13:01
<nero_eth> maybe, to add to potuz's question:
How big is the DA problem and could it be prevented with max size limits (either on the individual tx in the IL or on the total IL)?

**bridge-bot** 13:10
<mikeneuder> sure! added to open qs!

**pawandhananjay** 13:30
The design in the no free lunch post talks about it solving the free DA problem because of:
1. potential for multiple ILs
2. reduced specificity of the txs
(2) makes sense to me. I don't see how (1) helps. How is allowing the proposer to make multiple ILs help with the free DA problem?

In the instantiation for that in the current spec, does that mean that the proposer can send multiple `SignedBeaconBlockAndInclusionList` for a given slot with different summaries in the `SignedInclusionList`?

**bridge-bot** 13:32
<mikeneuder> we can discuss in the call! but the long story short: if a proposer can only sign a single IL, then the txns in the IL could get free DA by being invalidated by another txn that lands in the block (re @InclusionList_bot: <pawandhananjay> The design in the no free lunch post talks about it solving the free DA problem because of:
1. potential for multiple ILs
2. reduced specificity of the txs
(2) makes sense to me. I don't see how (1) helps. How is allowing the proposer to make multiple ILs help with the free DA problem?

In the instantiation for that in the current spec, does that mean that the proposer can send multiple `SignedBeaconBlockAndInclusionList` for a given slot with different summaries in the `SignedInclusionList`?)

**bridge-bot** 13:32
<mikeneuder> you actually don’t need to be able to sign multiple ILs, its more about the IL only committing the the single address

**bridge-bot** 13:33
<mikeneuder> (earlier designs actually have a commitment to the IL in the beacon block, so only one summary per block)

**bridge-bot** 13:33
<mikeneuder> commit vs not commit is one of the design considerations

**pawandhananjay** 13:40
but if it gets invalidated by another tx that lands in the block, there is no need to include the original tx that was in the IL.
That's what the reduced specificity of txs alludes to right?
I might have multiple designs all mixed up in my head lol 😅

**bridge-bot** 13:44
<mikeneuder> hahah no you are right ! its all about reduced specificty

**bridge-bot** 13:44
<mikeneuder> that solves the free da problem

**bridge-bot** 13:45
<mikeneuder> the fact that multiple lists of txns can satisfy the same il

**christine_galaxy** 15:01
as a heads up tim is muted on the YT livestream

**bridge-bot** 15:02
<potuz0> lol it's always the same

**bridge-bot** 15:04
<mikeneuder> lol

**jochembrouwer** 15:08
Ok some random thoughts from the EL side for validating the IL. The current execution spec (https://github.com/michaelneuder/execution-apis/blob/93881a5ea971892e54a60a80d48a8294c39ba3e5/src/engine/experimental/eip7547.md) does not include blob txs. This is going to be rather complex since it also needs to pay enough gas for blobs (and there cannot be more than the max blobs in the IL 😮 )

**pintail_xyz** 15:09
I was listening in but unfortunately wasn't able to contribute (and seems like there was little time available anyway). I wondered if there has already been a discussion about paying proposers the tip from any transactions in the N+1 block which were in their inclusion list.

The reason is that the current design still relies effectively on altruism. Proposers may face a bigger risk of being reorged by specifying a non-empty IL, so at least if they can earn the tips from those transactions which were omitted by the builder of block N, then incentives are aligned

**potuz** 15:11
I want to leave here in writing <@792822129019584562>'s idea to remove the contract keeping track of previous blocks txs and instead tie validation of the payload N+1 to nonces. The idea is simply the following:
- The summary consists of addresses and nonces, 
- The proposer of N+1 includes the signed summary and a payload. 
- For each entry in the summary, the EL verifies that there is a transaction in the payload that has that address and nonce, and if not it checks that the current state's  nonce for the account with the given address, equals the nonce of the summary. 

This removes the requirement for the contract. Is this the approach Gajinder? It looks good to me

**bridge-bot** 15:12
<mikeneuder> ty! this is slick and lgtm too

**barnabemonnot** 15:18
This is sth we're considering with <@981249983196041218> and <@725415098331430932> , in the context of COMIS but also applicable to ILs. I think there are a few more arguments to be written, to understand what the tip pays for (reorg protection? censorship resistance?) and how it should be set in some economic model, but morally it seems like a correct direction to me ("the tip pays for inclusion", is what we learned in school ;), and who includes you if not the IL maker?)

**potuz** 15:23
I have nothing against this, except that it looks like it may be quite difficult to implement outside of full ePBS: the next builder has no notion of who is the previous proposer, and tying payload validity to a CL struct is something that we haven't explored even remotely.

**potuz** 15:24
the IL will have to include a new address to get the fee recipient

**soispoke** 15:25
Something I didn't quite get from the call: why wouldn't transactions included in the IL influence the next block base fee? What's the rationale behind this?

**potuz** 15:25
I think they should

**potuz** 15:25
and the current specification is that they do AFAIK

**soispoke** 15:26
ah, ok makes sense then ty

**bridge-bot** 15:32
<mikeneuder> i think its about the slot n+1 block. for sure if slot n IL txns are included in slot n payload, they count towards that gas used

**bridge-bot** 15:32
<mikeneuder> but for the next slot, we extend based on the IL entries that were not satisfied in slot n

**bridge-bot** 15:33
<mikeneuder> thats the part i need to double check

**potuz** 15:33
yeah even for n+1 I think they should count for gas, otherwise it makes changing the total gas used a very complicated subject

**potuz** 15:33
when it should be a simple parameter that it's adjusted in the clients

**bridge-bot** 15:33
<mikeneuder> right

**bridge-bot** 15:33
<mikeneuder> i agree :D

**bridge-bot** 15:38
<mikeneuder> spec updates:
- bundled -> unbundled (gossip separately)
- add nonce and address to commitment (makes EELS spec easier)
- slot & proposer index in IL summary
- check gas limit re 1559 in slot n+1 block

anything else ? working on this today !

**g11tech** 15:39
looks good imo after these updates

**bridge-bot** 15:39
<potuz0> slot and proposer index in the IL needs to be in the summary

**bridge-bot** 15:39
<mikeneuder> modified ty (re @potuz0: slot and proposer index in the IL needs to be in the summary)

**bridge-bot** 15:40
<mikeneuder> great! (re @InclusionList_bot: <g11tech> looks good imo after these updates)

**bridge-bot** 15:40
<potuz0> So regarding the actual envelope

**bridge-bot** 15:40
<potuz0> I am not sure what you are planning to include, so slot and proposer index may be outside of summary, but it should be inside of the signed message

**bridge-bot** 15:41
<mikeneuder> right. might need a sig over the envelope and a sig over the summary

**bridge-bot** 15:41
<potuz0> Something like 
```
class InclusionListSummary(Container)
    slot: Slot,
    proposer_index: ValidatorIndex
    summary: List[InclusionListSummaryEntry, MAX_TRANSACTIONS_PER_INCLUSION_LIST]```

**bridge-bot** 15:42
<mikeneuder> ya nice

**bridge-bot** 15:42
<mikeneuder> and Entry will have nonce now

**bridge-bot** 15:42
<potuz0> we need to bring back `InclusionListSummaryEntry` as a container class cause now it has an address and the nonce

**bridge-bot** 15:42
<mikeneuder> yup

**bridge-bot** 15:42
<potuz0> exactly

**bridge-bot** 15:42
<mikeneuder> xD

**terencechain** 15:43
Hi, notes from breakout room #2's here. Feel free to leave comments: https://hackmd.io/@ttsao/Bkg53AHAT

**bridge-bot** 15:44
<mikeneuder> tyvm terence! (re @InclusionList_bot: <terence0083> Hi, notes from breakout room #2's here. Feel free to leave comments: https://hackmd.io/@ttsao/Bkg53AHAT)

**bridge-bot** 15:45
<mikeneuder> and ty all for attending! <3

**bridge-bot** 16:31
<mikeneuder> commit updating beacon-chain.md : https://github.com/ethereum/consensus-specs/pull/3617/commits/335b6b5504196fc94caf17d3078a4aa8b4a54181

changelog
- redefine summary type to include nonce and address
- add slot and val index to the summary type
- remove prev val index from the beacon state (yay!)
- add is_inclusion_list_available 
- make is_inclusion_list_available is part of verify_and_notify_new_payload

**bridge-bot** 16:31
<mikeneuder> i think it cleans up nicely! going to go thru other files ASAP and update il spec PoC doc. also will respond to comments on the pr

**bridge-bot** 16:54
<terencechain> Thank you. I'll do a deep dive on the spec today. Ping me when everything is done  : )

**bridge-bot** 16:56
<mikeneuder> ok!

**bridge-bot** 17:03
<gr3999> we also need to think how checkpoint sync will work , when finality is there i see no issue (basically one would checkpoint sync finalized, sync to head, get the head's IL from gossip/req/resp, propose if need to)

But on non finality, one lets say checkpoint sync to head epoch checkpoint, and lets say no IL/block is available for blocks post it because of deteriorated conditions, proposer wouldn't be able to build a block if his EL doesn't has the txs

I think we will be at some sort of a stuck condition instead of letting a fork be created, so we might need to modify checkpoint state download (the serving BN needs to) to give the IL corresponding to the checkpoint

(there could be a way out, i haven't put more thought into it)

**pietjepuk** 17:08
I was under the impression that e.g. checkpoint syncing is done _only_ to finalized checkpoints? Not to arbitrary checkpoints

**bridge-bot** 17:09
<gr3999> it can be done to any, to force start from a state, specially during non finality to perform a rescue operation to network

**bridge-bot** 17:10
<gr3999> I believe Pari has done it couple of times (correct me if i am wrong)

**bridge-bot** 17:11
<gr3999> I would like to propose to extend checkpoint sync specification to provide this data (correct IL at checkpoint root, or a constructed IL by batching txs of checkpoint root block + its valid child block)

**bridge-bot** 17:12
<gr3999> this way one would be able to build a top the synced checkpoint in rescue mode (as well as to verify that the checkpoint is valid even for a finalizing network)

**potuz** 18:09
I don't see what is your worry <@792822129019584562>. You get your checkpoint state and requests blocks just as usual. Any descendant of it already made you guarantee that the IL was available. So either you get no blocks at all or you get a valid chain

**g11tech** 18:12
yes, in normal scenario, thats how it will work, i am thinking about the where we do chain rescue in super deteriorated devnets (for now, hopefully never comes to mainnet), where no one can serve the further blocks 

so lets say the proposers are brought back online with checkpoint sync to a "head" checkpoint, so to build a block a top (and fork/continue the chain), they need IL corresponding to checkpoint

**g11tech** 18:13
ideally, at checkpoint > last finalized, BN nodes should keep ILs (umm if they have valid next block, then ofcourse they can construct and throw away the IL) of the roots corresponding to checkpoints so they can also serve valid IL at those checkpoints

**g11tech** 18:24
although, the beacon node could req/resp the IL from the BN node which served the checkpoint , as soon as it can find it in the maze of peers, but may be directly serving it would be nice

**bridge-bot** 19:03
<mikeneuder> updated https://github.com/ethereum/consensus-specs/pull/3617 based on discussions this morning!

modified the pr description and https://notes.ethereum.org/@mikeneuder/il-poc-spec to match. thanks @potuz0 and @gr3999 for the recent round of comments, responded to them and think i got everything. 

@terencechain should be good to take a look!

**bridge-bot** 19:21
<mikeneuder> ok updated the engine API spec: https://github.com/michaelneuder/execution-apis/pull/1

ty marius and dan for taking a look, addressed the comments.

**bridge-bot** 19:44
<mikeneuder> ok also took a stab at the EELS spec. removing the syscall and doing the nonce check on the sender accounts instead. https://github.com/michaelneuder/execution-specs/pull/1

also modified the gas checks to make sure that the IL gas is tracked in `block_gas_used`. this is the set of changes im least comfortable with, but its quite simple so hopefully it makes sense

**bridge-bot** 20:27
<terencechain> Hi @mikeneuder, Thanks for the nice work, I left a bunch of comments. Some high level notes:
1. It seems like we are still using `is_inclusion_list_available` as a validity check. Instead, we should remove that and use fork choice (ie track `seen` for block tips)
2. Why did we move `state.parent_proposer_index`. Even if `summary` contains `proposer_index`, we still need to check alignment between proposer indices across slot or else an evil proposer can change the previous proposer index to its own index
3. We verify summary signature twice (forkchoice.md and beacon-chain.md). I think we can remove once
4. Currently p2p spec rejects IL that's not current slot. Instead we should make a note that an IL can arrive earlier before slot start. Client may queue it or even import it

**bridge-bot** 20:32
<potuz0> We need to verify summary signature twice, one on IL arrival, another one on payload validation

**bridge-bot** 20:33
<terencechain> IL arrival here means p2p gossip?

**bridge-bot** 20:51
<potuz0> Right

**bridge-bot** 20:51
<potuz0> We need a handler for forkchoice and a separate one for payload validation

**bridge-bot** 20:52
<potuz0> I didn't say this on the call but I would also favor removing the signature from the payload

**bridge-bot** 20:52
<potuz0> Not strongly

**bridge-bot** 20:52
<potuz0> But I think it's cleaner

**g11tech** 20:52
we don't have signature on payload now as per the latest refactor

**bridge-bot** 20:53
<terencechain> Right so includig p2p gossip, we are verifying summary signature three times
1.) p2p
2.) beacon-chain
3.) forkchoice

I think we can remove the one on 2.) (re @potuz0: Right)

**bridge-bot** 20:56
<potuz0> Ah nice, thanks for that it's assembled then from the block+payload? (re @InclusionList_bot: <g11tech> we don't have signature on payload now as per the latest refactor)

**bridge-bot** 20:57
<potuz0> Beacon chain I would keep and remove forkchoice (re @terencechain: Right so includig p2p gossip, we are verifying summary signature three times
1.) p2p
2.) beacon-chain
3.) forkchoice

I think we can remove the one on 2.))

**bridge-bot** 20:57
<potuz0> And just have the handler in forkchoice that forwards to the EL

**bridge-bot** 20:57
<potuz0> Beacon chain has to be part of process execution payload

**bridge-bot** 20:58
<terencechain> Ok that makes sense

**g11tech** 20:59
yea, so singed IL is validated p2p, beacon chain validate signed summary (from p2p or from req/resp), and EL just deals with summary and il txs

**g11tech** 21:03
but how will someone who didn't get IL (or is syncing forward by get blocks by range) validate that the new block has the correct IL, so we need prev signed summary in beacon block? or that doesn't matter?

**g11tech** 21:03
i think it does

**terencechain** 21:03
prev signed summary is in the payload no?

**terencechain** 21:04
what I had in mind is the node will only verify IL if the block is received over gossip, the block will not verify the IL if it's requested over RPC at all

**g11tech** 21:04
no, we need signed summary here: https://github.com/ethereum/consensus-specs/pull/3617/files#diff-7822dbde1ddb26183c70798cdd62ffe483bcf8f9cbfa767bfdb0e22df935128fR123

**g11tech** 21:05
lemme add the comment

**terencechain** 21:06
I see, you want forward syncing to verify the signature too

**g11tech** 21:07
yea, otherwise a node which didn't see gossiped IL will not be able to verify that it was correct or a made up previous summary embedded in the block


### 2024-03-19

**bridge-bot** 12:17
<mikeneuder> thanks! looking at these and the items you commented on in the pr !! (re @terencechain: Hi @mikeneuder, Thanks for the nice work, I left a bunch of comments. Some high level notes:
1. It seems like we are still using is_inclusion_list_available as a validity check. Instead, we should remove that and use fork choice (ie track seen for block tips)
2. Why did we move state.parent_proposer_index. Even if summary contains proposer_index, we still need to check alignment between proposer indices across slot or else an evil proposer can change the previous proposer index to its own index
3. We verify summary signature twice (forkchoice.md and beacon-chain.md). I think we can remove once
4. Currently p2p spec rejects IL that's not current slot. Instead we should make a note that an IL can arrive earlier before slot start. Client may queue it or even import it)

**bridge-bot** 12:18
<mikeneuder> sounds good, will visit the sig verifications (re @potuz0: Beacon chain has to be part of process execution payload)

**bridge-bot** 12:19
<mikeneuder> wait in that case is it cleaner to keep the signed summary in the ExecutionPayload (re @InclusionList_bot: <g11tech> yea, otherwise a node which didn't see gossiped IL will not be able to verify that it was correct or a made up previous summary embedded in the block)

**bridge-bot** 12:19
<mikeneuder> so that we can always have that signature around for syncing

**bridge-bot** 13:45
<mikeneuder> ok updated consensus specs with latest round of revs from @terencechain :D 

https://github.com/ethereum/consensus-specs/pull/3617/commits/7545154453f911f8bb88f4e9d4c29a02e797e2e0
change log:
- add back beacon state for parent_proposer_index. this is used to verify signature in `verify_inclusion_list_summary_signature` which is called during `process_execution_payload`. 
- remove signature check in fork-choice.md as discussed
- remove is_il_available check from `verify_and_notify_new_payload`
- rename “previous” to “parent” to match existing style

**bridge-bot** 13:47
<mikeneuder> ok updated consensus specs with latest round of revs from @terencechain :D 

https://github.com/ethereum/consensus-specs/pull/3617/commits/7545154453f911f8bb88f4e9d4c29a02e797e2e0
change log:
- add back beacon state for parent_proposer_index. this is used to verify signature in verify_inclusion_list_summary_signature which is called during process_execution_payload. 
- remove signature check in fork-choice.md as discussed
- remove is_il_available check from verify_and_notify_new_payload
- rename “previous” to “parent” to match existing style
- fix types in `on_inclusion_list` 
- get rid of parent hash check and length check in p2p validation. 
- allow future ILs to be gossiped
- add signature generation over IL received from the EL for honest validator spec

**bridge-bot** 13:52
<mikeneuder> three remaining questions:
1. when should the IL avaibility check happen for the block ? i removed it from the `verify_and_notify_new_paylad` function, so maybe it should happen in the `process_execution_payload`? 
2. does the EL need a signed summary or unsigned? i made it unsigned based on convos, but @gr3999 has a comment saying it might need to be signed for syncing. curious what you think. if its unsigned, we never store that signature, which might be fine but im unsure
3. when should the `verify_and_notify_new_inclusion_list` get called ? this takes the execution engine as a parameter. in the deneb spec, the `verify_and_notify_new_payload` call happens happens in the `process_execution_payload` function. it feels like for the IL it should happen in the p2p validation somewhere ? curious what y’all think

**bridge-bot** 13:53
<mikeneuder> left one open comment re: @terencechain https://github.com/ethereum/consensus-specs/pull/3617#discussion_r1529211094

**bridge-bot** 13:53
<mikeneuder> is this back and forth useful ? i feel like yes, but want to make sure others do too :D

**bridge-bot** 14:06
<mikeneuder> i think in general the stuff that goes in “fork-choice.md” vs “beacon-chain.md” is confusing tbh.

**bridge-bot** 14:07
<mikeneuder> maybe the right place for the IL availability check is here in on_block. similar to is_data_available, we can queue the block for validity even if the IL is not there yer
[attachment: file_15.jpg]

**bridge-bot** 14:07
<mikeneuder> maybe the right place for the IL availability check is here in on_block. similar to is_data_available, we can queue the block for validity even if the IL is not there yet
[attachment: file_15.jpg]

**potuz** 14:36
We don' t want to check on `on_block`  because we don' t want to tie availability with validity! the beauty of the design is that we can have a completely independent forkchoice handler whose only task is to simply set a boolean in the node

**potuz** 14:37
you need to add the bool to the protoarray node and set it in a handler `on_inclusion_list`

**bridge-bot** 15:56
<mikeneuder> do you have a link to your spec on this ? having trouble following (re @InclusionList_bot: <potuz> [reply]: We don' t want to check on `on_block`  because we don' t want to tie availability with validity! the beauty of the design is that we can have a completely independent forkchoice handler whose only task is to simply set a boolean in the node)

**potuz** 15:57
my spec won´t help you here cause I had specified ILs as a validity condition, in ePBS the situation is different since the IL is seen without any Payload at all

**bridge-bot** 15:58
<mikeneuder> i see. i feel like the on_block handler makes sense tho, same as deneb, “this block MAY be queued and subsequently considered when IL data becomes available"

**bridge-bot** 15:58
<mikeneuder> b/c the validity of the block is conditioned on existence of an IL

**bridge-bot** 16:00
<mikeneuder> or i guess in process_execution_payload ?

**bridge-bot** 16:01
<mikeneuder> e.g., after verifying the slot n-1 signature, we could also check that an IL is available ?
[attachment: file_16.jpg]

**bridge-bot** 16:01
<potuz0> no: the IL is specifically independent than block, you could receive the IL after the block, and a VC for example may want to propose on top of a block whose IL was received after it was processed in `on_block`

**bridge-bot** 16:02
<potuz0> we do not need to check at all that the il is available

**potuz** 16:02
The whole point is that there is no longer a need to check for it

**potuz** 16:02
rather we mark the IL available when we receive it

**bridge-bot** 16:02
<mikeneuder> but i shouldn’t attest to a block that i dont have an IL for

**potuz** 16:02
this is the difference between a validity condition and a head filtering condition

**bridge-bot** 16:02
<mikeneuder> funny you switched from TG to discord hehe

**bridge-bot** 16:03
<mikeneuder> ok gotcha, we want a head filtering condition. that makes sense (re @InclusionList_bot: <potuz> this is the difference between a validity condition and a head filtering condition)

**potuz** 16:03
I dislike the TG interface, I get a ping everytime someone writes there 😄

**bridge-bot** 16:03
<mikeneuder> so it should be in fork-choice somewhere

**potuz** 16:03
Ok, so here's a summary about IL verification:

**potuz** 16:09
- We have an independent handler in forkchoice `on_inclusion_list` this handler checks the signature of the summary, request the EL to check the validity and puts a `in_available = true` in the corresponding node in forkchoice. for ease of implementation I would start by asserting that the beacon block is already imported and say that client can hold the IL until the block is known. 
- We have another handler in `process_execution_payload` that checks the signature of the summary and sends the payload for validation to the EL
- We have another handler in p2p gossip that checks the signature on the summary and performs basic checks (like the proposer is supposed to be submitting an IL this slot or the next one). 

We also need to be careful about the first point: if the beacon block root is explicit in the IL then it is easy to check for which block this IL belongs. However this prevents sending the IL before the block which is a good feature to have. So we send instead the slot and the proposer. This is a little more akward in forkchoice because we can have different blocks for the same slot

**bridge-bot** 16:12
<mikeneuder> incredible (re @InclusionList_bot: <potuz> - We have an independent handler in forkchoice `on_inclusion_list` this handler checks the signature of the summary, request the EL to check the validity and puts a `in_available = true` in the corresponding node in forkchoice. for ease of implementation I would start by asserting that the beacon block is already imported and say that client can hold the IL until the block is known. 
- We have another handler in `process_execution_payload` that checks the signature of the summary and sends the payload for validation to the EL
- We have another handler in p2p gossip that checks the signature on the summary and performs basic checks (like the proposer is supposed to be submitting an IL this slot or the next one). 

We also need to be careful about the first point: if the beacon block root is explicit in the IL then it is easy to check for which block this IL belongs. However this prevents sending the IL before the block which is a good feature to have. So we send instead the slot and the proposer. This is a little more akward in forkchoice because we can have different blocks for the same slot)

**bridge-bot** 16:12
<mikeneuder> and then in validator.md we say that you only attest to a block if il_available is true ?

**bridge-bot** 16:12
<mikeneuder> right ?

**potuz** 16:13
that's probably not needed, probably better to wait up for Francesco on this, it may be easier to tweak `get_head` to do the filtering. And we may need to change the honest reorg spec to allow longer reorgs

**bridge-bot** 16:15
<mikeneuder> ok sg!

**bridge-bot** 16:16
<mikeneuder> still thinking on 2,3 in here! (re @mikeneuder: three remaining questions:
1. when should the IL avaibility check happen for the block ? i removed it from the verify_and_notify_new_paylad function, so maybe it should happen in the process_execution_payload? 
2. does the EL need a signed summary or unsigned? i made it unsigned based on convos, but @gr3999 has a comment saying it might need to be signed for syncing. curious what you think. if its unsigned, we never store that signature, which might be fine but im unsure
3. when should the verify_and_notify_new_inclusion_list get called ? this takes the execution engine as a parameter. in the deneb spec, the verify_and_notify_new_payload call happens happens in the process_execution_payload function. it feels like for the IL it should happen in the p2p validation somewhere ? curious what y’all think)

**bridge-bot** 16:17
<terencechain> 2 needs to be signed, that is `payload.signed_summary` because state transition requires that for `verify_inclusion_list_summary_signature`

**bridge-bot** 16:17
<terencechain> (I just left a comment about that)

**bridge-bot** 16:19
<terencechain> 3 `verify_and_notify_new_inclusion_list` is called on `on_inclusion_list`, that looks good to me. The remining thing is when/how you want to flip `il_available` to true

**bridge-bot** 16:21
<mikeneuder> oh good pt! (re @terencechain: 2 needs to be signed, that is payload.signed_summary because state transition requires that for verify_inclusion_list_summary_signature)

**bridge-bot** 16:21
<mikeneuder> nice

**potuz** 16:21
1. yes, this is the second handler mentioned in my previous message, you verify in `process_execution_payload` the validity of the IL included in the payload. There is **no need to verify availability of the IL** for the current slot when processing the current slot's block. 
2. The simplest is to let the signature in the payload, so that you include a signed summary as it is today. The EL will ignore the signature and the CL will verify it.  I think it's preferable to have the signature outside of the payload in a separate envelope so that the CL assembles the summary and checks the signature, and the EL does not need to keep objects it doesn't care about nor knows how to read. However, this is probably overkill for the PoC at this stage. 
3. This is part of the first handler in my message, in forkchoice `on_inclusion_list` should call the engine and verify it. If it returns without error then you flip the node's bool. The node needs to exist for this before. That's why the comment of asserting that the block is already processed, even though implementations will be different

**potuz** 16:22
The actual implementation in clients will be different: p2p will do a signature verification and then the forkchoice handler will not do it again

**bridge-bot** 16:23
<mikeneuder> ok sounds great!

**potuz** 16:23
also clients will call the EL with the IL and cache the result

**bridge-bot** 16:23
<mikeneuder> ill incorporate this

**potuz** 16:23
so that when the block is synced and added to forkchoice, immediately they set the boolean

**bridge-bot** 16:23
<terencechain> I think two signatures verifications. One on p2p, one one state transition. `process_execution_payload` -> ``verify_inclusion_list_summary_signature``

**potuz** 16:24
I think this is fine

**bridge-bot** 16:25
<mikeneuder> oh my reacts on tg dont show up in discord. acking

**terencechain** 16:32
Sorry for changing the topic to more of an edge case discussion. Say the following
- IL arrives before block
- IL is valid, we cache the result
- Proposer equivocates and broadcasts two blocks
- One single IL should allow the two blocks valid, not one or another
- I think we need to make sure to check this edge case

**jochembrouwer** 16:39
Hey <@750824368438771842> are there any changes proposed for the EL side (I can't seem to find it?). I would love to review it 🙂

**jochembrouwer** 16:40
(I will take on implementing IL in EthJS 😄 )

**bridge-bot** 16:42
<mikeneuder> actually take a peek here: https://github.com/ethereum/consensus-specs/pull/3617/commits/4d5444534e37f7d62e0e036f9a623f8c98042832

since the IL is independent of the block it was gossiped with, we can just store that a given slot has a good IL for it right ? (might need to use the parent_root somewhere, but that is contained in the EL check). then we would just need to check that a slot has an IL for it at some pt, which is the thing we might need to ask fradamt (re @InclusionList_bot: <terence0083> Sorry for changing the topic to more of an edge case discussion. Say the following
- IL arrives before block
- IL is valid, we cache the result
- Proposer equivocates and broadcasts two blocks
- One single IL should allow the two blocks valid, not one or another
- I think we need to make sure to check this edge case)

**bridge-bot** 16:43
<mikeneuder> hey! links are in here (re @InclusionList_bot: <Jochem Brouwer (jochem-brouwer)> Hey @mikeneuder are there any changes proposed for the EL side (I can't seem to find it?). I would love to review it 🙂)

**bridge-bot** 16:43
<mikeneuder> https://notes.ethereum.org/@mikeneuder/il-poc-spec

**bridge-bot** 16:43
<mikeneuder> https://github.com/michaelneuder/execution-apis/pull/1
https://github.com/michaelneuder/execution-specs/pull/1

**bridge-bot** 16:43
<mikeneuder> have to respond to some comments in the EELS spec

**jochembrouwer** 16:43
Thanks 🙂

**bridge-bot** 16:44
<mikeneuder> ofc :D

**bridge-bot** 16:44
<mikeneuder> ty for looking

**jochembrouwer** 16:44
Is the spec up-to-date with the arguments for blob-txs? Before I start to comment about that 😅

**jochembrouwer** 16:45
(execution spec)

**bridge-bot** 16:45
<mikeneuder> not compatible with blobs for now

**jochembrouwer** 16:46
That's fine, but I do not see this in the spec 🤔

**bridge-bot** 16:46
<mikeneuder> ya how does it make sense to denote that ? a check that there are no type 3 txns in the list ?

**bridge-bot** 16:47
<mikeneuder> (eels spec is the thing i understand the least as a warning xD)

**bridge-bot** 16:48
<terencechain> 3 possible ways to key this
1.) slot
2.) parent_hash
3.) slot + parent_hash

I think we probably want parent_hash to be safe (re @mikeneuder: actually take a peek here: https://github.com/ethereum/consensus-specs/pull/3617/commits/4d5444534e37f7d62e0e036f9a623f8c98042832

since the IL is independent of the block it was gossiped with, we can just store that a given slot has a good IL for it right ? (might need to use the parent_root somewhere, but that is contained in the EL check). then we would just need to check that a slot has an IL for it at some pt, which is the thing we might need to ask fradamt)

**jochembrouwer** 16:48
I'm not super deep into how these APIs are structured but I would personally set it into the "Specification" section of the methods, effectively ban 0x03 txs

**jochembrouwer** 16:48
Side-note, where does the chat bridge come from? The bridge works but it feels a bit weird communicating like this 😅

**bridge-bot** 16:49
<mikeneuder> ya can do slot,hash tuple (re @terencechain: 3 possible ways to key this
1.) slot
2.) parent_hash
3.) slot + parent_hash

I think we probably want parent_hash to be safe)

**bridge-bot** 16:49
<mikeneuder> bridge is from telegram. (re @InclusionList_bot: <Jochem Brouwer (jochem-brouwer)> Side-note, where does the chat bridge come from? The bridge works but it feels a bit weird communicating like this 😅)

**jochembrouwer** 16:50
Ah ok great, how do I join this telegram?

**jochembrouwer** 16:50
Can DM me on discord ofc 🙂

**bridge-bot** 16:51
<mikeneuder> if you ping me on TG @mikeneuder i can add u

**bridge-bot** 16:52
<mikeneuder> https://github.com/ethereum/consensus-specs/pull/3617/commits/920fab17713734e5ee7b5f10947f2eef727e4a35 (re @terencechain: 3 possible ways to key this
1.) slot
2.) parent_hash
3.) slot + parent_hash

I think we probably want parent_hash to be safe)

**jochembrouwer** 16:52
Just ping'd

**bridge-bot** 16:56
<jochembrouwer> Before I start asking stupid questions, are this the latest drafts to update the EIP?

https://github.com/michaelneuder/execution-apis/pull/1
https://github.com/ethereum/consensus-specs/pull/3617

(there is no draft PR for ethereum/EIPs yet - right?)

**bridge-bot** 16:57
<potuz0> This is the same subtle point I raised above about different blocks for the same slot, this happens even without equivocation. Slot alone is not good enough, you need slot + block proposer. This leaves only equivocations here, but since we keep the parent hash then it's fine to keep them all. I don't think equivocations matter much here. Validators attest to one of the blocks and this means that whatever block the validators attested has an available IL,  the next builder can propose on top of that one (re @mikeneuder: actually take a peek here: https://github.com/ethereum/consensus-specs/pull/3617/commits/4d5444534e37f7d62e0e036f9a623f8c98042832

since the IL is independent of the block it was gossiped with, we can just store that a given slot has a good IL for it right ? (might need to use the parent_root somewhere, but that is contained in the EL check). then we would just need to check that a slot has an IL for it at some pt, which is the thing we might need to ask fradamt)

**bridge-bot** 16:58
<mikeneuder> why dont you dm me so we dont spam ppl (re @jochembrouwer: Before I start asking stupid questions, are this the latest drafts to update the EIP?

https://github.com/michaelneuder/execution-apis/pull/1
https://github.com/ethereum/consensus-specs/pull/3617

(there is no draft PR for ethereum/EIPs yet - right?))

**bridge-bot** 16:58
<mikeneuder> yup agree (re @potuz0: This is the same subtle point I raised above about different blocks for the same slot, this happens even without equivocation. Slot alone is not good enough, you need slot + block proposer. This leaves only equivocations here, but since we keep the parent hash then it's fine to keep them all. I don't think equivocations matter much here. Validators attest to one of the blocks and this means that whatever block the validators attested has an available IL,  the next builder can propose on top of that one)


### 2024-03-20

**mariusvanderwijden** 10:12
One thing that I thought about today is that we need to have the previous blocks full inclusion lists full transactions when we build our block, so basically at the fcu payload parameters. Should we cache it from the other methods or explicitly add them to fcu?

**potuz** 10:13
We'll include the nonces, you can check against the state directly

**mariusvanderwijden** 10:16
No to build the block

**mariusvanderwijden** 10:16
Not to verify it

**mariusvanderwijden** 10:17
We need the full transactions in our miner

**potuz** 10:20
You need the full transactions in the IL, I don't see why you need the ones from the previous block

**potuz** 10:21
Ah sorry this is exactly what you said (still sleepy) yeah you need to keep a few ILs

**potuz** 10:22
It's better if the EL caches them instead of sending them from FCU, the reason is to let the builder decide which summary to include, not change the builder spec and not transfer back and forth those full transactions over RPC just to build the block

**potuz** 10:23
To be fully safe the EL should probably cache all unfinalized ILs txs

**bridge-bot** 12:40
<mikeneuder> ya so it seems the first call to engine_newInclusionListV1 should cache (on the EL side) the IL transactions needed to build a valid block
[attachment: file_17.jpg]

**bridge-bot** 12:42
<mikeneuder> then when `engine_newPayloadV3` is called, the IL transactions can be checked, the then when self building the block the remaining txns inserted

**potuz** 12:44
To be more specific, you need to keep a `map[Hash32]InclusionList`  where you key by parent `BlockHash` and the target is the full IL since you need to keep the signed summary to include in the payload along with the full txs.

**potuz** 12:44
This map can be pruned on finalization

**bridge-bot** 12:45
<mikeneuder> lgtm!

**terencechain** 14:20
I wrote down some high-level changes to support blob transactions within the existing inclusion list design (EIP-7457). I might have overlooked something crucial, so feedback is appreciated: https://hackmd.io/@ttsao/ryzAw9PRa.

**This is not part of PoC, nor spec**. I'm just interested to understand how difficult it would be to support blob tx for inclusion list

**mariusvanderwijden** 14:49
So it's a mem leak until finalization 🙈

**mariusvanderwijden** 14:50
Not a big fan of caching the inclusion list. Imo the cl should have it and store it and pass it when it wants to build a block

**potuz** 14:50
You can always forget them just one slot after

**potuz** 14:51
And reconstruct them from the imported blocks

**potuz** 14:51
That should be trivial to do

**mariusvanderwijden** 14:51
Wdym? What happens on reorgs?

**potuz** 14:53
So whenever you import a block N based on M for any N > M then you can always reconstruct the full IL for M from N and the txs in M

**mariusvanderwijden** 14:55
Ah you mean for full sync? Yeah sure, but I can't reconstruct it for N when building on top of N

**mariusvanderwijden** 14:55
It's about block building when you don't have the transactions, not block import

**potuz** 14:56
I am pointing that you can't be in this situation

**potuz** 14:56
Let's go case by case

**potuz** 14:57
happy case: you get block N with an IL for N, then N+1 based on N with an IL for N+1 and you are requested N+2 based on N+1, you have the IL for N+1 still so you just build. 
- Reorg case

**potuz** 14:58
you get block N with an IL for N, then get N+1 based on N with an IL for N+1 (and you forget the IL for N) then you are requested to reorg N+1 and build N+2 on top of N. In this situation you still have the block N+1 and the block N, from these blocks you can completely reconstruct the full IL for N and you can build on top of it

**mariusvanderwijden** 15:08
Uff so our reorg procedure needs to reorg and spit out the inclusion lists for all the reorged blocks?

**potuz** 15:08
if you forget them ~~yes~~ (no, see below)

**mariusvanderwijden** 15:08
Why is this easier than just sending them again on fcu with the block parameters?

**mariusvanderwijden** 15:09
If CL wants a block build on top of N, they need to have the IL for N available anyway

**potuz** 15:09
perhaps it can be made optional?  changing unconditionally all the builder spec and passing around twice the IL opens a can of worms

**potuz** 15:10
The CL doesn´t even store the IL

**potuz** 15:10
the CL only passes them to the EL and doesn't store anything

**potuz** 15:10
if the happy case involves 3 roundtrips with the full list of transactions on the IL that would be a lot of unnecessary traffic

**potuz** 15:11
But also your statement above is not true:

**potuz** 15:11
to build on top of  N you only need N and any direct child of it

**potuz** 15:11
you do not need the full list of blocks you are reorging to reconstruct the full IL

**bridge-bot** 16:18
<mikeneuder> updated the ACDC agenda issue with this comment: https://github.com/ethereum/pm/issues/987#issuecomment-2009970451

lmk if i missed anything!

**mariusvanderwijden** 18:42
Did we already limit inclusion lists to 1 tx per address? If not, we need to

**bridge-bot** 18:52
<mikeneuder> do we with the nonce commitment though ? (re @InclusionList_bot: <mariusvanderwijden> Did we already limit inclusion lists to 1 tx per address? If not, we need to)

**bridge-bot** 18:52
<mikeneuder> need to limit to one addr, nonce pair

**bridge-bot** 18:55
<gr3999> tomorrow onwards I target integration with geth and see whats what 😄😅

**potuz** 18:56
why is that?, the IL is ordered


### 2024-03-21

**mariusvanderwijden** 00:57
Otherwise one can sweep the account and the second transaction will not be oncludable anymore

**potuz** 01:14
Oh are we making the funds to pay for gas a hard requirement? This is my lack of knowledge of the execution layer. My understanding was that such transaction would revert with not enough gas

**ajsutton** 01:20
A transaction can't be included at all if there are insufficient funds to cover the intrinsic transaction cost (any ETH being sent + gas limit * effective gas price). Otherwise you wind up doing work to process the tx (even if it reverts quickly) without anyone actually getting paid which opens up DoS vectors.  Also things like nonce validation and other tx validity checks have to pass or the tx can't be included at all.

**potuz** 01:21
Nonce validation would pass

**potuz** 01:21
The question here is about transaction validity itself

**potuz** 01:22
I was under the impression that nonce and base fee were the only factors that would make the tx actually invalid and that others would make it revert

**potuz** 01:22
If we need to access accounts and check for balances that's a different game that is not mentioned at all in the original design

**ajsutton** 01:25
Yeah you definitely need to check balances to know that a tx can be included. The yellow paper specifies them all and you may actually enjoy that format.  I'm guessing the execution-specs pyspecs also lists them all but I can't find them in it currently.

**potuz** 01:25
Balance check is not there in the EE spec

**ajsutton** 01:26
https://github.com/ethereum/execution-specs/blob/master/src/ethereum/frontier/fork.py#L638C7-L638C8 has the key pieces assuming that `InvalidBlock` will invalidate the entire block.

**potuz** 01:27
If this is something that makes the transaction invalid rather than reverting then we need to worry about other issues

**ajsutton** 01:27
nonce, balance and, new to me, checking the account doesn't have code...

**potuz** 01:27
That's not what I'm referring to

**potuz** 01:28
The point is that the execution spec for inclusion lists does not check that the account balance has enough to pay the gas limit

**potuz** 01:28
It only checks that the max fee is enough

**ajsutton** 01:28
That is not sufficient to ensure that a transaction can be included in a block.

**potuz** 01:28
That definitely changes the game

**ajsutton** 01:29
If a block includes a transaction where the account does not have sufficient balance to cover the intrisic cost, the account has code or the nonce doesn't match then the entire block is invalid.

**ajsutton** 01:30
And it has to cover the base fee. There may be other checks added in later forks (I'm looking at the frontier part of execution-specs...)

**potuz** 01:31
That's fine then we have to check balances and either execute them in order or just include one per address. Is there any way that a transaction from a different account can reduce balance on a separate account? I assume this can happen with account abstraction

**potuz** 01:33
If that happens then the system is broken even with one address per list

**ajsutton** 01:33
Currently, the native ETH balance can't be reduced except by sending a tx from that account (given that this has to be an account with no code). Account abstraction would let someone pay the native ETH and be reimbursed either out of band or via ERC20.  Not sure if there are future plans to break that invariant as part of introducing something like native account abstraction.

**ajsutton** 01:35
You might want someone who's done serious execution client work in the past 6 years to verify that, but I think I'm right. 😄

**potuz** 01:35
Account abstraction should be brought them to the next breakout room

**potuz** 01:36
Because the current design breaks if a transaction is includable in N where the IL is sent and it's not in N+1

**potuz** 01:37
If there are plans to break this we need to go back to the design board

**potuz** 01:38
Also the fact that this is an account with no code is also new to me, but probably it's because of the same

**potuz** 01:39
I thought only blob tx were not covered

**mariusvanderwijden** 02:08
Checking that the sender does not have code is kinda theoretical though

**abcoathup** 03:14
Unfortunately <@552133098075193354>'s summary at the end of the breakout call for the next phases can't be heard on the YouTube recording.
https://www.youtube.com/watch?v=GVdkDXZTtnw&t=3552s

**mariusvanderwijden** 04:10
Just fyi, inclusion lists also make empty blocks impossible

**barnabemonnot** 09:05
How do you mean? If there is no transaction with a max fee high enough to pay the N+1 base fee, the IL could be empty, and so would N+1 be. But otherwise I think it's a feature that ILs force proposers to not propose empty block if they can help it, it's actually a great defence against multi-block MEV. If we move to missed slot penalties (which imo only makes sense in an execution tickets future, not with the current staking landscape), someone controlling multiple slots in a row has to propose sth to not receive the missed slot penalty, and has to propose something non-trivial to satisfy the IL.

**mariusvanderwijden** 09:08
(Assuming non-empty il)

**mariusvanderwijden** 09:10
At the beginning of the slot we build an empty block and update it when a block building cycle finishes. With a non-empty il, we need to apply the il to that initial block as well, if someone found a dos, this would make the affected clients not produce blocks instead of producing empty blocks. Not really an issue in my opinion, just interesting

**mariusvanderwijden** 09:14
Oh, we need to make the validity requirement for the txs in the il that they pass current basefee and the next step up (assuming a max block)

**potuz** 10:06
Yeah that's already in the spec

**bridge-bot** 12:32
<mikeneuder> catching up on discussion. i too, like potuz, was under the impression that the only thing that can invalidate a txn that was valid in slot N in slot N+1 was:
- nonce reuse in slot N
- gas not being high enough to covered the new base fee.

this is one of the core assumptions written in https://ethresear.ch/t/no-free-lunch-a-new-inclusion-list-design/16389#h-2-core-mechanics-3 (see observation 2)

i remember explicitly vitalik talking about the AA implications and saying it was fine. ill dm him to confirm again

**bridge-bot** 13:08
<mikeneuder>
[attachment: file_18.jpg]

**bridge-bot** 13:08
<mikeneuder> initial set of thoughts!

**bridge-bot** 14:40
<nero_eth> When did the nonce get back into the summary, and why? I was thinking that the nonce-less design makes the no-free-DA property possible in the first place?
Wasn't there agreement that having the nonce inside the summary opens up for strange attacks?

**bridge-bot** 14:45
<potuz0> nonce is to avoid keeping the previous addresses in the state

**bridge-bot** 15:05
<nero_eth> I have to check the specs but dealing with nonces initially feels dangerous

**mariusvanderwijden** 15:05
I don't think it is

**mariusvanderwijden** 15:05
It's way better than putting the addresses into the state

**mariusvanderwijden** 15:05
Thats super jank

**bridge-bot** 15:06
<nero_eth> Cannot really comment on that but I believe you

**bridge-bot** 15:06
<potuz0> @marius how about the balances though

**bridge-bot** 15:06
<potuz0> you will need to have them

**bridge-bot** 15:12
<potuz0> what's the danger you see? (re @nero_eth: I have to check the specs but dealing with nonces initially feels dangerous)

**mariusvanderwijden** 15:14
I don't need the balances in the inclusion list summary, I have them in the full transactions

**bridge-bot** 15:14
<potuz0> no the point is that you will need the balance decreases in the previous block

**bridge-bot** 15:14
<potuz0> ahh this bot sucks, will be there (re @InclusionList_bot: <mariusvanderwijden> I don't need the balances in the inclusion list summary, I have them in the full transactions)

**potuz** 15:15
The issue is that now if you get an IL to verify in the payload of N+1 , and there's an address that is in the summary but not in the payload. Then you need to go and check if that address had a balance decrease in the previous block

**potuz** 15:16
if we wanted to keep this future AA safe

**mariusvanderwijden** 15:16
Ah yeah I don't

**mariusvanderwijden** 15:16
:D

**potuz** 15:17
lol, I know nothing about execution, seems to me that there are strong fights about it

**bridge-bot** 15:17
<nero_eth> things like spamming and skipping a nonce, and individual ways mempools are handled. There were just a bunch of potential attacks leveraging some strange mempool behavior (total limits, limit per address, etc) in the past. 
I was thinking that taking out the nonce was a super nice way to prevent problems with the nonce but if there're none and we have looked into it already, then good :) (re @potuz0: what's the danger you see?)

**mariusvanderwijden** 15:17
This doesn't play well at all with AA

**potuz** 15:18
can you give me a specific attack? I can't see how you spam on the IL

**mariusvanderwijden** 15:19
I'll try to write up some of my thoughts on the shortcomings/pitfalls of the current il spec tomorrow

**bridge-bot** 15:22
<nero_eth> idk, more thinking out loud. Maybe putting a tx with nonce 100 in the IL and gossip multiple txs with nonces 1-99. Try to fill caches or push out stuff that shouldn't be pushed out. But ya, I don't have a real opinion on that - have to check the curr. specs first. (re @InclusionList_bot: <potuz> [reply]: can you give me a specific attack? I can't see how you spam on the IL)

**ryanleeschneider** 15:22
Somewhat orthogonal, but related to allowing more than 1 tx per address: I feel like this is deviating from the "spirit" of IL at least how I understand it where it's to unblock individual censored _transactions_ not _accounts_.  By definition a future nonce tx isn't executable, so it can't really have been censored yet right?

**potuz** 15:30
if the tx comes with nonce 100 and the current state has nonce 0, then the IL is invalid

**bridge-bot** 15:32
<mikeneuder> very keen to hear this! (re @InclusionList_bot: <mariusvanderwijden> I'll try to write up some of my thoughts on the shortcomings/pitfalls of the current il spec tomorrow)

**bridge-bot** 15:33
<mikeneuder> are these shortcomings independent of AA stuff ? (re @InclusionList_bot: <mariusvanderwijden> I'll try to write up some of my thoughts on the shortcomings/pitfalls of the current il spec tomorrow)

**bridge-bot** 15:34
<mikeneuder> FYI for those not on the ACD, MAXEB, EIP-7251 was marked as included. and it seems like ILs was given the CFI (candidate for inclusion) label

**bridge-bot** 15:34
<mikeneuder> the discussion will continue in the ACDE next week and the final call on if ILs get in would come then or at the next ACDC

**pawandhananjay** 15:37
how does the EL decide which txs it wants to put in the IL? is it spec'd out or does everyone have different implementations?

**mariusvanderwijden** 15:37
*considered for Inclusion

**mariusvanderwijden** 15:38
I think that doesn't need to be specced

**pawandhananjay** 15:38
what's geth's criteria?

**mikeneuder** 15:41
can just greedily build a smol block

**mikeneuder** 15:42
most neutral (select top n million gas txns based on tip)

**mariusvanderwijden** 16:02
Right now: all transactions originating from accounts that ever send a transaction over the rpc, or which are manually set as 'local' will be added to the il

**potuz** 17:10
FWIW, I left some comments regarding this a few months back. I think that reorgs are important to consider https://hackmd.io/VBZ4iT_7QTqMMqm52JcUPw

**bridge-bot** 17:37
<mikeneuder> ty <@504202741933932544> and <@491624610215886849> for comments on the consensus spec! addressed. only one i was unsure on was this:

https://github.com/ethereum/consensus-specs/pull/3617#discussion_r1533730641

q: do we need to sign full IL for gossip given we can ignore future ILs (given IL receipt is idempotent)?

my feeling is it is still nice to sign, so that someone cannot perform the following:
1. hear a valid IL
2. copy the signed summary (which has the proposer signature)
3. insert garbage transactions
4. flood the network with bad ILs

this feels annoying and could end up in a situation where most of the network sees an invalid IL first. this could be a dos if i have to check a ton of invalid ILs before finding the valid one. but would love to hear more thoughts on this, @potuz0 @terencechain

**bridge-bot** 18:47
<mikeneuder> one other small commit based on what @terencechain said in the ACDC: updating the fork-choice filtering to depend on the IL availability: https://github.com/ethereum/consensus-specs/pull/3617/commits/37ca0c9ce610c329498a3d17359357d0f4ed309c

**bridge-bot** 18:47
<mikeneuder> from an old msg from @fradamt; a convo with Dustin and @potuz0
[attachment: file_19.jpg]

**bridge-bot** 18:48
<mikeneuder> please lmk if anything else in the spec needs updating! still using this pr: https://github.com/ethereum/consensus-specs/pull/3617/commits/37ca0c9ce610c329498a3d17359357d0f4ed309c

**bridge-bot** 18:49
<potuz0> Left a comment

**bridge-bot** 18:49
<potuz0> It's not that simple

**bridge-bot** 18:50
<mikeneuder> is this the honest reorg thing you were mentioning earlier ?

**bridge-bot** 18:51
<mikeneuder> the length 2 reorg

**bridge-bot** 18:51
<potuz0> Kinda, that's a different beast to tackle later. Here the issue is that if you see a block that has an IL that comes and is based on one that doesn't, you should allow it to be head

**bridge-bot** 18:51
<potuz0> Regardless of reorgs

**bridge-bot** 18:52
<potuz0> So you have three blocks 1, 2,3, no reorgs. 2 didn't have an IL, 3 does

**bridge-bot** 18:52
<potuz0> During 2 your head is 1

**bridge-bot** 18:52
<potuz0> During 3 your head is 3

**bridge-bot** 18:53
<mikeneuder> i see. so maybe only do the IL availability check at a leaf node ?

**bridge-bot** 18:53
<mikeneuder> that’s the extra condition ?

**bridge-bot** 18:54
<potuz0> And it's not trivial to do

**bridge-bot** 18:54
<potuz0> Because once you remove the leaf then the parent becomes a leaf

**bridge-bot** 18:55
<potuz0> In the above example, if 3 also doesn't have an IL, then 1 is your head

**bridge-bot** 18:56
<mikeneuder> how is this handled for blobs ? feels like a similar problem, no ?

**bridge-bot** 18:57
<mikeneuder> just curious how you were thinking about it

**bridge-bot** 18:57
<potuz0> It's very different for blobs

**bridge-bot** 18:57
<potuz0> For blobs it's a validity condition

**bridge-bot** 18:57
<potuz0> Which is the whole thing we want to avoid

**bridge-bot** 18:58
<potuz0> A block with an unavailable blob never makes it to forkchoice

**bridge-bot** 18:59
<mikeneuder> right. in your specs, did you have a technique for this ?

**bridge-bot** 19:00
<potuz0> No, because for ePBS it makes sense to make it a validity condition since there are more edge cases to deal with: many consecutive CL  blocks can be "empty" and you need to enforce compatibility with ILs

**bridge-bot** 19:01
<mikeneuder> ok sg! will think on this and consult mr fork choice @fradamt :D

**bridge-bot** 19:03
<mikeneuder> seems to be the only lingering q. if anything else comes up in the prototyping, please LMK! happy to continue refining the specs as much as is helpful

**potuz** 19:08
There are different options that you can take here, typing on a phone so it may be slow
- do nothing on filtering, then go backwards on head: loop up until you find a block with an IL (this considers votes for every branch including those without an IL)
- consider all blocks with or without an IL and then add the condition to recover the full IL from the EL 
- do the filtering completely by first removing all final branches that consist of blocks without ILs

1) The simplest is 1 and it's probably the least safe. 

2) has a problem with AA, the EL can no longer recover the full IL by knowing the last two blocks because there are transactions that may have never been included!

I think the AA issue is more serious than what you take it to be

**bridge-bot** 19:10
<mikeneuder> ok ty, this is very very helpful. let me think on it a bit more

**rjected** 21:46
Is the AA issue wrt native account abstraction?

**bridge-bot** 22:06
<potuz0> yes the AA issue is that it restrict it to being impossible for account A to allow account B to spend ETH in its behalf (re @InclusionList_bot: <rjected> Is the AA issue wrt native account abstraction?)

**rjected** 22:11
What I meant to ask, is which instance of an AA feature? 2938? I understand that the balance checks will be difficult in that case, but that would also have to be solved in mempool rules for whichever AA construction is being referred to. In that case, could the same tx validity checks just apply to ILs as well?

**rjected** 22:13
mainly because AA is like, m different features x n implementations of those features rn. and I think each one also has to solve this problem

**bridge-bot** 22:14
<potuz0> Why would you need to do the same check? the situation here is that you receive a payload N+1 that includes a summary and there is no transaction in payload N+1 and N from that address. Now you need to check if during the  previous payload N, the balance in that address decreased. Doesn't seem to me something you need to deal with in your mempool impl (re @InclusionList_bot: <rjected> What I meant to ask, is which instance of an AA feature? 2938? I understand that the balance checks will be difficult in that case, but that would also have to be solved in mempool rules for whichever AA construction is being referred to. In that case, could the same tx validity checks just apply to ILs as well?)

**bridge-bot** 22:15
<potuz0> Notice that here you don't even have a transaction

**bridge-bot** 22:15
<potuz0> you only have an address and a nonce

**rjected** 22:24
I see, I think I was confused before. To make sure I understand now: you are trying to make sure that the only reason why a tx was not included in a payload (after its address, nonce is in a summary), is because it was made invalid in the previous block. And let's just pick sponsorship, let's say we have some contract that pays for all gas. It's not enough to check balance decreases for senders in the summary. Do you basically need the full tx which you don't have?

**rjected** 22:29
or, hmm, not sure if sponsorship is the right failure case

**potuz** 22:33
So the full situation is this.  We live in a world where a transaction with `from` entry, address `B` can modify the ETH balance of address `A`. 
- The proposer of N has sent an IL summary that contains address `A`, nonce 10. 
- You run a validator and haven't even seen any IL (just to make the example easier) 
- The builder of N+1 has sent a payload, he included the summary that contains address `A` but there is no transaction from adress `A`. 
- You check the nonce, and the nonce of address `A` is still `9`. 

In the "current" design you will declare this payload as invalid because the transaction from `A` has not been seen neither in `N+1` nor `N`. However, to be fully AA safe we would need to 
- You check that the ETH balance of `A`actually decreased between payload `N` and payload `N+1`, thus you declare that the block is valid.

**potuz** 22:33
hope this clarifies the situation

**rjected** 22:36
This makes sense, thx for the explanation!

**bridge-bot** 22:41
<mikeneuder> could the summary contain a commitment to the sender, nonce, and the pre state balance ?

**bridge-bot** 22:43
<mikeneuder> so the conditions for the il entry being satisfied are
- nonce at address is higher/equal to what was in entry, or
- balance is less than what was in the entry

**bridge-bot** 22:55
<potuz0> I obviously don't know execution to know if these are the only conditions to invalidate a tx... From the combo yesterday I got two relevant things:
1) I need to read the yellow paper and probably geth implementation.
2) one example is if tx from B deploys code in A somehow, if this were possible this would also invalidate the IL tx

**bridge-bot** 23:04
<mikeneuder> agree!! super good to get EL expert opinions here

**mikeneuder** 23:05
<@360491619402776577> <@543900561460822016> for geth visibility

**potuz** 23:49
Besides geth, I'd say we listen to the people working on different candidates to AA, they may have some strong oppinions on the matter


### 2024-03-22

**bridge-bot** 00:00
<mikeneuder> absolutely!

**lightclient** 12:39
I think the issue is a bit more complicated because we're actually abstracting the validity conditions of a transaction. An account could say that if they account balance increases beyond a certain level, txs from the account are invalid. Or maybe on odd blocks, the tx is invalid. EIP-2938 and (afaik) 4337 gets around this by having tx pool validation rules, but the core protocol rules end up being very simple (if the arbitrary validation phase passes, allow tx to continue to execute, spending the senders balance). 

To confidently say in the protocol, we'd need to run the validation both at block N to know the IL was validly constructed with a tx which could be included in N and in the block N+1 the transaction was no longer valid. I don't think that is a huge lift, but I don't think we should enshrine behavior around the balance

**potuz** 13:13
Thank you for this, this was my worry and hunch, it seems to me that these issues become a bit of a headache with regards to the current design of ILs

**potuz** 13:15
IMO this mostly becomes a political discussion on whether we should ship ILs as-is and constrain the future AA design space or later adapt ILs if necessary, or to first solve for the most abstract of designs of AA. I don't want to get into that discussion, but <@415548822983278593> already left his oppinion on the matter during the call.

**bridge-bot** 13:17
<mikeneuder> right. i dmed Yoav for his perspective too!

**potuz** 13:58
Been thinking about this and I don't like any filtering option in forkchoice: pruning the nodes without an IL may end up with your head reversing ffg, I am starting to think that the only fully formal method may be reconstructing the IL from the EL. This itself may not be possible to do in a full AA compatible way

**bridge-bot** 14:08
<mikeneuder> yup, been thinking on it too and i think i agree. one idea (from vitalik):

the initial version of ILs commits to nonce and balance, thus compatible with baseline aa features of “authorized sending”. thus the il commits to 
- addr
- nonce
- balance

and an entry is valid of 
- nonce is geq summary nonce
- balance < summary balance

the more “exotic” AA features (that we aren’t sure will be enshrined) could be inelligible for IL inclusion (e.g., they have less strong CR guarantees). personally this seems reasonable to me, given we are uncertain about timeline for 4337 enshrinement.

**potuz** 14:14
But this has nothing to do with the issue I'm referring to 🤣

**bridge-bot** 14:15
<mikeneuder> hehe sorry, i was fully convinced i had caught up to you xD

**bridge-bot** 14:15
<mikeneuder> you are talking about reconstructing the IL ?

**bridge-bot** 14:16
<mikeneuder> @fradamt and i were discussing this

**bridge-bot** 14:23
<mikeneuder> / fork choice filtering generally. 

what if you didn’t care about validating/reconstructing the IL except for at the leaf node you are considering for the head ?

**potuz** 14:25
You need to reconstruct the IL for whatever node is your head, this is doable in the current design, not so in an AA compatible way

**smartprogrammer** 14:46
<@750824368438771842> i was thinking about inclusion lists and was wondering if we have thought about blob transactions. Can blob transactions included in inclusion lists (my assumption is yes given nothing prevents it from the spec)? And how can they affect the size of data being transfered on p2p network?

**bridge-bot** 14:48
<mikeneuder> hi Ahmad! in the PoC, we haven’t been considering them (would be a check that no type 0x03 transactions are in the list). terence wrote up a small doc considering this (beyond the scope of the EIP): https://hackmd.io/@ttsao/ryzAw9PRa

**bridge-bot** 14:51
<mikeneuder> which kinda fits with my overall feeling for ILs (and relates nicely to the AA discussion). 7547 feels like a first step. a really good first step that (i) is useful, (ii) helps collect data, (iii) paves the way for the endgame of CR. additional features to: support blobs, work with all types of endgame AA functionality, add committee-based enforcement, can and should be added.

**bridge-bot** 14:52
<mikeneuder> but we cannot do it all in one swing IMO. ICYMI, basically the argument presented here: https://notes.ethereum.org/@mikeneuder/the-case-for-ilectra

**0xevan** 17:08
where do these bridge-bot messages come from?

**bridge-bot** 17:10
<potuz0> ahh it seems I can't include you nor can I create a link, it's a TG channel, but anyway TG sucks compared to Discord in which everyone has visibility (re @InclusionList_bot: <0xevan> [reply]: where do these bridge-bot messages come from?)

**0xevan** 17:12
ah, sad. I guess I will just participate from discord then 😆

**0xevan** 18:04
for an IL endgame, is there a max size that an IL can grow to? E.g. start at a 3m gas limit, but end at a 100% of block (e.g. 30m/40m gas limit + blob gas limit )? Is the endgame goal to end up with an IL that is 100% encompassing? Or too early to say

**bridge-bot** 18:06
<mikeneuder> that would be my ideal! i really like the idea of the IL being essentially the “template block” constructed by the proposer. the builder can arbitrarily reorder and insert, but must include the set of txn specified in the IL. this has the benefit of also making the default IL production path equivalent to the default local block building path (e.g., greedily build max size block based on highest tipping txns)

**bridge-bot** 18:11
<mikeneuder> but def early to say! i think part of why ILs in electra make sense is that the version we settled on seems fully upgradable to all these endgame gadgets (re @InclusionList_bot: <0xevan> [reply]: for an IL endgame, is there a max size that an IL can grow to? E.g. start at a 3m gas limit, but end at a 100% of block (e.g. 30m/40m gas limit + blob gas limit )? Is the endgame goal to end up with an IL that is 100% encompassing? Or too early to say)

**bridge-bot** 18:11
<mikeneuder> so getting it in derisks future upgrades, allows us to get real prod data, and is a credible commitment to preserving the neutrality of ethereum blockspace!

**realbigsean** 22:11
does this work? https://github.com/ethereum/consensus-specs/pull/3617/commits/37ca0c9ce610c329498a3d17359357d0f4ed309c#r1536270643

**potuz** 22:20
Added a reply, I think it's just the same as the situation where we don't have an IL for the last block and the incoming block (the child) does have one. We still shouldn't consider the parent for head. Without guarantees of IL reconstruction

**realbigsean** 22:23
the child would validate the parent,  no? the child should have the summary or the prior block?

**potuz** 22:26
yes, and the fact that the child is valid guarantees that the IL for the parent is available, however, you still don't have it, so if you need to reorg to the parent, you need to reconstruct it to propose

**terencechain** 22:31
Do we need an IL rpc request over p2p? Like what happens if we get a block and it has sufficient weight >70% at 4.5s. Attempting to reorg that might be a hard

**potuz** 22:32
We need that anyway, but you can't rely on that on `get_head`

**realbigsean** 22:33
I see.. but is this really an issue? if you haven't seen *any* IL for that slot you miss your proposal. it'd be the same as not seeing a parent block when the rest of the network has

**potuz** 22:34
I agree this is mostly theoretical, however it's a formal statement about forkchoice and we've learned what it does to have holes in it. It is not the same as not seeing a block though: in the latter case you don't even include the children in forkchoice. This was the easiest option to design: you don't include the block in forkchoice if you haven't seen an IL, but this leads to split views

**potuz** 22:35
Given the **current** status of affairs the easiest way out is to have an API call that requests the EL to reconstruct the IL, but this is 1) not nice at all and 2) constrains AA and it may become impossible to fulfil.

**realbigsean** 22:37
>  it's a formal statement about forkchoice and we've learned what it does to have holes in it
good point 😂

**realbigsean** 22:38
> This was the easiest option to design: you don't include the block in forkchoice if you haven't seen an IL, but this leads to split views
Yea I don't think this works

**realbigsean** 23:09
So, I'm still thinking this isn't a fork choice issue though.. fork choice remains correct and consistent across attestations and proposals. `get_head` returns the right thing, the fact that you can't construct the block on top of this head seems like a separate issue. You could get the IL via RPC as <@363800010518822915> suggested, or via engine API if possible, or download it from another beacon's HTTP API or whatever, the point is the data exists. You probably couldn't do these in time to propose but I'm not sure having this complete in time for proposal should be a requirement.

**potuz** 23:10
I think head should always be a block you're able to locally attest for and propose on top of it

**potuz** 23:11
Requesting it by RPC is something that you would have already done

**realbigsean** 23:11
you can attest to it though, right? cause you've seen a parent?

**potuz** 23:11
By the time you're hit by this issue the RPC call either failed or not

**potuz** 23:12
no you can't attest for these blocks

**potuz** 23:12
and the issue with proposals is not entirely trivial

**potuz** 23:12
because the proposer of N can never broadcast the IL if he wants

**potuz** 23:12
and just send it to the builder of N+1

**potuz** 23:12
so even if you request it by RPC you will not have the IL for N

**potuz** 23:13
therefore you should not consider N for head under any circumstances unless you reconstruct the IL

**realbigsean** 23:18
right.. I was thinking this would be resolved by the weight of other attesters. But this essentially boils down to lazy attesting  🤔

**potuz** 23:23
Oh no, in the example above, the block N will have zero attestations for it, but it's colluding with N+1 that builds on top of it anyway

**potuz** 23:23
you cannot recover the IL at all from peers, but you know it's available cause N+1 passes validation. You could reorg both blocks if you want

**potuz** 23:24
but only if N+1 is late

**potuz** 23:25
and somehow that's the key of the matter: in the situation above, if N+1 is late, honest validators should vote for N-1 and not N

**realbigsean** 23:27
right

**realbigsean** 23:33
Huh this is making me think “the time at which it was available to you” matters.. so my suggestion was to determine this at block import to fork choice but maybe it should be before the attestation deadline of the block’s slot

**realbigsean** 23:35
So at block import you’d have to check you were prior to the attestation deadline to give the block a “true” IL availability bool

**potuz** 23:50
Nah, the thing I like the most about decoupling this is that you don't need to do any synchronization: you just have to completely independent handlers in forkchoice `on_block` takes care of checking for block validity. `on_inclusion_list` takes care of inclusion list validity and availability. When your VC calls you to give you a proposal or an attestation your forkchoice should choose head based on a block that is both valid and has an available IL

**potuz** 23:50
that's it

**potuz** 23:51
no synchronization required for the two independent checks


### 2024-03-23

**lukaszrozmej** 02:12
Can someone explain me: https://discord.com/channels/595666850260713488/892088344438255616/1220517235785859092

**potuz** 02:16
Already Marius described the reason. It's to keep the state transition as a function that depends only on the incoming block and the current state, and not add a dependency in the previous block

**lukaszrozmej** 09:30
But current nonce is in the state, again I don't get why the complication

**potuz** 09:35
That's the point. Since you already have nonce in the state, you don't need to commit also addresses from the last block to the state. 

The situation is this. You receive a payload for N+1 with a signed summary that contains an address `A` but no transaction from that address. Is the payload valid or invalid? 
Well, you need to see if the summary was already satisfied in the previous block. So either
- your state transition function depends on the previous block and you look up the transactions from it.
- you save the addresses that sent transactions in the previous block to the state and now you look there.
- You send the expected nonce from the address in the summary and now you only need to check that the nonce that you have in the state actually matches this

**bridge-bot** 13:31
<mikeneuder> so is this enabled by changing the honest reorg length to 2? because if all the honest attesters are voting for n-1 then you (slot n+2 proposer) need to build on that and reorg out n-1 and n? (re @InclusionList_bot: <potuz> and somehow that's the key of the matter: in the situation above, if N+1 is late, honest validators should vote for N-1 and not N)

**bridge-bot** 13:31
<mikeneuder> 100% (re @InclusionList_bot: <potuz> [reply]: That's the point. Since you already have nonce in the state, you don't need to commit also addresses from the last block to the state. 

The situation is this. You receive a payload for N+1 with a signed summary that contains an address `A` but no transaction from that address. Is the payload valid or invalid? 
Well, you need to see if the summary was already satisfied in the previous block. So either
- your state transition function depends on the previous block and you look up the transactions from it.
- you save the addresses that sent transactions in the previous block to the state and now you look there.
- You send the expected nonce from the address in the summary and now you only need to check that the nonce that you have in the state actually matches this)

**potuz** 13:46
This is independent of reorgs or not. There are many subjects being discussed with regards to forkchoice. Yes, if we do relax the condition and allow depth two reorgs, I think in the above scenario, honest validators would have to reorg to N-1. However, the formal problem persists: what happens if you have `k` consecutive blocks for which you haven't seen an IL, and then a block comes late? do you keep as head `N-k`? This is not viable: `N-k` may not be FFG compatible with your store's head and such a reorg may be impossible. I can't see other ways to harden forkchoice here other than making the availability a validity condition (not put in forkchoice the block, something that we ruled out as dangerous already) or making it mandatory that you can always recover a full for a payload `N` from the payload itself and any of its children (something that constrains account abstraction)

**realbigsean** 14:16
> or making it mandatory that you can always recover a full for a payload N from the payload itself and any of its children (something that constrains account abstraction)
i feel like this is the way to go cause this does work with the status quo, right? then when we know what AA will look like we could change ILs to suit them

**potuz** 14:20
It does work today, the caveat is that the endpoint itself will not be "pure", the EL will be required to have two blocks to return the right IL, I assume this is why <@520034910149410861> didn't like this approach, but I think the current options we have for filtering are worse.  I have no opinion set with regards to AA, still feel very disappointed that I didn't know the txs would not be includable instead of reverting, so would take the EL experts' opinion on the matter.


### 2024-03-25

**mariusvanderwijden** 09:10
I don't get it, why should this be compatible with aa?

**mariusvanderwijden** 09:12
I think the only way to make it compatible is if aa would increment your nonce, but that would make recovering from a bad aa relayer impossible

**mariusvanderwijden** 09:13
We've been brainstorming a bunch about it, but can't find a way to make it work. I'll write down <@1000001410538151996> and my ideas on it later, maybe we can inspire a solution ;)

**potuz** 10:29
<@&595685821026271242>

**pawandhananjay** 12:30
sorry i missed this msg last week.
The flooding the network with bad ILs won't work if the transactions are invalid since they won't be propagated over the gossip network. 
If you see the invalid IL first, you just reject it and don't propagate. So i don't think it's a DoS risk

**mariusvanderwijden** 13:05
My thoughts on Inclusion lists atm
[attachment: message.txt]

**potuz** 13:08
This is in line with the above. AA compatibility seems to be a deeper problem than originally thought

**mikeneuder** 13:08
agree

**mikeneuder** 13:09
thinking on it more

**mariusvanderwijden** 13:19
I think our core observation is that AA makes block building np-hard (by tying the validity of one transaction to potentially multiple others) and this is fine as long as you can just choose to not include any transaction.

**potuz** 13:23
I think this is not the way to think on how to solve this problem: instead of trying to build a block with this tx or to exclude it, what you need to think is in the difficulty of block validation, not construction. That is, if the builder tries to include the tx in the IL and fails, then he should be able to skip it and validators should be able to recognize this and declare the IL satisfied anyway. That's the difficulty and not in block production

**mariusvanderwijden** 13:23
Yep, that would enable free DA though

**bridge-bot** 13:24
<fradamt> I agree, I don't see how you can do that without including the full tx and creating free DA

**potuz** 13:26
Not in principle if you can identify the failure to inclusion with metadata purely in the summary

**mariusvanderwijden** 13:30
In principle yes, but in order to identify the failure, you would need to include the whole transaction in the metadata, creating free DA again

**mariusvanderwijden** 13:32
No matter how you identify the failure (touched accounts, calls to Auth, etc) you can always create a transaction that does something different between when it was included in the list and the final execution. (Based on beacon randomness, blocknumber, etc)

**potuz** 13:34
Hmm those changes would make the transaction not includable after 3074 or revert?

**mariusvanderwijden** 13:36
It would make it not includable

**potuz** 13:37
Can you give me the inclusion conditions? I was told the other day that we consider only nonce, compatibility with base fee, availability of funds and signature. What else is there?

**mariusvanderwijden** 13:37
Availability of funds

**potuz** 13:40
Is it not in that list above?

**potuz** 13:40
I am not following

**mariusvanderwijden** 13:42
You add the following transactions in the inclusion list: 
1) tx that sets x = true on a contract
2) tx that triggers a function on that account that does Authcall if x == true and spends all funds from account A
3) a tx from account A

Individually all transactions are includable, in sequence they are not (the third one can not be included because A doesn'thave enough funds). A miner could reorder them, but I could create another example that you can not reorder.

**potuz** 13:47
Still, you can check all this from the summary: you validate that these tx can be included in N right now, so we know that the funds are available now. The builder for N screws this for whatever reasons. The builder for N+1 can't include some of these txs. You can prove that it could include them in N purely from data in the summary (if you include the balance in the above example) and therefore you can allow the payload

**mariusvanderwijden** 13:50
But you would still get the free data availability

**danielknopik** 13:50
Thus making the IL conditional? Then you would need to prove that it can not be included in N + 1, right?

**danielknopik** 13:51
This is hard because there might be a tx order where it IS possible to include them

**mariusvanderwijden** 13:51
And finding the right tx order is NP

**potuz** 13:52
The order can be specified in the IL itself. At N you validated that the txs are includable at N+1 if the first tx that is missing is from A you check the balance before and after N, if it decreased you ignore it

**potuz** 13:53
The summary can be an ordered list

**danielknopik** 13:53
Creating an opportunity for the IL to be MEV'd, I think

**potuz** 13:54
That's a separate issue

**pawandhananjay** 13:54
can you include the balance for each address at pre-state of N. changing of balance for the address can be grounds for non-inclusion in the IL in N+1 maybe

**potuz** 13:54
We can go that route of discussion but will deter from the current one

**potuz** 13:54
That's what's mentioned above

**mariusvanderwijden** 13:55
Again free DA

**potuz** 13:56
How?

**potuz** 13:56
The tx is not included anywhere

**pawandhananjay** 13:56
the free DA is what exactly? the balance info?

**mariusvanderwijden** 13:57
You need to send the transactions belonging to the inclusion list to the miner, otherwise we might not have them

**potuz** 13:57
So?

**mariusvanderwijden** 13:57
If you can make a transaction unincludable you don't need to pay for the data it has

**pawandhananjay** 13:57
but that isn't getting included on chain

**mariusvanderwijden** 13:57
But it needs to be provided to all validators

**potuz** 13:58
This doesn't cause free da

**potuz** 13:58
The current methods, regardless of AA already suffers from this

**mariusvanderwijden** 13:59
We're about to board our flight, we will come back to this in 15 hours 🤢

**terencechain** 14:00
Buy Internet, tim will refund 😂

**danielknopik** 14:00
He can't refund sleep :D

**pawandhananjay** 14:00
don't worry, we'll change the entire spec by the time you land

**mariusvanderwijden** 14:02
Oh I think I have another issue, a malicious mev miner can add transactions that provide a lot of mev if ordered in the right way, but missorders them in the inclusion list. Only they will be able to order them in the correct way to extract the mev. So we would need to make the ordering of the il fixed anyway (maybe)

**potuz** 14:02
I think I'm worried a step further than <@360491619402776577>: I think there are designs to deal with the validation conditions listed above: balances, nonce,etc. But I think there aren't any designs for the general AA we may enshrine

**potuz** 14:03
I always thought ordering in the IL should be strict and even tob, but I don't want to get back to the whole MEV flame wars

**mariusvanderwijden** 14:03
I'm going to buy internet, but its probably spotty

**barnabemonnot** 14:08
i'm ready if you are 😄

**potuz** 14:09
Nah, I'm trying to salvage my desktop that fried in the storm

**pawandhananjay** 14:18
if we think specifically about 3074, invalidating a tx in an IL because its  balance changed between pre-state of N and applying the IL at N+1 should be good enough right?

**potuz** 14:48
I think so

**bridge-bot** 16:05
<mikeneuder> ya i still like the balance change check and fancier future AA stuff makes those acct inelligible for IL

**terencechain** 16:27
Has anyone written and committed the change to the new balance change check condition in the current spec? Keen to look what it looks like

**bridge-bot** 16:33
<mikeneuder> nope been holding off bc im hesistant to change it if we immediately revert. lol. been a lot of back and forth. the change is super simple, just add a balance to the summary entry and check it like the nonce check in the stf.

**bridge-bot** 16:33
<mikeneuder> can do so later today if we are confident its worth seeing

**potuz** 17:00
I want to stress that the balance thing is not a full solution in that it makes the forkchoice issue much harder to solve: it makes it impossible to recreate the IL from the two blocks

**potuz** 17:01
I think this problem goes deep and it requires rethinking, we shouldn't rush to commit to any quick patch right now

**bridge-bot** 17:08
<mikeneuder> the point being: attester at slot N+1 cannot know if there is an IL available just from seeing the payload of slot N and slot N+1, they actually need to see the IL itself.

**bridge-bot** 17:08
<mikeneuder> is that right ?

**bridge-bot** 17:10
<adietrichs> I have only followed along passively a bit here, but I am somewhat confused. So the current issue is that the IL design is fundamentally not forward compatible with a potential future enshrinement of "arbitrary validity condition" AA. and in addition, would require an adjustment either to the IL design or to 3074 to be compatible with that?

If that's the situation, I am not sure I understand the jump to "we need to hold off with ILs for now". To me:
- ILs are a strong priority
- they do not create legacy bloat (vs say opcodes that need to be supported forever)
- it is entirely unclear whether we will ever enshrine AA and in what form (and if so likely still several years away)
- 3074 compatibility, while a symptom of this general AA issue, is not in itself hard to fix. and 3074 inclusion in prague is far from certain anyway.

To me these all strongly motivate moving ahead with ILs for Electra, and then potentially move to some IL 2.0 design in the far future where we might actually get serious about enshrined AA (if ever)

**potuz** 17:12
~~Correct~~

**potuz** 17:13
Oh no Mike

**potuz** 17:13
I meant the IL for N can't be reconstructed from N and N+1

**bridge-bot** 17:15
<mikeneuder> right thats what i meant ya. but don’t i only need to know if the IL is available for the current slot, which depends on receiving the gossip msg anyways ? (re @InclusionList_bot: <potuz> I meant the IL for N can't be reconstructed from N and N+1)

**bridge-bot** 17:16
<potuz0> The problem is that it makes N+1 not reorgeable and if N becomes the head the network deadlocks

**bridge-bot** 17:17
<mikeneuder> what about if we bound the IL availability condition to considering heads that were produced in the given slot (according to the timestamp)

**bridge-bot** 17:18
<potuz0> What about it?

**bridge-bot** 17:18
<mikeneuder> dont see the deadlock there, everyone gonna vote for the heaviest chain and the next proposer going to build on it and gossip the il

**bridge-bot** 17:19
<potuz0> No one has the IL for N, how do you produce a descendent?

**bridge-bot** 17:22
<mikeneuder> and you are saying the slot N+1 payload that got reorged had a summary that it claimed to satisfy, but no honest attesters saw the corresponding list of txns with that summary ?

**potuz** 17:23
Yes

**bridge-bot** 17:23
<mikeneuder> (thinking out loud) what if you only required a signed summary if the parent block is from the previous slot

**potuz** 17:23
That defeats ILs

**potuz** 17:23
It makes it constant price to censor

**bridge-bot** 17:23
<mikeneuder> well you’d have to reorg

**bridge-bot** 17:24
<mikeneuder> like you’d have to reorg out the previous block to avoid its IL

**potuz** 17:24
No need to reorg: simply not reveal the payload

**bridge-bot** 17:25
<mikeneuder> like if you control N and N+1 ?

**bridge-bot** 17:25
<mikeneuder> if you control N, N+1, then ya you can ignore the slot N-1 IL

**potuz** 17:26
No, I saw an IL in N that I don't want to be included. I pay a large bid on N+1 and I don't include my payload. The builder of N+2 is not required to include the summary

**potuz** 17:26
I successfully censored with a single block

**bridge-bot** 17:26
<mikeneuder> ya probably annoying amount of games opened up there

**potuz** 17:26
Defeats the whole design of forced ILs

**bridge-bot** 17:26
<mikeneuder> /end thought experiment

**potuz** 17:28
<@415548822983278593> I would agree with you if there weren't many teams heavily invested and developing on AA on many fronts. It seems that the ability of one account to allow spending by others is ubiquitous in all such designs and this very idea is incompatible with the current design of ILs. I think this is a fundamental mismatch that needs to be clarified

**bridge-bot** 17:29
<mikeneuder> so the main FC issue you see is this reconstruction thing? would love to hear @fradamt take too, stepping out for a bit

**potuz** 17:30
Reconstruction is not the only solution, but it's one, the others have their own problems

**potuz** 19:11
Funny thing is that ePBS is not subject to this problem because of block slot. If the IL for N wasn't available and N+1 is built on top of N, validators will not vote for N+1 because their head was N-1 still

**terencechain** 22:39
I spent the day reading up on EIP-3074. Luckily, Dom's post also came out today: https://domothy.com/eip3074/
I found this particular line interesting: `The latest version of the EIP also allows for the invoker to spend Ether from the balance of the authorized EOA`
Seems like the older version of the EIP wasn't the case

**bridge-bot** 22:51
<potuz0> yeah, I think that it's simply a waste of time to push for inclusion of ILs without involving the 3074 authors/implementers or finding a complete satisfactory solution that it is at least compatible with that. It may well be that 3074 can be adapted to ILs, but keeping this discussion separated seems silly to me (re @InclusionList_bot: <terence0083> I spent the day reading up on EIP-3074. Luckily, Dom's post also came out today: https://domothy.com/eip3074/
I found this particular line interesting: `The latest version of the EIP also allows for the invoker to spend Ether from the balance of the authorized EOA`
Seems like the older version of the EIP wasn't the case)

**lightclient** 23:13
The original version of 3074 also allowed for ether transfer, but it was restricted during one of the early pushes for inclusion (berlin or london I think) out of extraordinary caution. We have always considered it a reasonable feature of 3074 (thus the extValue paramater that was a long a part of the stack args which we hoped to activate in a future fork)


### 2024-03-26

**potuz** 00:09
~~Ok, so I'll ask the heretic question: how about dropping the condition of balance for inclusion?  how can it be that it is a DoS vector? whomever includes it has already done the simulation and knows how much it can gather from that transaction... or even that builder can simply check for balance before and decide not to include.  I admit I am a complete ignorant here but I fail to see how this causes a DOS. Apologies for taking this channel to learn the basics of execution, I should probably spend the time actually reading the yellow paper, but I feel that many things also may have changed their justification/footing with the move to PoS~~

**potuz** 00:29
Ah stupid me it's an obvious DA issue, it's not a DoS

**potuz** 00:29
Not used to think about execution indeed

**mariusvanderwijden** 05:50
Oh, I was under the impression that 3074 was able to spend another accounts ether balance

**mariusvanderwijden** 05:53
Ah nvm , getting mixed signals here

**bridge-bot** 12:40
<mikeneuder> sorry can you expand, does 3074 present the balance issue or no ?

**pawandhananjay** 13:37
wondering if there's a legitimate case where both of these could happen

1. address a is getting censored on chain 
2. address b is using one of the AA mechanisms to execute a tx on behalf of address a which changes account state related to address a

If (1) is true, then shouldn't the AA tx by b also be getting censored?
If address a is able to use an AA mechanism to get some tx in through the non-IL route, then is it really being censored at all?

My point is that we could very well think of ILs as primarily a censorship resistance mechanism and if there are other AA routes for a censored tx to get included, then maybe that tx does not belong in the IL. 
we could add a simple validity condition like a balance change as grounds for non inclusion of an IL tx and not think of too many elaborate scenarios that are made possible by future AA schemes

**potuz** 13:38
how does this solve any of the problems mentioned above?

**bridge-bot** 13:41
<potuz0> ohh interesting, this channel misses all threads in Discord :)

**potuz** 14:20
https://hackmd.io/@potuz/BkWngLly0
cc <@491624610215886849>

**lightclient** 14:20
it's possible that A is being censored for a certain action and not being uniformly censored

**potuz** 14:22
<@520034910149410861>. <@360491619402776577> Please take a look at the issue of committing to the state the addresses of the payload, It was claimed that nonces would be a solution, but I claim they are not. Since the nonces in the included summary are not verified, you still need to grab the state prior to appying the parent block to verify them. This is avoidable by Francesco's approach of committing the addresses in the paylaod to the state, but for balances and 3074 this is simply impossible, this is the main observation of the above document

**mariusvanderwijden** 14:26
I don't fully understand your message, but yes the document does show one of the issues of 3074 and inclusion lists (maybe or maybe not the main one)

**potuz** 14:27
The issue with nonces is that they are broken even without 3074

**mariusvanderwijden** 14:28
Not if you only allow one tx per account I think

**potuz** 14:29
I imagine that the validation of the payload of N+1 was supposed to be "the summary has address `A` and nonce `n`, I do not see a transaction from `A`  in this payload, but the nonce is `n+1`  so it must have been included in the previous payload, therefore I consider this entry satisfied"  but in fat the nonce in the summary may be lying! so you still need to go grab the state before you applied the previous payload and check that it was exactly `n`

**lightclient** 14:29
i guess i missed the switch to using nonces instead of gas limit?

**potuz** 14:29
the switch to nonces was a proposal to avoid committing the addresses to the state

**potuz** 14:30
but I claim that they are useless

**potuz** 14:30
and moreover, it seems that you can't even solve this issue for the balances if you want to consider 3074

**lightclient** 14:31
hmm i guess i don't understand why what you proposed doesn't work

**potuz** 14:31
what did I propose?

**lightclient** 14:32
https://hackmd.io/@potuz/BkWngLly0#Transactions-that-become-invalid

**lightclient** 14:32
"proposed solution"

**potuz** 14:32
oh the point is that the addition of nonces was to avoid having to look into the state pre-parent block

**potuz** 14:32
but that is unavoidable, so we may as well commit the addresses as Francesco was doing already

**lightclient** 14:33
what do you mean by commit the address?

**potuz** 14:33
to have a contract where all the "from" addresses for transactions in the last payload are stored

**potuz** 14:34
so when you validate N+1 and you have an address in the summary that is not satisfied in the payload, you check if that address is in the contract,

**potuz** 14:34
then you know that the entry was satisfied in the previous block

**potuz** 14:34
all this is still incompatible with 3074

**potuz** 14:34
but works except that

**lightclient** 14:37
why not:

1. Proposer makes IL pre N.
2. Builder constructs N
3. If the builder includes something from the IL in N, the IL is satisfied. If the balance of an account in the IL decreases in N via 3074, the IL is still satisfied. If neither is true, IL not satisfied)
3. Proposer makes IL pre N+1
4. Builder constructs N+1
5. Suppose the IL wasn't satisfied in N, now it must be satisfied in N+1. Same three cases, check if tx satisfying IL is directly included. If not, check balance- if less than original amount, consider IL satisfied via 3074. If neither are true, consider N+1 invalid

**lightclient** 14:38
forget the nonces for this, assume gas limit again ^

**potuz** 14:38
that's what described in the doc

**lightclient** 14:39
right, and why is this incompatible with 3074?

**potuz** 14:40
there are 2 issues raised in the doc:
1- It still requires the EL to access the state pre-applying the parent block to check what the right balance for that account was before applying the parent payload. 
2- It has the forkchoice problem that the full IL cannot be recovered: the proposer can be malicious and not send the IL to anyone except the next builder that will satisfy it

**potuz** 14:40
Problem 1 may not be so horrible (but it's something that we have tried to avoid forever) adn problem 2 does not have a solution yet

**lightclient** 14:41
1) the EL looks at the balance of each account not satisfied after `N` is applied and then again when `N+1` is satisfied, no?

**lightclient** 14:41
i don't understand this "before applying the parent payload"

**lightclient** 14:42
2) kinda out of my element, but why not just reject blocks where the IL is not available? Is it not like if the block body is not available for a header?

**potuz** 14:43
1) the EL does not have an IL for N when importing N, it may appear only in the payload of N+1
2) Because this leads to a ton of other design decisions about head split views and re-requesting blocks and a lot of things that led us to decouple the IL from the block

**potuz** 14:44
https://hackmd.io/yPfmTKKXQqS1_EzD_M70bg

**potuz** 14:44
that's the main reason for 2) IMO

**lightclient** 14:45
wait, on 1) i thought the IL for N was for N and N+1? So the txs in the IL must make it in either N or N+1? So as you import N you have the IL for it?

**potuz** 14:45
notice that even if the EL had an IL for `N` when importing N, **it may not be the one that ultimately the builder of N+1 includes!**

**potuz** 14:46
on N the proposer sends an IL that needs to be satisfied by N+1 and some of these tx may be satisfied in N, but the validators do not know why IL actually will be satisfied until N+1

**potuz** 14:46
validators are required to attest they saw one valid one, but not which valid one

**potuz** 14:46
so you cannot know which balances you need to prefectch

**potuz** 14:47
Gotta go grab lunch

**lightclient** 14:47
thanks, will keep thinking about this

**potuz** 14:47
Probably better talk this on the audio breakout channel it's easier

**lightclient** 14:48
yeah sure ping me if you're around later

**potuz** 15:23
I'm around whenever you want to chat

**potuz** 15:27
oops, no ping <@543900561460822016>

**lightclient** 15:46
hey im around

**lightclient** 15:46
in the party chat now

**potuz** 15:48
Apologies waited a little bit and jumped on a different call, can come back in an hour

**lightclient** 15:48
okay sg

**bridge-bot** 17:32
<mikeneuder> another take trying to explain this problem if useful!
[attachment: file_20.jpg]

**bridge-bot** 17:33
<mikeneuder> so the real question is, can we treat ILs like blobs in the fork-choice perspective?

**bridge-bot** 17:35
<mikeneuder> e.g., dont load the block into the fork-choice view unless it has an accompanying IL. to me it seems like that + the balance check solves the problem!

**bridge-bot** 17:40
<terencechain> I think this was discarded due to head split views (re @mikeneuder: so the real question is, can we treat ILs like blobs in the fork-choice perspective?)

**g11tech** 17:41
umm have been out of touch of the latest here: but whatever we do, please make sure that the IL can be constructed with the arrival of next block

i.e. my current lodestar POC just sync ranges without IL and its very convinient to sync and then only need ILs for the tip and even if its not available, the node could participate on basis of tip's parent if tip 's execution is valid and satisfie's parent IL.

please let it not be totally like blobs where ILs need to be synced for all blocks in a particular window.

update on my POC is that: except signing part lodestar is done , and there are issues that need to be sorted out on the EL integration (whenever they will, waiting on the EL )

**g11tech** 17:43
also have picked up EL side of things on ethereumjs side (just going with nonces thing and will update basis on whatever is concluded here)

**bridge-bot** 17:44
<fradamt> I still haven't fully caught up with the last few weeks. Can someone explain the desire to not write something to the EL state, which iiuc has lead to introducing nonces?

**bridge-bot** 17:46
<fradamt> If we were to be ok with doing that, can we just write all addresses for which either there is a tx or a balance change?

**bridge-bot** 17:47
<mikeneuder> the goal here was to simplify the el spec to not need to store the addrs of the parent block summary entries in the state. if you just sign over a nonce, then you could just check that the nonce at the end of the next block is equal to what was committed to in summary (re @fradamt: I still haven't fully caught up with the last few weeks. Can someone explain the desire to not write something to the EL state, which iiuc has lead to introducing nonces?)

**bridge-bot** 17:48
<mikeneuder> if we were ok writing addresses to state you mean ? (re @fradamt: If we were to be ok with doing that, can we just write all addresses for which either there is a tx or a balance change?)

**bridge-bot** 17:49
<fradamt> I guess telegram reactions are a bad idea here. Yes, this is what I mean (re @mikeneuder: if we were ok writing addresses to state you mean ?)

**bridge-bot** 17:52
<mikeneuder> the idea being: writing all addresses that have a balance change or a transaction included in slot n to prune which il summary entries need to be satisfied in slot n+1

**bridge-bot** 17:52
<mikeneuder> ?

**bridge-bot** 17:53
<fradamt> yeah, just the previous approach but including address with balance changes as well

**bridge-bot** 17:54
<potuz0> you need to include every single address, even those that didn't send txs (if you want to make it compatible with 3074)

**bridge-bot** 17:54
<mikeneuder> that doesnt solve the reorg issue though right ? agree that feels like it solves the balance change check

**bridge-bot** 17:54
<potuz0> and yeah, it doesn't solve the forkchoice issue

**bridge-bot** 17:55
<fradamt> yeah that's what I mean with "addresses with balance changes as well" (re @potuz0: you need to include every single address, even those that didn't send txs (if you want to make it compatible with 3074))

**bridge-bot** 17:55
<mikeneuder> dont see how the il splitting views things differs from what you can do w blobs (re @terencechain: I think this was discarded due to head split views)

**bridge-bot** 17:59
<mikeneuder> can you describe briefly how it differs ?

**bridge-bot** 18:18
<potuz0> sucks to have to switch networks to just thumb up :)

**bridge-bot** 18:26
<mikeneuder> xD

**bridge-bot** 18:38
<terencechain> it's pretty much the same, but ideally we want to avoid that if possible, unless there's a strong reason to follow (re @mikeneuder: can you describe briefly how it differs ?)

**bridge-bot** 18:42
<mikeneuder> right. future compatability with 3074 feels like a compelling reason to me! if ILs dont meaningfully increase the damage a proposer can do to the network by splitting (eg they can already split with selective blob revelation), then it doesnt seem like a deal breaker to me!

**potuz** 18:53
ePBS already fixes all of this 😄

**potuz** 18:54
The IL may not be available, the blocks can be put in forkchoice and still head will keep being the last block with the available IL 🙂

**bridge-bot** 19:20
<mikeneuder> what is the differentiation factor with ePBS ? bc there is block slot voting ?

**bridge-bot** 19:30
<potuz0> Yeah that's one alluded in the last post. There're more differences in dealing with empty blocks (re @mikeneuder: what is the differentiation factor with ePBS ? bc there is block slot voting ?)

**potuz** 20:50
<@750824368438771842> just in case it wasn't up there. In ePBS the forkchoice issue doesn't exist at all. The IL availability doesn't even matter if it's for validity or not because regardless of block slot, the honest validators won't vote for the CL block if the IL is not available, then the builder will not reveal and because of builder safety, the block can't become canonical

**bridge-bot** 21:25
<mikeneuder> gotcha

**bridge-bot** 21:25
<mikeneuder> still feeling this! (re @mikeneuder: dont see how the il splitting views things differs from what you can do w blobs)

**bridge-bot** 21:25
<mikeneuder> if the proposer can already split, what does il do to make it worse


### 2024-03-27

**potuz** 11:26
It's funny how even the blob availability is solved in ePBS: the proposer doesn't even have them, nor the KZG commitments, and the builder can broadcast them way before his reveal time (just like ILs in the current design). So any split by the builder only makes things worse for him and it doesn't reorg the CL block

**bridge-bot** 12:10
<mikeneuder> i wish i was onboard with ePBS! but i still hold that we don’t have an adequate design that makes sense for electra. i still think ILs are totally worth doing given they allow us to get something in for this fork and they address the crux of the issue that ePBS tries to solve for.

seems to me like

`balance check & blob-style treatment for ILs`

is a nice compromise between what the IL mechanism was concepted as and the practical realities of implementing it in the protocol. (re @InclusionList_bot: <potuz> It's funny how even the blob availability is solved in ePBS: the proposer doesn't even have them, nor the KZG commitments, and the builder can broadcast them way before his reveal time (just like ILs in the current design). So any split by the builder only makes things worse for him and it doesn't reorg the CL block)

**bridge-bot** 14:38
<mikeneuder> quick pulse check for CL devs

@potuz0 @terencechain for prysm
<@504202741933932544> @rolfyone for teku
@gr3999 for lodestar

**mikeneuder** 14:38
<@491624610215886849> for lh
<@654267572107083777> for numbus

**bridge-bot** 14:39
<mikeneuder> curious if you think the PoC can go ahead with 
- `balance check in summary` + `only consider block for fork chioce if IL is available`

**bridge-bot** 14:39
<mikeneuder> again, feels like a nice compromise :D

**bridge-bot** 14:42
<gr3999> but the following block resolves the IL availability of the block even if IL not available right?

**bridge-bot** 14:42
<gr3999> i dont wanna sync IL in range sync

**bridge-bot** 14:42
<mikeneuder> no infortunately :( we cannot depend on the reconstruction with the 3074 issue (re @gr3999: but the following block resolves the IL availability of the block even if IL not available right?)

**bridge-bot** 14:42
<mikeneuder> you would treat ILs just like you treat blobs

**potuz** 14:42
This all feels to me like this:
[attachment: qidc3pilkva21.jpg]

**bridge-bot** 14:42
<gr3999> thats terrible

**bridge-bot** 14:43
<gr3999> lemme dm you to understand this bit

**bridge-bot** 14:44
<mikeneuder> xD my counter argument. what changes between now and when we would alternatively enshrine (re @InclusionList_bot: <potuz> [reply]: This all feels to me like this:
https://cdn.discordapp.com/attachments/1210529202458071050/1222556445929902160/qidc3pilkva21.jpg?ex=6616a56a&is=6604306a&hm=9ec42b874f381698c3a9f211ca487b1129b38150347f153b3f59acb2b98e1164&)

**bridge-bot** 14:51
<mikeneuder> ok here is an idea: 

we are in our usual setup. 
- slot n+2 proposer is trying to build on slot N block after slot N+1 block is reorged. 
- slot n+1 payload was valid, meaning that for each addr:  there was a txn  or there was a 3074 txn that withdrew some balance.
- lets assume for Addr 0x0a, there was a 3074 transaction from a different address that drained the balance.
- when reconstructing the IL, can i use that same 3074 transaction to satisfy the IL?

**bridge-bot** 14:52
<mikeneuder> so that is, an IL transaction either 
- is from the address
- OR reduces the address’ balance

**bridge-bot** 14:53
<gr3999> if n+1 block is excuted by the EL, it knows what the actual "senders" are and can collect them

**bridge-bot** 14:53
<mikeneuder> but we care about the situation where there is an address in the IL that doesnt show up as a “sender”

**bridge-bot** 14:53
<mikeneuder> it is only satisfied by the fact that the balance is drained

**bridge-bot** 14:55
<gr3999> i would then prefer the original parent senders in state idea and only have senders in IL

**bridge-bot** 14:56
<gr3999> not rely on balances

**bridge-bot** 14:58
<mikeneuder>
[attachment: file_21.jpg]

**bridge-bot** 14:58
<mikeneuder> ok i think this is a huge breakthru!!

**bridge-bot** 14:58
<mikeneuder> so basically you can reconstruct

**bridge-bot** 14:59
<gr3999> yes EL can collect these when it executes the block

**bridge-bot** 14:59
<mikeneuder> perfect :D

**bridge-bot** 15:00
<gr3999> this way range sync stays easy

**mikeneuder** 15:01
<@543900561460822016> <@360491619402776577> for viz

**bridge-bot** 15:13
<tbenr> Sorry guys I'm off, traveling, the entire week. I'll catch up on Tuesday (re @mikeneuder: quick pulse check for CL devs

@potuz0 @terencechain for prysm
<@504202741933932544> @rolfyone for teku
@gr3999 for lodestar)

**bridge-bot** 15:21
<mikeneuder> have a nice trip!

**mariusvanderwijden** 15:22
Yep you might be able to reconstruct, but that adds a huge overhead and edge cases to block processing. It feels very much like whack-a-mole

**bridge-bot** 15:35
<mikeneuder> i get that it feels like that, but these feel like fundamental features that we are going to have to address either now or in the future. i dont think there is a silver bullet that will improve the protocols ability to identify and include transactions without admitting free DA and being fully compatible with 3074 and enshrined 4337

**bridge-bot** 15:49
<gr3999> i think it doesn't matter if the EL does the reconstruction or not, but the fact that it CAN be done is good enough for me to import blocks in the forkchoice on range sync and then wait for a gossip block to be imported with a blob like availabilty check for the node to actually have a Execution + IL valid head for it to participate in attestations

**bridge-bot** 15:51
<gr3999> and if the reorg occurs to a head on which the node has not actually imported an IL (which it can still do passively for N accesstors from the tip), then it fails to participate in block production same way as todays block production fails if you have a SYNCING forkchoice head

**bridge-bot** 15:53
<gr3999> for above to work I just want the property that child block's validity can satisfy the summary (which is also embedded in child block's execution payload)

**bridge-bot** 15:55
<gr3999> now there could be liveness failure when majority of nodes go down and join a super minority network, which is where an EL constructed IL could have helped

**bridge-bot** 15:58
<gr3999> and hence would very much want this support from EL

**ryanleeschneider** 18:42
Tangential question: will the IL be included in the "eth1" block or block header in any way?  Just curious if ELs not directly involved in block building will have any visibility into the IL used to build blocks.

**potuz** 18:43
The IL will not be included in blocks, the summary however is included in the "eth1" block in the current design


### 2024-03-28

**lukaszrozmej** 11:31
but why inclusion list doesn't know this as it commits to parent_hash?

**potuz** 11:34
Is the difference between having a state transition function of the form
```
state_transition(block, parent_state) -> state
```
And a state transition function of the form
```
state_transition(block, parent_block, grandparent_state) -> state
```

**bridge-bot** 12:52
<mikeneuder> should we present on 7547 in the ACD ?

**bridge-bot** 12:58
<mikeneuder> https://github.com/ethereum/pm/issues/982#issuecomment-2025124944

**bridge-bot** 12:58
<mikeneuder> gonna go for it

**bridge-bot** 15:10
<nero_eth> Is the reason the nonces are back in the summary good enough to now cause this 3074 issue?
I liked the previous nonce-less summary design more as it can never be invalidated. Nonces make things ugly

**bridge-bot** 15:11
<mikeneuder> nope not to do with 3074 issue!

**bridge-bot** 15:11
<mikeneuder> to do with not storing the parent addresses in state

**bridge-bot** 15:11
<mikeneuder> but the more urgent issue is the 3074 one. all other decisions are downstream of that imo

**bridge-bot** 15:11
<mikeneuder>
[attachment: file_22.jpg]

**bridge-bot** 15:11
<mikeneuder> from my talk, for ref

**bridge-bot** 15:11
<mikeneuder>
[attachment: file_23.jpg]

**bridge-bot** 15:13
<nero_eth> but wouldn't removing the nonce from summary resolve that. Slot n+1 would reject the block in n bc it didn't see a valid IL and n+2 build on top of n+1. What am I missing? (this wouldn't even require to remove the nonce I guess, just reorg block in slot n?)

**bridge-bot** 15:13
<potuz0> @nero_eth I think I showed that nonces in the summary are completely useless

**bridge-bot** 15:15
<mikeneuder> the issue is independent of nonces. (re @nero_eth: but wouldn't removing the nonce from summary resolve that. Slot n+1 would reject the block in n bc it didn't see a valid IL and n+2 build on top of n+1. What am I missing? (this wouldn't even require to remove the nonce I guess, just reorg block in slot n?))

**bridge-bot** 15:15
<potuz0> The assumption is different: n+1 here is "malicious" and is the only one that actually has a full IL (re @nero_eth: but wouldn't removing the nonce from summary resolve that. Slot n+1 would reject the block in n bc it didn't see a valid IL and n+2 build on top of n+1. What am I missing? (this wouldn't even require to remove the nonce I guess, just reorg block in slot n?))

**bridge-bot** 15:15
<mikeneuder> if address 0xaa is in the IL summary 0xbb can spend all the balance making the txn from 0xaa invalid

**bridge-bot** 15:19
<nero_eth> right, this should be two questions: 
why are nonces back if there'd be ways to do it without? (having a list instead of a list of tuples inside blocks feels cleaner)

**bridge-bot** 15:19
<nero_eth> I now see why option 1 is scary.. basically, if my IL gets censored by others, then my whole block won't make it on-chain

**bridge-bot** 15:32
<potuz0> nonces are useless in the summary

**bridge-bot** 15:32
<potuz0> you can't trust them therefore you anyway need to go grab the previous state

**bridge-bot** 15:32
<potuz0> therefore they don't solve the problem we started with

**bridge-bot** 15:33
<potuz0> I think we should forget about nonces in the summary and move on


### 2024-03-30

**terencechain** 14:51
https://github.com/ethereum/pm/issues/1000 

1000!

**bridge-bot** 14:52
<mikeneuder> lots of issues xD


### 2024-04-02

**bridge-bot** 21:06
<mikeneuder> is there any value in speccing out the 
1) commit to balances
2) make IL availability part of fc 
solution ?

**bridge-bot** 21:07
<mikeneuder> . (re @mikeneuder: i wish i was onboard with ePBS! but i still hold that we don’t have an adequate design that makes sense for electra. i still think ILs are totally worth doing given they allow us to get something in for this fork and they address the crux of the issue that ePBS tries to solve for.

seems to me like

balance check & blob-style treatment for ILs

is a nice compromise between what the IL mechanism was concepted as and the practical realities of implementing it in the protocol.)

**bridge-bot** 21:13
<mikeneuder> like my arg is: we did the poc to find these issues, we found and issue, we have a solution.

**bridge-bot** 21:14
<mikeneuder> the issue isnt “the spec complexity of the solution” its the “this is a patchwork hacky solution” sentiment

**bridge-bot** 21:15
<mikeneuder> which is fine if thats the case, but that is more fundamental then, the spec needs to be ironed out

**bridge-bot** 21:15
<mikeneuder> re: (re @InclusionList_bot: <potuz> [reply]: This all feels to me like this:
https://cdn.discordapp.com/attachments/1210529202458071050/1222556445929902160/qidc3pilkva21.jpg?ex=6616a56a&is=6604306a&hm=9ec42b874f381698c3a9f211ca487b1129b38150347f153b3f59acb2b98e1164&)

**bridge-bot** 21:31
<potuz0> Problem at this stage for me is that ePBS solves all of this, so I'll invest my time in having the best POC I can for ePBS. I'll adapt it for ILs as much as I can but I feel we start to diverge here: all these hacks will be different in what I'm specing (re @mikeneuder: re:)

**bridge-bot** 21:32
<potuz0> Even the blob validity condition is solved in ePBS cause the kzg commitments don't need to be in the beacon block

**bridge-bot** 21:33
<potuz0> So there's no argument as to the head split view with blobs

**bridge-bot** 22:23
<mikeneuder> ok in that case im pretty tempted to not put much more time and energy into ILs in the meantime then. its pretty obvious at this point that prysm/offchain labs has defacto veto power here for IL inclusion in electra (as the team that has spent the most time on this. e.g., without your support they just wont go in, with your support it seems they would given most other teams seemed willing before). so it just doesnt seem like an effective use of time right now. ill write something up eventually about why i dont think epbs solves the 3074 issue nor the split views, but i think we just arent making progress

**mariusvanderwijden** 22:34
I also came to the same conclusion. There are a lot of unanswered questions wrt to inclusion lists still and I don't want to rush something where we don't fully grasp the implications to yet and where the spec is still so fluid. I would rather spend the engineering resources we have on other proposals.
(edit: my personal opinion, not necessarily of the geth team)

**bridge-bot** 23:00
<potuz0> Oh actually I'd suspect offchain labs want this in since optimistic roll-ups can only benefit from less censorship. I just personally think that my time is better spent in what I think it's a solution that can be delivered in the same time (re @mikeneuder: ok in that case im pretty tempted to not put much more time and energy into ILs in the meantime then. its pretty obvious at this point that prysm/offchain labs has defacto veto power here for IL inclusion in electra (as the team that has spent the most time on this. e.g., without your support they just wont go in, with your support it seems they would given most other teams seemed willing before). so it just doesnt seem like an effective use of time right now. ill write something up eventually about why i dont think epbs solves the 3074 issue nor the split views, but i think we just arent making progress)

**potuz** 23:50
<@360491619402776577> what's the number of addresses that can change balance from txs from a different account in 3074, just need ballpark numbers. I suspect this may be large. How much storage/cost to updating the contract with the addresses are we talking about?

**potuz** 23:51
<@122421399213047814> you're active here and may know the answer to that

**potuz** 23:53
Also if there is an extra overhead to store the address that changed balance somewhere, would this affect the gas pricing of authcall itself? (Or whatever the opcode is used to allow a third account to spend)


### 2024-04-03

**potuz** 00:10
I'd expect that at the very least the cost of an SSTORE should be added isn't it?

**mariusvanderwijden** 05:55
Ballpark 4998, 21000 + 4998 * 6000 gas/auth

**mariusvanderwijden** 05:56
(This is without setting up anything, so maybe half in a realistic scenario)

**lukaszrozmej** 07:36
This was also my intuition about IL's that I voiced as some doubts.

Regardless to have a full picture I would like to inquire how you see some reference design for getInclusionList method? As I understand this can work on some heuristics and differ in implementation per client - but what would be your recommendation?

I find two possibilities:
- simple one - just add most profitable mem-pool transactions, to make sure they are not censored
- monitor last X blocks and find transactions in mem-pool that should have been included based on fees, but weren't

**potuz** 09:48
I left some comments here for the boolean that can be implemented today. The same should work for ILs https://hackmd.io/VBZ4iT_7QTqMMqm52JcUPw

**potuz** 09:55
Ah so this doesn't seem too bad, it's about 100Kb cache per block you can do a hot reorg more or less right? Not sure if this is acceptable for the EL, accessing the block per hash is no longer an option, so we need to figure out what to do with balances

**tbenr** 10:10
caught up. I have the same feeling as others. The design seems a bit unclean so far. My concerns are that, if we go for something like this, then ePBS\ET could change the context that IL design will be affected. Moreover, recent mainnet issues with block production and relay made me feel we should prioritize the CL-EL block separation, which will set a more solid base to build IL on top of.

**tbenr** 10:13
I could update my branch with latest spec, but I may start playing with ePBS\ET instead

**potuz** 10:33
I'm trying to split out my ePBS branch with only CL to make it more readable. Will ping <@486501030046203915> for changes for ET, in principle it should not be too different and a layer can be added before hand to sell the slot. But one of the biggest issues I don't know how to deal with is equivocations in the ET world.

**barnabemonnot** 10:35
Thanks, I've been kicking around some ideas on it, hopefully sth more concrete soon

**bridge-bot** 12:19
<mikeneuder> Forwarded from InclusionList_bot: <tbenr> I could update my branch with latest spec, but I may start playing with ePBS\ET instead

**lukaszrozmej** 14:35
We have that boolean but we not set it yet, we could prioritize in now. Should we?

**potuz** 14:42
I think that that simple boolean will have a strong impact on censor resistance. Depending on how aggressive your defaults are, I can see how many validators will keep the defaults

**rjected** 15:21
Those 2 heuristics are good, simple, and should be effective imo


### 2024-04-04

**pawandhananjay** 02:21
sorry I was away for the past couple days moving. 
From reading the chat, my feeling also is that we need more time to think about potential edge cases that account abstraction introduces. 
Also going to start looking into ePBS as it seems to solve both ILs and improve relay related issues that we are seeing on mainnet 
btw thanks a lot <@755590043632140352> for the post explaining the fork choice issue, it was super helpful!

**tersec** 10:00
won't be able to be at the breakout tomorrow, probably, though I also see some discussion of whether people want ILs separately from ePBS. I'm okay either way (yes or no), conditioned on the other aspects already discussed. But I'm absolutely in favor of ePBS, and my preference is to adopt them rather together

**barnabemonnot** 10:55
Could someone walk me through how ePBS solves ILs? I want to understand if the claim is that ePBS solves issues that may be blocking ILs, or if ePBS is viewed as a replacement of ILs, which I don't think it should

**potuz** 11:02
I am working as promised on a fully self contained design but the forkchoice issue is solved by (block, slot) voting without affecting head split views. Writing the full contained spec with the design notes is taking more than expected.

**bridge-bot** 12:52
<mikeneuder> it doesn’t fix the 3074 interaction

**potuz** 12:55
3074 has two problems: it generates a problem in forkchoice by not allowing to rebuild the IL, and it has the validation problem when one receives an IL. The validation problem I agree that one has to resort to methods like keeping the addresses with balance changes, or fallback to reading the balances from the state, or whatever is done for 7457, it must also be done for ePBS. The forkchoice issue is the most important one as it otherwise makes us go backwards months in considerations and bundle everything back together or start dealing with head split views again.

**potuz** 12:55
What ePBS does is makes the forkchoice problem irrelevant: the CL block will be included regardless, and validators will vote for the previous head

**potuz** 19:39
<@360491619402776577> <@122421399213047814> are you around for a quick back-forth by any chance?

**mariusvanderwijden** 19:40
Nope, its past bedtime ;)

**potuz** 19:40
lol, where are you

**mariusvanderwijden** 19:40
berlin time

**potuz** 19:40
ahh crap it's already that late here too!

**potuz** 19:40
well, I'll ping you tomorrow, will specify this my way then 😄

**rjected** 19:42
im in EST, but also free tomorrow!

**potuz** 19:42
EST means you're still in working hours?

**rjected** 19:42
yep

**potuz** 19:42
Ah great so here's a question for you

**potuz** 19:43
The issue is about how to send FCU when you are "building" rather than proposiing

**potuz** 19:44
The proposer sends FCU with payload attributes and in MEV Boost these actually get across the internet to the builder

**potuz** 19:44
so we were skeptical of sending the full inclusion list to the builder in the payload attributes

**potuz** 19:46
now on ePBS the proposer will never send an FCU with payload attributes unless it wants to self-build. The builder will have to send that FCU with payload attributes. The question is, would the EL prefer to have control of the IL or will it rather have the CL deciding these things and requesting. I see two ways of working here: 

- The CL receives an IL over the wire, passes it to the EL and the EL validates it and stores it however it wants

**potuz** 19:46
Then when the CL sends an FCU it only needs to inform "Use an IL from this proposer index and this parent hash"

**potuz** 19:46
The other way would be that the CL stores the full IL and then passes it entirely again when they request a block in the payload attributes

**potuz** 19:47
Which way is better for the EL?

**potuz** 19:47
I have the first one specified already, but I now realized that the second one becomes an option in ePBS

**rjected** 19:56
just to make sure im clear on the difference:
1. EL stores (proposer index, parent hash) -> IL, this is populated from engine calls I assume?
  * this is a full IL? or summary
  * payload building FCU contains (proposer index, parent hash)
2. CL stores
  * IL contains full txs?
  * EL would not have this mapping and would just build around the IL

**potuz** 19:58
So on 1) is exactly like this, engine call and it's the full IL. For 2)  yes, the CL would have to store everything  and then pass it twice to the EL, first for validation and then again to request a block proposal because if the EL did not store the EL the EL will have to receive it again over the engine API. This is why I favour 1, but this forces you to store the map (proposer_index, parent_hash) --> IL

**potuz** 19:59
Currently my engine API for FCU adds these two parameters to the payload attributes the proposer index and the parent hash

**rjected** 20:04
hmmm, well the current engine fcu spec basically says you have to build on top of the `headBlockHash`, not sure what you would do if the head block hash and parent hash are different

**rjected** 20:05
and of course the second option is simpler for the EL, you don't have to prune the map

**rjected** 20:05
because there is no map

**potuz** 20:05
these two are required to be the same I am not adding an extra parameter repeated, I was not clear above

**rjected** 20:05
ah ok, makes sense

**potuz** 20:07
but just to be clear: you need still to build on top of the parent hash, but the `inclusion_list_parent_hash` is a different one, it is the parent of your `head_block_hash`

**rjected** 20:11
hmmm, option 2 does seem simpler on the EL side, either option seems basically the same w.r.t. how the payload building routine is done internally

**potuz** 20:12
Yeah the main question is about sending or not a possibly large list over the wire and doing it twice

**rjected** 20:17
I'm thinking it can't be any worse than a big newPayload json which seems fine, but ofc the first option is more efficient, assuming this is all in memory. I still lean towards option no 2 because pruning seems like a pain to implement, but it's definitely possible.

**potuz** 20:18
yeah, someone is going to have to prune

**potuz** 20:19
but we have pruning already on forkchoice so probably is easier for us

**potuz** 20:19
Thanks for the feedback, I'll add it to the list of things to revisit, I was hoping to finish by this weekend

**rjected** 20:20
ELs do impl pruning as well, for old unfinalized blocks, txpool, etc, so I guess it's just who wants to impl it for the map. So the tradeoff seems clear, max perf payload building -> EL does it, max simplicity El impl -> CL does it


### 2024-04-05

**bridge-bot** 12:49
<mikeneuder> i see the call on the calendar, does that generate a zoom link ?

**bridge-bot** 12:50
<mikeneuder> im prepping for mostly a whiteboard session

**bridge-bot** 13:06
<potuz0> Shit that's today?

**bridge-bot** 13:06
<potuz0> What time?

**bridge-bot** 13:07
<tbenr> in 53min

**bridge-bot** 13:28
<mikeneuder> https://ethereumfoundation.zoom.us/j/82900938377?pwd=bXjtGLWgDr9nSPavVvzNnbzabNKAp3.1

**tbenr** 15:10
ouch

**bridge-bot** 15:10
<mikeneuder> lol

**mariusvanderwijden** 15:10
ok bye

**bridge-bot** 15:10
<terencechain> bear market vibe

**bridge-bot** 15:10
<mikeneuder> was that matt ?

**bridge-bot** 15:11
<terencechain> free account?

**bridge-bot** 15:12
<tbenr> i guess lightclient was the owner of everithing

**lukaszrozmej** 15:12
If we would have a merkle proof of account in IL summary then I can verify it and then the only thing to trust is I need to check grandparents state root, which I can even if I don't have it's state as it's in block header

**lukaszrozmej** 15:13
Thus making block validation not dependent on grandparents state

**potuz** 15:14
Copying here, I think it's fine to leave the summary in ACD

**potuz** 15:14
Here's my take from the call
- Some of us (I think most but Marius and perhaps Lukasz) think that we have a solution for validity
- Some also think that we have a solution for availability if we deal with either RPC requests for head split views or commit summaries to the block. 
- There's a proposal from Enrico to work with the proposed solution for validity and disregard for the time being about availability 
- There's an idea of Lukasz to use any state change in the account in the parent state to consider that for satisfaction of the IL summary entry. 
- Homework for EL devs: either convince yourselves that the solution for validity works or convince us that it doesn't. 
Did I miss anything?

**bridge-bot** 15:14
<mikeneuder> lgtm!!

**potuz** 15:16
<@543900561460822016> For the future, I am curious about your statement about  account abstraction in general. I know I asked you before and failed but I'd like to have a chat for you to explain me the generalized validity conditions. Will this general AA forbid account inclusion or wuold it make it revert?

**tbenr** 15:23
So per my understanding, if the EL state transition stores in the post state the list of accounts "touched" in any ways during the state transition, then it is always possible to verify the summary of the next block, no matter the type of the transaction. Correct?
I guess the evil is in "touched".

**potuz** 15:25
Marius said that they all keep and have access to the parent state, so I consider this problem theoretical only unless someone corrects me

**potuz** 15:26
I think for validity we can assume that the EL has all the info int he parent state as they want and we can specify it as such perhaps

**g11tech** 15:26
although a builder could easily add a tx that "touches" accounts avoiding including censoring tx (so would do a cost analysis of doing that vs profit from block)

**g11tech** 15:26
but it also a way to get out of jam when IL isn't available and builder wants to build block and has a summary

**tbenr** 15:30
ye, "touch" seems like a weak condition

**terencechain** 16:11
I captured the IL call notes #3 here: https://hackmd.io/@ttsao/ryCG0cTJA

**bridge-bot** 16:22
<mikeneuder> tyty!!

**lightclient** 18:48
In the general case it would forbid inclusion (much the same as a tx cannot be included when the balance cannot afford it)

**potuz** 18:49
Has this been specified in some of these EIPs so that I can take a look?

**potuz** 18:50
At some point we either come up with some way of dealing with this abstraction or we start constraining AA designs, but this seems like a fundamental problem down the line

**lightclient** 18:50
maybe check this out https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7560.md

**potuz** 18:50
Thanks! will look into this

**potuz** 18:52
There are three invariants that I can see
- Current one: a transaction can only be invalidated by sending from the same address
- Current 3074: a transaction can only be invalidated by changing the state of the account that sent it (for example spending balances)
-  More abstract version: a transaction can be invalidated by any change in the execution state pertaining any storage slot of any contract.

Seems like the third one destroys completely any hopes for our designs.

**potuz** 18:54
We could in principle require that AA designers include enough annotations in their transactions as to make them compatible with ILs, but this quickly seems to devolve. Given Ansgar's comments before I tend to think that we should aim to solve up to the current 3074 status and no more

**rjected** 19:14
native AA requires so many changes that I really don't think we should try to solve ILs for it today

**lightclient** 20:42
maybe so, but i do think it means we need to be pretty confident that ILs are necessary today. otherwise we risk making a change that isn't strictly required *and* is not compatible with some farther future thoughts on accounts


### 2024-04-08

**potuz** 13:27
Am I right that without 3074, inclusion list validation (not the payload but the inclusion list sidecar) is trivially verifyable without executing anything if we allow only one transaction per address? and as soon as we include 3074, then IL validation requires executing all transactions?

**mariusvanderwijden** 13:29
yes

**potuz** 13:30
damn, so ePBS seems simpler than ILs in the end lol... can we have ePBS without ILs ? 😝  getting tricky to write down the full design doc

**robocopsgonemad** 14:02
was there a recording of the last IL call?

**potuz** 14:04
I think there was one in the <#745077610685661265> channel

**bridge-bot** 15:25
<mikeneuder> Forwarded from lightclient: You can copy the recording information below and share with others
https://ethereumfoundation.zoom.us/rec/share/-edLiweQlFL8sxzKn5sgPyEcDzuifUSzTNKXLqqx-Iusa97XUgQDmpJ1KzXSbXPh.gyVj_3lqHXjFGRXz (https://u15570388.ct.sendgrid.net/ls/click?upn=u001.BGhqzrz1VcIjFe5pPsQgyO9eGRsdn1giPPha2CSFq2Vv7BIHvy1zN5LU7NT0neHjJopHitNSp5ADNzIfm-2FBG3ZGIGXSimdmEWvBU4EtVQJNf5EiKZ4xQCbI4PVenBBocGEKw5RD3BFER3PUiVrSBcnAfrCglnGWlfyIYB180zSeigUiU3gIrR1g9I-2BbAzDMEHbuA_aGekK5KBR8dHqRe1FcBwAha04vC9kqSeOyRx4z1KjP6Eg0vNYaDZFXTN1jY9wijmMsQ7SREx3JN-2Bs8bKN1f6oUqYaHi2kUUf0QwOamYskebCL-2BRcgpoWdTSzrnuKB9jDVArWSQhlYBN6es0EgQ4QMiHpuEjDzi7RM6C9MIdSavmFQvi6-2FN0VqHpLkrjUGJ-2FnVViIm-2FIYjf8AxOIqqU-2B8u2dAP0t9mcJ7vP-2BLfbL-2FW6-2F0vuFLddBe0fIy2lbNwph6P2SFMwVDJ2iQR-2FllS-2BitIU2uiGQsQN79rrA7Vr5nYCLYf8bpcabNCQ8x6g9s8azfCPerbkQqjx-2FPqTovCSjDOWxqq3s1qYNqXt-2F29zfJY8Vhwl3I-2BFueOyi2m6it8Kr4C9TllPcWomjJJbKaIyy-2FaL5xmhpDV3NKKHggwpHPaLC0I9pp2kKdQ8Dqing-2FA450XTq7HhEko1qDfoXs8mlOXbGAr0u-2FuRG0kGlOR4rqfW5bRIf9-2F4h9TRbB5gylUTdyYNagT7MyMvyDbwfj6yGC2-2BM8Sg96w-2B5QyxH-2BRGC2d9iQvUqRWHwSg0ANd1RnLyfuvHFJf21VCRXttzObx2Vr9Yx7amEtsN3JNoy0LDjU0BLN4ke5bD7Df3H1KXGawXDfu8WnRroDK60Z8A0XmAft3nBtpPmjpHApQe6oys-2BnenIVdvHGyIwMtwS44ZO4NXEcpulgmAePIchgV6KF32GA9zBw7pSII8c4-2FNqyJSo9xCRlIq-2F3nbdtC8cettLAfT-2Bm3yh9gzbmjPJ5qaSx3HlbEohXanp2xKW5DxvqS38PpTOBf2sw5tqWpKuy19wqK9Ug)
Passcode: 38%%qe1C

**bridge-bot** 15:25
<mikeneuder> here it is!


### 2024-05-23

**soispoke** 15:44
Anonymous inclusion lists (anon-ILs): https://ethresear.ch/t/anonymous-inclusion-lists-anon-ils/19627


### 2024-06-13

**bridge-bot** 15:49
<hwwang> awaken this channel…! 

https://ethresear.ch/t/one-bit-per-attester-inclusion-lists/19797

**bridge-bot** 16:02
<terencechain> One concern is how much additional latency this adds to the current critical path. With timing constraints, each node already has less than 1 second to process a block. Latency comes from two places:

1. Block proposal: As a proposer, I have to parse the attestations to get the transactions. How does this work with MEV-Boost and builders? Will they be forced to use local blocks?

2. Block processing: Parsing through attestations to get the transactions and penalizing a censoring block is a cross layer action, takes longer and will require additional engine API calls to accomplish this.

**rjected** 19:20
ILs are so back

**rjected** 19:25
one q: how is T chosen?

**bridge-bot** 19:25
<potuz0> In the write-up it's mentioned the highest paying tx

**bridge-bot** 19:26
<potuz0> Say after some time of not inclusion perhaps to guarantee that everyone has it in the mempool. That one my feedback on ethresearch: the problem is that this may cause issues with aggregation

**rjected** 19:28
I thought T was the "max # of bytes", which I think needs to be known beforehand to properly construct the groups, defines how many groups there are etc

**bridge-bot** 19:29
<potuz0> Oh sorry I thought you meant the tx

**bridge-bot** 19:29
<potuz0> That is based on the number of active validators

**rjected** 19:30
ah I see

**bridge-bot** 19:30
<potuz0> I assume, it has to be small cause you want to have only one bit per attestation. I'm very skeptical of the complexity and extra stress that this causes. Doubling the number of aggregates will be an interesting exercise

**rjected** 19:31
hmmm, yeah


### 2024-06-14

**daniellehrner** 10:16
As far as I understand the proposal it wouldn't fix the problems that ILs have with EIP-3074 or EIP-7702. Because while it makes the selection of the IL txs decentralised,  the resulting list still could contain txs that are invalid. Or am I missing something here?

**bridge-bot** 11:50
<potuz0> Yeah that is still the case, the point of the construction is to not give the proposer the right to build the list and instead the protocol itself (re @InclusionList_bot: <daniellehrner> As far as I understand the proposal it wouldn't fix the problems that ILs have with EIP-3074 or EIP-7702. Because while it makes the selection of the IL txs decentralised,  the resulting list still could contain txs that are invalid. Or am I missing something here?)


### 2024-06-19

**soispoke** 15:47
https://ethresear.ch/t/fork-choice-enforced-inclusion-lists-focil-a-simple-committee-based-inclusion-list-proposal/19870


### 2024-06-30

**potuz** 20:56
The following combo I've already had with <@725415098331430932> and <@486501030046203915> now on Twitter lol, so putting here some rehashed thoughts about the only way that I think FOCIL works on ePBS:
1. During slot N, the builder reveals a payload for N at 6 seconds (to be corrected in point 4 and 6 below)
2. During slot N+1, at 0 seconds, two things are happening:
    2.a) The proposer of N+1 is gathering bids for N+1 and preparing its consensus block. 
    2.b) The IL committee is preparing an inclusion list. **This IL consists of transactions that need to be included by N+2**.
    In both cases the proposer and the IL committee have had 6 seconds to validate the payload and submit the IL.  I'm only analyzing the happy case, already have in mind a bunch of edge cases when payload is reorged. 
3. At 3 seconds into N+1, attesters of N+1 attest to the correctness of the N+1 CL block, this includes the correctness of the N payload.  (to be corrected in point 5 below)
4. At 6 seconds during N+1 the builder of N+1 reveals its payload and also an IL aggregate. Some of the transactions from this aggregate may have been invalidated by the block he is revealing right now. 
5. At 3 seconds  into N+2 the attesters of N+2 attest to the correctness of the N+2 CL block, this includes the correctness of the N+1 paylaod **and the correctness of the IL aggregate sent by the N+1 builder**. 
4. At 6 seconds during N+2, the builder of N+2 **needs to satisfy the aggregate that was broadcast by the N+1 builder**

I do not think variants where the proposer submits the IL aggregate work without adding an extra 6 seconds delay.

**bridge-bot** 21:00
<potuz0> Ohhh this is really weird, the Telegram bot has a bug and it actively changes messages. Point #6 renders as 4 in TG.

**bridge-bot** 21:01
<potuz0> Now I'm paranoid and I wonder how many messages this thing changes lol. anyway, leaving this channel to avoid getting repeated pings.

**barnabemonnot** 21:07
The IL committee can prepare and disseminate their local lists much earlier than `(N+1, t = 0)`. They can do so as soon as the builder of `N` has revealed their payload.

**barnabemonnot** 21:07
> Some of the transactions from this aggregate may have been invalidated by the block he is revealing right now.
not sure I understand this part

**potuz** 21:08
No, they need to know their tx are executable, i fyou do this then you are now putting the requirement that the EL has to be executed fast for validators, which is something that ePBS has removed completely. 6 seconds is the minimum requirement on ePBS for the next proposer. Losing this because of ILs is a big loss

**potuz** 21:09
The aggregate is prepared after seeing N, but before seeing N+1, some of the transactions in this aggregate were executable after N, but may not be after N+1

**barnabemonnot** 21:12
Ok hence the alternative of making them disseminate the local ILs at `(N+1, t=0)`, and get the builder to include `IL_agg`

**barnabemonnot** 21:12
But that only works with slot auctions then

**potuz** 21:12
that works with block auctions just as well

**potuz** 21:13
the IL is to be satisfied at N+2

**barnabemonnot** 21:13
No it should apply for block `N+1`, if it is built "on the head" of `N`, otherwise there is this issue of tx invalidation

**potuz** 21:14
no, that doesn't work neither with block auctions for obvious reasons, but also for slot auctions: the IL committee reveals at t=0 for N+1 and the block with the committment as well, so the slot buyer may be buying a slot **for which he can't produce a block** if the IL forces him to include transactions they don't want to include

**potuz** 21:15
you can't really design an IL mechanism that does not allow the builder to say I won't even bid in this slot

**potuz** 21:15
And yes, what I have been saying for days is that FOCIL as is, on ePBS has always the same problem of tx invalidation of 7547

**barnabemonnot** 21:18
Hmm ok I see that. It would be better for the builder to know what the constraints are before they bid, but it's perhaps not a fatal issue. I'll think about that one more

**barnabemonnot** 21:19
It's not the same problem per se, in that 7547 is such that the IL is built without the knowledge of `N`, while in FOCIL you do know `N`

**barnabemonnot** 21:19
https://ethresear.ch/t/fork-choice-enforced-inclusion-lists-focil-a-simple-committee-based-inclusion-list-proposal/19870#account-abstraction-accounting-18

**potuz** 21:20
in  both cases the IL is built with the same knowledge: in the description above I gave, the IL for N+2 knows the block N before being constructed. In 7547, the proposer of N+1 would reveal the IL (it's exactly as FOCIL with m=1 and the committe == proposer)

**potuz** 21:21
I still think that FOCIL is better than 7547 in the sense that the construction is decentralized. But it loses one of the nice feature which is the compatibility with AA

**barnabemonnot** 21:22
I am just trying to use consistent naming, FOCIL is not built "forward" (without knowledge of `N`), it is built "spot" (with knowledge of `N`). You can talk about forward FOCIL if you want, it's just not the construction I am trying to achieve (maybe what I want is not possible given the trade-offs we're willing to make, but that's separate).

**barnabemonnot** 21:24
(tuning off for now but will catch up tomorrow 🙂 )

**potuz** 21:25
Ok whatever naming you want to put to the algorithm I described above in points 1-6 I think that is the only thing that is similar to FOCIL then and that it works with ePBS. that algorithm above, if you set the committee to be 1 member and set it to be the proposer, is equal to 7547. If you want to do that on top of that the IL should be satisfied in the same slot, then I think that's a fatal problem for the builder. If you can solve that then we decide on mechanisms. But I find it hard to believe there will be a solution for a committee and not 7547


### 2024-07-01

**terencechain** 03:52
I agree with Potuz that in block auction `N`, `IL` can only be included in `N+2` if we send `IL` at the `0s` mark. It's really the best we can do. However, I still think in slot auction, we can perform "spot" FOCIL. So, if we want to maintain the property that the builder knows what it bid for (whether it's block or slot), what if we move `IL` to the `11s` mark? What's the reason why the `IL` committee needs the same amount of time as the proposer to send a block?

Example:
- `N` at `6s`: builder reveals
- `N` at `11s`: IL committee sends ILs
- `N+1` at `0s`: builder sends bids
- `N+1` at `0s`: proposer sends a block that commits to a builder_id
- `N+1` at `3s`: attester verifies `N`'s payload
- `N+1` at `6s`: builder releases payload and IL aggregates for `N+1`
- `N+2` at `3s`: attester verifies `N+1`'s payload and IL aggregate

**sky.cactus** 05:06
I bet TG is seeing two bulleted lists because you have a newline in (2), and it is auto-numbering them as bulleted lists rather than using the numbers you supplied (markdown style).

**potuz** 06:10
Moving IL to the 11s mark reduces the time of validation from 6s to 5s. And it makes it impossible to send bids over P2P if you want to participate in that slot but aren't sure if you can include the txs. There's always a trade-off is you put the IL committee before 0s

**barnabemonnot** 06:29
Agreed that forward FOCIL with m = 1 == 7547!

**barnabemonnot** 06:29
Was thinking more about the builder problem. This is a more fundamental problem, e.g., in APS designs, you would be purchasing the proposing rights not knowing what the IL will be at the time you have to make your proposal. But as owner of the proposing rights, you can always decide to sell the building rights, e.g., running mev-boost JIT to source a block from a builder. This is true of slot auctions too. It's not great for you as a proposer latency-wise perhaps, but you could make the argument that it's on you if you're unhappy having to include something you dislike.

**barnabemonnot** 06:35
Naive question but what does longer execution buy us? If we get x% longer time to execute, would we increase the gas limit by x% too? I think maybe not still, because of state growth, though I agree that relaxing any constraint always has positive side-effects. I think it would be useful to quantify the benefits of longer execution, so they can be weighed against eg short-term censorship resistance guarantees, which indeed you may need to "pay for with time", but imo it's not up to us to decide whether that's worth it, the question should be opened up.

**kboom_ro** 07:44
Hi, I'm following the thread with interest, have a question

**kboom_ro** 07:45
is this related to adding the AA bundle in the block?

**kboom_ro** 07:52
or just to allow the time for block producer to analise IL global topic and decide if they can include the payload or skip bidding this slot (buidler safety )?

**soispoke** 08:54
why is that? In principle, you could argue if the builder is not ready to include transactions and uphold censorship resistant properties of the network it shouldn't be a builder/participate at all in the first place? (assuming slot auctions here)

**potuz** 10:12
It's not only about censoring. You can design the mempool so that a vast majority of the network has txs, but you can't require that every single person has them. The builder may be simply unable to build. Censoring is also, like it or not, part of the design. Institutions may want to opt on following the rules of the jurisdiction they are located. And I am counting on some institutions to submit P2P bids to set the floor of the auction. But this can't happen if they don't know in advance that they will be able to build. <@486501030046203915> reselling doesn't work in the current design cause it has to be the builder who signs the payload. If you have an in-protocol mechanism of reselling that will solve it, but I'm not aware of any way to do this

**potuz** 10:17
<@725415098331430932> above I'm thinking on the IL aggregate consisting only of the addresses a-la 7547. If you broadcast the full txs then you can remove the argument about not having them, but that also adds yet more latency to block propagation

**soispoke** 10:46
I agree you can't make sure the builder has seen all txns, in FOCIL we account for this with a parameter delta, allowing some leeway to handle cases where the builder is honest but can't include ***all*** transactions specific by the IL agg, simply because he missed/didn't see some of them

About censoring being part of the design, I think I fundamentally disagree and we shouldn't design for institutions being able to opt in or out according to their jurisdiction. We should design so institutions make sure they can uphold CR properties, if they can't and are not willing to move for example, for me that's on them. 

About broadcasting full txns, I don't think that's viable for a couple of reasons, agree we should try to make it with with aggregates/summaries

**potuz** 10:49
I'm not saying builders should opt out of including the txs, but they should definitely be able to opt out from bidding altogether without knowing exactly what the constraints of the block they are supposed to build are.

**soispoke** 10:50
sure sure, yeah I understood but I still disagree 🙂

**soispoke** 10:52
It's opinionated for sure but more of a feature than a bug imo, it might help ensuring most builders participating on the network are fundamentally ok with including all transactions without exceptions

**barnabemonnot** 10:59
> reselling doesn't work in the current design cause it has to be the builder who signs the payload
Yes, reselling doesn't work in block auctions, but in any case in block auctions you *need* the builder to know the contents of the IL in order to create their payload and place their bid. So that's a no-go either ways to have the auction before the IL is known.

For slot auctions, you can have execution proposers sell their building rights, such that the builder knows the contents of the IL when they are building. These are just facts about the constructions.

The second question is, is it good enough for the *builder* to know the IL, while the *execution proposer* may not know the IL contents? First, it is not a theoretical impossibility, we *can* design slot auctions such that the execution proposer knows the IL before bidding, but the argument is that we *may not want to* because we shave some seconds off the execution budget. So assuming we do not want to shave these seconds off, then we should ask ourselves whether we are fine with the *execution proposers* bidding *before the IL is known*. I think there are arguments for it. First, as <@725415098331430932> points out, this favours execution proposers who are not censoring. Second, if they are censoring, they may still be comfortable delegating construction to a builder.

**potuz** 11:00
We're having a lot of discussions in parallel and this dilutes some arguments:
> Yes, reselling doesn't work in block auctions,
It doesn't in slot auctions either, the builder signs the block no matter what

**barnabemonnot** 11:01
> Censoring is also, like it or not, part of the design.
Some people may consider that a bug, I am not super opinionated about it, but I would point out that it's not an inevitability, as evidenced by IL constructions which bind a block producer against their will.

**potuz** 11:01
You can resell off-protocol today, for what you describe you need an in-protocol method of selling, which we do not know how to do

**potuz** 11:03
> ask ourselves whether we are fine with the execution proposers bidding before the IL is known
I do agree that at least this is a contentious question rather than a practical impossibility.

**barnabemonnot** 11:05
A slot auction involves execution proposers bidding for the right to propose the execution block, without pre-committing to the contents. The auctioneer is the beacon proposer, who selects a winning execution proposer. This is "in-protocol", but can be bypassed by the beacon proposer committing to an execution proposer for a bid value different than what is really reported to the protocol.

After winning the slot auction, an execution proposer can *sell* (not re-sell, since it is the first sale) the building rights to a builder, using MEV-Boost for instance. If you want to do this in-protocol, you can add ePBS to the pipeline, but now you have three rounds in the slot (beacon proposer commits, execution proposer commits, builder delivers).

**potuz** 11:06
We do not know how to implement this, that's what I am saying. The only way to do JIT slot auctions that we currently know how to implement is by having ePBS and removing the blockhash from the bid. This still requires the builder to sign the payload and have the builder committed to the CL block.

**potuz** 11:06
Any other design needs to be specced out, at least myself I do not know how to do it

**barnabemonnot** 11:07
I wouldn't call builder the winner of the slot auction, I would call them execution proposer. I think this is where the confusion arises.

**potuz** 11:08
ok, whatever name you want to call them, we do not know how to implement the execution proposer selling of their rights, the execution proposer needs to sign the block in the only implementation I know it's currently feasible

**potuz** 11:08
any in-protocol mechanism for the execution proposer to deal with a builder requires designing, and it seems like a very hard problem without increasing the slot size

**barnabemonnot** 11:11
Ok, so I claim that we know a mechanism, we're just not keen on using it. It's a bit of a stupid one, so I think more useful as a thought experiment, but basically doing ePBS twice. That's the in-protocol version. Otherwise, it's also possible to do in-protocol slot auctions, and let the execution proposer use MEV-Boost as is for the building rights allocation and the delivery of the payload. I think it's also fair to consider this since from the protocol's perspective, the job is done as soon as an execution proposer is selected, what they do at the back is between them and their conscience 🙂

**barnabemonnot** 11:13
(I am not arguing for a different design, I am just trying to prove the claim that you can have slot auctions where the execution proposer doesn't know the IL contents while they bid, without breaking everything as much as you would in block auctions, and potentially not shutting out censoring execution proposers from the auction)

**potuz** 11:35
> but basically doing ePBS twice. 
That's what I meant by:
> and it seems like a very hard problem without increasing the slot size

**potuz** 11:38
As for using Mev Boost, I'm absolutely fine for that part, and that's what I propose for sure, but still the execution proposer signs the block so it doesn't solve the original problem. I think we have a fundamental problem with FOCIL and ePBS in either slot or block auctions that we do not know how to solve except if you force builders/execution proposers to bid without knowing the constraints of the block. This changes substantially not only the dynamics of the auction but also the market and risks aspects of it and as such it is a substantial change.

**barnabemonnot** 11:45
The fundamental problem is indeed that for the IL to be built, you need the IL proposers to have executed block `N`. If you want the IL to be built before the auction starts, then you need to accept that you can't delay execution until after the auction has concluded. So there is an inherent trade-off here.

What's interesting is that we know for sure that the people bidding in any auction will have executed block `N` by the time they start bidding, but ofc what we want is for *validators* to not have to execute `N` until as late as possible.

**barnabemonnot** 11:46
> so it doesn't solve the original problem
What is "the original problem" here? That they may want to censor or that they are bidding in the slot auctions possibly without knowing the contents of the IL?

**potuz** 12:00
yes, in that sentence I am referring to that problem. 

I think we have settled in the tradeoff here. Assuming it is the builder who reveals the IL aggregate together with the payload. We have exactly 6 seconds until the next proposer in which the IL committee can send their ILs. If they do it  6-x seconds after payload, then 
- The time for execution validation required for all validators has decreased from 6  by x seconds
- The time for builders that want to bid knowing the contents of the IL consists of x seconds (minus the propagation time minus the validation time of the IL). 
One increases with x, the other decreases. This does not seem easy to me

**potuz** 12:12
Thinking still loudly about this: Not knowing what the IL contents are lends itself to a cheap attack against the builder from one single IL committee member: Send transactions that are high paying and are incompatible with one that is very likely to be in the mempool for IL inclusion. The builder will likely have simulated the block with this transaction and bid accordingly, but would have to redo the block and remove this tx if it is forced to include the IL one.

**potuz** 12:13
I bet TG is seeing two bulleted lists

**barnabemonnot** 12:32
Can you give an example of "incompatible txs"? You mean a case where the attacker sends a public transaction in the mempool, but then sends another incompatible tx via the IL, e.g., same nonce, so only one of the two can be included?

**potuz** 12:37
At the very basic level it can only be another transaction from the same address and the same nonce, but with Account Abstraction it could be any other transaction that drains the address of this other tx. So if it's included before the IL tx for example the IL tx can't be executed, and if it's included after, then the arbitrage is lost

**barnabemonnot** 12:50
Right but as a user you still would have had to "allow" (maybe ex ante) this other tx to drain your funds. If an IL proposer crafts a tx to drain their own funds and create a headache for the builder, I feel like there should be an IL enforcement policy that makes it harmless, but need to think about it more.

**potuz** 13:00
the only way to find this out is at runtime, so this more or less makes it equivalent to the tx invalidation issue of 7547 and forward ILs

**soispoke** 13:14
how effective would this attack be? Supposedly builders are dealing with a lot of spam transactions and have developed tools to simulate quite fast? 

It sounds like a long enough time buffer between the moment the builder receives local ILs and the moment it has to release the payload and IL agg would alleviate this concern? or am I missing something?

**potuz** 13:32
This seems to be an all or nothing: if the arbitration is the sole source of the bid value, then you lose the full bid value because either you lose the arbitrage or you lose payload validity

**potuz** 13:33
the buffer is not when you need to reveal the payload, but rather the time between seeing the IL and setting the bid value

**soispoke** 13:41
ah yes you're right, but assuming we have a long enough buffer between seeing the IL and setting bid values it should be largely mitigated?

You could also imagine a builder pricing this uncertainty in its bids to play on the safe side and bid a bit lower

I wonder if after these discussions, and by making some assumptions (e.g., it's ok not knowing the IL contents, but we can revisit after if we find other attacks like the one you mentioned), in a slot auction context, we could retry to write timings and what it would look like

maybe I'm too optimistic but I do think the has a decent chance of working out

**terencechain** 13:43
Sorry, I caught up now. Being in the western timezone isn't great for these conversations. I have two follow-up questions.


> Moving IL to the 11s mark reduces the time of validation from 6s to 5s

Reducing the time to 5 seconds isn't for everyone; it's only for IL committee members. I don't see why they need to verify IL transactions as they come in. They can just verify the IL aggregate. Attesters can "track" first, then "verify" later.

> impossible to send bids over P2P if you want to participate in that slot but aren't sure if you can include the txs

Yeah, I was worried about this too. I thought 1 second might be enough for p2p, but I'm not sure. There are a lot of trade-offs in place, like committee size and IL size.


### 2024-07-02

**soispoke** 08:54
How about this? Very close to what <@755590043632140352> suggested but w/ some nuances

N at `6s`: builder reveals
N from `6s to 10s`: IL committee builds local ILs
N at `10s`: IL deadline to broadcast local ILs
N+1 at `0s`: Builder sends bids
N+1 at `0s`: Proposer sends a block that commits to a builder_id (slot auction)
N+1 at `3s`: Attesters verifies N's payload
N+1 at `6s`: Builder releases payload including IL aggregate for N+1
N+2 at `3s`: Attester verifies N+1's payload and IL aggregate

The IL agg validation time as <@363800010518822915> mentioned would be 4 seconds in this case, but it gives 2 seconds between seeing the IL and sending your bid
[attachment: Screenshot_2024-07-02_at_09.53.24.png]

**bridge-bot** 08:59
<nero_eth> Regarding FOCIL's AA handling:
I don't see why the following solves that:
```
If the nonce has changed, some transaction from that address has been executed. If the balance has changed but the nonce has not, some AA transaction has touched that address. In either case, that address has transacted in the block, and the entry is satisfied.
```


The last part, the entry is satisfied, isn't the case as it contains the FromAddress of the transaction that triggered the AA transaction and not the AA address.

So, as an example:
1. Two accounts, one is an EOA, one is a AA wallet.
2. The EOA can trigger a tx that drains AA.
3. Committee puts [AA, 30k] into list (addressFrom + gas limit).
4. At TOB at slot n, AA's balance is emptied by EOA.

So, point 4 invalidated the IL transaction of point 3.
Since there is no tx with AA as the AddressFrom, the entry is not satified.
Also the balance comparison wouldn't help: We would see that the balance changed but cannot say that [AA, 30k] is therefore satisfied.

I was thinking that leveraging the Access Lists (EIP-2930) could help in this regard. Also, enforcing a ToB inclusion would solve it.

**bridge-bot** 09:58
<fradamt> There, an entry is defined to be satisfied if either the nonce or balance changes, so in your example [AA, 30k] is satisfied (re @nero_eth: Regarding FOCIL's AA handling:
I don't see why the following solves that:
If the nonce has changed, some transaction from that address has been executed. If the balance has changed but the nonce has not, some AA transaction has touched that address. In either case, that address has transacted in the block, and the entry is satisfied.


The last part, the entry is satisfied, isn't the case as it contains the FromAddress of the transaction that triggered the AA transaction and not the AA address.

So, as an example:
1. Two accounts, one is an EOA, one is a AA wallet.
2. The EOA can trigger a tx that drains AA.
3. Committee puts [AA, 30k] into list (addressFrom + gas limit).
4. At TOB at slot n, AA's balance is emptied by EOA.

So, point 4 invalidated the IL transaction of point 3.
Since there is no tx with AA as the AddressFrom, the entry is not satified.
Also the balance comparison wouldn't help: We would see that the balance changed but cannot say that [AA, 30k] is therefore satisfied.

I was thinking that leveraging the Access Lists (EIP-2930) could help in this regard. Also, enforcing a ToB inclusion would solve it.)

**bridge-bot** 10:12
<nero_eth> Ah, this clarifies it. Thanks!

**potuz** 10:36
This is the case x=2 in the trade-off space above

**soispoke** 12:21
yes yes nothing new, just wondering if this trade-off would be acceptable as a starting point or if there are strong arguments not to split time this way (keeping in mind it depends on a lot of other parameters/IL committee size, IL size, etc...)

**potuz** 12:49
I'm hopeful we can still have a design that doesn't compromize on block validation time. This is the biggest feature of ePBS: you get to increase dramatically gas limit if you solve for state growth, since block validation has now 6 seconds. I am a fan of first writing the list of constraints that we would want the system to have. Under any ePBS of the sort of auctions we are analyzing, the features that would be desirable for an IL would be

- IL creators have as much time to validate the payload as the protocol without ILs provides (no compromises in validation because of ILs)
- At  the time of bidding, builders have had time to validate and see the IL (prevents the arbitrage invalidation attack above)
- At the time of revealing the IL aggregate, whichever player does this (the builder in the examples we've analyzed above) should deterministically be able to know what the aggregate should be. 
- Checking for IL satisfaction on a payload does not take time from payload validation (this seems always good on FOCIL designs so no problem here). 

1 and 2 are in contention, 3 in principle could be done without even an IL creator so without sacrificing on 1, for example Peter's mempool approach would be such a system. I'm hopeful that either we find a system with those or we prove that such system is impossible and then we are forced to have some tradeofs. 

Another thing to notice is that there seem to be plenty of edge cases that keep popping up, for example the attack above by a single IL committee member could be in principle pretty bad, so it seems to me that setting in writing the whole landscape of design decisions for ILs in an ePBS world would be useful no matter what, if at least to have a place to keep the attacks that appear from the separation itself.

**soispoke** 13:47
About the contention between 1 and 2, what if the IL committee members built and broadcast their list by only checking (or tracking as Terence mentioned) and excluding payload transactions, without full validation.

The attesters, when actually validating the payload and the IL agg can just adjust their votes based on whether the payload turned out to be valid or not.

**potuz** 13:49
would have to look as to how this is implemented without leaking free DA, typically to prove that something is valid (for example that the next payload satisfied some aggregate) you have to have the signed data committed. And committing invalid trasnsactions to the aggregate gives a free ride on DA

**potuz** 13:50
perhaps it can be fixed, but hard to know without seeing how it's speced.

**terencechain** 14:03
My naive vision is that I assume these IL committees mimic attester committees, hence they should be treated as unsophisticated actors. The builder is highly sophisticated and well-equipped. Based on that, it seems alright to favor 1 as much as possible and push 2 to the boundary. With that said, we should talk to the builders (big and medium-sized) and get their feedback on this design.

**soispoke** 14:09
You wouldn’t have to “prove” anything per se right? As an attester, you validate the payload (regardless of the IL agg). If the payload is valid (as in it passes EL validation checks), you verify whether the IL agg entries are satisfied by the payload. Just as a reminder, the IL agg doesn’t contain raws transactions, only entries (`sender` and `gas_limit`)    As an IL committee member, you build your local IL assuming the payload that was revealed is valid, without actually running validation checks.

**soispoke** 14:10
agreed, happy to ask some of them! The question should probably something like: how much time does it take for you to rebuild a payload given a new list of transactions (w/ different sizes)?

**potuz** 14:13
Suppose a Payload doesn't satisfy the IL but it's still attested for whatever reasons. Does it become canonical?

**soispoke** 14:15
for whatever reasons would be a large share of the attesters are Byzantine? Isn't it the same as asking what would happen if a payload (without considering ILs at all) is attested for while not meeting other validity conditions?

**potuz** 14:17
It's not the same: an invalid block will not be synced by honest validators, no matter what, no matter if it's even finalized. What I'm asking is if IL satisfaction is part of Payload validity or not

**soispoke** 14:19
ah then yes IL satisfaction should be part of payload validity conditions otherwise there's no guarantee it'll be enforced

**potuz** 14:20
Ok then honest validators need to see deterministically that the IL was satisfied otherwise they can't sync the block

**potuz** 14:20
So if the IL committee is tricked into putting invalid txs in the aggregate that they haven't verified

**potuz** 14:21
Then no Payload will be imported by honest validators


### 2024-07-04

**terencechain** 01:31
Does the following write-up seem right? Assume slot auction and IL committee release time is 11s. Analyze from the perspective of IL committee members, next slot proposers, next slot builders, and attesters.

At `n` 11s: 
- IL committee releases IL.
- Builder of `n+1` has 1s to update bid.
- Attesters of `n+1` have 4s to verify IL.

At `n+1` 0s:
- Proposer of `n+1` releases block commits to a winning bid.
- Attesters of `n+1` have 3s to verify block.

At `n+1` 6s:
- Builder releases a payload and IL_agg.
- IL committee of `n+2` has 5s to verify the payload and release IL for `n+2`.
- Attesters of `n+2` have 9s to verify payload and IL_agg for `n+2`.

At `n+2` 11s:
- IL committee releases IL.
- Builder of `n+2` has 1s to update bid.
- Attesters of `n+2` have 4s to verify IL.

**soispoke** 11:34
at `n` 11s, why do attesters of `n+1` have 4s to verify IL (assuming IL == local ILs)? As in, what do they have to verify?

one of the properties of FOCIL is that attesters should only have to verify that the payload satisfies IL_agg entries at the time of block validation.

**potuz** 13:12
attesters of n+1 do not have to verify IL, other than that this is exactly the same as mine with x=1. I still don't like the compromise that it's made with x>0 and the risks that it brings builders that would need to gather all ILs before deciding if they need to bid, these are two global network trips:
1- ILs need to go out, propagate over the network and reach the builder. 
2- The Builder needs to get **all or most ILs** to decide because the aggregate quality is what matters. 
3- Builder's bid needs to propagate and reach the proposer before the start of the slot. 

All this in less than `x`. And the larger the `x` the less time we are giving validators on the IL committee to execute the previous payload.

**terencechain** 13:21
Thanks. I mixed up with forward inclusion list. Agree attestes of n+1 do not have to verify indivitual IL other than IL aggregate. Only the attesters of n+2 need to "lock" onto the IL

**soispoke** 13:22
Yeah I think we've identified that trade-off. Then it's a matter of whether it's worth giving up 1-2 sec of payload validation time to (meaningfully) improve the network's CR properties. Imo it definitely is ofc. About one of your previous comment, I don't think it's possible to demand more from the protocol (add a committee CR gagdet) without giving up anything at all, in the exact same amount of time. I agree ePBS design is compatible w/ EIP 7547 out of the box, but that's because only one party is responsible for making the IL and that's exactly why the design is weaker when it comes to CR.

**terencechain** 13:28
Maybe it's worth looking at this from the perspective of three actors:
1. Powerful builders (titan, rsync, beaver): assume they are well-peered with the IL committee and very capable of making last-minute changes to their bids.
2. Small builders: this hurts them the most and is a centralization factor, as they are less capable of peering well and more under time constraints.
3. Validators that still self-build: this doesn't matter much. They can just make a bid of zero value and have 6 seconds to figure out how to build the block.

**soispoke** 13:29
Yes! Asked some builders to get their thoughts on timing, waiting for answers there

**soispoke** 13:30
one note is that "small" builders are already struggling (if not giving up) for reasons that have nothing to do with peering, mainly having to subsidize blocks to get marketshare

**terencechain** 13:33
do you mind elaborate on the "subsidize block"  problem? is this because relayer requires builders to have certain market share?

**terencechain** 13:33
epbs removes relayer for example

**soispoke** 13:34
ofc, but no it's on the searchers' side, they'll only send valuable order flow to builders that have a large enough block market share


### 2024-07-05

**terencechain** 15:42
Since we mentioned IL at the epbs breakout, I thought I'd capture it here. In slot auctions, because of the timing game, it may make sense to move the `start` (builder reveal) and `end` (PTC votes) earlier. Moving the `end` earlier makes sense, but what about the `start`? For solo validators, it doesn't matter, and on my local nodes, I can see 50% of attestation votes within an 800ms average, though it uses a lot of bandwidth and is probably not ideal for builders. The question is how early we can push the `start`. Pushing the `start` earlier allows us to push the `end` even earlier, which gives more time to the `IL committee` and `builder` of the subsequent slot. This helps FOCIL, I think.

**soispoke** 16:03
do you mean the time allocated to counting attestations (currently 3s) could be reduced? (move the start earlier)

**terencechain** 16:15
Oh no. Start here means when builder reveals. End here means when PTC votes on timeliness and block hash. I argue builder could reveal earlier than 6s if it has seen sufficient attestation votes

**soispoke** 16:35
right so cutting down on the time to count attestations for the builder? if the builder reveals earlier, it means it has seen enough attestations before 6 sec right? so time is reduced from 3s (between 3"s and 6s" in slot N) to less than 3s

**terencechain** 16:47
You are right. The start matters less here than the end. The question is how early we can push up the end time without hurting the builder.

**soispoke** 16:49
yes I like the idea of trying to get a bit more time there if possible

**bridge-bot** 20:57
<vb271828> How far along are we at having IL designs that are blob-friendly?


### 2024-07-06

**soispoke** 09:27
From what I’ve seen I’d say not very far, since most recent designs have focused on regular public mempool transactions inclusion and the underlying mechanism itself. But definitely interested in thinking more about what a blob-friendly, FOCIL like design would look like for example. Intuitively it seems like most of the ideas that apply to regular transactions could be re-used/adapted so it works for blobs as well, but the bandwidth constraints might be difficult do deal with.

**bridge-bot** 10:36
<nero_eth> Why couldn't blob txs already be part part of the focil design?
As I understood it, one doesn't need every IL committee member to propagate the full txs alongside the IL, right?

**potuz** 11:09
I am very afraid of all the designs for ILs and the runtime check required for IL satisfaction. This applies just as much as in 7547 with the tx invalidation issue as with Focil since a tx can be invalidated in the current slot by other txs in the IL. In 7547 the attesters can make certain that the IL is executable at the tob but this is not the case in focil so that the IL aggregate can contain txs that themselves invalidate some. When checking for IL satisfaction, this adds a runtime overhead to the EL. Blob txs add an extra difficulty that the DA may not be available at all and I don't think we are even remotely close to solve this issue as opposed to <@792404665068158998> and <@725415098331430932> above. I honestly think the txs invalidation issue is more subtle and serious than what most are thinking

**soispoke** 11:16
for the record I said "I’d say not very far" as in, not far along when it comes to having blob-friendly designs figured out 🙂

**potuz** 11:21
I really think the tx invalidation issue is serious enough without the DA issue. But more importantly: forward ILs therefore have the exact same overhead to validate since validators will have to anyway run these checks for the same IL txs. This tells me that if we're willing to accept this overhead, then we should go with forward ILs instead of same slot (focil or not) because they don't have the timing tradeoffs

**bridge-bot** 11:21
<nero_eth> I missed where I said some issue is solved. 
As I understood FOCIL, there is no case in which two txs - where one invalidates the other - MUST be included (thus, invalid block). If one tx invalidates another tx than the balance of the account used in the 2nd txs must have changed which would mean the entry would be satisfied. (re @InclusionList_bot: <potuz> I am very afraid of all the designs for ILs and the runtime check required for IL satisfaction. This applies just as much as in 7547 with the tx invalidation issue as with Focil since a tx can be invalidated in the current slot by other txs in the IL. In 7547 the attesters can make certain that the IL is executable at the tob but this is not the case in focil so that the IL aggregate can contain txs that themselves invalidate some. When checking for IL satisfaction, this adds a runtime overhead to the EL. Blob txs add an extra difficulty that the DA may not be available at all and I don't think we are even remotely close to solve this issue as opposed to @nero_eth and <@725415098331430932> above. I honestly think the txs invalidation issue is more subtle and serious than what most are thinking)

**bridge-bot** 11:24
<nero_eth> Entry A: (A, 21k)
Entry B: (B, 21k)

Tx A touches Account B and empties it.

If the next proposer includes tx A, then both enties are satisfied.

**terencechain** 11:24
When we say tx invalidation issue on focil, are we referring to same slot focil or next slot focil or both?

**potuz** 11:28
But that's the point, that you cannot know this statically, you need to check for this at runtime. This is the problem of tx invalidation that we had in 7547 and that I claim that focil doesn't solve. So if we're faced with this problem anyway then we may as well use forward ILs that don't suffer from removing time from payload validation

**potuz** 11:32
Both have the same issue


### 2024-07-10

**potuz** 13:05
Hey <@486501030046203915> <@725415098331430932> are you organizing a panel on ILs for Devcon? I was going to apply for something in the cypherpunk track (rather than the core track where I was planning on something else) and then realized that you guys may already be thinking on something else.

**barnabemonnot** 15:18
I don't have any plan yet, think there is room for more than one type of content on ILs anyway, e.g., a talk could be good on top of a panel. In any case you should certainly go ahead!


### 2024-07-11

**soispoke** 11:09
applied for a talk on FOCIL specifically but a panel (and other talks on ILs) would be nice in any case!

**potuz** 11:13
which track did you apply? I was pondering on giving a talk on the general tradeoffs in any abstract system with examples from the known ones. But somehow a pannel of CR in general seems more useful, specially for a track like Cypherpunks... haven't really made up my mind about the topic yet

**soispoke** 11:21
I naively applied to core protocol track

**soispoke** 11:22
but yeah a panel on CR in the cypherpunks track sounds nice 🙂 will try to think of ideas as well

**soispoke** 11:22
I originally assumed you might give a talk on synergies and potential tradeoffs between epbs and ILs?

**potuz** 11:47
I did apply for an ePBS talk at core track, for ILs I was thinking on more generic terms, even without ePBS, the tradeoffs of not knowing statically the validity of the IL is not light, so I'm trying to think of systems that actually work for that

**terencechain** 12:00
I'll be interested in a panel if there's room for it. I haven't applied to any talk. Just thinking about doing panels this time : )


### 2024-07-12

**soispoke** 14:37
just coming back to this topic, just watched a presentation on the Flashbots Rust builder (open-source) and it builds blocks in 100ms on average

**potuz** 23:55
But the biggest issue is not the building time, rather the validators that need to check the IL satisfaction at runtime (let alone those that need to create them that also need to find out at runtime)


### 2024-07-13

**terencechain** 00:22
Am I correct in the following?
- If the builder reveals at 6s mark. IL committee will have 6s to build and broadcast the individual inclusion list
- If the builder reveals the aggregated inclusion list at 6s mark. Beacon attesters (next slot) will have 9s to verify the aggregated inclusion list

**potuz** 01:03
Not if you want builders for the next slot to know the boundaries. With the above (way above) definitions of `x`, IL committee has 6-x

**terencechain** 01:08
Oh sorry, I clearly missed that. The IL committee and builder need to figure out how to split the 6s together.

**soispoke** 14:54
I think it's still important to know so we can set "x"  (i.e., the time between IL deadline and Request bids, but I agree it doesn't address IL validation

**potuz** 15:39
Yeah, we seem to agree that there's a tradeoff and that there may be some slack to cut out time from payload validation. I sill would prefer an IL design that does not require less time than the protocol without the IL to validate the payload. Most importantly: since the IL validation issue is not solved, then we may as well use forward FOCIL ILs, whose main issue would be the same unsolved IL validation, but would not have any tradeoffs with `x > 0`


### 2024-07-15

**soispoke** 08:56
"I sill would prefer an IL design that does not require less time than the protocol without the IL to validate the payload."

Here are some thoughts about this:

I'm afraid there is absolutely no way around adding some time to validate the payload. To me, inclusion lists can almost be considered as an additional payload than needs to be merged with the one made by the block producer, according to some rules. In order to do this, not only do you need to validate the payload, but also that the rules to merge the IL and the payload were satisfied. Whoever is responsible of doing this (in the FOCIL case, the attesters which give us the best guarantees imo) will need to "do more" than what was originally in the protocol. 

Not wanting to add time for IL validation is equivalent to not wanting to add time for the payload validation, it just doesn't really make sense imo. If you ask attesters to do additional work (build and broadcast local ILs, validate IL/payload) then you need to allocate time for that work to be done

**potuz** 11:13
I don't agree with this, I am not requesting that IL validation doesn't take time, I'm requesting that the deadline is not shorter, that is, that validators keep the same total time to do both tasks. I do not see why there's an inherent impossibility for this. Or at the very least I haven't seen a proof of this statement

**potuz** 11:15
For example: forward Focil does not have this extra time, so this in itself proves the above statement to be wrong

**soispoke** 12:53
isn't it just because you're asking less from the mechanism (e.g., not "real-time" censorship resistance) with the forward property? The more you ask for from the mechanism, the more constraints you have to deal with

if we wanted to only get 1 inclusion list per epoch, then the time constraints would be even lower?

**soispoke** 13:03
but if you think "ok it's not worth trading off validators' time to get real-time censorship resistance" then it feels closer to a framing that's easier to consider/design around

**potuz** 15:15
I am trying to analyze the tradeoff space of all solutions. Given that same-slot FOCIL does not seem to solve the tx invalidation problem that 7547  has but that it effectively has better properties with a committee constructing the IL, I would be leaning to consider next-slot Focil rather than same-slot focil as I consider the extended validation time a better property than the "include-immediately-this-censored-tx" rather than the next slot (if that's what "real-time censorship resistance" means)

**soispoke** 15:19
yes that's exactly what it was referring to, I think we agree then about the trade-off then 🙂 

and I don't have a super strong opinion on whether validation time matters more than real-time CR but at least now we can just list pros and cons for both options

**terencechain** 20:42
Is there a good example on tx invalidation under same slot assumption? I've been using the following setup

Slot `n` 6s: builder reveals payload
Slot `n` 10s: IL committee reveals IL
Slot `n+1` 0s: builder reveals bid
Slot `n+1` 6s: builder reveals payload that satisfies IL aggregate
Slot `n+2` 3s: attester verifies payload that satisfies IL aggregate

**potuz** 20:51
Transactions from the IL themselves may invalidate other transactions from the IL with conditions that can only be checked by executing them and not statically

**terencechain** 22:03
For FOCIL, depending on the setup (e.g., MEV-boost, epbs block auction, or slot auction), we encounter different designs and trade-offs. It seems unwise to concentrate all our efforts on a single setup. While most writeups and prototypes today focus on MEV-boost, I'm personally more interested in epbs for FOCIL.

**terencechain** 22:03
In the context of MEV-boost for FOCIL, we need to consider two audiences: builders and local ELs. The involvement of local ELs adds complexity, which I'll explain through the following steps:

- Block `n` arrives at 3s. The CL calls EL with `fcu + prepare_payload` for `n+1`.
- IL arrives at 6s. The CL prepares IL_Agg and calls EL with `il_agg` (a new engine-API call) for `n+1`. The EL must re-check the payload to ensure it satisfies IL_Agg, as some elements may invalidate the current payload.
- The interaction becomes quite complex if the head changes after providing the EL with my EL_Agg. The EL must remember these changes. There are additional considerations here.


### 2024-07-16

**soispoke** 11:49
what's EL? and EL_Agg here (is it different that IL_agg it seems you're using both)?

**soispoke** 11:54
sharing <@672060238475558934>'s write-up on FOCIL here: https://hackmd.io/@manav2401/focil-summary

**bridge-bot** 12:18
<fradamt> is the tx invalidation problem that is mentioned throughout the conversation the one related to *full* account abstraction?

**potuz** 12:45
No, I would define it as the fact that validity of the IL creation and satisfaction cannot be determined statically and only at runtime by executing the txs.

**terencechain** 13:03
Sorry for the typos. EL is execution layer and EL_agg should have been IL_agg

**soispoke** 13:03
ah makes sense 👍

**bridge-bot** 13:38
<fradamt> I don't quite understand the problem. It seems to me that checking for IL agg satisfaction requires extremely minimal overhead over payload execution, whereas validation of the p2p ILs can be done statically (against the the pre-state) (re @InclusionList_bot: <potuz> [reply]: No, I would define it as the fact that validity of the IL creation and satisfaction cannot be determined statically and only at runtime by executing the txs.)

**potuz** 14:32
Say you need to create an IL for the next payload. You receive a payload right now, validate it and you find out it's OK. Now your mempool tells you that you have two transactions, A and B that have the right nonce, balance and gas_limit for the current base fee. Problem is that transaction A invalidates tx B. Either we allow them both in the IL (and then the attesters for the next payload will do the runtime check to realize that B could not have been included in fact) or we execute them now to find out that B cannot be included and therefore we don't put them in the IL.

**terencechain** 15:16
My understanding of Focil is that TX invalidation can only happen on the construction side, not on the verification side. Yes, this means more work and complication for IL construction or IL_agg construction. Hence, having an EVAL function to determine the quality of the IL aggregate is crucial. One thing that I don't think was mentioned is what happens if an IL member submits an invalid IL.


### 2024-07-18

**barnabemonnot** 13:42
Think all these validity conditions should be better specified for sure. But so how can an IL member submit an invalid IL? Seems could be one of a few ways:
- There is a transaction in their IL that is invalid on its own
- There are two transactions which can't both be valid at the same time
- The list is valid, but it conflicts with another list sent by a different committee member
Is this an exhaustive list?

**terencechain** 13:48
Right.. besides that. I'd cross-check `check_transaction` in the exexection spec. https://github.com/ethereum/execution-specs/blob/master/src/ethereum/cancun/fork.py#L332

We don't want transactions that invalidate the block, but transactions that can revert by themselves are okay. (Can someone double check this statement?)

**barnabemonnot** 13:50
Reversions should be fine yes, thanks for the reference too!


### 2024-07-29

**soispoke** 11:31
First inital commits towards a FOCIL PoC  by <@475003996466315277>: https://github.com/prysmaticlabs/prysm/pull/14267 any feedback is more than welcome

**potuz** 11:51
Not much feedback to give there as it's just the protos. Are you planning on broadcasting the full transactions with the inclusion lists in this iteration?

**soispoke** 11:56
sure, just nice to see people have actively started working on it, and with the local ILs sent by IL committee members, yes

**terencechain** 13:10
Hm I need to review the research post again. Should the block body have the inclusion lists? I've always thought the ILaggregate is just broadcasted 3 seconds earlier than the block and the execution payload's transactions satisfies it

**aminntalebi** 13:25
PoC


### 2024-08-09

**potuz** 15:20
<@981249983196041218> I better bring that dicussion here. When I talk about the runtime overhead of ILs I am referring to the following. 
- If the IL were for the next slot, not this one, then the IL can be proposed later. Conversely, if the IL is for the current slot, it has to be proposed earlier. 
- The IL proposer needs to have the latest execution payload already synced and validated. 

These two are in contention for the current slot, the IL proposer needs time to validate the payload, and the rest of the network needs time to receive and validate the IL. 

The above is without caring for 7702. Comes in play 7702:

- The IL proposer needs to simulate the transactions in order to know they are valid.  Transactions in the IL can be invalidated by other txs in the IL, there is no static way of knowing that txs are actually includable. 

This adds time to that tradeoff above.

**julianma_** 17:03
Thanks for bringing the discussion here. I think we should explore the design space if the IL committee members in FOCIL do not have the latest execution payload synced and validated and just choose transactions based on some rule that will statistically lead to transactions that we want to have in the aggregate IL. 

(FOCIL specific) When the attesters check that the execution payload satisfies the aggregate inclusion list, attesters must check whether transactions were valid or not because a block producer could exclude transactions from the aggregate IL because the rest of the execution payload invalidated them. This means the attesters must do an invalidation step regardless of what happened before.

This also means that the aggregate IL could contain invalid transactions, which is fine because the aggregate IL contains a summary of a tx and not the full tx, so there is no free DA. 

Then, we could consider what happens if we allow transactions in local ILs for which there was no check whether they were valid given the previous execution payload.

**julianma_** 17:05
Obviously, there is a trade-off here, and it would be better if the IL committee members had the latest execution payload validated, keeping all other factors constant.

**potuz** 17:39
What is there in an IL? if the IL does not commit to a specific transaction that may work, otherwise you may leak free DA.

**potuz** 17:41
At any rate, it is absolutely true that if you allow the IL to include invalid txs right from the start, and this does not present a free DA problem, I think there aren't many concerns with tradeoffs. There may be an issue that attackers may trick the mempool into trying to include transactions that are high paying but that are not includable, for example I can send two very highpaying transactions, that one invalidates the other, one pays gas, the other one doesn't and I manage to take a spot in an IL to prevent a censored transaction to enter.

**julianma_** 17:59
Local ILs contain full transactions but local ILs never go on-chain. Aggregate ILs contain (from_address, gas_limit, bitlist) for each tx where the bitlist represents which local IL committee members committed to this transaction

**julianma_** 18:00
This attack does not seem very different to me whether you allow invalid txs in the IL or not because the IL transactions can always be invalidated by the execution payload (unless you have spot ILs and force them to be ToB, but that seems bad). 

If only valid txs were allowed in the IL, the attacker could send a high-paying tx through the IL and include a tx that invalidates it in the execution payload.

**potuz** 18:05
that requries a collusion from the IL sender and the builder of the next block which presumably can be a vanilla builder. But yeah, I do agree that this attack is mild even in the worst case


### 2024-08-28

**soispoke** 10:47
Just published this note comparing FOCIL and BRAID: https://x.com/soispoke/status/1828744089463820490


### 2024-09-13

**bridge-bot** 10:22
<nero_eth> What is the latest on the fee market mechanism for FOCIL?
I assume we can do it without having users to pay for getting onto the IL (M_FOCIL in the post; no costs are desirable to not put higher expenses on censored users). Thus rely on altruism (sticky client defaults) for IL committee members to pick random transactions and put them onto their local IL. We lose the incentivation for the committee but it removes the need for a new transaction type.

**potuz** 10:42
I dislike having special markets for ILs, inclusion should be based on whatever clients heuristics for detecting censoring. Having a special market for ILs seems more appropriate to overloading them for preconfirmations than for a system to prevent censoring.

**bridge-bot** 10:47
<nero_eth> I agree. Tbf, maybe I understood something wrong and the post suggests to forward tx prio fee to IL committee instead of a separate fee for incentivicing the IL committee. Would appreciate if someone can clarify :) (re @InclusionList_bot: <potuz> [reply]: I dislike having special markets for ILs, inclusion should be based on whatever clients heuristics for detecting censoring. Having a special market for ILs seems more appropriate to overloading them for preconfirmations than for a system to prevent censoring.)

**soispoke** 11:09
So the initial idea was: 
- If we want to reward IL committee members, we could just split priority fees between members that include a given transaction. But this becomes weird when there is congestion, because it means a builder might prefer including out-of-IL txns (paying low priority fees) than IL txns (paying higher priority fees but that go to the IL committee members, not the builder). To handle this you either need a weird way of redirecting priority fees to the builder when there is congestion, or you just handle it by adding another fee (that doesn't exist today, e.g., inclusion fee) that always go to the IL committee members, and the priority fee would always go to the builder
- But it's worth noting we think the first version of FOCIL should be to go with Option 1 in the post, which just relies on altruistic behavior (similar to aggregators), so no rewards for IL committee members

**bridge-bot** 12:34
<nero_eth> This makes sense yeah. 
Thinking of splitting prio fees, from the builders perspective, prio fees == coinbase_payments. So, one could pay for inclusion through coinbase payments without incentivicing committee members. E.g. searchers will want to use coinbase payments instead of prio fees to achive higher mevboost bids by not sharing parts of the profits with the committee. Not a problem, just an observation.

**potuz** 15:59
I also think, fwiw, that relying on altruistic behavior for IL submitters is more than fine

**terencechain** 16:06
In the current [spec](https://github.com/terencechain/consensus-specs/pull/2) I'm working on, I have the inclusion list aggregate in the block body to process during state transition, but this is only needed for rewards accounting. If we agree that the reward is not necessary, we should remove the inclusion list aggregate from the body, and we wouldn't need to process it during state transition at all

**soispoke** 16:43
sounds good to me if it's only for rewards accounting, I'm also wondering about the bitlist: I think it's still nice to keep in there for accountability/visibility on who included what txns

**terencechain** 16:56
Another thing to note is that taking the priority fee (execution) and splitting it among the committee (consensus) is very hard. At least I haven't been able to find a clean way to do this. Consensus and execution are interleaved, consensus cannot read the priority fee today, and even if it could, it's still prone to bugs to ensure the execution layer doesn't process the priority fee and give it to the builder. At that point, you probably need a different transaction type...


### 2024-09-16

**terencechain** 15:21
Working on a very early draft of the FOCIL Fork Choice spec, one open question is how a block that fails the EVAL function should be treated. I see a few options:
1. Mark the block as invalid (obviously a bad choice, as the node can easily stall).
2. Mark the block as not importable (this is similar to the blob sidecar's import rule).
3. Mark the block as importable but filtered under `get_head`.

There seem to be some tradeoffs between 2 and 3, and I’ve sort of forgotten the rationales for both options. Do you guys have a rough guess at what would be best for FOCIL here? <@520034910149410861> <@755590043632140352>

**potuz** 15:43
IMO a block that doesn't satisfy the IL should be treated like a block that doesn't satisfy DA

**kboom_ro** 18:06
Could we keep rewards accounting as a nit / functionality, even though  in a first version IL participation would be altruistic (zero rewards)? I'm asking in the perspective of sometime in the future having a light staking tier (à la rainbow-staking) that would participate in CR and we might reconsider the incentivization of that role..

**terencechain** 18:14
I think what you're saying is to have rewards accounting behave as a no-op so later it can maybe be used by other EIPs like rainbow staking. I think we want to avoid feature leaks here. Only add things as needed and scope it under the same EIP. We don't want to bloat the protocol with placeholders...

**kboom_ro** 18:20
Makes sense. Although, in that spirit, rewards like whistleblower are also placeholders that just go to proposers. Would it matter the dimension of the placeholder related bloating, or is just a matter of principle, like avoiding placeholders all together, as good practices ?

**terencechain** 18:25
This is a good question, I don’t have a solid answer except that the whistleblower was there during the phase 0 beacon chain, essentially designing the whole protocol from scratch, which is different from adding a feature on top of something and requiring an EIP or strong rationale. Whoever added the whistleblower line in the Python code probably thought it could be extended to proof of custody later or for something else, but the rationale isn't clear

**kboom_ro** 19:14
I understand ... by now it's tech debt probably. I get your point though about only adding things that are needed and scoping in that direction.

**kboom_ro** 19:31
To conclude my query on IL rewards, from what I read in this channel and in different posts, as part of the research for the EPF project I work on, which is prototyping in-protocol delegations, it seems to me that  if we would ever have light consensus participants, CR would most likely be their prerogative, as it fits well with a role, lighter than FFG participation, but still meaningful to the protocol.
In this idea, after Option 1 (altruistic participation) is implemented, splitting the priority fee would be the de facto thing to do if we were to incentivize IL committee members (who might be light participants one day), <@725415098331430932>?


### 2024-09-17

**soispoke** 07:49
Yes, the general idea would be to split fees across IL committee members, now how they should be split exactly, or how to deal with it during congestion is still an interesting research question we have to explore!

**fradamt** 09:59
I think option 3 would be best. Not importing doesn't make sense to me because:
1) It's a one-off thing. You don't want to vote for it this slot, but after that it doesn't matter
2) It only concerns the committee members of this slot. Imho it's best to just import it, note somewhere that it failed this check and use that to not go down that branch in `get_head`

**potuz** 11:22
I remember back when discussing 7547 when I insisted on next-slot inclusion lists transactions should be forced to be top of block, that there were strong pushbacks because this would enable some edge cases exploitations when the tx sender has information of an event that will happen next slot. I ask though: what if we make next slot inclusion list transactions be top of block, but being semantically still in the current block? that is, timestamp, block number, everything would be as if these txs were still part of block N, but they are only executed and validated as part of N+1,  gas accounting for the block target would change and some other minor changes are needed, but this would make a design with the benefits of next slot inclusion lists (for example not having tradeoffs with the benefits of 7732 and moving away from the hot path any validation of the inclusion list) while at the same time being execution equivalent to bottom of current block inclusion lists.

**jih2nn** 11:45
Doesn't it still not resolve the forementioned edge cases as the IL transactions get executed earlier anyway?

**potuz** 12:10
you can't exploit the known information if it's bounded by the slot since it's not yet that slot.

**terencechain** 13:28
Thanks for these notes, sounds like you and <@755590043632140352>  need to settle this. In the spec writing, I'll find a way to black-box this behavior so that when we decide on importable vs filterable, it'll be an easy change : )

**terencechain** 13:44
There's one thing I realized that the original FOCIL writeup didn't specify: the edge case where the proposer or network changes the head after the `il_local release` and `il_aggregate release` intervals. For example, `il_local` builds on top of `0xa`, and everyone is happy until `t=0`, when the proposer calls `update_head`, changing the head to `0xb`. The proposer is no longer able to satisfy the inclusion list. I think this means two things: 1.) Lock the view based on the current head 2.) The evaluate function itself should be head-dependent

**soispoke** 14:20
1) Seems sensible, it means the block would be valid without satisfying the IL in that case right? 2) It's already the case iirm, Eval just takes the local IL txns into account

**terencechain** 14:31
For 2.) I think it needs to be more than that. Here is an example:
- Imagine two branches, `a` and `b`
- At `t=6->9`, you observe local ILs from branch `a`
- At `t=0`, you observe a block extending branch `b`

The question is, should you count a local IL that is not on the block's branch against the block or not?

**soispoke** 14:58
intuitively it sounds a bit weird to count it "against" the block imo, couldn't you just discard/ignore local ILs building on a block that's not the one broadcast by the proposer?

**terencechain** 15:02
> couldn't you just discard/ignore local ILs building on a block that's not the one broadcast by the proposer
This is what I'm suggesting

> intuitively it sounds a bit weird to count it "against" the block imo
This is what focil ethresearch reads to me so I wanted to clarify,  As local ILs observed in their view may be on a different branch than what the new block is on

Sounds like we are on the same page here

**soispoke** 15:05
I think the main concern with ToB ILs in general is more that searchers/builders will fight to get their valuable MEV txns (e.g., arbs) included in the IL so they can be executed before anyone else captures the opportunity. End of current block doesn't really work either, you already see EoB MEV happening to frontrun the next-slot ToB: Builders offer services where you get access to their state simulations so you can predict what the state will look like ahead of time

**soispoke** 15:09
In this figure from our recent paper we see a few builders already doing EoB MEV
[attachment: Screenshot_2024-09-17_at_16.09.18.png]

**potuz** 15:18
I don't see how 1 works if the IL for N+1 is built before the block N is revealed

**terencechain** 15:22
In this example. I presume
- IL is built on `N-1`
- The question is if `N+1` block built on top of `N` or `N-1`
- If it's `N-1`, then IL can be satisfied
- If it's `N`, then IL can not be satisifed, which means (my original point that I raised), the evaluation function needs to be head dependent

**potuz** 15:23
no IL is built during N, to be enforced at N+1

**potuz** 15:24
and I'm not talking about your issue though

**terencechain** 15:24
yes but which is the head. When I say `n-1`, it meant head at

**potuz** 15:24
still referring about this

**terencechain** 15:24
oh sorry, I didnt understand that sentence

**soispoke** 15:42
so builders sell streaming services: they simulate what is likely to become a block in real-time so arbers can leverage this information to include their txns at the end of the block to frontrun n+1 ToB transactions

**potuz** 15:44
and they are willing to send these txs even seconds before the block is actually decided?

**soispoke** 15:44
yes

**potuz** 15:46
so I get info from builder at second k that the block for N will look like, I submit my tx so that the IL committee includes it, then the block atually continues being built until say k+2, and my tx does appear in the IL and I risk that between k and k+2 my tx has become negative EV?

**soispoke** 15:50
yeah, I mean the fact that we already see EoB happening today means it makes sense for them to do it. But you're right in pointing out there is a time delta between the IL deadline and the end of block construction so it should be riskier

**potuz** 15:51
I think it's different though, sending txs near the deadline for block construction and sending it seconds in advance are very different behaviors IMO

**soispoke** 15:52
right, yeah that's what I was trying to say in the second sentence I wrote above

**soispoke** 15:52
still, I'm generally against allocating dedicated block space at the top or end of block because the risk of sophisticated actors exploiting this to include MEV txns can't be ignored

**potuz** 15:53
I just simply want to get to a design where we don't lose the guarantees for fast processing in 7732, whih is why I'm bearish on same slot ILs

**potuz** 15:53
But I agree that having dedicated block space smells

**soispoke** 15:55
I'm still hopeful we can really dig into timings and implementation details so we make it work in the end

**soispoke** 16:02
to me there is value in getting proposals to a good place on their own but if they end up being considered for inclusion we'll have time to experiment and test what exact tradeoffs we would have to make. On the FOCIL side, knowing what each step requires in terms of resources (memory, compute, bandwidth, time, etc..) is something we have to figure out anyways

**potuz** 20:31
I don't want to step into the work that <@363800010518822915> is doing on the spec side, but the lift from it to ePBS is not trivial. I already did it for 7547 (or rather 7547 was taken from an ePBS spec) and it's very different than just the stand alone PR. So just pointing that the work of going from standalone to combined fork is actually complicated

**terencechain** 20:38
Yeah. I made the same comment in one of the documents. There needs to be a parallel effort to think about FOCIL on top of ePBS. If by chance they both land in the same fork, whoever merges to `dev` last will be very upset. Even though it's overall good for FOCIL to be part of ePBS, it gives more time to verify

**soispoke** 20:50
ah yeah I wasn't trying to say it's trivial, just that it's best to consider both EIPs independently for now as there is no way to know how things will turn out, and I do think they're trying to solve very different issues that are pretty self-contained conceptually at the end of the day

**terencechain** 21:01
Hm. I ran into a blocker. I don't have a good solution, so I'm leaving it here to see if I'm missing something obvious. 
 
- Say I have a simple inclusion list container `{[]tx, []summary}` which represents a list of txs and their summaries  

- I have a committee, and I want to aggregate the summaries to represent which validator sends which summary: `{bitfield, summary, signature}`  

- I also don't want the validator to sign over every single summary, which makes it tricky


### 2024-09-18

**bridge-bot** 05:27
<nero_eth> Why wouldn't you sign the summary?

**soispoke** 07:17
I thought of the summary as one object that represents all txns, not as 1 txn = 1 summary. So the IL committee member would just have to sign the one summary encompassing all txns in its local list

**julianma_** 09:03
I must be missing something but why do local ILs have to be built upon a head? Local ILs do not have to be valid so I don't see why they would need a head

**terencechain** 13:46
The current idea is to sign one summary list per valiator. I specified that in the spec, but I realized it doesn't work if you want to aggregate the inclusion list summary to represent individual summaries. A better example would be:  
- Validator1: `{[s1, s2, s3], signature1}`  
- Validator2: `{[s2, s3, s4], signature2}`  
- Summary2 aggregate: `{s2, 0x11, aggregate_signature}`  

The problem here is that I won't be able to construct `aggregate_signature` based on `signature1` and `signature2`, unless the validator signs over individual summaries

**terencechain** 13:51
My current view is that inclusion list transactions can be invalidated:

1. Once they're placed next to the other local inclusion lists because inclusion list transactions can invalidate each other.
2. Once they're inserted in the block by the builder or proposer because existing block transactions can invalidate local inclusion list transactions.

However, from the perspective of local inclusion lists as independent entities, they should be valid since the nodes will verify them and only import them (that is, record which ones are aggregated) if they are valid individually.

**terencechain** 15:02
<@981249983196041218>  I just went over your [comments](https://hackmd.io/zhDEoj4KR5K8xXeubX0MRA?view).. can bring the convo here
- Would you say we should remove the proposer releasing IL aggregate step before releasing the block? If yes, I completely agree with you. I always found that step a little odd and extra. If it's to alert the builder, this can be handled by the builder API. We shouldn't use p2p gossip for builder-related stuff.
- I think IL needs to be branch-dependent. Imagine there are two block branches going on, `a` and `b`, the IL committee should only release ILs based on their current head view, and everyone else should validate and filter based on the head view. This intuitively feels cleaner and right. That's how we saw it in EIP-7547.
- I think local IL needs to be validated, meaning it's well-constructed, EVM-executable, and doesn't revert. I think whatever is cached or seen on the local node should be valid independently. The local IL could be invalidated when placed next to other ILs or other block txs, and that's ok. The verifying nodes of `n+1` will filter it out accordingly.

**julianma_** 15:04
Could you maybe provide some insights into how important these decisions are?

To me, it seems like a trade-off between bandwidth and computation. In your proposal, invalidation happens three times, which seems inefficient in terms of computation because you could also only do it in the second step you describe, namely when the existing block payload and inclusion list merge. However, then invalid transactions need to be gossiped which means there is more bandwidth required. Is this the problem and is this a big problem?

Are there other options? Could local ILs used in the nth slot be built upon the parent block in slot n - 2? Is it likely often a problem that the local ILs refer to a different parent block than the beacon block would?

**julianma_** 15:06
Yes I think that extra step should be removed, totally agree! The IL aggregate can just be released when the execution payload/beacon block is released. The attester view freeze deadline should be some time before this to prevent an IL committee member splitting the view of the attesters and the block producer

**julianma_** 15:07
We should have more of a discussion around the invalidation and this reply is also to that part 🙂

**soispoke** 15:22
This is what I had in mind:

Validator1 Local IL: `{[(FromA, GasLimitA), (FromB, GasLimitB)), (FromC, GasLimitC))], signature1}`
Validator2 Local IL: `{[(FromB, GasLimitB), (FromC, GasLimitC)), (FromD, GasLimitD))], signature2}`

IL aggregate: `{[(txnA, bitlist:10),(txnB, bitlist:11),(txnC, bitlist:11),(txnC, bitlist:10)], [signature 1, signature 2]}`

**terencechain** 15:28
But now imagine I'm a node. I received `block`, and in `block.body`, I process `il_aggregate`. I want to verify `signature1`. How do I know who signed the signature and what the message was that the signature signed over?

**soispoke** 15:29
About  the proposer releasing IL aggregate step, it was definitely about broadcasting it so the builder can see it, so if we can do it using the builder API that's totally fine

**soispoke** 15:30
could you not go back to the Local ILs to check that it matches?

**terencechain** 15:31
It could work but it's ugly for a pure state transition function to do this. 
This won't work for a syncing node. My node is two weeks old, my peer serves me historical block and I just want to verify il aggregate field as it is

**soispoke** 15:34
I guess I'm wondering why you would want to just verify an IL aggregate field as it is, attesters reconstruct their local IL aggregate based on their subjective views just to check if the IL aggregate from the proposer was constructed properly and according to the rules so they can then cast their votes on the whole payload (if valid)

**soispoke** 15:36
I saw it more as almost a temporary object to make sure everything is done right, rather than a permanent object nodes would want to check independently (I see your point though, agree it's not very most elegant )

**terencechain** 15:36
If we want to include IL aggregate in the block body, it needs to be verified, or else the proposer could add random data. If we don’t include IL aggregate in the block body, it’s a different story. I don’t have a strong reason for why we would include IL aggregate in the block body, except for rewarding

**soispoke** 15:39
ah interesting it brings us back to this 🙂 
Without rewards I don't see a big reason why we would have it as part of the block body but I need to think about it a bit more

how confident are you it'll be very difficult to deal with the signature/aggregates/verify part?

**terencechain** 15:45
I think there’s something clever to be done here. I haven’t fully used all my brain power on this yet, but I think for your EIP, it might make sense to do the following:

- No IL aggregate in the body, no reward. Reward is an ongoing discussion.
- No IL aggregate release over P2P.
- IL committee only sends the inclusion list based on the head view. Proposers only need to satisfy the inclusion list based on their head view, and attesters evaluate based on their head view.
- Local IL itself doesn’t need to be validated by the EL. It only needs to be validated once it’s inserted in the block by the EL, where we also check invalidations (as Julian suggested). I’m not convinced this is fine yet, but it’ll take me some time to sort this out.

**soispoke** 15:49
Ok I agree this makes sense for now, maybe we could have a few more eyes on this before we decide to include it in the EIP <@520034910149410861> <@486501030046203915><@672060238475558934> <@845691100072509460> <@981249983196041218>

**terencechain** 15:53
Sweet. Once we decide the parameters above, I'll need to rewrite the specs. Updating them will be quicker as it's mostly removing stuff


### 2024-09-19

**jih2nn** 00:31
I agree that aggregating ILs is not straightforward. You can't have validators to sign a shared data in one round when there are multiple IL proposers. If we aggregate ILs in append-only way rather than map-reduce fashion, it would increase complexity and require more data size.

This is just an idea but what if:
1) a block proposer in slot N aggregate ILs and pass it to IL committee in slot N + 1
2) IL committee in slot N + 1 signs the IL_agg and a block proposer in slot N + 1 aggregates signatures
3) a builder in slot N + 1 is constrained by the IL_agg

**jih2nn** 00:32
Not aggregating IL could be an option, but is there a slashing or penalty mechanism for IL committee? How do we know if an attester didn't receive enough ILs to validate a payload or pretend they didn't?

Also, even if we go without reward for the time being, I think the design should be forward compatible.

**kboom_ro** 06:04
CR-related protocol services are not (strictly) part of finality, so yeah, I believe penalties (if there will ever be rewards), will apply. But not slashing IMO. 

>Also, even if we go without reward for the time being, I think the design should be forward compatible.
👆 I agree, even if no rewards apply in Option 1 (altruistic participation)

**julianma_** 08:25
I think this sounds nice! I also need to think more about the invalidation part but apart from that I like that the IL aggregate doesn't even have to be released over P2P

**julianma_** 08:26
What exactly does this achieve?

**soispoke** 08:28
How do we know if an attester didn't receive enough ILs to validate a payload or pretend they didn't?

> We're relying on the honest majority assumption for attesters here, which I think is completely fine

**jih2nn** 08:30
You can have IL committee sign the same data, which is a list of summary, so that it can be aggregated by it. This would be the expected outcome:

aggregation_bits: BitVec[IL_COMMITTEE_SIZE]
inclusion_summaries: List[Summary, MAX_TX_PER_IL]
signature: BLSSignature

**jih2nn** 08:31
It's to mitigate the issue that we can't aggregate signatures if they're signed on different data. In case we want to put something onchain for reward or what not.

**terencechain** 17:26
wrote a post on focil design resource considerations: https://ethresear.ch/t/focil-resource-design-considerations/20457


### 2024-09-21

**jih2nn** 08:09
I have some questions, probably coming from my lack of understanding:

1) If there is no IL summaries included in a beacon block and no IL_agg broadcast, how does a block builder know what the ILs are? Should all builders keep listening on IL_local broadcast?

2) Would it be worth to not include IL summary to IL to save a little bit of network bandwidth? An attester can derive a set of IL summary from the union of transaction and the summaries will be used for only once when validating block to handle the AA issue anyway.

**jih2nn** 09:01
3) Previously, FOCIL addressed concerns around IL equivocation in EIP-7547 by including IL aggregate in a block, making IL equivocation would result in a block equivocation. How do we handle the IL equivocation concerns without having IL aggregate in a block?

**terencechain** 14:24
1) Builders should listen to the IL local broadcast. Today, we have a beacon API send point to stream payload attributes. You could also imagine a similar streaming endpoint for proposers to communicate their IL view to the builder, which the builder must include.

2) I think I agree that you need one of the two. I'm actually leaning more towards the design where the IL local broadcast should just be a summary, and the transactions should be in the local mempool, which the CL could retrieve locally. This design was first proposed by Peter, and I think he's onto something very interesting. Such a design would make blob inclusion lists easier. I'll do more thinking around this approach over the weekend.

3) It's worth noting that even IL aggregation in the block doesn't prevent IL equivocation. One could send conflicting IL transactions from the same address. IL equivocation is currently prevented at the p2p layer, where we only forward one IL transaction per validator index. As for whether this weakens consensus in any way, my answer is probably yes, but we need a deeper study.

**soispoke** 20:46
1) Agree with <@363800010518822915>, using p2p to broadcast the IL_agg seems pointless, a beacon API endpoint could work fine
2) The exact details are still being worked on, feels like there are different potential approaches to this (ones leaning towards letting go of summaries/aggregates and just validating txns), ones going in the opposite direction like the one Terence mentioned. I think the whole invalidation topic is quite tricky to get right, and having more people proposing designs and ideas is good! 
3) <@845691100072509460>: That's a good point, we could imagine keeping a sort of minimal IL aggregate in the block to keep track of what the proposer constructed and handle IL equivocation, bu without having as much added block validity coming from adding the IL agg.
<@363800010518822915> I don't think I understood your point, to me having an IL agg in the block does prevent IL equivocation by turning it into block equivocation

**terencechain** 21:10
My point for 3 was mostly without the IL committee signature in the summary, proposer could just manipulate the data however to its favor so it’s a bit useless

**potuz** 21:11
proposers sending the IL to the builder is not compatible with ePBS and seems also a latency problem even for Mev Boost, I'd advise you against it

**terencechain** 21:12
Yes, this definitely should not be a requirement step for epbs. Builders listening to the IL gossip is more than good enough

**potuz** 21:13
Even for Mev Boost it's a bad one, by the time the proposer contacts the relay, the builder already has the block

**terencechain** 21:16
Oh no, for mev boost, I’m talking about this as a beacon api streaming end point, not a builder api end point. Today we have beacon api end point to stream builder new head and withdrawals info. This is similar to stream builder about IL aggregate info. It’s an optional end point

**potuz** 21:28
ahh ok, so it´s not the proposer but just a beacon api endpoint. Got it, but in that case just the same standard endpoint that the local proposer would use should work for the builder


### 2024-09-22

**jih2nn** 03:23
1) So, we will be adding a new beacon API as a streaming endpoint for builders to fetch IL_agg. It sounds good but how do we guarantee that a proposer will respond with a correct IL_agg? Hoping the proposer to be honest seems fragile and it seems the same issue with your concern for point 3.

2) In the high-level, broadcasting summaries of transaction and fetching necessary transactions locally on demand looks similar to how recent consensus algorithms work and indeed interesting. Do you have a link to Peter's design? I'd like to learn more about it.

3) I don't think p2p layer forwarding one IL per attester can prevent equivocation. An attacker can send two different ILs to two different nodes, causing two different views unless there is some reconcile mechanism.

Overall, the approach that ~~attesters~~ IL committee broadcast their local ILs and a proposer uses it directly based on the honest majority assumption seems naive to me. Currently, there are multiple IL proposers but single IL_agg propser.. We definitely need a deeper study.

**soispoke** 06:36
I don't really understand the conclusion, how is relying on attesters' majority assumption fragile? If a proposer isn't honest and doesn't respond with a correct IL_agg, well then his IL_agg will be invalid and so will his block so he wouldn't get rewards. 
About mempool consensus ideas, one major issue is getting consensus in the first place, which wouldn't give us (by definition) the nice 1/n property that's strictly better for CR

**kboom_ro** 07:15
Interesting point 2) about CL retrieving local mempool. That would pretty much make the *IL_agg* the actual CL block wouldn't it? (Leaving blobs aside). I think V had mentioned this in a 2023 post

**jih2nn** 07:26
In the worst case scenario, the delta of Eval function would be 33.3%. Let's assume one third of IL committee are malicious and all local ILs are distinctive. The malicious members can send all different ILs to all attesters and the proposer (i.e., IL_1, IL_2, IL_3, ...), resulting in each of attesters and proposer have IL_agg differ by 33.3%.

The dishonest proposer can put whatever they want up to delta (or slightly less than delta as attesters' IL_aggs could be slightly differ). What I tried to mean by fragile or naive was this. (and I know there was a comment regarding this in the FOCIL ethresearch post.)

**jih2nn** 07:29
It may be impractical and/or I may missed something. If there is some analysis already thoroughly examined relevant issues, would like to learn more.

**soispoke** 07:56
Ah ok I see where the confusion comes from then, the delta of Eval should never be even remotely close to 33.3%, since we allow more time for proposers (then for attesters, e.g., 1sec more) to collect local ILs. This is how we can get the delta to a very small value, that should even coverge to 0 when we have more certainty about how to set timings exactly

**soispoke** 07:57
Ah ok I see where the confusion comes from then, the delta of Eval should never be even remotely close to 33.3%, since we allow more time for proposers (then for attesters, e.g., 1sec more) to collect local ILs. This is how we can get the delta to a very small value, that should even coverge to 0 when we have more certainty about how to set timings exactly by observing how the network behaves

**jih2nn** 08:11
I think what I don't follow here is about IL equivocation. If we don't put IL_agg in a beacon block, how can we prevent IL equivocation? If IL equivocation is possible, every slot where malicious IL committee members ratio is bigger than delta may result in block invalidation even if it's constructed and attested by all honest actors, which can hurt liveness.

**kboom_ro** 08:25
If a block gets invalidated, the next one will be more expensive no? So it's not rational for IL committee members to equivocate repeatedly, especially if they lose rewards.
What reasons are we considering for equivocation? Censoring or an attack?

**jih2nn** 08:40
Okay, with some incentive mechanism that we currently don't have yet, I think now the question is what the benefit of the attack is. Honestly, I don't have a good answer on the spot. It could be a censoring or an attack, didn't have specific purpose of scenario in mind.

**soispoke** 11:21
ok, yeah if it's specifically about IL equivocation and having the IL agg in the beacon block or not I think it'd be good to be a bit more specific about the attack you're thinking of. It's also different to "equivocate" on local ILs from committee members, and on the IL aggregate from the proposer, which one exactly are you concerned about?

**jih2nn** 12:05
It's about IL equivocation by IL committee members as it can corrupt IL_agg up to malicious members ratio. A proposer wouldn't benefit by equivocating IL as its block will be invalidated by attesters. Though a proposer can try to monetize its opportunity to tell builder the IL_agg by manipulating it up to delta, if it's worth it.

**jih2nn** 12:10
I might be wrong or missed something. Correct me if I'm wrong 🙂

**soispoke** 12:24
ok then if it's about local IL equivocation by IL committee members, I really don't see how including the IL agg in the block body or not changes anything? (this only related to IL agg/proposer equivocation) 

About the local IL equivocation, how would the IL committee members proceed exactly?

**jih2nn** 13:23
If some IL committee member A equivocated, there exists a validator V who has different local IL sent from A that is not included in the IL agg. (The term "included" might not be the case depending on the aggregation algorithm. I'm assuming IL aggregate is simply a group of all local ILs.) Then, V can submit the evidence, which possibly leads to slashing A. There may be no slashing for IL committee at all even in the future but my point is you can prove IL equivocation based on onchain history.

A can equivocate its local IL by sending IL_1 if recipient is the proposer of slot N and IL_2 otherwise. Timing would matter but not impossible imo. Is this impossible due to some specific P2P protocol?

**terencechain** 14:32
I don't think slashing is the right approach here. However, I do acknowledge that the current design can stall proposers, which leads me to believe we need the IL committee's signature for the aggregation field after all. 

Consider the following setup:
- The IL committee is just one party.
- The attester committee consists of two parties.
- The IL committee sends IL1 to attester1.
- The IL committee sends IL2 to attester2.
- IL1 and IL2 invalidate each other.

I believe the property we want is that even if attester2 only sees IL2 but also sees a block satisfying IL1, attester2 will still be able to vote for that block, provided there is a valid IL committee signature for IL1.

**kboom_ro** 14:43
It seems the IL committee's signature over  the IL aggregate is important, for attesters to properly run `Eval`

**jih2nn** 14:54
I think what we need is a deterministic and converging mechanism for attesters. IL aggregate signed by each IL committee members could be one solution.

**terencechain** 15:01
In the original proposal, the IL committee signs each IL, but the problem is that we won’t be able to aggregate that signature across different summaries. This will only work if the IL committee signs each summary, but I’m not sure what the performance penalty is

**jih2nn** 15:13
Another point to consider is how distinctive the summaries are. In the worst case, all of the summaries are unique, making signing each summary ineffective.

**jih2nn** 15:13
I also thought about pipelining aggregation but it would also bring other implications including 1 slot delay.

**jih2nn** 17:01
Regarding IL aggregation, what if a proposer aggregates and let IL committee to sign it back? Timeline wise:

Slot N, t1 (local IL propagation & aggregation): IL committee broadcasts local IL and a proposer aggregates local ILs
Slot N, t2 (IL aggregate propagation): a proposer broadcasts an IL aggregate
Slot N, t3 (signed IL aggregate propagation): IL committee signs the IL aggregate and broadcasts it
Slot N+1, t4 (block propagation): a proposer broadcasts a block along with the signed IL aggregate

IL aggregate can become a compact format such as:

```
aggregation_bits: BitVector[IL_COMMITTEE_SIZE]
summaries: List[InclusionSummary, MAX_TRANSACTIONS_PER_INCLUSION_LIST]
signature: BLSSignature
```

Also, it can be combined with ePBS, if it makes sense.

**soispoke** 17:04
Let’s x be the cutoff time, at which attesters don’t accept anymore local ILs

IL committee member A sends its local IL right at x trying to split the attesters’ views (so some see an IL, and others don’t ).   The proposer has let’s say 2 more seconds than attesters to get local ILs and produce an IL aggregate. So the proposer will definitely see the local IL sent by A.   Since the eval function explicitly mentions the IL aggregate is valid as long as it contains the same or more txns than what attesters see, both attesters that have seen the local IL and those who haven’t will consider the IL aggregate valid.

So this scenario is not a problem, right?

**jih2nn** 17:10
In this specific scenario, I think it's okay even if IL committee plays timing games since the proposer's IL aggregate is superset of each of attester's IL aggregates.

**soispoke** 17:13
ideally we'd want to keep the same slot "real-time" CR property


### 2024-09-23

**terencechain** 02:49
Wrote down the current FOCIL design and the open questions here: https://hackmd.io/@ttsao/simple-focil

Feedback welcome

**soispoke** 06:59
Here's a simple idea for dealing with local IL equivocation: Attesters need to stop caching/adding local ILs after the cutoff, but they can still monitor the topic to check whether any IL committee member double signed before they attest (slot n+1, t=4s)

`Let’s x be the cutoff time, at which attesters don’t accept anymore local ILs, but they keep monitoring the subnet to check if more than 1 local IL was sent by the same IL committee member.

IL committee member A sends two local ILs right at x trying to split the attesters’ views (so some see an IL_1, and others see IL_2)   The proposer has 2 more seconds than attesters to get local ILs and produce an IL aggregate. So the proposer will definitely see both IL_1 and IL_2. 

The proposer will have seen both IL_1 and IL_2, and we can make a rule that he shouldn’t include either of them in its IL_aggregate because an IL committee double signed. 

Now let’s remember that attesters actually vote for the block during slot n+1 (before or at 4sec), so by that time if they keep monitoring local ILs (without adding them) they will all have seen both IL_1 and IL_2 as well, and shouldn’t include them in their local IL_agg.

Even if by mistake, the proposer includes one of the 2 local ILs, he’ll have include more ILs than attesters, which still makes the IL aggregate valid.`

**jih2nn** 07:35
Having a delay between IL propagation and payload evaluation to deal with IL equivocation looks valid.

**fradamt** 08:34
re: equivocation, there’s a simply solution that generally works (didn’t read through the whole discussion, sorry if already brought up): if you see evidence of equivocation, you ignore all of the equivocating messages. So if an IL committee members sends multiple ILs, the only thing we care about ensuring is that everyone receives two of them and ignores anything from that member

**fradamt** 08:35
Ah yeah this exactly

**soispoke** 09:37
Let’s now think about the invalidation issue between 2 ILs.  Say every seen IL is valid against the head state, so the proposer includes the union of IL transactions in its payload. This means txns don’t invalidate each other within the same IL.

But what if txn_A in IL_A invalidates txn_B in IL_B. I guess the first thing to check is if changing the ordering of txn_A and txn_B solves it (in which case it should be ordered so no txn is invalid). If ordering txns doesn’t solve the invalidation issue, then one or both txn_A and txn_B could just be ignored and not be included in the payload.  What we could do is add a specific field in the IL_aggregate, so that the proposer can explicitly add txn hashes of txns it excluded because of invalidation edge cases?

**julianma_** 10:18
I think the idea makes sense but we should ensure that the attesters do not have to check too many cases before. Asking attesters to check whether a transaction could be appended to the execution payload, for example, is quite easy. On the other extreme, you could ask attesters to check whether a transaction could have been added at any point in the execution payload which would require more computation. Txs that have been ignored because of invalidation can be referenced but no txn hashes should be included because of free DA

**soispoke** 10:40
yes txn hash doesn't work (more like a summary for those txns) 

and I agree we should keep the attesters' load as low as possible, maybe just excluding txns that are invalidating each other in any order would work well enough

**terencechain** 14:01
This does worry me a bit. I think IL gossipsub will be more sensitive to DOS than people think. Even if we allow an additional IL rule based on equivocation for the network p2p rule, we still shouldn't allow forwarding more than one seen IL per validator index. I think this is fine, but I want to double check here

**fradamt** 14:03
I think we should allow forwarding exactly two per validator, so that knowledge of equivocation spreads by default but the max bandwidth is still at most 2x

**terencechain** 15:30
I'll update the FOCIL consensus spec to reflect the latest discussions above


### 2024-09-28

**potuz** 12:45
With the new endpoints for blobs, what are the thoughts of allowing blob transactions being covered in FOCIL?

**terencechain** 13:06
Yea. It does open the design space. We probably need ssz union for this, that is a container that is either IL transaction or a kzg commitment  (assuming we reuse the same engine api)

**potuz** 13:09
Why? if the tx is a type three tx then the builder knows what the commitment should be isn't it?

**terencechain** 13:23
But you need to broadcast the commitment over libp2p right, that's what I meant for the only container changes
- Alice constraint bob the builder on what to build next week
- The first step is alice needs to gossip the inclusion list to the p2p network so that everyone seen
- But I think we dont want to gossip the IL txs here, we just want to gossip the kzg commitment here
- So we need the IL tx which is a consensus type to realize kzg commitment


### 2024-09-30

**soispoke** 13:56
latest FOCIL CL and EL workflow: https://ethresear.ch/t/focil-cl-el-workflow/20526

**kboom_ro** 18:09
Interesting to see if it's going to be `gas` or `bits` as IL bundle threshold per block

**bridge-bot** 19:54
<nero_eth> 1. Should blob transactions be enforceable with FOCIL? I think it makes sense, even though it's unfortunate, to exclude blob transactions in order to avoid making local block building (under peedDAS) more difficult. The downside is, if a rollup’s blobs are censored, the rollup would have to revert to calldata.

2. Having a delta of 0 and a deadline when the network "freezes" their view of local ILs feels problematic. Local ILs could cause attesters to have split views, complicating fork-choice. In this case, the attesters would need a more relaxed function to validate whether the block is valid.

**terencechain** 19:58
(1) can be done, but I don’t think we want to broadcast real IL transactions for blob transactions. I envision a hybrid design that utilizes the engine API’s get blobs endpoint, where only KZG commitments will be broadcasted

**potuz** 20:01
reverting to calldata may be impossible in the future


### 2024-10-01

**terencechain** 21:09
I have a question if I may ask: how do we prevent FOCIL from being abused by the pre-confirmation market? It seems like any IL committee member could just sell pre-confirmations for the next slot's block, which feels like a dystopian outcome to me

**bridge-bot** 21:14
<justindrake> To prevent IL-boost for inclusion preconfs the cleanest is to not guarantee inclusion of transactions in the ILs whenever the block is full. (re @InclusionList_bot: <terence0083> I have a question if I may ask: how do we prevent FOCIL from being abused by the pre-confirmation market? It seems like any IL committee member could just sell pre-confirmations for the next slot's block, which feels like a dystopian outcome to me)

**soispoke** 22:08
2. Delta of 0 is only possible because the attesters freeze their views before the proposer does, explicitly so that local ILs don't cause split views.

**soispoke** 22:15
I agree the conditional (for inclusion preconfs), as well of the "anywhere-in-block" (for state preconfs) IL properties make them unsuitable for preconfs, and those properties are what we currently have in mind for FOCIL

**terencechain** 22:24
- How does "anywhere-in-block" make it unsuitable for preconf? The specific type of preconf I'm thinking of is just plain simple inclusion without any execution conditions
- I get that the block proposer can just stuff the block and doesn’t need to include the preconf transaction, but the block proposer may not care to pay the cost for this
- My concern lies around IL committee members becoming preconf members at the end of the day and taking off-chain payments. This is beneficial for preconf-based applications, as it allows the use of IL committee members instead of relying on a single monopoly proposer per slot

**potuz** 23:09
I think this thread more or less starting here says that we have to design inclusion lists assuming that 100% of validators will sell inclusion 
https://x.com/potuz_eth/status/1841241269323841603?s=19

**potuz** 23:10
I don't know about you, but this number disheartened me, I naively assumed that we had about 9% of vanilla validators


### 2024-10-02

**jih2nn** 02:56
I can relate this. I've been having this in mind and still not sure if those properties are enough to prevent preconf market from emerging. What if both IL committee and block proposers participate in some off-the-protocol preconf market following the same rule? Like a bidder request for a transaction inclusion along with where-in-block condition.

**jih2nn** 02:56
My concern is what if off-the-protocol incentive is big enough to distort the protocol design.

**jih2nn** 02:56
Might be worth to ask what people in MEV space think about this..

**soispoke** 06:38
- Anywhere in block means you have no guarantees IL transactions will end up at a specific position relative to the execution payload (unlike top-of-block or end-of-block) 

- The main question we have to answer when thinking about ILs being crowded by preconfs or valuable MEV txns is: Is it better to use ILs as a vehicle to include transactions than just trying to get your transaction in the block via builders, or directly communicating with proposers ("preconfers") using a dedicated lane/mechanism? 

I think with FOCIL and its current properties the answer is it's less practical to use ILs (via committee members) to include valuable transactions or to guarantee preconf commitments will be honored (or that preconfers will be slashed if not). At the end of the day, if you do want guarantees about your transaction being included or being put in a particular position in a block, you do want to rely on the block producer (proposer or builder), he's the one having the last look, and ultimately has more power to decide what goes in or not and where

**bridge-bot** 06:42
<nero_eth> Freezing the view before proposers doesn't solve the issue of publishing my local ILs exactly at the freeze-deadline. 
Conservative proposers might want to be safe and still include the stuff of a late IL. If my local IL reaches the proposer later than attesters, the proposer might ignore it (honest behavior) and get reorged. (re @InclusionList_bot: <soispoke> [reply]: 2. Delta of 0 is only possible because the attesters freeze their views before the proposer does, explicitly so that local ILs don't cause split views.)

**soispoke** 06:50
Wait, no but it does. The honest proposer behavior is to keep monitoring and caching local ILs ***after*** the freeze deadline. So that even if an IL committee member sends its local IL right at the deadline, the proposer will have extra time to see it and include it. Where did you see the honest proposer behavior was to ignore local ILs if seen after the deadline? Because that's wrong.

**jih2nn** 07:51
Also the proposer could potentially use an RPC endpoint of the IL committee member to request for the missing IL.

**bridge-bot** 08:06
<nero_eth> ahh gotcha! thanks (re @InclusionList_bot: <soispoke> [reply]: Wait, no but it does. The honest proposer behavior is to keep monitoring and caching local ILs ***after*** the freeze deadline. So that even if an IL committee member sends its local IL right at the deadline, the proposer will have extra time to see it and include it. Where did you see the honest proposer behavior was to ignore local ILs if seen after the deadline? Because that's wrong.)

**potuz** 12:33
how would that work?

**soispoke** 12:45
it's mentioned in the proposer section in this doc: https://ethresear.ch/t/focil-cl-el-workflow/20526

**soispoke** 12:48
why is that relevant for ILs, as in, as a user why would you buy inclusion from IL committee members and not from the proposer in the first place

**jih2nn** 12:48
After t=9s, IL committee freeze their IL views and stop forwarding new ILs. The proposer keeps listening and updating its IL view until t=11s. If there is any missing ILs by t=10s, the proposer can query the IL explicitly to the specific IL committee member. (t=10s is an example here.)

**terencechain** 13:43
Because the proposer may not offer this service, so now you went from 1 potential seller every 12s to 1+n potential sellers every 12s, and n is the number of committee members, there's no longer a monopoly per slot 
The type of transaction I'm looking at is just a simple inclusion

**potuz** 14:22
that's an RPC of the peers, not of the committee member as in the message

**potuz** 14:24
If there's any value into being in an IL for any reason, (for example the simple promise that you will be in an IL may be enough for some), then this can be trivially centralized and sold via an IL-Boost middleware, I do not believe this is a banal concern of mine

**terencechain** 14:28
<@725415098331430932> I wrote more about risks about IL opens door to out of protocol market like IL-boost: https://hackmd.io/@ttsao/il-market-risks
cc <@981249983196041218> as well. Feedback welcome

**soispoke** 16:47
what I'm simply saying is that what you can sell as an IL committee member is strictly worst in terms of guarantees than what a proposer can sell

your example, the simple promise that you will be in a local IL does not mean you'll get included, and you get even less guarantees about being included at a specific position,  so it is kind of worthless

**soispoke** 16:51
will read and give feedback but it does feel like we have been circling around these qs for at least two years

**potuz** 16:54
whatever it is, if it has non-zero value and it can be sold,  it will be sold, if we've learned anything from this place is that. And the problem is that as long as this thing is gated by a middleware, it doesn't matter if the mid request is high, it enables constant price censorship by paying enough on the middleware

**potuz** 16:55
With this I agree, the problem is that there may be a tweak in that to do this secondary market you don't need a middleware but an actual fork of clients

**soispoke** 16:55
that's not true, if you sell way less valuable things than another actor, why would people try to buy it from you?

**potuz** 16:55
Because these are disjoint sets, the proposer has more valuable blockspace and may want to charge more for example

**potuz** 16:55
you are either arguing that IL inclusion has zero value or not

**potuz** 16:55
I believe that it has non-zero value

**potuz** 16:56
And if we manage to mod the system in a way that a fork of a client is required, I believe that it's reasonable to expect that at least a percentage of validators will not run forked clients.

**soispoke** 16:59
Yeah I don't like this framing, people are running mev boost (98% or 99%) because it's (a lot!) more profitable than local building. 

I think people will not be willing to pay "for maybe getting included", when they can pay for "getting included" or "getting included on some state". If all you want is to maybe get included then send your transaction to the public mempool, pay the base fees and you have high chances to get included without bribing anyone

**potuz** 17:01
Let me put it a different way. Let's say I want to pay to be included and I am willing to risk not being included now cause it's not a time sensitive thing. You're right, I'm better off contacting the proposer. If the proposer does this for free, then perfect. If it does it for x > 0, then it makes sense for an IL provider sell it for 0 <y < x

**soispoke** 17:01
what I'm saying is that EIP 1559 already is meant to include your txn if you pay the base fee unless the block is full, I really don't see why anyone would run a middleware for the exact same guarantees

**terencechain** 17:01
I think this is useful for pre confirmation though, that is a the solo proposer may not opt in to the pre confirmation market but 1/n IL committee member might

**potuz** 17:02
not if my transaction is being censored, which is what this is willing to achieve if you are arguing that this won't happen because the network is censor resistant, then we don't need ILs to start with

**soispoke** 17:02
the 1/n IL committee can't give you a valuable preconf though, cause he literally can't guarantee he has the power to include your txn

**potuz** 17:03
this is if the 1/n are not all the same two centralized preconfers as we have today 2 builders, all enabled because of the middleware

**potuz** 17:03
this is my whole point, as soon as the market is viable, it becomes a problem

**soispoke** 17:04
what's the business model of these centralized preconfers?

**potuz** 17:04
charge to give a preconfirmation

**soispoke** 17:04
they sell worthless preconfs that can't give you any guarantees you will be included?

**soispoke** 17:05
it's so different than mev-boost

**potuz** 17:05
if every validator is connected to them they have a good chance of being good on their promise and searchers may be willing to pay for that

**potuz** 17:05
if its +EV

**soispoke** 17:06
a good chance is just not good enough to make it a business worth running, most builders are literally struggling to be profitable, imagine the same but with selling things no one wants to buy in the first place

**potuz** 17:08
Well, it seems that we won't agree here, to me is crystal clear that this has > 0 value, and if it does then it will be sold. You say it won't happen, I don't think we'll be able to agree because we sort of agree on the boundary conditions on the problem, just not on the outcome

**soispoke** 17:08
what you're ultimately saying is: there is a set of actors, their transactions are censored, and they are not willing to bribe proposers to get a guarantee their transactions will land, but it's also time-sensitive, and what they will do is bribe IL committee members instead so they can get a chance to be included, without any certainty

**soispoke** 17:09
and that set of conditions, is enough for literally an out of protocol market to emerge

**potuz** 17:10
No actually, I am describing a generic situation of selling of some blockspace that is worth > 0. If you want to have a specific situation that worries me it will be preconfirmations, but since I don't want to enter into a tangential discussion of how preconfirmations work, I describe the abstract problem of something that has > 0 value cause that's already uncontestable.

**soispoke** 17:11
right, but then you need to be more precise about what are the conditions in which something has > 0 value

**soispoke** 17:11
because it certainly does not have >0 value in most cases

**potuz** 17:11
I don't think so, unless you are indeed making the affirmation that this has value = 0.

**soispoke** 17:19
Yes I am making the affirmation that it has value = 0 in the vast majority of cases 

Literally the only case I can think when value > 0 about is so niche: I have a time sensitive transaction, it's censored by builders, and the proposer would charge too much or won't include it either. In that specific case I could say ok let me try to bribe an IL committee member so he can include my txn in his local IL.

**soispoke** 17:20
I really do want to convince you guys it's not an issue, happy to discuss more or jump on a call because at the end of the day if we can't convince you it'd be hard to convince other people

**julianma_** 17:20
I think the question is not about whether inclusion has any value. It is about what the additional value a middleware can offer. IL committee members are there to include your transaction. FOCIL should be designed for transactions pending in the mempool to be included within the next block. Middleware does not provide any additional value here.

**terencechain** 17:25
It's probably my misunderstanding, but I don't know why this type of market won't emerge:
1. I have a tx that wants to be included for `n+1`.
2. I know to be included, I have to pay the proposer of `n+1` an estimated tip of `y`.
3. At `n`, I host an ascending auction with the IL committees, starting from a low reserve value up to `y`, and see if any of the IL committee takes my tx.
4. If no IL committee takes it, I'm fine paying `y`, and if an IL committee does take it, I'm fine waiting another slot if the block is full (repeat the same auction)

Do we just not see a solid demand for this type of market, or do we suspect an actor would not use this type of market at all?

**potuz** 17:25
The middleware enables a centralized server to be contacted by many validators. There are many levels of preconfirmations that different degrees of trust people can act on. Some people will be happy to act on Arbitrum's sequencer's receipt. Others will wait for the transaction to appear on an L2 block, others will wait until the block appears in a batch in L1, and others will wait until this is consumed in L2 upon L1 finality. People are willing to act differently because there's different levels of danger and safety that the transaction will be included and how. 

If I am in a situation in which there are two builders that are making all Ethereum blocks, and I send them a transaction, and they both give me a receipt, I can trust that they will include it in a next block. If they are also the preconfers on which validators are connected and they include it in an IL, I get an onchain receipt, something that was seen by validators. This is the same difference than the receipt from the sequencer (that I hold and no one else saw) vs the L2 block that was seen by everyone and my tx was sequenced.

**potuz** 17:27
they both can be false: the builder can lie because they already filled the block and won't include my tx, and the sequencer can lie and actually equivocate on L2.

**potuz** 17:27
the cost of that lie is higher than the cost of just not doing anything after giving me a receipt, and that's what makes a receipt of an IL inclusion more valuable than the receipt from the builder that it will include my tx

**julianma_** 17:41
I still don't see what the value is that this middleware offers in general

**potuz** 17:42
The middleware allows validators sell their rights to submit inclusion lists

**julianma_** 17:42
It is not clear why IL committee members would be willing to take a lower fee than the proposer if they were to take a fee. Moreover, IL committee members will include your transactions anyway so there is no need to pay them out of band via middleware

**potuz** 17:42
if there's anything > 0 to gain from this validators may choose to use it

**julianma_** 17:43
What does the middleware allow the user to buy?

**potuz** 17:43
because a lower fee than the proposer is better than 0 that the protocol gives them

**potuz** 17:43
The middleware allows the IL submitter to outsource their IL in exchange for a fee, they get zero for their work from the protocol

**potuz** 17:44
The buyer is incentivized if it's a monopoly

**potuz** 17:44
because it gets agency to promise what the next block will have with an onchain receipt

**terencechain** 17:45
instead of buyer paying a tip to the proposer, the buyer just pay the IL committee out of protocol with a payment that less than tip and also get fast confirmation on a receipt under contigency that the next block wont be stuffed

**julianma_** 17:49
If the proposer does not accept a transaction that pays the base fee and a tip, then the proposer is censoring the tx so the transaction flowing through FOCIL is not bad. IL committee members will include the transaction anyway though. There is no need for the user to pay the IL committee members. Why would a user want to use middleware that increases their costs?

**potuz** 17:49
the user does not use a middleware

**potuz** 17:49
the IL members use the middleware

**potuz** 17:50
they do not propose ILs they outsource it to some entity

**julianma_** 17:51
If your point is that all IL committee members and the proposer collude to not include transaction that do not pay a monopoly price, then yes a middleware could make sense. FOCIL relies on an honest minority assumption though. If only 1 IL committee member does not collude and is willing to honestly include transactions, then this collusion does not hold and middleware is not valuable

**potuz** 17:52
no, there is no collusion here at all

**potuz** 17:53
- the IL member is incentivized to sell their rights to propose an IL because they get > 0
- The users that send transactions to the builders are willing to pay to get a preconfirmation that their tx will be included and they can act on some other exchange knowing that their tx will be included (with a promisse of a different degree) 
- The proposer has nothing to do with this. If the user sends their transaction on the mempool they don't get a guarantee of inclusion and not even a promise.

**julianma_** 17:55
I don’t agree with your premise that they get > 0. FOCIL is designed such that there is overlap between local ILs. If there is an honest IL committee member, it will include a users transaction, meaning the user gets included at no cost. The user is then not incentivized to pay for preconf middleware to get something it gets for free.

**julianma_** 17:55
If all IL committee members are not honest and charge a fee and the proposer is not willing to include your transaction, then users may want to pay but again there is an honesty assumption

**potuz** 17:58
When you send a transaction to the public mempool you do not get the receipt with a promise that you will be put on the IL at all, you don't get anything until you see it in the IL. And yes, in general, all CR algorithms work if there's a percentage of validators that are running vanilla software, which brings us back to the start of the discussion, it seems that that percentage on mainnet is < 2% currently as they are all not running vanilla software. It does seem that we have a fundamental disagreement here

**terencechain** 18:02
Another question to ask is: fast confirmation/instant receipt is super valuable, but how many transactions are willing to use this, given that the next slot proposer has the power to reorder those transactions at will

**potuz** 18:04
The reality of Ethereum today is that there are 1.5 builders making all blocks, they can be the preconfers, they are the sequencers of Ethereum and as such I think my analogy with the Arbitrum's sequencer's receipt is not really far off.


### 2024-10-03

**terencechain** 16:16
Builders can't be preconfers because they can't know for sure if they will win the block. The IL committee can actually be preconfers even though it's not 100% certain because the proposer can always have a full block, and I don't think it's the same argument to say builders can't know vs IL committee doesn't know, as manually stuffing the block is expensive to do

**julianma_** 17:58
I think the main question here is whether inclusion preconfirmations have any value. By EIP-1559, as long as a transaction pays the base fee, it will be included in the next block (unless it is censored). IL committee members do not improve upon this guarantee (again unless it is censored). As far as I am aware, there are no inclusion preconfirmations live now/big now, presumably because it is not very valuable.


### 2024-10-06

**julianma_** 09:25
Here is a note detailing why I believe FOCIL will not be taken over by profit-seeking out-of-protocol middleware like preconfirmations: https://mirror.xyz/julianma.eth/Gnd8N1IsoHuGHRisp6nCldlt72ZacoXUA-O76qQN3mc

**potuz** 10:17
> These two observations imply that all validators and more sophisticated agents can create inclusion lists equally well. Therefore, there is no reason for a validator to outsource its inclusion list construction duties to a more sophisticated party.
I dispute this point in two different levels: first  sophistication to prepare an inclusion list is irrelevant if validators get zero in-protocol. Of course if ILs were worth something and the would-be-payers would be able to reach IL members then yes, validators would not be motivated to outsource, but that's not the point being raised. Such a direct-to-IL-member market does require forking clients and a more invasive change. What we are arguing is that validators will outsource because they can simply run a IL-Boost.

Second, the statement itself is false: sophistication to create a block (or an IL) does not have to do with speed or latency or harware, it is mostly about having the transactions to create the block (or IL). In this case, the preconfers will be definitely more sophisticated as they will have the transactions that won't even be able to make to an IL on the public mempool

**bridge-bot** 10:52
<julianzma> The statement that no sophistication is necessary implies that if an IL-Boost were created, it would facilitate the fair exchange between an IL committee member and a preconf demander, not between an IL committee member and a relay/builder (if these preconfs were valuable which they shouldnt be). There is no need for a sophisticated intermediary. This can be done in the same way as the IL-Boost that you imagine and does not require invasive changes. So even if preconfs were valuable, then the sellers of the preconfs can still be decentralized.

**bridge-bot** 10:55
<julianzma> I address private order flow in the post as well.

**potuz** 11:02
It does: how will the transaction sender contact the IL member directly to send the transaction? The whole point is that I don't want my transaction to be in the mempool, I want to get a fast preconfirmation that it will be included in the next block

**potuz** 11:03
I can contact someone like Flashbots, but I cannot contact someone like Potuz's home

**potuz** 11:03
and Potuz can simply hook to flashbots by running a middleware without touching his validator at all

**terencechain** 14:07
I'm starting to see FOCIL as a poor man's version of MCP, where there's one first-class proposer and `N` second-class proposers. 
- The first-class proposer has the final reordering power.
- The first-class proposer’s transactions have priority over second-class proposers if the block is full.

I think there will still be a pre-confirmation market for 3 reasons: 1. Middleware is easy to implement 2. If there's extra APY, people will pursue it 3. There's >0 demand for pre-confirmation transactions willing to risk that their transactions may be reordered or denied if the block is full...

**terencechain** 14:08
I do agree max block size adds an interesting angle to these designs. In this respect, MCP is better than FOCIL, as things are  symmetrical

**soispoke** 14:20
- About MCP, I still haven't really seen a design specifying how it could work in practice so it's difficult to comment, but I'm curious to know what you meant by "things are symmetrical"?

- Yes, there are `n`  IL committee members and one proposer, and the proposer has the last look, reordering power and can stuff its block which is one of the main reason why it's unlikely IL committee members will be used for preconfs or valuable MEV txns imo  

- About the three reasons: 1. Middleware is easy to implement I agree, but adoption is still not a given. 2. I agree, and that's why I think proposers opting into preconf middleware is likely because they're the ones that can sell valuable guarantees on both inclusion and state preconfs. 3. I don't agree, I still don't see why you wouldn't just use the mempool if you are ok with you txn being reordered or not included

**terencechain** 14:26
For 3, because using the mempool alone doesn't give you the pre-confirmation receipt, you need a third party to provide that. In this case, the pre-conf buyer -> IL committee -> middleware -> pre-conf gateway. Then, the gateway or the committee returns the receipt to the buyer. The receipt claims that unless the block is full, the buyer's transaction is guaranteed to be included in the block

**soispoke** 14:30
right right I was just going back to: you can use the mempool (with no receipt or green tick but I mean at this point if you're not sure to be included you could just ask the wallet to send you a receipt optimistically as well) OR you can get a receipt from the proposer, which is much more valuable because you then know for sure you'll get included 

the weird middle option (IL committee gives a receipt without strict inclusion guarantees) doesn't have value to me, but it's ok to disagree on that

**soispoke** 14:32
Just one more thought about FOCIL not being as good as MCP: I think it might be a bit unfair to compare a realistic design we are working on, vs an idealised protocol in which multiple magically simultaneously release their blocks in parallel chains, without conflict, with an ordering rule no one can take advantage and that solves MEV altogether. In that case yes, of course the latter idealised protocol is better but we just don’t know how to make it work in practice

**bridge-bot** 14:33
<julianzma> The only way there is positive profit to get from selling your inclusion list construction rights as a committee member is if there is no honest committee member and the proposer charges a monopoly price. Collusion is required, otherwise the price of such a ‘preconfirmation’ is 0 and there is no incentive for a committee member to engage with such a market. We do not see any collusion middleware on Ethereum today

**terencechain** 14:38
I completely agree with this. I guess that was my way of saying MCP also enables easy selling pre-confirmation but without the final proposer's say, and I'm not arguing whether that's a good or bad quality

**terencechain** 14:42
I don’t understand this one. The way I see it, there are two types of parties: one that provides the pre-conf receipt and one that doesn’t. Here, we assume the proposer doesn’t provide the pre-conf receipt, and `x / n` IL committee members do. As a based rollup, I go to `x` for the pre-conf service, aiming to get the cheapest pricing.

**bridge-bot** 14:47
<julianzma> So first of all, you can get the same inclusion guarantees from sending your transaction in the public mempool as you can get from setting up a preconfirmation scheme with x/n IL committee members, so there is no reason one would want to set up such a preconfirmation scheme. If you were to set up such a preconf scheme, then the competition amongst the committee members would push the price of such a preconfirmation to zero, meaning there is no profit to be gained from participating in the preconf scheme.

**terencechain** 14:51
But the mempool can't offer the same guarantee: unless the block is full, if my paid transaction to the pre-confirmation gateway isn't included in the next slot, someone gets slashed (using the receipt as proof). I think this is where we disagree—whether there will be demand for such a market. I believe there will be

**bridge-bot** 14:54
<julianzma> I agree this is where we disagree 🙂 Why I say the mempool offers the same inclusion guarantees is that any valid transaction should be included anyway by the proposer or by the IL committee members (who are there specifically for this single task!). The proposers block is already invalid if it does not comply with the local inclusion lists. Applying slashing is unnecessary, how does it benefit a user in your eyes?

**terencechain** 15:02
Don't have a strong intuition on what type of new product may emerge, but we can speak from first-hand experience that users do love fast response times and confirmations (eg L2s). I think, in this case, the most valuable use case is a based rollup using this to pre-confirm their batches. Today, not all proposers opt in for pre-confirmation, but adding an IL committee to the mix would be useful for them

**bridge-bot** 15:19
<julianzma> I agree that fast response times are great but the IL committee does not generate guarantees that are meaningfully different from the mempool, except for censored transactions of course

**terencechain** 15:30
Our disagreement probably comes down to whether a probabilistic inclusion guarantee is useful, where unless the block is full, my transaction can get pre-confirmed a few seconds before the slot starts, signaling a high chance of inclusion

**bridge-bot** 16:14
<julianzma> I largely agree, but I think the following nuance is important. I think our disagreement comes down to whether a user may want a guarantee that the local IL member gets penalized if it does not uphold its promise to include the user in the local inclusion list instead of just using the 1 of N honesty assumption of FOCIL that at least one IL committee member will include the user’s transaction. I don’t see how this additional penalty would benefit the user.


### 2024-10-07

**potuz** 13:19
I think you're not reading the case about not sending the tx to the mempool, there's no need to have collusion, this is about having some signed receipt, that may still be reversible

**bridge-bot** 13:27
<julianzma> Could you explain what the value is of such a receipt for a user if there were no collusion between committee members? Because if there is no collusion, then there should be at least one IL committee member or the proposer that includes the transaction so it is not clear what the proposer gains with such a receipt

**potuz** 14:01
the user does not want to send their transaction in public

**bridge-bot** 14:04
<julianzma> Users typically do not send their transactions in public because they are MEV-related and they want to prevent things like sandwiching.

Sending a transaction in private to an inclusion list committee member does not provide these services that users who send private transaction want. Transactions are made public after they are included in an inclusion list so they can, for example, still be sandwiched.

**potuz** 14:14
you are not sending the tx to an inclusion committee member, you are sending it to a centralized preconfer, who will buy the rights from the IL members,

**potuz** 14:15
this market makes sense only if the centralized preconfer is also the block builder, which in Ethereum L1 is highly likely to happen since there's only 2 builders

**bridge-bot** 14:16
<julianzma> Then still the transaction becomes public as soon as the IL is broadcasted (re @InclusionList_bot: <potuz> you are not sending the tx to an inclusion committee member, you are sending it to a centralized preconfer, who will buy the rights from the IL members,)

**potuz** 14:16
that is fine, because by the time the tx is public you have a commitment for inclusion which is what you wanted

**potuz** 14:16
sending it in the public mempool makes the transaction public before you get this commitment

**bridge-bot** 14:17
<julianzma> If the block builder is already a preconfer, then obtaining a preconf from the IL committee member additionally has no value. I think this illustrates that preconfs from just IL committee members has no value (re @InclusionList_bot: <potuz> this market makes sense only if the centralized preconfer is also the block builder, which in Ethereum L1 is highly likely to happen since there's only 2 builders)

**bridge-bot** 14:18
<julianzma> Can you give an example of a tx that wants to be private before getting a guarantee of conditional inclusion but is fine with being public after obtaining the guarantee?

**potuz** 14:36
no I can't, I don't trade, But I see the usage of all these layers of preconfirmation promisses on L2

**bridge-bot** 14:40
<julianzma> Whether an IL design will be crowded out by external markets like preconfirmations is an important question. As argued in the post, I believe FOCIL is not susceptible to these types of markets. We do not have an example of how FOCIL would be crowded out so I think we should move forward with FOCIL since other designs seem far more susceptible to crowding out (EIP-7547 and BRAID as well). I am also in contact with builders in the preconfirmation space and up until now, I have not heard anyone of them making a point that FOCIL would be captured by preconfirmation markets. I will be in contact with them more and will update you 🙂 (re @InclusionList_bot: <julianma_> Here is a note detailing why I believe FOCIL will not be taken over by profit-seeking out-of-protocol middleware like preconfirmations: https://mirror.xyz/julianma.eth/Gnd8N1IsoHuGHRisp6nCldlt72ZacoXUA-O76qQN3mc)

**terencechain** 14:41
talking to searchers / pre-conf providers / pre conf buysers will be very useful

**bridge-bot** 14:43
<julianzma> Yes agree that this is important. Happy to do more of that and if others hear anything interesting, please keep us up to date as well 🙂


### 2024-10-29

**bridge-bot** 07:06
<nero_eth> I've been thinking about focil+aa and curious what you think about this:
https://github.com/soispoke/EIPs/pull/20

Basically, I think every tx needs to be simulated and the easy heuristics might be too broad to give validators/builders the certainty needed.


### 2024-11-04

**soispoke** 13:43
We just announced FOCIL EIP-7805: https://x.com/soispoke/status/1853420123563970810


### 2024-12-13

**poojaranjan** 13:51
**FOCIL Break-Out Room**
Friday, December 13th, 2024 @ 2pm UTC
Agenda: https://github.com/ethereum/pm/issues/1210
Zoom: https://us02web.zoom.us/j/89711946955?pwd=1LaWbbQbkVgAW7E6IeW1YwskuivUSp.1

**soispoke** 16:43
Here is the youtube recording for FOCIL break-out room #1: https://www.youtube.com/watch?v=SOt-rNDlsRU&ab_channel=Ethereum

**abcoathup** 21:34
Eth Magicians wiki post: https://ethereum-magicians.org/t/focil-breakout-1-december-13-2024/22160


### 2024-12-14

**jih2nn** 14:55
As we discussed in the first breakout, the PR to execution apis repo is now opened. Please take a look when you have time.

https://github.com/ethereum/execution-apis/pull/609

**jih2nn** 14:55
Also, here is another PR to geth: https://github.com/ethereum/go-ethereum/pull/30914

**jih2nn** 14:57
Other implementations can be found here:

Prysm: https://github.com/prysmaticlabs/prysm/tree/focil
Lodestar: https://github.com/ChainSafe/lodestar/tree/focil
Reth: https://github.com/jacobkaufmann/reth/tree/prague-focil
Lighthouse: https://github.com/jacobkaufmann/lighthouse/tree/electra-focil


### 2024-12-16

**terencechain** 03:30
Wrote down some thoughts on inclusion list committee selection. Feedback welcome: https://hackmd.io/@ttsao/il-committee-selection

**jgm** 08:28
The spec uses the terms "validator" "proposer" and "attester", does this translate to meaning that the validator client needs additional logic or is that implemented in the beacon node and the validator client is oblivious to these changes?

**jgm** 08:29
Also, at current it appears that `MAX_TRANSACTIONS_PER_INCLUSION_LIST` is 1 with a note that this is a placeholder.  What is the expectation about a real value for this constant?

**bridge-bot** 10:51
<nero_eth> it was 16, such that 16 txs with each max 8kib add up to 128 kib = size of a blob

**soispoke** 11:08
No this is the number of ILs (i.e., committee members)

**soispoke** 11:09
but the `MAX_TRANSACTIONS_PER_INCLUSION_LIST` is not relevant anymore, the size of each IL is now determined in kib, and yes it's 8kib per IL

**bridge-bot** 11:09
<fradamt> MAX_TRANSACTIONS_PER_INCLUSION_LIST is just there because lists in the spec need a limit. In practice we mostly care about the total byte limit, not the number of transactions, hence why it's just a placeholder

**jih2nn** 11:09
the latter is correct

**bridge-bot** 11:13
<nero_eth> ah yeah, confused that. the 8kib are uncompressed, right? maybe worth to put that somewhere explicitly, if not there yet.

**bridge-bot** 11:16
<fradamt> As for how to determine an actual value, I think we have to look at what the number of transactions actually influences. It doesn't change anything on the CL, but it does cause some (small amount of) work on the EL, namely having to validate (*not simulate*) the tx against the post-state of the payload before attesting. Also it causes some extra work to whoever builds the payload. We can look at this work and figure out what's a reasonable number based on that.

**bridge-bot** 11:22
<fradamt> In practice the number should probably be somewhere between 10 and 100. With 100, I think the limit shouldn't even be it, because (iirc) the minimum tx size is something like ~100 bytes, so the byte limit would be hit first. With 10, validating all 160 txs shouldn't be a problem (it's about the normal number of txs in a block, but we don't have to execute them). More would be better because then we can cover the mempool even when considering that ILs might overlap

**jgm** 11:26
Is the EIP still significantly in flux then?  I can see `MAX_BYTES_PER_INCLUSION_LIST` in https://eips.ethereum.org/EIPS/eip-7805 but there is no reference to it anywhere else in the EIP that I can see (I would assume that it would show up as a validation rule in https://github.com/ethereum/consensus-specs/blob/e678deb772fe83edd1ea54cb6d2c1e4b1e45cec6/specs/_features/eip7805/p2p-interface.md but there isn't anything there that references this value (although there is a reference to ``MAX_TRANSACTIONS_PER_INCLUSION_LIST in them)).

**soispoke** 11:31
Well I wouldn’t say “significantly in flux”, we’re are literally discussing setting a hardcoded parameter there because the spec needs a limit

**jih2nn** 11:33
iirc, originally IL is capped by the number of transactions and then switched to use total bytes later. I think consensus spec needs update.

**bridge-bot** 11:33
<fradamt> Elsewhere in the EIP it just says 8 KBs, without referencing `MAX_BYTES_PER_INCLUSION_LIST`, which we should change. And yes, I am also surprised that the p2p validation in the specs doesn't have that, that should be updated (re @InclusionList_bot: <jgm> Is the EIP still significantly in flux then?  I can see `MAX_BYTES_PER_INCLUSION_LIST` in https://eips.ethereum.org/EIPS/eip-7805 but there is no reference to it anywhere else in the EIP that I can see (I would assume that it would show up as a validation rule in https://github.com/ethereum/consensus-specs/blob/e678deb772fe83edd1ea54cb6d2c1e4b1e45cec6/specs/_features/eip7805/p2p-interface.md but there isn't anything there that references this value (although there is a reference to ``MAX_TRANSACTIONS_PER_INCLUSION_LIST in them)).)

**bridge-bot** 11:35
<fradamt> Still, wouldn't really say the design is in flux, limiting by bytes has been part of the design for at least a couple of months, as is basically anything discussed in the EIP

**jgm** 11:36
Okay so it's more a case of squaring off the EIP and associated docs with the changes that have been made during the process, thanks.

**bridge-bot** 11:41
<fradamt> Yeah, will do! Thanks for pointing it out

**soispoke** 11:42
Opened a small PR to explicitly refer to `MAX_TRANSACTIONS_PER_INCLUSION_LIST` when we mention 8KB in the EIP https://github.com/ethereum/EIPs/pull/9142

**bridge-bot** 11:54
<fradamt> ah actually that's on older commit, the `MAX_BYTES_PER_INCLUSION_LIST` check was indeed added: https://github.com/ethereum/consensus-specs/pull/4003/files#diff-0f7a06fa979df412c5acb834e61b60d638ce6397657b09968f66415cae998b5b
(Though the constant itself is not defined anywhere in the spec still, afaict) (re @InclusionList_bot: <jgm> Is the EIP still significantly in flux then?  I can see `MAX_BYTES_PER_INCLUSION_LIST` in https://eips.ethereum.org/EIPS/eip-7805 but there is no reference to it anywhere else in the EIP that I can see (I would assume that it would show up as a validation rule in https://github.com/ethereum/consensus-specs/blob/e678deb772fe83edd1ea54cb6d2c1e4b1e45cec6/specs/_features/eip7805/p2p-interface.md but there isn't anything there that references this value (although there is a reference to ``MAX_TRANSACTIONS_PER_INCLUSION_LIST in them)).)


### 2024-12-20

**0xunclebill** 05:45
hi <@694014391288332358> I'm looking through your Lighthouse IL branch. Seems like you're off to a great start! Just wanted to reach out and express interest in collaborating. I sent you a friend request on discord, lets discuss further over DM?


### 2024-12-30

**terencechain** 02:36
Here is the FOCIL implementation for Prysm, based on the consensus specs and EIP: https://github.com/prysmaticlabs/prysm/pull/14754  
Feedback is welcome!  
I'm currently thinking about the testing strategy and planning to write a more annotated version of the spec...


### 2024-12-31

**terencechain** 03:43
Some thoughts on focil end to end testing. Feedback welcome: https://hackmd.io/@ttsao/focil-testing


### 2025-01-06

**potuz** 00:53
Block building is currently centralized and two gateways produce essentially all blocks. Every single validator is connected to these two entities via a single middleware. Was there ever an answer as to why the following is not a  probable outcome to FOCIL:
1. I write a middleware like commit boost. All proposers connect to it. 
2. Searchers send bundles to a centralized party that sells bottom of block inclusion. 
3. IL Proposers get their ILs from the middleware. 
4. Proposer gets the block big from the middleware that enforces the right preconf gateway was used for the ILs and it corresponds to the builder of the block. 
CC <@361447803194441738> you've been thinking about preconfs. I'm just skeptical that ILs aren't profitable to sell.

**terencechain** 01:11
That's what I remembered. We had a lengthy conversation about the out-of-protocol commit boost market being viable. I think the last discussion ended with Julian releasing this post: https://mirror.xyz/julianma.eth/Gnd8N1IsoHuGHRisp6nCldlt72ZacoXUA-O76qQN3mc. There hasn't been any discussion since then. I haven't really read the post deeply yet, note to self to read it this week...

**potuz** 02:10
Yes I remember that document, my question remains though.

**sky.cactus** 06:12
What are some examples of profitable transactions in end-of-block positioning?

**sky.cactus** 06:14
Is there anything that can be done to make it so people don't want to be included?  Could the transactions have 1 block delayed execution to add a disincentive to wanting to get in (later inclusion is almost always worse)?

**sky.cactus** 06:16
Could we make it so transactions that are force included have to pay a higher base fee?  I'm not a huge fan of this, but it may be worth a small percentage increase to base fee in order to get stronger guarantees of censorship resistance.

**jochembrouwer** 06:59
If you have a tx where you want to be sure that it is included in the first "half" of the block (measured in gas units) then create a tx with a gas limit which is half of the block gas limit. It can then not be included in the block if more than half of the block gas limit is already spent

**sky.cactus** 07:07
Expensive, but interesting.

**jochembrouwer** 07:11
Note that this does not necessarily consume all gas: sender just has to have enough funds to cover that gas. So if you would have a simple eth transfer, but do not want it to be included in the last half of the block, you thus send the eth transfer with a gas limit of half the block gas limit. But, you still pay for 21000 gas units after the execution (you just have to have enough upfront cost in order for the transaction to be included at that point), you wil not have to pay half the block gas limit for the execution.

**bridge-bot** 08:35
<julianzma> The answer is that there is no known way to profit from such a middleware (that does not sell censorship resistance) and even if there were, that market would not be as centralized as the block building market is.

Your example does not work because searchers need to submit their bundles privately, otherwise they will be frontrun by someone else capturing the opportunity. In FOCIL, ILs become public before being included in the block. In other words, there would be no searcher demand for this product. (re @InclusionList_bot: <potuz> Block building is currently centralized and two gateways produce essentially all blocks. Every single validator is connected to these two entities via a single middleware. Was there ever an answer as to why the following is not a  probable outcome to FOCIL:
1. I write a middleware like commit boost. All proposers connect to it. 
2. Searchers send bundles to a centralized party that sells bottom of block inclusion. 
3. IL Proposers get their ILs from the middleware. 
4. Proposer gets the block big from the middleware that enforces the right preconf gateway was used for the ILs and it corresponds to the builder of the block. 
CC @paulhauner you've been thinking about preconfs. I'm just skeptical that ILs aren't profitable to sell.)

**bridge-bot** 08:36
<julianzma> Could you elaborate a bit why the question remains? The post is intended as a rough theoretical argument as to why FOCIL will not suffer from these sorts of out-of-protocol markets. Do you disagree with a specific argument or perhaps think an argument is not convincing enough? (re @InclusionList_bot: <potuz> Yes I remember that document, my question remains though.)

**matthewkeil** 09:37
Quick Poll for Breakout Room Day.  The original meeting was scheduled for 14:00UTC on Friday and on the call we suggested 14:00 UTC on Wednesday.  The second call is scheduled for Wednesday but I mentioned putting it up to a vote for subsequent meetings.  

https://github.com/ethereum/pm/issues/1238

Please signal your preference via:
🟢  for Wednesday
🔴  for Friday

**potuz** 09:59
The searcher does send their bundle privately, they only get revealed when the middleware has every piece on place, just like MEV boost. There are several variations, from clients blind signing (requires modification to clients)

**potuz** 10:00
Also these are bottom of blocks commitments from the builders, not subject to frontrunning, something that is being sold already today

**potuz** 10:08
Yes I disagree with the thesis of that document in a few places. I think I've already argued so here, but I'll get back to you in a couple of days with a more concrete design (overwhelmed now for a few days to catch up with past due work)

**potuz** 10:10
At any rate it'd be nice to hear if not preconf teams directly (there's a conflict of interests) from people that have worked on commit boost for example, that's why my ping to Paul

**bridge-bot** 10:12
<julianzma> Sure the bundle can be private until the IL is released but searchers today care about privacy until their transaction is confirmed in a block. Submitting bundles privately to an IL is like submitting bundles to the public mempool. (re @InclusionList_bot: <potuz> [reply]: The searcher does send their bundle privately, they only get revealed when the middleware has every piece on place, just like MEV boost. There are several variations, from clients blind signing (requires modification to clients))

**bridge-bot** 10:14
<julianzma> ILs are not commitments though. If a searcher submits a bundle aiming to extract bottom of block MEV, any other searcher, in particular the block builder, can steal the MEV opportunity. This is exactly why searchers require privacy (re @InclusionList_bot: <potuz> Also these are bottom of blocks commitments from the builders, not subject to frontrunning, something that is being sold already today)

**bridge-bot** 10:14
<julianzma> Sounds good! (re @InclusionList_bot: <potuz> [reply]: Yes I disagree with the thesis of that document in a few places. I think I've already argued so here, but I'll get back to you in a couple of days with a more concrete design (overwhelmed now for a few days to catch up with past due work))

**soispoke** 10:20
I think this also assumes all IL committee members actually collude, because if only one of them chooses not to use "IL-boost" and include transactions from the public mempool directly, then FOCIL works as intended

**potuz** 10:21
In part yes, I'll work the non colluding argument soon, but today over 98% of validators use MEV boost, so it's not out of a hat

**soispoke** 10:30
Ok, looking forward to it! But in fact, it only works if the block producer (proposer or builder) is colluding as well and doesn’t front/backrun bundles in ILs he receives before constructing the full exec payload. And yes more than 90% of validators use MEV-boost, because there is significant value in doing so (which I still don't think is the case for FOCIL, because of its properties => conditional, unordered, anywhere-in-block and txns made public before the block producer gets the last look)

**bridge-bot** 10:32
<julianzma> MEV-boost doesn’t have a colluding element though. In fact, proposers do not run a software in which they collude to sell blocks to extract multi-slot MEV. (re @InclusionList_bot: <potuz> [reply]: In part yes, I'll work the non colluding argument soon, but today over 98% of validators use MEV boost, so it's not out of a hat)

**soispoke** 10:47
[attachment: Screenshot_2025-01-06_at_10.45.41.png]

**potuz** 14:07
This is already the case today when they are selling bottom of block, the builder is a trusted entity (or a restaked entity if  they'd follow my design with 7732 in place) in preconf cosntructions

**potuz** 14:08
yeah what I mean is IL-Boost includes MEV-Boost in this doom future, they aren't separate pieces of software

**terencechain** 15:03
I think the  difference here is in potuz's model, searchers and builders all submit to the same gateway. So now imagine you are a pre-conf buyer. (ex: for tx inclusion that is ordering ~~dependent~~ independent), Today I only can buy it from 1 seller that is the block proposer, in focil I can buy it from 17 sellers. The requirement is they all go through the same gateway
[attachment: Screenshot_2025-01-06_at_7.00.20_AM.png]

**soispoke** 15:29
Yes, I mean if all validators decide to not follow the protocol honestly, collude and agree not to include any transactions pending in the public mempool anyways (choosing instead to rely on centralized parties to build ILs for them) then there is not much hope!

**soispoke** 15:29
I don't think that's true, for txn inclusion ***that is ordering dependent*** you can only get it from the proposer.

For inclusion only (ordering agnostic) you could buy it from IL committee members, but then again your txn or bundle will be made public to everyone including the proposer who has a last look/say so he can place your txn anywhere he wants.

To sum up:  
- If you want preconfs and ordering guarantees, dealing with the builder directly is much easier (no need to go through IL committee members) 
- If you want to be included (no ordering guarantees), just submit via the public mempool and honest IL committee members will include your txn in their ILs. 
- The only case in which it's worth trying to get your txn into an IL rather than through the public mempool is when the proposer is actively censoring this transaction. This will never get you ordering guarantees, but will force the builder to include it in its block.

**terencechain** 15:41
ah, sorry for the typo. I do meant ordering indepdent in my original sentence... 
The only market I'm thinking is the following, but not sure if such market exists, better to have the pre conf team chime in
- the tx itself is ordering independent
- the tx sender will like and pay for a fast UX response (ie L2-like UX)
- proposer of the subsequent slot is not selling pre conf
- 1/n IL proposer is selling pre conf

**soispoke** 15:46
ah yes then I agree, the only thing I would add is: your preconf going through ILs is always going to be "weaker" than one given by the proposer because the proposer could always miss its slot (intentionally or not), or fill its block and not include the txn

**terencechain** 15:51
Right, it’s weaker than going through the main proposer, but the main proposer is not selling to you, so the second-best option is to go through the IL proposer. I think the auction can be designed so that if the slot is missed, the pre-conf buyer doesn’t have to pay anything, as if the exchange never happened

**bridge-bot** 15:57
<julianzma> The value of a preconf from an IL proposer should be close to zero (unless your transaction would be censored by the block producer), because:
1) there is very little added value over sending a transaction to the public mempool since transactions from the public mempool should also be included in a block.
2) There are 16 IL proposers out of which there should be a large number willing to sell such preconfs driving the price to buy such a preconf to zero because of competition (re @InclusionList_bot: <terence0083> [reply]: ah, sorry for the typo. I do meant ordering indepdent in my original sentence... 
The only market I'm thinking is the following, but not sure if such market exists, better to have the pre conf team chime in
- the tx itself is ordering independent
- the tx sender will like and pay for a fast UX response (ie L2-like UX)
- proposer of the subsequent slot is not selling pre conf
- 1/n IL proposer is selling pre conf)

**bridge-bot** 15:58
<julianzma> Moreover, it is not a market that seems to gravitate towards centralization as there is little sophistication or barriers to entry necessary/to overcome to provide such preconfirmations

**terencechain** 16:20
I'm not sure if such a product exists or is profitable, or if I'm just imagining things. Suppose you're an exchange with ~15% of the stake—you could act as an IL proposer ~90% of the time and essentially become a "poor man's" version of an L1 sequencer, selling pre-confirmation UX. Even if a transaction doesn't get included, it can still make it through the public mempool. For point 1, the question is whether people would pay for it. My initial thought is that they would, but we need input from the pre-confirmation team. For point 2, I don't have a strong argument—it's beyond my expertise. Hopefully, a competitive market would eliminate it...

**soispoke** 18:31
I was thinking we could skip this week and schedule the next FOCIL breakout room for next week if that's alright with people. I would love for people who have been working on it during the holidays to share updates but I wouldn't want to rush them into it. Then we can plan and schedule a more regular cadence for breakout sessions if everyone is onboard. Does this sound good? The alternative would be having a quick breakout session this wednesday.

**jacobkaufmann** 20:26
I would be in favor of moving it to next week


### 2025-01-07

**potuz** 00:24
If it's next week what would be the day?

**terencechain** 00:33
I'd prefer wed.  Thursday is ACD. Friday is epbs right?

**matthewkeil** 08:59
Yes. Wednesdays are mostly open bi-weekly starting next week.  There will be some overlap with Roll Call for L2EVM (Feb 12, Mar 12, Apr 9, Aug 13).  If we have this week and do biweekly cadence it will overlap with Roll Call on Jan 22, May 14, Jun 11, July 9.

If we move it to next Tuesday 14th, and use two week cadence it will not overlap any meetings.  How does that sound ??

**soispoke** 08:59
The poll seems to indicate wednesday

**matthewkeil** 09:01
I guess we can just keep with wednesday though.  Not sure how critical it is that we not overlap RollCall though.  Does anyone here join that meeting?

**soispoke** 09:02
I'm honestly fine with either tuesday or wednesday, my only preference is we wait until next week so that people that have been working on FOCIL can have some time to prepare and present their progress

**matthewkeil** 09:03
agreed 👍

**matthewkeil** 09:04
Quick poll to make sure we are ok moving to Tuesday (biweekly cadence) instead of Wednesday.  Either would be 2pm UTC
🟢 for Tuesday (Jan 14)
🟨 for Wednesday (Jan 15)


### 2025-01-08

**0xunclebill** 09:04
I'm trying to understand how to implement the helper function `validate_inclusion_lists`

https://github.com/ethereum/consensus-specs/pull/4003/files#diff-26426b9b899404021b0ddbc114d42e93a98ebf34b93b4d2b7c8175180599b6a2R32-R41
 
in the case where some transactions from the IL arent included in the payload, it seems like the cl will need to make an engine api request in the payload to verify transaction validity?

**terencechain** 15:45
It's in the engine api as defined here: https://github.com/ethereum/execution-apis/pull/609
if new payload returned something like `INVALID_INCLUSION_LIST`, you would flag the block and the attesters would vote for its parent block subsequently


### 2025-01-09

**nc1234** 04:48
Is there a focil engine API spec drafted somewhere? I think we need an endpoint something like `getILCommitteeDuties` for vc to know they are part of ILC and an endpoint to submit signed IL to bn

**terencechain** 04:55
I think you meant the beacon API spec? 
No, it hasn't been drafted. In the Prysm implementation, I just overloaded the regular duty endpoint and added the inclusion committee there, along with one to get the unsigned inclusion list and another one to submit the signed inclusion list

**nc1234** 05:00
Yea beacon API. I will draft something up tomorrow or Friday. Should be pretty straightforward

**paulhauner** 23:45
I would argue there is non-zero value in having control of (or getting commitments from) IL committees. However, in my view I think it's very unlikely that the value is high enough for a market to emerge.

Julian's post describes very well a lot of reasons as to why such a market would be of very little value. I'm not sure it's clear that there is *"no incentive to outsource inclusion list construction to a centralized set of agents"*. I argue the incentive is non-zero, but more importantly, not significant.

For example, imagine a profit-maximising builder who also acts as a preconf gateway. The builder is designated preconf signing rights from validators and the builder provides preconf pricing to L2s etc. The builder is pricing preconfs and therefore taking the "slashing" risk if they are not included. The builder having control of ILs will increase the probability of their preconfs getting on chain. E.g. the builder has 31 of 32 proposers in an epoch; controlling the ILs of the first 31 proposers increases the likelihood of a builder preconf landing in 32nd, non-builder block. Maybe enough so that it hedges their risks or forms a product itself.

In this case it might make sense for the builder to say "give me your IL rights and i'll pay you a flat fee for them".

**paulhauner** 23:45
So, I think there are pathological scenarios where centralized IL building makes sense. I.e. there is *some* value in centralizing IL building. However, I do not believe the risk is significant enough to do anything about. These are my main reasons:

- IL guarantees are weak (i.e. they fail in congestion)
- There's no transaction blinding
- There's significant overhead in building an IL marketplace (modifying clients, mev-boost, modifying builders, etc).
- There's a strong narrative as to why it's socially unacceptable and I believe validators would not violate it (the reward for violation is very low and they already have non-IL blockspace to play MEV games in)

So, I am not concerned about ILs turning into a marketplace for preconfs, etc. I don't have a proof, but it's unclear to me that proof is possible here. Any protocol agency is worth *something*.


### 2025-01-10

**nc1234** 02:19
Why would we need `MAX_REQUEST_INCLUSION_LIST` for reqresp response? It is safe to assume one IL committee member has at most one IL to be considered so we can just do `List[SignedInclusionList, IL_COMMITTEE_SIZE]`. Unless there are some future focil design that allows a committee member to have multiple ILs accepted

**potuz** 11:03
Thanks for this, on this point: 
> ... They fail on congestion

Why is that the case? In the scenario you're describing, the builder is incentivized to include the IL even on congestion

**bridge-bot** 11:26
<fradamt> If the current builder is the same one who provided the preconf, then they don't need the IL at all because they are in control of blockspace. If it's two different entities, then the one who provided a preconf (that they're trying to ensure works out through the IL) does not have much of a guarantee, because the block could just be full and the IL does nothing. And if the block wasn't full, the only reason why you wouldn't be included without being in an IL is actual censorship

**bridge-bot** 11:27
<fradamt> Any IL market is at most a market for not being censored, because that's the only thing ILs actually do in this design

**potuz** 20:01
What I'm thinking is on a double commitment, that for certain IL proposers the builders are committed to include their ILs (they participate in some based roll-up system for example) and for certain block proposers (from the same rollup) they are committed to include their own preconfs. Thus they're incentivized to do both.

**terencechain** 21:03
I think it's better to identify the actors as follows:  
1. Proposer  
2. IL proposers  
3. Builders competing in mev-boost  
4. Builders competing in il-boost  

Then my best argument for a market to exist:  
- (1) can't be selling IL because then ppl should just buy from the proposer
- (2) are selling, and preferably 1/n—the more competition, the lower the value  
- (3) and (4) work best if they are the same player behind the scenes


### 2025-01-14

**nc1234** 02:24
https://github.com/ensi321/beacon-APIs/pull/1 . Just added beacon api that are related to  ILC duty.

**nc1234** 02:26
For  `produceInclusionLists`, I think we need to pass in `validator_indices` in case vc has multiple validators that are in the same ILC so bn won't generate the same IL for each validator

**nc1234** 02:38
Block proposer should inform EL at 11s in the previous slot about the ILs used in the block. How did you handle this in Prysm's implementation? Did you piggyback ~~`produceBlockV3`~~ `publishBlockV2` or have a separate beacon endpoint to pass the IL list info?

**jih2nn** 02:44
Currently we use `engine_updatePayloadWithInclusionListV1`. This is an open implementation though.

**nc1234** 02:46
Does vc directly calls engine api to EL? Or does vc call bn and then bn calls EL?

**terencechain** 02:49
VC typically doesnt have access to EL, VC calls BN

**terencechain** 02:52
I thought about this for a while and I didnt think there's a reason to input validator indices, so for example... but I'm not really the API guy. In prysm grpc api implementation, we are doing
Input -> `slot`
Output -> `(inclusion_list_committee root, inclusion_list_txs)`

**terencechain** 02:54
I just have a background routine that triggers at 11s mark. I wrote up something here: https://hackmd.io/@ttsao/focil-implementation-notes#Block-Building

**jih2nn** 02:57
This makes sense only if IL construction algorithm takes  `validator_indices` into account. If those validators share EL, I think they likely produce same or similar ILs as they have the same view on their public mempool.

**nc1234** 03:09
I think EL should be able to produce multiple non-overlapping (or at least slightly different) ILs at any given instance so local ILC validators in this case won’t sign and broadcast the same IL. Sounds wasteful if they broadcast the same set of IL transactions imo

**jih2nn** 04:28
It sounds legit but one concern I have is that the protocol should be kept from being too opinionated about the IL construction algorithm. One idea would be providing the IL design guide but maybe requiring all ILs should be different for all local VC is too strict.

Do we have the numbers like how many validators ran by the same machine on average?

**sproul** 05:22
I've just started looking at FOCIL and have some questions about how re-orgs are meant to work.

I've seen the spec function `get_attester_head` which results in attesters voting for the parent of a block that is not IL-compliant. My understanding is that we intend for these non-compliant blocks to get reorged out (LMK if this assumption is incorrect). There are two issues I see with this as written:

1. There are no changes to `get_proposer_head`, which is the current mechanism for performing single slot re-orgs of late blocks. Although it's true that reorg-enabled proposers will attack and orphan blocks with insufficient attester weight, at the moment they will only do this for _blocks that they see late_ (after 4s). This means on-time blocks that aren't IL-compliant won't be re-orged by this mechanism. AFAICT there's no other mechanism to re-org them specified currently, so the result is that blocks that aren't IL-compliant just stay in the chain with low attester weight. This screws the attesters (they voted for the wrong head), and doesn't punish the censoring proposer at all. If anything it punishes the proposer at the next slot, who gets less attestation rewards for including all the missed-head attestations.

**sproul** 05:22
2. Even if we modify `get_proposer_head` to encourage re-orgs of non-compliant blocks, the current approach with `get_attester_head` is limited to re-orging over a single slot. Take the following scenario: A is on-time and compliant, B is on-time and non-compliant. Attesters in B's slot vote for A, so B is weak. The proposer of the next slot then (maliciously) proposes a new non-compliant block C on top of B. At this point C gets the proposer boost, becomes head, and `get_attester_head` returns B (a non-compliant block!) because it is the parent of C. This suggests to me that we might want to change the definition of `get_head` so that it excludes IL-invalid blocks, _or_ change `get_attester_head` to be applied recursively (so that it keeps returning A), and update `get_proposer_head` to support multi-slot re-orgs.

I'm probably missing something, but interested to hear thoughts on this.

**terencechain** 05:34
Yeah, for (1), there's definitely a plan to update get_proposer_head. In my Prysm notes above, I mentioned we need to check the following areas: attester (also make sure head vote and FFG vote compliance), sync committee, and proposer. Thanks for the reminder.

For (2), I don't have a good answer, we probably need forkchoice experts like Francesco or Potuz to weigh in. We should run some fork choice analysis for this type of scenario. I'll add one more complication to your example: in the current spec, the inclusion list is only propagated through gossip (no RPC request/response). So if you're a syncing node using RPC to sync to B, then receive C over gossip, you won't be able to check the inclusion list satisfactorily for B...

**sproul** 05:37
Thanks for the speedy reply!

For us, implementing the `get_attester_head` changes as written is a bit invasive, because we have a cache of the canonical head, and a bunch of stuff derived from that. With `get_attester_head` these caches become more or less useless.

Compared to if we redefine how the head is determined, in which case not much changes at all outside fork choice

**sproul** 05:51
cc <@520034910149410861> 🙏

**terencechain** 05:55
I think this applies to Prysm as well. Strongly support having a single function for retrieving the correct head to be used for validator duties....

**fradamt** 09:49
Yes, we should modify `get_proposer_head` in the way you suggest, if we decided to not make deeper changes to the fork-choice. And also yes, it is limited to one slot, and if someone controlled two block proposers (really proposer, not builder) in a row they could ignore the ILs in the first slot. If we want to improve on this, I think we should move to (block, slot) fork-choice. I have preferred to leave this question as separate from FOCIL, rather than directly putting it in the FOCIL specs from the beginning, because imo even the weaker enforcement based on proposer-boost reorging (with the modification you mentioned) would be good enough, and these fork-choice changes are meaningful by themselves.

**fradamt** 09:54
To be more explicit about the specific point of extending IL compliance over multiple slots, I think it's much cleaner to avoid doing so, and instead having ILs be ephemeral, not something you need to keep track of or sync. And even if we did keep track of them, the issue is that you cannot a posteriori say that B from slot N is not compliant because it doesn't respect some IL from slot N that you have received, because you don't know when the IL first became available. You can only judge B to be compliant or not if you were online at that time. Also, even online validators might disagree about whether a block is compliant or not, because they might have received certain ILs at different times, on either side of the deadline. In that case, there's no way to heal their views so they agree. Instead, we forget about the initial compliance assessment and just go with the votes, so the problem is reduced to the usual one of agreeing on a fork-choice winner

**sproul** 12:21
ok cool, one problem with `get_proposer_head` at the moment which we may need to solve, is that we have to guess when we might want to reorg a block, and _suppress_ the fcU call to the EL. This is because EL’s don’t support building on a block that isn’t the tip of a chain (at least the last time I checked, some of them might support it now). I made an issue about this a while ago here: https://github.com/ethereum/execution-apis/issues/313

**nflaig** 12:22
if we just consider solo stakers it's likely below < 10 keys per node, even with hundreds of keys it seems highly unlikely that the same node has to build 2 ILs for the same slot

**fradamt** 12:38
Agree. I don't think it's at all worth worrying about the case of multiple IL proposers on the same machine.

**nflaig** 12:40
maybe can clarify this in the call, but it avoids some complexities on the beacon-api and EL side if we just ignore this edge case

**terencechain** 14:00
where is the zoom link for the call?

**sibkatya** 14:00
Google calendar

**terencechain** 14:01
https://us02web.zoom.us/j/84332720478?pwd=xtSJe8qQACMD8m8UaPWNahzM8gmaKx.1

**matthewkeil** 15:06
Notes from the FOCIL 2 meeting:
https://github.com/ethereum/pm/issues/1238#issuecomment-2590169551

**jih2nn** 15:19
<@363800010518822915> I've rebased the Geth PR to the latest commit on master branch and still got the same error. Do you know which branch it should be based on? Perhaps someone from Geth team could help..?

**sibkatya** 15:36
Here is the metrics issue, feel free to comment on what you would like to monitor and measure. I will build an initial Kurtosis dashboard as well

https://github.com/ethereum/beacon-metrics/issues/15

**terencechain** 15:57
For Electra testing, we are on:  lightclient/go-ethereum:prague-devnet-5
It could be a prysm bug as well. I woudln't rule that out. I'm not sure if latest geth develop support devnet5. What is the error you are seeing?

**nflaig** 20:45
<@725415098331430932> on the topic of IL markets, I was reading [Uncrowdability of FOCIL](https://mirror.xyz/julianma.eth/Gnd8N1IsoHuGHRisp6nCldlt72ZacoXUA-O76qQN3mc) yesterday and one part which I don't see covered is that inclusion lists can be used to get transactions in with 0 priority fee and the difference what the tx sender would have to pay in ETH as priority fee to get it in via mempool (or private order flow) could be payed to the IL committee member, or slightly less so it would be a win-win for both parties.

Since the only goal here would be to get the transaction in cheaper the fact that it is unblinded, has weak inclusion guarantees and ordering wouldn't really matter.

**soispoke** 21:58
If there is no congestion and your goal is only to get included, why would you pay priority fees in the first place? You can just submit your txn via the mempool, it’ll get picked up by IL committee members and get included anyways.

If you want your transaction to be executed on a specific state (e.g., arbitrage) and use priority fees to tip the proposer, then you should then it to the proposer directly, because txns in ILs get revealed publicly before the full block is built (and can be frontrun). Paying IL committee members doesn’t give any ordering or position in the block guarantees.

**nflaig** 22:06
so right now there is no incentive to include a tx without priority fee in their block right? even when looking at this block for example https://etherscan.io/block/21625076 which is -27% gas target each transaction in that block still pays a priority fee. With FOCIL would all those be 0 priority fee then because IL committee members include them from mempool and the proposer is forced to add them?


### 2025-01-15

**potuz** 00:49
I thought this is still an issue for local blocks. Builders do prepare both blocks but the local El still ignores FCU to an old head afaik

**potuz** 00:57
Get proposer head is still optional in the spec isn't it? 

The mechanism to deal with reorgs changes with or without EIP-7732 and instead of modifying this one I'd go with enshrining the right reorg mechanism when this solidifies. I haven't touched get_proposer_head either in EIP-7732 in the hopes that we will eventually merge a mechanism that guarantees these reorgs

**sproul** 01:25
yes as far as I know nothing has changed here

**jih2nn** 03:12
For Electra testing, we are on:

**terencechain** 03:19
A quick writeup on FOCIL and reorg late block. Does this look right? https://hackmd.io/@ttsao/focil-reorg-late-block cc <@602753420033785856> <@520034910149410861> or are you thinking of something else

**soispoke** 08:34
Ah ok I see your point! Yes I guess users could more easily set priority fees to 0 and get included by IL committee members. If the goal is only to get included, I think that's fine: their transactions are still valid according to the protocol (i.e., as long as they pay the base fee) so in theory they should be included even if they don't tip proposers/builders. 

Now imagine users decide to use the priority fees to pay to the IL committee instead, just to get included (do you just pick one? do you split the fees and send across all IL committee members?). The fees should be insignificant, because you could always just send you txn to the public mempool and expect it to be picked up by one of the IL committee members anyway? I agree this is not a perfect design, that's why we're working on a proper transaction fee mechanism for FOCIL (e.g., priority fees could be split across IL committee members that include a txn, or there could be a dedicated "inclusion fee", see https://ethresear.ch/t/towards-attester-includer-separation/). We have a grantee from Nethermind research working on this specifically, we have already published a post about ideas in that direction (https://ethresear.ch/) and are planning on spend more time/resourcs figuring this out! 

But we think it's good enough for a first version of FOCIL to rely on altruistic behavior from IL committee members, and most importantly it still prevents MEV transactions (that want to be executed on a particular state) to use FOCIL as a vehicle and crowd ILs.

**nflaig** 08:47
Thanks for the detailed response 🙏 

> Now imagine users decide to use the priority fees to pay to the IL committee instead
Exactly this what I had in mind but you might be right that it's not a lot of value to be made here because if there is congestion (ie. higher priority fees) then the blocks might be full so IL transactions don't make it in. I agree for now we don't need to worry about addressing this and great to see so much research being done around how ILs could be used for MEV.


### 2025-01-17

**nc1234** 07:41
Why don't we use `beacon_block_root` as opposed to `inclusion_list_committee_root` in `InclusionList` just like `AttestationData` and `SyncCommitteeMessage`? Beacon block root communicates LMD GHOST info which is enough for gossipsub receiver to know whether he and the publisher have the same ILC list

**terencechain** 12:33
Committee matters the most. If a peer sends us an IL for the same slot but a different committee, for example, based on a very old parent root or a deep fork, we don’t want to process or gossip it. Block root is a stricter version of this and isn’t entirely necessary due to the inclusion list satisfactory check. What we care about is the il_committee, and it seems cleaner to explicitly have (a commitment to) that as part of the IL, removing any ambiguity...

**nflaig** 15:30
Based on engine api spec `engine_updatePayloadWithInclusionListV1` returns a `payloadId` does this mean the request updates the id? I would assume the EL just modifies an existing payload so the id should be unchanged

**terencechain** 15:32
I'm happy for changing or not changing.. What do the EL teams prefer here? I think CL teams can adopt to either behavior as long as it's clear

**nflaig** 15:35
I am asking because we cache payload ids by fcu attributes so would be in favor if we keep the same payload id

**terencechain** 15:41
ya same here, in our case we just override the cache which is simple, again I dont feel strongly, will leave the decision to you guys

**jih2nn** 15:41
Current Geth implementation doesn't change the payload ID and returns the same. iirc I made it return the payload ID as it might be changed if the EL takes IL into account when computing the ID.

**nflaig** 15:43
can do the same but requires passing fcu attributes around

**terencechain** 15:44
ack, let's keep the id the same then, so we can just remove the return from that end point

**nflaig** 15:48
at least from current behavior I don't think ELs use txs in block to compute the ID, but if they need a id for book keeping reasons we can reconsider this

**jih2nn** 16:10
Well, the ID would be computed based on the build parameter (at least in geth and reth), and IL could be one of them. So I think the question would be will there be a case that two different payloads are in building process with the same build parameter except but IL.


### 2025-01-19

**terencechain** 04:38
<@845691100072509460> for `NewPayloadV5(params engine.ExecutableData, versionedHashes []common.Hash, beaconRoot *common.Hash, executionRequests []hexutil.Bytes, inclusionList *engine.InclusionListV1) `... can we replace `*engine.InclusionListV1` with `[][]byte`

**terencechain** 04:43
It makes the caller's job easier since I don't have to replace geth mod with your branch to get the type, and that's one of my last blockers for getting a local devnet ready.

**jih2nn** 04:45
Sounds good! Let me change the execution api PR accordingly.

**jih2nn** 04:49
Do you also prefer to change the return of `engine_getInclusionListV1` to `[][]byte`?

**terencechain** 04:50
that sounds good to me

**jih2nn** 05:02
Updated. Removed using structures in other spots as well to avoid dependency.

**terencechain** 05:07
for geth? I'm using: https://github.com/ethereum/go-ethereum/pull/30914

**jih2nn** 05:38
I meant execution api but I also updated and rebased the geth PR.


### 2025-01-20

**terencechain** 06:16
Quick update from Prysm, I've fixed most of the mentioned bugs above and I think I'm about 90% there in terms of full devnet. The last remaining bug for me is related to Fulu block gossip. I'm not able to propagate blocks after the Fulu fork, which is definitely something Prysm-specific.  

<@845691100072509460>  something worth thinking about—when I call `GetInclusionList`, is it possible for your branch to generate some dummy valid transactions for further testing?

**jih2nn** 06:28
We could use `tx_spammer`. I've updated the local devnet repo so now we should be able to see some transactions. Also, I can make a censoring Geth for testing.

**jih2nn** 06:46
I've skimmed the update, great work! I think making it work after Fulu fork would be true gem as it enables IL constraints.

**0xunclebill** 11:49
Are we building IL on top of Fulu at the moment?

**terencechain** 14:41
That's what I'm doing for prysm. Using fulu for focil for Simplicity. Just focil, no peer das.

**terencechain** 14:42
But tx spammer doesn't guarantee txs will be there for get inclusion list right

**jacobkaufmann** 18:30
why not keep it on electra?

**terencechain** 18:37
that's also good, I'm not opinionated, don't have a preference. My only reason is the scope for Electra is already set so it makes sense to start a new fork and prysm has already fulu boilerplate already. It's just focil without peer das. I wouldn't mix peer das in this

**jih2nn** 18:55
Yes, there might be no tx in the mempool. I checked that geth returns IL correctly when there are txs in the mempool using tx spammer.

**jih2nn** 18:56
I think I found a vulnerability in the spec although it won't likely happen in the mainnet. Current `get_inclusion_list_committee` spits out of index error when indices < start. I think we should allow IL committee size be smaller than 16, when there aren't enough validators. Something similar to `get_committee_count_per_slot`.

**terencechain** 19:00
Yes that's a bug and same with payload attestation committee in epbs too, we don't work well with spec as to genesis validator size

**terencechain** 19:01
Flying now but I'll share my kurtosis config. The min size has to be 512. Assuming 32 slots per epoch

**parithosh** 22:49
Potentially helpful for the IL topic in debugging, but we have an open tool wish that's been specced: https://github.com/ethpandaops/tooling-wishlist/blob/master/open-ideas/txpool-viz.md

we don't have the time to build it now, but maybe we do post pectra? or if someone is lurking and wants to build it, we're happy to support you 🙂

**nc1234** 23:09
Think the end result is the same. Focil devnet = Electra stuff + focil = Fulu stuff - peerdas + focil. We just need to agree the name of the hard fork for focil devnet to whether be `fulu` or `electra`

**parithosh** 23:14
reposting argument against pre-choosing fork names from peerdas: https://discord.com/channels/595666850260713488/1252403418941624532/1326511541998194718

fork name you choose then goes into tools and libs and it becomes a bit of a dependency hell. ideally you just call the fork `focil` until it actually gets scheduled. that way there's 0 conflicts and all changes to libraries/clients can get merged into main branches without any risk of conflicts.

**terencechain** 23:29
I definitely agree with this. Speaking only about Prysm, adding a new fork name is a lot of work. I have to add all the state and block objects, as well as the state transition function, just for that fork name. For now, as a single devnet until we need to interop with others, I'm going to piggyback on Fulu for as long as we can until there's actually something scheduled for it

**0xunclebill** 23:58
yeah it’s quite the pain to add forks to lighthouse as well. Our only realistic option at the moment is building on top of either Fulu or Electra. The issue with Fulu for us is that excluding Peerdas might be difficult


### 2025-01-21

**jacobkaufmann** 00:03
yea, but it matters to the extent that other clients that want to join the focil devnet have the fulu stuff available, and whether or not it's trivial to remove/deactivate peerdas from fulu

**terencechain** 02:57
My latest progress: https://x.com/terencechain/status/1881536105016852500
I've added the prysm / geth branches and kurtosis config in the hackmd notes
Everything should be good. The only thing missing is IL txs.. Feel free to play around, lmk if you find anything wrong... cc <@845691100072509460>

**jih2nn** 03:01
Great, I'm outside now but I'll have a look later. Small correction: using tx spammer is enough for filling up IL. I think next step would be testing with censoring client

**terencechain** 03:03
Ok let me try that real quick before sleep

**terencechain** 03:14
Nice. I got transactions in the inclusion list now:
```
[cl-1-prysm-geth] time="2025-01-21 03:13:02" level=info msg="Inclusion list added to cache" committeeRoot=0xb17128c84a55f1d88d15cb3a3c301de10b559ab4ed90348b395fa58da42d4f77 prefix="rpc/validator" signature=0xa144626bd9dfe08eeb60d6235022006a9534301b8f804da8efa0cc0ab97d6286da7ff7bfcf4a92735273016d68c0c1a617a2eafd3c3d3b5fa94569ef3902cf5521b597c533540e068d83453062c77786d327b23628c2d4e7b4b44f689400ceb6 slot=69 txCount=72
```

**jih2nn** 04:22
This is awesome. After creating censoring client, I'll be working on modifying Dora to show IL per slot for easier debugging, and I'll keep this mind!

**potuz** 08:20
We kept our codebase as ePBS until it became 7732 and then used that number for forks. Same as in the CL_spec, should be simple to call this fork by EIP number

**parithosh** 08:26
Yup this would be perfect and work for us too

**jih2nn** 09:27
Found a bug. I'll share it with fixed versions some time later today. We're getting close!

**terencechain** 15:31
Yep agree this is the way to go. Unfortunately FOCIL doesnt make any changes to block and state structure so making a seperate version require more work considering edge cases as such. I'll do it this week

**jih2nn** 17:51
Fixed bugs. The naive version of interop between Prysm and Geth is done. Naive as in all participants are honest. We now use NewPayloadV5 with non-empty ILs. I'll wrap this up and share a write up with code tomorrow.

```[cl-1-prysm-geth] time="2025-01-21 17:49:34" level=info msg="NewPayloadMethodV5 result status:VALID latest_valid_hash:"B\x1d6`\x89f\xfeB\nqT\x1e\xd7\xf0@\x93&\x02\xb4쭅\xc7#в\x1f\xc4\xce\x1c\xc9\xe6"" prefix=execution```

**jacobkaufmann** 20:34
coming back to this, I would urge that we keep FOCIL on top of electra, not part of fulu or some separate activation epoch

**terencechain** 20:42
I don't have a strong preference. Any other client teams want to chime in? I think for mid to long term we want focil epoch and version on its own for cleaness

**nc1234** 20:44
Slight preference for focil or 7805 fork for the ease of testing but Lodestar is flexible on this

**terencechain** 21:38
I think if we want to take this seriously, we should use the FOCIL epoch number and version. If we want something quick and dirty, we can overload the Electra fork, but that won’t get us too far. It’s not clear to me what we’re optimizing here, and we still have some time before making a decision

**jacobkaufmann** 23:35
wdym when you say it won't get us too far?

**terencechain** 23:38
spec tests, tooling geration, if put FOCIL under electra then some of those will fail. It's not a good long term solution


### 2025-01-22

**jih2nn** 09:58
Here is an update of a naive interop! https://x.com/jih2nn/status/1882004899782902145

**jih2nn** 09:59
Also, a PR to Prysm is opened, please take a look when you have some time cc <@363800010518822915> 

https://github.com/prysmaticlabs/prysm/pull/14819

**jih2nn** 09:59
Besides the PR, one thing I want to mention is Prysm's .runLateBlockTasks seems to be flaky even when `seconds_per_slot` is 6 seconds. This makes test iteration longer as Fulu fork turns on from epoch 2, which is equivalent to 6.4 minutes. Any idea on this?

**terencechain** 14:48
Nice fix. I hope you dont mind I just squash the PR into mine

**terencechain** 14:48
<@845691100072509460> could you write down what is tested so far? Example the methods and the cases. i'll think about more cases today

**terencechain** 14:51
In particular do we know if this is true:
- If there's a transaction in the the IL as I retrieve it via GetInclusionList, could the transaction be in the GetPayload or not?

**jih2nn** 15:01
Not at all, having one commit makes git history cleaner.

**jih2nn** 15:03
I think it would be great if we could have a sort of test spec. This is what we lack of at the moment, if I'm not wrong, and it would be great help for other client teams to catch up.

**jih2nn** 16:04
I'm thinking about using assertoor. Once we list up test cases, let me try out assertoor.

**jih2nn** 16:18
I think yes and no. If the IL transaction is propagated to a builder and the builder includes it in the payload, it's yes. No otherwise.

**nflaig** 16:37
<@363800010518822915> from your notes
> Get: Returns all inclusion list transactions for a slot, excluding duplicates.
How do you deduplicate those? transactions are just opaque bytes for us on the CL side. Just byte comparsion?

**terencechain** 17:06
Correct!

**terencechain** 17:07
Oh I was just asking in your geth implemention, do you remove the txs after get payload call? Or do you reuse them for get inclusion lists as well

**terencechain** 21:17
I've written down the meta test cases here: https://hackmd.io/@ttsao/focil-interop-test-cases
Anything missing?


### 2025-01-23

**jih2nn** 02:37
I'm inheriting Geth's original implementation and in Geth, it doesn't remove txs after get payload call.

**terencechain** 02:42
Gotcha. Geth removes txs from its mempool when they are included in a new block received via the network, not after a `getPayload` call. Makes sense for `getInclusionListTxs` to follow

**jih2nn** 03:01
Yes, it runs a loop that updates mempool when head is changed, if my understanding is not wrong.

**jih2nn** 03:19
It looks good! I've left some questions and comment.

**soispoke** 09:31
nice! left some comments as well

**terencechain** 16:30
Thanks all. Addressed the comments
Today/tomorrow I will update prysm focil branch to properly use focil_epoch / focil_version. 
Happy to maintain other branches that overload electra or overload fulu as well. 
But I think for long term success, we want to use focil_epoch / focil_version


### 2025-01-24

**nc1234** 05:28
Do we need a eventstream for IL? I saw terence's note that it's to be discussed. Personally I can't think of a use case for it

**terencechain** 05:51
I think we may need it for builders in the mev-boost pipeline... Otherwise I dont know how builders will be able to get the ILs.. they either can
- Listen to the p2p directly 
- Get it through some beacon api end points. Streaming is one option here for couse 

I dont think you can add ILs to the `GetHeader` call because at that point the block is already made and relayer has it

**nflaig** 15:14
Two questions regarding IL size and number of transactions
- is `MAX_TRANSACTIONS_PER_INCLUSION_LIST` defined anywhere yet or is there a preliminary value we wanna use, we just set this to 1 right now which does not seems right to me
- `MAX_BYTES_PER_INCLUSION_LIST` does this refer to size of transactions (ie. `signed_inclusion_list.message.transactions` ) or `signed_inclusion_list.message` as noted in the spec PR, it makes more sense to me to only apply this to transactions since other fields in container are limited in size already

**jih2nn** 15:27
- `MAX_TRANSACTIONS_PER_INCLUSION_LIST` was considered before we adopted size limit. Currently, it's just a placeholder for the parameter definition in the spec and we don't really use it for other purpose than that.
- `MAX_BYTES_PER_INCLUSION_LIST` refers to size of transactions.

**nflaig** 15:28
Great thanks, we just need to use some limit for the ssz container, could use `MAX_TRANSACTIONS_PER_PAYLOAD` for now if the limit does not matter

**jih2nn** 15:33
Sounds good to me. It seems the legacy keeps confusing the readers. cc <@363800010518822915>

**terencechain** 15:56
I think we should follow `ExecutionPayload`. It should be defined as a ssz list, so the consensus is on the max limit. In Prysm I just followed the samething as `ExecutionPaload`: `List[Transaction, MAX_TRANSACTIONS_PER_PAYLOAD]` and use the same value for `MAX_BYTES_PER_TRANSACTION`
But the actual check is `MAX_BYTES_PER_INCLUSION_LIST` for at the gossip pipeline

**nflaig** 15:58
will follow that approach for now as well 👍


### 2025-01-25

**terencechain** 03:50
Quick update on my end. I have a branch that uses focil epoch and version but blocked on testing with Kurtosis because config does not understand `focil_fork_epoch or eip7805_fork_epoch`. Will work with <@199561711278227457> on this one...
```
Evaluation error: fail: Invalid parameter focil_fork_epoch for network_params. Allowed fields: ...
```


### 2025-01-27

**parithosh** 09:03
Changes have been merged now: https://github.com/ethpandaops/ethereum-package/pull/880 (or will be once CI runs through). 

You can now use it like this:
```
network_params:
  deneb_fork_epoch: 0
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  eip7732_fork_epoch: 3
  eip7805_fork_epoch: 4
```

Note: `electra_fork_epoch` must be > 0, we can't do electra genesis right now. I'll work on adding support to that once pectra is a bit further along. However you can use `minimal` or reduce `seconds_per_slot` if you want faster iteration times.

**jih2nn** 09:21
Great, thanks a lot! Is that order the dependency between them? Does this work?

```
network_params:
  electra_fork_epoch: 1
  eip7805_fork_epoch: 2
```

**parithosh** 09:21
yeah its arbitary 🙂
if you don't specify either, the fork will happen at epoch 999999 or whatever high number is in there

**terencechain** 22:34
I've fixed a few more bugs on prysm's `focil` branch. It know uses formal eip7805 fork epoch. Kurtosis example:
```
network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  eip7805_fork_epoch: 3
```

It also properly updates block with inclusion list:
`[cl-2-prysm-geth] time="2025-01-27 22:31:26" level=info msg="Updated block with inclusion list" headRoot=4eb106947dd7386a2c1631dd007c6dda430fa46d7789f68bf963e878bbfff6cf prefix=blockchain slot=103 txs=36`

And no more annoying `Received nil message on pubsub` error


### 2025-01-28

**sibkatya** 12:24
with these params and new network params including `eip7805_fork_epoch: 3` it worked  fine until  8 epoch. Then I had missed blocks on one of the validators and errors like these:

```
[vc-2-geth-prysm] time="2025-01-28 11:55:58" level=error msg="Failed to request block from beacon node" error="rpc error: code = Internal desc = could not build block in parallel: rpc error: code = Internal desc = Could not get local payload: could not prepare payload: timeout from http.Client" prefix=client pubkey=0x93f99442b2c3 slot=338

[cl-2-prysm-geth] time="2025-01-28 12:03:58" level=error msg="Finished building block" error="rpc error: code = Internal desc = Could not get local payload: could not prepare payload: timeout from http.Client" prefix="rpc/validator" sinceSlotStartTime=8.563282674s slot=378 validator=318
```

I saved log files if needed

**sibkatya** 12:27
Images are built from `prysm/fosil` and  `jihoon/focil`, updated today's morning.

Config file:
```
participants_matrix:
  el:
    - el_type: geth
      el_image: geth-focil:latest
  cl:
    - cl_type: prysm
      cl_image: gcr.io/prysmaticlabs/prysm/beacon-chain:latest
      vc_type: prysm
      vc_image: gcr.io/prysmaticlabs/prysm/validator:latest
      count: 2
      cl_log_level: debug

network_params:
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  eip7805_fork_epoch: 3
  min_validator_withdrawability_delay: 1
  shard_committee_period: 1
  churn_limit_quotient: 16
  preregistered_validator_count: 512
  num_validator_keys_per_node: 256

additional_services:
  - dora
  - tx_spammer
  - prometheus_grafana

dora_params:
  image: ethpandaops/dora:fulu-support
```

**sibkatya** 12:32
[attachment: Screenshot_2025-01-28_at_13.30.00.png]

**nc1234** 14:34
Lodestar's bn pre-computes IL Committee and ILC roots every epoch https://github.com/ChainSafe/lodestar/blob/ec9fecc7b6526994a7327a06ce47f99a9704c8ea/packages/state-transition/src/util/epochShuffling.ts#L150, similar to beacon committee. And it will send these duty info through `getInclusionListCommitteeDuties` endpoint. VC caches them, and the only thing missing for vc to sign an IL is the IL transactions, which will be returned by `produceInclusionList` <@363800010518822915>

**terencechain** 14:38
I think this is good. I dont see anything wrong with it. I was worried about reorging that could change the root but dont really think this is an issue, if there's a reorg large enough, the vc should be calling get duties again and recache the il committee root values...

**nflaig** 14:40
if dependant root of duties changes you have to refetch anyways, added a note in the spec https://github.com/ethereum/beacon-APIs/pull/490/files#diff-ceb4d08d1cb30c34a9a58b27ad023c417ed6eb3c35235c5848c67039e5403fc0R9-R22 but I am guess this is what client already do for attestation duties

**poojaranjan** 14:40
**FOCIL Breakout #3**
https://youtube.com/live/azvPMD2us0Y


### 2025-01-30

**terencechain** 06:45
https://x.com/terencechain/status/1884854969922441443

I've advanced the testing a bit and managed to simulate some blocks under the new payload error for not satisfying the inclusion list. The goal is to see them orphaned. I encountered the following cases:

- I don't see how the block can get orphaned unless either 1) the proposer reorgs the block or 2) we implement a (block, slot) fork choice. Currently, we just have attesters vote on the parent block, but I don't think this is enough. The proposer builds on the head at the start of the slot, and when choosing the head, it will end up selecting the heaviest branch and the tip of the branch, so no reorg will occur here. In my testing, I ended up doing 1).
- If we choose to do 1) or something similar, there's an ugly edge case to consider. The proposer may request a different payload ID to get a payload at the start of the slot, and this payload ID may be different from the one used for the inclusion list. In this case, the EL needs to ensure that inclusion list transactions are assigned to the new payload ID and not forgotten. This may happen in a 0-second slot reorg, which is uncommon but possible.

**nc1234** 21:51
I don’t even think people have been looking into (block, slot) fork choice in the past two years. We probably want to go with proposer reorg. Any reason why proposer is not building his block on get_attester_head() in the current spec?

**terencechain** 21:54
Because `Head` returns the tip of the chain. Even if a parent has a higher weight, its child would be the one returned from the fork choice store. I agree proposer reorg is the way to go, I'll open a PR today

**terencechain** 21:54
Btw... there’s an annoying bug we should be aware of upfront. It appears in both Prysm and Geth. I'll write it down as an example:  

- **Slot n:**  
  - At the 0 mark, block `0xA` arrives and becomes the head.  
  - We call FCU + attribute with `0xA` and catch the payload ID.  
  - A few seconds later, ILs arrive.  
  - We call `UpdateBlockWithInclusionList` with ILs and cache the new payload ID.  

- **Slot n+1:**  
  - The proposer calls `Head`, but the head has changed from `0xA` to `0xB`.  
  - We call FCU + attribute with `0xB` to prepare a last-minute block.  
  - However, this last-minute block does not include any ILs(!).  

I'm not sure what to do here. Either the EL needs to remember the ILs and satisfy the last-minute request, or the CL needs to call `UpdateBlockWithInclusionList` after the last-minute request, meaning it should keep the ILs in the cache. I think having the CL call `UpdateBlockWithInclusionList` makes the most sense here...

**nc1234** 22:04
Right, we just need to give IL-satisfied block a boost like we did on proposer boost?

**terencechain** 22:10
An IL-satisfied block doesn't get extra boosted, but an IL-not-satisfied block shouldn't receive any weight and should be reorg-able by the next slot proposer

**terencechain** 23:03
Here is the PR: https://github.com/terencechain/consensus-specs/pull/8 
Thanks to Francesco for talking me through it


### 2025-01-31

**jih2nn** 05:51
I think caching ILs at least current slot and calling `UpdateBlockWithInclusionList` is okay? Even if we modify FCU attribute, we would still need a way to update a payload in the building process with ILs.


### 2025-02-04

**nc1234** 06:30
<@845691100072509460> I am looking at your geth's commit history https://github.com/jihoonsong/go-ethereum/commits/focil/ are these new commits or just the result of a git rebase? Asking because I am trying to call geth with `engine_updatePayloadWithInclusionListV1` and got a timeout

**jih2nn** 06:34
It's just a rebase. It would give you the same result but you might want to try out this image? This is the latest one that I built yesterday (same commits but the latest rebased one): https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.yaml#L3

**marchhill** 12:55
Made some progress with the Nethermind implementation here: https://github.com/NethermindEth/nethermind/pull/8003
Would be great to test interop with Prysm, you want to discuss this <@363800010518822915> ?

**jih2nn** 14:05
So I guess FOCIL fork is "eip7805", right? Should we need to change beacon API's version from "focil" to "eip7805" then?

https://github.com/ensi321/beacon-APIs/blob/focil/apis/eventstream/index.yaml#L156-L160

**terencechain** 14:06
Amazing, is there a docker image to try? 🙂

**nflaig** 14:16
needs to be changed to align it with config values, I also think it's better to use `eip<number>` instead some name we come up with, we can also look into getting this merged at some point before FOCIL in confirmed for a hard fork, we might wanna use EIP specific tags on the api for that to separate those in the explorer. Right now  we use "Draft" as tag but if there are more apis added for some EIPs (eg. ebps) then we likely wanna separate those

**jih2nn** 14:30
Sounds good! I'm currently implementing beacon API and I'll use "eip7805" instead of "focil". Thanks!

**nflaig** 14:30
I just updated the spec as well

**jih2nn** 14:32
PEEPanEIP-7805 is just started! https://us02web.zoom.us/j/89891041122?pwd=B2AuxDNap8UYRBe03DNkla653a9gMO.1

**jih2nn** 14:38
Just in case anyone interested, here is my PR to `go-eth2-client`: https://github.com/attestantio/go-eth2-client/pull/194

Special thanks to <@586161934425128960> and <@808969530608451584>!

**marchhill** 15:05
published to `nethermindeth/nethermind:nethermind_focil`

**robocopsgonemad** 22:23
i think FOCIL should be CFI'd in Fusaka

**robocopsgonemad** 22:23
https://github.com/ethereum/EIPs/pull/9320

**robocopsgonemad** 22:24
it's a draft. is there any good reason it should wait till glamsterdam?

**nc1234** 23:39
One counter argument would be we want to ship peerdas asap and we kinda get tired of the constant scope creep we’ve experienced in Pectra. iirc the current focil spec is not final and we want to explore different flavours of focil as well

**nc1234** 23:52
But I guess you are only adding it to PFI. We can always have this discussion later on👍


### 2025-02-05

**soispoke** 07:47
nice! I also opened a PR last week: https://github.com/ethereum/EIPs/pull/9292 it's approved and just waiting to be merge (there is an issue with eth-bot that needs to be resolved before PRs can be merge iiuc)

**robocopsgonemad** 12:52
ahhhhhh rookie mistake not to check, will close mine

**nflaig** 13:21
did anyone look into how much FOCIL would change if delayed execution is introduced? it might make sense to include together with this change

**soispoke** 14:50
good q, I was looking into it and there might be some things we need to consider indeed: In FOCIL, attesters sometimes need to fully execute transactions to check why it wasn't included in a proposer's block. The first/naive way to approach this would be to make exceptions: Attesters only do static execution before voting, except if they need to check why an IL transaction is missing from a proposer's payload.

**nc1234** 20:22
Is it just me or is geth returning base64 transactions from `engine_getInclusionListV1`?
I receive 
```
[
  '+G2AhDuqDECCUgiUYXeEPbMTiuaWeaVLlc80XtdZRQ2HDjX6kxoAAICDYDBsoGLOEoQv9nEgLZIS5nzf8HqTMM7mOewjzcx2Tr8gz3FRoCstE7OjsImXM/jYsl51zySmWU5Z3+xWTUU0a4xvtvEI',
  '+G0BhDuqDECCUgiUaHcE2wfpAumos3VAMdFo1G49WG6HDjX6kxoAAICDYDBroPxsa2Pv4k0G1lO1YqpaeG8JQVQm3B5v9FN1PnnIgoMYoC54h50/XhC+Ss6xbNhkrivCKf4iCirkKMpL46kUGs+D',
  '+G0ChDuqDECCUgiUFealouEx3VRn+h/zrNEE9F7llAuHDjX6kxoAAICDYDBroKLi6J6R0BOgq42Rpvpa/EHDYVGkc7zhwdwAM2yyAahzoBIBSReaMuH0pcOzH6Xu7HuwRu9aDBGljqOOD7lLfvaJ',
  '+G0DhDuqDECCUgiUgMTHEllnE5rKqTHumEqdtBAODzuHDjX6kxoAAICDYDBsoExvX+u5Bol5y8DC6dazIPScCv8BSUeFCm+ReoV36TvpoGKxWT+XXVq51X7ZqcmaUgjoH53bhecjzrB99tCTYyzp'
]
```
from geth, where I am expecting hex strings according to engine api spec

**terencechain** 23:07
Quick update from Prysm, I've pushed a commit that implements the following:  
- Respect view deadline  
- Proposer will reorg a block that doesn't satisfy IL  
- Prune ILs from cache that are older than the current slot -2  

I haven't tested Kurtosis yet, so there may be bugs: https://github.com/prysmaticlabs/prysm/pull/14754/commits/80fd041c2b9ceac512386608e0f51a1383bc8137


### 2025-02-06

**nc1234** 00:33
Geth is also throwing `invalid argument 1: illegal base64 data at input byte 0` when I am calling `engine_updatePayloadWithInclusionListV1`  so it looks like Geth is expecting base64 IL

**terencechain** 00:48
interesting, I never paid attention to this, I just use the same data from `engine_getInclusionListV1`, nice catch cc <@845691100072509460>

**jih2nn** 06:58
Isn't that because of JSON-RPC?

**soispoke** 10:18
We just published a post on zkFOCIL with <@862973562243252234>  and <@1196861125267030038> 

https://ethresear.ch/t/zkfocil-inclusion-list-privacy-using-linkable-ring-signatures/21688/1

feedback welcome!


### 2025-02-07

**nc1234** 00:07
Yea I took a look at your implementation and left some comment https://github.com/ethereum/go-ethereum/pull/30914#pullrequestreview-2600276368 . Basically we need IL related endpoints to have IL be type `[]hexutil.Bytes` and not `[][]byte`. Need a way to convert between IL txs hex strings and `[]*types.Transaction`.

**jih2nn** 08:52
Thanks a lot! Let me update it and get back to you. I'm making sure it works as expected and testing is taking some time.

**jih2nn** 09:05
Oh and let me apply it to Prysm, too. It will make our lives easier cc <@363800010518822915>

**marchhill** 09:59
Nethermind / Prsym interop

**jih2nn** 14:12
Fixed the bug and uploaded. Please check it if it has further issue. You can build the image locally or fetch it from DockerHub as `el_image: jihoonsg/geth-focil:4ae0066` Thanks again for pointing it out!

**jih2nn** 14:18
<@363800010518822915>  I opened a PR to communicate IL with EL in hex: https://github.com/prysmaticlabs/prysm/pull/14894

I checked that this makes Prysm work with Geth as intended. However I think this is a stopgap as it needs to do the conversion when it communicates over the P2P as well, if I'm not wrong. That change seems quite invasive so I left it untouched.

**terencechain** 15:13
Looks good to me, I can take care of the p2p part 🙏

**terencechain** 21:37
Oh.. I think p2p is fine. For p2p, we use ssz so we dont need to change anything else 🙂


### 2025-02-08

**jacobkaufmann** 04:43
I also had to add the change to `engine_newPayloadV5` in my local prysm


### 2025-02-09

**nc1234** 00:03
Also got the same error

**jih2nn** 08:48
Sorry about that, I missed that one and opened a PR yesterday: https://github.com/prysmaticlabs/prysm/pull/14900 cc <@363800010518822915>

**terencechain** 20:38
Merged. I also rebased everything again but nothing really changed except for the commit history


### 2025-02-10

**soispoke** 09:17
Wrote a small note on FOCIL and Delayed execution potential incompatibilities: https://hackmd.io/@oK3in1lRQ7-pt7b3j8nQxg/BkZCQrPYyl/edit

**g11tech** 10:49
very correctly observed the issue with upfront payments from coinbase. I think as you noted we should just shift to an upfront deffered deductions from tx sender (on deferred start of block execution) and validity checks only ensuring that the tx sender has balance to cover all the tx fees of the sender

**terencechain** 17:12
I also wrote a small note on FOCIL with Epbs(EIP-7732) to compare with this trade offs: https://hackmd.io/@ttsao/focil-delayed-exec-under-epbs
The pipelining benefits exists without additional changes, the only tradeoff is IL committee get lesser time


### 2025-02-11

**nc1234** 01:35
<@199561711278227457> Is there any plan to add eip7805 to dora? eip7805 blocks are not showing up on Dora because it doesn't recognize eip7805 version in `Eth-Consensus-Version` returned by `getBlock` beacon api. Currently I force Lodestar to return Electra version in order for it to show up on Dora. Not sure how prysm get around this

**terencechain** 01:40
We may have overloaded fulu for it to showed up or there's a Dora image somewhere I forgot

**parithosh** 05:53
cc <@845691100072509460> , i think he was looking into ILs and dora?

**jih2nn** 06:12
Oh I'm on a different tasks at the moment. I was implementing beacon API to Prysm and am planning to move to Dora afterward. It would took quite some time for me to get back to it so if it's urgent please feel free to go for it. I've added go-eth2-client type so it should be straightforward.

**jih2nn** 06:13
Wait, is it blocks not ILs? Looks like it's related to supporting `eip7805` fork?

**jungerian** 10:11
Delayed execution and delayed state_root are almost the same?

**soispoke** 10:16
Delayed execution is more general (i.e., it delays more than just state root validation: receipts and logs as well)

Links: 
- Delayed execution: https://ethresear.ch/t/delayed-execution-and-skipped-transactions/21677
- Delayed state root: https://eips.ethereum.org/EIPS/eip-7862

**soispoke** 10:18
FOCIL breakout session is today at 2pm UTC, we will discuss:
- Research updates (zkFOCIL, FOCIL <> Delayed Execution and ePBS)
- Progress tracker for FOCIL implementation milestones 👀
- Implementation updates

+ any other thing, feel free to add to the agenda: https://github.com/ethereum/pm/issues/1291

**sibkatya** 14:05
Today FOCIL is overlapping with PeerDAS 🥲

**nflaig** 14:30
<@808969530608451584> fyi we use `eip7805` here https://github.com/ethereum/beacon-APIs/pull/490/files#diff-3cc6eaa800c1a4bd6adcd78f1722b466f7a24048a66e320c8f92872fbcd9eefbR160 right now

**poojaranjan** 14:41
**FOCIL Breakout 4**
https://www.youtube.com/live/2MkoP6BDNro

**shreyaslondhe** 14:42
Where can I subscribe to the Ethereum calendar?

**poojaranjan** 15:03
https://calendar.google.com/calendar/u/0?cid=Y191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bncm91cC5jYWxlbmRhci5nb29nbGUuY29t

**pk910** 15:51
are there already some early focil ready client images that I can use to test dora? 🙂

**terencechain** 15:55
I wouldn't say ready, but you can try these: https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.yaml#L4-L7

**pk910** 21:08
I've started a `eip7805-support` branch for dora. Docker image is `ethpandaops/dora:eip7805-support`.
The kurtosis package automatically selects that image if nothing is specified via the config and eip7805 is scheduled for activation. 
So make sure to not override it with the master or any other image in the config 😉


### 2025-02-12

**bridge-bot** 08:23
<fradamt> For FOCIL compatibility with delayed execution, the same trick used here for compatibility with epbs can apply: https://hackmd.io/UX7Vhsv8RTy8I49Uxez3Ng

**bridge-bot** 08:25
<fradamt> Basically a block contains a bitfield over the IL committee, 1 if it commits to satisfying an IL tx from that IL proposer and 0 if not. Attesters vote based on the bitfield only (is the bitfield a superset of what I have seen by the deadline?), without execution. In the next slot, only the bitfield ILs are enforced, i.e. everyone checks satisfaction of ILs that have a 1

The first step ensures that the block commits to satisfying a sufficiently inclusive set of ILs, and the second step ensures that it actually satisfied whatever it committed to satisfying

**bridge-bot** 09:13
<soispoke> What happens when a proposer doesn't commit to an IL because it realizes one of the transactions is invalid (bitfield = 0) when build its payload, but attesters definitely see that IL on time? Since they don't execute transactions they will not vote for the proposer's block. The block won't become canonical, but it's "unfair" because the proposer couldn't include all transactions from that IL (one of them was invalid)

**bridge-bot** 09:13
<soispoke> What happens when a proposer doesn't commit to an IL because it realizes one of the transactions is invalid (bitfield = 0) when build its payload, but attesters definitely see that IL on time? Since they don't execute transactions they will not vote for the proposer's block. The block won't become canonical, but it's "unfair" because the proposer couldn't include all transactions from that IL (one of them was invalid) (re @fradamt: Basically a block contains a bitfield over the IL committee, 1 if it commits to satisfying an IL tx from that IL proposer and 0 if not. Attesters vote based on the bitfield only (is the bitfield a superset of what I have seen by the deadline?), without execution. In the next slot, only the bitfield ILs are enforced, i.e. everyone checks satisfaction of ILs that have a 1

The first step ensures that the block commits to satisfying a sufficiently inclusive set of ILs, and the second step ensures that it actually satisfied whatever it committed to satisfying)

**bridge-bot** 09:19
<fradamt> the proposer would commit to that IL (bitfield = 1). Committing doesn't mean satisfying, it means that you're taking it into account. If it's not satisfiable, it will be clear to everyone

**bridge-bot** 09:25
<soispoke> Ok so the proposer see an IL, it commits to it regardless of whether IL transactions are valid or not and sets its bitfield to 1. Attesters see it as well, and they vote for the block. What happens during the second step when an IL transaction is invalid (thus making the IL unsatisfiable?) Is the transaction skipped? Is the block reorged?

**bridge-bot** 09:34
<fradamt> In the next slot, the proposer executes the previous block (assuming that it got enough votes. If it had a non-inclusive-enough bitfield, it wouldn't get voted and would be reorged, similarly to how FOCIL is supposed to work today), and for each 1 in the bitfield they get the corresponding IL (if there's 0 or > 1 ILs from that committee member, they treat it as a 0, i.e., ignore), check if it is satisfied (same meaning as in FOCIL: all txs are included or not includable), and build on the parent if not. In other words, you build on the parent if either the block didn't get a majority (possibly because the bitfield was not inclusive enough) or if the bitfield isn't satisfied. If the proposer builds on the block, attesters do the same thing to decide how to vote: they check ILs corresponding to the bitfield, and vote for the parent if they have not all been satisfied

**bridge-bot** 09:35
<fradamt> Basically both slots have attester enforcement, but in the first slot what is enforced is the bitfield being inclusive enough, and in the second slot what is being enforced is satisfaction of (the ILs corresponding to) the bitfield

**bridge-bot** 10:13
<soispoke> ah I see, nice!

**bridge-bot** 10:16
<soispoke> But now I'm wondering if malicious IL committee members can “force” builders to build on parent blocks by including invalid transaction in their ILs?

**bridge-bot** 10:55
<fradamt> If an IL contains an invalid tx, the bit is going to set to 1 but that tx won't be enforced in the next slot. It doesn't force building on the parent.

**bridge-bot** 11:08
<soispoke> Ah ok yeah when you said _"you build on the parent if either the block didn't get a majority (possibly because the bitfield was not inclusive enough) or if the bitfield isn't satisfied"_, it specifically means the bitfield was set to 1 but one (or more) IL transaction was not actually included in the payload, not that the IL contained an invalid txn. In the latter case the txn is just not enforced. 

Makes sense! (re @fradamt: If an IL contains an invalid tx, the bit is going to set to 1 but that tx won't be enforced in the next slot. It doesn't force building on the parent.)

**potuz** 13:19
```
[2025-02-12 13:19:11]  ERROR sync: Received nil message on pubsub topic=/eth2/e6d639a2/execution_payload_header/ssz_snappy
````


### 2025-02-17

**nc1234** 15:27
<@363800010518822915> <@845691100072509460> Is there anyway for Prysm to go to eip7805 from electra and skip fulu? I tried 
```
  electra_fork_epoch: 1
  eip7805_fork_epoch: 2
```
and prysm stalls when transitioning from deneb to electra

**nc1234** 15:27
Logs:
```
time="2025-02-17 14:51:04" level=info msg="Upgraded state to" prefix=state version=electra
time="2025-02-17 14:51:04" level=info msg="Forkchoice updated with payload attributes for proposal" blockRoot=0xfd7e159ade2e headSlot=31 payloadID=0x034003a357a0 prefix=blockchain
time="2025-02-17 14:51:09" level=info msg="Converting Phase0 slashings to Electra slashings" prefix="pool/slashings"
time="2025-02-17 14:51:10" level=error msg="could not process new slot" error="0x0000000000000000000000000000000000000000000000000000000000000000: unknown finalized root" prefix=blockchain
time="2025-02-17 14:51:14" level=error msg="Beacon node is not respecting the follow distance. EL client is syncing." lastBlockNumber=31 prefix=execution
time="2025-02-17 14:51:18" level=info msg="Forkchoice updated with payload attributes for proposal" blockRoot=0xfd7e159ade2e headSlot=31 payloadID=0x03513195dc85 prefix=blockchain
time="2025-02-17 14:51:20" level=error msg="Beacon node is not respecting the follow distance. EL client is syncing." lastBlockNumber=31 prefix=execution
time="2025-02-17 14:51:22" level=info msg="Upgraded state to" prefix=state version=electra
time="2025-02-17 14:51:26" level=error msg="Beacon node is not respecting the follow distance. EL client is syncing." lastBlockNumber=31 prefix=execution
```

**nc1234** 15:29
```
electra_fork_epoch: 1
fulu_fork_epoch: 2
eip7805_fork_epoch: 3
```
works fine, just want to see if it can skip an epoch to facilitate testing

**terencechain** 15:30
Yes we could. That's a good feedback and we already do this for eip7732 (thanks to <@755590043632140352> ) I can cherry pick his fixes to our focil branch. Unless it's already merged to develop


### 2025-02-18

**nc1234** 08:46
<@363800010518822915> I think Prysm is not updating `state.fork.epoch` correctly on `eip7805` fork activation. I am running 
```
electra_fork_epoch: 1
fulu_fork_epoch: 2
eip7805_fork_epoch: 3
```
So by slot 96, the beacon state should have `state.fork.epoch = 3` to indicate the first epoch of the latest hard fork. But I checked the state and it is still showing `2`:

```
genesis_time: '1739866001'
genesis_validators_root: '0x92d4b4030504d606f5151abcef1deca16d90d5a4d9249e2f3e70f5020e6cb526'
slot: '96'
fork:
  previous_version: '0x60000038'
  current_version: '0x70000038'
  epoch: '2'
...
```

**nc1234** 08:57
Also I believe the previous and current version is wrong. According to kurtosis constants https://github.com/ethpandaops/ethereum-package/blob/03bb449cfd327e55188fb1ff4407c4b75606b911/src/package_io/constants.star#L122 , previous_version should show `0x70000038` and current_version should show `0x90000038`

**nflaig** 10:04
does it make sense to test focil on top of fulu right now? we might not wanna do that yet until peerdas is more stable

**marchhill** 11:17
Hey I have a minor spec question about FOCIL, for this endpoint `engine_getInclusionList` maybe we should change the name to `engine_getInclusionListV1`? This is generally what we do for other enginerpc endpoints

**nc1234** 12:53
Where did you see without v1? The spec here has v1 https://github.com/ethereum/execution-apis/pull/609

**marchhill** 13:02
In the EIP itself it doesn't have the V1. I wasn't actually aware of this PR, maybe this could also be linked to in the EIP. Does this spec supersede the original one, so` engine_forkchoiceUpdated` change is replaced with `engine_updatePayloadWithInclusionListV1`? If so why this change? CC <@845691100072509460>

**terencechain** 14:21
Thanks for the report, I'll debug this today

**jih2nn** 15:26
By the time we have inclusion lists, a payload is already in the building process. So we need to update a payload in the building process. But in Geth, a subsequent `engine_forkchoiceUpdated` call just early returns. I haven't checked all other EL clients but this might be the same. Furthermore, changing forkchoice_updated API seems more invasive than adding a new engine API. I wasn't sure about consensus on overloading FCU attribute either.

Adding new engine API was simpler and it works. It's an open decision so we can change to use `engine_forkchoiceUpdated` later, if it turns out to be better.

**marchhill** 16:33
Ok I will look into this, seems like it will require significant changes. Would be good to merge this into the EIP so others don't miss this change, and to generally iron out this part of the spec


### 2025-02-19

**marchhill** 11:23
I've made a PR to the EIP to expand on the EL implementation and added the engine API changes. Please could you review and check if I'm missing anything <@845691100072509460> and others? https://github.com/ethereum/EIPs/pull/9381

**jih2nn** 17:14
Thanks for the work! I've left some comments. Please check it when you have some time.


### 2025-02-20

**marchhill** 10:54
Responded to your comments. Just want to verify that this statement is correct? "The IL is always encoded as an array of RLP encoded transactions in hex form."

**marchhill** 11:17
Also is there any reason to introduce a new payload status `INVALID_INCLUSION_LIST` rather than just returning `INVALID` and an error message? There are lots of other reasons why the payload could be invalid that don't have their own unique status

**terencechain** 14:55
New error code so CL can distinguish a specific error where the payload does not satisfy the inclusion list and attempt to reorg the block

**jih2nn** 15:32
Yes that's true but I also feel like that's unnecessary to add. That holds when IL is an array of transactions but might not be the case when we modify IL in the future. We currently don't have any plan to modify it but I want to point out that the statement doesn't seem forward compatible.

I think introducing changes to engine API in the EIP and covering details including IL encoding elsewhere such as execution-apis is better abstraction.

**marchhill** 15:35
Ok makes sense, I’m curious though wouldn’t we do this in any case where the payload was invalid?

**terencechain** 15:39
if the payload was invalid then the block is invalid, in this case for IL, we dont want to make the block as invalid

**marchhill** 15:40
ah gotcha

**marchhill** 16:54
I have some thoughts on the IL building rules which I shared in the ethmagicians thread. What do you think <@845691100072509460>? https://ethereum-magicians.org/t/eip-7805-committee-based-fork-choice-enforced-inclusion-lists-focil/21578/6?u=marchhill

**terencechain** 17:28
https://hackmd.io/@ttsao/il-tx-scoring I didnt spent too much time on this but wrote down a few thoughts as well

**marchhill** 17:36
Interesting idea, imo adding some randomness is important though, even if we have some diversity between clients scoring function. I’m proposing to optimise for minimal overlap between ILs

**soispoke** 17:42
one aspect that was quite important is to include the time spent in the mempool criteria (or randomness, this works too) so a proposer can't stuff the ILs with high priority fee txns (if everyone just uses the descending order of priority fee) 

why do you think minimal overlap between ILs is a good thing to optimize for?

**marchhill** 18:06
If we have complete overlap we only have 8kb of transactions that can fit in the IL. Even if there is space in the block the builder can censor any remaining txs in the pool. With no overlap that goes up to 128kb

**bridge-bot** 18:37
<soispoke> Yes but I think we do want « some » overlap as well imo so the one out of N property holds

**marchhill** 18:44
what exactly is the one out of N property? In the thread I suggest dividing up txs from the pool between committee members, but having some random jitter. This means you can’t reliably know which committee member will include each tx, there will be some small overlap


### 2025-02-21

**marchhill** 10:54
so am I right in saying that if the IL is not satisfied the block should still be treated as valid but this INVALID_INCLUSION_LIST should be returned? this contradicts what the EIP currently says

**soispoke** 11:43
One-out-of-N majority assumption, which means as long as 1 IL committee member is honestly building its IL (including all txns including censored ones) the mechanism works as expected. If we have no or little overlap between ILs this doesn’t hold anymore.

**marchhill** 13:57
I think this property needs an important qualification; as long as one proposer is honest then we can get a tx included through the IL *if there is space in the IL*. In situations where there are many more pending transactions than space in the IL this doesn't hold. If all ILs are built with the same deterministic rules then the de facto amount of space is 8kb, not a lot when we think about an L1 with much higher gas limit and being able to handle mass exits while maintaining censorship resistance for example.

**marchhill** 13:57
By having *mostly* disjoint ILs we potentially 16x the bandwidth for transactions being included through the IL. What I’m proposing is to split txs in the pool into 16 buckets, and assign one to each committee member. Each time the member selects a tx they pick from their own bucket with high probability, but with some low probability they pick from another bucket. In this way I think the 1 of N property is actually strengthened, even if we land in a bucket with a censoring committee member there is still a good chance we can be included by an honest one, but now there is much more space. This way we fully realise the benefit of having 16 committee members.

**soispoke** 14:06
Yeah to be clear I’m not arguing the approach you’re suggesting is a bad one, but then it does ignore important dimensions like priority fees or time spent in the mempool which also make sense to take into consideration imo when including some txns over others. That’s why I’m advocating for a diversity of rules

**marchhill** 14:09
My suggestion would be to have this as the recommended approach with some room to tweak, for example a random shuffle which weights some txs slightly higher. My concern is that by leaving it unspecified we will end up with different clients having similar scoring rules and largely overlapping ILs

**marchhill** 14:10
Also even if we do have a diversity of rules I think some nondeterminism is important. Otherwise we could end up with a committee that happens to all be running the same EL with exactly the same scoring function

**soispoke** 14:12
I think I’d rather have a client prioritise “not overlapping”, another one time spent in the mempool, another one priority fees, etc… 

The only pushback against optimizing for non-overlapping ILs is just that it ignores other important dimensions.

**soispoke** 14:12
that's a good point, I agree some amount of nondeterminism would be great

**marchhill** 14:17
I think optimising for non-overlapping ILs would work better if all committee members follow largely the same base algorithm I described, and I think this is the most important thing to optimise for. I agree these other things are important but I think we could still have diversity and consider these factors by allowing little tweaks to this base algorithm


### 2025-02-22

**marchhill** 10:49
<@363800010518822915> <@845691100072509460> just want to bump this question, if the IL is not satisfied is the payload invalid, or it's valid but we return a special status to the CL so it will be reorged? This makes a difference because if it's invalid it would be deleted

**terencechain** 14:36
We will reorg it

**marchhill** 15:29
cool, I've updated my PR to the EIP to reflect this

**marchhill** 15:30
Also wrote up the IL building algorithm changes: https://github.com/ethereum/EIPs/pull/9396

**terencechain** 15:32
I don't think we should specify the IL building algo in the eip, rather let it be a client implemention detail. Somewhat vague, different client implemention be different is a feature not a bug

**potuz** 21:14
Wait I'm not following here, is the argument that if a Payload doesn't satisfy the IL it will be included but attesters will signal this, and then the next proposer gets to reorg the block? What happens if the next proposer decides to build on top of this block?

**potuz** 21:18
I agree on not specifying it, however, it would be nice to have a list of abstract properties that the algorithm should satisfy. For example, a wanted property would be that an attacker willing to food the pool with high paying tx can not eclipse a censored one. Thus algorithms only based on prio fee won't work

**terencechain** 21:28
Then the block stays canonical. I dont see how we can reorg it w/o having (block, slot) based fork choice

**terencechain** 21:29
Right. In our original post, we outlined a few qualities, it may be worth it to specify these in the eip as recommendations on what to look at...
- Priority fee  
- How long a transaction has been in the mempool  
- How many times the transaction has been reorged out of the chain  
- Size of the transaction

**potuz** 21:44
Cc <@520034910149410861> is this the case? So if I propose N blocks in a row I get to miss only the last one? And censor in all of them? That is I can censor in the first N-1 and then the last one will be reorged? If this is the case then I believe this changes substantially the assumptions of those that are analyzing formally the cost of censoring in Ethereum. Cc <@568176519252279324>

**terencechain** 21:50
Yes, currently CR is only limited to one slot. This was briefly discussed here with Sproul: https://discord.com/channels/595666850260713488/1210529202458071050/1328662155184050270
If we want to fix this, I think we have to move to (block, slot)

**potuz** 23:00
I'm not claiming it's a blocker just that if the scheme I mentioned above is correct then this I believe breaks a bunch of assumptions on the formal study of cost of censorship. There are alternatives ways of dealing with it like not importing the block at all if it doesn't satisfy the IL but I understand the complication here is worse. I would like to mention though that in conjunction with 7732 that may become feasible since the block commits to the IL and the Payload becomes rather invalid if it doesn't satisfy it


### 2025-02-23

**0xunclebill** 00:24
wanted to share that the Lighthouse implementation has moved to this branch: https://github.com/eserilev/lighthouse/tree/electra-focil

I think its in a decent spot to begin interoping with other CL clients. However, I am seeing some weird issues interoping with prysm and separately with lodestar

Are prysm and lodestar able to interop with each other at the moment? It seems like they aren't, but maybe I'm using the wrong docker images

**nc1234** 19:40
No I can’t due to disagreement on the hard fork. See https://discord.com/channels/595666850260713488/1210529202458071050/1341330053367201812 this will cause state root mismatch and also invalid signature because wrong fork domain is used

**nc1234** 19:40
Waiting for this issue to be resolved


### 2025-02-24

**marchhill** 11:21
My argument is to leave it partially specified so clients can make tweaks; the worst case if we don't specify is everyone has similar rules such as ordering by priority fee. I think the throughput of how many txs can be included through the IL is important, and the algorithm I'm proposing improves this a lot. Would be good to discuss this tomo on the breakout cc <@363800010518822915> <@725415098331430932>

**marchhill** 11:25
maybe we should consider adding ePBS as a requirement for this EIP and try to get them included together? It seems that having (block, slot) voting and actually invalidating the payload gives much stronger guarantees

**soispoke** 11:30
unfortunately I'll have to miss tomorrow's breakout session because I'm traveling, but my current thoughts are:
- I think mentioning the different properties you can optimize for in the EIP makes sense and is important (especially just making sure everyone just doesn't order by prio fees)
- I don't think we need to go as far as actually proposing an algorithm that optimizes for one property over the others

**soispoke** 11:31
we've discussed this extensively in the past, FOCIL and ePBS are two different EIPs that serve different goals, and should be considered independently

**soispoke** 11:34
also I think block slot voting is independent of ePBS

**marchhill** 12:15
There are a few of reasons I think it makes sense to propose this algorithm explicitly:
- Throughput is more important imo than the other factors (~8kb seems way too low). Priority fees don't seem super important from IL builder perspective, high priority fee transactions are less likely to be censored anyway. Time spent pending in the mempool would be much less relevant if we had much higher throughput and less txs waiting in the mempool for a long time. As I said these can still be factored in though tweaks by clients anyway
- The proposal divides up transactions into 16 buckets for each committee member. This assumes some coordination between the members (i.e. running the same base algorithm). If only one client implements this it doesn't really work
- It needs an engine api change to pass the committee member id to getInclusionList, this is used to assign buckets to members

If we leave fully unspecified generally we have to assume the worst and can't give any guarantees, for example that a single high priority fee transaction couldn't censor everything

**soispoke** 12:44
- Priority fees could for example be used as a way to increase the cost of censorship for a proposer that has a full block and exclude some but not all IL txns
- Sorting by byte size + time spent in the mempool actually prevents mempool/IL stuffing in itself (see https://meet-focil.vercel.app/il-flooding-in-focil/)
- I just don't think we need the extra coordination is what I'm saying, this is precisely what shouldn't be rushed or included imo (assigning buckets to members). There is an obvious, inherent tradeoff there and having no (or very few) overlap we also loose the 1 out of n honesty assumption as I already mentioned. Throughput is not more important than this property.

**marchhill** 14:35
- I don't fully understand, if the block is full the IL doesn't really matter right?
- I'll give a read, I'm not really talking about stuffing with invalid transactions though. I'm saying if the de facto size of the IL is ~8kb then we can send a single (valid) 8kb transaction and take up the whole list. The rest can be censored
- This is why it's important that the buckets are probabilistic. With probabilty `p` a commitee member will chose from a different bucket, we can `p` arbitrarily high. This still satisfies the 1 of n property as if there is 1 honest member there is a chance they could include any tx from the pool. The tradeoff here is between having 16x redundancy for the top few highest scoring transactions or having slightly less redundancy for these txs and much higher overall throughput. For me it makes sense to go somewhere in between, and `p` can be set accordingly

**marchhill** 14:39
I think there are two different ways you can look at the purpose of the IL:
1. only a few transactions are likely to ever be censored. The IL should provide maximum redundancy for a very small amount of txs that are clearly being censored so score highly
2. the IL should be as big as possible, so most of the block is built from the IL. This can handle larger numbers of transactions being censored. It can also reduce latency of inclusion as txs are immediately included in the IL instead of waiting for it to be clear that they are being censored.
I think by tweaking the base algorithm we can get the best of both worlds. By default we aim for a large IL, but if there are a few transactions that are clearly being censored for many slots then a client could override the base algorithm and include these, or at least weight them higher. Of course it is less likely that they would be censored for long if a large number of txs are always in the IL

**soispoke** 14:39
- I was talking about "not entirely full blocks", that can only include some IL txns
- "then we can send a single (valid) 8kb transaction and take up the whole list"  => this is stuffing the IL isn't it?
- we could achieve p without explicitly specifying the algorithm

**soispoke** 14:41
the idea is that "tweaking the algorithm so we can get the best of both worlds" is subjective, this is why I think clients should be able to make rules based on what they prioritize the most

**marchhill** 14:43
If we don't specify then I think we should assume that we will have very high overlap in ILs, and a de facto capacity of around 8kb, maybe slightly higher. As I said before I don't think optimising for throughput will work very well if only one client implemented for example, it requires some coordination and a small spec change

**soispoke** 14:45
we agree about the basic properties, what I'm saying is that there is no need to have a common algorithm everyone uses, if you end up "tweaking the algorithm to get to a given trade off point you're comfortable with". If you literally need to override the base algorithm to include transactions that have spent a long time pending in the mempool it's not really a base algorithm anymore anyways

**soispoke** 14:47
that's not really true, if a good portion of clients considers it's important to optimize for throughput (which might very well be the case) then we won't

**soispoke** 14:47
they might come up with other implementations allowing to reach trade off points you (we) haven't thought of yet

**marchhill** 14:48
I would say it's not even really an algorithm, more of a rough consensus to roughly divide up responsibility for including different transactions, and an agreement on having some randomness. It leaves the rest up to implementers

**soispoke** 14:48
imposing an algorithm is very opinionated, and assumes we all figured it out when I don't think it's the case

**soispoke** 14:49
yeah then we agree on specifying important properties clients need to pay attention to without specifying a base algorithm everyone should use

**soispoke** 14:49
including throughput

**marchhill** 14:50
well yeah but optimising for throughput isn't really about having a good algorithm that we haven't come up with yet. It inherently requires this coordination of who will (approximately) include what that you need to agree on beforehand

**marchhill** 14:55
the only thing being 'imposed' is that if you are committee member `a` then you are slightly more likely to include transactions beginning with `a` than other members. there's no algorithm you can come up with that can really do this, it's just something that clients have to use the same rule on for it to work

**marchhill** 15:05
calling it an algorithm maybe wasn’t completely accurate but what I’m proposing is: implementations *should not* be fully deterministic. they *may* chose to slightly bias towards certain transactions based on their id. I think this is all that should be specified

**soispoke** 15:07
Ok then we could frame the discussion this way:
- Would the diversity of client rules be enough to ensure ILs don’t always overlap with each other? 
- If not,  do we need to add an explicit “coordination across client” feature in FOCIL spec so transaction selection is not fully deterministic? 
- If we do, what’s the best way to do it?

**soispoke** 15:08
yeah I like this way of framing it more too

**soispoke** 15:09
the only thing I'd want is for this to be an open discussion (unfortunately I really can't make it tomorrow) so we can get others' opinions on this

**marchhill** 15:09
My suggestion is just passing this id in to the getInclusionList endpoint

**marchhill** 15:11
How they want to randomise exactly is another thing that can be left unspecified, I just think purely deterministic is likely to lead to large overlap

**soispoke** 15:30
wouldn't it be possible to use something that's already broadcast (rather than introducing an index?)

**terencechain** 15:45
The latest prysm focil commit should fix this. I pushed a new commit this morning

**jih2nn** 16:07
I've updated the docker images for convenience.

```
cl_type: prysm
cl_image: jihoonsg/prysm-beacon-chain-focil:efa8cca
vc_type: prysm
vc_image: jihoonsg/prysm-validator-focil:efa8cca
```

**marchhill** 16:21
the index can be derived from the validator index. so the lowest validator index maps to `0`, the highest to `f`

**jih2nn** 16:34
FYI, also rebased Geth on top of the latest master branch and updated Geth image. You can access it as follow:

```
el_type: geth
el_image: jihoonsg/geth-focil:d5c724b
```

**nc1234** 23:43
I ran prysm-only testnet with `jihoonsg/geth-focil:d5c724b`
```
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  eip7805_fork_epoch: 3
```
and it got stuck when transitioning from electra to fulu

**nc1234** 23:43
Geth log:
```
ERROR[02-24|23:34:27.145] Nil finalized block cannot evict old blobs
INFO [02-24|23:34:31.468] Looking for peers                        peercount=1 tried=0 static=0
WARN [02-24|23:34:35.011] Served engine_forkchoiceUpdatedV3        conn=172.16.28.14:41910 reqid=414 duration="122.75µs" err="Unsupported fork" errdata="{\"err\":\"forkchoiceUpdatedV3 must only be called for cancun payloads\"}"
WARN [02-24|23:34:39.118] Served engine_forkchoiceUpdatedV3        conn=172.16.28.14:41910 reqid=416 duration="41.875µs" err="Unsupported fork" errdata="{\"err\":\"forkchoiceUpdatedV3 must only be called for cancun payloads\"}"
INFO [02-24|23:34:41.489] Looking for peers                        peercount=1 tried=0 static=0
INFO [02-24|23:34:51.507] Looking for peers                        peercount=1 tried=0 static=0
WARN [02-24|23:34:53.004] Served engine_forkchoiceUpdatedV3        conn=172.16.28.14:41910 reqid=419 duration="171.792µs" err="Unsupported fork" errdata="{\"err\":\"forkchoiceUpdatedV3 must only be called for cancun payloads\"}"
```

**nc1234** 23:47
<@845691100072509460>


### 2025-02-25

**nc1234** 00:17
Probably need to update this [line](https://github.com/jihoonsong/go-ethereum/blob/fbe00050707590f0fc4485c131a59af83f50342c/eth/catalyst/api.go#L242)  to not throw error for `forks.Osaka`

**jih2nn** 07:09
Thanks for the report! I've fixed it and checked Prysm-Geth works after the epoch 3 transition. I've changed NewPayloadV4 and ForkchoiceUpdatedV3 can be called in Osaka.

Please use this one for the EL image: `jihoonsg/geth-focil:cb1773c`

**jih2nn** 14:02
FOCIL breakout #5 is happening! Please join us at: https://us02web.zoom.us/j/84332720478?pwd=xtSJe8qQACMD8m8UaPWNahzM8gmaKx.1

**poojaranjan** 15:40
**FOCIL Break Out Room 5**
https://www.youtube.com/watch?v=UW9vA3FIYn8


### 2025-02-26

**jih2nn** 07:30
Meeting notes: https://github.com/ethereum/pm/issues/1325#issuecomment-2682951292


### 2025-03-08

**nc1234** 03:04
Not sure if this is focil related, but I notice when running Prysm with `--interop-write-ssz-state-transitions`, the beacon state it dumps have 0 bytes for `state.latest_block_header.state_root = '0x0000000000000000000000000000000000000000000000000000000000000000'`. This happens to every states in every hard fork (deneb, electra, fulu, eip7805). Attached a ssz file it dumped
[attachment: beacon_state_5.ssz]

**terencechain** 04:19
That depends if you are saving the state before or after process header

**nc1234** 09:08
Ah I see I’ll take another look thanks


### 2025-03-11

**nc1234** 07:34
I am feeling unwell and will miss this week's breakout. No update from Lodestar, can confirm this issue still exists and am waiting for it to be resolved https://discord.com/channels/595666850260713488/1210529202458071050/1341330053367201812 . 
Can still see this error on eip7805 activation
```
time="2025-02-17 14:51:10" level=error msg="could not process new slot" error="0x0000000000000000000000000000000000000000000000000000000000000000: unknown finalized root" prefix=blockchain
```

**sibkatya** 11:54
<@845691100072509460> I pulled successfully `jihoonsg/prysm-beacon-chain-focil:efa8cca`, but pulling `jihoonsg/prysm-validator-focil:efa8cca` returns an error:
```
fatal: not a git repository (or any of the parent directories): .git
```
Is everything alright with it?

**jih2nn** 12:13
The error message indicates it's related to git issue. It doesn't seem about Docker registry.

**jih2nn** 12:17
I've opened a PR that modifies Prysm to emit IL events [1] and Dora to display ILs per slot [2]. Please review it when you have some time <@363800010518822915> <@808969530608451584> 
[1] https://github.com/prysmaticlabs/prysm/pull/15033
[2] https://github.com/ethpandaops/dora/pull/272

You can try this out with this Kurtosis config: https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.yaml

**sibkatya** 12:21
for this config I have an error:
```
Caused by: Failed fetching the required image 'jihoonsg/dora-focil:34db1a4'.
        Caused by: An error occurred pulling image 'jihoonsg/dora-focil:34db1a4'
```

**sibkatya** 12:23
Is it a specific Dora config? I can try deefault latest Dora

**jih2nn** 12:24
It's here: https://hub.docker.com/repository/docker/jihoonsg/dora-focil/tags

**jih2nn** 12:24
What command are you trying to execute?

**sibkatya** 12:25
I am running Kurtosis with the config you shared. And this dora image in this config. Does it work for you?

**jih2nn** 12:30
It does. I just checked that the Dora image is public.

**jih2nn** 12:33
Does it work without Dora config?

**sibkatya** 12:43
Yep, it works. But I have another issue. Prysm service has stopped.

**jih2nn** 12:50
You can just restart it. Prysm seems sometimes fail to crank up suffering from some timing issue.

**sibkatya** 13:56
For my setup prysm crashes when I use `seconds_per_slot: 6`. The same with PeerDAS config. I commented it and dora image and it now it's working

**0xunclebill** 14:35
```
ethereum_genesis_generator_params:
  image: pk910/dev-images:genesis-generator-electra
```

for a kurtosis network w/ electra at genesis

**sibkatya** 14:45
<@845691100072509460> Now it works fine without Dora. For Dora I discovered this detail:
```
Caused by: ImagePull failed with the following error 'no matching manifest for linux/amd64 in the manifest list entries'
```
Will try to build it locally

**poojaranjan** 14:54
**FOCIL Breakout #6**
https://youtu.be/i2K7TbOHeCk

**jih2nn** 14:57
Oh right! My bad. Let me update it and get back to you soon

**jih2nn** 15:09
It's updated. Could you try once more?

**sibkatya** 15:10
the same tag 34db1a4?

**jih2nn** 15:24
Yes!

**sibkatya** 18:30
I am running your config, exactly the same except `seconds_per_slot: 6`. It works but I can't see inclusion lists. There is no tab in Dora. Should it be any specific condition? I am ahead of the epoch 3. It's aleady 6, randomly checking different slots. I am using your Dora image and  `--image-download always` flag as well.

**terencechain** 22:27
Merged, thanks a lot!


### 2025-03-12

**jih2nn** 00:14
You can see the tab in slot page. Click any slot after epoch 3 then you should be able to see it as long as any IL has been submitted to that slot.

**nc1234** 00:32
<@358120958726373381> Is there a lighthouse focil branch I can use for testing?

**nc1234** 00:54
Is this the latest? https://github.com/sigp/lighthouse/pull/7004

**0xunclebill** 01:28
yep that’s the latest

**nc1234** 01:30
Okay cool, will make lodestar build eip7805 on top of Electra and then test with yours

**0xunclebill** 02:11
ah yeah I just pushed an update to make lighthouse build 7805 ontop of electra

**0xunclebill** 02:12
is this the image I should be using when testing against lodestar? `ethpandaops/lodestar:focil`

**nc1234** 02:15
Eh I never knew ethpanadaops built a lodestar image for focil. Lemme double confirm

**nc1234** 04:55
The one from ethpandaops is outdated. Use `ensi321/lodestar:focil`

**jih2nn** 07:59
Summary of breakout #6: https://x.com/jih2nn/status/1899731658649289180

**nflaig** 08:02
it might be that I have build that at some point, maybe we can configure in the Ethpandaops builder to automatically refresh the build on each commit similar to how it's done for our unstable branch

**nflaig** 08:05
how do other clients handle timing parameters right now? we have them as part of mainnet / minimal config as per current CL spec, and those are not calculated on the fly based on `SECONDS_PER_SLOT`, this is problematic though if you change this value in kurtosis to 6 seconds because our cutoff to push IL to execution client is at 9 seconds, so it will never happen I suspect or maybe it does but timing is likely off

**sibkatya** 08:59
makes sence. I cut out this param, so, it's default for me

**sibkatya** 10:22
<@845691100072509460> checked again, this is my config and Dora. Run it with this command:
`kurtosis run --enclave focil github.com/ethpandaops/ethereum-package --args-file focil/focil-jihoon.yaml --image-download always`
Cleaned images and used this flag to update them.

```
participants:
  - el_type: geth
    el_image: jihoonsg/geth-focil:cb1773c
    cl_type: prysm
    cl_image: jihoonsg/prysm-beacon-chain-focil:a7241e5
    vc_type: prysm
    vc_image: jihoonsg/prysm-validator-focil:a7241e5
    count: 2
network_params:
  genesis_delay: 20
  electra_fork_epoch: 1
  fulu_fork_epoch: 2
  eip7805_fork_epoch: 3
  num_validator_keys_per_node: 256
snooper_enabled: true
additional_services:
  - dora
  - tx_spammer
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
dora_params:
  image: jihoonsg/dora-focil:34db1a4
```
[attachment: Screenshot_2025-03-12_at_11.19.30.png]

**jih2nn** 10:33
Do all slots don't show IL tab?

**sibkatya** 10:40
I checked some of them. That's why I am asking. Should ILs be in every slot or randomly?

**jih2nn** 10:43
`tx_spammer` doesn't fill up the mempool for every slot. When there is no transactions in the mempool, we don't have any IL. You can also see that some blocks are empty because of the same reason.

I've made the IL tab not shown when there is no IL following other tab's behavior. e.g. when a block is empty, you won't see the transaction tab.

If you can't find IL tab at all, that would be a problem I'm not aware of. Could you check if this is the case?

**jih2nn** 10:49
This is a good point. I thought reducing block interval would facilitate local testing but this could be what we should be careful about when testing interop between CLs. FWIW, Prysm sets deadline as `SecondsPerSlot / IntervalsPerSlot`. Might not be the case with other clients.

**nflaig** 10:59
I think we need to do it like this but that's not what the current CL spec does, it needs to be similar to how proposer boost reorg timing is handled. For now I would probably suggest to just keep seconds per slot as 12 seconds if trying to interop clients. This shouldn't be as painful anymore if we start genesis at electra and have eip7805 fork epoch set to 1.

Theoretically it should even work to have eip7805 fork epoch at 0 becasue there are no state changes in FOCIL so you could use electra genesis state.

**sibkatya** 11:00
I checked randomly different slots in different epochs. Didn't find IL tabs in them

**barnabasbusa** 11:09
yes we can do that

**nflaig** 11:18
ok we should have up to date `ethpandaops/lodestar:focil` images now, if you wanna use a specific version just pin it by commit hash

**jih2nn** 11:26
Setting seconds per slot to 12 seconds sounds good! Do you know what we need to make eip7805 fork activation at epoch 0 happen?

**nflaig** 11:27
theoretically it is just a config and it should already work if you use electra genesis state, maybe I am missing something or there is a bug in how the client handles it, so just `eip7805_fork_epoch: 0`

**jih2nn** 11:30
It didn't work for me but haven't dug the issue yet. Please let me know if it works for Lodestar when you have some to try it out

**nflaig** 11:31
yeah haven't tried it either but I don't see why it wouldn't work for Lodestar, maybe <@1035747431461167125> can give this a try once he is online / feeling better again

**barnabasbusa** 11:38
wouldn't do that

**barnabasbusa** 11:39
genesis fork activations always have some assumptions

**barnabasbusa** 11:39
and currently we only support deneb genesis

**barnabasbusa** 11:39
you talking about kurtosis btw?

**jih2nn** 11:41
Yes. Does it mean we should set electra at epoch 0 and eip7805 at epoch 1?

**barnabasbusa** 11:41
we can do deneb genesis only for now lol

**barnabasbusa** 11:42
which means not electra genesis 😄

**nflaig** 11:42
you are not up to date 😁

**barnabasbusa** 11:42
oh

**barnabasbusa** 11:42
maybe?

**nflaig** 11:42
https://discord.com/channels/595666850260713488/1210529202458071050/1349028000020168705

**parithosh** 11:43
we can 😉

**parithosh** 11:43
pk did it in his tool

**barnabasbusa** 11:43
sorry, then you can do electra genesis 😄

**parithosh** 11:43
we just are waiting for pectra on mainnet to swap over to the new tool sets as default

**parithosh** 11:43
potuz owes us many beers

**barnabasbusa** 11:43
eip7805_fork_epoch this doesn't seem to exist in our readme?

**barnabasbusa** 11:43
was someone just lazy on our team implementing a new feature ?

**barnabasbusa** 11:44
yes.

**jih2nn** 11:46
This config gives me this warning

```
ethereum_genesis_generator_params:
  image: pk910/dev-images:genesis-generator-electra
```
[attachment: Screenshot_2025-03-12_at_8.33.50_PM.png]

**jih2nn** 11:47
Would this matter?

**barnabasbusa** 11:47
probably not

**barnabasbusa** 11:47
we gonna end up rolling out proper support for this soon

**barnabasbusa** 11:47
it might be a bit slower

**barnabasbusa** 11:47
as it has to be emulated

**jih2nn** 11:50
Setting eip7805 to epoch 0 didn't work unfortunately. I'll share my progress if I make one with Prysm.

**nflaig** 11:57
could you share your config, maybe I find time to look at it in the evening

**jih2nn** 11:59
It's here:

```
participants:
  - el_type: geth
    el_image: geth-focil:latest
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    count: 2
network_params:
  genesis_delay: 20
  eip7805_fork_epoch: 0
  num_validator_keys_per_node: 256
snooper_enabled: true
additional_services:
  - dora
  - tx_spammer
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
dora_params:
  image: jihoonsg/dora-focil:34db1a4
ethereum_genesis_generator_params:
  image: pk910/dev-images:genesis-generator-electra
```

**barnabasbusa** 12:14
can you set `electra_fork_epoch: 0`

**barnabasbusa** 12:14
as by default we don't set that

**barnabasbusa** 12:14
also I would always try to test fork transition, so set the 7805 to epoch 1

**barnabasbusa** 12:14
even if it takes a few seconds more to see the results

**jih2nn** 12:53
Good point. Lodestar died on 32th slot. I think it's related to Lodestar impl probably handling fork epoch or sth like that. Here is the log:

```
[cl-2-lodestar-geth] Mar-12 12:48:11.392[chain]            info: Publishing block slot=32, blockRoot=0x9a9b799687610cecffa0911ac9a5ed5c1fdee85e8de61da9e1f031f0867dd5d7, bodyRoot=0x68ec5e5839d12e0ab1d805f7d1ffeadb73c361229d4f7ef77cc31c34a62e20da, broadcastValidation=gossip, blockLocallyProduced=true
[cl-2-lodestar-geth] Mar-12 12:48:11.439[execution]        warn: Execution client is syncing oldState=SYNCED, newState=SYNCING
[cl-2-lodestar-geth] Mar-12 12:48:11.484[rest]            error: Req req-g2 publishBlockV2 error code=BLOCK_ERROR_EXECUTION_ERROR, execStatus=ELERROR, errorMessage=JSON RPC error: Unsupported fork, engine_newPayloadV5
[cl-2-lodestar-geth] Error: BLOCK_ERROR_EXECUTION_ERROR
[cl-2-lodestar-geth]     at verifyBlockExecutionPayload (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlocksExecutionPayloads.ts:401:25)
[cl-2-lodestar-geth]     at processTicksAndRejections (node:internal/process/task_queues:105:5)
[cl-2-lodestar-geth]     at verifyBlocksExecutionPayload (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlocksExecutionPayloads.ts:161:28)
[cl-2-lodestar-geth]     at async Promise.all (index 0)
[cl-2-lodestar-geth]     at BeaconChain.verifyBlocksInEpoch (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlock.ts:99:9)
[cl-2-lodestar-geth]     at BeaconChain.processBlocks (file:///usr/app/packages/beacon-node/src/chain/blocks/index.ts:74:7)
[cl-2-lodestar-geth]     at JobItemQueue.runJob (file:///usr/app/packages/beacon-node/src/util/queue/itemQueue.ts:102:22)
```

**barnabasbusa** 12:54
yeah that looks like smth messed up in lodestar 😄  <@586161934425128960>

**soispoke** 15:15
I reached out to the STEEL team and they agreed to help with hive testing side in the future + reviewing tests in EEST after an EELS implementation PR is made to the EL spec https://github.com/ethereum/execution-specs

Would anyone be interested in opening the PR there on the EL side?

**0xunclebill** 17:34
the dora focil image doesnt seem to play nice with lighthouse, even pre-eip7805 fork. looking at cl/el logs, things seem fine
[attachment: image.png]


### 2025-03-13

**jih2nn** 09:31
One thing I'd like to correct what I've shared during the last breakout. I said I've found a buggy case that a slot with non-empty ILs had an empty block, but this turned out to be a bug in the Dora's IL implementation. Dora should have fetched ILs from previous slot but it was fetching from the same slot. Now it looks like this but it needs some performance optimization. I'll be working on Electra genesis and compatibility issue with Lighthouse and get back to Dora.
[attachment: Screenshot_2025-03-13_at_12.37.40_AM.png]


### 2025-03-14

**jih2nn** 16:35
This is because Lighthouse doesn't support [beacon event](https://github.com/ensi321/beacon-APIs/blob/focil/apis/eventstream/index.yaml#L156-L160) yet. The only difference dora-focil makes is IL display so you can just stick to original dora.

```
[dora] time="2025-03-14T16:31:05Z" level=warning msg="Error while subscribing beacon event stream http://172.16.0.13:4000/eth/v1/events?topics=block,head,finalized_checkpoint,inclusion_list: 400: {\"code\":400,\"message\":\"BAD_REQUEST: unable to parse query\",\"stacktraces\":[]}" client=1-geth-lighthouse service=cl-pool
```

**0xunclebill** 19:31
thanks for taking a deeper look! We do support beacon events, but I dont think I added IL beacon events yet. I’ll try that out and see if I’m still seeing issues


### 2025-03-15

**shreyaslondhe** 11:52
I have a question, what if I as a validator am selected in the IL committee for slot *n*, What if I am not active during that period or willingly do not participate in the FOCIL as there is no reward for it atm, what would happen in such case?

**terencechain** 12:07
Nothing really happens, it's just a no-op to the protocol. It makes the inclusion list welfare less effective


### 2025-03-16

**nero_eth** 11:35
Hey, I've been summarizing some thoughts on "FOCIL + delayed execution proposals":
https://hackmd.io/@Nerolation/BJFix4E2kx

**jih2nn** 15:43
I think there is a confusion that it requires execution to verify IL constraints. Attesters check any missing IL transaction's validity (nonce and balance) and see if there is enough gas left to include any of them.

The "Execution Layer" section in the EIP is misleading and we have a PR that corrects it. This would affect on the whole document so please take a look: https://github.com/ethereum/EIPs/pull/9381/files

**nero_eth** 16:01
If a proposer didn't include a transaction (e.g. because another tx drained its balance at the top of block), then the tx must be checked against the state post execution. For those post-execution nonce and balance checks, you first need execution, no way around.

**jih2nn** 16:22
The fact that it doesn't introduce new data structure seems nice but can attesters still attest to wrong head when the access list is incorrect?

**nero_eth** 17:33
Yeah, I think this is inherent to block access lists + delayed execution.
In some sense, block level access list and FOCIL are quite similar on the constrain that both come with new block validity checks after execution that go beyond state transition validity checks.
Another noteworthy downside of block level access fix is the fact that simply touching a sender address from an IL can be used to prevent forced inclusion of that entity's transaction. In practice, someone who doesn't want to include anotherone's tx might also not want to "touch" that address but ya.. definitly a downside.

**terencechain** 20:05
Nice. Some thoughts here, I didn’t want to clutter your hackmd, so dropping them below  

- The requirement for attesters to execute all ILs is a bit more nuanced. There are optimizations we should probably list in the EIP as well. You only need to execute an IL transaction if another transaction from the same sender is already in the block. Otherwise, you can quickly check if the block is full or just mark the IL as not satisfied and reorg the block. This is more of a client implementation detail.  
- As an attester, FOCIL isn't incompatible with EIP-7732 the way it is with delayed execution in EIP-7886. They follow different designs. FOCIL doesn’t make attestation any worse for EIP-7732, but it does give the IL committee and the next slot proposer less time to construct a block compared to today, since the payload is only released at 6s.  
- With EIP-7886, if I had to choose between a block bitlist or an execution payload access list, I’d definitely go with the access list. It’s much cleaner in terms of design, and it allows the CL to just fetch the payload from the EL with the access list already populated

**potuz** 22:45
I think your first point is false with 7702

**terencechain** 22:51
So a balance can change under a different senders address in 7702? Then I am wrong on that one

**potuz** 22:59
Any address can drain any other address

**potuz** 23:01
There are some prechecks that you can do like checking for addresses with delegate addresses but still you need the state for that

**potuz** 23:01
This is what broke 7547

**terencechain** 23:16
hm ya, I guess it's more about the destination address (to) in this example. 7702 makes this very tricky


### 2025-03-17

**nero_eth** 07:22
Does the "one tx per sender" rule for ILs still exist as decribed here? (I read about IL equivocation in the EIP but nothing about "1 sender, two txs")
https://meetfocil.eth.limo/il-flooding-in-focil/#:~:text=If%20we%20were%20to%20consider%20the%20way%20transaction%20invalidation%20works%20today%2C%20this%20would%20not%20be%20an%20attack%20at%20all%2C%20as%20long%20as%20all%20IL%20inclusion%20rules%20follow%20the%20very%20simple%20principle%20of%20only%20including%20no%20more%20than%20one%20transaction%20per%20EOA%3A

**nero_eth** 07:25
I guess we could have added the "try appending after execution" rule to 7547 too. It's a powerful, but dirty hack.

**nero_eth** 08:05
Yeah right, and with block level access list we would at least know that some sender address was touched. We don't know if the balance actually decreased but we know that this EOA was somehow touched during the payload execution and based on that, we could allow the proposer to abstain from including that tx. Assuming delayed execution, attesters, by having the block + their view of ILs, can still ("optimistically") attest to the block and verify IL satisfaction but are reorged in case the block access list turned out to be wrong. IL satisfaction then equals to:
* Check if all transaction are in the block's payload.
* Check if sender of missing transaction is in the block access list.

Without delayed execution, the block level access rule would also get rid of the "append at end of execution"-rule.

**bridge-bot** 08:23
<soispoke> Yes it does, I think we should add it to the EIP (re @InclusionList_bot: <nero_eth> Does the "one tx per sender" rule for ILs still exist as decribed here? (I read about IL equivocation in the EIP but nothing about "1 sender, two txs")
https://meetfocil.eth.limo/il-flooding-in-focil/#:~:text=If%20we%20were%20to%20consider%20the%20way%20transaction%20invalidation%20works%20today%2C%20this%20would%20not%20be%20an%20attack%20at%20all%2C%20as%20long%20as%20all%20IL%20inclusion%20rules%20follow%20the%20very%20simple%20principle%20of%20only%20including%20no%20more%20than%20one%20transaction%20per%20EOA%3A)

**bridge-bot** 08:25
<soispoke> I think the downside of being able to exclude a txn by « touching » the address is a really bad one (re @InclusionList_bot: <nero_eth> [reply]: Yeah, I think this is inherent to block access lists + delayed execution.
In some sense, block level access list and FOCIL are quite similar on the constrain that both come with new block validity checks after execution that go beyond state transition validity checks.
Another noteworthy downside of block level access fix is the fact that simply touching a sender address from an IL can be used to prevent forced inclusion of that entity's transaction. In practice, someone who doesn't want to include anotherone's tx might also not want to "touch" that address but ya.. definitly a downside.)

**bridge-bot** 08:52
<nero_eth> Touching an address also comes with (small) costs. Compared to the "validate IL after execution" rule, this approach feels like a less invasive solution,  more future-compatible, even though it does require block access lists as a prerequisite. On the other hand, touching can be very very cheap and the costs for builders might be too low to "convince" them of stopping censoring. Not sure.
If we'd do block access lists with values and intermediate values, we could statically tell if an account's balance was drained. (re @soispoke: I think the downside of being able to exclude a txn by « touching » the address is a really bad one)

**bridge-bot** 09:05
<soispoke> Right yeah I meant block access lists without values is an obvious no-go for me, it’s basically giving the option of cheaply circumventing the whole mechanism

**bridge-bot** 09:09
<soispoke> also not 100% sure how it would work with values exactly, but having a specs or a doc for it would be very nice to look at

**bridge-bot** 10:29
<julianzma> <@792404665068158998> could you elaborate a bit on what you mean with the bitlist and the “append at end of execution”-rule are dirty hacks? Is there any conceptual property of Ethereum that it breaks or is it more related to implementation complexity?

**bridge-bot** 10:30
<julianzma> Also responded in the hackmd to the attesters that did everything right but did not get rewarded.

The attesters who did everything right but did not get rewarded are not a problem, at least from the incentives side. Attesters receive incentives to do everything right. The incentives worked in this case. The point you are alluding to here is that they perhaps do not receive enough yield if they are not rewarded even though they do the right thing. I think there is insufficient support for that though and we could always increase rewards somewhere else. Check out Section 7.3 from this Anders post which talks about it really nicely: https://ethresear.ch/t/rainbow-roles-incentives-abps-focilr-as/21826

**cperezz.eth** 10:54
Unsure if this is the correct place to ask. But let's go.

Are there any benchmarks on how IL propagation actually affects CL's networking latency? Same for bandwidth for individual participants.
Considering specs in https://github.com/ethereum/consensus-specs/blob/e678deb772fe83edd1ea54cb6d2c1e4b1e45cec6/specs/_features/eip7805/p2p-interface.md and a non-neglegible size (as per my understanding, I might be wrong ofc) of ILs, how much do we expect it to impact other protocols within CL that also require message broadcasting and propagation?

Thanks!

**bridge-bot** 10:56
<fradamt> one important thing here is that IL propagation is meant to happen away from the critical path of the slot (block/blob propagation), (re @InclusionList_bot: <cperezz.eth> Unsure if this is the correct place to ask. But let's go.

Are there any benchmarks on how IL propagation actually affects CL's networking latency? Same for bandwidth for individual participants.
Considering specs in https://github.com/ethereum/consensus-specs/blob/e678deb772fe83edd1ea54cb6d2c1e4b1e45cec6/specs/_features/eip7805/p2p-interface.md and a non-neglegible size (as per my understanding, I might be wrong ofc) of ILs, how much do we expect it to impact other protocols within CL that also require message broadcasting and propagation?

Thanks!)

**nero_eth** 11:14
This approach creates a situation where honest attesters might attest to an invalid head, simply because the IL satisfaction check is delayed under delayed execution. As a result, attesters could be incentivized to wait longer (attester timing games), executing the block to verify its IL validity before casting their votes. I don't believe this is concerningly realistic but it does introduce additional complexity.
Currently, we only check the validity of a block (and the stf) at the end of the block and don't have to deal with doing anything else at this stage (just computing the state root and comparing header fields). With FOCIL, we have to compute the final state root and then, after doing so, perform more validity checks, namely those I refer to as "try to append"-rule.
I'm not a fork-choice expert, but when you see a block with strong support (for example, 30k attesters voting for it as the head) being force-reorged, that’s what I mean by a "hack."

**cperezz.eth** 11:21
Ye. I agree. But my concern is not IL being affected by latency (it can be executed 3blocks after Tx selection).

It's more a concern about p2p network consequences of IL distribution and propagation. Not about FOCIL working correctly (which it will AFAIU).

Maybe I missunderstand 
> IL propagation is meant to happen away from the critical path of the slot (block/blob propagation)
So please feel free to elaborate more

**fradamt** 11:25
Since ILs are propagated in a different part of the slot than blocks and blobs, what p2p consequences would you expect?

**cperezz.eth** 12:58
When you say different part of the slot, what do you mean? At a different timing? 
Also, slot as in SSF? Same concept of slot?

**fradamt** 13:00
Yeah at a different time. Slots as in today's slots, 12s where block propagation only happens in the first 4s

**soispoke** 13:10
- I don’t think attesters will even have the option of doing the execution before voting (if execution is truly time/resource consuming, which is the whole reason delayed execution was proposed), they would miss the attestation deadline and the timeliness rewards.  
- Reorging after the fact isn’t really a hack to me, it’s more just a consequence of doing delayed execution: it involves enforcing rules “after” attesters vote. Wouldn’t it be the exact same thing with block access lists btw, if the header access list against the actual accesses derived during execution after executing all transactions doesn’t match, the block is deemed invalid right?   If that’s the case, then reorging after attesters have voted has a lot more to do with delayed execution than with FOCIL per se.

**fradamt** 13:14
A way to deal with the relationship between block access lists and delayed execution is:
- the builder pays for each access list entry upfront
- for any extra entry, they don't get reimbursed
- for any missing entry (a tx tries to access something not in the list), the tx is skipped (and the builder is not refunded for the inclusion cost as normally in delayed execution)

You can't invalidate the block, because with delayed execution we want to ensure that the block's validity can be determined (statically) at voting time

**fradamt** 13:15
With FOCIL, the issue is that you can't get the builder to pay upfront for anything related to the ILs, so we lose the main tool that we use to make things work with delayed execution

**soispoke** 13:16
ah right, ok that makes sense

**soispoke** 13:17
you might say it's even more hacky but would there be a way to still reward attesters who have voted for a block, even if it got reorged because it wasn"t satisfying IL conditions?

**nero_eth** 13:19
Right, we can charge for block-level access lists and create strong incentives that they are correct, and in case they're not, someone (the block builder who's fault it was) pays for it.
This was the starting point for why I once suggested to handle ILs the same (pre-charge someone and don't refunds in case of IL violation - instead of reorging).

**soispoke** 13:23
right, except this requires charging senders for their full gas limit instead of gas used because it's not always the builder's fault (any progress there? is it even something we can consider?)

**nero_eth** 13:24
attesters would have certainty that when they voted, the access list cannot invalidate the block anymore (even though it can be wrong). For FOCIL, the problem is, you only get that guarantee after execution. 
We could do something like pre-charge coinbase and refund in the next slot if the IL was satisfied (and burn if not) but this changes the design by a lot and might have other issues I'm not aware of right now.

**fradamt** 13:26
I don't know how you can do that. ILs are specifically not meant to be on chain, so satisfiability cannot be determined during execution

**fradamt** 13:26
that's what I mean by this. We just don't have the tool of pre-charging the builder at our disposal when it comes to FOCIL

**nero_eth** 13:27
No, this shouldn't require charging full gas limit. We'd charge the builder x gas per entry on the access list. If a transaction steps outside the access list - block invalid. At end of execution, builder get cost of all valid access list entries refunded. The funds spent on access lists that weren't used can be burnt.

**nero_eth** 13:28
If the access list is wrong, it's the builders fault bc the builder must know which storage slots were accessed and which not.

**nero_eth** 13:29
Ah, you meant pre-charged ILs + full tx.gas charging. I misunderstood. Yeah. That's correct

**nero_eth** 13:30
We could charge a fixed amount (e.g. basefee * target) though.

**soispoke** 13:37
yeah my q was about progress on whether we could even consider going for full tx.gas charging, if that's even an option or if it involves too many second order effects

**fradamt** 13:42
I don't think anyone has been seriously thinking about it :/

**fradamt** 13:42
maybe good ROP candidate?

**terencechain** 13:46
Still catching up, but one thing I'll add is that pre-charging any Coinbase upfront introduces a high degree of implementation complexity. We would either need to introduce another signing scheme to the CL or add another signer to the EL, both of which are non-trivial

**nero_eth** 13:53
When charging full tx.gas would give us is a very slim execution pipeline. Basically we could do all nonce + balance checks before execution, then execute and handle refunds and gas left after execution, not allowing transaction to interfere with each other (draining balances etc).

**nero_eth** 14:18
Don't know about anything concrete though.

**potuz** 15:32
the whole point of delayed execution is that it enables us to work with payloads that **cannot be executed** before the attestation deadline.  At any rate, the builder/pool timing game will evolve always to produce the block as soon as the attestation deadline as possible, and if attesters do not need to execute, even if they have the payload (which they don't for example in 7732 and I would argue similarly for 7886) then we should expect the block to arrive with this timing information in advance. That is, attesters will not be able to execute the full payload  safely before attesting.

**potuz** 15:37
But as far as I see the issue here appears with 7886-type delayed executions and not 7732 right? because we can always invalidate the payload in the latter, without caring about refunds/precharges, etc.  and there's no free DA leakage. Attesters only attest for the parent payload validity of the IL and the current IL inclusion bits

**fradamt** 15:39
7732-style delayed execution doesn't (seem to at least?) need to deal with precharges etc..., that's true. Afaict that doesn't change much about the relationship with FOCIL though? If you don't require the PTC to have executed the block, you still need to do the two-step enforcement thing with IL inclusion bits etc..., just with PTC + next attesting committee rather than attesting committee + next attesting committee

**potuz** 15:44
I like the modification that <@917367578966523934> proposed of including the IL bits in the bid so that attesters can actually preemptively signal IL agrees with their forkchoice view

**potuz** 15:45
that way the IL bits can be made part of block validity

**fradamt** 15:45
Going back to the 7886-style delayed execution + FOCIL, this could be a way to deal with it without the two-step enforcement:

- Charge senders upfront for `tx.gas`, but do refunds after execution (so from the user's perspective, nothing changes, you're not required to estimate your `tx.gas` more precisely than today)
- Builder adds a `claimed_gas_used` to the header and is charged upfront for it. Compared to 7786, the difference is that it is charged for all gas used and not just for the inclusion costs
- Require `inclusion_cost <= claimed_gas_used <= gas_limit`
- If during execution we get to `claimed_gas_used`, revert and skip the current tx and skip the rest of the block.   
- The builder gets the fees of all non-skipped txs. Basically they don't get refunded the cost of skipped txs (`claimed_gas_used` too low) or the unused gas (`claimed_gas_used` too high)
- for FOCIL enforcement, use `claimed_gas_used`. If for an IL tx `tx.gas` fits in `block_gas_limit - claimed_gas_used` , sender account has enough to cover`tx.gas` and nonce is sequential, then it is enforced.
- The builder can't freely "claim-stuff" the block by setting `claimed_gas_used` to `block_gas_limit` to prevent IL enforcement, because it doesn't get refunded the unused gas (the cost is the same as actually stuffing the block)

**fradamt** 15:46
Didn't get to it yet, will take a look

**soispoke** 17:26
Is the main downside the fact that builder have to keep a higher ETH balance to pay upfront for all gas used, not just inclusion costs?

**nc1234** 18:56
Sorry I am back. Had a quick look on this, looks like Lodestar is correctly issuing a V5 call in eip7805 fork, but got rejected by Geth. Perhaps it passed in some wrong params, or Geth is misconfigured. Let me take a close look


### 2025-03-18

**nc1234** 06:12
I think I have found the bug. It's related to Kurtosis.

**nc1234** 06:13
So if I run this, lodestar is fine and Geth is not complaining about engine_newPayloadV5
```
  electra_fork_epoch: 0
  fulu_fork_epoch: 1
  eip7805_fork_epoch: 2
```
but if I run this, it will complain
```
  electra_fork_epoch: 0
  eip7805_fork_epoch: 2
```

**nc1234** 06:16
I checked the EL config generated by Kurtosis, it looks like former case it will generate
```
"shanghaiTime":0,
"cancunTime":0,
"pragueTime":0,
"osakaTime":1742275837
```
but the latter, it will generate
```
"shanghaiTime":0,
"cancunTime":0,
"pragueTime":0,
"osakaTime":20942276601
```
the latter osaka time is 12 times larger than the former osaka time, so when the proper eip7805 fork is activated, EL still thinks it's in Pectra

**nc1234** 06:38
`20942276601` is like Aug 2633 (seconds from unix epoch)

**nero_eth** 08:38
I like this design, however, would this require to also charge tx.value upfront? I'd say so, otherwise this could lead to a skip that isn't the builder's fault?

**jih2nn** 11:17
I think this is related to genesis generator. It seems it sets Osaka time only when `fulu_fork_epoch` is set: https://github.com/ethpandaops/ethereum-genesis-generator/blob/master/apps/el-gen/genesis_geth.py#L234-L239

In other words, I've checked this works correctly:
```
  electra_fork_epoch: 0
  fulu_fork_epoch: 1
  eip7805_fork_epoch: 1
```

However, not sure why but Dora says all ILs are empty. Could you please check Lodestar regarding this one?


### 2025-03-20

**nc1234** 01:10
fyi `tx_spammer` in kurtosis config is renamed to `tx_fuzz` in the latest release as per https://github.com/ethpandaops/ethereum-package/pull/923

**nc1234** 02:39
<@358120958726373381> do you have a kurtosis config I can run for Lighthouse-only? I am having trouble getting Dora to recognize LH's block for some reason

**nc1234** 04:59
Looks like it's fixed
[attachment: image.png]

**nc1234** 05:02
Issue is I called `engine_getInclusionListV1` right after `engine_forkchoiceUpdatedV3` and geth wasn't ready and returned empty IL to me. Waited for 4s like Prysm does and Geth returned non-empty IL
> DEBUG[03-20|02:59:46.134] Served engine_newPayloadV5               conn=172.16.0.14:60930 reqid=58 duration=29.160042ms
> DEBUG[03-20|02:59:46.143] Served engine_forkchoiceUpdatedV3        conn=172.16.0.14:60930 reqid=59 duration=1.793458ms
> DEBUG[03-20|02:59:46.194] Served engine_getInclusionListV1         conn=172.16.0.14:60930 reqid=60 duration="403.291µs"
> DEBUG[03-20|02:59:52.143] Served engine_newPayloadV5               conn=172.16.0.14:60930 reqid=61 duration=17.765333ms
> DEBUG[03-20|02:59:52.185] Served engine_forkchoiceUpdatedV3        conn=172.16.0.14:60930 reqid=62 duration=5.462875ms
> DEBUG[03-20|02:59:52.203] Served engine_getInclusionListV1         conn=172.16.0.14:60930 reqid=63 duration=2.087625ms
> DEBUG[03-20|02:59:58.085] Served engine_newPayloadV5               conn=172.16.0.14:60930 reqid=64 duration=1.364875ms
> DEBUG[03-20|02:59:58.093] Served engine_forkchoiceUpdatedV3        conn=172.16.0.14:60930 reqid=65 duration="682.208µs"
> DEBUG[03-20|02:59:58.112] Served engine_getInclusionListV1         conn=172.16.0.14:60930 reqid=66 duration="324.083µs"

**jih2nn** 05:07
Awesome, great work! I'll get back to you when I'm done rebasing Prysm onto Electra. I think we can work on interop afterward.


### 2025-03-21

**0xunclebill** 06:01
I fixed the issue, Lighthouse was missing the Inclusion List beacon event which seems to have broken something with dora. Whatever kurtosis config you were using should work now if you pull the latest from the LH focil branch

**mehdi.aouadi** 08:12
Is there a reason why we have the fulu fork before the eip7805 one in the kurtosis setup? In Teku we didn't add anything fulu related yet and that makes it crash when testing focil with prysm. I tried removing the fulu fork epoch from the kurtosis config but it looks like prysm doesn't like that and stops proposing blocks when we reach the eip7805 fork epoch. Is there a way to skip the fulu fork in prysm?

**jih2nn** 08:22
I don't think that's Prysm issue? https://discord.com/channels/595666850260713488/1210529202458071050/1351514858822041662

**mehdi.aouadi** 08:50
I tried completely removing the fulu_fork_epoch and prysm struggled with that. I'll try setting the same epoch for both fulu and eip7805

**jih2nn** 08:54
Yeah without fulu fork epoch set, ethereum genesis generator doesn't set Osaka time, making EL doesn't think it's in Osaka fork even when it is.

With fulu and eip7805 forks set in the same epoch, it should work but Prysm currently doesn't. I'm currently working on it and almost fixed it. Will share working docker images soon.

**jih2nn** 08:57
But I think we do need to update ethereum genesis generator so we don't need to set fulu epoch. That's the whole point of rebasing eip7805 onto Electra. I wonder how others think about this.

**mehdi.aouadi** 08:58
Would be better imo. That's what has been done for epbs

**jih2nn** 09:01
cc <@808969530608451584>

**pk910** 11:16
Uhm, that really depends on the implementation 😄
We usually can't simply skip a fork as client implementations expect forks in the same order.

What we've done for epbs is, that we start from a electra genesis, so we can already activate epbs (which builds on top of electra) at epoch 1.
That speeded up the testing cycvles a bit as we don't need to wait for electra at epoch 1, just to activate epbs at epoch 2.

We can probably do the same for focil,  but afaik focil,is based on fulu? so it needs to go through the fulu activation first before focil can be activated?

**jih2nn** 11:19
We've decided to rebase focil onto electra as once fulu has PeerDAS, it would mess up with FOCIL

**jih2nn** 11:23
The issue is FOCIL changes EL and the new APIs are activated upon Osaka. If we can set Osaka time with eip7805_fork, it would resolve this?

**mehdi.aouadi** 15:26
<@845691100072509460> FYI, the `tx_spammer` has been renamed to `tx_fuzz`, just raised a PR in your repo to fix that: https://github.com/jihoonsong/local-devnet-focil/pull/1

**jih2nn** 15:47
Merged, thanks a lot!


### 2025-03-24

**jih2nn** 06:27
I've opened a PR that rebase Prysm onto Electra and correct IL submission behavior according to the EIP: https://github.com/prysmaticlabs/prysm/pull/15088  Please review it when you have some time <@363800010518822915> 

Anyone wants to try it out could use this [Kurtosis config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.yaml). cc <@993802539856314398>

**jih2nn** 06:28
One thing I want to share is Geth's `ForkchoiceUpdatedV3` works only when current fork version is Osaka and Kurtosis sets Osaka time only when Fulu fork is set. We're rebasing onto Electra to become independent from Fulu changes so I don't think this is right. I'd like to suggest to use eip7805 for the EL as well and want to discuss this in the upcoming FOCIL breakout. I temporarily made Geth's `ForkchoiceUpdatedV3` don't check fork version for testing purpose and it's available at `jihoonsg/geth-focil:no-osaka`.

**jih2nn** 06:32
Now that we can run both Lodestar and Prysm on Electra (and maybe Lighthouse, too? I haven't check it), we can test CLs interop using config like this:
```
participants_matrix:
  el:
    - el_type: geth
      el_image: jihoonsg/geth-focil:no-osaka
  cl:
    - cl_type: lodestar
      cl_image: lodestar-focil:latest
    - cl_type: prysm
      cl_image: prysm-beacon-chain-focil:latest
      vc_image: prysm-validator-focil:latest
network_params:
  genesis_delay: 20
  electra_fork_epoch: 0
  eip7805_fork_epoch: 1
  num_validator_keys_per_node: 256
```

Still we got state root mistach error like this though:
```
[cl-2-prysm-geth] time="2025-03-23 12:06:45" level=debug msg="Could not process block" error="failed to validate consensus state transition function: could not execute state transition: could not validate state root, wanted: 0xd5d11eee4d817b9e3a99fe33b5ee063ae7ff056ce73dbfa807d623e733951a48, received: 0xdcf839577585b35381f60d8cc38954ad3bed4e976eb2fc5d730ad68b6fbf113b" prefix=sync slot=34
```

**0xunclebill** 06:57
yes the lighthouse focil branch has been rebased on electra  as well

**mehdi.aouadi** 08:16
Just tested it and it works great with Teku <> Geth and Prysm <> Geth, thanks! I'm seeing some Teku focil issues that I'll fix before publishing a Teku image for testing

**terencechain** 16:11
Thanks for doing this. I left a feedback. Happy to chat offline if there's any questions 🙂


### 2025-03-25

**nc1234** 06:29
I compared the EIP7805 beacon states between Lodestar and Prysm:
```
98982c98982
< deposit_requests_start_index: '18446744073709551615'
---
> deposit_requests_start_index: '0'
```
Looks like Prysm set this field to `UNSET_DEPOSIT_REQUESTS_START_INDEX` again when upgrading state to eip7805. I notice Prysm's states in Electra have correct value of 0 for `deposit_requests_start_index`

**nc1234** 06:36
I don't see any state diff other than this. There is a good chance Lodestar and Prysm will agree on the same state when this issue is fixed

**jih2nn** 07:34
Thanks for pointing it out! I've modified it and re-ran it. It works for a few slots and then starts to go wrong.

I've updated the PR with your comment addressed. Would you want to try it out?
[attachment: Screenshot_2025-03-25_at_4.20.35_PM.png]
[attachment: Screenshot_2025-03-25_at_4.33.32_PM.png]

**poojaranjan** 14:51
**FOCIL Breakout #7**
https://youtube.com/live/XwXeFMjzu4g


### 2025-03-26

**marchhill** 15:57
Hey <@845691100072509460> just want to check, are you rebasing geth focil PR on the Prague release? Currently I'm just keeping our focil branch up to date with master but not sure whether to rebase and not merge in new changes


### 2025-03-27

**jih2nn** 12:01
Hey <@348512261955911691> I just talked to <@199561711278227457> and we would go with `eip7805_fork_epoch` and `eip7805Timestamp` for the EL. It is the cleanest way as it's completely independent of canonical fork. We can check something like this: `latestFork == forks.eip7805`

I'll be working on this and get back to you once the changes are ready!

**marchhill** 12:06
Ok, I’m thinking I’ll create a separate branch for FOCIL testing based on a Prague release with this 7805 fork. This would be separate from the main FOCIL branch which could be merged into master and enabled in Osaka fork

**jih2nn** 12:13
I'm not sure Nethermind's branch strategy but I do think it shouldn't tied to Osaka unless it becomes SFI for Fusaka.

**marchhill** 12:14
Sorry I meant Amsterdam since this seems more realistic atm

**jih2nn** 12:20
Amsterdam is not in ethereum-genesis-generator yet. What's the clear benefit of using canonical fork instead of eip7805 fork?

**parithosh** 12:38
Yeah please don't pre-schedule features into forks because they seem likely to go in, we've been bitten by this a ton of times and its annoying making a laundry list of releases and dependency updates to change what a fork means 😅

**mehdi.aouadi** 13:06
I noticed there are 16 txs per inclusion list on Dora (from Prysm) is that temporary for testing? Because in Teku we only set `MAX_TRANSACTIONS_PER_INCLUSION_LIST` which is 1 in the spec for now

**nflaig** 13:07
https://discord.com/channels/595666850260713488/1210529202458071050/1332367822390693981 😅

**mehdi.aouadi** 13:13
It's still very confusing. There's a gossip check: https://github.com/ethereum/consensus-specs/blob/ce25da0c50fa5e370f54b13aaeceef5501986209/specs/_features/eip7805/p2p-interface.md?plain=1#L57C83-L57C118 for `MAX_TRANSACTIONS_PER_INCLUSION_LIST` and it's explicitly set in the container definition: https://github.com/ethereum/consensus-specs/blob/ce25da0c50fa5e370f54b13aaeceef5501986209/specs/_features/eip7805/beacon-chain.md?plain=1#L73

**nflaig** 13:22
we don't even have the constant in Lodestar, personally I stopped using the spec as source of truth and just looked at the prysm implementation to check if our implementation is somewhat correct, ie. see our gossip checks https://github.com/ChainSafe/lodestar/pull/7342/files#diff-e111ae6608b5922c7a3bc3a563d7156fec00ba220c51ec66e507a6cbcdd876b4 in case you wanna compare against that.

Now that the spec PR is merged and more people can contribute to it other than Terence and Justin maybe we can get it on par with the implementations cc <@1035747431461167125>

**mehdi.aouadi** 13:24
I'll raise a PR for that then otherwise it will become messy if we rely on the chat history here 😅

**mehdi.aouadi** 13:29
Another question regarding Dora, when I use my local Teku docker images on kurtosis, Dora becomes messy around the FOCIL fork and I see these warnings constantly: `level=warning msg="beacon block stream error: EOF" client=2-geth-teku service=cl-pool` even though Teku is running correctly (publishing blocks and ILs). I'm using `jihoonsg/dora-focil:b6a120f`. Does it need a specific API on the BN or something to work properly?

**jih2nn** 14:03
Did Teku implement IL beacon event?

**mehdi.aouadi** 14:08
Not yet! Must be that then

**mehdi.aouadi** 14:48
FYI, I just raised a spec PR to reuse the existing `MAX_TRANSACTIONS_PER_PAYLOAD` instead of `MAX_TRANSACTIONS_PER_INCLUSION_LIST` https://github.com/ethereum/consensus-specs/pull/4220


### 2025-03-28

**mehdi.aouadi** 09:00
Adding the IL event fixed it, thanks!

**mehdi.aouadi** 09:14
Should/does the EL enforce the `MAX_BYTES_PER_INCLUSION_LIST` limit when serving `engine_getInclusionListV1`?

**jih2nn** 13:55
Yes it does: https://github.com/jihoonsong/go-ethereum/blob/focil/miner/inclusion_list_building.go#L40-L42

**mehdi.aouadi** 17:42
I noticed that Dora breaks when it reaches epoch 2 (happens with Teku and Prysm). I'm still running `jihoonsg/dora-focil:b6a120f`


### 2025-03-29

**nc1234** 01:07
It looks like Prysm is struggling to upgrade state to eip7805
```
time="2025-03-29 00:59:44" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:50" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:50" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:50" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:50" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:56" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:56" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:56" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:06" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:08" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:08" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:08" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:08" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:14" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:14" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:14" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:20" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 01:00:20" level=info msg="Upgraded state to" prefix=state version=eip7805
```

**nc1234** 01:10
```
time="2025-03-29 00:59:44" level=info msg="Finished applying state transition" attestations=1 payloadHash=0xc2abdbc6af76 prefix=blockchain slot=31 syncBitsCount=512 txCount=131
time="2025-03-29 00:59:44" level=info msg="Upgraded state to" prefix=state version=eip7805
time="2025-03-29 00:59:50" level=error msg="could not process new slot" error="0x0000000000000000000000000000000000000000000000000000000000000000: unknown finalized root" prefix=blockchain
time="2025-03-29 00:59:50" level=debug msg="Received block" blockSlot=32 graffiti="4-geth-lodestar" prefix=sync proposerIndex=929 sinceSlotStartTime=135.70893ms validationTime=2.416333ms
time="2025-03-29 00:59:50" level=error msg="Could not handle p2p pubsub" error="failed to validate consensus state transition function: could not execute state transition: could not validate state root, wanted: 0xc614cbdca95a125a8951705d69be55c60a159f96e663b9e6a730d548eefd0fc2, received: 0x04066dc1ecd9b9b48e8380c2e74472170d1d45acc1109adc6586529d9d1f23ab" prefix=sync topic="/eth2/185fc2ce/beacon_block/ssz_snappy"
time="2025-03-29 00:59:50" level=info msg="Upgraded state to" prefix=state version=eip7805
```

**nc1234** 01:39
Wait I just realized I am running an old prysm image. Can you publish a new one with the fix on deposit_requests_start_index?

**jih2nn** 05:09
Here you go! Please note that it successfully upgrades to eip7805 but breaks Dora once it reaches to epoch 2 (the PR is WIP regarding this.)

```
    cl_type: prysm
    cl_image: jihoonsg/prysm-beacon-chain-focil:5b1c9c3
    vc_type: prysm
    vc_image: jihoonsg/prysm-validator-focil:5b1c9c3
```


### 2025-03-31

**jih2nn** 12:25
<@1035747431461167125> I've updated the Prysm PR and am trying the interop between Lodestar and Prysm. The PR is still WIP but now it seems it doesn't have the state root mismatch issue. But Lodestar produces error like attestations publishing error even on Electra:

```
[cl-1-lodestar-geth] Mar-31 11:49:21.383[api]             error: Error publishing attestations slot=9 - submitPoolAttestationsV2 failed with status 400: Error processing attestations
[vc-1-geth-lodestar] PublishError.NoPeersSubscribedToTopic
[vc-1-geth-lodestar] Error: submitPoolAttestationsV2 failed with status 400: Error processing attestations
```

After they enter eip7805, Lodestar also emits error on submitPoolSyncCommitteeSignatures:

```
[cl-1-lodestar-geth] Mar-31 08:27:24.181[api]             error: Error on submitPoolSyncCommitteeSignatures [95] slot=39, validatorIndex=55 - PublishError.NoPeersSubscribedToTopic
[cl-1-lodestar-geth] Error: PublishError.NoPeersSubscribedToTopic
```

It works well in Lodestar only devnet. Prysm's log is slient (but we don't know if Prysm is innocent though.) Any clue? (You can try the latest Prysm image with tag `5b1c9c3`)

**jih2nn** 13:27
Geth is also complaining. I think it's better to wait until the Prysm PR merged and then look into the interop. Sorry for this hassle.

```
[el-1-geth-lodestar] DEBUG[03-31|13:21:57.526] Removing p2p peer                        peercount=1 id=d4314a304f5af022   duration=199.952ms   req=false err="network ID mismatch: 369 (!= 3151908)"

[el-2-geth-prysm] DEBUG[03-31|13:21:23.988] Removing p2p peer                        peercount=1 id=d4b16cb435416741   duration=197.625ms   req=false err="network ID mismatch: 369 (!= 3151908)"
```

**nflaig** 17:04
> After they enter eip7805, Lodestar also emits error on submitPoolSyncCommitteeSignatures:
I think this is related to our electra attestation bug which causes really unstable subnet peers, we haven't updated our focil branch against unstable yet, there should be tons of attestation errors in debug log

I am just wondering, you said after eip7805, so maybe it's something else don't see how it's related to FOCIL changes though, NC will know more

**nc1234** 20:27
For the Electra error, I can't reproduce it on my local machines. Maybe you can give this a try
```
participants:
  - el_type: geth
    el_image: jihoonsg/geth-focil:no-osaka
    el_log_level: debug
    cl_type: prysm
    cl_image: jihoonsg/prysm-beacon-chain-focil:5b1c9c3
    cl_log_level: debug
    vc_type: prysm
    vc_image: jihoonsg/prysm-validator-focil:5b1c9c3
    vc_log_level: debug
    cl_extra_params:
      - --interop-write-ssz-state-transitions
  - el_type: geth
    el_image: jihoonsg/geth-focil:no-osaka
    el_log_level: debug
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil-fdb9dd8
    cl_log_level: debug
    vc_log_level: debug
      - --chain.persistInvalidSszObjects

network_params:
  genesis_delay: 20
  electra_fork_epoch: 0
  eip7805_fork_epoch: 1
  seconds_per_slot: 6
  num_validator_keys_per_node: 256
snooper_enabled: true
additional_services:
  - dora
  - tx_fuzz
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
ethereum_genesis_generator_params:
  image: pk910/dev-images:genesis-generator-electra
```
For eip7805 error related to `NoPeersSubscribedToTopic`, that's a known issue because Lodestar and Prysm rejecting each other's messages and lead to them dropping each other

**nc1234** 21:44
```
time="2025-03-31 21:14:20" level=debug msg="Gossip message was rejected" agent="lodestar/v1.25.0" error="inclusion_list_committee_root does not match the inclusion_list_committee" gossipScore=32.72 multiaddress="/ip4/172.16.0.14/tcp/58098" peerID=16Uiu2HAkuTa4rhVSTJLqRM31p7Nhdvd8uuyma1ji6bmb7pBbs12d prefix=sync topic="/eth2/0b0b2001/inclusion_list/ssz_snappy"
time="2025-03-31 21:14:20" level=debug msg="Gossip message was rejected" agent="lodestar/v1.25.0" error="inclusion_list_committee_root does not match the inclusion_list_committee" gossipScore=32.72 multiaddress="/ip4/172.16.0.14/tcp/58098" peerID=16Uiu2HAkuTa4rhVSTJLqRM31p7Nhdvd8uuyma1ji6bmb7pBbs12d prefix=sync topic="/eth2/0b0b2001/inclusion_list/ssz_snappy"
time="2025-03-31 21:14:20" level=debug msg="Gossip message was rejected" agent="lodestar/v1.25.0" error="inclusion_list_committee_root does not match the inclusion_list_committee" gossipScore=32.72 multiaddress="/ip4/172.16.0.14/tcp/58098" peerID=16Uiu2HAkuTa4rhVSTJLqRM31p7Nhdvd8uuyma1ji6bmb7pBbs12d prefix=sync topic="/eth2/0b0b2001/inclusion_list/ssz_snappy"
```
Lodestar and Prysm rejecting each other's gossip ILs, due to mismatch in ILC root, leading to peer being dropped.

**nc1234** 21:50
<@845691100072509460> I probably need to review Lodestar's ILC and ILC root calculation. Maybe Prysm can log its ILC and ILC root too so I can compare

**nc1234** 23:19
Hmmm looks like I can't get ILC from Prysm. GRpc's `ListValidatorAssignments` is not returning ILC, and beacon api's `getInclusionListCommitteeDuties` is not implemented


### 2025-04-01

**jih2nn** 06:30
Thanks for sharing, yes I could see attestation errors cover the log.

I found it after eip7805 fork but I'm not sure if it always happens after eip7805 fork. I only ran it a couple of times.

**jih2nn** 07:15
hmm.. I couldn't see this log in my machine but either of us shouldn't see this.

FYI, here is how Prysm calculate ILC root:
- https://github.com/prysmaticlabs/prysm/blob/focil/beacon-chain/rpc/prysm/v1alpha1/validator/inclusion_list.go#L41
- https://github.com/prysmaticlabs/prysm/blob/focil/encoding/ssz/htrutils.go#L188

**nc1234** 07:20
Can you somehow log or provide a way (grpc or beacon api) to provide validator indices of ILC? I can’t tell whether calculating the ILC validator indices is wrong, or calculating its root is wrong

**jih2nn** 07:25
Let me make it print a log and publish an image. It's a stopgap but should work for now. (I can implement beacon API but I will be OOO until tomorrow.)

**jih2nn** 07:48
Could you try this one? You should be able to search for ILC root logs with "ILC root". It emits it during when IL committee produces IL and when a validator receives and validates an IL. e.g.,

When producing IL: `[cl-1-prysm-geth] time="2025-04-01 07:44:19" level=info msg="Calculating ILC root committee_size 16 committee [202 129 394 280 149 14 203 447 268 66 148 495 509 498 476 291] slot56" prefix="rpc/validator"`

When validating IL: `[cl-1-prysm-geth] time="2025-04-01 07:42:23" level=info msg="Validating ILC root committee_size 16 committee [309 23 375 361 154 99 347 151 341 86 65 59 125 61 265 164] slot36" prefix=sync`

```
    cl_type: prysm
    cl_image: jihoonsg/prysm-beacon-chain-focil:ilc-root
    vc_type: prysm
    vc_image: jihoonsg/prysm-validator-focil:ilc-root
```

**jih2nn** 07:52
Does the `NoPeersSubscribedToTopic` affect on interop?

**nc1234** 21:25
Yea I think so. It's more a symptom than a cause. Usually it's because two beacon nodes think the other is sending in some garbage so they drop each other on the network

**jih2nn** 21:43
How was it handled in PeerDAS case, if it's resolved?


### 2025-04-02

**nc1234** 05:36
Not a network expert and certainly not a peerdas expert 😅 . As far as I can tell, this is due to p2p downscoring, lead to Lodestar banning Prysm for a certain period of time until Prysm's peer score recovers. Peerdas doesn't modify this part of the protocol

**nc1234** 05:40
Thanks for the log. I observe Lodestar and Prysm calculated different ILC validator indices. I think they have the same shuffling (LS and Prysm agree on the same set of proposer indices) , so they have different dependent root mixed in when calculating ILC. Now the question is what lead to the initial diverge in dependent root.


### 2025-04-03

**jih2nn** 04:29
It's good to see we're keep making a progress. Nice, I can take a look into it in the upcoming days. Please let us know if you find an answer first

**mehdi.aouadi** 13:44
I'm having some issues running kurtosis, looks like something changed in the genesis-generator-electra. Does anyone experienced that too?


### 2025-04-05

**jih2nn** 11:46
<@1035747431461167125>  I believe now we have the first CL interop between Prysm and Lodestar. The issue was Prysm was missing `DOMAIN_IL_COMMITTEE` preset. So Prysm used `0x00000000` instead of `0x0C000000` as a seed value when shuffling validators for IL committee. After adding the preset, it makes progress well and Lodestar doesn't emit ILC root difference error log which was added few days ago.

Kurtosis config: https://github.com/jihoonsong/local-devnet-focil/blob/7affa6e599e32d7189c83e295d72b8170293c5cc/kurtosis/kurtosis.config.registry.interop.yaml
Prysm code: https://github.com/prysmaticlabs/prysm/pull/15088
[attachment: Screenshot_2025-04-05_at_8.33.13_PM.png]

**jih2nn** 11:47
I have few things to share.

One is that we should set `seconds_per_slot: 12` for correct behavior at least for now. (If you set it 6, you can still see the interop works but ILs are empty or become stale.) This is because Prysm uses hard-coded values for IL submission deadline and IL view freeze deadline, which are 8s and 9s respectively. (Haven't checked how Lodestar handles this.) We agreed to make them relative to `seconds_per_slot` but then I think the spec should specify how the relative calculation works?

Second is that Dora works as expected but it's a bit unstable when you click IL tab. Sometimes it flickers and doesn't show any IL txs, making you click another tab and then re-click IL tab. It's a known issue but has low priority imo. I'll be working on other issues but if you can't stand it anymore, please let me know 🙂

**nflaig** 15:36
Regarding your first question, in Lodestar we have those values as part of config (as per spec) but we cannot derive them from `SECONDS_PER_SLOT` in that case, although you could easily adapt them via config, so let's say you change `SECONDS_PER_SLOT` to 6 then you could separately set `VIEW_FREEZE_DEADLINE` to 5 (based on formula `SECONDS_PER_SLOT * 2 // 3 + 1`), and the fractions of second per slot are already defined in the spec, eg. see [VIEW_FREEZE_DEADLINE](https://github.com/ethereum/consensus-specs/pull/4003/files#diff-26426b9b899404021b0ddbc114d42e93a98ebf34b93b4d2b7c8175180599b6a2R32), also see previous discussion [here](https://github.com/ethereum/consensus-specs/pull/4003#discussion_r1920541508). But yeah, I already hinted at this during the last call, we should "inline" the calculation and move those out of the config to not rely on manual config overrides, also this makes it much simpler for chains like Gnosis which already overrides `SECONDS_PER_SLOT` and uses a different value than mainnet config.

**nc1234** 17:34
That’s good news thanks for the hard work🎉


### 2025-04-07

**jih2nn** 03:35
Right, thanks for the answer! It turned out that I was looking an old version. I've updated Prysm to calculate IL submission and view free deadline relative to `seconds_per_slot`. Anyone wants to try it out could use this [Kurtosis config](https://github.com/jihoonsong/local-devnet-focil/blob/7affa6e599e32d7189c83e295d72b8170293c5cc/kurtosis/kurtosis.config.registry.interop.yaml).

**jih2nn** 03:36
However, it seems Lodestar often times doesn't produce IL when I set `seconds_per_slot` to 6. cc <@1035747431461167125>

**jih2nn** 03:36
After the recent update, Dora turns to show blank slot panel like this after few seconds. It's a bit annoying as I have to refresh the page to see the progress. Is this a feature? <@199561711278227457>
[attachment: Screenshot_2025-04-07_at_12.28.39_PM.png]

**nc1234** 04:06
Right, we currently hard code ILC to call EL getInclusionList 5s after receiving the block. So there might be a chance it broadcasted too slow. The 5s hack was due to previously lodestar called EL too soon and EL returned empty IL. I’ll see how I should adjust this

**jih2nn** 04:16
In Prysm, setting it submission deadline - 1 works. i.e., seconds_per_slot * 2 // 3 - 1. Perhaps you might want to try this out? I'll be investigating the geth issue this week btw

**0xunclebill** 04:19
Am I right in understanding that we're treating eip7805_fork as a "real fork" with its own fork digest?

I was hoping we'd handle it the same as with the PeerDAS POC where it just had an activation epoch, but isn't actually treated as a distinct fork. 

since we have no beacon block/state changes, it seems like an activation epoch is all we'd really need.

**terencechain** 04:24
+1. Just an activation epoch change will be my preference. Keep this minimal

**jih2nn** 04:28
I'm also of the opinion that it's better to be more or less an activation epoch. No metadata change, etc. Relevant discussion: https://discord.com/channels/595666850260713488/1355235673417973770/1356317282720026724. We could talk about this in the upcoming breakout, if that helps.

**0xunclebill** 04:33
ah okay, I missed this discussion. For Lighthouse, if we treat it as an activation epoch it saves us from having to write a ton of boilerplate (or some hacks to enable the transient eip7805 fork). But yeah we can chat more at the upcoming breakout, thanks!

**jih2nn** 04:34
I was told by <@363800010518822915>  that that holds true for Prysm, too. Yes it would be nice to talk about this in the breakout, thank you!

**nc1234** 04:39
I think eip7805 poc in general is mirroring eip7732 poc. I see in Kurtosis's code, eip7805 and eip7732 are both defined in the same place. And also for now yes, there is no block/state change, but nothing in focil design is set in stone yet. Moving to a activation epoch approach will limit us in exchange for easier implementation for now (which Prysm and Lodestar have already accomplished)

**0xunclebill** 04:53
fair enough. on our end, its about 2k lines of boilerplate to support the eip7805 fork, or alternatively some hacks which i've spent some time trying to get working with no success as of yet. 

so yeah i'm a big proponent of the activation epoch  but I may be a bit biased.

fwiw, if the plan is to keep inclusion lists ephemeral and not store them on chain, i think its a relatively safe assumption that the activation epoch is all we'll need.

**jih2nn** 05:01
Not storing IL onchain is to prevent free DA. So I think this wouldn't change unless we find a good reason to store it along with free DA prevention mechanism.

**nflaig** 07:57
Not sure it's a good idea to draw a line based on "since we have no beacon block/state changes", there are many other parts that are fork-based, just a few examples
- new containers use fork as namespace
- subscribing to new gossip topic
- calling new engine api method
- checking new spec constants
- spec test iterator (curious if you could run spec tests if you do that)
Now we could hack the code to use `epoch` instead of fork sequence in those places but that gets us further away from the final implementation. I think in Lodestar we could use the same `fork_version` as electra so this might fix interop issues but as general design this doesn't seem ideal just to safe some boilerplate, maybe I am biased as well because in Lodestar, it's just ~200 LoC to add a new fork but it's actually good boilerplate as it keeps a clean separation of new code and doesn't squeeze in FOCIL stuff into electra.

Based on the BPO "fork" discussion, this is likely gonna be a big issue for Nimbus so I would probably let them chime in.

**soispoke** 13:29
For **FOCIL breakout session #8**, we will have 2 presentations tomorrow at 2pm UTC:
- <@981249983196041218> on IncluderSelect
- <@1196861125267030038> on zkFOCIL

agenda: https://github.com/ethereum/pm/issues/1435
announcement: https://x.com/soispoke/status/1909235992915063181


### 2025-04-08

**poojaranjan** 15:06
Recording: https://youtube.com/live/JKkkvq9ToUc?feature=share
X stream: https://x.com/i/broadcasts/1kvJpylvXpmxE

**jih2nn** 15:13
<@348512261955911691> You can add this to your Kurtosis config and the EL should have an access to eip7805 fork timestamp.
```
ethereum_genesis_generator_params:
  image: jihoonsg/ethereum-genesis-generator:57529e3
```

**marchhill** 15:23
cool, will try it ty


### 2025-04-10

**jih2nn** 07:45
Summary of breakout #8: https://github.com/ethereum/pm/issues/1435#issuecomment-2791712894
Shorter summary of breakout #8: https://x.com/jih2nn/status/1910237451874136348

**mehdi.aouadi** 10:30
Teku joined the interop party and is progressing with Lodestar. You can now use the `ethpandaops/teku:focil` docker image in the kurtosis config
Teku <> Lodestar interop works well and the chain keeps progressing
Teku <> Prysm still needs some debugging since the nodes fork away when FOCIL activates (Looks like Prysm looses its Teku peers for some reason).
**By the way, an issue in Dora has been fixed and we can now set the correct fork `eip7805` in both the `Eth-Consensus-Version` header and the `version` metadata of the eip7805 fork objects. They will be handled correctly**
For Lodestar, imu this is not required anymore: https://github.com/ChainSafe/lodestar/pull/7342/files#diff-fa555ece31de8c0c754fb0a6cc6b520d43fc0048dc2d55f54471568223cf686eR147
Prysm sets `electra` in both and that could be updated so we can have the same responses from all the clients
[attachment: Screenshot_2025-04-09_at_17.35.00.png]
[attachment: focil-teku-lodestar.yaml]

**soispoke** 10:30
amazing!

**jih2nn** 12:16
During the breakout #8, we had a discussion about the activation epoch approach versus the custom fork approach. The sentiment leaned toward to the custom fork as most of clients already implemented it albeit it comes with boilerplate code. Also, we wanted to have some input from Nimbus as it seems they had trouble with the activation epoch during BPO.

<@785811170387951616> from Nimbus and I had a chat. I was told that the activation epoch approach is tricker for Nimbus. Since FOCIL doesn't change block and state, Nimbus could just change version and epoch of Fulu fork, which they already have, and then use it for eip7805 fork. This would be 1 line of code for them.

(FYI, Nimbus hasn't started FOCIL and is currently busy with PeerDAS.)

Although it's cumbersome to implement custom fork for some clients, given that most of CL clients have already implemented or prefer custom fork, it seems going with the custom fork would be better. I'm sorry that no decision satisfies everyone.

Here is my two cents. I think this is partly coming from path dependency as FOCIL started with eip7805 fork following what ePBS folks did with eip7732 fork, AFAIK. Unfortunately, it seems there is no silver bullet, so it would boil down to trade-offs and reaching a consensus across client teams. In future, we can decide which approach to take after laying out the trade-offs, e.g., whether block and state change, along with the amount of boilerplate depending on client's implementation, etc.

Please share your thoughts, if any 🙂


### 2025-04-11

**nc1234** 04:23
Amazing! Thanks for pointing out the Dora change will update accordingly 🙂

**mehdi.aouadi** 09:59
Is there a reason why we added to the network configs these 3 parameters only https://github.com/ethereum/consensus-specs/blob/372e9e0ca53c066bee008f6fcb66ae1f94204ad0/configs/minimal.yaml#L182 and not `INCLUSION_LIST_COMMITTEE_SIZE`, `MAX_TRANSACTIONS_PER_INCLUSION_LIST`, `MAX_REQUEST_INCLUSION_LIST`and `MAX_BYTES_PER_INCLUSION_LIST`?

**mehdi.aouadi** 14:42
Few questions regarding the block production workflow since we have the `engine_updatePayloadWithInclusionListV1`. Does that mean that the CL <> EL interaction when we're proposing would now become: `engine_forkChoiceUpdated` (the EL starts preparing the payload and returns a payloadId) -> `engine_updatePayloadWithInclusionListV1` (called at slot - 1s with the payloadId we got and the IL transactions so the EL updates the payload accordingly) -> `engine_getPayload` to retrieve the final execution payload from the EL? Should the `engine_getPayload` be called immediately after the `engine_updatePayloadWithInclusionListV1`? What are the current implementations?

**jih2nn** 15:49
Yes that's the flow how Prysm and Lodestar deal with it. The reason why we have `engine_updatePayloadWithInclusionListV1` is because it's easier to implement and we didn't know if people like overloading payloadAttribute when calling forkchoiceUpdated. After more core devs onboard and if we come to a conclusion that using forkchoiceUpdated is better, it can be changed.

Prysm calls getPayload at 0 seconds into the slot, if I'm not mistaken, so it's one second after `engine_updatePayloadWithInclusionListV1` call. I guess when to call getPayload may vary depending on clients.

It's a different issue but currently, calling `engine_updatePayloadWithInclusionListV1` immediately after `engine_forkChoiceUpdated` call seems yields mostly empty IL when it shouldn't. I was investigating this few weeks ago but have been working on other commitments so need more time to find out why. In the same vein, I think you should be safe to call getPayload immediately after but maybe Geth complains for some reason, I haven't tried it. If you try it, please let us know if it works.

**jih2nn** 15:50
Perhaps <@363800010518822915> or <@592004585506340885> can give an answer?

**jtraglia** 16:22
So most likely, we forgot to add `MAX_REQUEST_INCLUSION_LIST` and `MAX_BYTES_PER_INCLUSION_LIST` to the config. But these (`DOMAIN_INCLUSION_LIST_COMMITTEE`, `INCLUSION_LIST_COMMITTEE_SIZE`, `MAX_TRANSACTIONS_PER_INCLUSION_LIST`) belong in the presets. Currently, there isn't an eip7805 presets file. We need to make a new [`presets/mainnet/eip7805.yaml`](https://github.com/ethereum/consensus-specs/tree/dev/presets/mainnet) and [`presets/minimal/eip7805.yaml`](https://github.com/ethereum/consensus-specs/tree/dev/presets/minimal) with those.

**jtraglia** 16:23
If one of you could make a PR with that, I'd be happy to get that merged.

**mehdi.aouadi** 16:25
Noted, I'll raise a PR for that. Thanks

**mehdi.aouadi** 16:26
Just wanted to make sure there isn't a reason why we did it that way initially...

**jtraglia** 16:27
Thanks. I'm not 100% sure but probably not 😅


### 2025-04-12

**potuz** 09:20
My guess is that those were already part of 7549 <@592004585506340885> <@993802539856314398>

**mehdi.aouadi** 13:20
wdym? you're talking about the config params right? I don't see any link with eip7549 which is already merged in electra

**potuz** 13:22
Ah sorry too many similar numbers, 7547 had the same configs

**mehdi.aouadi** 13:29
I'll never forget what 7549 is 😄  So you're referring to the "old" focil spec https://github.com/ethereum/consensus-specs/pull/3617. Even there, they're not added to the config and I guess we will close that PR since we've already merged the most recent spec https://github.com/ethereum/consensus-specs/pull/4003

**potuz** 20:33
Yeah that PR should be closed indeed


### 2025-04-18

**jih2nn** 15:21
<@586161934425128960> I've checked Geth code to see if there is any problem that makes it returns an empty list right after calling forkchoiceUpdated when it shouldn't. I think it's just because the mempool was literally empty. We were using tx_fuzz to fill the mempool and it sends a batch of transactions [every seconds_per_slot](https://github.com/MariusVanDerWijden/tx-fuzz/blob/master/cmd/livefuzzer/main.go#L110) with [10 milliseconds interval](https://github.com/MariusVanDerWijden/tx-fuzz/blob/master/spammer/basic.go#L50) between each transactions. If the GetInclusionList call right after forkchoiceUpdated happens slightly before this action, Geth has no choice but to return an empty list. I think this is a timing issue because I was seldomly able to see a non-empty list is returned.

Surprisingly, I realized we were not using spamoor. Here is an example [Kurtosis config](https://github.com/jihoonsong/local-devnet-focil/blob/3947dfb5eb94f23e7c45867fa30ae84ee60017b2/kurtosis/kurtosis.config.registry.interop.yaml) that uses spamoor to feed the mempool for most of slots. When I modified Prysm to call GetInclusionList right after it gets response from forkchoiceUpdated and ran it with this config, I could see Geth returns non-empty ILs. Please check it if it works with Lodestar as well and let me know if there is any problem.

Sorry for this late answer but I hope it helps 🙂

**nc1234** 22:13
I have removed the forced delay call to Geth, and it works fine with the config that uses spamoor👍

**nc1234** 22:14
Will post the new image when it's ready


### 2025-04-19

**nc1234** 01:06
`ethpandaops/lodestar:focil`

**nflaig** 01:09
btw this image is build automatically since https://github.com/ethpandaops/eth-client-docker-image-builder/pull/225

**nflaig** 01:10
but we should consider removing that since we have the `/build` command now


### 2025-04-21

**sibkatya** 13:19
PeerDAS calls have been moved to FOCIL time. Now they are overlapping. <@725415098331430932> can we somehow avoid it?

**soispoke** 13:21
ah yeah that's unfortunate, will get back to you on this but let's keep at least the one tomorrow as originally planned


### 2025-04-22

**mehdi.aouadi** 13:14
Hi, does the `engine_updatePayloadWithInclusionListV1` return the same `payloadId` returned by the `engine_forkChoiceUpdated` called before during the same slot or a new one?!

**poojaranjan** 14:57
**FOCIL Breakout #9**
YouTube: https://youtube.com/live/-0lHeun9Ems?feature=share
X: https://x.com/i/broadcasts/1jMJgkrlAmbJL

**jih2nn** 14:58
Yes it's the same. The only reason I make it return `payloadId` is I wasn't sure if there is an EL client that takes IL into account when calculating `payloadId`. Relevant discussion: https://discord.com/channels/595666850260713488/1210529202458071050/1329845205901377639


### 2025-04-23

**mehdi.aouadi** 19:41
Update: The committee root calculation issue in Teku is fixed and the interop now works for all three clients Teku <> Prysm <> Lodestar. A new Teku docker image has been published `ethpandaops/teku:focil`
[attachment: Screenshot_2025-04-23_at_21.37.27.png]


### 2025-04-24

**marchhill** 12:51
Hey <@725415098331430932> would be interested to see some presentations on the interaction between FOCIL and delayed execution/ ePBS in a future breakout. Presentations have been great so far:)

**soispoke** 14:28
got it, will try to make it happen! I think <@363800010518822915> had some write ups on this, and <@1126229231572094976> as well?


### 2025-04-25

**jih2nn** 11:50
Summary of breakout #9: https://github.com/ethereum/pm/issues/1493#issuecomment-2830108414
Shorter summary of breakout #9: https://x.com/jih2nn/status/1915735135380709531

**boma_naps** 20:16
I’m currently working on a tool to highlight transactions that were part of the FOCIL in Ethereum blocks, using the engine_getInclusionList endpoint from the Engine API. The goal is to compare the inclusion list with actual block contents and visualize the transactions that were mandatorily included by the proposer.

As part of this, I’m reaching out to check whether there has been any implementation of the engine_getInclusionList endpoint on any client. Specifically:

    Has a PR been opened or merged for this endpoint?

    If yes, could you share the PR link or branch name?

    Are there any available testnet/devnet RPC URLs where this implementation can be tested?


### 2025-04-26

**jih2nn** 07:26
The desired outcome is a slot-by-slot comparison of transactions in ILs and in the block. So you want to know the ILs proposed by IL committee members per slot. To that end, you could use [beacon API](https://github.com/ensi321/beacon-APIs/blob/focil/apis/eventstream/index.yaml#L156-L160) that emits an event whenever a valid IL is received. All CL clients (Prysm, Lodestar, Teku and Lighthouse) have implemented this and Dora uses it to show ILs per slot.

`engine_getInclusionList` will give you an IL which is a separate one from those ILs produced by IL commitee members and hence it's likely to have different content.

You can use this [Kurtosis config](https://github.com/jihoonsong/local-devnet-focil/blob/fafd0463b19e80318ad4b156ec1b723f5cb17422/kurtosis/kurtosis.config.registry.interop.yaml) to run a local devnet of Prysm, Lodestar and Teku, which of each is paired with Geth.

**boma_naps** 08:10
Alright thank you


### 2025-04-28

**nero_eth** 06:48
oh you tagged the wrong account (also mine but not used) 😄
Happy to chat about delayed exec + FOCIL. Feel free to put it on the agenda for the 6th of May.
Together with Franceso, we've been summarizing the design space here:
https://hackmd.io/@Nerolation/BkdlrYGyll
Any feedback is welcome 🙂

**soispoke** 07:09
ah my bad, and great thanks! will DM you for the presentation and give feedback

**terencechain** 13:48
<@755590043632140352> can talk about focil with eip7732 if we plan this <@725415098331430932>

**soispoke** 21:03
Amazing, yes that would be great!


### 2025-04-29

**mehdi.aouadi** 15:44
Regarding the `InclusionListByCommitteeIndices` RPC method https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7805/p2p-interface.md#the-reqresp-domain I'm thinking we could serve it using the `Store` since we cache the ILs there. But in the current spec we cache the non signed InclusionList objects: https://github.com/ethereum/consensus-specs/blob/85e6451072531b6bc00a66e301f0636711f2886c/specs/_features/eip7805/fork-choice.md?plain=1#L196. I'm thinking we could cache the SignedInclusionList objects instead and serve the RPC requests from the store. Any thoughts about that?

**terencechain** 15:47
Makes sense, but isn't this more of a client implementation detail? Traditionally, the P2P spec doesn't rely on helpers from the fork choice spec, so it doesn't really make sense to alter the fork choice spec just so the P2P spec can reference it. No strong opinion though.

**mehdi.aouadi** 16:05
I agree that it's an implementation detail (in the current Teku implementation, I ended up having a separate cache for the RPC requests with the signed ILs which is not ideal) and that the fork choice spec doesn't require the signature but that would make the implementation cleaner imo. Curious to know how other clients serve the signed ILs...


### 2025-04-30

**jih2nn** 04:41
In current version of FOCIL, we don't support blob transactions. Should we add a rule that checks if there is no blob transactions in the ILs to the P2P validation?

**terencechain** 04:51
To the CL, transaction content is just opaque bytes, it can't tell whether it is a blob tx or not
But the EL can. If an IL transaction includes a type 3 tx, the EL should skip it
We can amend this behavior in the execution layer spec or the EIP

**jih2nn** 05:00
Let me add this to execution-api. Thanks!

**soispoke** 14:47
just flagging Vitalik's latest post as it mentions FOCIL a lot, in case you guys have thoughts https://ethereum-magicians.org/t/formalizing-decentralization-goals-in-the-context-of-larger-l1-gaslimits-and-2020s-era-tech/23942


### 2025-05-02

**soispoke** 08:47
Next breakout session (#10) we will have two presentations:
- <@792404665068158998> on FOCIL <> Delayed Execution
- <@755590043632140352> on FOCIL <> ePBS


### 2025-05-05

**nero_eth** 14:39
Francesco and me summarized the delayed exec design space here:
https://ethresear.ch/t/delayed-execution-and-free-da/22265

Since there are some interactions with FOCIL, I'm dropping it here!
As always, feedback very much appreciated!


### 2025-05-06

**soispoke** 12:49
Going live in 1 hour and 11 minutes

**poojaranjan** 14:43
**FOCIL Breakout 10**
YT: https://www.youtube.com/live/mSHo8gQ97v4
X: https://x.com/i/broadcasts/1MnxnwrDMaNKO

**potuz** 15:01
Ohh shit I got the UTC meeting wrong by 1 hour

**potuz** 15:02
I told <@725415098331430932> that I would be late for lecture, but I got it wrong by one hour

**potuz** 15:02
I sincerely apologize I had even prepared three silly slides

**potuz** 15:02
worst part is that I ended my lecture early for this 😦

**potuz** 15:03
I do apologize, in fact if the time is this I can never make it at this time

**soispoke** 15:04
no worries at all!

**soispoke** 15:04
ah that's too bad

**potuz** 15:05
Apologies, when I told you I would be late was cause I would cut my lecture short, and I did, thinking that was making it just a few minutes late

**potuz** 15:05
but didn't realize this thing happened an hour before

**potuz** 15:05
I am really sorry

**potuz** 15:06
I wanted to show that FOCIL is a very simple change to ePBS with <@917367578966523934> ideas

**potuz** 15:07
Well, Anders and <@520034910149410861>'s ideas

**soispoke** 15:11
are you referring to this post? https://ethresear.ch/t/auditable-builder-bids-with-optimistic-attestations-in-epbs/22224

**potuz** 15:11
yes

**potuz** 15:18
Anyway, I'm truly stupid for mixing the times, but here's a TL;DR of what I wanted to say. 

The cons: 
- both EIPs interact, that makes testing more complicated cause they can't be tested in isolation
- FOCIL is a little bit worse since the payload IL satisfaction is not checked until the next slot. 
- FOCIL is a little bit worse in that the payload arrives later, so IL committee members have less time to include txs. 

The pros:
- ePBS has no changes whatsoever in its good properties: timeliness for execution and propagation of blobs/blocks is still several times the current times. 
- FOCIL complications mentioned above are really minor: attesters of slot N optimistically vote for the IL satisfaction before seeing the payload. The proposer of N+1 can simply reorg the payload if it didn´t  satisfy it, attesters of N+1 enforce that the payload is reorged if it didn't satisfy the IL. 

The mechanism (here's where <@917367578966523934>'s post is relevant):

The only change is minor, the builder includes in the bid a bitlist of which committee members' ILs are included. Attesters see this bid early in their CL block, so they attest only if those bits are consistent with their view. That is, if the payload doesn't even promise to satisfy an IL, the attesters will not even vote for a CL block that commits to that payload. Later when the payload is revealed, the proposer of the next slot enforces that the IL that was promissed is actually satisfied. The attesters of the next slot will support the proposer's decision. 

In short: simply including the bitlist in the bid is all the change

**potuz** 15:18
Again I'm deeply sorry, I got the GMT conversion wrong, this semester I teach at this time until end of June.

**bridge-bot** 15:26
<fradamt> Is there any difference with this? https://hackmd.io/UX7Vhsv8RTy8I49Uxez3Ng#IL-enforcement

**potuz** 15:26
yes, left a comment in that doc: the difference is in the AC, the PTC does not need to do anything to accomodate FOCIL

**potuz** 15:27
it's left to the attesters of the CL block

**potuz** 15:28
so the payload gets optimistically voted early on by the full committee, and the CL block is reorged early if it includes a censoring payload even though the payload is not seen

**potuz** 15:28
No changes to forkchoice whatsoever either

**terencechain** 16:33
I think with Anders’ proposal, we want to add one more field to the `ExecutionPayloadHeader`, which is `gas_used`. It already includes `gas_limit`, which is useful, but we need `gas_used` to support optimistic attestations, specifically for the case where the builder claims the block will be full and IL transactions could not be sufficiently included

**potuz** 16:49
why is this useful? if the block is full the builder can still add the bits and claim the ILs were satisfied

**terencechain** 16:52
Oh I see. IL bits just mean that the IL txs have been "considered". Not necessaily mean ILs are "included"

**potuz** 16:52
They are "satisfied"

**potuz** 16:52
not necessarily included

**terencechain** 16:53
Neat. Anders idea really makes this nice

**anderselowsson** 18:41
We can frame ABBs as combining two different ideas from Francesco, optimistic attestations (proposed in a delayed execution setting) and an IL bitfield (previously proposed for the AC). These two concepts are applied in the ePBS setting for the attesters of block n.

Optimistic attestations seem particularly suitable for ePBS with ABBs, because empty blocks already exist as a concept. In the delayed execution setting, the next proposer must reorg an optimistically attested to block that turns out to be invalid upon execution, and complications follow. In ePBS, the proposer will simply build on the empty block if it turns out that the builder did not adhere to the stipulation in the ABB upon execution, then counting previous attestations as votes for empty.

**terencechain** 21:52
I just rebased prysm focil branch against latest develop. Everything should be up to date now


### 2025-05-08

**jih2nn** 18:01
Summary of breakout #10: https://github.com/ethereum/pm/issues/1523#issuecomment-2863738615
Shorter summary of breakout #10: https://x.com/jih2nn/status/1920539090035892672

**jacobkaufmann** 18:55
opened a PR in `ethereum/execution-specs` for focil. it currently contains a lot of the boilerplate for the new osaka fork, but that will only remain until there is a `forks/osaka` branch and then we will rebase.

you can find the changes for focil in `src/ethereum/osaka/fork.py` and function name `validate_inclusion_list`, which is called inside `apply_body`

**nero_eth** 19:47
optimistic attesting comes with complicated fork-choice modifications. Maybe this doesn't make much of a difference when thinking of ePBS x FOCIL since there's already a new modified fork-choice rule, but for delayed execution, it was not really considered because of fork choice complexities that come from potentially keeping invalid blocks in the store.
I still think the bitlist solution, with the lists in the block, is way cleaner and simpler here.

**anderselowsson** 20:05
Ah yes, I am totally open to the idea that delayed execution will have other ways for integrating with FOCIL that are good. I was just coming from your recent ethresearch post that discusses optimistic attestations as one of the options, and wanted to offer a comparison to ePBS there. What are you referring to with the bitlist in the block?

**potuz** 20:05
Forkchoice does not change at all

**potuz** 20:06
In the sense that Forkchoice of ePBS + FOCIL = Forkchoice of ePBS

**nero_eth** 20:07
Yeah, this was my sense! Gotcha

**potuz** 20:09
Forkchoice of ePBS is not much changed from today though: it's minimal with the allowances for empty blocks

**nero_eth** 20:11
let me look it up, it was a hackmd by francesco
edit: sorry couldn't find it but in short:
The proposer includes a bitlist indicating which IL committee members had their ILs considered. Also in block n, attesters verify that the appropriate transactions were "considered." This verification does not require execution; if all IL transactions were considered, the block is deemed "valid enough to attest to."

**potuz** 20:33
Francesco had this but on the payload and the AC had that evaluation. What Anders' realized (or rather I with Ander's idea for something very similar) is that the builder can include these in the bid itself, so attesters, and not the AC can immediately vote

**anderselowsson** 20:34
Are we in the ePBS or delayed execution setting here? Perhaps you are referring to the mechanism where the AC votes on the bitfield? https://hackmd.io/UX7Vhsv8RTy8I49Uxez3Ng#Fork-choice

The post on ABBs outlines the similarities and makes a small comparison.

**potuz** 20:34
So delayed execution could in principle use the exact same mechanism of adding the bitlist to the block

**potuz** 20:36
the problem with delayed execution is that the payload is committed so if the bitlist is not fullfiled the situation is much more dire than in ePBS

**potuz** 20:37
and that's why its more complicated to make it work cleanly


### 2025-05-09

**jih2nn** 02:31
Great work, I've left a comment. I think we should revisit this PR and merge it or something: https://github.com/ethereum/EIPs/pull/9381


### 2025-05-15

**ndeto.eth** 07:04
Hi everyone. I'm currently working on this mempool visualizer https://github.com/punkhazardlabs/txpool-viz which includes FOCIL visualization. Looking forward to working on this EIP more with everyone

**jtraglia** 13:53
Just a heads up, I've made a PR to enable reference tests for EIP-7805.
https://github.com/ethereum/consensus-specs/pull/4319

**jih2nn** 14:26
Nice! I have nearly the same changes including fixing the indentation in the Makefile lol

On top of it, I've added unit tests and am working on fork-choice stuff. Will raise a PR when it's done.

**jtraglia** 14:37
Awesome thanks! Happy to get those tests in before the upcoming release on Tuesday.


### 2025-05-16

**jochembrouwer** 21:24
I have some questions regarding FOCIL https://eips.ethereum.org/EIPS/eip-7805. Sorry if I've completely misunderstood some things. But here are some thoughts:

Currently the EL has to do this (excerpt)

```
1. Check whether T is present in B. If T is present, then jump to the next transaction, else continue with next step.

2. Validate T against S.

If T is invalid, then continue to the next transaction.

If T is valid, terminate process and assert block B as invalid.

1. Execute T on state S. Assert that the execution of T fails.
```

I don't understand the last rule. When is this checked? Seems that previously it is checked either T is invalid or T is valid (then the block is invalid). So when is this checked? And why is it checked that the execution of T fails? This still means I have executed my tx, plus I have done a change to the state (bumped nonce of EOA and paid gas). So that means T is valid and thus B is invalid? Even if T fails after executing it?

----

It seems to me that we do not want to execute the IL txs (only check the validity by nonce/balance). So maybe the final rule should be removed?

---- 

There is a cap on the IL list of 8 KiB, which thus means that txs > 8 KiB can be censored. What does this mean? In order to ensure one cannot get censored, it would thus mean the feature we are trying to use fits in a tx <= 8 KiB?

----

It is not entirely clear to me (after reading the EIP a few times) how the IL propagation works. Am I correct that: every IL members can send two ILs (this would be then for slot `N` and slot `N+1`), but these ILs cannot be different (except slot number (?)). So therefore it is possible that the IL lives for block `B` but also for block `B + 1`?

I can see how this makes censorship harder, but a block builder could simply ensure that IL rules are satisfied by just ensuring that the block is full by sending a tx with the gasLimit the current gasLeft of the block and then triggering an INVALID (burning all gas)

**anderselowsson** 21:56
> There is a cap on the IL list of 8 KiB, which thus means that txs > 8 KiB can be censored. What does this mean?

If you have a tx with a raw size bigger than 8 KiB, you cannot use the FOCIL services  for censorship resistance on that tx

> It is not entirely clear to me (after reading the EIP a few times) how the IL propagation works. Am I correct that: every IL members can send two ILs (this would be then for slot N and slot N+1), but these ILs cannot be different (except slot number (?)).

Every IL member sends 1 IL. If they send 2, it means they have equivocated. The 2 ILs must then still be propagated, to ensure that everyone is aware of the equivocation, such that both ILs can be ignored.

**jochembrouwer** 23:14
Ahhhh ok gotcha, indeed propagate the second IL too to make others aware of the two different ILs 😄 👍


### 2025-05-17

**jochembrouwer** 00:54
To check my understanding: am I correct that the IL for slot N (block B) consists of the ILs broadcasted during slot N-1 and slot N-2? I see that those are valid to be broadcasted over the P2P network. But it is unclear to me if the IL "cache" would consist also of even older ILs (of older slots?).

**jochembrouwer** 01:00
I can see how this "force inclusion" could help against censorship, but if a large part of block builders actively reject censored transactions this would thus also mean that the ILs (if my assumption that these consists over the ILs broadcasted over the last 2 slots and not taking into account older ones) consisting of this actively censored transaction need to be created for each slot. If large parts of proposers actively censor these, then they will not include those in the IL.

If those are actively being censored, then block builders could aggressively start to fill blocks in order to ensure that there is not enough gas left for the censored transaction to be added to the block (thus passing the IL inclusion rule)

If this is not possible (mempool is empty, or it is somehow very hard to choose a subset of the mempool to reach a certain cumulative gas used in the block such that the tx cannot enter) then the actively censoring builders could also inject their own transaction to fill this "missing" gas. They will have to burn the `baseFee * gas` (cost of actively censoring - which might be funded from priority fees so this would not yield a net negative cost).

Is it also considered that ILs could be used to "force-push" transactions of themselves by pushing txs with 0 priority fee? Especially simple eth transfers have the smallest gas limit necessary, so these would be picked (forcefully) more often than more complex transactions (those who execute code), since it could be that such tx can fit in the block (and thus must do so) and more complex transactions cannot. Especially censored transactions which are complex (high gas limit) might thus still be troubled to get included 🤔

**jochembrouwer** 01:01
It's also likely that I miss a key point of the EIP, I got the feeling I'm missing something obvious here 😅

**jochembrouwer** 04:51
Upon reading some more on past research it seems like these points have already been noted, so I'm just "behind" on reading the past discussions 🙂 But if anyone has a good pointer or a "gotcha" let me know 🙂

**jih2nn** 14:26
> To check my understanding: am I correct that the IL for slot N (block B) consists of the ILs broadcasted during slot N-1 and slot N-2? I see that those are valid to be broadcasted over the P2P network. But it is unclear to me if the IL "cache" would consist also of even older ILs (of older slots?).

FOCIL has the `same-slot` property: `With FOCIL running in parallel with the block building process for slot N+1 during slot N, the constraints imposed on block B for slot N+1 can include transactions submitted during slot N.`.

By design, IL committee members for slot N should broadcast their ILs in slot N-1 (more precisely, before 8 seconds into the slot N-1), and these ILs should be considered when a block for slot N is being built.

**jih2nn** 14:27
> Is it also considered that ILs could be used to "force-push" transactions of themselves by pushing txs with 0 priority fee?

There was a concern that what if ILs become a vehicle for MEV. We couldn't find a meaningful scenario of such cases and the friction to create a market seems bigger than the benefits of having such market. The intuition is, if you were to ask IL committee members to include your transactions, why don't you just talk to a proposer directly.

> the actively censoring builders could also inject their own transaction to fill this "missing" gas.

A censoring builder could ignore ILs by simply missing a slot, or filling a block to the full as you mentioned. EIP-1559 makes it difficult for the latter to sustained.

**jih2nn** 14:27
FOCIL allows more diverse participants to have a say in the block content, which will give us better censorship resistance.

There are 16 IL committee members per slot. Assuming there are 6% solo stakers, the chance of having at least one solo staker in each IL committee is roughly 63%. To put it in different ways,

- A solo staker becomes a block proposer by every roughly 17 slots. (1/0.06 ⋍ 16.67)
- A solo staker becomes an IL committee member by every roughly 2 slots. (1/0.63 ⋍ 1.59)
- With FOCIL, solo stakers can take part in deciding block content 10.5 times more.

FOCIL makes small operators relatively larger in the censorship resistance service: https://x.com/barnabemonnot/status/1886804038395502666

**jih2nn** 14:27
Also, currently, Ethereum's censorship resistance relies on small operators' altruistim. FOCIL alleviates that burden: https://x.com/adietrichs/status/1892951240524403089

**jih2nn** 14:27
While FOCIL's main focus is to uphold Ethereum's censorship resistance, its properties could be leveraged for scaling L1. <@486501030046203915>  and many other researchers and developers explored it quite extensively.

- [Decoupling throughput from local building](https://ethresear.ch/t/decoupling-throughput-from-local-building/22004)
- [Paths to SSF revisited](https://ethresear.ch/t/paths-to-ssf-revisited/22052)
- [Protocol Research Call 1](https://www.youtube.com/watch?v=m5HFO4DYckQ)

**jih2nn** 14:28
Here are FOCIL website, EIP and specs:

FOCIL website: https://meetfocil.eth.limo/

EIP: https://eips.ethereum.org/EIPS/eip-7805
Consensus specs: https://ethereum.github.io/consensus-specs/specs/_features/eip7805/beacon-chain/
Execution APIs: https://github.com/ethereum/execution-apis/pull/609

**jih2nn** 14:28
Sometimes, or many times, reading code is more straightforward. Currently, FOCIL can run a local devent of 3 CLs and 1 EL. Here are their repos and you can also run it by yourself using this [Kurtosis config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.interop.yaml).

Prysm: https://github.com/OffchainLabs/prysm/pull/14754
Lodestar: https://github.com/ChainSafe/lodestar/tree/focil
Teku: https://github.com/Consensys/teku/tree/focil

Geth: https://github.com/ethereum/go-ethereum/pull/30914

**jih2nn** 14:28
FOCIL breakout is also a great source to follow up its progress. Each github issue has its minutes.

#1: https://github.com/ethereum/pm/issues/1220
#2: https://github.com/ethereum/pm/issues/1238
#3: https://github.com/ethereum/pm/issues/1266
#4: https://github.com/ethereum/pm/issues/1291
#5: https://github.com/ethereum/pm/issues/1325
#6: https://github.com/ethereum/pm/issues/1363
#7: https://github.com/ethereum/pm/issues/1408
#8: https://github.com/ethereum/pm/issues/1435
#9: https://github.com/ethereum/pm/issues/1493
#10: https://github.com/ethereum/pm/issues/1523

**jochembrouwer** 15:01
Hey, great thanks a lot for these responses! I also noticed the FOCIL breakout and will listen in to those 😄 👍  You are also very right regarding reading code instead of the spec. Will do so. Thanks a lot 😊 👍

**jochembrouwer** 15:35
I have a small suggestion for the EIP, the provided image (in the EIP) shows the timeline for slot `N-1` to slot `N` (in this slot block `B` gets released), but the text describes the process for slot `N` to slot `N+1` (where `B` gets released). The timeline does also not match with the text (IL committee members in text have sec 0-8 to broadcast ILs instead of in pic 0-9)
[attachment: diagram_FOCIL.png]

**jih2nn** 15:44
I think you have a point. Maybe we can address this in the upcoming breakout on next Tuesday.

Regarding 0-8 vs 0-9, honest IL committee members should broadcast their ILs before 8 seconds into the slot but ILs can be propagated to validators until 9s. The last 1 second is to help all validators receive all ILs. But yes, I think it would be better if it could deliver two different deadlines.

**jochembrouwer** 15:58
Ah yes right, I think the text version is "better" here so IL committees have a 8s deadline to send their IL and then there is this 1s window for validators between 8s-9s to propagate these ILs. So there is this tiny grace period between 8-9s where validators can still broadcast new ILs added just before this deadline closure of submitting these

~~However this is somewhat confusing for the validators to me~~

Nvm its not 🙂 Rubber duck debugged it 😛

**jih2nn** 16:04
Great, please feel free to ask questions, if any!

**jochembrouwer** 16:07
Yes I will 🙂 One of the major things I've learned in this space is that there is no such thing as stupid questions and that they should just be asked 🙂 Also helps to pinpoint things in the spec which might need clarification 😄

**jochembrouwer** 17:24
Some meta notes: 
This (see pic) is amazing and should be done everywhere (keep discussions at one or at most two places). Discussions tend to be everywhere for some other research topics.
The resources, especially this: https://meetfocil.eth.limo/ are FANTASTIC. I feel like I'm super quickly getting up-to-date with the latest state and the past research done on this topic 😄
[attachment: image.png]

**jochembrouwer** 19:24
I do not understand the final rule here for the EL side. What should this do? Previous rules already checked that T on S is either valid or invalid. And if it is valid, then block B is invalid 🤔
[attachment: image.png]


### 2025-05-18

**jih2nn** 02:18
Great to hear! Where is that picture come from by the way?

**jochembrouwer** 02:19
FOCIL meeting 1 notes! https://github.com/ethereum/pm/issues/1220

**jih2nn** 02:22
Currently, that section of the EIP is misleading. We have a pending [PR](https://github.com/ethereum/EIPs/pull/9381) that fixes it. I do think we need to have it addressed as more and more people found the EIP confusing. I'll make sure we cover this issue in the upcoming breakout.

**jochembrouwer** 02:37
I will check the EIP PR! Will also join the call this Tuesday to listen in 😄 👍


### 2025-05-19

**soispoke** 15:15
For FOCIL breakout session #11 we will have a presentation by Kubi on Relay Inclusion Lists!

https://github.com/ethereum/pm/issues/1551

feel free to add anything else you'd like to discuss on the agenda
[attachment: Screenshot_2025-05-19_at_16.13.21.png]

**jochembrouwer** 21:25
Left a review on the PR https://github.com/ethereum/EIPs/pull/9381


### 2025-05-20

**jwasinger** 06:14
My understanding about this proposal is that committee members can propose at-max 8kb-sized IL for their slot, and these are aggregated/deduped into the final IL that will be used to construct the block for the the next slot.

8kb is over an order of magnitude below the recent average Ethereum block size  (https://ycharts.com/indicators/ethereum_average_block_size).  Under the assumptions:
* committee members have overall a similar view of the mempool
* committee members will use the same inclusion strategies (generally): highest-paying txs prioritized for inclusion.

this makes me think:  the ILs from various committee members will have a lot of overlap, and the final IL constructed for the subsequent slot will not fill the block gas limit?  and that this problem will get worse if we scale the gas limit without also increasing the max size of each committee member's IL?

Has this issue been considered?

**jochembrouwer** 06:20
There is no relation between the size of the IL and the gasLimit of the txs it has. I can propose a simple tx which just sends to a contract and give it a gas limit of 30M. The problem is if you have txs with a lot of calldata which does not fit in the 8 KiB. 

The suggested way to construct ILs is changed in this draft PR https://github.com/ethereum/EIPs/pull/9381/files

> The rules for building ILs are left to the discretion of implementers. For instance, they may select transactions from the public mempool in various ways such as at random, by priority fee, or based on how long they have been pending. This process continues until the IL reaches its maximum size of `MAX_BYTES_PER_INCLUSION_LIST = 8 KiB`.

**jwasinger** 06:24
my point is that if all ILs proposed by the committee members have a high portion of overlapping transactions, the resulting block may not fill the gas limit.

**jwasinger** 06:29
and assuming good network connectivity, I'm wondering if it's reasonable to assume that any given tx submitted through the public mempool will be received by most/all of the committee members

**jochembrouwer** 06:32
If we would assume no censoring then the block builder would likely fill the block with as many txs as possible such that it can collect fees. If however there is censoring then there thus are txs which "hang" in mempool and we want these included in the IL. So if that tx gets added to the CL, then any CL which receives the block + that IL with that specific tx in it, then those CLs will not attest to it. (Not entirely sure what not filling the gas limit of the block has to do with this 🤔 Maybe I'm not getting your point)

We would assume that any just-submitted tx in the mempool would not get directly added to the IL, because we don't know at this point if it is getting censored. If it "hangs" in mempool we would like to see it included in the IL (but this is thus based on the strategy of the CL to pick the IL txs)

**boma_naps** 06:33
Instead of a fixed 8KB limit, could `MAX_BYTES_PER_INCLUSION_LIST` scale based on: Observed duplication rates in prior slots?
Mempool size (e.g., allow larger ILs when pending txs > X)?

**jwasinger** 07:41
If we would assume no censoring then the

**jwasinger** 07:44
It could be possible.I think we would have to include the IL duplication rate as an EL block field for it to work.

**soispoke** 09:16
Yes similar ideas were explored a while ago: https://ethresear.ch/t/cumulative-non-expiring-inclusion-lists/16520

But it adds a bit complexity and I don't really think it's necessary for now tbh. To me duplication is also a feature, not necessarily a bug because it's what allows the 1-out-of-N honest assumption

**boma_naps** 09:28
What if we have a hybrid IL construction with prioritized "stuck  tx " slots <@427903869226582018> <@508125616940515329>

**soispoke** 09:30
you can just add ´time pending in the mempool´ as a parameter in your IL building algo

**jochembrouwer** 09:37
I think what we might see in practice are the things which we can't really test: namely, censored txs on a network with value. So we can think now if there are ways to abuse the IL system or ways if the IL system does not work (for instance if the average load of censored txs is larger than the max IL array size). But those are things we will see in practice. I think for now, this ""simple"" IL form is a great start 🙂

**soispoke** 12:12
zoom link is different than previous times for this call, see you all in a couple hours: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**fradamt** 12:27
A simple way to try to have less overlap is for committee member `i` (0 to 15) to prioritize txs whose hash or `tx.sender` starts with `i` (prioritize could mean always prefer them to others, or simply give them a some bonus points in a scoring mechanism, or whatever)

**poojaranjan** 13:57
**FOCIL Breakout #11**
Date & Time: May 20, 2025, 14:00 UTC
Agenda: https://github.com/ethereum/pm/issues/1551
X: https://x.com/i/broadcasts/1jMKgkPPWpWKL
YT: https://youtube.com/live/0clvpSfi09g?feature=share

**jochembrouwer** 17:33
I have a rather basic question. We assume that the ILs get propagated effectively. The timeline is: IL can broadcast up to 8s in the slot and a validator will accept new valid ILs up to 9s in the slot. There is however no way that we can distinguish a node to see if it is an "IL committee" node or not (right?). What if I instead modify my node such that the IL will be sent 8.8s in the slot. Then for some nodes, the IL will be received on time (before the 9s window close)  but for other nodes, it will be received after and it will thus not be accepted (for instance ping time Amsterdam -> Tokyo is 250ms+). We assume this IL contains a transaction which can fit in the proposed block. So, all nodes which received this IL on time will not attest the  block, while the others which received it to late will accept the block and attest to it.

I guess it does not make sense to do this because there isn't really an incentive to do so (right?). But sounds like this could be used to destabilize the network (not sure what would be gained by this though 🤔 )

**jih2nn** 18:14
What you broadcast is signed IL

**jochembrouwer** 18:14
Yes but the node which broadcasts this, from an external observer it is unclear if that is the "node 0" who signed it, or actually just a node relaying it

**jochembrouwer** 18:15
And you can thus post it really late. Then the validator will pick it up if its <9s

**jochembrouwer** 18:17
Oh wait, maybe I'm forgetting CL comms sign msgs 😅

**jih2nn** 18:17
An honest IL committee member would broadcast it before 8 seconds into the slot but yeah technically they can do it between 8s and 9s. But there is no advantage of playing timing game as an IL committee member. It doesn't have an incentive mechanism

**jochembrouwer** 18:17
Yes you are right, yeah there is nothing to gain here I think

**jih2nn** 18:24
> So, all nodes which received this IL on time will not attest the  block, while the others which received it to late will accept the block and attest to it.

A block builder (or a proposer in case of local building) should have a superset of all attester's views. Attester's deadline is 9 seconds into the slot while that of builder is 11 seconds. So even when attesters have split views of ILs, a block should be able to satisfy the IL constraints.


### 2025-05-21

**jwasinger** 05:08
I'm having a bit of a hard time understanding the block validity rules.  From the EIP:

> after all of the transactions in the block have been executed, we attempt to execute each valid transaction from ILs that was not present in the block. If one of those transactions executes successfully, then the block is invalid.

If I take a block that is missing one or more transactions from the IL, and these transactions would otherwise be valid if there was enough gas left in the block to fit them, this constitutes a valid block.

So by my interpretation: the block builder can fill a block full of whatever transactions it wants, optionally including IL transactions at the end.  As long as the block is too full to fit any additional valid IL txs, it's considered valid.

**jih2nn** 05:24
That part of the EIP is wrong and we're currently working on it: https://github.com/ethereum/EIPs/pull/9381

The difference is that we don't execute to check transaction's validity. It can be better described as follow:

Let `B` denote the current block.
Let `S` denote the execution state following the execution of the last transaction in `B`.
Let `gas_left` be the gas remaining after execution of `B`.

For each transaction `tx` in ILs, perform the following:

1. Check whether `tx` is present in B. If `tx` is present, then jump to the next transaction, else continue with next step.

2. Check whether `B` has enough remaining gas to execute `tx`. If `tx.gas` > `gas_left`, then jump to the next transaction, else continue with next step.

3. Let `balance` and `nonce` be the balance and nonce of `tx.origin` derived from `S` respectively. If the required funds for `tx` > `balance` or `tx.nonce` != `nonce`, then jump to the next transaction, else terminate process and return an error.

**jwasinger** 05:29
okay, but it seems clause 2 ensures that the situation I'm describing above can happen.

**jih2nn** 05:33
Yes, it allows builders to fill their blocks with their favored transactions, probably more valuable MEV transactions, during congestion. We'd call it `conditional inclusion` property. Along with other properties including `anywhere-in-block`, this prevents IL from becoming a vehicle for MEV transactions.

**jih2nn** 09:54
Regarding using `ForkchoiceUpdatedV4` vs `UpdatePayloadWithInclusionListV1`:

If we add ILs to forkchoice attribute and use `ForkchoiceUpdatedV4` to initiate the payload building process with ILs, we don't need to make an extra call to update payload with ILs. However, a proposer for slot N+1 freezes its view on ILs at 11 seconds into the slot N. Thus, with this change, a proposer doesn't need to make an extra call but a proposer cannot start building their payload until 11 seconds into the previous slot, which is a new constraint. Given that most of builders play timing games, this might be acceptable. 

To not have the new constraint, we can allow a proposer to make an extra call and design `ForkchoiceUpdatedV4` to update the payload in the building process with ILs when it's called with payload ID and ILs. This allows a proposer to choose when to initiate payload building process using the same engine API. The downside would be overloading the forkchoice attribute and adding the complexity to `forkchoiceUpdated` a bit.

With `UpdatePayloadWithInclusionListV1`, a proposer can initiate payload building whenever they want, but needs to make an extra call to update their payload with ILs.

IMO, this trade-off hasn't gotten enough feedback as of now.

**jochembrouwer** 10:11
I replied here: https://github.com/ethereum/EIPs/pull/9381#discussion_r2098460293

I do not understand why the proposer can only start building at 11 second in block N. Why not earlier? The only way to invalidate the IL is if the txs cannot fit in the block. So we can also take snapshots of our build process (for instance, after every tx, such that txs can be super easily be rolled back) and thus ensure that the IL txs fit (or, if no IL tx fits in the block is valid anyways)

**jochembrouwer** 10:14
What about doing both? Update `ForkchoiceUpdatedV4` such that it can have an initial IL, and if the IL gets updated (because more messages from the IL committee get received) then call `updatePayloadWithInclusionList`

**jih2nn** 10:26
You don't have ILs before 11 seconds into the previous slot, which is the time that a proposer freezes its view on IL.

**jih2nn** 10:28
The IL might be removed in case it's equivocated. A set of ILs is not strictly incremental.

**jih2nn** 10:29
Replied: https://github.com/ethereum/EIPs/pull/9381#discussion_r2099928668

**jochembrouwer** 11:04
Oh yes, this is a good point, I forgot about this.

The IL for the builder gets frozen 11s in the slot (so there is 1s left). Am I correct that at 12s (so start of new slot) the block has to be released? This is what I get from the text and the picture.

Do you agree that even if there is no entry to the IL yet, the build process can start immediately at t=0? The builder can swap out txs later, but could use the executed state already to pre-calculate the final state. It could even be possible that all items in the IL are included in the block!

**jih2nn** 11:48
> Am I correct that at 12s (so start of new slot) the block has to be released?

The attestation deadline is 4 seconds into the slot. So in order to get enough attestations and become a part of the canonical chain, a block needs be propagated to enough attesters by that time. With this in mind, most of blocks get broadcasted at the last millisecond to include more valuable transactions as many as it can, which is called the timing game.

> Do you agree that even if there is no entry to the IL yet, the build process can start immediately at t=0?

This is how it is implemented at the moment.

Not sure what you have in your mind but in Geth's current implementation (with or without FOCIL), it re-builds payload every two seconds and just selects a payload with higher value. Haven't looked into builder's code if they use any granular optimization.

**jochembrouwer** 11:53
Right, sorry I think I misunderstood. The "t=0 building" was a reply on this:

> You don't have ILs before 11 seconds into the previous slot, which is the time that a proposer freezes its view on IL.

I somehow interpreted this as that the block building would only start at t=11 😅 But that's not the case (I interpreted it wrong)


### 2025-05-22

**jih2nn** 09:06
Summary of breakout #11: https://github.com/ethereum/pm/issues/1551#issuecomment-2900378513
Shorter summary of breakout #11: https://x.com/jih2nn/status/1925478349591498916

**bridge-bot** 09:12
<nero_eth> Is this the lasted about the FOCIL EIP?
https://github.com/ethereum/EIPs/blob/03b444556a356a6ee4b4bb68db56965cb8c50c99/EIPS/eip-7805.md

**soispoke** 09:14
there is a pending PR: https://github.com/ethereum/EIPs/pull/9381#pullrequestreview-2855001981

**bridge-bot** 09:22
<nero_eth> Yeah that's the one I was looking at. 
Just some minor feedback: It would be nice revamp the EL section: Instead of using the current (scientific) notation, it would be cleaner to stick to the EL specs. For example, the variable `gas_left` is already defined in the specs, thus interpreted differently, and what you actually want is `gas_available`. Maybe have a pseudo code function or directly put a "is_includable(state, transaction)" function into the specs and the EIP.

**bridge-bot** 09:23
<soispoke> re: **@nero_eth**
> Yeah that's the one I was looking at. 
Just some minor feedback: It would be nice revamp the EL section: Instead of using the current (scientific) notation, it would be cleaner to stick to the EL specs. For example, the variable gas_left is already defined in the specs, thus interpreted differently, and what you actually want is gas_available. Maybe have a pseudo code function or directly put a "is_includable(state, transaction)" function into the specs and the EIP.
ah yeah makes sense, could you comment on the PR directly so we make sure it's included before we merge it


### 2025-05-26

**soispoke** 10:43
sharing our new paper with Aikaterini-Panagiota Stouka (Nethermind), @julianzma and I on multi proposer transaction fee mechanisms:

arXiv link: https://arxiv.org/abs/2505.13751

**soispoke** 12:16
following <@552133098075193354>'s prompt, here is the note on ethmagicians to motivate why we thing FOCIL is a good candidate for inclusion in Glamsterdam: https://ethereum-magicians.org/t/eip-7805-fork-choice-inclusion-lists-focil-as-a-candidate-for-glamsterdam/24342

feedback and comments very welcome!

thread here: https://x.com/soispoke/status/1926975238341812554

**nc1234** 18:16
https://www.censorship.pics is showing a downtrend on censorship since earlier this year. I think this is due to US court's ruling to de-criminalize tornado cash, but the graph might paint a picture that the censorship problem is getting improved which is not the case. Instead this is a breathing room we have before some regulation deem a certain application illegal again. So we need to get focil included in Glamsterdam


### 2025-05-27

**marchhill** 11:53
Hey please could I get some reviews on this proposed change to add support for biased randomness in IL building? https://github.com/ethereum/EIPs/pull/9396 CC <@845691100072509460> <@508125616940515329> <@520034910149410861> <@363800010518822915>

**jih2nn** 12:13
~~Does this replace https://github.com/ethereum/EIPs/pull/9381 ? If so, why don't we also address <@792404665068158998>'s feedback there?~~

Oh I guess it's a similar but separate proposal. nvm

**jih2nn** 12:19
Having this said, where are we at regarding https://github.com/ethereum/EIPs/pull/9381 ? Is the link to execution-apis the last blocker?

**marchhill** 12:27
yep this is a separate proposal, just built on top of that other PR

**marchhill** 12:28
yes just waiting for the execution api link thing, made another PR to change that

**jih2nn** 12:32
Gotcha! It's this one: https://github.com/ethereum/EIPs/pull/9809

It seems it will be covered in the EIP editing office hour today: https://github.com/ethereum/pm/issues/1557

**jih2nn** 17:48
https://www.youtube.com/live/NDQ22HpSXDo?si=xUJ_g7RkA08Eslom&t=1906

The audio cut in and out so I couldn't really catch it but it seems now it's in the process of call for input in the EIPIP. (The call for input is to be created.)


### 2025-05-28

**jochembrouwer** 00:37
Left a review 🙂

**mehdi.aouadi** 14:13
Hi, curious to know what's our take regarding the hand-off problem and that a state contention based censorship would be still possible with FOCIL (censoring a transaction desired output and not the transaction itself)? Has that been discussed or is it being researched for future enhancments somewhere? I came across this article https://blog.init4.technology/p/the-hand-off-problem and I would like to have any feedback or thoughts. IMU FOCIL doesn't aim to solve "all" censorship issues but is rather a first step toward it (it is helpful for any simple or non-defi transaction), plus, combined with ePBS, I guess we could end up with a fairly nice censorship resistance level


### 2025-05-29

**soispoke** 11:12
Following up on this, today I'll present the FOCIL EIP-7805 as a candidate headliner for Glamsterdam during ACDC #158 (https://github.com/ethereum/pm/issues/1548). I'd encourage everyone who's been working and helping make progress on FOCIL to attend!


### 2025-05-31

**jacobkaufmann** 04:30
re-sharing execution-specs PR since it was rebased and no longer contains any non-focil-related changes: https://github.com/ethereum/execution-specs/pull/1214

currently the specs attempt to process (i.e. execute) each transaction in the IL, although that is not strictly necessary. i'm not sure whether that is an issue though. we could leave that in the execution-specs and then leave it up to the EL clients to implement the "shortcut" (i.e. nonce/balance checks) so long as the behavior is equivalent.

there is also a branch of execution-spec-tests which can generate test fixtures for focil based on the implementation in execution-specs: https://github.com/ethereum/execution-spec-tests/compare/main...jacobkaufmann:execution-spec-tests:init-eip-7805

for the test fixtures, see the `tests/osaka/eip7805_focil/test_focil_module.py` file. i'll open a PR against the execution-spec-tests repo once we merge the execution-specs PR above.

it would be great to have an EL w/ a focil implementation attempt to execute the focil fixtures. and recommendations for new fixtures welcome. can open a PR on my fork in the meantime if that facilitates the discussion.

**jochembrouwer** 07:46
Hey! (On mobile) I think that the execution specs should short circuit the tx execution, because otherwise this is a DoS vector which we don't want to accidentally include.

No hard promises, but I will start on an implementation in EthJS (we also support filling tests with EEST)

**jochembrouwer** 07:56
I will have to take a look at the EEST tests but technically only engine tests make sense right? Not blockchain or state tests since the IL is not part of tx/block 🤔


### 2025-06-01

**jih2nn** 07:51
Lighthouse interop debugging thread

**jih2nn** 10:38
I've opened a draft PR to `consensus-spec`. I've completed all TODOs in the spec and updated it to make it align with the EIP and actual implementation as much as possible. Please take a look into the changed spec to see if there is anything wrong cc <@363800010518822915> <@1035747431461167125> <@586161934425128960>  <@993802539856314398> <@358120958726373381> 

https://github.com/ethereum/consensus-specs/pull/4351

It's still WIP and lack of several tests. I will be back to this after the Berlin interop.


### 2025-06-02

**mehdi.aouadi** 08:56
I've opened a draft PR to `consensus-

**ndeto.eth** 12:23
Hey everyone. I mentioned here a while back that I've been working on [txpool-viz](https://github.com/punkhazardlabs/txpool-viz), a txpool tracking and visualization tool that also lets you visualize block validity based on inclusion lists.

While testing locally, I’ve noticed that valid blocks are produced consistently for a period, but then start failing validity checks. I suspect this is related to congestion, timing drift, or resource constraints on my local testnet.

I’d really appreciate help running this on better-resourced infra or localnets to confirm whether the same behavior appears in other environments.

Install & Run:

Using [network_params.yaml](https://github.com/punkhazardlabs/txpool-viz/blob/main/network_params.yaml)

```bash
kurtosis run --enclave my-testnet github.com/punkhazardlabs/ethereum-package@ndeto/feat/add-txpool-viz --args-file network_params.yaml
```

What I’m looking for:

* Any discrepancies between target block timestamps vs mined block timestamps for transactions
* General feedback on logs, clarity, config ergonomics, and runtime behavior

Open to PRs, issues, or direct messages — thanks so much in advance!
[attachment: Screenshot_2025-06-02_at_14.18.56.png]


### 2025-06-03

**ndeto.eth** 06:12
Hey everyone. I mentioned here a while

**jih2nn** 06:28
FYI, the [PR](https://github.com/ethereum/EIPs/pull/9381) to revamp the EL part of the EIP has been finally merged. It had a link to the execution-apis, which was a blocker, and it's displaced by another [PR](https://github.com/ethereum/EIPs/pull/9851). Thanks for handling all of this <@348512261955911691>!

**sibkatya** 11:26
Hello, here is an initial draft of CL metrics.  If some of these metrics are not relevant or you need any other specific metrics, feel free to leave your comments. And let's discuss them in Berlin as well.
https://github.com/ethereum/beacon-metrics/pull/16
I had a version and a dashboard for Prysm, but it's a bit outdated. Need to merge the updates.

Also, now we have a freshly baked repo for execution metrics specs. <@845691100072509460> and other clients, if you have some ideas for EL metrics, would be great to hear from you. Feel free to open issues and PRs.
https://github.com/ethereum/execution-metrics

**ndeto.eth** 13:41
I will not be able to attend todays call but regarding this, I am still debugging some issues that have come up while testing . I'll have an update on this in the next few days

**poojaranjan** 14:00
**FOCIL Breakout #12**
Agenda: https://github.com/ethereum/pm/issues/1564
Zoom Link: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1
Stream: [YouTube](https://youtube.com/live/_Ms4kilNVto?feature=share) and [X](https://x.com/i/broadcasts/1RDxlzWVLakGL)

**jih2nn** 17:40
Hello, here is an initial draft of CL


### 2025-06-05

**jih2nn** 21:20
Summary of breakout #12: https://github.com/ethereum/pm/issues/1564#issuecomment-2946250555
Shorter summary of breakout #12: https://x.com/jih2nn/status/1930736457196392484


### 2025-06-09

**0xunclebill** 07:11
Hey all, sorry for being MIA a bit, got caught up with other things. Just wanted to mention that Lighthouse is finally interoping succesfully with other clients 

The relevant lighthouse branch can be found here:
https://github.com/eserilev/lighthouse/tree/electra-focil-branch

and the kurtosis config I was using


```
participants:
  - el_type: geth
    el_image: jihoonsg/geth-focil:9f03028
    cl_type: lighthouse
    cl_image: eserilev/lighthouse:focil
    cl_log_level: info
  - el_type: geth
    el_image: jihoonsg/geth-focil:9f03028
    cl_type: prysm
    cl_image: jihoonsg/prysm-beacon-chain-focil:9d26fe2
    vc_type: prysm
    vc_image: jihoonsg/prysm-validator-focil:9d26fe2
  - el_type: geth
    el_image: jihoonsg/geth-focil:9f03028
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
  - el_type: geth
    el_image: jihoonsg/geth-focil:9f03028
    cl_type: teku
    cl_image: ethpandaops/teku:focil
network_params:
  genesis_delay: 60
  electra_fork_epoch: 0
  eip7805_fork_epoch: 1
  num_validator_keys_per_node: 256
additional_services:
  - dora
  - prometheus_grafana
  - tx_fuzz
```


Sorry it took so long, took me much longer than I thought to debug a few issues. Thanks <@845691100072509460> for reviewing the branch and flagging a few issues

Unfortunately I wont be at interop this week but will be online and in a similar timezone if anything comes up!

There are probably still a few small bugs in lighthouse wrt to focil, ill be working over the next few days to get any additional kinks out

**jih2nn** 07:43
~~Translation: FOCIL already runs a local devnet with half of clients.~~

**jih2nn** 08:22
GitHub - eserilev/lighthouse at electra-...


### 2025-06-11

**jih2nn** 23:21
Here is a page containing links for implementors: https://hackmd.io/@jihoonsong/ryTt1Fv7le


### 2025-06-16

**jih2nn** 16:47
Lodestar interop issue reporting thread


### 2025-06-18

**pellekrab** 02:52
<@694014391288332358> I sent you a dm about FOCIL stuff, could you take a look when you get the chance?

**m.kalinin** 05:38
I have a FOCIL question. What is the purpose of keeping `unsatisfied_inclusion_list_blocks` in the store? At least the spec has no further use of them.
One of the cases that I can imagine is: 1) block received and it doesn't satisfy ILs 2) IL equivocation received and block must be re-validated

**m.kalinin** 05:58
It also seems that we should remove IL validation from the `state_transition` and make `validate_inclusion_lists` directly call the ExecutionEngine in the CL spec. Since ExecutionEngine is an abstraction in the CL spec, EL can still check IL in the `newPayload` handler and respond with a separate `INVALID_INCLUSION_LIST` status

**m.kalinin** 06:09
I have also noticed that p2p spec disregards `MAXIMUM_GOSSIP_CLOCK_DISPARITY` parameter. Is this intentional or just a miss?

**mehdi.aouadi** 07:03
In the current version of the spec, the `unsatisfied_inclusion_list_blocks` is used in the updated fork choice algorithm (in `get_attester_head` https://github.com/ethereum/consensus-specs/blob/81629f2d727b1b002463fab10f59a2da45e99e2e/specs/_features/eip7805/fork-choice.md?plain=1#L122 and `get_proposer_head` https://github.com/ethereum/consensus-specs/blob/81629f2d727b1b002463fab10f59a2da45e99e2e/specs/_features/eip7805/fork-choice.md?plain=1#L179) because now a block that doesn't satisfy the ILs is reorg-ed

**m.kalinin** 07:38
I see that, but then if there will be no re-evaluation of the block's validity wrt IL, it could make sense to mark block as INVALID if it doesn't satisfy the corresponding IL and discard the block. This would simplify the design

**mehdi.aouadi** 10:49
There were some discussions about considering the block `INVALID`: https://discord.com/channels/595666850260713488/1210529202458071050/1342092718834188400 and https://discord.com/channels/595666850260713488/1210529202458071050/1342967718357368944. IMU we don't want to mark a block invalid because it doesn't satisfy the ILs and we'd want the CL to distinguish the invalidity causes. And btw, there's a draft PR to refactor the design https://github.com/ethereum/consensus-specs/pull/4351 it still has the `unsatisfied_inclusion_list_blocks` in the store but introduces many simplifications to the initial store changes

**nc1234** 11:14
It is removed in the next coming PR [here](https://github.com/ethereum/consensus-specs/pull/4351/files#diff-26426b9b899404021b0ddbc114d42e93a98ebf34b93b4d2b7c8175180599b6a2L12)

**nc1234** 11:21
Are you referring to `ATTESTATION_DEADLINE` or `VIEW_FREEZE_DEADLINE`?

**nc1234** 11:21
but none the less I believe its a miss

**nc1234** 11:41
Regarding this comment https://github.com/ethereum/execution-apis/pull/609/files#r2153694852 I have also observed when lodestar's fcu call and `engine_updatePayloadWithInclusionListV1` are too close together, Geth may not respond to `engine_updatePayloadWithInclusionListV1` on time (or no response at all I haven't checked) result in a timeout error

**potuz** 12:12
FWIW I haven't followed closely but if the satisfaction of the IL is deterministic, that is if I receive a block every honest validator can determine that this block is not satisfying the IL, I see no reason at all to not mark this block as INVALID. The CL does not care about reasons for the EL to say the block is invalid. If IL satisfaction is part of EL validity conditions, then it's fine for the EL to simply return INVALID and no questions asked. If on the other hand some nodes may think the IL is satisfied while others don't the situation changes.

**bridge-bot** 12:32
<fradamt> I don't think we can call something a validity condition if checking it requires a sidecar that's explicitly not meant to be part of the chain's history. In the two-step version, we could have the beacon block commit to specific ILs rather than just to some bitlist, but we don't want to require these ILs to be available in order to validate the chain (e.g. if the committed ILs are not available you could just skip them when you do the FOCIL check, versus being forced to retrieve them in order to do the validation)

**mehdi.aouadi** 12:56
Yes, the IL satisfaction is deterministic but not the ILs/txs selection (there's no order guaranty when picking the ILs/txs and it's up to the proposer to fill-up the execution payload with txs from the ILs). So yes we could simply consider the block INVALID but the CL might be interested in knowing the reason and act accordingly because the IL satisfaction is a CL validity condition imu

**potuz** 13:03
I don't get why would you make IL satisfaction part of the CL validity. The payload is that needs to satisfy this. In particular, on ePBS the CL block for example would be valid completely independently on what the execution payload does wrt ILs. Same with some variants of delayed execution

**mehdi.aouadi** 13:30
With ePBS (adding a bitlist of the included ILs committee members) and Delayed Execution (charging upfront and adding `gas_used` to the header) the IL satisfaction condition could definitely become an EL concern only and the CL would be able to validate the block independently. My reflexions are based on the current design where the CL might need to check the ILs satisfaction (the EL doesn't have a view on the circulating ILs for example)...

**terencechain** 13:35
Hm, but the CL cant parse RLP so CL wouldn't be able to check regardless. It will always have to come from the EL
CL passes IL txs to the EL at the merge view deadline, that's good enough right?
The IL satisfactory should always come from the EL imo 
The CL handles DOS prevention and equivocation check

**potuz** 13:36
Even in the current design can you actually give me a reason why the CL cares?

**jih2nn** 13:38
I guess what <@993802539856314398> was trying to say is reorg?

**potuz** 13:39
What does this mean?

**mehdi.aouadi** 13:42
Because the CL keeps track of the blocks that do not satisfy the ILs and uses that when running a fork choice (here for example: https://github.com/ethereum/consensus-specs/blob/81629f2d727b1b002463fab10f59a2da45e99e2e/specs/_features/eip7805/fork-choice.md?plain=1#L179). And yes this is what I'd consider a reorg

**terencechain** 13:43
but that's not an invalid block, that's just a block you are trying to reorg out. Like block today arrives after 4s for late block reorg

**mehdi.aouadi** 13:44
So yes it's a VALID block and we wouldn't want to consider it INVALID...

**potuz** 15:09
the whole point is that the CL shouldn't even have these blocks in forkchoice

**potuz** 15:09
so it shouldn't care about any of them

**potuz** 15:09
just like any other invalid block

**terencechain** 15:17
I think this is mostly an implementation detail. I agree it's not strictly necessary depending on how your client is written. The spec currently keeps it because it's used to filter which block to vote for in `get_attester_head` and `get_proposer_head`, which is shared in cases like a late block reorg.

**potuz** 15:28
again, if the node is not even in forkchoice then it's even simpler to filter. There must be an actual reason for this decision

**terencechain** 15:32
both francesco and I wrote that, no other reason besides tracking unsatisfied IL block, it needs to be tracked *somewhere* and fork choice store in spec was the only neutral place for it as expressed only in spec, but of course this would look different in client code. In prysm we put this in a different cache

**potuz** 16:03
Why does it need to be tracked? that is the whole point of my question and I assume that <@425572898787426305>'s question as well

**potuz** 16:03
we do not track invalid blocks anywhere, neither does the EL, we simply drop them. What is the problem if we do this with blocks that do not satisfy the IL?

**fradamt** 16:14
they're just not invalid blocks, failing the check locally does not mean the block can *never* become canonical

**fradamt** 16:15
for example it might be that no one else has seen the ILs that your node has, in which case your EL will fail the check but everyone else's EL will not, at which point you should just revert to following the fork-choice, rather than getting stuck with the initial failed check

**fradamt** 16:17
I don't think there's any way to simplify this without requiring ILs to effectively be on chain/part of history, since without that there's no way to be sure that everyone agrees on whether the IL check succeeds or not

**jih2nn** 16:22
We can add `validate_inclusion_lists` that explicitly calls the EL for IL validation but it should be called during the state transition anyway. The IL validation should happen after transaction execution and before operation processing. Otherwise, there is an edge case that a block is incorrectly considered as non-IL-compliant by an IL transaction that the sender originally doesn't have enough balance becomes able to afford it after withdrawal processing.

**potuz** 16:29
Ok, so I am getting different replies to a specific question, this exact scenario was asked above and I was told the opposite lol

**potuz** 16:29
so the answer to this question is that it's not deterministic

**potuz** 16:30
and different nodes may have a different view on satisfaction

**potuz** 16:30
in which case I completely agree that you can't make these blocks invalid

**fradamt** 16:41
Yes, but more specifically it can't be made deterministic without having consensus on the ILs (including their availability), which we don't want

**potuz** 16:41
yeah, I

**potuz** 16:42
I'm reading the spec, it seems clear to me that since the ILs aren't on-chain your only view is local, this can't be made deterministic

**potuz** 16:44
interestingly this may be better in ePBS though: there is at least a commitment to which IL proposer should be satisfied in the payload so if your node has the IL from the includer and the payload doesn't satisfy it, you can safely declare the payload as invalid, barring equivocation from the includer

**jih2nn** 17:39
**FOCIL Breakout #13**

Recording: https://youtube.com/live/7hbBfP8jGhI
Summary of breakout #13: https://github.com/ethereum/pm/issues/1576#issuecomment-2982028845
Shorter summary of breakout #13: https://x.com/jih2nn/status/1935401667031388539

**mehdi.aouadi** 19:35
I see what you mean now, I was thinking deterministic = given a fixed set of ILs and a block any validator would have the same ILs satisfaction result (but every node has its own local view of the ILs in the end). Anyway, at least we're all on the same page now and we'd probably need to readjust the design for ePBS anyway

**potuz** 19:40
ePBS will let some nodes get rid of the Payload I think, but probably not all. I mean some nodes will know for a fact that the Payload is invalid. Others may not


### 2025-06-19

**m.kalinin** 05:03
Does make sense now, IL satisfaction only matter for attesting duty, all other parts of the fork choice more or less remain the same

**fradamt** 05:04
Yes I think that's the best way to think about it

**m.kalinin** 05:05
Then the follow up question that I have related to equivocations. IL equivocation are acceptable until attestation deadline of slot n+1, it means that IL satisfaction can be affected if equivocation is received, so it needs to be re-evaluated to avoid split view. This isn't in the spec currently afaics and I if my understasnding is correct it should be added. But that means that each equivocation triggers an EL call, and EL should attempt to optimise IL evaluation

**terencechain** 05:05
Proposer duty as well until we have block slot fork choice

**m.kalinin** 05:07
Also, EL must not discard the block if IL isn't satisfied. It must rather keep the block and its post-state, and then when IL re-evaluation is required just dig out the post-state and run the corresponding checks

**terencechain** 05:14
Hm is that true? Because at re-evaluation CL will call new payload again which is the "block"
I guess you meant must not discard IL txs because it can check again. 
But I think IL enforcement is only applied to current slot

**m.kalinin** 05:23
I meant that if the block is valid it must be kept by EL regardless of IL satisfiability, then EL won't need to execute block again. I don't know if we want IL re-evaluation to be supported or not. I am just seeing from the spec that if `is_before_attesting_interval` condition is satisfied then IL from the *previous* slot is checked whether it is equivocal or not. Consider the following scenario:
1) Block *b* received 2s into a slot and it doesn't satisfy ILs
2) IL equivocation received 3s into a slot removing some IL constraints from the block, and now *b* can satisfy ILs

If *b* IL satisfiability isn't re-evaluated attester won't vote for this block which is incorrect.

**terencechain** 05:31
Hm I see. I have not considered this case. Should we allow equivocating IL arrives after block to turn the block alive?

**terencechain** 05:32
Because if I remember how attester duty works today. It would have already voted before 3s IL arrives

**m.kalinin** 05:33
oh yeah, right. Then the split can happen if one node receives IL equivocation before the block and the other node receives it after

**m.kalinin** 05:35
btw, do all CLs attest once they see a block?

**m.kalinin** 05:41
I think nodes should stop accepting ILs at the slot boundary. In this case there will be 3s after the view freeze for equivocations to be disseminated which should be fine assuming network synchrony and at the same time it addresses the split view issue for the case when proposer is honest

**grapebaba** 08:14
In the New inclusion list committee duty section of spec, why here use `PROPOSER_INCLUSION_LIST_CUT_OFF` for inclusion list committee member submission, shouldn't it be 8s here?
```
A validator should create and broadcast the signed_inclusion_list to the global inclusion_list subnet by PROPOSER_INCLUSION_LIST_CUT_OFF seconds into the slot, unless a block for the current slot has been processed and is the head of the chain and broadcast to the network.
```

**jih2nn** 08:31
Introducing IL broadcast deadline at 12s to avoid split view by equivocating ILs sounds reasonable to me.

**jih2nn** 08:38
I think it's typo. I'll fix it in the draft PR. Probably I'm going to split it into two PRs, one for spec revamp and the other for tests.

**bridge-bot** 10:14
<nero_eth> Am I getting this right:
If all IL members equivocate, and the proposer has to publish every equivocating IL together with the block (1 IL = 8KiB, the equivocation "proof" is twice that, 16 KiB). For 16 ILs, this would add 2*8*16 = 256 KiB in addition to the block?

**jih2nn** 10:16
It's validators who broadcast ILs. A proposer doesn't have the responsibility of ~~broadcasting~~ proving equivocation of ILs. Also, ILs are ephemeral data just like blobs. It's not part of a block.

**soispoke** 10:16
yeah ILs never go oncahin so it doesn't add any data to the block

**jih2nn** 10:18
Also I think the statement in the EIP that the bandwidth can be up to twice is a bit misleading. It depends on the algorithm. If there is no check other than equivocation check and all 16 IL committee members equivocate 10 different ILs each, it could become 10x.

**jih2nn** 10:19
Another point is we plan to switch to gas limit instead of size limit. So it's probably not going to be 8KiB but we don't have the number yet.

**bridge-bot** 10:22
<nero_eth> So, how does the proposer prove that there was an equivocation without sending out the equivocating ILs?

**soispoke** 10:22
the shift from KiB to gas as the limit for ILs comes from the potential attack vectors to provers.

**soispoke** 10:23
the proposer doesn't have to prove there was an equivocation in the first place, if nodes and the proposer notice an equivocation for a given IL they just ignore the IL

**bridge-bot** 10:24
<nero_eth> As an IL committee member, I could send out my IL to everyone and then send another one to the next proposer. The proposer would then ignore my "honest" IL while attesters would still enforce it.

**bridge-bot** 10:24
<julianzma> re: **@InclusionList_bot**
> <jih2nn> Also I think the statement in the EIP that the bandwidth can be up to twice is a bit misleading. It depends on the algorithm. If there is no check other than equivocation check and all 16 IL committee members equivocate 10 different ILs each, it could become 10x.
If an IL committee member equivocates we only propagate 2 ILs at most, so we don’t have to propagate 10 ILs if someone equivocates more often. We need to know _whether_ someone equivocates, not how often

**bridge-bot** 10:25
<nero_eth> Right, you "only" need two ILs (max 16 KIB) to prove the equivocation, but you still need to propagate it to convice attesters that there was an equivocation

**jih2nn** 10:25
Of course. Proposer also propagates ILs.

**bridge-bot** 10:26
<julianzma> re: **@nero_eth**
> As an IL committee member, I could send out my IL to everyone and then send another one to the next proposer. The proposer would then ignore my "honest" IL while attesters would still enforce it.
Toni and I were discussing the absolute worst case in which IL committee members only send to the proposer and equivocate but the proposer is not aware he is the only one receiving it. Then the proposer should propagate the equivocating ILs to the attesters.

**bridge-bot** 10:26
<soispoke> re: **@nero_eth**
> Right, you "only" need two ILs (max 16 KIB) to prove the equivocation, but you still need to propagate it to convice attesters that there was an equivocation
yeah all ILs are propagated by nodes and the proposer

**bridge-bot** 10:27
<julianzma> I don’t think it’s a very strong attack though because you need many IL committee members to collaborate to make the proposer propagate at most 2 blobs worth of data extra. If you want to DoS the proposer you can do so more effectively and more easily today

**jih2nn** 10:27
You don't know how many equivocated ILs are out there. In order to cap to two equivocated ILs, you should specify the logic that store the first equivocated IL and ignore the rest. EIP doesn't say that.

**jih2nn** 10:27
It depends on algorithm.

**bridge-bot** 10:28
<nero_eth> So, we add an additional 128 KiB to the current block size, in the worst-case? This is roughly a 60% increase is data a proposer needs to get out.

**bridge-bot** 10:28
<nero_eth> The proposer should only need to propagate equivocations, not all ILs

**bridge-bot** 10:29
<julianzma> The EIP does state that we should only forward up to two ILs per IL
[attachment: file_24.jpg]

**bridge-bot** 10:29
<soispoke> re: **@nero_eth**
> So, we add an additional 128 KiB to the current block size, in the worst-case? This is roughly a 60% increase is data a proposer needs to get out.
ILs are never part of the block

**bridge-bot** 10:30
<nero_eth> re: **@soispoke**
> ILs are never part of the block
right but you still need to propagate the equivocating ILs, which are 256 KiB in the worst case, no matter if it's in the block or outside

**jih2nn** 10:32
In order to acheive this, you should have some ordering rule among the equivocated ILs. If there are more than two equivocated ILs, the order of the arrival ILs can be all different.

**bridge-bot** 10:32
<soispoke> ah I mean yeah you need to forward up to 2 ILs per IL committee member then but it does leave outside the block. also this is if literally all IL committee members decide to equivocate at the same time which is very unlikly

**bridge-bot** 10:34
<julianzma> re: **@InclusionList_bot**
> <jih2nn> [reply]: In order to acheive this, you should have some ordering rule among the equivocated ILs. If there are more than two equivocated ILs, the order of the arrival ILs can be all different.
We don’t need to order ILs. The rule every node should run is:
- If I find two equivocating ILs, I ignore all ILs from the IL committee member
- I propagate at most two ILs from each committee member

**bridge-bot** 10:34
<soispoke> another note is: the size of blocks will go up over time, while the size of ILs doesn't have to

**bridge-bot** 10:34
<nero_eth> Yeah agree, this is just the worst-case (which might be very unlikely in practice). And this worst-case may be fine - proposers can handle this. Might still be worth mentioning in the EIP.

**bridge-bot** 10:35
<julianzma> Today we have a blob limit of 9 and the block is about the size of a blob (bit smaller), so say a proposer needs to propagate 10 blobs. In the worst case with FOCIL and all 16 IL committee members equivocating and only sending it to the proposer, that adds 2 blobs so 20% of data in the absolute worst case for which there is no incentive

**jih2nn** 10:37
Ah yeah. I misread it.

**nc1234** 10:45
> If I find two equivocating ILs, I ignore all ILs from the IL committee member
You mean ignoring all future ILs from this ILC member, or every IL it sends for this slot ie. removing stored ILs from CL's op pool?

**bridge-bot** 10:46
<soispoke> re: **@InclusionList_bot**
> <nc1234> [reply]: > If I find two equivocating ILs, I ignore all ILs from the IL committee member
You mean ignoring all future ILs from this ILC member, or every IL it sends for this slot ie. removing stored ILs from CL's op pool?
just for this slot

**nc1234** 10:50
Let me rephrase the question: if a CL receives an IL that it realizes is a equivocating IL, should CL a) ignore it, prevent adding it into the op pool or b) removing the other IL that "proves" this equivocation from the op pool too?

**jih2nn** 10:57
Let's say a validator received IL_a from IL committee member A. If it receives IL_a' from A, it performs:
 
- Broadcast IL_a' so that others can also learn that A is equivocating.
- If you're an attester or a proposer, don't consider IL_a nor IL_a' during block validation or building.
- In order to achieve this, you need to store both IL_a and IL_a'. Where and how long is implementation dependent.
- If you receive IL_a'' from A, just ignore it.

**soispoke** 11:06
and how long here shouldn't really be longer than the time needed to attest or propose for the slot, in principle at least

**terencechain** 12:16
you don't necessarily need to store both ILs right, you just need to remember you have seen both, you can delete the original one and just use a boolean flag after

**jih2nn** 12:19
Don't you need to compare incoming ILs against the two you already saw? Other technique can be adopted for the comparison though such as hashing if that's better

**terencechain** 12:23
the comparison algorithm speicied in the p2p spec for dos look at validator index that's all we have to cache for that

**jih2nn** 12:27
But you don't want to broadcast 10 or however equivocated ILs from the same IL committee member. You just want to broadcast the first and second ones

**terencechain** 12:30
Yes you would drop the rest

**jih2nn** 12:34
How can you tell if the incoming ILs are the first and second ones or not without storing them?

**terencechain** 12:37
My point is you have to store the first one, but never both because you just have to "remember" there's an equivocation. On the p2p side, you just have to store sender's index

**jih2nn** 12:41
If you don't store the second IL and an IL committee member equivocate with 10 different ILs, you'll end up broadcasting 10 different ILs from that member.

**terencechain** 12:44
You remember the sender's index. It's part of the p2p gossip validation rule

**jih2nn** 12:46
How I read it is you need to store the first and second message of each sender
[attachment: image.png]

**jih2nn** 12:46
And you want to send up to 2 different messages per sender

**terencechain** 12:54
Yes you want to gossip up to two, but the fork choice spec doesn’t store the second one, and it can even drop the first
P2P doesn’t define what to store, that’s handled by the fork choice spec. P2P just tells you what to forward

**jih2nn** 12:57
Right, the point that I'm trying to make is you need to store the two anyway to fulfill the spec even if it doesn't say so (in p2p or fork choice or wherever). I can't come up with any other ways tbh. If you could provide any algorithm that achieves it, I'd love to hear.

Regarding fork choice spec storing ILs, could you review this one and provide your feedback? https://github.com/ethereum/consensus-specs/pull/4351

**terencechain** 13:01
I am missing something here. When you say furfill the spec, could you specify which exact part? Because in the fork choice spec, we don't even have to store two today

**jih2nn** 13:58
I'm referring to the screenshot above and this sentence from the EIP "To mitigate IL equivocation, FOCIL introduces a new P2P network rule that allows forwarding up to two ILs per IL committee member."

**terencechain** 14:06
Forwarding != storing. You can forward and then forget, except for the validator index, which you need for p2p dos prevention.

So to summarize, I think the node only needs to:

* Store an IL summary (just the validator index) to prevent P2P-level DoS
* Store one full IL (to forward to the EL later in the happy case)
* Store an equivocation flag (to avoid forwarding to the EL in the equivocation case)

It never needs to store two full ILs. Am I missing something? If not, then the current Prysm implementation has a bug I need to fix

**jih2nn** 14:11
Let's say an IL committee member A equivocated IL1, IL2 and IL3. You received IL1 and then IL2. According to your algorithm, you will forward IL2 and drop IL2. And then you receive IL3. You know that it's from equivocator but but you don't know if it's IL2 or IL3. So you would forward it but according to the EIP, you should not.

**jih2nn** 14:12
Also in Prysm's implementation, it seems it rejects when it detects an equivocation instead of ignoring it.
[attachment: image.png]

**terencechain** 14:24
I can't receive IL2 again. Libp2p prevents that, it has to be IL3, and I will not forward because I shall memember I saw two IL(s) from the same valdiator index

**jih2nn** 14:34
Got it. I was referring to the node as a whole but I'll also consider client implementation level next time. Thanks!

**terencechain** 14:35
I see where the confusion comes from. There's some underlying gossip sub logic that's abstracted away from the current P2P spec, and it's not obvious unless you trace it back to the phase0 spec. Definitely something we can make clearer overall

**jih2nn** 14:38
I guess it's this one: https://ethereum.github.io/consensus-specs/specs/phase0/p2p-interface/#why-are-we-overriding-the-default-libp2p-pubsub-message-id Let me read the whole doc through

**jih2nn** 23:30
As more people start to read FOCIL spec recently, I reduced the draft CL spec test PR into CL spec improvment. I've resolved all TODOs, improved the honest validator section and modified the existing test to pass. All CI passed. Please review it at your earliest convenience cc <@363800010518822915> <@1035747431461167125> <@993802539856314398> <@358120958726373381>

https://github.com/ethereum/consensus-specs/pull/4351

**jih2nn** 23:31
I'll be working on the CL spec tests on top of this branch. I'll open the CL spec test PR in few weeks.


### 2025-06-20

**grapebaba** 16:35
How will 6s slot affect 7805

**bridge-bot** 17:34
<julianzma> 6s slots and 7805 can be made compatible easily in my opinion. 

Two intersections points are:
1. Allowing IL committee members to execute block N-1 before creating ILs that constrain block N.
2. Ensuring the ILs have sufficient time to propagate to the proposer. 7805 budgets 3 seconds for 16 ILs.

EIP-7782 proposes 6s slots and sets the attestation deadline at 3s. To allow IL committee members to execute the previous block, ILs should only be propagated at, say, second 4.5. That leaves 1.5 seconds to get the ILs to the proposer. I think this is already possible as with 16 IL committee members the total IL size is 1 blob. Currently, we propagate 9 blobs + block in 2-4 seconds. However, if that is deemed unsafe, it would be reasonable to decrease to 8 IL committee members per slot as the number of IL committee members per unit of time from FOCIL then stays the same as in 7805. (16 IL committee members per 12 seconds). Then we have the exact same propagation time assumptions per IL with 6s slots as with 7805.

**bridge-bot** 17:34
<julianzma> 6s slots is also proposed as a headliner for Glamsterdam here: https://ethereum-magicians.org/t/eip-7782-the-case-for-2x-shorter-slot-times-in-glamsterdam/24616


### 2025-06-21

**ndeto.eth** 19:31
Hello folks,

I’ve been building FOCIL visualization into my tool, [**txpool-viz**](https://github.com/punkhazardlabs/txpool-viz), and ran into a challenge I’d appreciate your input on:

 The logs show inclusion-lists being generated for each slot (after a delay of around 25 blocks) and compared on every new block. However, most blocks are still marked as invalid. When valid inclusion-lists do appear, they only do so for a short period before going back to invalid.

I suspect this might be a performance issue on my end affecting how the kurtosis network behaves locally, but I’d appreciate any feedback before jumping to conclusions. Docker logs for txpool-viz container should help confirm when inclusion-lists start getting broadcasted.

You can quickly test it using:

```
kurtosis run --enclave my-testnet github.com/punkhazardlabs/ethereum-package@ndeto/feat/add-txpool-viz --args-file focil_params.yaml
```

Use this [focil_params.yaml](https://github.com/punkhazardlabs/txpool-viz/blob/9470e554a6aa87b335e6d934489611ece0baa947/focil_params.yaml) config. `txpool-viz` will be one of the services started by Kurtosis, and its web UI will be exposed in the output.

If you want to test with running nodes. It can also be run as a stand alone tool. Instructions are on the repo [**txpool-viz**](https://github.com/punkhazardlabs/txpool-viz) . I'd also appreciate a couple of devnet beacon urls for testing if it's possible 🙂 

Thanks in advance for any insights or tools you can share to help make txpool-viz  reflect EIP-7805 behavior accurately.

**ndeto.eth** 19:41
An example of how it looks when producing valid blocks
[attachment: FOCIL_-_video.mov]

**jih2nn** 20:03
ILs for slot N is used for the block for slot N+1. So I guess you need to fetch ILs with (blockNumber - 1).String() at here: https://github.com/punkhazardlabs/txpool-viz/blob/main/internal/focil/processor.go#L274

**ndeto.eth** 20:22
Thanks for pointing that out. I’ve updated the image for now. That said, the target slot discrepancies I’m seeing are often more than just one block and usually follow a consistent interval. For example, if the target slot is 80 and the transaction ends up in block 78, that same offset appears across other entries. I’ve been cross-checking the mined block numbers in the transactions tab. I suspect there’s more going on beyond the simple offset. Still digging into it. thanks again.


### 2025-06-23

**nero_eth** 10:36
This is how it looks like splitting full transactions from the signed IL object and putting them into a sidecar instead:
https://github.com/ethereum/EIPs/pull/9925

**soispoke** 10:40
can you give more context? I remember we decided not to go with txn hashes at the time because attacks in which txns are not available in the mempool

**nero_eth** 10:44
right, here we have both, the full tx (in the sidecar) + the hashes (in the signed object), so we can still enforce tx size limits. This would reduce the worst case equivocation proof from 16 KiB to 64 B (ignoring the other fields in the IL now), so ~99.61% decrease in size. Also, we could have some pull mechanism (instead of push) and first check if tx are already in the mempool, reducing bandwidth.

**jih2nn** 12:39
FYI, I believe it turned out the mempool was literally empty: https://discord.com/channels/595666850260713488/1210529202458071050/1362810157427331163

But after I gathered feedback from various people, it's more semantically make sense to put ILs in the `payloadAttributes` and use forkchoiceUpdated. Also, from what I've heard, the concern of overloading `payloadAttributes` seems not a thing. I'll share more details during the next breakout.

**jih2nn** 12:55
In general, I think it's good approach and quite common technique to reduce redundant packets. I also had received a comment from EL devs that propagating transactions on the CL layer is something new and looks sub-optimal. However, I'm not sold about this approach for following reasons.

0.
We had discussed this approach when writing the EIP but we decided to not go down this road because
- it's not a significant improvement compared to blobs and
- it comes with edge cases such as what happens when an includer doesn't broadcast their IL transaction intentionally.

1.
This approach seems to reduce redundant transaction propagation but I think we need at least benchmark to prove it's usefulness outweigh the added complexity. IMHO it would be more productive to put that effort on optimizing blob propagation.

2.
We plan to use gas limit instead of size limit. Using transaction hashes adds a little bit of complexity for checking gas limit. It's doable but not pretty I would say.

3.
AFAIK, CL devs don't want to depend on RLP while EL devs don't want to depend on SSZ.

**nero_eth** 13:07
The main motivation is not only *redundant packets*. It's the size of equivocations, especially since a hash is enough to prove equivocations. Thinking of witnesses that could potentially be added to FOCIL to make it better compatible with partial statelessness, we could then just do the same with witnesses - have them as a sidecar.

> it comes with edge cases such as what happens when an includer doesn't broadcast their IL transaction intentionally.
you'd just only accept messages where it comes together.

What complexity are you worried in specific in 1 and 2?

**jih2nn** 13:25
I was thinking with the pull-based mechanism in mind that you've mentioned. That increases complexity a lot. Without it, I feel like this is a premature optimization. Especially if this is to reduce overhead when there is an equivocation. The worst case adds a half of blob to the bandwidth and it's very not likely to happen every time.

> Thinking of witnesses that could potentially be added to FOCIL to make it better compatible with partial statelessness

Does it mean that this design is meant to be forward compatible with other proposals, e.g., somehow piggy-backing ILs to other data very nice and cleverly?

**nero_eth** 13:40
It's esseantially separating the full tx from the signed object. How you handle push/pull optimizations is a separate topics. Just mentioned it as this is something that _could_ be done.

**jih2nn** 13:44
That should be the crux of this change imo. I'm of the opinion that the complexity would outweigh the gains in terms of trade-off

**bridge-bot** 15:14
<julianzma> Iirc we decided not to go with tx hashes in the signed object and full txs in the sidecar because of the interaction between the EL and the CL and not wanting to put assumptions on the performance of the mempool. Curious whether <@520034910149410861> <@725415098331430932> think we should maybe reconsider?

**bridge-bot** 16:00
<terencechain> would this make it easier to cause a network split


### 2025-06-27

**soispoke** 11:25
hey just to get back to FOCIL with txn hashes:

We considered this last year https://meetfocil.eth.limo/focil-but-with-transaction-hashes/ but decided it was actually not a good idea because of the following attack vector it opens, described by <@520034910149410861> at the time:

Imagine you can now include 256 txn hashes per IL (given a size limit of 8kb). 

Now what you could do is send an IL with 256 hashes, but only send each tx to ~1/256 of the nodes right around the deadline. This means each txn is now rare in the mempool, and any txn missed by the builder would cause 1/256 nodes not to vote for its block. And this is just for one IL, for 16 ILs you potentially have 256*16 mempool txns to deal with (instead of just 16 objects, the ILs, to worry about if ILs contain full txns). 

And if you decide to say: all txns must be available for an IL to be enforced, then it becomes very easy to "nullify" a whole honest IL by introducing in it a tx that fails to propagate (e.g. you send it to the EL node of the IL proposer, but simultaneously propagate something conflicting in the mempool). 

Another think to deal with is how to deal with large txs. On the CL that's not a problem because of only propagating the hashes, but on the EL you can still end up requesting something large, e.g. someone could put a bunch of hashes corresponding to 100 KBs txs and force everyone to request them, and in particular making it harder for the builder to succeed (even if nobody is able to get all txs in time, many nodes might have at least one tx that the builder does not and vote against their block).

**nero_eth** 11:28
Validators would only accept messages that come with signed IL (with hashes) AND matching transactions. You'd check that the transaction hashes match the transaction before accepting the entire message.

**nero_eth** 11:29
It's different from the "FOCIL, but with transaction hashes" in the way that it would not replace full tx with tx hashes but take the full tx out of the signed object and enforce the signed object and the full tx are propagated together, as one object. This way, you reduce the proof size for equivocations

**soispoke** 11:32
ah ok it is quite different then it's purely an optimization based on separating objects got it


### 2025-07-02

**m.kalinin** 05:22
During yesterday's call there was a concern raised about introducing ILs into spec tests. My suggestion would be to extend the testing format by introducing  a new *optional* flag `inclusion_list_satisfied` (or any other name) to the `on_block` step (https://github.com/ethereum/consensus-specs/tree/dev/tests/formats/fork_choice#on_block-execution-step). This approach will work regardless of how exactly IL check is specced out


### 2025-07-03

**jih2nn** 09:49
I was supposed to share the summary of the discussions but jetlag didn't allow me. Let me share it before next week, sorry for this delay

**potuz** 16:11
Is there any serious writing on how does FOCIL look like on 6 seconds slots? Bonus points if there's one with ePBS. I don't care about specific timings but I do care about time distances for latency dominant messages

**soispoke** 16:23
this was the only thing written up afaik

**soispoke** 16:24
but a general intuition is that FOCIL wouldn't add any latency dominant messages, just ILs over the CL p2p network that have a max size

**potuz** 16:26
Thanks I read that one. Was hoping for something more detailed. By latency dominated I precisely mean small messages cause those are irrelevant from a bandwidth perspective and broadcast is dominated by a fixed latency per hop

**potuz** 16:28
I got like 4 DMs right after ACD to explain the argument I made for FOCIL in Glamsterdam, and I'd like to understand better the implementation and protocol complexity if I were to rebase it on top of shorter slots or ePBS, so as to have a realistic view and not just "hopeful" vibes.  It's hopeful though that Terence tells me that FOCIL becomes easier with ePBS than today but I still don't understand that argument

**bridge-bot** 16:32
<fradamt> FOCIL is only sensitive to slot times if we insist that the lists should be made with knowledge of the latest state, which I think is an unreasonable requirement, especially in a world with delayed execution

**terencechain** 17:32
With epbs, should we add auditable builder bid and optimistic attestation <@917367578966523934> proposed a while back? I was a fan of that but I'm not sure what the detail changes were. I think it was something like:
- Add IL bits to builders bid
- Proposer select bid only if it matches proposer's view of IL
- Attester freeze view of IL at `n-1` before slot start, and compare bid in beacon block with local view. Optimistic attest if IL bits match overwise vote for previous head
- Builder's payload must satisfy bid's IL bit list
- Next slot proposer build on empty of payload fails to satisfy

**terencechain** 17:33
Sorry, maybe we should bring ^ back to <#874767108809031740> channel


### 2025-07-04

**potuz** 00:27
Is the premise that the includer can send the list even before the head is chosen (cause it's not available yet for example) and the list is valid even though it may include tx that were already included before? This would be similar as if the includer in the vanilla version of FOCIL sent a tx with a past nonce, it's just ignored and automatically satisfied by any Payload but the list remains right?

**terencechain** 02:12
that's the repmise, but I dont know understand why in engine api call to `get_inclusion_list`, we woudl still require `parent_hash` has an input parameter. The head should be irrelevant here. 
The `inclusion_list` object is right, there's no parent hash nor parent block root field, the only thing we verify before import is the slot is correct and inclusion list committee root is correct

**soispoke** 07:55
yes that's the idea!

**soispoke** 07:56
currently, what we tell includers is to build ILs based on their current local head (to try to minimize the number of invalid txns in ILs) but it doesn't mean ILs are considered invalid if they're not build on the right head.

**soispoke** 07:58
what are the current ePBS candidate timings (e.g., attestation deadline, PTC) for 12 and 6sec slots, I can write a small doc about how ePBS and FOCIL work together for both if useful

**potuz** 09:38
We don't know, specially as they will probably vary with gas limits and blob count. But what I'll specify in the PR when Justin merges #3510 is along the following lines
Attestation deadline 2"
Payload available deadline: 3500--4000ms
Aggregation deadline 6"
Data available deadline 9"
PTC view freeze 11"

**potuz** 09:39
And all of them can be changed as we see fit

**anderselowsson** 12:07
Some documents include and some do not include a PTC view freeze. What is the most likely specification there, from the DA deadline up to the end of the slot?

**anderselowsson** 12:19
Yeah that is the gist of ABBs. One benefit is that the full attester set gets to ensure censorship resistance instead of the PTC.

**potuz** 12:21
Before Fusaka the freeze is unnecessary, but going with the DA signaling with PTC it becomes needed to guarantee the proposers view

**potuz** 12:25
Well, it's a little different though cause the attesters do so optimistically while in principle we can force the PTC to do the static check at least. But yeah the bit list approach is much cleaner

**soispoke** 12:34
why wouldn't attesters of slot N+1 do everything, as in validate execution + determine whether the payload satisfied IL conditions

**anderselowsson** 12:35
Then the proposer does not know what to build on.

**anderselowsson** 12:37
Why is that? The proposer's view is not definite even before Fusaka, in that it cannot ascertain the exact release of the payload. It just has a better hunch

**soispoke** 12:37
right, that makes sense

**potuz** 12:38
It gets worse with DA cause the proposer doesn't know if the block satisfied it. So if the PTC is telling it the blobs were or weren't available , the proposer can force that view

**anderselowsson** 12:40
Due to a proposer's ability to break ties on payload timeliness?

**potuz** 12:41
It's the freeze mechanism that allows the proposer to guarantee that everyone has his same view of the PTC. This is specially needed with a system like Francesco's that has an effective reveal boost of infinity

**potuz** 12:42
But notice that it's not much about the timelines of the Payload but about the DA

**soispoke** 12:42
is there rough consensus here that we should probably go with optimistic attesting at e.g., t=2s into the slot rather than having PTC members do the append-to-payload nonce and balance checks?

**potuz** 12:43
My preference here should be irrelevant since I haven't followed closely FOCIL implementation. From outside it seems much cleaner and simple to me. And you get a fast signaling by the full beacon committee

**anderselowsson** 12:43
Yeah what I wanted to understand is why it is not needed to freeze with a PTC, but needed with DA. The only fundamental change is that the proposer can ascertain that the payload is available, albeit that it might have been late.

**anderselowsson** 12:44
In the case of DA, it cannot even ascertain. That's the fundamental difference I see.

**potuz** 12:45
I think that's irrelevant. Attesters don't need to enforce that the Payload was late at all. If the proposer wants to build on top of a late payload that's fine

**potuz** 12:45
It is even the honest behavior

**anderselowsson** 12:46
Ok but that limits the guaranteed execution time for attesters

**anderselowsson** 12:46
Then they'll have to simply not attest to that payload if they do not have time to execute.

**potuz** 12:47
that is always the case

**anderselowsson** 12:47
But I can see how the PTC gives the proposer an "off-ramp" to elect to *not* build on the payload

**potuz** 12:47
you can't even import the CL block if it builds on top of a late payload

**fradamt** 12:47
Here is how I think it should work fwiw: https://hackmd.io/@fradamt/H1lyhls5Nel
Here there's a view freeze on availability, for attesters, but no such thing for the PTC votes

**potuz** 12:49
Ahh this is interesting, you're putting a freeze on the view of attesters of N+1 instead on the PTC attestations themselves

**potuz** 12:50
this makes sense as it allows the PTC attestations to come even later

**potuz** 12:52
~~I can't comment on the doc, but perhaps these~~
> votes are < 50% yes
Could be transformed also in a statement of the form "votes are > 50% no" , so as to have the three status: threshold for yes, threshold for no, not enough attestations.

**fradamt** 13:20
yeah not clear to me at this point if this should be a relative threshold or not. Not having a relative threshold is a bit weird because it means that under low participation any payload can be reorged. On the other hand proposer boost is not a relative threshold, so there's already very little guarantees under low participation unless everyone acts honestly

**potuz** 13:29
Yeah low participation or split scenarios are my concern

**soispoke** 13:30
ok so quick recap after talking with fradamt a bit more about this:

- Using the PTC to signal whether the proposer's IL bitlist included all ILs seen from PTC members might actually make more sense, because ultimately the IL conditions are about the payload, and using the attesters earlier on would mean a beacon block could get reorged because it failed to listen to some ILs and it accepted a non-inclusive bitlist from the builder. 

so I'll start from there, but lmk ofc if anyone disagrees

**potuz** 13:31
Well, I'm assuming the bit list is still in the bid and visible early on the CL block right?

**soispoke** 13:31
yes yes this doesn't change

**potuz** 13:32
Then I think it may depend on timings. If attesters have enough time to freeze their view there's an advantage on having this being a full committee. If timing is an issue I'd agree with Francesco

**soispoke** 13:34
having this be a full committee just because it's more difficult to bribe/control?

**potuz** 13:34
By the way I don't mean relative yes/no but only counting explicit no attestations as no, rather than the lack of yes attestation being counted as a no

**soispoke** 13:35
I don't think timings are tight in any case, just that it might be a tiny bit cleaner to group payload related conditions imo

**potuz** 13:35
And because there's more time to propagate and count those attestations than the PTC that we want to push to the limit cause it's only useful in case of attacks. Honest behavior doesn't care about the PTC attestations

**potuz** 13:35
Most nodes are super nodes

**soispoke** 13:36
ok yeah that's a good argument

**soispoke** 13:36
you don't think this matters? the cleaner separation?

**potuz** 13:38
It's not clear if it's a cleaner separation to me. As far as I understand, the optimistic attesting is a matter of forkchoice, not a matter of the payload. The attesters are signalling that the includers match their view. And includers are in the CL, not the EL

**anderselowsson** 13:38
Correct?
[attachment: consensus_outcome.png]

**fradamt** 13:44
yes, very nice 🙂

**fradamt** 13:47
about the previous discussion, what I was thinking is that, in a world with separation, it may be nice to have beacon proposers be *less* exposed to the FOCIL mechanism, meaning a beacon block could only be reorged due to FOCIL if it fails the post-check (which is basically deterministic given the bitlist and the associated ILs), versus also being exposed to reorgs due to accepting a "bad" (not sufficiently inclusive) bitlist

**fradamt** 13:47
But no strong opinion either way

**potuz** 14:44
This is a good point indeed, also not a strong opinion in my side as well, both seem reasonable to me.

**soispoke** 15:29
Does this look right? Decided not to add timings I don't think it adds much value, but we can definitely see the only tension would've appeared if ILs had to be built on the latest head to be considered valid (e.g., using the PTC signal). Since it's not the case I don't really see where we would have conflicts so far
[attachment: FOCIL.drawio_7.png]

**anderselowsson** 15:41
I also do not have a very strong opinion. Not yet at least. Need to understand how the PTC design is intended to work without the view-freeze and with the new DA design? In ABBs, the proposer of slot n can always opt to take a block that it is certain about satisfying the ILs. With the PTC, the proposer of slot n+1 does not have the luxury of choice and IL satisfaction can be very uncertain upon late IL release if the builder made a tight choice.

**terencechain** 17:36
For PTC, we don’t need to execute the payload to verify IL satisfiability, right? It just compares the bitlist and checks whether the transactions are included. But what if there are IL bits that aren't part of the payload, wouldn’t we need to execute the payload to determine if they *could* have been included or not?

If no one feels strongly about using attesters or the PTC, then I’d like to explore both options from an implementation perspective. That gives us the least risky path forward...

**anderselowsson** 19:15
> If no one feels strongly about using attesters or the PTC, then I’d like to explore both options from an implementation perspective. That gives us the least risky path forward...

Agree we should explore both. But first we need a specification for how the proposer and attesters should interpret the PTC vote in terms of the ILs under no freeze. I don't think there is one? There are options such as parties involving their own view in the decision and/or adding a margin within which the proposer gets to decide, etc.


### 2025-07-07

**soispoke** 07:56
the PTC here only checks the IL bitlist condition is satisfied (would be the same thing if attesters of slot N had to vote on IL bitlist), this is what is sometimes referred to as "split enforcement" because the attesters of slot N+1 do the whole validity (nonce and balance) checks

**terencechain** 13:15
> the PTC here only checks the IL bitlist condition is satisfied
This is against the payload or just local view? Because one difference is here PTC should already have the payload vs attesters of slot N (at earlier interval) dont have the payload yet and could only check against local view
I dont mean execution here, I just mean making sure the IL txs exist in the payload (that's it)

**soispoke** 13:58
ah yeah I was only thinking about post execution but a simple "IL txns inclusion" view check would actually be quite nice for the PTC to do

**potuz** 14:03
checking that the IL tx exist in the payload is kinda useless isn´t  it? if they are all there you get a plus, but if they aren't? what is the PTC to do? the txs may be out because they were already satisfied correctly, and the PTC can't find this out without executing

**soispoke** 14:05
yeah the added confidence boost even if one-sided might be worth doing this quick check? shouldn't be the reason why we use the PTC over attesters but if we do, might as well check this?

**terencechain** 14:07
well, the background of my question is driven by implementation. To verify this, I would need to add an execution engine API call, since the CL client alone isn't not enough, we need the EL client for that. I agree it's not very useful, so in this case, it's better to avoid the added implementation complexity

**jih2nn** 14:09
Here is an article about the discussions on the [CL spec PR](https://github.com/ethereum/consensus-specs/pull/4351): https://hackmd.io/@jihoonsong/S1c2dhMrle  Please review it and provide some feedback when you have some time. (Tagging people who were in the call <@425572898787426305> <@592004585506340885> <@993802539856314398>)

**jih2nn** 14:13
Bumping discussion on introducing IL broadcast deadline at 12s to avoid split view by equivocating ILs. This was brought up in the last breakout call cc <@725415098331430932>

**jih2nn** 14:18
I think this is a remnant of historical changes. IIRC, it reflects the EIP's IL Committee Members section: `If no block is received by t=7s, they should run get_head and build and release their ILs based on the node’s local head.` Do we want to change both the EIP and engine API?


### 2025-07-08

**jtraglia** 12:46
Very well written <@845691100072509460>.

For IL validation, I'm in favor of `ExecutionEngine.is_inclusion_list_satisfied` without modifying `state_transition` for the reasons you stated.

For IL placement, I'm slightly in favor of option 3 because I like having an `on_inclusion_list` function as this is consistent with other parts of the spec. Not at all a strong opinion on this.

**jih2nn** 14:25
Thanks for the feedback. Does being consistent with other parts mean modifying the fork choice store via the fork choice handler?

**jtraglia** 14:53
Not sure, but I suppose the answer is yes. But I’m open to whatever makes most sense.

**m.kalinin** 16:34
Great writeup! I would suggest to have a separate `is_inclusion_list_satisfied(store: Store, block_root: Root) -> bool` function, and then inside of this function fetch IL transactions and make a call to ExecutionEngine. I think we should use `EXECUTION_ENGINE` constant as it is done in the `state_transition` rather than passing the engine as a parameter to `on_block` handler.

Personally, I am in favour of a separate `InclusionListStore` that encapsulates all the logic specific to ILs including `on_inclusion_list` handler. Then `is_inclusion_list_satisfied` function can obtain an instance of `InclusionListStore` via `get_inclusion_list_store()` function that abstracts instantiation of the `InclusionListStore`.

I think with the above design we have `Store` and IL functionality as loosely coupled as possible and at the same time an interface to check ILs in the `on_block` pipeline.

On the testing side. We could add a new test format to test ILs logic including equivocations and CL clients will have an option to support this new test suite or not, this suite will be based on the `InclusionListStore` and `on_inclusion_list` handler. And also extend fork choice tests with `is_inclusion_list_satisfied` flag which tells the CL client whether a block's IL satisfied our not -- this is to test an impact of IL status on the fork choice separately from the logic of ILs processing.


### 2025-07-09

**jih2nn** 04:32
Thanks for the feedback! Using `ExecutionEngine` constant inside `is_inclusion_list_satisfied(store: Store, block_root: Root) -> bool` sounds good. I think this approach better aligns with the spec.

What would be the signature of `on_inclusion_list` in your mind? Based on the suggested test vectors covering IL equivocation, I assume it's `def on_inclusion_list(store: Store, signed_inclusion_list: SignedInclusionList) -> None` in option 3 that calls `store_inclusion_list(store: InclusionListStore, inclusion_list: InclusionList, is_before_view_freeze_deadline: bool) -> None`?

**m.kalinin** 06:28
I think `on_inclusion_list` can also have an `InclusionListStore` as a param

**jih2nn** 06:49
Wouldn't it be better to call `get_inclusion_list_store()` inside `on_inclusion_list` just like `is_inclusion_list_satisfied` does?

**m.kalinin** 07:00
I think in this case it doesn't matter much, `on_inclusion_list` is a handler specific to IL logic and encapsulated in an IL module. It can call `get_inclusion_list_store()` but it is also fine if it has the store as a parameter

**jih2nn** 07:05
Just to clarify, in here, does `on_inclusion_list` have both FC store and IL store, or just IL store?

**mariusvanderwijden** 08:17
^ <@&595685821026271242>

**m.kalinin** 08:39
it should have both, because `Store` is used to compute the time into a slot. Perhaps, it is better to obtain `InclusionListStore` via a method call, then the signature of `on_inclusion_list` will be similar to other event handlers

**jih2nn** 08:45
Yes and on top of consistent signature, I think having only FC store is better because explicitly obtaining `InclusionListStore` and calling its method gives us clearer separation of the IL module.

**m.kalinin** 08:53
Right, `on_inclusion_list` handler is already specific to ILs logic, this is why additional separation isn't required IMO. But the unified method signature argument is appealing to me


### 2025-07-10

**soispoke** 11:20
sharing a post on the compatbility between ePBS and FOCIL: https://ethereum-magicians.org/t/epbs-focil-compatibility/24777


### 2025-07-11

**jih2nn** 13:04
[The CL spec revamp PR](https://github.com/ethereum/consensus-specs/pull/4351) has updated. For easier review, the [change log](https://github.com/ethereum/consensus-specs/pull/4351#issuecomment-3062254037) is attached. Please review it when you have some time cc <@425572898787426305> <@592004585506340885> <@993802539856314398>

**jih2nn** 13:14
FYI, now I'll be working on the EL spec. I think having the specs ready first would be nicer. I would come back to the CL spec test afterward.


### 2025-07-15

**jih2nn** 08:29
FOCIL breakout in <t:1752588000:R>! https://github.com/ethereum/pm/issues/1622

**poojaranjan** 13:58
Zoom Link: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

YT: https://youtube.com/live/tklQ_9NaoM0?feature=share

Twitter: https://x.com/i/broadcasts/1mrxmPaPRokJy

**potuz** 14:23
Missed the breakout stuck in traffic, did you guys go over Thomas' document on the compatibility with ePBS?

**jih2nn** 14:29
We did but we'd like to give a presentation about it in the next breakout call. It would be really nice if you could join us and provide some feedback! It's July 29th 14:00 UTC.


### 2025-07-16

**jih2nn** 13:32
Summary of breakout #15: https://github.com/ethereum/pm/issues/1622#issuecomment-3078556787
Shorter summary of breakout #15: https://x.com/jih2nn/status/1945476588143063398


### 2025-07-17

**nc1234** 01:01
Gonna update Lodestar's focil branch to reflect the latest focil spec change. Is there any outstanding spec change other than adding `inclusion_list.md` as noted [here](https://github.com/ethereum/consensus-specs/pull/4351#pullrequestreview-3023153485) ? I guess execution apis need to be updated too

**potuz** 01:33
Have you guys tried some geographically decentralized devnet? It'd be nice to have numbers on propagation time for ILs. More than the say p99 that we typically use, I'm interested in dispersion because of the merge view window

**nc1234** 01:48
<@845691100072509460> Do you wanna rebase focil on top of fulu instead of electra? https://github.com/ethereum/execution-apis/pull/609/commits/1c22e31fb7ffab128e48ba2b0b6da9d469382bbe

**nc1234** 01:49
I guess rebasing on top of fulu should be fine, apart from the fork digest change, I don't think any of fulu's change would impact focil interop (ie. peerDAS, BPO fork)

**jih2nn** 04:00
The CL spec has been merged and the change of adding `inclusion_list.md` is merely a restructuring. But execution-apis has some changes in queue: https://github.com/ethereum/execution-apis/pull/609#issuecomment-3061117213

**jih2nn** 04:02
We'd like to but as we already have 5+ clients made interop, it would require all of them to change. We postponed that decision until we're in a right momentum, i.e., FOCIL being SFI'd. As this would turn out soon, how about waiting a bit more? Is it going to be a lot of pain for Lodestar if we remain on Electra?

**jih2nn** 04:04
No we haven't. But we have Docker images and Kurtosis config so it's feasible.

**nc1234** 04:23
Not really. Just that our main branch has some fulu changes, and rebasing our focal branch on top of main branch means eip7805 fork is placed between Electra and fulu which is a little awkward but not a big deal

**jih2nn** 04:27
Whether FOCIL make it to Glamsterdam or not, it has to be rebased onto Fulu (or later fork) anyway. ~~I guess some clients go ahead to Fulu and make interop is fine? We could try the Fulu interop between Lodestar and Teku. What do you guys think? <@1035747431461167125> <@993802539856314398> (FYI, Teku also expressed their interest in rebasing onto Fulu.)~~ Once FOCIL gets CFI'd or SFI'd, its spec needs to change to be compatible with other EIPs. I guess it's better to wait until we have that (draft) spec.

**jih2nn** 06:38
Following this [suggestion](https://github.com/ethereum/consensus-specs/pull/4351#pullrequestreview-3023153485), I opened a PR that adds `inclusion-list.md` to EIP-7805 spec: https://github.com/ethereum/consensus-specs/pull/4446

Please review it when you have some time <@425572898787426305> <@592004585506340885>

**potuz** 09:20
Oh interesting, I would have kept those in `fork-choice.md` as it's literally affecting it. Wonder what <@520034910149410861> thinks. <@425572898787426305> what's the rationale for this separation, you mention keeping forkchoice clean but it would be similar to not touch beaconchain.md and add new helpers to separate files per fork.

**m.kalinin** 09:26
The idea is to encapsulate all IL management logic (processing equivocation and storing ILs) into a separate doc focused on ILs (similar to light client stuff). And update FC spec only with the changes that are forkchoice related.

**m.kalinin** 09:27
I am not sure which way is better from the implementation perspective, from the FC spec side it is cleaner to see only relevant changes in it

**m.kalinin** 09:28
Should the IL management logic change in the future the FC spec can remain stable

**potuz** 09:32
The MD files are never seen outside of fork scope, that is, there is no "global" `forkchoice.md` file, rather all is anyway piled on the same minimal or mainnet Python file by the build system. Therefore when you look at any of the forkchoice markdown file you are looking at a specific fork and therefore it makes sense to me too see all changes that affect forkchoice there, in the same place, rather than having to find new files to see where they are implemented. 

I do like the argument about future changes though

**m.kalinin** 09:38
I am personally not satisfied with the current level of modularity of the spec, it is very low, but that's a different conversation. Moving IL logic that is not related to a FC and pretty well encapsulated in a separate submodule would make a lot of sense to me. Currently we have `state_transition` as a separate module from FC spec perspective that has an interface called by FC handlers. Making IL aside to the `fork_choice.md` and providing a stable interface to interact with the IL part of the system looks similar to me in a way

**m.kalinin** 09:41
If for any reason devs think that putting everything into one file provides a better readability and makes it easier to implement then we may not accept the proposal

**jih2nn** 09:45
Besides `inclusoin-list.md`, what would you do to improve the level of modularity of the spec?

**m.kalinin** 09:50
Ideally, reward, inactivity leak, FFG subsystems could be separated from the state transition and then called from the main function. I know the complexity (and especially the implementers complexity) might not worth it, but it will make it easier to reason about and introduce changes to these parts of the protocol

**jih2nn** 10:10
Added a description to the PR that explains this modularity approach for better clarity.

> This can be considered as adding another module that is responsible of inclusion list. To represent some of the relationship between the fork-choice module and others in a simple diagram, it would look like this: [Beacon chain] — [Fork-choice] — [Inclusion list].


### 2025-07-18

**jih2nn** 10:21
Have you guys tried some geographically


### 2025-07-19

**terencechain** 21:56
Just rebased prysm `focil` branch against latest `develop`. Tested kurtosis and it's working
it's still on top `electra`


### 2025-07-20

**jih2nn** 08:47
Just rebased prysm `focil` branch


### 2025-07-29

**soispoke** 08:18
Today during FOCIL breakout #16, I'll do a presentation on ePBS and FOCIL compatibility, going into what the slot structure looks like if you ship both

Link to post: https://ethereum-magicians.org/t/epbs-focil-compatibility/24777
Link to agenda: https://github.com/ethereum/pm/issues/1646

**poojaranjan** 13:43
Stream at 
YT: https://youtube.com/live/E5VY5LgEEk8?feature=share
X: https://x.com/i/broadcasts/1djxXVrLvwyGZ

**poojaranjan** 13:55
Zoom: Zoom Link: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**philngo** 14:06
You can lock down the room via zoom settings

**potuz** 14:07
just open a new link

**potuz** 14:07
we're all here

**philngo** 14:07
Suspend participant activities
[attachment: Screenshot_2025-07-29_at_10.06.54.png]

**potuz** 14:07
amazing how people have time to waste

**terencechain** 14:08
which is the new zoom link?

**poojaranjan** 14:08
Join Zoom Meeting
https://us02web.zoom.us/j/81433312031?pwd=OxURzIUN5u9lzzKw6S6FMs1fCRcoDa.1

Meeting ID: 814 3331 2031
Passcode: 739464

**jih2nn** 14:08
We need CR to presentation censorship

**terencechain** 15:11
One take away from the call is we might want to remove `parentHash` from `engine_getInclusionListV1`, such that to build an inclusion list, just give me a list of censored txs based on your subjective view vs a list of txs + valid on top of this parent hash. 

This reason we want to do this for epbs is because PTC deadlne for blob will always be later than IL submission deadline, so using `parentHash` in epbs would likely always be a slot delayed. Without `parentHash` you could at least import txs more timely and just rely on attesters to filter them out 

cc <@845691100072509460> <@725415098331430932> 

reference: https://github.com/jihoonsong/execution-apis/blob/1c22e31fb7ffab128e48ba2b0b6da9d469382bbe/src/engine/experimental/eip7805.md#engine_getinclusionlistv1

**poojaranjan** 15:46
Recording: https://www.youtube.com/watch?v=gjWReOSaT-o


### 2025-07-30

**nero_eth** 05:07
Are the parts around IL equivocations speced already?

**jih2nn** 05:45
Yes: https://ethereum.github.io/consensus-specs/specs/_features/eip7805/inclusion-list/#new-process_inclusion_list

**nero_eth** 05:46
ah wait, I meant the equivocation proof that proposers include?

**jih2nn** 05:49
There is no equivocation proof. The equivocating ILs itself are proof

**nero_eth** 05:51
right, but aren't proposers supposed to signal for which ILs they saw equivocations? Like, I'm the proposer and I exclude a certain tx because it was on an IL that had an equivocation. How would I proof that?

**jih2nn** 05:55
The equivocating IL will continue propagated over the P2P network and attesters should have enough time to listen to it

**nero_eth** 05:57
I see! So, proposers would also need to propagate equivocating ILs, but not include them in their blocks. This would ensure that the attesters of their slot should see them and validate that certain transactions were rightfully excluded.

**nero_eth** 06:00
Makes sense yeah. These ILs still need to propagate through the whole network though. How is this done? Is there a global topic for ILs?

**jih2nn** 06:00
Yes and not only IL proposers but also other validators as well

**jih2nn** 06:00
https://ethereum.github.io/consensus-specs/specs/_features/eip7805/p2p-interface/#inclusion_list

**nero_eth** 06:05
It would probably reduce bandwidth if there'd be a separate topic for equivocations + having a rule that you never forward a second IL from the same member. But ya, not sure, more a random thought.

**soispoke** 06:06
ah can you say why you think it would reduce bandwidth in principle? the number of ILs propagated would remain the same with 1 or 2 topics no?

**nero_eth** 06:12
Yeah you're right. Doesn't make sense, never mind. Only if you somehow be able to make the equivocation message smaller.

**nero_eth** 06:15
or.. you don't propagate equivocations at all but let the proposer do an equivocation proof in the block. Then, validators wouldn't need to propagate 2 ILs on the global topic but instead, if the proposer saw an equivocation, it would be proven in the block (for that, you'd probably need to separate signature from full txs to make it smaller and prevent free DA).

**jih2nn** 06:28
ILs are not part of the block but putting equivocation proof there might not be ideal

**nero_eth** 06:32
Why?

**nero_eth** 06:36
Assuming they can be made small (128 bytes), we'd have slightly bigger blocks but wouldn't need to propagate additional `INCLUSION_LIST_COMMITTEE_SIZE * MAX_BYTES_PER_INCLUSION_LIST`.

**jih2nn** 06:36
Not about size, just semantically. That's how I feel it

**soispoke** 06:38
we would also need to know how much time it takes to generate the proof, and to verify the proof so it would open a design space that's quite large

**nero_eth** 06:38
this is a simple merkle proof. I had the PR for that already

**soispoke** 06:38
but merkle proofs are known to be quite big (relative to other proofs)

**nero_eth** 06:39
not in ssz

**nero_eth** 06:40
it's just comparing two attestation objects as defined here:
https://github.com/ethereum/EIPs/blob/05945305ba18c8a7764871b0af7fffeab61bad0b/EIPS/eip-7805.md

should be a few hundred bytes max

**nero_eth** 06:43
This would reduce the absolute number of data downloaded per validator  but contribute a bit to history (not saying this is an issue). I don't see the semantics argument.

**soispoke** 06:44
so it would go like this right?
- builder sees two ILs from the same sender
- it doesn't include any of the ILs, and generates an equivocation proof for it, and then includes that proof in its block header 
- attesters have to verify the IL proof, and if it's all correct it means they wouldn't expect txns from these ILs to be in the builder's block

**nero_eth** 06:45
We generally architect things around one entity proving - others verifying ( e.g. this is how slashing proofs work) so, this feels like semantically correct instead of requiring everyone to do additional work.

**nero_eth** 06:46
yeah right, attesters would check the equivocation (almost the same as the p2p check today) and then don't enforce those txs

**nero_eth** 06:46
if attesters saw more equivocations they wouldn't care (and woudn't forward them).

**terencechain** 06:47
it's also implementation complexity, today focil does not touch beacon block and it's quite nice, if we have to make beacon block changes then implementation and spec complexity increases linearly  
if we really want to save bandwidth, under equivocation case, another option is to use ssz optional for `transactions` field, such that it's either 32 bytes or a whole list of txs. So on the 2nd inclusion list, the node could gossip the 32 byte instead of full txs instead

**nero_eth** 06:48
but then you'd need signatures over both, with and without transactions. At that point the separation is cleaner

**terencechain** 06:49
its the same signature right, just hash tree root the entire list of txs

**terencechain** 06:49
we do this for payload vs payload header as well

**nero_eth** 06:50
I agree with the header field changes. This would be additional complexity that might not be worth it but unsure.

**terencechain** 06:50
yes, agree on complexiity, everything is complexiity at this point, the tradeoff here is using ssz optional which is [unproven in client implementation] for the inclusion list's transaction field

**nero_eth** 06:52
you're right yeah, this sounds even simpler!

**nero_eth** 07:04
So, validators would forward the full attestation object but for every equivocated IL, they replace the full transactions with the hash tree root of `Transactions` , making the object smaller while still being able to prove equivocations.

**potuz** 14:57
During the last call I mentioned a problem that seems to be a fundamental issue of the interaction of FOCIL with any system with a late DA check: the IL includer needs to make their IL without knowing the validity of the latest payload. I know you guys have talked about this problem before but this channel is very hard to follow. I think I've read Francesco say that building ILs with a not fresh head is not much of a problem (it just makes the IL less valuable perhaps by including tx that may not be includable). Some particular details that are valid for the current flavour of ePBS are:
- Includers will know the txs that have been included
- Includers may even know that the payload execution is actually valid
- Includers may know their own columns are available, and if they are supernodes they may know the full payload is available

However, a non-supernode will now know if the payload is available. The risk is that an includer fails to include an actual censored tx because it sees it in the payload, but the payload reverts by not being available. 

This is one of those instances in which assuming a minimum number of supernodes solves the problem at the protocol level: if there are enough supernodes we can guarantee up to a level of probability that there will be one includer that is a supernode and therefore will include the censored tx that was in the payload.

**soispoke** 15:08
> but the payload reverts by not being available

here you mean a blob is not available right, not the execution payload

**soispoke** 15:18
A few thoughts:
- Didn’t think of the supernode idea, I think that’s neat. I have no idea how many supernodes we expect to have in the network when peerDAS goes live tbh
- A builder reveal a payload but then reverting it because a blob is not available means it would lose its bid right? So the cost of censoring a given transaction using this strategy is basically foregoing any profit made in a block, and is not really better economically than just causing a missed slot?
- And then in practice you also have the reputational damage a builder reverting payloads would cause to its order flow providers

**potuz** 15:30
Yes, more than the attack angle I'm worried about the inclusion list construction algorithms. And more generally how mempool management works in a world of decoupling payload and DA validity. This is a topic of discussion more for the <#874767108809031740> channel than here perhaps but the issue is that the engine will receive a `notify_NewPayload` and start executing it to check it's validity. It returns VALID and I assume (cc <@360491619402776577> to correct me) that any txs that were included in the payload are pruned from the mempool. Now later on the payload is declared not available and thus those txs that were prunned should be includable again.  It would be much better if the mempool prunning happens on FCU rather than new Payload (perhaps that's the EL behavior?). 

Interestingly everything mentioned above can actually happen today, since the CL validates DA and the EL validates execution.  What gets' more complicated is what should be the strategy of an includer that is not a supernode? If we go with the vanilla algorithm which is look at all txs in your current mempool that are includable then the behavior would be as follows. 

If prunning happened on newPayload: then txs that were included in the payload will no longer be included, in the happy case this is exactly what we want. 

If prunning happened on FCU: then txs that were included in the payload will be included again in the IL, in the happy case this will render most ILs useless.

**mariusvanderwijden** 15:33
We put the transactions back into the txpool if a head is reorged

**potuz** 15:40
yeah but this happens before it's reorged

**potuz** 15:40
it happens even before it's head

**potuz** 15:40
so when is the prunning on NewPayload or on FCU?


### 2025-07-31

**jih2nn** 02:59
Summary of breakout #17: https://github.com/ethereum/pm/issues/1646#issuecomment-3138396905
Shorter summary of breakout #17: https://x.com/jih2nn/status/1950753047128215957

**abcoathup** 05:04
I've added links to these on Eth Magicians
https://ethereum-magicians.org/t/focil-breakout-16-july-29th-2025-14-00-utc/24942/2?u=abcoathup

**jtraglia** 14:30
Hey <@845691100072509460> & <@725415098331430932>, I made some changes to FOCIL specs in this PR. When you have time, could you review it and make sure I didn't break anything 🙂
https://github.com/ethereum/consensus-specs/pull/4476

**jih2nn** 14:57
Will do as my first task tomorrow!

**boma_naps** 20:21
Hey <@845691100072509460> please am not sure why but this is not working 
jihoonsg/prysm-beacon-chain-focil:9d26fe2
jihoonsg/lighthouse-focil:92c22ed
this one I think likely arm64 vs amd64
And then lastly ethpandaops/teku:Focil due to a config parsing error 
any idea on this?


### 2025-08-01

**jih2nn** 03:06
What's the log?

**boma_naps** 12:19
Prysm beacon chain image is broken then teku:Focil is throwing a configuration error the image is expecting a different formate for the BLOB_SCHEDULE and for some reason the Ethereum package is generating a config teku can’t parse
Lighthouse is my fault am using a different system arm64 vs amd64

**boma_naps** 12:20
Only lodestar and Geth is working perfectly for me


### 2025-08-07

**jih2nn** 17:43
Sorry for late reply Boma. Would be okay for you to just use what's working for now? I guess there will be lots of changes to be made, e.g., rebase onto Fulu and ePBS, so we are not likely to have up-to-date clients in a very short term.

**boma_naps** 17:51
No problem currently what I went with


### 2025-08-11

**jih2nn** 15:52
FOCIL Breakout #17, August 12, 2025, 14:00 UTC: https://github.com/ethereum/pm/issues/1676

Please add an agenda, if you have any!


### 2025-08-12

**jih2nn** 12:47
Live stream and Zoom links thanks to <@642887713246150666> 

Livestream:

- YouTube: https://www.youtube.com/live/H0RcZa5h8GM?si=5OHzoT5OSM7dZWFf
- X/Twitter Livestream Link: https://x.com/i/broadcasts/1kvJpyMvwjgxE


Join Zoom Meeting
https://us02web.zoom.us/j/84332720478?pwd=xtSJe8qQACMD8m8UaPWNahzM8gmaKx.1

**jtraglia** 16:13
<@845691100072509460> I made this PR to rebase EIP7805 onto Fulu. Please review when you have time.
https://github.com/ethereum/consensus-specs/pull/4502


### 2025-08-13

**jih2nn** 08:47
Looks great! I've left one question.

**jih2nn** 09:52
Summary of breakout #17: https://github.com/ethereum/pm/issues/1676#issuecomment-3182994108
Shorter summary of breakout #17: https://x.com/jih2nn/status/1955567914725363835

**pellekrab** 19:59
<@845691100072509460> Could you add my impl for Reth to the 'FOCIL for Implementors' wiki? Here is the branch: https://github.com/PelleKrab/reth/tree/focil_impl


### 2025-08-14

**jih2nn** 03:23
Could you remind me when you succeed in (or very close to) the interop? I'd like to keep the list with well-maintained ones :)

**pellekrab** 05:17
I have it working with light house right now. And other CL clients had no issues but they were missing a one thing or another, so they weren’t

**jih2nn** 09:53
Reth <> Lighthouse doesn't work. Other client combination as well. Of Lighthouse logs, this line seems important.

```
[cl-1-lighthouse-reth] Aug 14 09:51:41.004 WARN  Not ready for Eip7805Readiness                hint: "try updating the execution endpoint", info: Execution endpoint does not support eip7805 methods: Required Methods Unsupported: engine_getInclusionListV1 
```
[attachment: Screenshot_2025-08-14_at_6.52.13_PM.png]

**sibkatya** 09:56
Added tiny fix for Lodestar, so, Geth + this Lodestar image  `sibkatya/lodestar:focil
` should work

**jih2nn** 09:58
Nice! What was the fix?

**sibkatya** 09:59
https://github.com/ChainSafe/lodestar/pull/8094

**sibkatya** 10:00
you can try rebuild an image from the focil branch

**jih2nn** 10:16
It works well, thanks! FYI, devops team automatically updates docker image so you could use `ethpandaops/lodestar:focil`.

**jih2nn** 10:17
Also you might want to add `--platform linux/amd64,linux/arm64` flag when building the docker image to support multiplatform :)

**jih2nn** 14:22
The [engine API spec](https://github.com/ethereum/execution-apis/pull/609) has been updated and here is the [change log](https://github.com/ethereum/execution-apis/pull/609#issuecomment-3188627574).

**pellekrab** 16:01
Weird, could you send me your kurtosis config? or are you using a different lighthouse branch then the one in the FOCIL Implers Hackmd?
[attachment: image.png]

**sibkatya** 16:02
For me LH also didn't work a couple of weeks ago

**jih2nn** 16:02
I used this one (Reth image is built based on your branch):
```
participants:
  - el_type: reth
    el_image: reth-focil:latest
    cl_type: lighthouse
    cl_image: jihoonsg/lighthouse-focil:92c22ed
network_params:
  genesis_delay: 20
  electra_fork_epoch: 0
  eip7805_fork_epoch: 1
  seconds_per_slot: 6
  num_validator_keys_per_node: 256
snooper_enabled: true
additional_services:
  - dora
  - tx_fuzz
  - spamoor
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
```

**pellekrab** 16:06
Ok yeah I was using https://github.com/sigp/lighthouse/tree/electra-focil. Also what is the reason for removing the vc_client?

**jih2nn** 16:06
You don't need vc_client for Lighthouse. Prysm requires it because of its design

**0xunclebill** 17:40
this is the correct lighthouse branch: https://github.com/eserilev/lighthouse/tree/electra-focil-branch

I havent touched it in a few months, but last I checked it was able to interop with the other cl clients

**pellekrab** 18:41
Jihoon what is different about your lighthouse fork?

**0xunclebill** 23:31
Jihoon is using the correct fork I believe


### 2025-08-15

**jih2nn** 02:25
See the commit history. The tag is a commit hash.

**jih2nn** 13:02
The Geth prototype has been updated to reflect the latest execution apis spec. In Kurtosis config, you can still use the Geth image of old version as follow: `el_image: jihoonsg/geth-focil:dffb273`

You can access the updated Geth image as follow and please refer to this [change log](https://github.com/ethereum/execution-apis/pull/609#issuecomment-3188627574): `el_image: jihoonsg/geth-focil:1a1adcd`

Hope this helps when rebasing FOCIL onto Fulu. cc <@1035747431461167125>  <@363800010518822915> <@993802539856314398> <@358120958726373381>


### 2025-08-23

**pellekrab** 21:18
Can someone tell me what I am missing in my understanding of FOCIL? Can builders not just fill up blocks with fake noop tx's and effectively get out of having to add IL tx's? Julian's paper mentioned other IL rules that sounded better, like requiring a percentage of block space to go to IL tx's.


### 2025-08-24

**0xunclebill** 00:01
The transactions in the Inclusion generated in slot n-1 are required to be included in block N. A builder building a block without including those txs is effectively producing an invalid payload

**potuz** 00:24
The point he's making is that a builder can fill their block with any tx to not include the FOCIL txs, yes, this is doable but not for long.

**pellekrab** 00:41
What is the "not for long" solution you are referring to?

**potuz** 00:42
Filling the block increases the gas price. Filling the next one will be more expensive. And the censored tx will be included again in the IL

**pellekrab** 00:52
Oh ok, that makes a lot more sense now, I didn't think about that. Are there any estimates on how many blocks it would take to make a censored FOCIL block unprofitable? I am assuming it would be pretty quick.

**potuz** 00:54
It's a bit tricky cause it's not exponential and it depends if the censored party is willing to raise the price or not. The most serious study about this I know is from <@1093576549594308778> he can point to the article

**sky.cactus** 04:32
It is immediately unprofitable to block stuff.

**sky.cactus** 04:32
It gets more and more expensive the longer you do it, but it is never "profitable".

**sky.cactus** 04:39
In the average case, the cost to stuff the first block is `base_fee * block_gas_limit * 0.5`.  Stuffing the next block (in the average case) would cost `1/8` more, the next `1/8` more than that, etc.

**sky.cactus** 04:40
Cost to stuff doubles about every 6 blocks (72 seconds).


### 2025-08-26

**nc1234** 00:30
I have a question: because we add `inclusionListTransactions` field to `PayloadAttributesV4`, that means we also need to update beacon apis' [eventstream](https://github.com/ethereum/beacon-APIs/blob/33b6bb789cc301bab7ec2e865f89073341cea6ba/apis/eventstream/index.yaml#L121), that means we need to deal with ssz

**nc1234** 00:31
In ssz's context `inclusionListTransactions` will be a list, so we need give it a max length

**nc1234** 00:36
~~The problem is, there is no limit on number of IL txs. `InclusionListStore` at most can store `INCLUSION_LIST_COMMITTEE_SIZE` ILs,  and each IL can be at most  `MAX_BYTES_PER_INCLUSION_LIST` large for each (slot, ilc_root). <@845691100072509460> <@592004585506340885>~~
Looks like it is `inclusionListTransactions` max length is going to be `MAX_TRANSACTIONS_PER_PAYLOAD * INCLUSION_LIST_COMMITTEE_SIZE`

**nc1234** 01:19
Also looks like engine API spec is missing [`is_inclusion_list_satisfied`](https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip7805/fork-choice.md#new-is_inclusion_list_satisfied) is that right? Or is it referring to `engine_newPayloadV5`?

**nc1234** 03:38
If an ILC member broadcasts two ILs, their contents are the same, except transactions are in different order, would that count as equivocation? From this [condition](https://github.com/ethereum/consensus-specs/blob/08066798d2f144b4ae63222cc0537c512ae00c00/specs/_features/eip7805/inclusion-list.md?plain=1#L68) the order of transactions must be equal

**jih2nn** 05:08
Do you want to include this in your [PR](https://github.com/ethereum/beacon-APIs/pull/490)?

**jih2nn** 05:12
That's actually a conceptual API for spec writing. Using `newPayload` makes the CL spec stateful, which should remain as stateless. The discussion reached to a consensus to introduce `is_inclusion_list_satisfied` API in the spec while the implementation still uses `newPayload`'s response to tell if the payload satisfies the IL constraints, same as before. For more details, please refer to this [article](https://hackmd.io/@jihoonsong/S1c2dhMrle) I've shared some time ago.

**nc1234** 05:17
Yea I have just rebased the beacon api on top on fulu

**jih2nn** 05:17
Oh good catch, thanks! I think they should compare the set of `transactions` field. Let me correct it with some unit tests

**jih2nn** 06:25
FOCIL breakout #18 in <t:1756216800:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1701

**jih2nn** 13:13
Meeting link: https://us02web.zoom.us/j/84332720478?pwd=xtSJe8qQACMD8m8UaPWNahzM8gmaKx.1

**jih2nn** 13:35
Livestream (thanks to <@642887713246150666>)
YT: https://youtube.com/live/-y2G01X6aSQ?feature=share
X: https://x.com/i/broadcasts/1YpKkkXenmrKj

**sibkatya** 13:46
FOCIL metrics


### 2025-08-28

**jih2nn** 08:13
Summary of breakout #18: https://github.com/ethereum/pm/issues/1701#issuecomment-3232381932
Shorter summary of breakout #18: https://x.com/jih2nn/status/1960978882636734811

**jih2nn** 09:09
I've checked running Kurtosis with Gloas at epoch 0 and eip7805 at epoch 1 working fine. Dora didn't show any ILs but I guess this is related to client implementation. I think current toolings are ready to proceed with rebasing onto Gloas (without ePBS). Let me know if any problem occurs! cc <@993802539856314398>

**sibkatya** 09:11
Does it work with fulu at epoch 0 and eip7805 at epoch 1? From my side didn't work. Maybe I need the latest updates

**jih2nn** 09:15
I haven't tried it. Maybe you need to set `perfect_peerdas_enabled: true` at network_params or it's related to this one: https://discord.com/channels/595666850260713488/892088344438255616/1410295130107154614


### 2025-09-08

**pellekrab** 03:41
Is there anything special you need to do for teku and lodestar? I am getting some weird config issues with config files being too big for lodestar and I am missing something in the config for teku.

**nflaig** 09:24
probably easiest to make one node a supernode by setting `supernode: true`

**nflaig** 09:24
what's the config you passed to Lodestar and the specific error you were getting?

**pellekrab** 15:36
Just the new Kurtosis config from Jihoon minus the vc and switching Prysm for Lodestar.

Error:
```
info: Connected to LevelDB database path=/data/lodestar/beacon-data/chain-db
   ✖ Error: First offset must equal to fixedEnd 2736713 != 2737225
      at readVariableOffsets (file:///usr/app/node_modules/@chainsafe/ssz/src/type/container.ts:462:15)
      at ContainerType.getFieldRanges (file:///usr/app/node_modules/@chainsafe/ssz/src/type/container.ts:413:21)
      at ContainerType.tree_deserializeFromBytes (file:///usr/app/node_modules/@chainsafe/ssz/src/type/container.ts:265:30)
      at ContainerType.deserializeToViewDU (file:///usr/app/node_modules/@chainsafe/ssz/src/type/composite.ts:151:23)
      at initBeaconState (file:///usr/app/packages/cli/src/cmds/beacon/initBeaconState.ts:190:76)
      at Object.beaconHandler [as handler] (file:///usr/app/packages/cli/src/cmds/beacon/handler.ts:74:41)

```

**nflaig** 15:37
it fails to deserialize the genesis state, likely fork mismatch

**pellekrab** 15:56
Ok yeah it was set to gloas and with `supernode: true` its working, but its failing to get blocks after slot 31. Ill look more into it later

**jih2nn** 16:07
Not really. I was told ethereum-package supports Gloas genesis so just wanted to try it out. I haven't checked if Lodestar supports Gloas genesis fork today, which might be a reason of your issue. Only Lighthouse (`jihoonsg/lighthouse-focil:92c22ed`) and Geth (`jihoonsg/geth-focil:dffb273`) worked. Lighthouse didn't produce ILs after the transition from Gloas to eip7805 fork but this is fine as we were based on Electra and are now rebasing onto Fulu and then Gloas.

It will take some time as not all clients support Gloas genesis fork yet and people are busy with Fusaka at the moment. If I were to work on Reth, I would make it work with Electra ones first. Currently, some clients don't work as it's stale, so I prepared a new Kurtosis config that works on Electra for you. It runs with Lighthouse and Geth pair, so you could add Lighthouse and Reth pair to see if works.

You could use this config: https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.electra.yaml

(Building a multiplatform image for Lighthouse in my machine takes forever. If you're not on arm64, you can build a Docker image based on this repo: https://github.com/jihoonsong/lighthouse/tree/electra-focil-branch)

**jih2nn** 16:08
By the way, current Lighthouse version emits the beacon IL event in a different format. I've opened a PR that fixes it cc <@358120958726373381> Please have a look when you have some time: https://github.com/eserilev/lighthouse/pull/17

**pellekrab** 19:02
sgtm, thank you. Does Lighthouse have the new FCU changes? I'm not seeing them in the commit history.

**pellekrab** 19:07
Oh and for the docker images you post on docker hub I have always been getting `[FATAL tini (7)] exec sh failed: No such file or directory` , but I have just been building locally instead. (x86_64 btw)

**0xunclebill** 19:18
Thanks!

**pellekrab** 21:19
Reth is working and finalizing in the electra config.  I still have some work to get fulu functional, but Reth should be up to spec with regards to the engine-api changes.


### 2025-09-09

**jih2nn** 08:53
Yeah I updated all Docker images to support multiplatform except the Lighthouse one. Images other than Lighthouse should be good now.

**jih2nn** 10:14
FOCIL breakout #19 in <t:1757426400:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1720

Meeting: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**poojaranjan** 13:58
Stream: 
X: https://x.com/i/broadcasts/1MnxnPAAegNGO
YT: https://youtube.com/watch?v=BFBmrKKeM00


### 2025-09-10

**jih2nn** 11:13
Summary of breakout #19: https://github.com/ethereum/pm/issues/1720#issuecomment-3274367650
Shorter summary of breakout #19: https://x.com/jih2nn/status/1965734680944369899


### 2025-09-15

**pellekrab** 04:26
Reth is working on Gloas now too. I tested Reth with Geth on Gloas as well and it went smoothly.


### 2025-09-16

**pellekrab** 21:45
Does anyone from Lighthouse or Lodestar know why engine_newPayloadV5 passes 0 IL's? Prysm in a Reth<>Prysm pair passes IL's so I am assuming its a CL issue.

Lighthouse logs:
```
 16 21:25:36.700 INFO  Successfully added inclusion list transactions to the cache  slot: Slot(47), tx_count: 113 
Sep 16 21:25:38.023 INFO  Prepared beacon proposer                      prepare_slot: 49, validator: 12, parent_root: 0xe60337866e8481a564f392b671a8a401f984fa35d17ea6f73760940e747c6c42 
Sep 16 21:25:38.855 INFO  New block received                            slot: 48, root: 0x0f4a3461463b3c4e9654cdd914276426ae187b312d38a2c1d1ae4cfb96f6d2ad 
Sep 16 21:25:38.867 INFO  Adding inclusion list transactions in the Payload Notifier  tx_count: 0, slot: Slot(48)
// I added this logging and it lines up with my Reth logs (this happens with Geth too)
Sep 16 21:25:38.887 INFO  Sending engine_newPayloadV5 with inclusion-list transactions  il_tx_count: 0 
```

Any ideas? Is this something I should spend time looking into, or is it intentional?

**0xunclebill** 22:17
If you have eip7805 on top of gloas, lighthouse doesn’t support that

**potuz** 23:54
wait what? does Prysm support that now? Terence is coding faster than I can even catch up to Discord

**terencechain** 23:57
I didnt do anything, if it *works*, then that's unintended, certainly bug turned into a feature...


### 2025-09-17

**pellekrab** 16:11
Yeah it’s buggy but atleast ILs were coming through

**nc1234** 18:12
Probably LH and lodestar received IL, think they are invalid and discard them?

**potuz** 18:48
But Gloas doesn't even have code to fork into it anyway

**pellekrab** 20:52
It was on Electra, I’m seeing 0 IL’s for lighthouse on Electra too.


### 2025-09-23

**jih2nn** 08:17
FOCIL breakout #20 in <t:1758636000:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1737

Meeting: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**poojaranjan** 14:10
Stream: 
YT: https://www.youtube.com/watch?v=zRbJyjpRDQw
X: https://x.com/i/broadcasts/1ypKdqyvNApGW


### 2025-09-25

**jih2nn** 16:51
Summary of breakout #20: https://github.com/ethereum/pm/issues/1737#issuecomment-3335007125
Shorter summary of breakout #20: https://x.com/jih2nn/status/1971256124256247815


### 2025-09-26

**nflaig** 23:12
This image `ethpandaops/lodestar:focil-eb033fd` works with 6 second slot times now, I used `sibkatya/reth:focil-0e41c92` as reth image, I haven't been able to get it to work with geth, <@845691100072509460> might be similar issue as with bal testing or maybe it's not yet rebased on top of osaka?

**jih2nn** 23:20
Which Geth image are you using? I guess we're not using the latest engine APIs yet so `jihoonsg/geth-focil:dffb273`?

**jih2nn** 23:25
If the Fulu rebased one works with Reth, then how about using Geth for testing the latest engine APIs? That's actually the latest Geth status and we could use this image: `jihoonsg/geth-focil:1a1adcd`.

**nflaig** 23:26
yes was using that one, will give `jihoonsg/geth-focil:1a1adcd` a try

**jih2nn** 23:27
FYI, that one doesn't have UpdatePayloadWithIL method

**nflaig** 23:28
we are not using it anymore, we pass ILs via fcu

**jih2nn** 23:29
Very nice! Geth hasn't tested so I wouldn't argue it's bullet-proof. Let me know how it goes!

**nflaig** 23:32
getting get payload error
```
Sep-26 23:30:51.201[api]              warn: Engine failed to produce the block slot=32, parentSlot=31, parentBlockRoot=0x6f74695bdd0a05417bdf34041528863ae23bcab4e41bb4f88b396d740234a3b7, fork=eip7805, builderSelection=executiononly, isBuilderEnabled=false, isEngineEnabled=true, strictFeeRecipientCheck=false, builderBoostFactor=0, durationMs=8 - JSON RPC error: Unsupported fork, engine_getPayloadV5
Error: JSON RPC error: Unsupported fork, engine_getPayloadV5
```


### 2025-09-27

**jih2nn** 05:17
Ah that's bad. Let me fix it next week. Thanks for sharing!


### 2025-09-30

**mehdi.aouadi** 14:58
So what's the current state of testing? IMU we can't rebase onto GLOAS before having a full working ePBS implementation first (which is not the case for Teku yet). Should we keep the testing implementations on top of FULU for now? Otherwise we could have the GLOAS barebones without ePBS (data structures only without the ePBS logic) but that would be very hacky imo

**jih2nn** 16:37
I believe being based on no-op Gloas (i.e, without ePBS or whatnot) and staying there until ePBS spec and impl stablize was our last agreement. But staying on Fulu could be also fine, if no-op Gloas is a pain. What do you prefer?

**nflaig** 17:56
no-op gloas doesn't work if you plan to merge epbs changes into trunk branch so I'd rather prefer keep it on top of fulu and have the custom eip7805 fork for now


### 2025-10-01

**mehdi.aouadi** 06:42
I’ve updated our Focil branch with a no-op Gloas but I can’t keep it up  to date with our master branch anymore because it contains some ePBS related changes. I’ll keep it like that for now. For testing, I can publish a Fulu based docker image if needed or I could revert the last commit to remove the no-op Gloas related changes

**jih2nn** 07:23
Ah my bad. How about staying op top of Fulu and then activating FOCIL after eip7805 fork?

**mehdi.aouadi** 09:30
No problem! I should have seen that coming. Yeah in the end I guess that would be the best option for now

**jih2nn** 10:36
Sorry for the hassle 🙏 Yes, let's do Fulu then! Let me fix Geth and share the image later today.

**jih2nn** 17:24
I've fixed the `Unsupported fork` error but it's flaky for some reason. Lodestar gets `error: Req req-i1 publishBlockV2 error code=BLOCK_ERROR_INVALID_SIGNATURE` error. You could use this [config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.yaml). <@1122553751983628349> reported this with Reth <> Lodestar interop the other day as well. I'm not sure if it's resolved though. cc <@586161934425128960>

**pellekrab** 17:36
Nico’s config fixed the issue for me, not sure why tho, it’s practically the same.
```yaml
participants_matrix:
  el:
    - el_type: reth
      el_image: sibkatya/reth:focil-0e41c92
    # - el_type: geth
    #   el_image: jihoonsg/geth-focil:1a1adcd
  cl:
    - cl_type: lodestar
      cl_image: local/lodestar:focil
      supernode: true
      count: 2
network_params:
  genesis_delay: 20
  electra_fork_epoch: 0
  fulu_fork_epoch: 0
  eip7805_fork_epoch: 1
  seconds_per_slot: 6
  num_validator_keys_per_node: 256
snooper_enabled: true
additional_services:
  - dora
  - tx_fuzz
  - spamoor
  - prometheus_grafana
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
global_log_level: info
```

**jih2nn** 17:49
Which image is up-to-date? `local/lodestar:focil` or `ethpandaops/lodestar:focil-eb033fd`?

**pellekrab** 18:36
Eb03fd is slightly out of date. Id recommend building local since the repo has a full working impl of Lodestar with the new spec and is working with Reth with no missed blocks.

**pellekrab** 18:36
Reth also has a small fix so you will need to rebuild If you are testing with Reth.

**nflaig** 18:47
I am running your config with the older image so far it works but that one doesn't properly pass ILs to the execution client yet, make sure to use `ethpandaops/lodestar:focil-837cbb3`

**jih2nn** 19:03
I just ran it with `837cbb3` and it gave me this:
```
[cl-1-lodestar-geth] Oct-01 19:01:56.661[network]          warn: Error processing block slot=25, peer=16Uiu2HAmSuf5RZsQjixNzQD2RZEJnh8kmBrnbiAo9YJib2Um7Yos, blockRoot=0x8c7e…2651, code=BLOCK_ERROR_BEACON_CHAIN_ERROR, error=Timeout 
[cl-1-lodestar-geth] Error: Timeout 
[cl-1-lodestar-geth]     at timeoutPromise (file:///usr/app/packages/utils/src/timeout.ts:19:11)
[cl-1-lodestar-geth]     at withTimeout (file:///usr/app/packages/utils/src/timeout.ts:23:12)
[cl-1-lodestar-geth]     at async Promise.all (index 0)
[cl-1-lodestar-geth]     at verifyBlocksDataAvailability (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlocksDataAvailability.ts:28:3)
[cl-1-lodestar-geth]     at async Promise.all (index 1)
[cl-1-lodestar-geth]     at BeaconChain.verifyBlocksInEpoch (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlock.ts:101:9)
[cl-1-lodestar-geth]     at BeaconChain.processBlocks (file:///usr/app/packages/beacon-node/src/chain/blocks/index.ts:76:7)
[cl-1-lodestar-geth]     at JobItemQueue.runJob (file:///usr/app/packages/beacon-node/src/util/queue/itemQueue.ts:102:22)
```

**nflaig** 19:05
yeah saw that too, for some reason geth doesn't respond for 12 seconds to new payload, so we timeout the request

**nflaig** 19:05
haven't seen `BLOCK_ERROR_INVALID_SIGNATURE` so far

**jih2nn** 19:11
hmm.. let me take a look into it tmrw

**jih2nn** 19:11
curious, what was the cause?

**nflaig** 19:15
ok I just ran the same config for a 3rd time and got `BLOCK_ERROR_INVALID_SIGNATURE` at slot 32, not sure what's causing that and why it's not happening all the time

**jih2nn** 19:18
alright, I'm about to hit the sack but will take a look into these tmrw. please share if you find anything in the meantime

**nflaig** 23:00
haven't been able to figure this out, it's likely not even related to our focil changes but seems related to delayed / rejected blocks (due to IL not satisfied) at fork boundary and we might calculate wrong domain to verify the signature, need to dig more tomorrow


### 2025-10-02

**jih2nn** 09:25
tried the same config multiple times and it's flaky. haven't found the cause yet but I started to suspect there might be some subtle bug in fcuV4. will take a look into this more

**nflaig** 16:36
As suspected it was not related to focil but rather how we pick sync aggregate for blocks, it just showed up now because of missed slots at the fork boundary, put more details here https://github.com/ChainSafe/lodestar/pull/8494, will have that merged and then update our focil branch.

I am still seeing the timeouts related to EL, those might cause some turbulence, I had some runs were the nodes downscored each other and disconnected which also stalls the run since there are only 2 nodes.

**nflaig** 16:39
I also noticed currently kurtosis puts eip7805 version after gloas but since gloas is not activated at least for us it doesn't matter but fyi in case this causes issues for other CLs.
```json
}
    "FULU_FORK_VERSION": "0x70000038",
    "FULU_FORK_EPOCH": "0",
    "EIP7805_FORK_VERSION": "0x90000038",
    "EIP7805_FORK_EPOCH": "1",
    "GLOAS_FORK_VERSION": "0x80000038",
    "GLOAS_FORK_EPOCH": "18446744073709551615",
{
```


### 2025-10-03

**nflaig** 12:28
`ethpandaops/lodestar:focil-aed75aa` has the signature issues fixed


### 2025-10-06

**jih2nn** 14:46
FOCIL breakout #21 in <t:1759845600:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1743

Meeting: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**sibkatya** 14:48
<@845691100072509460> this is how corresponding metrics look like on CL and EL now. Not a 100% match, but probably ok for average metrics. The same should be for unsatisfied blocks. But we need a simulation to check. Maybe we should have corresponding naming for the similar metrics as well to recognize them easily. EL metrics are WIP, I've seen your comments 🫡
[attachment: Screenshot_2025-10-06_at_16.40.17.png]

**jih2nn** 14:53
This is awesome! I guess the number of IL txs are the same except there is a little bit of delay? Naming sounds good and great work! <@1122553751983628349> <@564345498471759890>

**sibkatya** 14:55
yes, it's roughly the same. Let's discuss it tomorrow on the call


### 2025-10-07

**jih2nn** 13:23
Finally now I'm looking into this. One thing to note is that two ILs with the same content but different transactions order have different signatures. Given that we're broadcasting signed ILs, I think it's easier and better to just consider them as equivocation, without looking into their content to compare transaction bytes by bytes. What do you think?

**poojaranjan** 13:57
Stream: 
https://youtube.com/watch?v=Ga8Hpx1tHb8
https://x.com/i/broadcasts/1ynJOMrmeMZKR

**nc1234** 14:45
Yea that makes sense

**sibkatya** 14:59
EL clients, if you have any issues on counting the total number of valid/invalid IL transactions, please, let me know. We're currently discussing this list of metrics:
https://github.com/ethereum/execution-metrics/pull/4#discussion_r2406702189

**pellekrab** 15:00
Was there a link to the L2 FOCIL website?

**jih2nn** 15:03
> yes: one assumption that rollups *do not make* on L1 is that an attacker holds < 50% of the stake. And it makes sense not to make this assumption because the rollup bridge may contain more than that value. FOCIL would be fantastic to guarantee censor resistance in less than a challenge period without this assumption, but unfortunately it needs it

<@755590043632140352> I guess the stake means the staked tokens in a rollup contract? What happens when an attacker holds >50% of the stake?

**jih2nn** 15:04
https://native-rollups.l2beat.com/forced_transactions.html

**potuz** 15:06
In FOCIL, if the attacker holds more than 50% of the stake, you can always pretend that you didn't see the includer's ILs

**potuz** 15:06
and prevent the whole mechanism of working as intended

**potuz** 15:07
this is not something inherently bad from FOCIL, it's just the way it is with anything that is enforced off-chain

**potuz** 15:08
But the point is that it doesn't allow rollups to assume that there won't be censorship in any time window because they don't want to make the assumption about 50% of stake being honest, rightfully so

**jih2nn** 15:13
Right, so it's staked ETH in L1. Having control over >50% of total stake sounds like very strong attack, but it's always good to know which trust assumptions it's based on

**potuz** 15:31
Ethereum does have this security: even if an attacker has 100% of the stake, they cannot finalize an invalid block. For L2s this is not the case if their censoring mechanism requires an assumption on minimal honesty for stakers. An attacker that manages to censor for over enough time can post an invalid state transition on L2

**pellekrab** 16:00
Here is the amd64 Reth image `pellekrab/reth-focil:a2306c6`

**jih2nn** 17:26
Does it make sense to put higher threshold like 75% or whatnot? Or what about putting some limit on which value the rollup bridge can have value up to?

**potuz** 17:35
no, this is a fundamental issue about offchain validation, which is the strength of FOCIL

**jih2nn** 17:53
Got what you mean, thanks!


### 2025-10-08

**sibkatya** 09:21
IS it a typo in the [EIP-7805](https://eips.ethereum.org/EIPS/eip-7805#execution-layer) ? Should `valid` and `invalid` be swapped?
[attachment: Screenshot_2025-10-08_at_11.17.36.png]

**jih2nn** 09:55
It's expected to be invalid as we're checking if `T` cannot be appended at the payload at step 3.

**jih2nn** 09:56
But it needs to be `INCLUSION_LIST_UNSATISFIED` according to the latest engine APIs spec. Thanks!

**jih2nn** 10:11
Just opened a [PR](https://github.com/ethereum/EIPs/pull/10492) cc <@725415098331430932>


### 2025-10-09

**jih2nn** 08:50
Summary of breakout #21: https://github.com/ethereum/pm/issues/1743#issuecomment-3384762475
Shorter summary of breakout #21: https://x.com/jih2nn/status/1976208380931997901

**sibkatya** 12:19
<@845691100072509460>, we discussed with <@586161934425128960> and <@1122553751983628349>  that it doesn't make sense for us to duplicate the same metrics on both the CL and EL sides. We can monitor Engine API values on the CL side. Like unsatisfied blocks, sent/received transactions, etc. These APIs are quite robust. It means if the request succeeded, we will get the same number of txns on EL that were sent from CL. If not, we will catch the request failures on the CL side. It makes sense to monitor only EL specific metrics like validation failures, gas related metrics, etc. Let us know if you have any other concerns on this. If anyone disagrees, please, speak up.

**jih2nn** 13:23
Thanks for sharing! It sounds right. Which execution metrics does it leave then?

**sibkatya** 13:28
What is estimated `validate_inclusion_list_transactions()` runtime?

**jih2nn** 13:29
I don't have the number but I'd expect it'd be very short


### 2025-10-14

**jih2nn** 08:19
I've rebased Geth on top of the latest master and it seems now Geth <> Lodestar works. I've ran it multiple times and it went well. This [config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.yaml) is good cc <@586161934425128960>

**jih2nn** 08:19
Perhaps we could try out Geth <> Reth? <@1122553751983628349>

**pellekrab** 22:17
The chain is progressing nicely. No missed blocks so far at 313 blocks. Only Issue I see is 4 slots proposed by reth didn't include the geth TXs. Looking into it


### 2025-10-16

**jih2nn** 14:23
Do you want to share a multiplatform-support Docker image for Reth?

**pellekrab** 14:40
I was trying to build it for arm but it was talking hours. I can give it another try though

**jih2nn** 14:45
<@577788234810130432> Can we add Reth FOCIL to the autobuilder?

**qu0b** 14:46
which branch?

**jih2nn** 14:48
This one: https://github.com/PelleKrab/reth/tree/focil_impl  Correct me if I'm wrong cc <@1122553751983628349>

**sophia_24798** 14:59
Are there any issues with including FOCIL in the same fork as shortening the slot duration? Imo this is upstream of the current discussion because delaying it longer than H* is a bad outcome

**soispoke** 15:03
I think the biggest risks are "unknown unknowns", not technical ones. I think there is a decent chance that FOCIL, by the H* fork, becomes unshippable because of regulatory/financial interests strongly advocating against it.

**qu0b** 15:05
i've added it to our scheduled builder it runs every hour, will check in on it in a bit

**sophia_24798** 15:05
Another question: is there any research I can read on stateless FOCIL providers?

**soispoke** 15:06
yes 🙂 https://ethresear.ch/t/a-pragmatic-path-towards-validity-only-partial-statelessness-vops/22236

**qu0b** 19:01
the image is now available `ethpandaops/reth:pellekrab-focil_impl`


### 2025-10-17

**jih2nn** 08:12
Thanks! So now we have the first EL interop between Geth and Reth thanks to <@1122553751983628349> and <@586161934425128960> 

Updated an interop config: https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.interop.yaml

**qu0b** 08:13
Amazing

**qu0b** 08:50
Nice, I have also been able to setup the config above, but also managed to break it 😄
[attachment: image.png]
[attachment: image.png]

**jih2nn** 08:51
Interesting. Do you have the logs?


### 2025-10-21

**jih2nn** 07:27
FOCIL breakout #22 in <t:1761055200:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1774

Meeting: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**poojaranjan** 13:56
Stream : 
https://www.youtube.com/watch?v=7tEXtPTMpPM
https://x.com/i/broadcasts/1dRJZaqMPXzGB


### 2025-10-23

**jih2nn** 07:34
Summary of breakout #23: https://github.com/ethereum/pm/issues/1774#issuecomment-3435534213
Shorter summary of breakout #23: https://x.com/jih2nn/status/1981262771313598484


### 2025-11-02

**jih2nn** 17:00
I've opened a [PR that rebases FOCIL onto Gloas](https://github.com/ethereum/consensus-specs/pull/4714). Please review it when you have some time. cc <@755590043632140352> <@592004585506340885>

**potuz** 17:53
Is it ready? I looked Thursday and it didn't have bits to hint either the Payload nor the bid

**terencechain** 18:08
i think that has been added
[attachment: Screenshot_2025-11-02_at_10.07.31_AM.png]

**jih2nn** 23:18
You're right, it wasn't but now is good

**potuz** 23:19
Ah great will review this week


### 2025-11-03

**jtraglia** 03:24
Nice. I’ll also review it soon. Should the focil deadlines be adjusted (shortened) to account for the updated deadlines from epbs?

**jih2nn** 08:41
Ah, good point! I'm outside now but let me suggest possible deadlines later

**potuz** 11:12
I told Thomas that we could set some reasonable deadlines that just fit within the current deadlines for ePBS but that those anyway will have to be modified later. Most probably ePBS deadlines will need to change a bit on testing. For example I'm hoping we can do 2 seconds for attestation deadline instead of the current 3

**721orbit** 17:18
Hey guys, I have added FOCIL implementation for erigon https://github.com/erigontech/erigon/pull/17045
would be awesome if someone can review it and give some feedback and direction on the approach.

**721orbit** 17:19
also very interested in the client images for FOCIL for testing, if someone can provide them thanks!


### 2025-11-04

**jih2nn** 03:23
FOCIL breakout #23 in <t:1762264800:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1793

Meeting: https://ethereumfoundation.zoom.us/j/84265745580?pwd=bfFrSkautyZYvMqkX1dl6otyJnoCvy.1

**jih2nn** 04:40
We could use this breakout to share our thoughts on FOCIL inclusion. Any positive or even negative feedback is welcomed!

https://x.com/jih2nn/status/1985567168755585218

**potuz** 15:03
<@725415098331430932> regarding today's discussion, and the heuristics for detecting censoring txs. I wrote this a long time ago for that flag we have now in the API, the same applies for what I am suggesting in new_Payload https://hackmd.io/@potuz/BkpzmOgK6


### 2025-11-05

**raxhvl** 10:46
<@845691100072509460> <@725415098331430932> Im working on a tracker similar to BAL for FOCIL - do we have tests that can be consumed by hive?

**jih2nn** 10:47
We currently have 9 EL tests, IIRC. cc <@1122553751983628349>

**raxhvl** 10:48
Could you link them cant find them in [execution specs tests](https://github.com/ethereum/execution-specs/tree/forks/amsterdam/tests/amsterdam)

**jih2nn** 10:54
It would remain in the PR until we SFI it. Could you please share the link to the tests (not test case markdown)? <@1122553751983628349>

**nero_eth** 11:22
Also note that we're right in the process of some refactoring around the state tracker:
https://github.com/ethereum/execution-specs/commit/79ce5c4a49fd86a35204695487cd1c7cecfc4f03

**nero_eth** 11:24
If FOCIL needs tracking too it should probably be integrated in the State Tracker of EIP-7928.

**nero_eth** 12:47
Ah sorry, when you said tracker and BAL I thought you meant the state tracker from the EIP-7928 EELS implementation. 😄
Ignore my comments

**pellekrab** 19:10
Sorry, I have been busy with other things this week. I'll try to get the tests into the PR today or tomorrow.


### 2025-11-06

**potuz** 15:34
Posting here instead of in <#874767108809031740> <@780792191244566529> Can I bug you with more work? I figured since you already worked out the Beacon API you'll be better than me for the Engine API. I'd like to add a boolean in the return of `engine_notifyNewPayload` in Glamsterdam. The idea is that the engine would use whatever heuristic they decide to inform the CL that the payload is valid but it's censoring. This anyway needs to be part of FOCIL, so if this has already been done in FOCIL (cc <@845691100072509460> ) then we can probably copy this design. FOCIL makes it part of the protocol how to reply to this boolean, while this that I am proposing is to keep it completely unspecified, both in how the EL sets the boolean and how the CL reacts to it

**jih2nn** 15:44
If I understood you correctly, FOCIL doesn't have this capability and I'm not sure if this is within the FOCIL's scope. In FOCIL, when `engine_newPayload` is called, the EL checks if all valid IL transactions are included in the payload, but not beyond that; it doesn't check if the given payload is censoring based on whichever algorithm they use. IMO, adding that boolean implies quite a semantic change to FOCIL. I'd like to see rough consensus on that modification before making the change.

**potuz** 15:45
Focil should have a flag for the EL to inform the CL if the payload satisfied the IL or not

**potuz** 15:45
this should come precisely in the same spot

**potuz** 15:45
`engine_notifyNewPayload`

**jih2nn** 15:46
It returns `INCLUSION_LIST_UNSATISFIED` status when the payload is not IL complaint. See the spec here: https://github.com/ethereum/execution-apis/pull/609/files#diff-56179c5619aa2eb24d80091034dc29303bcf819ca721d84710a6809d9508a8a9R87

**jih2nn** 15:47
It only checks if the given payload is IL compliant. It doesn't check if it's a censoring payload based on some algorithm, which is a different story.

**potuz** 15:49
Yes, that's exactly what I said

**potuz** 15:49
I only care about the engine API PR and trying to convince <@780792191244566529> to do it 🙂

**jih2nn** 15:53
If you define "censorship" as in not satisfying the IL constraints specified in the spec, we're on the same page. If it's about some other censorship detection, I'm afraid it's not part of EIP-7805.

**pellekrab** 16:28
The first 9 are in there now. https://github.com/ethereum/execution-specs/pull/1709

**jih2nn** 16:32
Awesome, thanks! cc <@762919002196410400>


### 2025-11-07

**nc1234** 00:43
If focil gets dfi'ed, are you planning to make this engine api feature a mandatory of epbs? Or will it be optional since CR is not really the theme of epbs.

**potuz** 01:26
I would make it a mandatory boolean in the structure, like what we have for get_payload, but that both the EL and the CL are not forced to use in any way. ePBS does give some good defaults if the EL puts part of the work done on to prepare the IL into this: the same work can be reused. If you would have put a tx in an IL because it's paying more than enough for the last hour and it wasn't included and could have in this block, return 1. 
This is far from being a FOCIL replacement so it only makes sense as a desperate measure if FOCIL is not included right away

**jih2nn** 08:35
Summary of breakout #23: https://github.com/ethereum/pm/issues/1793#issuecomment-3501249470
Shorter summary of breakout #23: https://x.com/jih2nn/status/1986713921827618992

**blockkshane** 17:26
hey, yah, all this makes sense. sounds like we'd want this flag if focil doesn't make glamsterdam, as kind of a "poor man's focil" as you've said ha

a question i have is: are there any concerns with having what sets this flag being unspecified by either CL or EL? the heuristics will be different per EL client, and maybe make it difficult for the CL to reason about? since CL will get different flag status depending upon which EL it hooks up to. i.e. `geth` says true but `reth` says false. or maybe nbd?

also, can this flag be gamed in anyway? like a malicious EL always setting the flag to true? this seems like a bit of a far fetched assumption though. 

or builders could try to avoid the flag being set to `true` based off knowing the heuristics. but even then, probably still better than no flag

or EL targets a builder and sets flag to `true` to penalize them for whatever reason (also seems unlikely)

just worth maybe spending a minute to think about if have other ideas of how can be gamed


### 2025-11-09

**nc1234** 09:33
> also, can this flag be gamed in anyway? like a malicious EL always setting the flag to true? this seems like a bit of a far fetched assumption though. 
You kinda need to trust your EL client because as a CL have no visibility of the tx pool on EL side. I mean similar thing today when you pass a payload to EL to verify by calling engine_newPayload, you need to trust your EL saying whether this payload is valid or not.

**nc1234** 09:38
> since CL will get different flag status depending upon which EL it hooks up to. i.e. geth says true but reth says false. or maybe nbd?
Even two different machines running the same geth version can give different status because of network condition, hardware etc. So you can't really tell. You can always verify source code and build from source if concerned.

**potuz** 10:49
The EL is trusted, there's no "malicious" EL in the picture. If it can be gamed it could be by builders or users trying to grieve builders. For example sending txs so that the EL responds with yes when a specific builder has won the auction. So the heuristic shouldn't be stupid enough. Having multiple heuristics varying by client helps to prevent builders gaming them


### 2025-11-12

**nero_eth** 09:53
I made this PR to fix what seems to be a bug in the specs:
https://github.com/jihoonsong/consensus-specs/pull/1

**jih2nn** 13:12
Good catch! <@425572898787426305> raised the issue a while ago but it just has fizzled out. Here is the [relevant discussion](https://discord.com/channels/595666850260713488/1210529202458071050/1391784230748422295).


### 2025-11-15

**soispoke** 06:42
If you’re still on the fence about FOCIL, really recommend a listen 🙂 https://x.com/sina_mahmoodi/status/1989385191392252031?s=46


### 2025-11-17

**jih2nn** 14:04
As some people including myself are in Devconnect this week, I'd like to skip this breakout. If anyone has something to share or discuss, we can cover it here on Discord or next breakout!


### 2025-11-27

**potuz** 16:34
A question about FOCIL and ePBS: can we make the heuristics on the EL such that they only include txs that have been sitting in the mempool long enough but haven't been included when they could have? even just a couple of blocks should be enough to remove the problem of sending the same tx in the IL which has already been committed in the bid. It hinders timely inclusion properties from Focil, but otherwise we expect FOCIL to be bad even in the happy case

**nero_eth** 16:48
Isn't providing timely inclusion the strongest argument for FOCIL to begin with? This would weaken it's effectiveness. I'd rather live with more data being sent around. Esp. since the size of ILs is capped and blobs excluded, it might be fine.

**soispoke** 16:50
it's hard to reason about this without know ePBS deadlines, I still think we should do everything we can to get timely inclusion as well

**potuz** 17:05
I feel that adding to broadcast something that is bound to be useless in the happy case is a bad design

**pellekrab** 17:06
IL list building isn't defined in the spec on purpose, so this would be up to the EL client teams.

**potuz** 17:06
Otoh if we do keep 12 seconds then ILs can be produced after the Payload

**potuz** 17:07
Yes but if the EL includes txs that pay without any censoring filter, they will be included by builders in the same slot and be useless in the next one. If the IL is built after seeing the Payload then it makes sense

**pellekrab** 17:18
Yeah makes total sense. I would be in favor of a split design where we have IL space set aside for those types of txs, but the majority of the IL being for High fee txs. Also back to Soispoke's point if we are delaying txs by a slot for ePBS then is this even necessary? Also metrics on how many of these tx exist in the wild would be helpful.

**terencechain** 17:43
Il container today without parent hash is so it doesn't have to be dependent on latest head view. In terms of timeliness requirement I  really think 1-2 slots delay is fine. 

I also think we should start testing this today on mainnet and again with epbs like network env to study tx inclusion quality metrics. It can be done with just a sidecar monitoring the mempool and the network


### 2025-11-28

**data.always** 04:00
considering that builders can still pack blocks to censor transactions, it seems reasonable to delay ILs by one block and reduce bandwidth by 99%

**data.always** 04:03
any reason we wouldn't just use historic mempool data? curious if anyone has actually done empirical analysis on the impact.

**terencechain** 04:20
we could but what i meant is to implement an inclusion list gossip subnet on mainnet and nodes can opt in to build inclusion list with public mempool and broadcast inclusion list

**pellekrab** 15:45
This isnt much of a concern though since builders will quickly become unprofitable.

**potuz** 16:37
The point is that inclusion is guaranteed because of this exponential increase in price. But short time censorship is trivially cheap so it's useless to try to push it to the IL gadget

**pellekrab** 16:44
Especially if 6 sec slots is shipped a 1 slot delay isnt that bad.

**soispoke** 16:52
I think that if we go towards shorter and shorter slots the fact that there is a view merge mechanism in FOCIL itself means a decoupling between IL updates and slot time but that's fine

**data.always** 17:11
small clarification: the increase in price is only exponential until the base fee gets above the gas price of the censored transaction. then builders could just hold the base fee indefinitely at constant price.

**soispoke** 17:22
true, that would probably also be pretty costly (fill up blocks up to the target at a relatively with a base fee higher than what the censored tx is willing to pay) and you need to keep winning mev boost auctions while doing that (meaning with less txns so less potential MEV extraction)

**pellekrab** 17:27
Itd be cool to have a builder bounty program for focil on a test net, and see how realistic these attacks actually are.

**pellekrab** 23:03
I might be able to look into this over the holidays


### 2025-11-29

**jih2nn** 16:30
https://x.com/jih2nn/status/1994806032078405827


### 2025-12-02

**721orbit** 14:01
whats the passcode for joining the zoom call?

**mehdi.aouadi** 14:02
I'm being asked for a meeting passcode when joigning too, is that normal?

**sibkatya** 14:02
same

**jih2nn** 14:02
I'm also stuck at the passcode. Figuring it out atm

**qu0b** 14:02
is it FOCIL?

**qu0b** 14:02
😄

**qu0b** 14:02
nope

**mehdi.aouadi** 14:03
Maybe <@642887713246150666> can help?

**jih2nn** 14:03
There is some issue with meeting generation. We're working on it

**poojaranjan** 14:03
Zoom Meeting https://us02web.zoom.us/j/82357016731?pwd=V0hLUWIvU2V2UTdUd216WHdGNFBKUT09

**poojaranjan** 14:03
Let's use this link.

**poojaranjan** 14:03
I'll update the calendar and agenda

**jih2nn** 14:04
Please use this one to join us! Let's wait for few mins until people catch up

**nflaig** 20:07
rebased our focil branch to get latest fulu changes in `ethpandaops/lodestar:focil-de3b71a`


### 2025-12-03

**0xunclebill** 14:04
I'm looking to update Lighthouses FOCIL implementation as its been stale for quite some time. We rebased the EIP7805 fork on top of Fulu, correct?

**nflaig** 14:07
yes, our implemention is on top of fulu right now


### 2025-12-04

**jih2nn** 08:53
Summary of breakout #24: https://github.com/ethereum/pm/issues/1811#issuecomment-3610925536
Shorter summary of breakout #24: https://x.com/jih2nn/status/1996502898088579266


### 2025-12-15

**jih2nn** 13:06
FOCIL breakout #25 tomorrow at 14:00 UTC! Please swing by: https://github.com/ethereum/pm/issues/1845


### 2025-12-16

**721orbit** 15:49
Kurtosis config that i used
https://gist.github.com/faheelsattar/0ae716a53333b2afb4020c3f2dcf0d96

**721orbit** 15:50
used from here: https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.interop.yaml

**jih2nn** 16:24
Added! We currently have multiple Kurtosis configs but we should be able to have one and working config as soon as we can have more resources.

https://github.com/jihoonsong/focil-for-implementors/wiki/FOCIL-for-Implementors#local-devnets


### 2025-12-18

**jih2nn** 08:28
Summary of breakout #25: https://github.com/ethereum/pm/issues/1845#issuecomment-3668982656
Shorter summary of breakout #25: https://x.com/jih2nn/status/2001570217013711057


### 2026-01-08

**jih2nn** 15:53
As recently merged CL spec PRs introduce some refactors, I've reflected those changes to FOCIL spec. Please have a look when you have some time: https://github.com/ethereum/consensus-specs/pull/4818


### 2026-01-12

**jih2nn** 16:40
FOCIL breakout #26 in <t:1768312800:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1848

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-01-14

**jih2nn** 08:00
Summary of breakout #26: https://github.com/ethereum/pm/issues/1848#issuecomment-3748266053
Shorter summary of breakout #26: https://x.com/jih2nn/status/2011347136814932177

**wolovim** 18:05
FOCIL 26


### 2026-01-26

**jih2nn** 09:05
FOCIL breakout #27 in <t:1769522400:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1898

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-01-27

**jih2nn** 14:38
FOCIL headliner proposal for Hegotá: https://ethereum-magicians.org/t/hegota-headliner-proposal-focil-eip-7805/27604


### 2026-01-28

**abcoathup** 03:46
<@845691100072509460> recommend that FOCIL add a 2 minute pitch at ACD this week to follow the process:
https://ethereum-magicians.org/t/eip-8081-hegota-network-upgrade-meta-thread/26876

Hegotá headliner proposals and presentations due February 4th: 
https://forkcast.org/calls/acdc/173/#t=1704

ACDE #229 is the last ACD before the deadline: https://github.com/ethereum/pm/issues/1883

**jih2nn** 07:43
Thanks a lot! Will make sure it doesn't miss the process.

**jih2nn** 14:11
Summary of breakout #27: https://github.com/ethereum/pm/issues/1898#issuecomment-3811519357
Shorter summary of breakout #27: https://x.com/jih2nn/status/2016514213288743045


### 2026-01-29

**abcoathup** 04:42
https://github.com/ethereum/pm/issues/1883#issuecomment-3815458267
[attachment: image.png]

**saraswat4225** 11:05
Hey everyone! 
Greetings of the Day ! Sharing a technical proposal for FOCIL + DVT integration that addresses a critical gap in the current specification.
Problem: FOCIL's current design assumes single-signer validators, effectively excluding DVT clusters  from inclusion list committees. This undermines FOCIL's censorship resistance goals.
Proposed Solution- Extend Charon middleware with QBFT consensus for threshold-signed ILs. beacon nodes construct ILs from their ELs, Charon runs consensus on complete ILs (not individual transactions). Im sharing My doc Sharing a technical proposal for FOCIL DVT integration - addresses how distributed validators can participate in inclusion list committees. Looking forward to your comments & review and discussion on the approach -  https://docs.google.com/document/d/1mqCHVz0VcYky1PcsXhI_AWRcQxBL7vOwCds9IgB1zoI/edit?usp=sharing

**saraswat4225** 11:05
https://docs.google.com/document/d/1eNGfbb8NWUqi-6t6sykwaPAkTbl-bKebYBNfJANGk-w/edit?usp=sharing

**pellekrab** 18:23
Sounds like it should be an easy addition. I haven't worked much the CL impl, so it would be good too get some input from those folks. Ive done some work with charon and this never crossed my mind, good catch.


### 2026-01-30

**saraswat4225** 03:06
Thanks for the feedback! 
Agreed - CL side should be straightforward since the Engine API plumbing exists. The main challenge is DVT node consensus when mempools diverge.
Our proposed approach: Leader-based QBFT where one node's IL becomes canonical if 2/3+ can validate it (vs. per-transaction voting which risks undersized ILs). Would be great to get CL implementer input on- Does this endpoint pattern (/eth/v1/validator/inclusion_list) fit Validator API conventions? Timing; IL at 3/4 slot = ~9s window. QBFT adds ~200-500ms. Feasible? Any concerns exposing mempool derived data via Validator API? Looking forward to it

**pellekrab** 10:51
My bad I must have skimmed your papers too quick. Option 1 makes the most sense to me since every DVT setup I have used shares one beacon node for the cluster anyway. It sounds like most of the work is on the Charon side, have you dropped this in the Obol discord server yet?

**saraswat4225** 15:38
Option 1 is simpler but not ideal from a DVT philosophy perspective - the whole point is duties are "distributed" across nodes, not delegated to one. Having a single Charon instance generates the IL defeats that.
shared BN - checked the codebase and it's not enforced, just operational. --beacon-node-endpoints accepts multiple endpoints per instance, so clusters could have separate BNs per node. Whether operators actually do that varies.
Haven't dropped it in main Obol server yet - first trying to gauge if the problem is legit and if solutions make sense from decentralization/performance standpoint before bringing it to implementers.

**pellekrab** 15:43
This server is more focused on the CL and EL impls and it sounds like DVT solutions you are talking about are code changes for Charon. So I’d recommend contacting the Charon team. If you need I flag down the right people at Obol to get you some better incites.


### 2026-01-31

**saraswat4225** 07:22
Sure it can work 👍🏻


### 2026-02-01

**kodys.eth** 01:15
Super interesting! You tagged the right person. I’ll bump <@597765951479480340> and <@701487973530599524> for better visibility.

**okyne** 21:39
Hey there! 

Supporting FOCIL is something we’ll absolutely be implementing. You highlight an important consideration of how we aggregate the lists from across the nodes. Qbft or some sort of deterministic packing algorithm may make sense. 

> FOCIL’s current design assumes single signer

That’s normally okay with dvt, so long as what is being signed uses a validators index rather than its public key. I haven’t had a chance to look at the FOCIL spec too closely, but good to keep an eye on for us before it gets solidified.

You can keep an eye or get more involved in the process over on our discord 🙂 https://discord.obol.org


### 2026-02-02

**saraswat4225** 09:03
Thanks 👍🏻 will connect on Obol Server


### 2026-02-10

**jih2nn** 06:52
FOCIL breakout #28 in <t:1770732000:R>! Please add agenda if you have any: https://github.com/ethereum/pm/issues/1918

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1

**nc1234** 06:56
I think it should be 14:00 UTC😅

**jih2nn** 07:02
Ugh 🤦‍♂️ Fixed, hope I made it right this time

**wolovim** 16:11
FOCIL 28


### 2026-02-12

**jih2nn** 12:50
Summary of breakout #28: https://github.com/ethereum/pm/issues/1918#issuecomment-3890747759
Shorter summary of breakout #28: https://x.com/jih2nn/status/2021929779851923671


### 2026-02-23

**jih2nn** 21:43
FOCIL breakout #29 <t:1771941600:R>! We can talk about:
- FOCIL has SFI'd
- FOCIL spec updates
- Development updates

Please add agenda if you have any: https://github.com/ethereum/pm/issues/1946
Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-02-24

**wolovim** 23:28
FOCIL 29


### 2026-02-25

**jih2nn** 10:14
Summary of breakout #29: https://github.com/ethereum/pm/issues/1946#issuecomment-3958176632
Shorter summary of breakout #29: https://x.com/jih2nn/status/2026601488382873914


### 2026-03-09

**jih2nn** 14:09
FOCIL breakout #30 <t:1773151200:R>! We can talk about:
- Development updates
- Testing updates

Please add agenda if you have any: https://github.com/ethereum/pm/issues/1964
Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-03-11

**jih2nn** 16:14
Summary of breakout #30: https://github.com/ethereum/pm/issues/1964#issuecomment-4040319638
Shorter summary of breakout #30: https://x.com/jih2nn/status/2031765457817251896

**wolovim** 16:46
FOCIL 30


### 2026-03-20

**jih2nn** 16:04
FOCIL breakout #31 <t:1774360800:R>! Similar to prior calls, agenda are:

- Development updates
- Spec updates
- Testing updates

Please add more agenda if you have any: https://github.com/ethereum/pm/issues/1978
Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-03-24

**dionysuzx** 15:58
https://forkcast.org/calls/focil/031


### 2026-03-25

**jih2nn** 08:02
Summary of breakout #31: https://github.com/ethereum/pm/issues/1978#issuecomment-4124448787
Shorter summary of breakout #31: https://x.com/jih2nn/status/2036714998291194242


### 2026-04-07

**fab_10** 16:08
I was not able to join the call today, I'd like to know what kind of tests (Hive for example), are already available to test our (Besu) implementation?


### 2026-04-08

**jih2nn** 11:02
Hey! We have [execution spec merged](https://github.com/ethereum/execution-specs/tree/eips/amsterdam/eip-7805) but currently no EL test is available. Let me check with STEELon the progress.

**fab_10** 12:45
thanks for checking! what is avaiable for EL testing right now?

**jih2nn** 13:02
Not at the moment unfortunately. FYI, <@510888004366368794> is working on [this branch](https://github.com/felix314159/execution-specs/tree/eips/amsterdam/eip-7805).

**jih2nn** 13:03
Summary of breakout #32: https://github.com/ethereum/pm/issues/2006#issuecomment-4206330965
Shorter summary of breakout #32: https://x.com/jih2nn/status/2041862068140437559


### 2026-04-13

**fab_10** 11:53
<@845691100072509460> I am trying you repo https://github.com/jihoonsong/local-devnet-focil, but when running `make run-registry` it does not work and the issue seems to be that Geth is not starting due to `Incorrect Usage: flag provided but not defined: -override.genesis` does it work for you?

**jih2nn** 12:41
Hey! I'd recommend you to work with Besu only for now. Reth might be in a good shape but <@1122553751983628349> is the right person to ask its latest status.

Geth is outdated (it's on top of Osaka) and I don't think I can find some time to rebase it for the time being. I also think Geth team should take it over at some point as it's not experimental feature anymore.


### 2026-04-14

**fab_10** 10:20
<@845691100072509460> a clarification on the `inclusionListTransactions` field  of `PayloadAttributesV5`, since from the spec I haven't found anything stating that if there are multiple txs from the same sender, they already are in nonce order or not, so the EL should assume that the txs, from the same sender, could not be in order and so it needs to perform the order by itself, is that correct?

**jih2nn** 11:09
Hi! Yes, it's just a set of transactions. The CL makes a unique list of IL transactions and passes it to the EL. So the EL should assume that it's not ordered by anything.

**fab_10** 12:05
so EL should pay attention and order the incoming txs from the same sender, failing to do that could result in proposing invalid blocks

**jih2nn** 12:09
Yes! It would depend on the payload building algorithm but I think ordering it similar to or same with the mempool would make it easier to produce IL-compliant blocks.

Just a nit, it's not invalid blocks but IL-incompliant blocks, which would get reorged. We don't invalidate blocks because ILs are not onchain objects.


### 2026-04-17

**jih2nn** 09:23
Hey <@741651225576996935>, do you have any rough numbers on how much payload's ILs updating would take?

**fab_10** 09:30
not sure I get what you mean by "payload's ILs updating", is that referring to the need to reorder the txs by nonce per sender?

**jih2nn** 09:32
You might freeze your IL view after payload building is already started. In that case, you'd pass the ILs to the EL make sure your payload doesn't miss IL transactions. I wonder how long does this procees would take

**fab_10** 09:48
You might freeze your IL view after


### 2026-04-20

**jih2nn** 16:14
FOCIL breakout #33 <t:1776780000:R>! We can discuss:

- Spec changes in the CL and the EL
- Client development updates

See you in a day!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-04-22

**fab_10** 16:21
Hi <@510888004366368794> I am trying to run locally the recent FOCIL execution spec tests https://github.com/ethereum/execution-specs/pull/2643, but they do not start see the attached log for the errors, could you help?
[attachment: 1776874877-simulator-5eedc262c639637722727795403509a0d9764bdbf8efd6c791b04c11e556675c.log]

**felix314159_** 16:32
hey, which besu branch are u using for testing focil? i can look into this tomorrow and then give u a reproducible setup

**fab_10** 16:33
this one https://github.com/besu-eth/besu/tree/focil, thanks.
It probably breaks since FOCIL is implemented for Bogotà, but the important thing is to be able to run the tests


### 2026-04-23

**jih2nn** 08:27
Summary of breakout #33: https://github.com/ethereum/pm/issues/2031#issuecomment-4302818335
Shorter summary of breakout #33: https://x.com/jih2nn/status/2047230740417613987

**felix314159_** 13:59
[attachment: besu-help-focil.txt]

**felix314159_** 14:00
sry had to send as txt file to dodge dc message size limit. basically i get 9 passed / 8 failed when reproducing and i think all failures are on besu side (some are caused by u having 8037 active which is not ideal when we want to test focil as isolated as possible). lmk if this helps

**fab_10** 14:05
Thanks <@510888004366368794> I will try to reproduce locally. Which is the HF and/or EIP to use for testing FOCIL is still an open question, I hope we can found a common ground at the interop

**felix314159_** 14:06
if u can give me a besu branch with BAL+slotnum+focil (nothing else, no 8037 etc) it would help us both. the reason being that the script i ran for merging all these eips together is relatively new and as-of-today only merge-conflict-free without 8037

**fab_10** 16:17
let's discuss this at the interop, currently I am implementing FOCIL on Bogotà so FcUV5 and newPayloadV6, other clients could have different setups, so we need to agree on what to include or not

**fab_10** 16:52
if I run the instructions as reported, then I end up with an empty `fixtures` dir, to fill it I did `git checkout eips/amsterdam/eip-7805` before running `uv run fill -v -s --no-html --clean ./tests/amsterdam/eip7805_focil --until=amsterdam` is that correct?

**felix314159_** 16:57
if u exactly followed the txt file i sent then after running the devnet script command u do `git checkout devnets/bal/5` , the name is arbitrary i just used 5 to avoid collision with an existing branch. so all other command have to be run on that freshly created 'devnet' branch

**fab_10** 17:08
great `git checkout devnet/bal/5` works!


### 2026-04-29

**fab_10** 07:05
<@845691100072509460> <@510888004366368794> I should have fixed all the Besu issues that I found running the execution tests, the remaining failures are related to EIP-8073, since Besu is already on top of that

**jih2nn** 09:18
Amazing!

**fab_10** 09:38
It will be great if we can decide that FOCIL will be based on glamsterdam-devnet-0

**jih2nn** 09:49
I'd suggest we base off of glam-devnet-0 for the initial interop between Lodestar and Besu, and keep advancing to later devnets. What do you guys think? <@741651225576996935> <@586161934425128960>

**fab_10** 10:03
That's fine for me

**nflaig** 10:05
yes, I am rebasing our focil branch on top of alpha.5 right now

**felix314159_** 10:15
there is one focil test whose outcome is affected by 7708 being activated or not, so i updated STEEL reproduce instructions so that client teams have an easier time running our tests:

**felix314159_** 10:15
How to run STEEL focil tests against your client:


On latest `execution-specs` branch `forks/amsterdam` run:

`uv run .github/scripts/build_devnet_branch.py --fork amsterdam --devnet-name bal/5 --eip-numbers 7805,7843,7708 --run-static-checks` to create the branch used for testing (will only contain BAL, focil, slotnum and 7708). 

Then generate the test vectors using ` uv run fill -v -s --no-html --clean ./tests/amsterdam/eip7805_focil --until=amsterdam `

Then in latest hive/master use e.g. this `clients.yaml`:

```
- client: besu
  nametag: default
  dockerfile: git
  build_args:
    github: besu-eth/besu
    tag: focil
```

and run hive with e.g.:

`go run . --docker.nocache=besu --docker.buildoutput --docker.output --client=besu --client-file=clients.yaml --dev --loglevel=5 --sim.loglevel=5 `

and finally in our created steel branch root run:

` uv run fill -v -s --no-html --clean ./tests/amsterdam/eip7805_focil --until=amsterdam `

followed by

` uv run consume engine -v -s ./fixtures/blockchain_tests_engine/ `

**nflaig** 13:40
<@845691100072509460> what's the kurtosis config we can use to start testing?

**jih2nn** 20:18
Let's use this config. I've checked this works with `ethpandaops/besu:main` and `ethpandaops/lodestar:unstable`, so now our job is to make this config works with FOCIL branches.

```
participants:
  - el_type: besu
    el_image: ethpandaops/besu:focil
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    supernode: true
    count: 2
network_params:
  genesis_delay: 20
  gloas_fork_epoch: 0
  heze_fork_epoch: 1
  seconds_per_slot: 6
  num_validator_keys_per_node: 256
snooper_enabled: true
additional_services:
  - dora
  - tx_fuzz
  - spamoor
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
```

**jih2nn** 20:19
Currently it dies at slot 0 with this error from Besu. cc <@586161934425128960> <@741651225576996935> 

`[el-1-besu-lodestar] 2026-04-29 20:16:44.067+0000 | vert.x-worker-thread-0 | ERROR | EngineForkchoiceUpdatedV3 | Slot number present in payload attributes before Amsterdam hardfork`

**nflaig** 22:47
was an issue in lodestar, fixed now

**nflaig** 22:53
getting to heze fork now but engine api errors
```
Apr-29 22:50:45.013[chain]           error: Failed to run prepareForNextSlot nextEpoch=2, isEpochTransition=false, prepareSlot=35 - JSON RPC error: Method not enabled, engine_forkchoiceUpdatedV5
Error: JSON RPC error: Method not enabled, engine_forkchoiceUpdatedV5
    at parseRpcResponse (file:///usr/app/packages/beacon-node/src/execution/engine/jsonRpcHttpClient.ts:317:11)
    at file:///usr/app/packages/beacon-node/src/execution/engine/jsonRpcHttpClient.ts:173:14
    at processTicksAndRejections (node:internal/process/task_queues:104:5)
    at JsonRpcHttpClient.wrapWithEvents (file:///usr/app/packages/beacon-node/src/execution/engine/jsonRpcHttpClient.ts:205:24)
    at JobItemQueue.runJob (file:///usr/app/packages/beacon-node/src/util/queue/itemQueue.ts:149:22)
Apr-29 22:50:46.020[rest]            error: Req req-l8 produceBlockV4 error - JSON RPC error: Method not enabled, engine_forkchoiceUpdatedV5
Error: JSON RPC error: Method not enabled, engine_forkchoiceUpdatedV5
```

**nflaig** 22:53
cc <@741651225576996935>


### 2026-04-30

**fab_10** 17:32
It seems that now blocks with ILs are created and validated correctly, I am pushing the latest fixes right now
[attachment: besu-lodestar-IL.log]

**fab_10** 17:40
<@845691100072509460> is Dora already supporting ILs? because it only shows slot in the first epoch

**jih2nn** 17:41
It does support ILs but it shows the IL tab only when there is at least one IL

**fab_10** 17:44
let's check it tomorrow the kurtosis setup, because there should be blocks with ILs already

**jih2nn** 18:06
<@808969530608451584> Do we need to specify some Dora image to show the IL tab?


### 2026-05-01

**nflaig** 08:55
<@808969530608451584> it seems like `go-eth2-client` cannot handle the `ExecutionPayloadBid` with the `inclusion_list_bits`

**nflaig** 08:55
at least not on top of alpha.7 spec

**pk910** 10:04
which version of go-eth2-client are you using? 
we've forked the project, begging for upstream merges was getting too annoying 😄
https://github.com/ethpandaops/go-eth2-client

**nflaig** 10:05
same as dora is using, I don't think the heze types are updated for alpha.7

**pk910** 10:06
it should be there:
https://github.com/ethpandaops/go-eth2-client/blob/master/spec/heze/executionpayloadbid.go#L39
https://github.com/ethereum/consensus-specs/blob/master/specs/heze/beacon-chain.md#executionpayloadbid
but I think we never tested it as there's no client to test against 😄

**pk910** 10:08
do you have a focil ready branch? I'm happy to test it 🙂
also rel. <@845691100072509460>  - the IL "should" be shown in dora with the latest master image,  but never tested it

**nflaig** 10:08
```
participants:
  - el_type: besu
    el_image: ethpandaops/besu:focil
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    supernode: true
    count: 2
network_params:
  genesis_delay: 20
  gloas_fork_epoch: 0
  heze_fork_epoch: 1
  seconds_per_slot: 12
  num_validator_keys_per_node: 256
additional_services:
  - dora
  - tx_fuzz
  - spamoor
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
```

**nflaig** 10:13
the problem is https://github.com/ethpandaops/go-eth2-client/blob/master/spec/heze/beaconblockbody.go#L28

**nflaig** 10:14
`parent_execution_requests` seems missing

**nflaig** 10:14
<@845691100072509460> shouldn't `BeaconBlockBody` be tagged as modified since we chage the bid?

**jih2nn** 10:20
We can but then the next question is where does it stop. It can go up to BeaconBlock. Do you prefer to tag just BeaconBlockBody?

**nflaig** 10:52
probably a question for <@592004585506340885> but why did we mark the state as modified then? but you are right, maybe not necessary

**nflaig** 10:53
<@808969530608451584> do you know why dora doesn't show ptc on blocks using the config above?

**nflaig** 10:54
also I think it still uses the broken genesis state if I set heze

**jtraglia** 10:56
Yeah the "modified in" comments are not exhaustive.

**jtraglia** 10:56
Can chat about this more at lunch or after lunch.


### 2026-05-03

**jih2nn** 12:24
Let's skip FOCIL breakout in the next week as people are still flying to home or traveling. We can discuss further steps or devnet progress async for the time being. See you guys on the 19th May!


### 2026-05-04

**felix314159_** 13:41
i have drafted a focil hive simulator: https://github.com/felix314159/hive/pull/3

<@741651225576996935> u already pass a few tests, feel free to check out the comment i wrote regarding the other 3


### 2026-05-05

**barnabasbusa** 09:07
`ethpandaops/ethrex:focil` should also now work alongside besu

**nflaig** 12:55
happy path seems to work, was talking to <@1386598056320831509>, we need buildoor to have a censoring feature so we can more easily test the unhappy path

**bharath.vedartham** 12:57
We can connect buildoor to a reth node with `--no-local-tx-propagation` flag which will effectively make it have private mempool. It will not include the public mempool txs then, i ll test that configuration this week

**barnabasbusa** 12:57
I think reth doesn't have a focil branch yet

**barnabasbusa** 12:57
so there would be just all kinda consensus issues

**barnabasbusa** 12:58
<@&1498675099480363029> can we get a private mempool logic added to ethrex with a flag?

**barnabasbusa** 12:58
whats the latest on lodestar <> lh interop?

**nflaig** 12:59
that works, but would be good if we can have somehting more "sophisticated", like just censoring a single tx

**nflaig** 12:59
ask Eitan 😄

**barnabasbusa** 12:59
hello ser <@358120958726373381>

**nflaig** 12:59
LH was even forking itself, so dunno

**barnabasbusa** 12:59
https://klipy.com/gifs/wiggle-silly-dance--k01KQW3J4Z0MA4BWXQC60KCF5CC

**bharath.vedartham** 13:00
basically this flag: https://github.com/paradigmxyz/reth/blob/12ec7c57281c611355a02a2032ea7330ed9d3c68/crates/node/core/src/args/txpool.rs#L375 . I think reth not being focil compaitable should not be a problem

**bharath.vedartham** 13:01
as long as reth is able to provide payloads

**bharath.vedartham** 13:01
if you just want to test a censoring builder

**barnabasbusa** 13:01
is focil optional for ELs?

**bharath.vedartham** 13:02
yeah this will need some work. we need to implement more sophisticated block building logic to it

**bharath.vedartham** 13:05
<@586161934425128960> just want to clear the things you want to test here:
1. The IL commitee have selected some txs to be required in the payload but the builder doesn't include them. Here the block should be rejected by fork choice
2. The builder has not included some txs but the IL commitee has not yet selected those txs to be required in the payload i.e majority of the n/w doesn't have the txs in their IL store. Here, the block should not be rejected by fork choice but in the upcoming slots, the IL commitee will discover these public mempool txs and select them to be included in the block. Then the buildoor should include the txs in the block

**bharath.vedartham** 13:06
if we want to test the case where the buildoor ignores FOCIL txs, we can test that today. But if we want to test the case where the buildoor includes FOCIL txs, we have not implemented that yet today. we will need new payload attributes which includes the inclusion list txs

**bharath.vedartham** 13:06
and a new engine api where I can pass those inclusion list txs

**felix314159_** 13:17
<@281967554572976128> i ran the hive test against ethrex and got two fails (same ones that besu fail). please read the comment i posted and give your take on it: https://github.com/felix314159/hive/pull/3

**nflaig** 14:01
yes that seems fine for now, 1. is likely easy to test by just ignoring the public mempool txs or simply building an empty payload, for initial testing, this seems fine

**jih2nn** 16:06
What do you mean? You pass IL txs via newPayload.

**bharath.vedartham** 16:10
yeah but the EL has to support this. if the EL does not have FOCIL support then we cant pass it but we can still test the case where the builder has not included the ILs

**jih2nn** 16:12
How do you test it when the EL doesn't support FOCIL?

**bharath.vedartham** 16:13
If I can't pass in the IL txs to the EL, then the EL won't include those txs in the payload.

**bharath.vedartham** 16:14
just to clear any confusion, all I am saying is that, we should ideally test with an EL that supports FOCIL

**jih2nn** 16:14
That's true only when the EL doesn't have those IL txs in its mempool

**bharath.vedartham** 16:14
but we can probably test a case where the EL doesn't include the IL and is rejected by forkchoice

**bharath.vedartham** 16:15
i think only ethrex and besu support FOCIL right?

**jih2nn** 16:15
Of course, this will be tested.

**jih2nn** 16:18
At the moment, yes. As we entered active Hegota development phase, I'd like to consider only implementations developed by client team. That excludes my Geth prototype, too.

**0xunclebill** 16:35
Hello ser

**0xunclebill** 16:38
We were close to getting something working on Friday. Will make a bit more progress later this week

**jih2nn** 17:00
As we made great progress on Glamsterdam during the interop, it's perfect time to pipeline Hegota development. I'm happy to coordinate FOCIL (or Hegota) development again! We could use this time to find bugs in the spec, add tests and get up-to-date understanding of client implementation.

As the first step, I've just updated [Kurtosis config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.interop.yaml). You can also find current client implementations [here](https://github.com/jihoonsong/focil-for-implementors/wiki/FOCIL-for-Implementors#client-implementations). We will going to have more tests for next few months to help stablize client implementations. <@510888004366368794> will help us on EEST and I will add CL tests.

If you have any questions or requests, let me know either here or in DM!

**jih2nn** 17:19
As a debugging tip for who wasn't in FOCIL development a year ago, after entering Heze fork, you can click a slot number and check the IL tab on the right to see whether each IL transaction is included in the payload. Any missing IL transaction is shown with "no" label. But this naively checks whether the transaction is present; it doesn't consider whether a missing IL transaction is validly omitted.

This is enough until we have clients work on the very happy case, i.e., pull IL transactions only from the public mempool. I think we can focus on satisfying this very basic expectation for the time being.

**ivanlitteri** 19:04
Thanks! I’ll take a look

**ivanlitteri** 19:55
Sure can do!

**bharath.vedartham** 19:58
something similar to this: https://github.com/paradigmxyz/reth/blob/b3262d466fa204667835330af2744372ef646f81/crates/node/core/src/args/txpool.rs#L375

**ivanlitteri** 20:00
Great, I'll start working on something like this

**ivanlitteri** 21:41
<@412614104222531604> <@1386598056320831509> <@510888004366368794> just triggered image build with the private mempool flag (`--mempool.private`) and some fixes to the Hive suite (we are only missing one that could be an issue in the PR, I'll comment after being completely sure about it). You can see an early deployment in https://dora.focil.ethrex.xyz (running (ethrex + ethrex with private mempool + besu) x lodestar

**ivanlitteri** 21:44
ethrex:local has the latest changes
```yaml
participants:
  - el_type: ethrex
    el_image: ethrex:local
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    count: 2
  - el_type: ethrex
    el_image: ethrex:local
    el_extra_params:
      - "--mempool.private"
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    count: 2
  - el_type: besu
    el_image: ethpandaops/besu:focil
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    count: 2

network_params:
  preset: minimal
  gloas_fork_epoch: 1
  heze_fork_epoch: 2

spamoor_params:
  image: ethpandaops/spamoor:master
  spammers: []

additional_services:
  - dora
  - spamoor

dora_params:
  image: bbusa/dora:focil

port_publisher:
  additional_services:
    enabled: true
    public_port_start: 30000
```

**jih2nn** 22:33
Why all ILs are empty?

**ivanlitteri** 22:38
Oh, I missed the kurtosis config you shared earlier. I'll update mine following yours


### 2026-05-07

**fab_10** 10:02
<@845691100072509460> <@510888004366368794> I need a clarification, my interpretation of the engine API spec (https://github.com/jihoonsong/execution-apis/blob/focil/src/engine/bogota.md#engine_forkchoiceupdatedv5) is that the `MAX_BYTES_PER_INCLUSION_LIST` only applies to the response of `engine_getInclusionListV1` while there is no such limit when calling `engine_forkchoiceUpdatedV5`, because the CL could merge more 8KiB ILs together and so the upper bound in this case should be 16*8KiB, is that correct?

**jih2nn** 10:19
Yes, you can say that

**fab_10** 10:22
So this Hive test needs to be changed
```
FOCIL IL bytes: oversized: sends a single-item IL whose RLP encoding exceeds MAX_BYTES_PER_INCLUSION_LIST = 8192 and expects both forkchoiceUpdatedV5 and engine_newPayloadV6 to reject it
```

**felix314159_** 10:25
im on it

**fab_10** 10:27
I just pushed the fixes that make Besu pass all the tests but that one

**fab_10** 10:29
Should the spec be updated to say that max size of the IL txs passed to FcU and newPayload is `16*MAX_BYTES_PER_INCLUSION_LIST`?

**jih2nn** 10:41
What do you think about this suggested change? <@425572898787426305>

**felix314159_** 10:46
the fix is pushed, the suggested change can still be discussed. i think the upper limit of `engine_forkchoiceUpdatedV5` might as well be an implementation detail (no strict tested limit of 16*8KiB)

**m.kalinin** 11:07
what happens if `16*MAX_BYTES_PER_INCLUSION_LIST` is exceeded?

**jih2nn** 11:11
It's currently undefined. For context, the 8 KiB limit was introduced to cap the bandwidth consumption.

**m.kalinin** 11:17
if there are no constraints from the EL side then it seems no reason to introduce limitation in this case, these 16 ILs is only between CL and EL, right?

**jih2nn** 11:27
Yes, as long as the number of IL committee members per slot remains 16.

**jih2nn** 11:34
I'm on my way to the airport but will take a closer look into your PR next week. Feel free to merge it first, if you'd prefer. Thanks for great work!

**m.kalinin** 12:08
I don't think there should be a limit for fcU and newPayload, at least don't see any reason for it rn

**fab_10** 12:09
So on the EL side there will be no limit on ILs size on both  FcU and newPayload, since it is a CL responsibility to check and enforce the limits

**jih2nn** 12:11
Got it, thanks! What do you think about getInclusionList? (CL will ignore any ILs exceed 8KiB limit so there will be no consensus issue though.)

**m.kalinin** 12:13
i think the spec says that the size must not exceed that limit right? which is reasonable in this context

**jih2nn** 12:16
Exactly. I know you reviewed it while back but just wanted to re-check if anything can be improved. Thanks!

**felix314159_** 13:17
<@281967554572976128>  ethrex fails two tests now, feel free to look into it when u have the time:

* `engine_forkchoiceUpdatedV5 accepts IL larger than MAX_BYTES_PER_INCLUSION_LIST (ethrex_default)`
* `engine_newPayloadV6 returns VALID when payload includes the appendable IL tx (ethrex_default)`

besu passes all. thx for the feedback!

**ivanlitteri** 14:27
Thanks! Already working on the fixes

**ivanlitteri** 15:23
Fixes pushed, now building ethpandaops image

**felix314159_** 15:39
just re-ran, u pass all tests now 🙂

**jih2nn** 16:07
I like that those changes have detailed descriptions 👍


### 2026-05-14

**mehdi.aouadi** 16:46
I just published a Teku docker image under `ethpandaops/teku:focil` with a working impl of Teku on top of Heze. I managed to run an interop with Lodestar and the chain was finalising (both using Besu as EL). Here's the kurtosis config I used:
```yaml
participants:
  - el_type: besu
    el_image: ethpandaops/besu:focil
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:focil
    count: 2
  - el_type: besu
    el_image: ethpandaops/besu:focil
    cl_type: teku
    cl_image: ethpandaops/teku:focil
    count: 2

network_params:
  preset: minimal
  gloas_fork_epoch: 1
  heze_fork_epoch: 2

spamoor_params:
  image: ethpandaops/spamoor:master
  spammers: []

additional_services:
  - dora
  - spamoor

dora_params:
  image: bbusa/dora:focil

port_publisher:
  additional_services:
    enabled: true
    public_port_start: 30000
```
[attachment: Screenshot_2026-05-14_at_11.33.06.png]

**jih2nn** 17:24
When I tried an interop between Besu and Ethrex, both complain BAL mismatch (note that logs below are not about the same block):

Ethrex:
```
[el-4-ethrex-teku] 2026-05-14T17:18:36.813082Z  WARN Error executing block: BAL validation failed for tx 100: account 0x4d1cb4eb7969f8806e2caac0cbbb71f88c8ec413 balance mismatch at index 101: BAL=999989746926169423953534537, exec=999989746926909362619060425
```

Besu
```
[el-2-besu-teku] 2026-05-14 17:19:59.790+0000 | EthScheduler-Services-16 | ERROR | MainnetBlockAccessListValidator | Block access list hash mismatch, calculated: 0x508ab758de04cbbb62de378c0e722dd756f81261d36150aab49ed64e8a1e5c45 header: 0x36e489478777a1c93dc3ec67b8d50a111268bf10af0c0fa8ef8956b1ff998f8f
```

Maybe it needs some rebase? cc <@741651225576996935> <@281967554572976128>

**jih2nn** 17:25
This config should be good for reproduction:

```
participants_matrix:
  el:
    - el_type: besu
      el_image: ethpandaops/besu:focil
    - el_type: ethrex
      el_image: ethpandaops/ethrex:focil
  cl:
    - cl_type: lodestar
      cl_image: ethpandaops/lodestar:focil
    - cl_type: teku
      cl_image: ethpandaops/teku:focil
network_params:
  gloas_fork_epoch: 1
  heze_fork_epoch: 2
  preset: minimal
additional_services:
  - dora
  - tx_fuzz
  - spamoor
dora_params:
  image: bbusa/dora:focil
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
```

**ivanlitteri** 18:46
Yes, bal-devnet-6 is pretty unstable, and we kind of abandoned our efforts on it in pursuit of bal-devnet-7. Idk what you think, but I'd do FOCIL on top of bal-7 instead of bal-6 (don't know Besu's status on bal-7, but we are currently passing all the tests)


### 2026-05-15

**jih2nn** 04:44
With `spamoor` configured to actually sends transactions, (Lodestar and Teku) <> (either Besu or Ethrex) works fine with non-empty payloads and ILs. Anyone can use the config below and choose either Besu or Ethrex at your preferences. Some IL transactions are not included but I suspect they're validly omitted. Setting `preset: mainnet` gives us much cleaner IL inclusion though. I will think about how to update Dora to show more information such as whether a missing IL transaction is validly omitted, whether a payload is reorged due to IL non-compliance, etc.

```
participants_matrix:
  el:
    - el_type: besu
      el_image: ethpandaops/besu:focil
    # - el_type: ethrex
    #   el_image: ethpandaops/ethrex:focil
  cl:
    - cl_type: lodestar
      cl_image: ethpandaops/lodestar:focil
    - cl_type: teku
      cl_image: ethpandaops/teku:focil
network_params:
  gloas_fork_epoch: 1
  heze_fork_epoch: 2
  preset: minimal
additional_services:
  - dora
  - tx_fuzz
  - spamoor
dora_params:
  image: bbusa/dora:focil
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
```
[attachment: Screenshot_2026-05-15_at_1.07.50_PM.png]
[attachment: Screenshot_2026-05-15_at_1.15.59_PM.png]


### 2026-05-16

**jih2nn** 08:20
FOCIL breakout #34 <t:1779195600:F>! We can discuss:

- Svalbard interop recap
- Client development
- Spec and testing

Please note that it's **__1 hour earlier__** due to the conflict with other call. See you soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-05-17

**barnabasbusa** 06:44
which branch did you use to build this? I have tried to find focil branch but no luck

**mehdi.aouadi** 11:34
It's the `prototype/focil` branch: https://github.com/Consensys/teku/tree/prototype/focil I manually set the tag to `focil` when I created the docker image

**barnabasbusa** 12:03
can we just call it focil lol?

**barnabasbusa** 12:03
Easier for me to keep track of it

**mehdi.aouadi** 13:31
It's because we have some ci rules for branches with certain names (prototype)...

**mehdi.aouadi** 13:32
If it's really bothering you I can rename it though

**barnabasbusa** 13:50
nah it’s okay.


### 2026-05-18

**0xunclebill** 12:30
lighthouse/focil is working okay, though i'm still trying to figure out why lodestar re-orgs our payload envelopes. will continue making progress here in my spare time. the docker image is building rn should be avail under ethpandaops/lighthouse:focil in like 30 min
[attachment: image.png]

**barnabasbusa** 12:30
ser you lost? Focus on epbs 😂

**0xunclebill** 12:31
my openclaw was bored so i let it implement focil


### 2026-05-19

**0xunclebill** 09:13
doing a bit better, still trying to debug the random orphaned blocks and envelopes
[attachment: image.png]

**pellekrab** 18:18
Similar to Reth:
[attachment: image.png]


### 2026-05-21

**jih2nn** 08:45
Summary of breakout #34: https://github.com/ethereum/pm/issues/2060#issuecomment-4506237774
Shorter summary of breakout #34: https://x.com/jih2nn/status/2057381877615583508


### 2026-05-22

**ivanlitteri** 15:03
We've our `focil` branch is now on top of `glamsterdam-devnet-4` and still passes all the Hive tests

**ivanlitteri** 15:04
Also `glamsterdam-devnet-4` is still looking good https://dora.glamsterdam-devnet-4.ethpandaops.io

**ivanlitteri** 15:05
Just triggered the new build for the image


### 2026-06-01

**jih2nn** 06:39
[FOCIL breakout #35](https://github.com/ethereum/pm/issues/2098) <t:1780405200:F>! We can discuss:

- Client development
- Spec and testing

We're having more clients onboarded and are expecting some engine APIs changes that will affect both implementation and testing. Feel free to add agenda, if any!

Note that it's **__13:00 UTC__**, same as last time. See you soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1

**fab_10** 17:06
I am OoO and not joining tomorrow, Besu focil branch was rebased on glamsterdam-devnet-4


### 2026-06-02

**edgl_dev** 14:58
I have some questions/doubts about the EIP as i revised it today on ethrex, I might have some info wrong maybe though so take it with a grain of salt:

1.
Step 3 validates T against post-state S "by checking the nonce and balance of T.origin". It does not require T.max_fee_per_gas >= block.base_fee. A tx that fails that bound is invalid for inclusion under EIP-1559: no builder can put it in the block. With only nonce+balance, an omitted such tx is classified as "valid if appended" and yields INCLUSION_LIST_UNSATISFIED for a tx that can never be included, which makes the block unattestable for no reachable reason.

2. The balance threshold is not defined
"checking the balance" does not state the amount. Clients must agree on the exact figure or they will disagree on the verdict. We use gas_limit * max_fee_per_gas + value (blob cost excluded, blob txs are not IL-eligible). Maybe should state the formula in the EIP.

3.
The Specification's EL algorithm uses a single gas_left and the test T.gas > gas_left (step 2). Glamsterdam also includes EIP-8037, which meters regular-gas and state-gas separately and sets the header to gas_used = max(block_regular_gas_used, block_state_gas_used). There is no single "gas remaining" anymore, so gas_left is ambiguous.

4.
MAX_BYTES_PER_INCLUSION_LIST = 8 KiB is given as a CL gossip/build bound (P2P rule 6 and IL Building). The EIP does not say whether the EL must reject an oversized or undecodable IL passed to newPayload / forkchoiceUpdated

**edgl_dev** 15:11
I have some questions/doubts about the EIP as i revised it today on ethrex, I might have some info wrong maybe though so take it with a grain of salt:

1.
Step 3 validates T against post-state S "by checking the nonce and balance of T.origin". It does not require T.max_fee_per_gas >= block.base_fee. A tx that fails that bound is invalid for inclusion under EIP-1559: no builder can put it in the block. With only nonce+balance, an omitted such tx is classified as "valid if appended" and yields INCLUSION_LIST_UNSATISFIED for a tx that can never be included, which makes the block unattestable for no reachable reason.

2. The balance threshold is not defined
"checking the balance" does not state the amount. Clients must agree on the exact figure or they will disagree on the verdict. We use gas_limit * max_fee_per_gas + value (blob cost excluded, blob txs are not IL-eligible). Maybe should state the formula in the EIP.

3.
The Specification's EL algorithm uses a single gas_left and the test T.gas > gas_left (step 2). Glamsterdam also includes EIP-8037, which meters regular-gas and state-gas separately and sets the header to gas_used = max(block_regular_gas_used, block_state_gas_used). There is no single "gas remaining" anymore, so gas_left is ambiguous.

4.
MAX_BYTES_PER_INCLUSION_LIST = 8 KiB is given as a CL gossip/build bound (P2P rule 6 and IL Building). The EIP does not say whether the EL must reject an oversized or undecodable IL passed to newPayload / forkchoiceUpdated

**jih2nn** 15:18
Thanks for asking!

1.
The EL checks if an IL transaction is [intrinsically valid](https://github.com/ethereum/execution-specs/blob/eips/bogota/eip-7805/src/ethereum/forks/amsterdam/fork.py#L1230) before the nonce and balance check.

2.
See [this](https://github.com/ethereum/execution-specs/blob/eips/bogota/eip-7805/src/ethereum/forks/amsterdam/fork.py#L1231) and [this](https://github.com/ethereum/execution-specs/blob/eips/bogota/eip-7805/src/ethereum/forks/amsterdam/fork.py#L634-L635).

While I'm not sure if the EIP should state as much as the spec does, but I agree that the EIP can be improved and a bit outdated. It's been on my list but I've been working on spec changes (and other stuff). I will prioritize the EIP task and start it tomorrow. Thank you for feedback!

3.
The spec was written way before EIP-8037 has included. I will rebase the spec accordingly. Thank you for pointing out!

4.
Engine APIs are trusted. The EL trusts the CL that it will consider ILs not exceeding 8 KiB limit. We also have a test vector checking if the EL produces an IL not exceeding the limit. Additionally, what the CL passes is a list of transactions, not ILs.

Let me know if anything is unclear or outdated!

**nc1234** 21:56
Anyone has any problem with this simplification? https://github.com/ethereum/consensus-specs/pull/5324 I will proceed to fix up the tests if we want this simplification

**nc1234** 22:15
I just rewatched the breakout call and have couple questions: Why do we still import a payload that is non-IL compliant to fork choice? Looks like currently in the spec, we still accept such payload but we are not extending from it. But if a new block is extending from it, like block E is extending payload D in the example, we still call FCU with it. Why is that? Why can't we modify `get_head` such that any any block extending from non IL compliant payload will not be considered as head block?
[attachment: image.png]


### 2026-06-03

**jih2nn** 06:22
I was assuming anomaly situations such as 51% attack, client bugs, bad network, etc. It's not likely but we should be prepared IMO. Maybe I'm overcomplicating it 😅 I need to think more about this. Also, please note that `A` is IL-compliant! It was a typo.

**nflaig** 07:53
> Why can't we modify get_head such that any any block extending from non IL compliant payload will not be considered as head block?
I am in the same camp as Jihoon, will need to think more about it, but I don't really see how you can do that without putting ILs into the block.

**jih2nn** 08:00
Ah, I missed this line.

> Why can't we modify get_head such that any any block extending from non IL compliant payload will not be considered as head block?

That makes IL enforcement permanent and we shouldn't do that. Imagine a case that we have split view with the following conditions:

- All active validators are honest.
- A set of 16 ILs is partitioned into two disjoint subsets `IL_A` and `IL_B`.
- Half of the validators received `IL_A` and the other half received `IL_B`, with the attesters evenly split between the two groups.
- The proposer received `IL_A`.
- The payload satisfies `IL_A` but not `IL_B`.

With the persistent enforcement, this will split the chain forever even without any malicious validators. This might happen when the p2p network becomes unreliable for whatever reason such as client bugs, cloud provider outages, BGP hijacks, etc.

**jih2nn** 12:26
Looks good, thanks! I've pushed a fix to the failing test. Let me merge the PR once CI is green.

**jih2nn** 15:41
Summary of breakout #35: https://github.com/ethereum/pm/issues/2098#issuecomment-4614100893
Shorter summary of breakout #35: https://x.com/jih2nn/status/2062197921018528220


### 2026-06-04

**nflaig** 10:58
do we have 2 working ELs on top of glamsterdam-devnet-5 specs?

**edgl_dev** 11:09
ethrex and nethermind afaik

**barnabasbusa** 11:13
for focil?

**nflaig** 11:14
<@1386598056320831509> you promised me a censoring builder, is it ready? (no pressure 😁 )

**bharath.vedartham** 11:15
nope 😛 been getting a lot of pressure to do this hahaha

**bharath.vedartham** 11:16
i m gonna prioritise this, was spending a lot of time implementing the builder-api in buildoor and testing it with a prototype of prysm. https://github.com/ethpandaops/buildoor/pull/81 think its in a good shape now

**bharath.vedartham** 11:17
how can i run a local devnet with ILs? thats probably the best start for me. is there a KT config?

**nflaig** 11:17
nobody cares, this is the focil channel 😁

**bharath.vedartham** 11:17
fair fair 🤣

**bharath.vedartham** 11:17
can you give me a FOCIL kt config?

**bharath.vedartham** 11:18
i ll pick up from there

**edgl_dev** 11:18
unsure, i thought the question was about glam-5, on ethrex we got a focil branch

**edgl_dev** 11:19
and our focil branch should be up to date with glam-4 and since there are no changes for EL also glam-5

**nflaig** 11:19
so you support both target gas limit and ILs of fcu?

**edgl_dev** 11:20
let me quickly reverify but should be yes

**nflaig** 11:20
https://discord.com/channels/595666850260713488/1210529202458071050/1504705932389646336 probably fine, just remove teku, I suppose no client other than ldoestar is rebased on glam-devnet-5 specs yet

**edgl_dev** 11:23
actually i checked and we dont have target gas limit on fcuv5 only fcuv4, i guess thats a gap to fix

**edgl_dev** 11:24
will look at it now

**bharath.vedartham** 11:33
running a focil devnet with only lodestar with besu and another one with ethrex. I am seeing a lot of missing payloads?
[attachment: Screenshot_2026-06-04_at_16.56.08.png]

**bharath.vedartham** 11:33
[attachment: Screenshot_2026-06-04_at_17.03.39.png]

**edgl_dev** 11:36
pushed a `focil` image with the target gas limit fix on fcuv5 https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/26949261364

**edgl_dev** 12:23
I filled the FOCIL execution-spec tests after merging them locally with the bal-devnet-7 test release, and ran them using an in-process engine-API fixture runner we have (extended to handle inclusion list payloads and the INCLUSION_LIST_UNSATISFIED status) and got all 13 cases passing

I'm unsure if there are other more up to date tests that fit glam-5

**jih2nn** 12:29
Currently there are no more tests but the upcoming spec changes will change existing tests and add new tests. Once the spec changes are figured out, I can discuss with <@510888004366368794> to apply those changes to tests.

**bharath.vedartham** 14:45
I am thinking about how a builder can set the `inclusion_list_bits` in the bid: https://github.com/ethereum/consensus-specs/blob/e17a1389e6cee2f44e6b873e324ad4cb0172e341/specs/heze/beacon-chain.md#L92
I get the inclusion list txs to be included in the payload via the payload attributes sse event. now I need to populate the `inclusion_list_bits`.  I wonder if this data should be sent in the SSE event too?

**bharath.vedartham** 14:46
we could also fetch it via a beacon api separately and populate it too. I wonder what the correct way is

**bharath.vedartham** 14:49
a potential problem with a separate beacon api is that the state with which the payload attributes event is created and the state when the api queries the `inclusion_list_bits` might be different which can give different results

**bharath.vedartham** 15:03
currently, the only way I have is to listen to the inclusion list SSE event and maintain my own inclusion list store in the builder

**jih2nn** 15:06
`inclusion-list` is a global p2p topic. A builder listens to ILs and set bits that it considered when building a block.

**jih2nn** 15:22
But a builder listens to the payload attribute event for their payload building, so it would make sense to add `inclusion_list_bits` to the event. (h/t <@1386598056320831509>) cc <@1035747431461167125>

**bharath.vedartham** 15:23
yeah I wonder if it would be nice to also send the `inclusion_list_bits` corresponding to the inclusion list txs in the payload attributes event?

**nflaig** 17:17
discussed this with Jihoon, there is a gap in the spec, the `payload_attributes` should give you all data you need to construct the bid and payload, I tend to think we should emit `inclusion_list_transactions` as a list of inclusion lists with fixed length of 16 and fill empty spots with `null` to allow you to derive the `inclusion_list_bits` 

this would put the burden to deduplicate transactions of all the 16 ILs on the EL/builder but that seems fine to me and maybe even better, because the CL just does a simple byte comparison to dedupe right now and the extra data we pass around seems negligible

alternatively, we could even get rid of `inclusion_list_bits` altogether if there is no good use case for it

I would suggest for now you can set dummy values (eg. all 0's) as this is not validated anywhere

**bharath.vedartham** 17:24
yup i m currently just setting it to all 1's. I am not entirely sure why we need `inclusion_list_bits` .  I think its mainly for proposers to reject bids which doesn't fulfil the IL requirements? but a builder could also fake it

**bharath.vedartham** 17:25
the main protection against not satisfying the IL would be that we don't extend on that payload

**bharath.vedartham** 17:26
<@586161934425128960> getting these in buildoor:
```
time="2026-06-04T17:20:51Z" level=error msg="Failed to submit bid" component=scheduler error="failed to submit bid: failed to submit bid: status 404: {\"code\":404,\"message\":\"Route POST:/eth/v1/beacon/execution_payload_bid not found\"}" slot=132
```
i think you might want to get the APIs to publish a bid and an envelope on the heze branch too

**nflaig** 17:26
`/eth/v1/beacon/execution_payload_bids` (note the `s` at the end)

**nflaig** 17:27
ah it might also be that you cannot publish payloads via lodestar yet, we didn't merge the hacky change that <@1035747431461167125> proposed

**bharath.vedartham** 17:30
didn't catch up to this one https://github.com/ethereum/beacon-APIs/pull/613/changes 🥲

**nc1234** 20:18
Yea I think this is the original intention. And I agree builder can fake that

**nc1234** 20:21
I think builder is in their interest to comply with as many ILs as they can, so their payload won't get re-orged out if chosen by the proposer. But at the same time, they are incentivized set `inclusion_list_bits` to all 1s so that it increases the chance that their bid to be accepted by proposer. So I don't think this bit mechanism does anything useful

**nc1234** 20:26
From proposer's perspective, it just picks the bids with the highest value, whether builder reveals the payload or not, or payload is IL compliant or not, proposer still gets the payment. If a builder keeps revealing payloads that are not IL compliant, they will get banned similar to how it keeps not revealing payloads in gloas

**nc1234** 20:42
Unless we penalize builder whose payload doesn't match what it claims to be in `inclusion_list_bits`

**sproul** 23:40
LH hasn't got this change yet, should we get it in for the next devnet?


### 2026-06-05

**bharath.vedartham** 04:50
i dont think we can tell from the bid that a builder has satisfied the IL without some sort of merkle proofs on the transaction root(which will need extending the bid structure and also increase its size with the proofs) 
I think I would like to question more why the bits needs to exist as the biggest defence against not satisfying the IL would be that the next proposer just simply doesn't extend on that block which is generally bad for the builder.

**nflaig** 08:01
it's part of devnet-5 per [doc](https://notes.ethereum.org/@ethpandaops/glamsterdam-devnet-5), and latest dora image already uses those

**jih2nn** 09:07
As <@1035747431461167125> pointed out, the original intention is to signal a proposer that the corresponding payload would be IL-compliant. When a builder found out lied about their bidlist, validators can disconnect from the builder.

I'm personally not aware of other use case than this. At the same time, it doesn't add that much complexity to the protocol. I've been fifty-fifty regarding the IL bitlist.

**jih2nn** 09:09
After discussing with <@586161934425128960>, I think there are three options.

1. Change the engine API to send a list of ILs, and let the EL to do deduplication. An IL at each index corresponds to the IL committee member at the index. `NULL` represents a missing IL. The deduplication becomes more efficient as the EL is aware of RLP—previously the CL did byte-to-byte comparisons—but now the engine API passes duplicate transactions.

2. Remove the bitlist. This is about whether we think the bitlist is worth to have. FYI, people agreed that it's worth to have that were in the FOCIL breakout in Svalbard (thanks to the use case mentioned above). Keen to learn if this has changed as more people chime in.

3. Leave everything else as-is and modify `payload_attributes` event to include `inclusion_list_bits`. `payload_attributes` event has matched the actual payloadAttributes parameter, so this will be an exception from that perspective.

Would love to learn what people prefer.

**jih2nn** 09:15
This is a good point. A payload can be IL-compliant even when it didn't consider some IL when the omitted IL doesn't add any new transaction. This is why I didn't consider an IL bitlist in the forkchoice. Because what matters is whether a payload satisfies the IL, rather than whether the bitlist is a superset to your IL view.

The bitlist is a protection for a proposer that signals the corresponding payload will be IL-compliant. But a counterargument is that all payloads are meant to be IL-compliant anyway.

You can also disconnect from a builder who produced a non-IL-compliant payload, which is possible even without the bitlist.

**bharath.vedartham** 16:27
I am fine with (1) and (3) from buildoor and builder perspective. as long as there is some way to derive the inclusion_list_bits

**bharath.vedartham** 16:28
yeah disconnecting from a builder will be interesting with ePBS. You can't disconnect from a p2p builder but you can disconnect from a builder via the builder-api

**bharath.vedartham** 16:29
we have no way to slash a builder outside of the fact that, even if the payload's IL is not satisfied, the builders trustless payment will go thru

**bharath.vedartham** 16:31
I dont see any gossip rules telling the proposer to ignore or reject the bid if it is not a superset of their inclusion list store? if we have the bits, should we add that?

**jih2nn** 16:43
Because it's the proposer who decides that, not validators who gossiping bids.

**jih2nn** 16:43
For a proposer, it's specified [here](https://github.com/ethereum/consensus-specs/blob/master/specs/heze/validator.md?plain=1#L118-L119).


### 2026-06-11

**bharath.vedartham** 09:33
for some reason, i see blocks being proposed and extended on successfully in this focil lodestar only chain but dora says the IL is not included? not sure if dora is right or wrong here
[attachment: Screenshot_2026-06-11_at_14.59.09.png]
[attachment: Screenshot_2026-06-11_at_14.59.39.png]

**nflaig** 13:10
images you sent don't load for me, but what Dora shows is incorrect, doesn't mean that lodestar is correct though 🙂

**bharath.vedartham** 18:24
no clue whats going on with my images, discord might not be accepting my images or so

**jih2nn** 19:41
See why we need censorship resistance? 😉


### 2026-06-12

**spencer_tb** 14:30
Which EL clients have the most up to date FOCIL branches - Besu/Etherex right? We'd like to start creating initial FOCIL EL test releases and we were thinking of basing them on the most update stable amsterdam devnet branches (`bal-devnet-7` currently), does that sound good?

We will create a test release tracker similar to https://github.com/ethereum/execution-specs/issues/2915, with all the EL specifc changes required before a release!

cc <@1443132403001589771> <@741651225576996935> <@510888004366368794>

**edgl_dev** 14:32
Sounds good, currently  our focil branch is based off glamsterdam-devnet-5, which has all of bal-devnet-7 + target gas limit fcu

**fab_10** 16:08
For Besu branch `focil` is on glamsterdam-devnet-4 that I was said is compatible with glamsterdam-devnet-5 on the EL side, so ready as well


### 2026-06-16

**jih2nn** 12:34
[FOCIL breakout #36](https://github.com/ethereum/pm/issues/2121) <<t:1781614800:R>>! We can discuss:

- Client development
- Spec changes

Today, we have many details to decide and discuss such as IL bitlist, PayloadStatusV2, ACCEPTED payloads and non-finality. Please chime in if you have time. See you soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1

**0xunclebill** 14:12
looks like were able to interop with lodestar
[attachment: image.png]

**0xunclebill** 14:13
image should be ready in like 20 min `ethpandaops/lighthouse:focil`

**0xunclebill** 14:15
theres an occasional lodestar re-orged envelope (9 so far) 
for slot 113 i believe the payload didnt satisfy the ILs

**nflaig** 14:18
I added a warning log for that

**barnabasbusa** 14:29
we ship focil with epbs?

**0xunclebill** 14:49
now that the glam devnet 5 is relatively stable maybe we could start thinking about a focil devnet?

**0xunclebill** 14:57
I added a warning log for that

**barnabasbusa** 15:05
8282 first ser

**barnabasbusa** 15:05
builder api first ser

**barnabasbusa** 15:06
fix some prysm bugs if you are too bored

**barnabasbusa** 15:06
😂

**0xunclebill** 15:35
lol yeah yeah okay back to work


### 2026-06-17

**jih2nn** 15:35
Summary of breakout #36: https://github.com/ethereum/pm/issues/2121#issuecomment-4732268993
Shorter summary of breakout #36: https://x.com/jih2nn/status/2067269745372758304


### 2026-06-18

**jih2nn** 07:29
Following the discussion in breakout #36, I've opened a [PR](https://github.com/ethereum/consensus-specs/pull/5371) that removes the IL bitlist from bid.


### 2026-06-19

**felix314159_** 12:55
as some of you know, yesterday steel released the first [focil tests release](https://github.com/ethereum/execution-specs/issues/3007). in addition to these tests, there also is a [focil hive simulator](https://github.com/felix314159/hive/pull/3) available with more tests (different than the steel tests, so you should ensure you pass both). so far we have been successfully testing with besu and ethrex, and it would be nice to have more client teams participate. please let me know as soon as any other client is ready, or feel free to post a status update so that we can get an overview of how much progress the different clients have made

**marchhill** 13:25
made a PR here to add nethermind mapper https://github.com/felix314159/hive/pull/4

**felix314159_** 13:26
i didn't see that 😄 pls ping me whenever u have to wait multiple days for sth. i will get it merged asap

**soispoke** 13:33
I think we should keep the bitlist. The main benefit is that it lets proposers avoid selecting censoring payloads at selection time, without it the proposer is blind to IL satisfaction and the builder is only punished after the fact, which is actually a liveness issue: you have more chances of selecting a payload than then gets reorged without the bitlist because you’re « flying blind »

**soispoke** 13:35
I agree the mechanism and the CR works without it

**soispoke** 13:35
But in this case it’s about liveness not CR

**jih2nn** 13:35
Assuming it's as a trustless payment, what is the reason for a builder to produce a censoring payload?

**jih2nn** 13:36
Even if the bitlist is good, the payload can be censoring one.

**jih2nn** 13:36
It's a "signal" and all payloads are expected to be IL-compliant by default.

**soispoke** 13:37
The idea is that it’s not rational for builders to lie

**soispoke** 13:37
But if they are not you want to skip them right away not wait until the payload is reorged

**potuz** 13:37
In addition to Thomas's point. There's also the benefit that it allows the proposer/P2P to choose/propagate  bids that are compatible with their forkchoice view. Without this, a builder that hasn't seen the right includers may even prevent other bids from propagating over P2P, so the right bids don't even reach the proposer

**jih2nn** 13:39
How the right bids fail to reach to the proposer?

**potuz** 13:39
They paid less therefore they're dropped

**soispoke** 13:39
Yeah the bid value is the only signal available without the bitlist

**jih2nn** 13:39
Such builder can just produce a good bitlist.

**soispoke** 13:40
It’s not rational for them to do that though

**marchhill** 13:40
as some of you know, yesterday steel

**jih2nn** 13:40
I don't see why a censoring builder behaves honestly only for the bitlist.

**potuz** 13:41
Yes but there's a difference on doing this from malicious behavior than just honest but unfortunate one

**jih2nn** 13:41
It's irrational to produce a censoring payload either.

**potuz** 13:41
The builder may not have seen the includers

**potuz** 13:42
This also protects such builders from having to pay for a Payload that will be reorged

**soispoke** 13:42
Yeah it means the builder is able to choose bids based on its current view

**soispoke** 13:42
of the ILs it’s seen

**jih2nn** 13:44
A proposer can choose the highest bid anyway. It doesn't protect the builder.

**potuz** 13:45
That's again not good behavior and on top of this if the proposer chooses the wrong bid and the bit list is included then attesters will reorg it's block

**potuz** 13:45
So he may as well not propose

**jih2nn** 13:45
No, it's not. The bitlist is not part of forkchoice.

**potuz** 13:46
It should be

**potuz** 13:46
You should not vote for a block that promises not to satisfy your view of IL

**jih2nn** 13:47
A payload with a subset bitlist can be IL-compliant. What matters is payload, not the bitlist.

**soispoke** 13:48
The rule should be the subset one

**soispoke** 13:48
As in it’s only reorged if the payload includes less txns than the ones it committed to via the bitlist

**potuz** 13:49
No, the bit list should be not of which txs were included, but of which includers are satisfied. Eg: if my Payload is full and I haven't included a single txs from includers I need to set a full bit list anyway

**potuz** 13:49
If it's not like this then the whole design is wrong

**jih2nn** 13:49
No, it happens when ILs overlap.

**potuz** 13:49
😄

**soispoke** 13:50
That’s the design, bitlist of ILs not txns

**potuz** 13:51
Then an attester should know that a Payload is compatible with their view just knowing the bitlist

**soispoke** 13:51
at least here https://ethereum-magicians.org/t/epbs-focil-compatibility/24777

**potuz** 13:51
And I don't get how a subset is compliant

**jih2nn** 13:52
It's when a missing IL doesn't add any new transactions.

**jih2nn** 13:52
In the same vein, this is not guaranteed.

**potuz** 13:52
Then it's satisfied and the bit should be set

**jih2nn** 13:52
The builder didn't see that IL so they didn't set it. But when that IL doesn't add any new transaction, its payload will be IL-compliant.

**potuz** 13:53
That's fine, it's fine to drop this bid here anyway

**soispoke** 13:53
So it’s compliant by accident

**soispoke** 13:53
Idk why we would want that to work specifically

**jih2nn** 13:54
So you want something similar to PTC's negative vote? As in, what allows a proposer to reorg a payload honestly and safely.

**potuz** 13:55
This is attesters for the current block, they should reorg it on the spot if it chose the wrong bid

**potuz** 13:56
It protects the builder from eventually not seeing some lists

**potuz** 13:56
It lets the proposer to get the right bids over p2p

**potuz** 13:56
It doesn't make sense not to include it

**potuz** 13:57
And it definitely needs to be part of forkchoice

**soispoke** 13:58
High level it’s just an important part of the whole commit and reveal principle imo, you need to include the relevant information in what you commit to

**soispoke** 13:58
Otherwise it introduces unnecessary uncertainty

**jih2nn** 14:00
So the use case is a builder can be excused when they didn't see some IL that makes their payload not IL-compliant AND when they use trustless payment?

**potuz** 14:00
They aren't excused, they are simply not chosen

**potuz** 14:01
And the chain gets to see a valid Payload instead of none

**jih2nn** 14:01
They can be chosen but they won't be forced to pay.

**potuz** 14:02
With a vanilla implementation if they are chosen and attesters for any reason anyway make that block canonical, the builder pays

**jih2nn** 14:03
It looks similar to commit and reveal scheme but I don't think that's strictly true. You cannot derive the exact ILs that are committed. It's not 1:1 mapping.

**potuz** 14:03
But on the normal situation if both the builder and the proposer didn't see an includer even with the freeze time. Then the whole slot will be reorged

**soispoke** 14:03
Yeah I know it’s not 1 to 1 mapping but it’s additional/valuable info to improve liveness

**jih2nn** 14:03
I don't follow this one?

**soispoke** 14:04
I think this means builder and proposer didn’t see it but most attesters did

**potuz** 14:05
The only way an honest builder sends a non compliant bid is if it hasn't seen an includer. The only way an honest proposer chooses it is if it hasn't seen it either. If both of these things happen the block will be reorged by honest attesters

**jih2nn** 14:05
Right, I'm not in the best head space as a disclaimer. It's late in my timezone.

**soispoke** 14:06
We can definitely pick this conversation up later or on Monday just thought it was imprtant to flag it

**jih2nn** 14:08
Not sure if this is true. Assuming honest majority, the payload won't be reorged.

**potuz** 14:09
I think one point I want to stress is that even disregarding all the benefits I listed above. The biggest point is that it makes the incentives to be aligned. Without the bitlist and it being part of forkchoice, proposers rational behavior is to include censoring blocks if they pay more

**potuz** 14:09
And this alone should be enough of an argument

**jih2nn** 14:10
How can proposers canonicalize censoring payloads?

**soispoke** 14:10
They can’t but they can choose it

**soispoke** 14:10
And it will be reorged

**soispoke** 14:10
But it’s a liveness failure

**potuz** 14:10
They can canonicalize their blocks

**jih2nn** 14:11
They don't know whether the corresponding payload is IL-compliant or not. Their incentive is choosing the highest bid, but a payload will be reorged if it's not IL-compliant.

**jih2nn** 14:11
And this is why you guys want to have the bidlist and include it in the forkchoice IIUC

**jih2nn** 14:14
In this case, i.e., when the *highest* bidder didn't see some IL, it might also imply that other validators/builders are likely to not see it too. I'm just thinking about how severe this would be.

**soispoke** 14:16
That’s right, I think the most important thing is still to let the proposer chose bids that are aligned with his local view even if it’s not the view most other nodes have

**potuz** 14:16
That's irrelevant here. Let's be more verbose. 

Without the bitlist in the bid. 

1) Censoring builder (even if honest but didn't see an includer) sends a bid that will not satisfy the proposer list, but pays more. 
2) Proposer chooses that bid, he doesn't care that the payload will be reorged, he will be included and the payload will pay him.

With the bitlist in the bid:

1) Same as above
2) Proposer will not choose that bid because if he does, the attesters will reorg his block and he wont be paid. 

That alone is enough of a reason. 

In addition you get: 

An honest but economically irrational proposer that wants to choose non-censoring payloads, may not even see non-censoring bids coming from P2P **because** p2p dropped them in favor of a censoring one. 

An honest but disconnected builder that does not want to censor, by chance got his payload chosen and now he's lost money.

**jih2nn** 14:20
So this is not canonicalizing censoring payload as you said. It's just repeat of what's already discussed. Also, I want to point out that this is when using trustless payment.

> may not even see non-censoring bids coming from P2P because p2p dropped them in favor of a censoring one. 

Why is this happening?

**jih2nn** 14:20
Ah, wait. You said block.

**soispoke** 14:20
Beacon block

**jih2nn** 14:21
It's weird to say censoring "block". Payload is what can censor.

**jih2nn** 14:22
So this is the use case IIUC.

**jih2nn** 14:22
Let alone the impact of the use case.

**jih2nn** 14:23
> - _[IGNORE]_ this bid is the highest value bid seen for the tuple `(bid.slot, bid.parent_block_hash, bid.parent_block_root)`.

**jih2nn** 14:25
Ah, nvm. I misread it.

**soispoke** 14:26
not sure I’m following what you mean with the last messages but it was right that you can canonicalize a beacon block but not a payload

**jih2nn** 15:00
Thank you everyone for sharing your input. cc <@755590043632140352> <@725415098331430932> A use case of preventing an honest builder from being forced to pay when it shouldn't makes sense to me. I will think about the best way to implement this. For instance, there might be a better way than reorging a beacon block such as not forcing a poor builder a payment instead, so we can have a block at least.

**potuz** 15:01
The most important use case is to make it rational for the proposer not to include censoring Payloads

**potuz** 15:01
Otherwise it's irrational

**jih2nn** 15:05
What's the most important may vary depending on values or perspective IMO. Not saying one is not important or whatnot.

**bharath.vedartham** 15:25
this might have already been covered but i m confused on why the builder can't just lie in the bitlist that they have satisfied the ILs by setting it to all 1's? The p2p gossip rules would pass and fork choice checks for the bitlist would work too? But then the payload would get reorged by next slot attesters. 
It just feels like a field which is very easy to manipulate? and attesters have no easy way to know whether the builder is lying or not?

**potuz** 15:34
The builder can always lie, malicious behavior can always bypass this

**potuz** 15:35
what is the problem with that?

**bharath.vedartham** 15:49
yup, my question is does it make sense to have a fork choice rule which can quite easily be bypassed. I can imagine builders just setting the list to all 1's in the bid bypassing the p2p and forkchoice rules and then competing primarily on the bid value. 
I think having the bitlist field, integrating it into p2p and forkchoice is basically assuming that builders honestly set this bistlist.

**potuz** 15:51
the point is that builders are now honest participant in consensus, and they can have missed an includer. By not making this part of forkchoice, the proposer is incentivized to include this honest builder bid in its block and grieve an honest builder that just happen to have been disconnected and now is forced to pay

**potuz** 15:51
for a payload it didn't mean to construct

**bharath.vedartham** 16:24
your case assumes that the both the builder have honestly set it. My concern is that if assuming that they will honestly set it is correct? and also attesters have no way to find out if they are being honest or not. not sure if a rule like that makes sense? unlike today where I think attesters have a way to know if the proposer is following the honest behaviour and reorg according to that. 
I think in your case, its kinda on the builder for bidding the highest knowing that it hasn't seen most of the IL and can be reorged

**bharath.vedartham** 16:25
TLDR; my main concern is having a forkchoice rule which can be quite easily bypassable. The bitlist is then a very best effort, we hope the builder sets it right cause otherwise you still have the same liveness issues that you are trying to solve

**bharath.vedartham** 16:26
i m thinking about cases where builders just ignore it and set it to all 1's

**jih2nn** 16:27
Only the bitlist rule is bypassed. The payload will get reorged anyway.

**jih2nn** 16:28
That's why I view "a use case of preventing an honest builder from being forced to pay" is the main reason. A proposer will never know whether they choose a censoring payload until it gets revealed.

**bharath.vedartham** 16:28
Yeah this is fine and totally correct

**bharath.vedartham** 16:33
Yeah I can see this use case, a honest builder can avoid paying in this case and the bid would be dropped assuming honestly set

**nc1234** 19:14
So to recep, bitlist is there to reject bids from honest builders who is unfortunately missing some ILs in its view, which improves liveness in the honest scenario. It doesn't prevent malicious builders faking bit list, such payload with be re-orged out anyway, this is the same liveness issue like gloas where a builder can submits some luxurious bid and withhold the payload intentionally

**nc1234** 19:15
Am I understanding this correctly?

**potuz** 19:26
The first part is right, I didn't get the connection with the second part, yes builders can always buy a block and reveal crap or don't reveal at all

**nc1234** 19:34
My point is a malicious builder in gloas can make its bid very appealing that proposer will accept, and then proceed to do a "rug pull", whether to withhold the payload, or reveal a payload with invalid tx etc. With bitlist it's the same thing, set bits to all 1s, then proceed to reveal a payload that is not IL compliant.

**nc1234** 19:35
So bitlist mechanism doesn't prevent the mallicious case, but just handle the honest case

**potuz** 19:44
Yes that's all true, the bitlist in the bid is not there to prevent this


### 2026-06-20

**jih2nn** 00:29
and you can add a decision branch of trustless vs. trusted payment on top of the scenario

**jih2nn** 00:30
Reminder that the honest case is about trustless payment


### 2026-06-22

**nc1234** 22:20
I have updated https://github.com/ethereum/beacon-APIs/pull/490 to have reference to heze instead of eip-7805. I left out the bit list part in the inclusion list type since it's pending for discussion


### 2026-06-23

**nero_eth** 10:12
Regarding the bitlist, I'd just drop it. Builders can lie about it without any economic consequences, and proposers wouldn't even care as long as they get their unconditional payment. Independent from the bitlist, builders who produce invalid payloads (bc of censoring) will lose reputation and should only ever be connected to with unconditional payments.
So if it's simpler and nothing really changes, drop it. One can still have the bitlist between builders and validators on the p2p.

**bridge-bot** 10:44
<soispoke> to me it's not really about proposers, more about improving liveness guarantees

**nero_eth** 10:52
for whom are the bids if not proposers?

**nero_eth** 10:53
I thought we'd put there to allow the proposer to pick a bid that is a superset of its own IL view

**bridge-bot** 10:56
<soispoke> It is for proposers but the concern is not about them receiving payments it’s about them choosing bids associated with payload that are invalid which results in liveness failures

**jih2nn** 10:57
Let's say that `IL_A` contains a unique and valid transaction among ILs, and a payload is not full. It can improve liveness compared to the case without bitlist when:

1) The highest bidder couldn't listen to `IL_A`.
2) A proposer listened to `IL_A`.
3) The majority of attesters listened to `IL_A`.

Because without bitlist, the payload should've been reorged. Note that this requires honestly set bitlists, which might not be true in trusted payment.

**nero_eth** 10:57
right but economically rational proposer wouldn't care as long as they are paid. And honest proposers would disconnect from builders that have caused invalid payloads (not obeying the IL) in the past

**0xunclebill** 10:58
it would be irrational to lie about the bitlist from the builders pov

**0xunclebill** 10:58
why not just avoid the invalid payload in the first place

**nero_eth** 10:58
why wouldn't a builder (ignoring reputation) not just always set all bits to 1?

**0xunclebill** 10:59
that seems irrational to me, the payload is invalid and they lose money

**nero_eth** 10:59
So the bits will be enforced?

**nero_eth** 10:59
Instead of just being for signaling?

**jih2nn** 11:00
Yes it will be part of forkchoice.

**0xunclebill** 11:00
i would assume a proposer wouldnt even accept a bid unless all bits set to 1. probably should just drop those bids on p2p as well maybe

**nero_eth** 11:01
Ah I see, so not just signaling. And if the builder claims to have set a bit too much, e.g. one where the IL was never available?

**0xunclebill** 11:02
yeah maybe all bits set to 1 is aggressive, probably something like bits set match the proposers view

**jih2nn** 11:02
It will be basically no-op. If their payload turns out to be not IL-compliant, clients maybe downscore or disconnect the builder.

**jih2nn** 11:03
I think it's helpful to examine trustless and trusted payment cases separately.

**jih2nn** 11:03
Here is another example that the bitlist can prevent an honest builder from being forced to pay when they couldn't listen to some IL.

1) The highest bidder couldn't listen to `IL_A`.
2) The highest bidder used trustless payment.
3) A proposer couldn't listened to `IL_A`.
4) The majority of attesters listened to `IL_A`.

This can be useful when network is not good, software bug, etc.

**nero_eth** 11:04
yeah agree, although, in the trusted part you can always be screwed by having the builder not release the payload. So, maybe we can even ignore it as it's in control of builders/relays anyway

**jih2nn** 11:05
Exactly. For trusted payment, builders can lie about the bitlist because they won't pay anyway once their payload is reorged. A proposer should be aware of taking a risk of not getting paid when using trusted payment.

Builders might be confident that they are able to get all ILs via good network connection, req/resp, etc, and just try to compete with bid value. However, this might reveal their private transactions and I'm not sure what would be their preferences/strategies.

**nero_eth** 11:06
and for the trustless payment, the bit list allows the proposer to contribute to liveness of the chain, even though the proposer has no economic incentive for doing so.

**bridge-bot** 11:07
<soispoke> I think the fact that he has no incentives to « not do so » is another way to think about

**jih2nn** 11:07
It depends on the design. If the protocol reorgs a block with a subset bitlist, the proposer has economic incentive to do so.

**nero_eth** 11:08
if the proposer goes for the trustless payment and the highest bid comes with a all 1s bitlist, rational proposers would pick it. Assuming one IL was never published

**bridge-bot** 11:08
<soispoke> As in, proposers will act honestly in the default case which helps

**nero_eth** 11:09
right, I'm more thinking of the all 1s bitlist in a scenario where one IL was never published. In this case proposer gets paid, builder is fine, everythings good even though the bitlist was overly optimistic?

**jih2nn** 11:09
Yes, this is why builders would have no reason to lie their bitlists when using trustless payment.

**jih2nn** 11:10
So we assume the payload is good, right? Yes, everything will be fine. Because you cannot know whether the IL existed or not in a distributed system.

**nero_eth** 11:10
Or put differently, builders have no consequences to fear when setting bits optimisticly

**jih2nn** 11:10
As long as their payload is good.

**nero_eth** 11:11
E.g. trustless payment, payload is fine, payload obeys majority attesters view but bitlist overly optimistic (e.g. all 1s although 1 IL committee member was offline)

**nero_eth** 11:11
I see yeah, this might be fine

**nero_eth** 11:11
Ofc means, builders may just do all 1s all the time

**jih2nn** 11:11
Note that this also holds for trusted payment.

**jih2nn** 11:12
My understanding of the benefit of bitlist is it prevents or mitigates the worst case, i.e., payload reorg, an honest builder being forced to pay when acting honest because of their network issue or whatnot, etc.

**jih2nn** 11:14
It also aligns the proposer's incentive to choose only bids that have IL-compliant payloads, although it's their best attempt (because they will never know the payload's IL compliance until it's revealed.)

**nero_eth** 11:14
Hmm I'm not sure if this holds - like, being a defense for builders.
As a honest/economically rational validator, I will always pick the highest unconditional payment, no matter what's in the bitlist

**jih2nn** 11:15
This holds for both trustless and trusted payments, if the protocol reorgs bids with subset bitlists.

**jih2nn** 11:15
Yeah, but what if the protocol reorgs your block if it has a subset bitlist?

**jih2nn** 11:15
Here, it's a beacon block, not a payload.

**nero_eth** 11:16
right yeah, I'd pick the highest bit that is at the same time at least a superset of my local view

**jih2nn** 11:16
And this is what I meant by incentive alignment for proposers.

**nero_eth** 11:16
gotcha, now it makes sense.

**jih2nn** 11:17
Thanks for the discussion, I'm sure it'd be helpful for other people as well.


### 2026-06-24

**nero_eth** 06:17
Will the attesters of slot n+1 do a view freeze at 10s(?) in slot n?

**nero_eth** 06:26
nvm. I checked the specs and found that it uses `is_timely` flags

**nero_eth** 06:26
and it's at 8s, not 10s.


### 2026-06-27

**nflaig** 09:07
4. including it in `payload_attributes` event as top-level field, we are likely gonna change that in gloas since we remove `parent_block_number` so we could add a `heze` version of this which adds `inclusion_list_bits`, this seems better to me than adding it to `PayloadAttributesV<N>` because the local execution client doesn't care about it and we can keep the change isolated to the beacon-apis event definition

so since (2) seems controversial, I would probably go with (4), but we can also further consider (1) as an option but needs more discussion


### 2026-06-29

**jih2nn** 14:10
[FOCIL breakout #37](https://github.com/ethereum/pm/issues/2142) <t:1782824400:R>! We can discuss:

- Client development
- Spec changes

We can discuss [engine APIs](https://github.com/ethereum/execution-apis/pull/609), adding IL bitlist back, `payload_attributes` event and so on.

Please feel free to add more agenda, if any. Let's talk soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-06-30

**edgl_dev** 10:30
i updated ethrex to use the latest fixtures tests-focil@v0.1.0, all passing , though it seems they are not up to date with the latest changes from https://github.com/ethereum/execution-apis/pull/609

**jih2nn** 10:45
Just a heads up, once the spec is stabilized, I'll collab with STEEL to update EEST.

**jih2nn** 14:24
Could you or <@1035747431461167125> apply this change to [beacon-apis for FOCIL](https://github.com/ethereum/beacon-APIs/pull/490)? Or do we have to wait for #621?

**nflaig** 14:51
I would wait for #621 otherwise you just have merge conflicts afterwards

**nflaig** 14:51
waiting for feedback from builders to merge that


### 2026-07-01

**jih2nn** 09:45
Summary of breakout #37: https://github.com/ethereum/pm/issues/2142#issuecomment-4852788322
Shorter summary of breakout #37: https://x.com/jih2nn/status/2072255131924746443


### 2026-07-02

**edgl_dev** 11:47
Unsure if its useful given the wait for the spec merge to get new tests but i rebased our focil branch to glam-6 however the current fixtures aren't filled for glam-6

**fab_10** 12:12
Sorry I wasn't able to join the latest calls, but I just want to share that Besu `focil` branch is rebased on `glamsterdam-devnet-6`


### 2026-07-13

**nc1234** 06:19
https://ethresear.ch/t/sybil-attacks-on-aucil/25447 I saw this post and I don't know if this raises any concern about Sybil Attack on Focil. I know nothing about the topic, just raising some awareness.


### 2026-07-14

**agnxsh** 09:40
What is the maximum time for which clients should retain inclusion list say for example, in a very forked network? trying to understand these semantics so that inclusion list can be dealt with differently while syncing since I do notice, there are fork choice changes in heze.

cc <@845691100072509460>

**agnxsh** 09:42
From <@654267572107083777> 

> because various answers to this question determine whether the ilpool itself should be storing all of this (if it's short-enough duration, yeah) or whether it's going to need database support (which, while I find the, say, store 18 days or something of ILs a profoundly uncompelling tradeoff in general, it would not make sense to have up to 8GB of ILs in memory

**jih2nn** 09:45
The CL needs to store ILs for the recent 2 slots whereas the EL needs to retain ILs for the tip of each branch. Validators will follow attestations for previous slots.

**tersec** 09:48
can this be somehow attached (directly or indirectly) to https://github.com/ethereum/consensus-specs/blob/v1.7.0-alpha.12/specs/heze/p2p-interface.md#inclusionlistbycommitteeindices-v1 ?

**jih2nn** 09:50
https://github.com/ethereum/consensus-specs/pull/5424

**jih2nn** 09:50
Please give it a review, if you have some time

**jih2nn** 09:51
Also, I'd like to mention that I'm planning to revamp IL store spec. It has quite a room for improvement IMO.


### 2026-07-15

**tersec** 09:30
question, suppose there was a fork a couple epochs prior and some shuffling changes since so two proposer share a slot. how does FOCIL's 2 slot retention work here? to apply each block still requires an IL. so is it that those ILs not on what the client considers a canonical chain must be checked but not kept, and those on the client's canonical chain (which is the usual req/resp criteria) have to be kept?

and if a client reorgs, see above, if it hasn't been keeping the ILs on other forks, it would mean that at least for 1 slot it couldn't return 2 slots retention

**jih2nn** 10:41
IIUC, the question is about when a node switches to a different branch.

1.
When a node moves to a different branch, it will follow what attesters on that branch have decided. You don't need ILs to process each block. ILs are for fork-choice and it is decided by those attesters on the branch. However, you need to know whether the payload at the tip satisfied the ILs. This is to ensure you will have the same fork-choice view after moving to another branch. This is why the EL needs to remember ILs for the tip of each branch.

2.
IL committee is a subset of beacon committee. As long as it hasn't passed 2 epochs since the fork happened, branches will share IL committees, so you will have 2 slots retention for different branches. If the divergence lasts more than 2 epochs, you will have ILs only for your branch. This can lead to a different IL-view after you move to a different branch. This is why I think we should turn-off IL enforcement under non-finalizing situation. The network will be likely converge, but prioritizing the network recovery in such case makes more sense IMO.

3.
A node from a different branch can produce an IL that might contain some transaction that cannot be included in your branch, but this is fine. All nodes on your branch will use the same state, so it will lead to the same result deterministically.


### 2026-07-16

**agnxsh** 16:43
> This is why the EL needs to remember ILs for the tip of each branch.
<@845691100072509460> don't you think the ELs would spend a pretty decent chunk of mem caching ILs across different branches in a really forked network? i'm wondering if there's any protocol level changes that can be made to reduce these overheads.

**jih2nn** 17:48
The max size of all ILs is 128KiB. How many forks do we usually consider as a badly forked network?

**tersec** 17:49
Holesky saw near 100

**tersec** 17:50
But it's not really bounded

**tersec** 17:50
The trouble is that a nonfinalizing network can in theory go back to very old forks, even if they're one block long

**jih2nn** 17:54
My point is how much the increased memory usage by ILs is meaningful when we're talking about 300M gas block.

**tersec** 17:57
in a finalizing network, negligible. In a nonfinalizing network, blocks still can't be larger than 10MB (CL gossip constraints), but it's not hard to start spending 15, 20+ MB on nothing but ILs, in a growing way

**jih2nn** 18:17
You need 115 and 153 forks with full ILs to reach 15MB and 20MB respectively.

> blocks still can't be larger than 10MB (CL gossip constraints), but it's not hard to start spending 15, 20+ MB on nothing but ILs, in a growing way

This is not a fair comparison. IL max size is also bounded.

A fair comparison would be how much ILs add memory usage per fork. ILs can add 128KiB while a block does 10MB at the worst case per fork. I'm sure there will be other data than block and ILs, too.

Given these, what ILs add would be ~1% of data per fork.


### 2026-07-21

**jih2nn** 08:30
[FOCIL breakout #38](https://github.com/ethereum/pm/issues/2146) <t:1784638800:R>! We can discuss:

- Client development
- Spec changes

We can discuss [engine APIs](https://github.com/ethereum/execution-apis/pull/609) and more. See you soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1

**potuz** 14:17
I second point 2 here. I think it makes for a safer more resilient protocol to only enforce ILs when the finalized checkpoint is from the previous epoch.

**tersec** 14:33
ok, makes things simpler

**wolovim** 16:10
FOCIL 38

**nc1234** 23:55
<@845691100072509460> Sorry I missed the breakout (too early for me). Watched the recording and looks like you are in the process of revamping the store. Feel free to close any of my PRs and keep anything that's useful


### 2026-07-23

**jih2nn** 06:10
Summary of breakout #38: https://github.com/ethereum/pm/issues/2146#issuecomment-5055002818
Shorter summary of breakout #38: https://x.com/jih2nn/status/2080173455836946776


### 2026-08-03

**jih2nn** 15:55
Just sharing a news that FOCIL's engine APIs has merged: https://github.com/ethereum/execution-apis/blob/main/src/engine/bogota.md

Special thanks to <@425572898787426305> and everyone who provided feedback <@1035747431461167125> <@993802539856314398> <@508125616940515329> <@822475622956662814>!


### 2026-08-04

**jih2nn** 10:21
[FOCIL breakout #39](https://github.com/ethereum/pm/issues/2179) <t:1785848400:R>! We can discuss:

- Client development
- Spec changes

We can discuss engine APIs, IL store changes, the first devnet scope and more. See you soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1

**jih2nn** 13:30
CL devs, please review these PRs when you have some time:

- https://github.com/ethereum/consensus-specs/pull/5512
- https://github.com/ethereum/consensus-specs/pull/5513

**wolovim** 19:44
FOCIL 39


### 2026-08-05

**jih2nn** 09:13
Summary of breakout #39: https://github.com/ethereum/pm/issues/2179#issuecomment-5189812445
Shorter summary of breakout #39: https://x.com/jih2nn/status/2084930522145591804


### 2026-08-07

**jih2nn** 03:50
I've finally modified IL store to handle req/resp properly. Thanks <@1035747431461167125> for spotting this issue again!

For anyone interested, see [#5460](https://github.com/ethereum/consensus-specs/pull/5460) and [#5513](https://github.com/ethereum/consensus-specs/pull/5513).


### 2026-08-12

**ivanlitteri** 18:00
Hey! I've been out of the loop for a couple of weeks. I'm currently setting up `focil-devnet-0` branch as it was requested in https://discord.com/channels/595666850260713488/892088344438255616/1537022531083706419. Are clients' FOCIL implementations already on top of `glamsterdam-devnet-8`?

**barnabasbusa** 18:49
it should be 👀

**barnabasbusa** 18:49
but we don't have any client branches up yet 😄

**ivanlitteri** 18:51
No clients with `focil-devnet-0` right? I think the ones that we've been working for FOCIL so far are named `focil` currently (I'll test against them until the new ones are set up)

**jih2nn** 19:24
We have some EL clients working on FOCIL but all based on devnet-7. CLs are still busy with ePBS.

FYI, EELS/EEST will be rebased and updated on top of devnet-8 soon.

**ivanlitteri** 19:28
Thanks for the heads-up!


### 2026-08-13

**ivanlitteri** 14:57
Added a PR with a couple of fixes https://github.com/ethereum/execution-specs/pull/3370


### 2026-08-17

**jih2nn** 12:58
[FOCIL breakout #40](https://github.com/ethereum/pm/issues/2194) <t:1787058000:R>! We can discuss:

- Client development
- Spec changes

We can discuss development status, IL store changes and more. See you soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-08-18

**nc1234** 03:28
Here's lodestar's development update in case I can't wake up to join the call (breakout is 6am my time):
We have rebased focil on top of devnet 8 stuff https://github.com/ChainSafe/lodestar/pull/9842 and this is the focil-devnet-0 branch for interop purpose cc. <@412614104222531604>  . It should include all Heze stuff from alpha.13, exeuction apis, and the unmerged beacon apis. Anything that will go into alpha.14 are not implemented. I am able to run two lodestar/ethrex pairs on local kurtosis and I am able to see ILs gossiping and finalized. cc. <@281967554572976128>

**nc1234** 03:29
Happy to run more client pairs if available

**wolovim** 15:21
FOCIL 40


### 2026-08-19

**jih2nn** 10:47
Summary of breakout #40: https://github.com/ethereum/pm/issues/2194#issuecomment-5341001660
Shorter summary of breakout #40: https://x.com/jih2nn/status/2090027687343694203

**fab_10** 15:04
I am having issues running the tests, basically the issue is that the generated genesis does not have the Bogota fork, am I doing something wrong?

**jih2nn** 15:06
cc <@892053833121923094>

**ivanlitteri** 15:13
We had to make some changes to our test runner

**ivanlitteri** 15:21
This is because EEST activates FOCIL under Amsterdam, but we gate it under Hegota (probably it is the same for you)

**fab_10** 15:27
yes same for me

**fab_10** 15:55
could you share your Kurtosis setup so I can try adding Besu?

**barnabasbusa** 16:47
just run with gloas fork epoch 1, and heze fork epoch 2

**barnabasbusa** 16:47
I also have the spec sheet up with an example

**marioevz** 17:23
I'll try to put out a new release with this fixed asap


### 2026-08-20

**marioevz** 01:08
🧪 New FOCIL Devnet-0 release, `tests-focil-devnet@v0.2.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-focil-devnet%40v0.2.0

Please let me know if you find any issues with the tests. Source branch can be found here: https://github.com/ethereum/execution-specs/tree/devnets/focil/0

**jih2nn** 07:22
In case you missed it, here is the CL's alpha.14 for focil-devnet-0.

**fab_10** 12:31
I still do not see Bogota fork in the generated genesis file

**marioevz** 13:02
Taking a look 👍


### 2026-08-21

**marioevz** 04:35
FOCIL Devnet-0 Updates


### 2026-08-27

**mehdi.aouadi** 12:27
Teku `focil-devnet-0` branch is ready for testing. It's rebased on top of `glamsterdam-devnet-8`. I just published a docker image: `ethpandaops/teku:focil-devnet-0`. I managed to interop with Lodestar and Ethrex (`ethpandaops/ethrex:focil-devnet-0`) as EL for both. A couple of issues I noticed:
- Besu (`ethpandaops/besu:focil-devnet-0`) was returning json transactions instead of raw ones when calling `engine_getInclusionListV1`
- Lodestar (`ethpandaops/ethrex:focil-devnet-0`) seems to be still using `inclusion_list_committee_root` instead of the `dependant_root` for the inclusion_list SSE
- Dora latest doesn't show inclusion lists and `bbusa/dora:focil` is still expecting `inclusion_list_committee_root` instead of the `dependant_root`

**barnabasbusa** 13:29
can you try with just latest master, and no longer bbusa/dora:focil image?

**mehdi.aouadi** 13:39
I just tried `ethpandaops/dora:master-latest` and got: `beacon block stream failed to decode inclusion_list event: inclusion list committee root missing`

**barnabasbusa** 13:40
ok taking a look, thought we had all latest alpha 14 merged in already

**fab_10** 13:42
I will look into the Besu response

**barnabasbusa** 13:42
I'll have a fix up soon

**barnabasbusa** 23:09
can you try again please?

**barnabasbusa** 23:10
<@586161934425128960> Can you fix lodestar to use the renamed fields?


### 2026-08-28

**mehdi.aouadi** 08:07
Works fine 🔥

**barnabasbusa** 08:12
<@993802539856314398> looks like you guys don't suppor gloas genesis with the focil branch?

**barnabasbusa** 08:12
```
2026-08-28 08:11:01.589 FATAL - Teku failed to start
java.util.concurrent.CompletionException: java.lang.IllegalArgumentException: Genesis block root 0xe7839f79949ae5aca2465f0c5805c35d696e9ba79ea6e3271779b93c3d090a6c does not match genesis state latest block root 0xfce6bddd8fcae01996b343b48e89ea5ad777abd9c7170a6eae30746988abc20d
```

**barnabasbusa** 08:26
seems like its a non focil related bug

**barnabasbusa** 08:26
just in general your master branch can't handle gloas genesis

**barnabasbusa** 08:42
gloas genesis

**barnabasbusa** 09:19
Teku `focil-devnet-0` branch is ready

**barnabasbusa** 09:42
<@592004585506340885> I seem to have found a gap in the spec for ILs. https://github.com/ethereum/consensus-specs/issues/5575

**barnabasbusa** 10:22
so it looks like ethrex has 8141 code triggered with BogotaTime so its likely failing with besu right at heze fork. <@281967554572976128>


### 2026-08-31

**ivanlitteri** 04:52
Hey! I've been digging into why we were failing some of the FOCIL Hive tests on `tests-focil-devnet@v0.2.0`. Turns out none of it is client bugs, so I opened two PRs:
- https://github.com/ethereum/execution-specs/pull/3470
- https://github.com/ethereum/execution-specs/pull/3471

**jih2nn** 11:46
cc <@755913785620824175>

**spencer_tb** 12:04
Thanks we will take a look 🙂

**jih2nn** 12:54
[FOCIL breakout #41](https://github.com/ethereum/pm/issues/2208) <t:1788267060:R>! We can discuss:

- focil-devnet-0 status
- Spec changes
- Testing updates

We can discuss how focil-devnet-0 is going. Let's talk soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-09-01

**wolovim** 16:17
FOCIL 41

**jih2nn** 16:32
A local focil-devnet-0 debugging thread.

**jih2nn** 17:41
Following the discussion in the breakout on the non-zero requirements, I've merged the [CL spec PR #5576](https://github.com/ethereum/consensus-specs/pull/5576), and I've opened an [engine APIs PR #878](https://github.com/ethereum/execution-apis/pull/878) (because I don't have a permission to modify #870). Please review when you have some time.


### 2026-09-02

**jih2nn** 09:49
Summary of breakout #41: https://github.com/ethereum/pm/issues/2208#issuecomment-5507641673
Shorter summary of breakout #41: https://x.com/jih2nn/status/2095086697935712415


### 2026-09-08

**jih2nn** 14:48
[FOCIL breakout #42](https://github.com/ethereum/pm/issues/2218) <t:1789477200:R>! We can discuss:

- focil-devnet-0 status
- FOCIL <> Frames

It's getting more serious. Let's talk soon!

Meeting: https://ethereumfoundation.zoom.us/j/86906179459?pwd=HYRb1g5qo5QLa4XVmfqiKknWpiwIZU.1


### 2026-09-15

**fab_10** 12:58
I have just rebase `focil-devnet-0` branch on main, and there is now one failing Hive test, that does not seem related to FOCIL, but maybe to other glamsterdam changes. 
Nethermind is also failing the same test, so that could be a test issue.
Test is `tests/bogota/eip7805_focil/test_focil.py::test_block_with_failing_included_il_tx_is_valid[fork_Bogota-blockchain_test_engine-scenario_creation_address_collision]-besu_focil`
FYI: <@755913785620824175>

**marchhill** 13:48
nethermind frames branch (includes focil interaction) https://github.com/NethermindEth/nethermind/pull/12526

**dhanush0512** 15:58
FOCIL Breakout #42


### 2026-09-21

**ivanlitteri** 17:05
Hey! Sharing this here just for visibility https://github.com/ethereum/execution-specs/pull/3471#issuecomment-5762616049


### 2026-09-24

**m0_ox** 00:19
https://discord.com/channels/595666850260713488/753271902520213625/1552474511289622639 thanks for the ping!

**jih2nn** 18:00
https://discord.com/channels/595666850260713488/1544384523003887678/1552694263865937920 Forwarding here for visibility, I believe we're ready to launch focil-devnet-0.


### 2026-09-28

**parithosh** 12:36
Looked a bit into the images today. Could you have a look at these reported bugs? (Targeted the `specs/heze` on `consensus-specs v1.7.0-beta.2`)

 1. [Teku] Self-built bids always have inclusion_list_bits = 0x0000
   - Spec: heze/validator.md says bid.inclusion_list_bits MUST satisfy is_inclusion_list_bits_inclusive(..., only_timely=False) against the proposer's IL view. heze/builder.md says to set it from get_inclusion_list_bits(..., only_timely=False).
   - Cause: ExecutionPayloadBidSchemaHeze.createLocalSelfBuiltBid(...) hardcodes inclusionListBitsSchema.ofBits() (all zero). It is called from DefaultExecutionPayloadBidManager and never computes  bits from the InclusionListStore.
   - Impact: every Teku bid breaks the validator.md MUST and misreports the proposer's IL view. In beta.2 no block-level, state-transition or fork-choice rule reads the bits, so the blocks are still valid and imported.
   - Related, from reading the code only (not observed; no external builders on this devnet): ExecutionPayloadBidHeze.getInclusionListBits() is never called. That suggests the execution_payload_bid  gossip rule in heze/p2p-interface.md (IGNORE if bits are not inclusive, only_timely=True) isn't implemented either.

 2. [Teku] IL transactions are not deduplicated before being sent to the EL
   - Observed: a besu node paired with Lodestar and one paired with Teku checked the same 3,583 unique IL transactions over 10 minutes. besu-lodestar received 3,583 entries and besu-teku received 11,440, about 3.2x. A separate earlier window showed the same ratio (4,115 vs 12,395). The duplicates come from committee members whose ELs return overlapping lists.
   - Impact: extra engine API payload size and EL work only. The ELs tolerate duplicates, so nothing breaks functionally.

**jih2nn** 12:37
cc <@993802539856314398>

**nc1234** 12:53
Do you have anything for lodestar? I am building a new [image](https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/36424388544) which will be on beta.2

**parithosh** 13:22
ser no bugs reported is a good thing 🤣 
but i haven't started trying to break anything, first trying to get a feeling for steady state 😄


### 2026-09-29

**jih2nn** 12:11
These should not cause any split or consensus failure. Are these the only blocker for launching devnet-0?

**parithosh** 12:12
yeah no real blockers! was just tossing findings as i came by them

**jih2nn** 12:13
Awesome! Can we have a timeline for the launch?

**jih2nn** 12:16
By the way, please don't forget to add Reth to devnet-0! I've updated the spec sheet.

**qu0b** 12:17
we've already setup a repo <https://github.com/ethpandaops/focil-devnets> tbd 🙂

**ivanlitteri** 13:36
Just pushed the fixes to the current 3 eels/consume-engine tests we are failing, should be green in next run

**jih2nn** 14:10
<@348512261955911691> What's going on here? Why are you being warned?

**marchhill** 14:11
I don't know I'm trying to send a message and the bot is deleting it 😅

**marchhill** 14:11
hey <@725415098331430932> <@845691100072509460> <@281967554572976128> <@276430601085517835> I've started working on some draft PRs for Frames <> FOCIL specs. It seems like there might be some overlap there with what ethrex is working on so would be great to align

**marchhill** 14:11
7805 https://github.com/ethereum/EIPs/pull/12394
8369 https://github.com/ethereum/EIPs/pull/12396
https://github.com/ethereum/execution-apis/pull/911
https://github.com/ethereum/consensus-specs/pull/5698
https://github.com/NethermindEth/nethermind/pull/13590

**jih2nn** 14:14
It's great to see ethrex and Nethermind pusing for FOCIL and Frames. Are these efforts being coordinated and do we expect to merge them somehow? <@348512261955911691> <@281967554572976128>

**marchhill** 14:21
not coordinated so far, so that's what I'm hoping to do. happy to merge or go with a different approach depending on what ethrex have worked on

**jih2nn** 14:32
[attachment: focil_devnet_0.png]

**wolovim** 15:37
https://forkcast.org/calls/focil/043/?summary=notes

**ivanlitteri** 17:25
Hey! Yes I was finishing drafting a spec for FOCIL x Frames. Let's see how we can merge our work so those efforts weren't in vain.  I’ll share it tomorrow


### 2026-09-30

**ivanlitteri** 22:21
I've been reviewing the proposals and they agree on some points but there are some tradeoffs to consider on the rest. Instead of opening another PR, I'll be providing feedback and suggestions directly in Marc's


### 2026-10-01

**parithosh** 11:15
devnet is up 😄
https://dora.focil-devnet-0.ethpandaops.io/

still a few epochs to go for focil to go live

**jih2nn** 11:23
Thanks a lot! <@199561711278227457> <@577788234810130432>

**parithosh** 11:46
You can see FOCIL lists shown here 😄
https://dora.focil-devnet-0.ethpandaops.io/slot/174#inclusionLists

**jih2nn** 12:01
Awesome, it would be nice Dora shows why missing IL transactions are omitted, e.g. bad nonce.

**parithosh** 12:24
how's this info exposed?

**parithosh** 12:24
dora can show whatever is on the api easily, otherwise it might need different piping

**parithosh** 12:25
and if we're doing different piping i think different visuals also make sense. right now its a really verbose list of txs and i kinda don't know wtf is going on at first glance

**jih2nn** 12:30
Actually that's the tricky part. I'm not sure if that info is retrievable via APIs. I haven't dug into it further.

**jih2nn** 12:30
I built that IL tab but don't really think it gives us a meaningful signal tbh. Ideally, we'd want to see what were available, what were picked up for ILs, what were omitted for which reason, etc. It's a future work 😁

**parithosh** 13:14
i see a few orphaned payloads, will you look into it jihoon?

**parithosh** 13:14
[attachment: image.png]

**parithosh** 13:14
let me know if you need access to anything. in general the `panda` should be able to do everything you want

**parithosh** 16:51
https://panda-uploads-production.devops-539.workers.dev/panda/uploads/d9077b/focil-devnet-0-orphans.html

**mehdi.aouadi** 20:47
These have been fixed in the latest docker I published today

**mehdi.aouadi** 20:47
Will have a deeper look. There's a chance that these could be fixed by the latest changes I pushed


### 2026-10-02

**jih2nn** 10:24
Just curious, what was the fix/change?

**mehdi.aouadi** 10:25
I fixed these issues: https://discord.com/channels/595666850260713488/1210529202458071050/1554109530235863123 and it looks like it got better. I'm having a deeper look into the orphaned block separately

**barnabasbusa** 14:07
<@586161934425128960> should checkpoint syncing work for lodestar?

**barnabasbusa** 14:07
range sync doesn't seem to be working

**nflaig** 14:08
what do you mean by it doens't seem working, it should, unless it's a focil related bug

**nflaig** 14:08
yes

**barnabasbusa** 14:09
```14:01:36 Oct-02 14:01:36.000[]                 info: Syncing - ? left - 0.00 slots/s - slot: 8051 - head: (slot -83) 0xc4b3…a665 - exec-block: syncing(0 0x6475…) - finalized: 0xdf02…0fa0:247 - peers: 11
14:01:24 Oct-02 14:01:24.000[]                 info: Syncing - ? left - 0.00 slots/s - slot: 8050 - head: (slot -82) 0xc4b3…a665 - exec-block: syncing(0 0x6475…) - finalized: 0xdf02…0fa0:247 - peers: 11
14:01:12 Oct-02 14:01:12.000[]                 info: Syncing - ? left - 0.00 slots/s - slot: 8049 - head: (slot -81) 0xc4b3…a665 - exec-block: syncing(0 0x6475…) - finalized: 0xdf02…0fa0:247 - peers: 11
14:01:00 Oct-02 14:01:00.001[]                 info: Syncing - ? left - 0.00 slots/s - slot: 8048 - head: (slot -80) 0xc4b3…a665 - exec-block: syncing(0 0x6475…) - finalized: 0xdf02…0fa0:247 - peers: 11
14:00:48 Oct-02 14:00:48.000[]                 info: Syncing - ? left - 0.00 slots/s - slot: 8047 - head: (slot -79) 0xc4b3…a665 - exec-block: syncing(0 0x6475…) - finalized: 0xdf02…0fa0:247 - peers: 11```

**barnabasbusa** 14:09
stuck here

**nflaig** 14:09
the el seems stuck, says block number 0


### 2026-10-04

**pk910** 16:45
I've reworked it a bit 🙂
https://dora.focil-devnet-0.ethpandaops.io/slot/23255#inclusionLists
the followup payload was orphaned,  that unsatisfied IL list entry was likely the reason

**jih2nn** 17:46
This is awesome, great work!

**jih2nn** 17:47
It seems Teku's ILs are always late cc <@993802539856314398>


### 2026-10-05

**barnabasbusa** 08:55
the el seems stuck, says block number 0

**mehdi.aouadi** 12:30
I see the orphaned blocks issue is fixed with my latest PR. I'll have a look at the ILs publishing timing

**barnabasbusa** 13:33
I see that I managed to break the network completely by trying to roll out the image push

**barnabasbusa** 13:34
[attachment: Screenshot_2026-10-05_at_15.34.15.png]

**mehdi.aouadi** 13:47
what does that mean? I see Teku is still running the same version

**barnabasbusa** 13:48
I updated the lodestar image + enable quic port  and updated teku to publish quic port

**barnabasbusa** 14:02
I think its dead for good. We have different nodes storing different columns on different forks, unable to serve missing ones as we only have a single supernode on the network that has been off for 3 days

**barnabasbusa** 14:04
In the relaunch we gonna add more validators, and hopefully more CLs

**pellekrab** 16:19
Could I get +1 to cherry pick the updated reth `RethExceptionMapper`?

http://github.com/ethereum/execution-specs/pull/3706

**0xunclebill** 16:39
Lighthouse has a devnet 0 branch ready: https://github.com/sigp/lighthouse/tree/focil-devnet-0

Big shout out to <@806118800956457020> and <@545974882547269641> for all of their hard work!!

the image is being built rn, it should be ready in like 20-30 min. weve tested against teku and lodestar locally and things seem good so far

**barnabasbusa** 16:40
we gonna relaunch tomorrow


### 2026-10-06

**barnabasbusa** 06:46
So Sam really hates when we recycle devnet names so could clients please rename your branches from focil-devnet-0 to focil-devnet-1?

**fab_10** 06:50
Besu done

**barnabasbusa** 07:51
https://discord.com/channels/595666850260713488/745077610685661265/1556855327495036949 can we do this for the relaunch ?

**nflaig** 09:22
done

**nflaig** 09:24
ideally yes but also this can't be trigger, lodestar has all beta.3 changes implemented. I wouldn't worry about it, I mean we fork sepolia without all clients having this so should be fine for a devnet

**barnabasbusa** 12:17
https://dora.focil-devnet-1.ethpandaops.io

**barnabasbusa** 12:20
Please ping me when your client team has done this, and we will roll out the new images, now we have a mix of some clients that have updated the branch names and some that haven't.

**ivanlitteri** 12:29
Will be able to do un a few hours

**barnabasbusa** 13:03
started spamming

**barnabasbusa** 13:03
Hegota fork in 15 mins

**barnabasbusa** 13:19
we have forked

**barnabasbusa** 13:19
looks like even with having a builder available and bidding constantly slot 0 on fork epoch is always locally built

**nflaig** 13:20
client or builder issue?

**barnabasbusa** 13:20
probably buildoor

**nflaig** 13:20
like when do client receive the bid? lodestar should call buildoor api

**barnabasbusa** 13:20
buildoor hasn't really been upgraded for heze I think

**nflaig** 13:20
yeah time to swap it out for `lodestar builder` 😄

**barnabasbusa** 13:20
but we looking pretty good

**ivanlitteri** 14:55
Just pushed `focil-devnet-1` (mirror of `focil-devnet-0`)

**barnabasbusa** 15:08
We should take a look at scoping out focil-devnet-2 and aim to launch sometime next week. 

I'd propose to have 8015 + 8365 and 8198 all in focil-devnet-2. After focil devnet 2 we would be merging with frames devnet 1. We aim to have hegota devnet 0 by end of the month.

**barnabasbusa** 15:22
Just pushed `focil-devnet-1` (mirror


### 2026-10-07

**barnabasbusa** 13:21
I have just tested focil enforcement on focil-devnet-1, and it looks like its working.

**barnabasbusa** 13:22
[attachment: Screenshot_2026-10-07_at_15.21.58.png]

**barnabasbusa** 13:22
used buildoor to basically exclude an IL from its payload

**barnabasbusa** 13:23
hm looks like I'm seeing a ton of orphaned blocks actually post this

**barnabasbusa** 13:23
seems like lh is having issues mostly

**barnabasbusa** 14:36
yeah the chain looks def cooked 😄

**barnabasbusa** 14:36
[attachment: Screenshot_2026-10-07_at_16.36.47.png]

**barnabasbusa** 14:47
<@358120958726373381> 
Yes, it's a Lighthouse bug, and its own code says so. At the deployed commit, should_extend_payload in consensus/proto_array/src/proto_array.rs still has this unimplemented:

// TODO(heze): also require the payload to satisfy the inclusion lists, as per the spec's
// `is_payload_inclusion_list_satisfied`

**barnabasbusa** 14:48
Ser do you want me to file an issue or you ok to fix it?

**0xunclebill** 15:33
yeah were not ready for il enforcement, i thought we were just testing the happy path

**0xunclebill** 15:38
ill try smashing it out today

**barnabasbusa** 15:40
https://discord.com/channels/595666850260713488/1557047083939143701/1557335962554470411 you guys need to decide what you wanna test 😂


## Thread: @jtraglia I seem to have found a gap


### 2026-08-28

**barnabasbusa** 09:46
https://github.com/ethereum/consensus-specs/pull/5576
https://github.com/ethereum/execution-apis/pull/870

**barnabasbusa** 10:18
<@993802539856314398> can you pls take a look too?

**barnabasbusa** 10:19
<@1035747431461167125> <@586161934425128960>

**barnabasbusa** 10:19
curious if its a real issue, or if I missed smth?

**barnabasbusa** 10:29
assuming that 5576 goes in: 
https://github.com/ChainSafe/lodestar/pull/9936
https://github.com/Consensys/teku/pull/11192

**jtraglia** 13:11
Hey <@412614104222531604> yes this appears to be an oversight. And I was thinking the same thing as <@845691100072509460>, we should just set `MAX_SIGNED_INCLUSION_LIST_SIZE` to a more reasonable value.

**barnabasbusa** 13:15
41112 byte

**jtraglia** 13:15
Just a random number? Haha. That feels too large...

**barnabasbusa** 13:15
its worst case

**barnabasbusa** 13:16
assuming you could handcraft 1 byte txs

**barnabasbusa** 13:16
max size = 152 + 4·B + B = 152 + 5·B = 41,112 bytes

**jtraglia** 13:16
Yep, I see now. That sort of makes sense to me 😅

**jtraglia** 13:16
`5 * 8192 + 52 + 100`

**barnabasbusa** 13:17
or we do 2**16 ?

**barnabasbusa** 13:17
to make it nicer

**barnabasbusa** 13:17
but I think derived max is actually better here

**barnabasbusa** 13:17
in case we end up changing the 8192 down the line

**jtraglia** 13:17
Yeah I want a derived maximum.

**jtraglia** 13:17
Are 1-byte tx's a thing?

**jtraglia** 13:17
I don't know.

**barnabasbusa** 13:18
I'm sure toni will come up with one

**barnabasbusa** 13:18
lol

**barnabasbusa** 13:18
I dont think 1 byte is possible

**jtraglia** 13:18
<@1126229231572094976> what is the minimum tx size?

**barnabasbusa** 13:18
also tx size could change in a future fork

**barnabasbusa** 13:19
so using 1 byte is probably the safest possible thing to do here

**barnabasbusa** 13:19
unless we can prove somehow that a future tx will never get below xyz bytes

**jtraglia** 13:21
Currently, I believe the smallest possible tx size is 12.
```
nonce      1 byte
gasPrice   1
gasLimit   3
to         1   (empty)
value      1
data       1
v          1
r          1
s          1
RLP list   1
----------------
total     12 bytes
```

**jtraglia** 13:21
But yeah, not sure what the future will hold.

**barnabasbusa** 13:22
is there a reason not to pick 1?

**jtraglia** 13:22
And even that is theoretical.

**barnabasbusa** 13:23
like why is it a bit deal if the value we use is 41kb?

**jtraglia** 13:23
It might allow someone to spam bogus ILs for a while & DoS.

**jtraglia** 13:23
We'd have to check if they'd be ignored or rejected.

**jtraglia** 13:23
If you could spam 41kb and just be ignored, that would be bad.

**barnabasbusa** 13:24
wouldn't this be spammed by the 16 committee members only per slot? And each capped at 2 messags?

**jtraglia** 13:25
If the size check is before the membership check, it could be ignored first.

**jtraglia** 13:26
And anyone peer could send that to you.

**jtraglia** 13:26
We just need to take a minute to investigate.

**barnabasbusa** 13:27
Going from 8 KiB to 40 KiB moves the IL topic from "negligible" to "negligible" - claude's take is that its not a big deal lol

**barnabasbusa** 13:27
😂

**barnabasbusa** 13:28
but yeah just think about it a bit

**barnabasbusa** 13:28
when we have single blob txs taking significantly more bandwidth, potentially for a lot cheaper, I think ILs will be fine even with 40 kb

**barnabasbusa** 13:52
adjusted the pr, we can bikeshed the actual num we wanna be using

**jtraglia** 14:13
I think using 41112 is fine. Not much of a DoS risk.

**barnabasbusa** 20:40
maybe worth bringing up on monday.

**barnabasbusa** 20:40
I probably won’t be able to come anymore

**barnabasbusa** 20:40
But opened a pr for teku and lodestar too to adjust with 41k

**jtraglia** 20:40
Yep no worries, Jihoon and I will handle it. Thank you!

**jtraglia** 20:41
Eh they could have handled that 😅

**barnabasbusa** 20:41
Claude was happy to help 🤣

**jtraglia** 20:41
Anyway, enjoy the time off & congrats!

**barnabasbusa** 21:05
thank you


## Thread: A local focil-devnet-0 debugging thread.


### 2026-09-01

**jih2nn** 16:33
It seems a local devnet with Teku, ethrex and Besu is stable.
[attachment: image.png]

**jih2nn** 16:33
According to the log, Lodestar needs to raise `MAX_SIGNED_INCLUSION_LIST_SIZE` cc <@1035747431461167125> <@586161934425128960>

**jih2nn** 16:34
Nethermind complains this error for some reason cc <@348512261955911691> 

```
[el-3-nethermind-teku] 01 Sep 16:11:02 | Error response handling JsonRpc Id:247 Method:engine_getInclusionListV1 | Code: -32602 Message: Invalid params
```

**jih2nn** 16:34
Let me know once Lighthouse is ready! <@806118800956457020>

**jih2nn** 16:35
This is the Kurtosis config that I was using
```
participants_matrix:
  el:
    - el_type: ethrex
      el_image: ethpandaops/ethrex:focil-devnet-0
    - el_type: besu
      el_image: ethpandaops/besu:focil-devnet-0
    # - el_type: nethermind
    #   el_image: ethpandaops/nethermind:focil-devnet-0
  cl:
    # - cl_type: lodestar
    #   cl_image: ethpandaops/lodestar:focil-devnet-0
    - cl_type: teku
      cl_image: ethpandaops/teku:focil-devnet-0
network_params:
  preset: minimal
  gloas_fork_epoch: 0
  heze_fork_epoch: 1
additional_services:
  - dora
  - spamoor
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5
```

**cristian_1337** 16:43
cc <@358120958726373381> <@545974882547269641>


### 2026-09-03

**nc1234** 04:56
raised

**jih2nn** 16:26
I'm not sure why but Lodestar is being orphaned, even in epoch 0. I suspect this is not FOCIL issue. Perhaps you'd want to bring some Gloas changes?

This is the [config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.interop.yaml) I'm using by the way.


### 2026-09-14

**nc1234** 07:27
No, so I think in this case Teku and Lodestar are not talking to each other and just build on their own chain. Dora just reads from Teku.
I think this has nothing to do with glamsterdam nor focil. I think when Teku is proposing, it publishes the block + data columns and bundles them into a RPC frame, which exceeds our maximum frame size (4MiB) so lodestar drops teku as a peer. Gonna spend more time into this.

**jih2nn** 19:43
cc <@993802539856314398>


### 2026-09-15

**mehdi.aouadi** 17:48
Sorry couldn't make it to the call today. I just watched the recording. So am I right to say that there's nothing to do on Teku side? IMU Lodestar was below the spec bound limit and the open PR will fix that


### 2026-09-16

**jih2nn** 11:14
No worries! Yes, that's my understanding, too.


### 2026-09-17

**nc1234** 11:24
Fixed in the latest image

**jih2nn** 14:46
Not sure why but it goes bad with blob spamming on (as in the screenshot). Without blobs, it works (not super stable but finalizing). Any ideas? <@1035747431461167125> <@993802539856314398>
[attachment: Screenshot_2026-09-17_at_11.33.30_PM.png]

**mehdi.aouadi** 14:47
You're still using the same config https://discord.com/channels/595666850260713488/1544384523003887678/1544385298279043133 ?

**jih2nn** 14:49
I'm using a config [here](https://discord.com/channels/595666850260713488/1544384523003887678/1545107753419149483) with L33-L35 commented on and off for blob spamming.


### 2026-09-22

**mehdi.aouadi** 13:58
FYI I rebased our `focil-devnet-0` on top of beta.0 and run the same config (L33->L35 uncommented) and it works fine (if also finalizes). I didn't test before rebasing so idk if the rebase fixed something 😅  I published a new docker image if you want to give it a try on your side
[attachment: Screenshot_2026-09-22_at_15.48.16.png]


### 2026-09-23

**jih2nn** 11:50
Not sure why, but it wasn't happy on my machine. I haven't checked the first log it complained though. I'll look into this later but just sharing this early.
[attachment: Screenshot_2026-09-23_at_8.47.15_PM.png]

**mehdi.aouadi** 15:43
Maybe check the docker allocated resources (I give it 16 cpu and 32 GB of memory to work correctly). I had issues in the past because it was set to lower values


### 2026-09-24

**jih2nn** 12:30
Thanks, allocating more resources worked! However, running with L33-L35 uncommented works with Lodestar but not with Teku (even in a Teku-only setting). Not sure if this is machine issue because I've used max resources. Could you try running with L33-L35 included?

**mehdi.aouadi** 14:03
Actually both run fine on my side, the screenshot I shared was with L33-L35 uncommented and I also tried again

**jih2nn** 14:04
Awesome, thanks for confirming!

**jih2nn** 14:07
Can we launch focil-devnet-0? We have 2 CLs and 3 CLs ready and [this config](https://github.com/jihoonsong/local-devnet-focil/blob/main/kurtosis/kurtosis.config.registry.interop.yaml) worked well. cc <@577788234810130432> <@199561711278227457>

**jih2nn** 14:52
I've also updated the [spec sheet for focil-devnet-0](https://notes.ethereum.org/@ethpandaops/focil-devnet-0). Didn't touch the config section though, but I'd want to have some blob transactions spammed to see it doesn't break anything.

**jih2nn** 15:34
https://discord.com/channels/595666850260713488/1544384523003887678/1552694263865937920 Forwarding here for visibility, I believe we're ready to launch focil-devnet-0 with 2 CLs and 3 ELs.

**qu0b** 19:51
i won't get around to it this week, but will look into it for next


## Thread: FOCIL 28


### 2026-02-10

**wolovim** 16:11
https://forkcast.org/calls/focil/028


## Thread: FOCIL 29


### 2026-02-24

**wolovim** 23:28
https://forkcast.org/calls/focil/029/


## Thread: FOCIL 30


### 2026-03-11

**wolovim** 16:46
https://forkcast.org/calls/focil/030


## Thread: FOCIL 38


### 2026-07-21

**wolovim** 16:10
https://forkcast.org/calls/focil/038

**jih2nn** 16:59
Regarding the [requirement](https://github.com/ethereum/execution-apis/blob/main/src/engine/paris.md?plain=1#L135) in Paris we discussed, the reason we have it is to provide this property: whenever CL requests a payload, EL always respond, even with an empty one. cc <@741651225576996935> 

Thanks for sharing knowledge <@425572898787426305>

**jih2nn** 17:06
As to the suggestion to considering changing it to return a payload with all valid IL transactions instead of an empty payload, it's technically feasible, but the complexity is probably not going to worth it IMHO.

**fab_10** 17:27
Besu now builds the block composed only of the valid IL transactions in place of the block with no txs, that should acceptable even if the spec does not change.

**m.kalinin** 18:35
we may change the spec, but it says SHOULD, it's recommended but not obligatory


## Thread: FOCIL 39


### 2026-08-04

**wolovim** 19:44
https://forkcast.org/calls/focil/039


## Thread: FOCIL 40


### 2026-08-18

**wolovim** 15:21
https://forkcast.org/calls/focil/040


## Thread: FOCIL 41


### 2026-09-01

**wolovim** 16:17
https://forkcast.org/calls/focil/041/


## Thread: FOCIL Breakout #42


### 2026-09-15

**dhanush0512** 15:59
Full summary, assets, decisions, and recording:
https://eipsinsight.com/calls/focil/042

**wolovim** 15:59
https://forkcast.org/calls/focil/042/


## Thread: FOCIL Devnet-0 EELS Release Updates


### 2026-08-21

**marioevz** 04:35
I did not finish this today, I'm trying to generate (finally) the genesis files for geth/nethermind/besu directly from EELS without having to use hive, I'll finish tomorrow and release again. Sorry for the delay!

**marioevz** 04:36
FOCIL Devnet-0 EELS Release Updates

**marioevz** 22:10
<@741651225576996935> Spencer did a fix to hive to include bogota: https://github.com/ethereum/hive/pull/1601/changes, does that fix your issuie?
I've made a separate fix to allow EELS to generate genesis files for engine-x but that might have been a different problem I think


### 2026-08-24

**fab_10** 09:55
Much better, running fixtures now works
[attachment: image.png]


## Thread: I added a warning log for that


### 2026-06-16

**0xunclebill** 14:57
claude thinks it might be a racy fcu call 


🤖 🤖 
Where Lodestar calls it — and the problem

It's issued from two unsynchronized paths:

1. After a payload envelope is revealed — importExecutionPayload.js:192-199 (step 7):
```
const head = this.forkChoice
if (!this.opts.disableImportExecutionFcU && blockRootHex === head.blockRoot) {
    ...
    this.executionEngine.notifyForkchoiceUpdate(fork, blockHashHex, safe, finalized)
        .catch((e) => { ... OT awaited
}
```

This is the call that should anchor Besu's txpool to the freshly-revealed parent payload. But it's (a) guarded by blockRootHex === head.blockRoot (skipped if that payload isn't the fork-choice head at import time — common in ePBS since payloads arrive late), and (b) fire-and-forget — not awaited, not ordered against anything.

2. At build time — produceBlockBody.js:508:
```
payloadId = await chain.execpdate(fork,toRootHex(parentBlockHash), safe, finalized, attributes);
```
This sets head=parentBlockHash and starts the build, then getPayload follows ~1s later.

Because these two FCUs aren't serialized, Besu's txpool head races. That's exactly what the EL showed: at build the txpool was anchored to 0x9546… (block #103, a sibling) while the build parent was 0x43a8… (#102) → inconsistent block header → the IL txs aren't executable against the wrong base state → Besu drops them → INCLUSION_LIST_UNSATISFIED. The constant prepType=Reorged in Lodestar's logs is the same symptom — its fcU head params keep changing under it.


### 2026-06-24

**nc1234** 05:55
Wait why am I getting opposite result lmao. Lodestar's payloads are always fine, LH's payloads get orphaned some times

**nc1234** 05:55
[attachment: image.png]

**nc1234** 05:59
<@358120958726373381> what config did you run?

**nc1234** 06:06
Okay my claude is blaming lodestar for mistakenly re-orgs out LH's good payload, let me investigate more

**0xunclebill** 06:22
lol thats funny. i was running this 

```
participants_matrix:
  el:
    - el_type: besu
      el_image: ethpandaops/besu:focil
  cl:
    - cl_type: lighthouse
      cl_image: eserilev/lighthouse:focil
    - cl_type: lodestar
      cl_image: ethpandaops/lodestar:focil
  count: 1

network_params:
  preset: minimal
  gloas_fork_epoch: 1
  heze_fork_epoch: 2

additional_services:
  - dora
  - tx_fuzz
  - spamoor

port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500

spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 1
    - scenario: uniswap-swaps
      config:
        throughput: 1
    - scenario: blob-combined
      config:
        throughput: 0

global_log_level: debug
```

**nflaig** 07:03
these are 3 lighthouse proposers in a row though, so seems like lighthouse reorging itself, and 96 the lodestar block build on top of it, maybe easier to test if we don't have exactly 50/50 split of attesters

**nflaig** 07:04
need to analyse attestations too to figure it out probably


### 2026-06-25

**nc1234** 02:12
I think this is a resource issue. After I raise docker VM (or docker desktop for mac) from 12gb ram to 16gb, I can no longer reproduce the issue. This is the config I use, see if you can reproduce
```
participants_matrix:
  el:
    - el_type: besu
      el_image: ethpandaops/besu:focil
  cl:
    - cl_type: lighthouse
      cl_image: ethpandaops/lighthouse:focil
    - cl_type: lodestar
      cl_image: ethpandaops/lodestar:focil   
network_params:
  gloas_fork_epoch: 1
  heze_fork_epoch: 2
  preset: minimal
additional_services:
  - dora
  - spamoor
  - tx_fuzz
dora_params:
  image: ensi321/dora:focil-heze   # published: dora master + v0.1.3 go-eth2-client w/ heze envelope fix; schema matches :focil client images
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 65500
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
    - scenario: blob-combined
      config:
        throughput: 5

global_log_level: debug
```

**nc1234** 02:12
`ensi321/dora:focil-heze` is a special dora that is glam devnet-5 based + heze envelope fix

**nc1234** 02:13
My theory is LH proposing block 3 slots in a row consumes more memory than usual and causes some hiccups. (Kill some claude sessions too as I had like 12 sessions opened at the same time lmao)


## Thread: Teku `focil-devnet-0` branch is ready


### 2026-08-28

**barnabasbusa** 09:19
<@586161934425128960> https://github.com/ChainSafe/lodestar/pull/9935

**barnabasbusa** 09:19
<@741651225576996935> https://github.com/besu-eth/besu/pull/11184

**nflaig** 09:26
Not at home I can blind merge it from my phone

**nflaig** 09:27
Merged it thanks <@412614104222531604>

**barnabasbusa** 09:34
blind merge? LOL

**nflaig** 09:35
I didn't check the diff, its a throwaway branch anyways

**nflaig** 09:36
Maybe <@1035747431461167125> finds time today to look at this

**fab_10** 10:34
Thanks, but I just did the same fix 😅

**nc1234** 15:53
is the problem still resolved? <@993802539856314398>

**mehdi.aouadi** 16:36
Yep everything works fine now apart from that p2p size issue that’s being discussed


## Thread: You might freeze your IL view after


### 2026-04-17

**fab_10** 09:48
Creating a thread so we can deep dive in this, since I need some more clarification.

if I understand correctly, the CL can send an initial FcU+IL and then update it with FcU+IL(2) for the same payload creation. 
In this case what happens in the EL, is implementation dependent, for example in Besu, at the moment, the previous block creation is cancelled, and a new one starts, also because the new FcU+IL(2) will generate a different payloadIdentifier.

**fab_10** 09:52
Besu block creation is an iterative process, it continues to try to build new blocks for the same FcU, until the getPayload is called, that's because fresh arrived txs can be included.

To respond to your question about the timing, for Besu the process will take the time to create a block with only the IL txs as first attempt


### 2026-04-20

**jih2nn** 15:54
Let me break down my question; The CL will call FcU with ILs at 8s (or 9s) into the slot. Then the EL has 3s-4s to build a payload. Is this going to be enough time to prepare a payload? It seems all EL clients but Erigon rebuild payloads from scratch during each iteration. I'd love to know if this 3s-4s window is enough for the EL to produce a payload with IL transactions.

**jih2nn** 15:55
Regarding new `payloadId`, I think it's up to the EL client? I might be wrong, but you could omit ILs from the payload identifier calculation as it can change over time, if it makes sense.


### 2026-04-21

**fab_10** 07:32
There should not be a big difference in the time needed to build a block with or w/o ILs, since already today 3-4s should be enough for a EL to build a block that consumes all the block gas limit.
So in the worst case, normal txs consume all the gas, then ILs are quickly tried and skipped since there is not space for them. The check that the block remaining gas is less that each IL tx gas limit should be negligible

**fab_10** 07:34
As a rule of thumb the payload identifier should be different if the attributes of the FcU change, including the ILs, but yes this is EL dependent


## Thread: as some of you know, yesterday steel


### 2026-06-19

**marchhill** 13:40
<@845691100072509460> <@510888004366368794> I had to make a could of changes to get EEST tests to run: https://github.com/ethereum/execution-specs/pull/3028

**felix314159_** 14:30
thanks, i added two comments and after that has been addressed we can merge it. i still dont understand why besu and ethrex are not complaining about the `newPayloadVersion` and `forkchoiceUpdatedVersion` being one too low, they pass all tests when you run the tests against them as described [here](https://github.com/ethereum/execution-specs/issues/3007)

**marchhill** 15:21
should be all addressed now. huh that's weird, I guess some difference in how tests are consumed


### 2026-06-22

**felix314159_** 11:24
ty. it is fixed now and new release was created: https://github.com/ethereum/execution-specs/releases/tag/tests-focil%40v0.1.0

note that `ethereum/hive` does not have your mapper update which would lead to failing tests, so i updated our [instructions](https://github.com/ethereum/execution-specs/issues/3007) to make use of my hive fork


## Thread: focil interop on top of glam-devnet-6


### 2026-06-04

**nflaig** 11:36
do you have logs

**nflaig** 11:36
mostly from lodestar side

**nflaig** 11:36
I haven't actually ran this yet, was waiting for confirmation from ELs

**bharath.vedartham** 11:40
i dont see a lot of funny logs from lodestar, these are the CL logs
[attachment: message.txt]

**bharath.vedartham** 11:40
```
Jun-04 11:39:01.196[chain]            info: Publishing execution payload envelope slot=23, blockRoot=0x499a5752c7ca0b5fbeca51804512ae2fce3b5ca1449dcec2bd0abeb4abb53c78, blockHash=0x86a2649ea7c357eb1a748af1adc5361a4d2fb1b7a4b536794f072621e57ba17d, builderIndex=Infinity, isSelfBuild=true, dataColumns=128
```
the envelope seems to be published

**bharath.vedartham** 11:41
according to the logs, but all the payloads are marked as missing in dora

**nflaig** 11:41
also according to the logs, the execution payload are canonical and advancing

**bharath.vedartham** 11:42
```
Jun-04 11:38:49.166[rest]             warn: Route GET:/eth/v1/beacon/execution_payload_envelope/0x3a10e67c5e9bb7b3f9cc9772e1667851b9d7ca0299a932200b11f4ecd9fe00f8 not found
```
i think this is dora trying to get the envelopes from the beacon node

**nflaig** 11:42
<@412614104222531604> what dora image can we use?

**nflaig** 11:42
ahhhhhh

**nflaig** 11:42
yes

**bharath.vedartham** 11:42
but the beacon node returns empty?

**nflaig** 11:42
use master, not `bbusa/dora`

**nflaig** 11:42
that image is outdated

**barnabasbusa** 11:42
right we merged in everything to master

**barnabasbusa** 11:42
even latest should be fine I think?

**bharath.vedartham** 11:42
```
bbusa/dora:focil
```
i m using this

**nflaig** 11:42
it should but you know that better

**nflaig** 11:43
logs look fine, and that dora issue is expected

**barnabasbusa** 11:43
was there another spec change

**barnabasbusa** 11:43
ethpandaops/dora:latest should be alpha 10 ready

**nflaig** 11:44
if it works for glam devnet 5 it should work for focil

**nflaig** 11:44
`bbusa/dora:focil` only patched broken gloas types iirc

**nflaig** 11:44
nothgin specific to focil

**barnabasbusa** 11:44
yeah

**barnabasbusa** 11:45
that was just a last minute hot fix in svalbard

**barnabasbusa** 11:45
which has been since merged into master and into our release pipeline

**nflaig** 11:45
ok let's launch hegota-devnet-0 then, we ready

**barnabasbusa** 11:45
so feel free to just remove the dora_params override

**barnabasbusa** 11:45
chill bro

**barnabasbusa** 11:45
have at least 1w stable glam devnets first

**bharath.vedartham** 11:48
working good with the latest dora image!
[attachment: Screenshot_2026-06-04_at_17.18.03.png]


## Thread: gloas genesis


### 2026-08-28

**barnabasbusa** 08:42
https://github.com/Consensys/teku/pull/11190

**barnabasbusa** 08:42
<@993802539856314398> my claude thinks he's got it fixed 😂

**barnabasbusa** 08:42
but its a pretty big change so probably either need a fix from you, or proper review.

**barnabasbusa** 08:43
also its not super urgent, we just in general like to start from the next fork with the genesis, when we start testing the new new thing

**mehdi.aouadi** 09:35
I'm checking your PR

**barnabasbusa** 10:24
btw this is going into master

**barnabasbusa** 10:25
so could I get a rebase when its merged please?

**mehdi.aouadi** 11:37
done, new docker in progress: https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/33167818034

**barnabasbusa** 12:48
<@993802539856314398> might have fucked something else up

**barnabasbusa** 12:48
https://github.com/Consensys/teku/pull/11196

**barnabasbusa** 12:48
It only triggers when Gloas activates at exactly epoch 1 with a pre-Gloas genesis

**barnabasbusa** 12:49
<@425907307621122049>

**mehdi.aouadi** 13:02
Merged it, I'll update focil-devnet-0

**barnabasbusa** 13:08
thanks


## Thread: interop on top of glam-devnet-5 specs


### 2026-06-04

**nflaig** 13:00
interop on top of glam-devnet-5 specs


## Thread: so it looks like ethrex has 8141 code


### 2026-08-28

**barnabasbusa** 10:22
https://github.com/lambdaclass/ethrex/pull/7232 this might fix it

**barnabasbusa** 10:24
But I think it would be better if 8141 code would be completely yanked out of this branch tbh

**barnabasbusa** 10:24
or some way disabled

**barnabasbusa** 10:24
I'm not sure what's the best approach here

**ivanlitteri** 10:29
Yes, I messed it up. I'm rolling back 'til before this happened and start over with 0.2.0 spec tests

**barnabasbusa** 10:29
Ok ser

**ivanlitteri** 14:09
I agree with this, and will go in that way

**ivanlitteri** 15:08
Done

