# #8411-fast-payloads

Eth R&D Discord, category: EIP-development. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-01

**.just_kk** 16:46
<@&595681771690000403> hello! Responding to the commend in ACDC zoom chat.

We discussed this EIP a lot on the p2p breakouts and similar ideas were discussed for years.  We can justify any design decisions if you think this EIP is still not mature enough.

Glamsterdam increases the gas limit and Hegota potentially decreases slot time. Also we need to make room for additional traffic that PQ will bring + similar machinery will be used for proofs propagation.

The scope is minimal and does not require any networking stack changes. Most of the EIP is just chunking the message + introducing one field in the bid.

Happy to reiterate on any detail if you had any particular concerns. Or if you need some additional data to be convinced of necessity of the EIP let us know

**matthewkeil** 17:36
ill be honest, im not a big fan of the feature. it feels like a premature optimization.

i also dont really agree that its a minimal change. there is no "partial" gossip anything that is "minimal".  the switch from blobs to columns was a massive lift.  and from columns to cell-DAS was as well

i think when we see mainnet data on how payloads actually propagate i will be easier to convince though

**.just_kk** 18:02
Some gossip data
https://investigations.ethpandaops.io/2026-05/block-size-vs-propagation/

So around ~800-900ms for ~200KB blocks. In the past there were blocks of size ~1MB.
Glamsterdam increases the limits and adds the BALs so payloads will get larger. We could easily expect 300-500KB blocks. 
With EIP-7870 nodes (which is the worst case assumption) in our simulations it takes ~4 seconds to reach 95% of nodes.

The main change is splitting the serialized envelope into 64 chunks and just sending them into the topic. It is nowhere near to the PeerDAS complexity

**.just_kk** 18:03
We're so much inefficient today by downloading the full payload before we forward it further. We're getting 3-4x latency decrease if we send individual chunks and can start forwarding them before we received the full message

**potuz** 18:19
Blocks are going to be in the average case under contention 2MB

**potuz** 18:19
at 200MGas

**potuz** 18:20
that's 10 times the the size of blocks that are taking almost a second to propagate today

**vladimir_ea** 18:35
From a builder perspective faster block propagation is critical (especially given the somewhat squeezed timeframe for execution payload dispersal in Gloas..).

Without a change like this and with increased gas and BALs as noted, there is going to be increased risk of empty slots.

**wemeetagain** 18:47
I thought the 200M limit was picked so that there would be no problem with our current broadcast method? Understand that the EIP this is a clear win in terms of payload propagation speed, but its not clear that its actually required or just a nice to have.

**nflaig** 19:03
my 2cts is that we have 0 data so far that shows that payload propagation will be the bottleneck and builders will likely delay publishing anyways to the last second to get an advantage over other builders, so this time would get eaten up by payload timing games most likely, could maybe move the deadline forward to prevent this, could be wrong. I don't have a strong opinion on this but seems like something we could do in I* or later if we see real bottlenecks on mainnet, I rather ship hegota and focil faster

**vladimir_ea** 19:51
what advantage is there in delayed publishing of execution payload? there are no timing games - the payload is locked in by beacon block - tje only reason to delay is to observe enough attestations to be sure that the block is going to land

**nflaig** 19:58
yes I know it works, I am not talking about that

**vladimir_ea** 20:03
> builders will likely delay publishing anyways to the last second to get an advantage over other builders, so this time would get eaten up by payload timing games most likely
so what are you talking about here? what are the timing games that relate to payload propagation?

**vladimir_ea** 20:04
you appear ot be making an argument against implementing a change to payload propagation based on the fact that builders will play timing games? not sure i understand what the argument is?

**vladimir_ea** 20:05
from a builder pov having faster payload propagation is "a good thing" because it increases certainty that blocks will land: more time ot observe attestations = more chance of reaching certainty = fewer missed slots

**sky.cactus** 20:20
Builders profit more by building a block later, as more transactions will be available to fill their block with.  If propagation is slow, then builders submit earlier in their window.  If propagation is fast, they submit later in their window.

**sky.cactus** 20:22
Fast propagation only really helps reduce missed slots if the time to propagate is close to the time builders have to build a block.  Anything shorter should result in the same number of missed slots because builders are optimizing for a sufficiently low rate of missed slots so they are net profitable with late submission profit vs missed slot losses.

**vladimir_ea** 20:38
So that might be the case currently for Fulu but is absolutely not the case for payload propagation under Gloas, which is the context for this EIP.

**vladimir_ea** 20:43
And just for the sake of clarity, it is not currently builders that play timing games it is the proposers delaying fetching the block from the relay in order to maximise their payment - that can still occur under Gloas, proposers may delay fetching bids from direct builder connections. But that only indirectly impacts execution payload propagation.

**vladimir_ea** 20:45
Under current PBS it is the proposer who closes the ‘auction’ by calling ‘getPayload’ on a relay, builders send blocks to relays they have no say on the timing

**vladimir_ea** 20:54
There is zero incentive to delay propagating execution payload under Gloas, in fact it’s the opposite: once a builder’s bid is accepted and the beacon block is gossiped it’s in their interest to send the payload as soon as it is safe to do so. And the faster it goes the better- better for the builder and I think better for everyone

**nflaig** 21:05
well if a payload takes close to 6 seconds to execute then other builders can prepare a payload on top of that at the start of the slot so they have ~1 second to built their payload and submit a bid, while the builder that built the payload of previous slot has much more time, if you are saying this is not an advantage for the previous slot builder I am gonna believe you, I don't wanna derail the discussion here, like I said above, I don't have a strong opinion on this EIP

**vladimir_ea** 21:12
payload takes 6 seconds to execute? I have a beacon node using Ethrex as the EL and it takes *at most* 180ms to validate the block (normally around 30ms). And validating the block is executing it: you have to execute transactions in order on top of the current state, collect the state changes, apply them and calculate the state root.

**vladimir_ea** 21:13
execution payload must *arrive* at 6s into the slot (voted by PTC), so everyone sees the execution payload 6 seconds before the end of the slot.

**vladimir_ea** 21:17
anyway, I don't know an argument that slow propagation is somehow fairer actually bears much scrutiny - slower propagation means the interval between first receivers and last receivers of the payload is greater - which seems *less* fair in terms of time available to act on it.

**vladimir_ea** 21:19
most fair would be instantaneous arrival everywhere

**sanleo** 23:52
For clients on the low end of recommended hardware 6 seconds is a reasonable upper limit given this worst case: https://discord.com/channels/595666850260713488/1554561056255377418/1555173554608406600

But given this is for builders running high end hardware I would doubt it could take more than ~2s


### 2026-10-02

**vladimir_ea** 06:02
Maybe that is possible - but then I still don’t see how having the block payload propagate *slower* results in anyone having *more* time? That part I do not follow.

**vladimir_ea** 06:14
Surely if payload execution if taking seconds the sooner you receive the payload the better?

**0xunclebill** 06:19
if we are moving to execution proofs "soon" is the effort to optimize payload propagation worth it? not against this change, just a genuine question

**nflaig** 07:24
>  I don't know an argument that slow propagation is somehow fairer actually bears much scrutiny
> I still don’t see how having the block payload propagate slower results in anyone having more time?
who is arguing for that? or is it just you trying to figure it out?

**vladimir_ea** 07:59
Well, I am probably not understanding what is being said. There was some suggestion above that somehow faster payload propagation would give some advantage to a builder. Perhaps I misunderstood. 

I don’t see any situation in which propagating payloads faster, as proposed by this EIP, has a downside. Do you agree? Or is there some situation in which this is bad for e.g. underpowered nodes that orders of magnitude longer to execute blocks?

**vladimir_ea** 08:03
I also do not want to derail any discussion, but I do want to refute the suggestion that somehow this speed up allows builders to play timing games and so it is somehow therefore not worth implementing. I do not think that is the case.

**nflaig** 08:41
> I don’t see any situation in which propagating payloads faster, as proposed by this EIP, has a downside. Do you agree? Or is there some situation in which this is bad for e.g. underpowered nodes that orders of magnitude longer to execute blocks?
I can't think of any downside, the argument against this EIP are mostly necessity/urgency to do this in hegota, if it's such a big deal we should have done it in glamsterdam, or wait few more months and get real mainnet data to see if payload propagation is a bottleneck, just too early to make a call on that, I would personally be in favor of shipping hegota faster, keep it to focil and some very small EIPs, and only other changes if we think they are urgent which is might be once if see mainnet data, I just haven't seen payload propagation being the bottleneck with 200M gas, not even on devnet-9, so far, the bottleneck has by far been execution time (unless we have data I missed)

**barnabemonnot** 09:01
Yes, for a few reasons:
- It's not enough to have a valid proof of execution, the network must also be convinced that the payload was made available. Otherwise the next leader cannot continue extending the chain, among many other actors.
- Faster payload broadcast reduces the time for the transaction to be confirmed throughout the network, in particular indexers and RPCs that may not wait for the execution proof can show that the transaction was included faster, so that's better UX.
- Faster payload broadcast also means more room for shorter slots. I don't think 8411 is a must-have for quick slots and moving to 10 seconds, but something like 8411 is likely on the critical path of much shorter slots.

**vladimir_ea** 09:44
So is it the case that with the proposed execution proofs, consensus nodes will need to gossip the execution proofs AND the execution payload? or does the execution payload then propagate via a different mechanism?

**potuz** 10:25
Wow this one became suddenly contentious. 

<@586161934425128960> <@358120958726373381>  regardless if we have slack in the slot (which is not clear at all given that we are seeing blocks taking over 6 seconds on devnet and we have measured the regular full payload to be around 2MB at 200MGas)  what faster propagation of anything gives is extra free time for everything else allowing you to squeeze the dead parts of the slot. 

Yes, builders will get "more" time to delay broadcast if they want to, but the point is that whatever is gained on  broadcast will be taken from the PTC availability vote, forcing broadcast to be earlier and thus allowing for more time to execution. On <@358120958726373381>'s point: this is even more useful on forced proofs because the proofs are built during the time **after** the payload has been propagated. Generally speaking, people just replaces "time for execution" with "time for proving" when moving to ZK. Just that the time for proving is more critical cause it currently is much slower than executing. 

Is this a *must have*? I do not think so, I think we can just simply keep the gas/blob limits and just not scale more than what we'll ship the fork with and be happy. OTOH we are scoping a fork and this is undoubtedly the EIP with the most impact on scaling, at the same time with a low complexity footprint as all parts are already implemented in clients.

**potuz** 10:29
So things we gain immediately are:
-  faster inclusion of transactions, 
- higher gas limit and longer execution time, or allowance for shorter slots, or longer proving time. 
- Probably a **must have** for FOCIL includers to send fresh transactions instead of submitting before they see the payload and thus mostly send garbage every slot in the happy case. 
- Lower value for the free option problem (this is not entirely true due to blob retention but still the payload requires to be available early showing the strategy).

**nflaig** 10:33
I don't think it should be contentious, I was pinged and just gave my 2cts 😅  like I said, no strong opinion, on the technical side, a concern that comes to mind is how these chunks will be queued and how to handle dos scenarios, might be similar to how we have to deal with it in gloas already, but maybe slightly more complex, curious if you have looked into that

**potuz** 10:56
Getting to the technical details, I think nothing changes in the queing and DOS from today: if you do have the block then you can validate each chunk immediately, in fact it's better than today cause you need to check a Merkle root instead of a signature. If you don't have the block then it's a problem but that's just like today.


### 2026-10-06

**.just_kk** 17:38
FYI, I've tentatively put 8411 topic into tomorrows p2p call agenda. Feel free to join to raise concerns/ask questions about the EIP

https://github.com/ethereum/pm/issues/2262


### 2026-10-08

**dhanush0512** 04:11
P2P networking #9 October 07, 2026 · Iss...

