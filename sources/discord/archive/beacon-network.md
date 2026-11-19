# #beacon-network

Eth R&D Discord, category: Portal R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2025-02-10

**ogenev** 09:02
<@510413979080720385>  what is the current status of the `historical_summaries`  API in Nimbus?

**deme1744** 16:20
I've been slacking on this one due to other work (Union removal among others). But I want to pick it up again now.

**deme1744** 16:20
The PR basically just needed adjustment to be future proof regarding hardforks and changes of proofs due to those forks.

**acolytec3** 17:35
Are the beacon sync hive tests pulling the optimistic and finalized headers from a live beacon node?

**acolytec3** 17:35
If so, we're going to have issues with the optimistic update test

**acolytec3** 17:36
I've been running it locally with Ultralight and seems to fail intermittently and from looking at the test, it's pulling an optimistic update from "bridge" which if that's a live beacon node, will lead to race conditions in that test

**acolytec3** 17:36
depending on exactly when you run the test (in the life cycle of each slot)

**acolytec3** 18:23
<@439193900096290816> did you do the initial draft of the new beacon-sync test suite?  Just curious cuz I'd be happy to drop a PR to address above if you agree it's a correct interpretation of what's going on

**nick.ghita** 18:26
yup, I wrote `beacon-sync` against a live consensus provider. it definitely wasn't the ideal choice, but after exploring alternatives it didn't seem like we had any other option. though, i'll admit, my beacon sync knowledge is still coming together so I might have missed something. so, your interpretation is correct, but obvs i'm very open to prs to improve the test!

**acolytec3** 18:27
ok, i think it would be safe to just cache the initial optimistic update pulled from the beacon node as a starting point and compare against that

**acolytec3** 21:07
https://github.com/ethereum/hive/pull/1243  <@439193900096290816> I'm not sure if this is the best solution or not but this will solve the immediate issue of the race condition when we're testing for a single optimistic update

**acolytec3** 21:08
this way, if we want to expand the test suite and test for syncing across multiple updates, we can still do so with the existing code with minimal changes


### 2025-02-11

**kolbyml** 01:51
<@510413979080720385> <@690224518383534174> what is the size in mb of the historical_summaries?

**ogenev** 10:52
<@403636673914863626> do you know if the debug endpoints are enabled on the public lodestar endpoint `https://lodestar-mainnet.chainsafe.io`, I tried to get the historical summaries but it doesn't work?

**acolytec3** 10:55
Should be `/lodestar/getHistoricaSummaries`

**acolytec3** 10:56
I haven't tested it today but it was working a couple of weeks when I built out my proof of concept

**acolytec3** 10:57
They preferred it there instead of under the debug namespace until it gets finalized in a consensus spec update

**acolytec3** 10:59
https://github.com/ethereumjs/ultralight/blob/post-capella-block-verification/packages%2Fcli%2Fscripts%2FpostCapellaBlockBridge.ts here's the script I use that shows the path we use to build post capella block proofs


### 2025-02-14

**deme1744** 20:48
Bit late to reply here, but the current value is `37996` bytes for the ssz encoded historical_summaries + proof.


### 2025-03-07

**acolytec3** 16:14
<@690224518383534174> or maybe <@240180844130598912> are any of the trin bridges currently running for beacon content?

**acolytec3** 16:31
ok, nm, I guess they are.  My local node finally found a recent bootstrap

**ogenev** 16:33
yes, everything except historical summaries


### 2025-03-26

**acolytec3** 10:00
has anybody else started work on ephemeral headers?  I'm trying to integrate head tracking with the beacon chain optimistic updates and it seems that the `execution` EL header fields included in the optimistic update don't match 100% the equivalent fields when I retrieve them from an EL block via infura or other full node RPC provider

**acolytec3** 10:01
specifically, the `withdrawals_root` field does not match between the two

**acolytec3** 10:01
was curious if anybody else has encountered this and might know why?

**acolytec3** 14:22
nevermind, checked with a CL dev and figured this one out

**acolytec3** 14:23
the tx root and withdrawals root in the `execution` payload in the optimistic update are ssz roots for the transaction list and withdrawals list so we can't use this for inserting new ephemeral headers

**kolbyml** 17:56
<@881905303011086387> do you think we can update the electra lightclient spec to correct the issue listed above in the construction of the `ExecutionPayloadHeader`, as stated above the EL doesn't use ssz to calculate the transaction_root and withdrawal_root, so currently the Ligth Client Protocol is providing invalid EL headers, which I am assuming it is supposed to give valid EL headers?

**kolbyml** 17:59
I will try and make a PR to bring this up and do a bit more reading into this, but I am assuming this was just an oversight?

**kolbyml** 18:00
Thank you for bringing this up 👍

**acolytec3** 18:05
I talked with <@792822129019584562> and my understanding is that it was included in Capella with the view that eventually (though sooner than has happened since it hasn't happened yet) the EL would migrate fully over from RLP to SSZ, as opposed to just a simple oversight

**acolytec3** 18:06
since it does serve a useful purpose of being the anchor used for proving the existence of specific transactions exist within a block (but only if you're using the SSZ el block definitions that are part of the larger Beacon BLock spec)

**kolbyml** 18:08
The first usage of it was 4 years ago [polish merge/beacon-chain.md #2472](<https://github.com/ethereum/consensus-specs/pull/2472>)

**kolbyml** 18:08
All usages stem from here presumably copy pasted

**kolbyml** 18:10
> the EL would migrate fully over from RLP to SSZ, as opposed to just a simple oversight
Well it doesn't seem like the EL is updating to SSZ anytime soon, and I am assuming the usecase of `ExecutionPayloadHeader` in a lightclient protocol is so light clients can track the head of the EL like we are trying to do. So we are implementing the intended usecase for this right now

**acolytec3** 18:11
Above my paygrade to make that call, though don't disagree.  I dunno how easy it would be to get that included in a fork though

**kolbyml** 18:33
But I guess this brings up 2 routes to resolve this
- updated the EL to use SSZ `hash_tree_root` for calculating `transactions_root` and `withdrawals_root`
- update the CL to properly build `ExecutionPayloadHeader` in the light client protocol

**kolbyml** 18:45
I commented on the upcoming ACDC issue <https://github.com/ethereum/pm/issues/1399#issuecomment-2755435584>

**g11tech** 19:01
<@881905303011086387> has added sszifying proposals to the fusaka PFI through this meta EIP https://eips.ethereum.org/EIPS/eip-7919

**g11tech** 19:02
I think we should defintely push for some low hanging sszification of the EL

**kolbyml** 19:04
If that is the easiest path forward I am for it, my incentives are a usable light client protocol as fast as possible, so if we want to sszify the EL I would want to push for ``updated the EL to use SSZ `hash_tree_root` for calculating `transactions_root` and `withdrawals_root``

**kolbyml** 19:10
<https://eips.ethereum.org/EIPS/eip-6465> From this EIP it looks like it was already known the Consensus Light Client Protocol contains invalid EL Headers, I really don't like how instead of shipping a working Light Client Protocol, a broken one is instead being used as leverage to sszify the EL, as it looks like this problem has been known for at least 2 years now.

**kolbyml** 19:13
If someone could share some context I am missing that would be great, because from my naive perspective this problem looks like it has been known about for at least 2 years <https://eips.ethereum.org/EIPS/eip-6465> and the problem is being used as leverage to push changes on the EL, I am not against sszifying the EL. But has there been attempts to resolve this on the CL side? Or has this problem been intentional left until a party which wants to use this functionality appears so they can be used as leverage to push SSZ eips

**g11tech** 19:19
<@881905303011086387> 😆

**kolbyml** 19:19
As for me what makes the most sense is, both the EL and CL would upgrade to `hash_tree_root` `transactions_root` and `withdrawals_root` at the same time, instead of using this problem as political leverage

**g11tech** 19:19
I would let Etan answer that for you 🙂

**pipermerriam** 19:24
My understanding is that immaturity of SSZ libraries for EL has been the primary reason to push back on upgrading this.  I believe this reason has persisted for many years now.  Feel like this is an appropriate time to bring it up... see what the reasons are... and if the reasons are the same to push back on those reasons since SSZ-ification of everything is on the official roadmap and we need to unblock that so that it can start moving forward.  I know there are other upgrades that also depend on EL usage of SSZ and having these perpetually blocked doesn't feel like something that should just be accepted as the norm.

**pipermerriam** 19:32
I'm curious if anyone  knows what any of the other reasons are... I would guess that there's some concept of "this is a breaking change"... but I'd be curious for actual examples of smart contract usage of these roots if so.

**etan_status** 20:18
yes, the scope is https://purified-web3.box and migrates everything from the EL to SSZ (except the state trie).
this set of EIPs would be beneficial _today_, we don't need to wait for crazy zk tech to stabilize to make use of it.

**etan_status** 20:19
you can preview how mainnet txes look on ssz at https://eth-light.xyz

**etan_status** 20:23
Yes, also, for portal, keep in mind that SSZ also unblocks EIP-7745 which provides an efficient log filter to look up block number by block / tx hash and that enables exhaustive verifiable enumeration of logs with just a ~1 MB download to the client 😉 Useful for portal as the index itself is shareable and verifiable with a simple merkle proof against the block header

**etan_status** 20:23
and, there's the lido request for EIP-7688 where SSZ unblocks forward compatibility. As in, write a smart contract today that will not need maintenance whenever a random fork affects some unrelated feature that they don't care about 😉

**etan_status** 20:24
the entire scope is described at EIP-7919, and the individual chunks can also be shipped (somewhat) independently

**pipermerriam** 20:24
Yup.  I think we should coordinate to push for these in the next fork.  No reason not to make a real effort for inclusion.  Find out early what the blockers are and then do the work to unblock them.

**kolbyml** 21:56
I am going to make an EIP with the minimal change to the EL for `EL Header` == `ExecutionPayloadHeader`, aka being able to get an EL Header from LightClientUpdates. 

If meta EIP-7919 (which was made a few hours ago) gets enough support for fusaka, that is great, but I am not sure if there will be enough support to SZZify the whole EL in fusaka, so if there isn't enough support for EIP-7919 due to the complexity, hopefully at least my minimal eip is included which will resolve the problem we face.

**kolbyml** 22:08
Especially with the massive push for performance,AA,etc and people are having a hard time selling Verkle and EOF for inclusion, I am not sure if people see `Serialization harmonization` as priority.

**kolbyml** 22:09
From my perspective I just want the problem of `EL Header` != `ExecutionPayloadHeader` to be fixed, EIP-7919 has so much extra scope and I don't want to take my chances, when `EL Header` == `ExecutionPayloadHeader`, would be massive for Execution Light Clients alone.

**acolytec3** 22:56
And even if it's not approved, we can still get the correct block. It just means we have to do a second request to the beacon node to get the full beacon block and then we can derive the El block

**acolytec3** 22:57
Since the full transaction list and withdrawals array is contained there and we can reconstruct the correct hashes

**acolytec3** 23:01
Not ideal but will work for purposes of ephemeral headers if nothing else

**kolbyml** 23:01
Then we would need to gossip the latest EL Headers ourselves, instead of the Portal Clients deriving it from the LightClientUpdates they are getting

**acolytec3** 23:02
Hmm, I guess so. But a client can just do recursive find content for that ephemeral header as well

**kolbyml** 23:02
Which kind of un idle to need to gossip almost duplicate data twice. We should probably update our LightClientUpdate Container to just contain the EL Header

**acolytec3** 23:03
That could work too if the bridges can insert the into the container

**kolbyml** 23:03
Every node would be storing every ephemeral header, should I there shouldn't need to be a reason to do a RFC

**acolytec3** 23:03
Before gossiping the updates

**acolytec3** 23:04
Although that gets weird quickly since then we have ssz containers with the same layout but different values and no way to tell them apart

**acolytec3** 23:05
Anyway, ideal solution is to sszify the el

**kolbyml** 23:06
I think the play would be to just add an additional field, then we could prove the included EL header with the block_hash in the `ExecutionPayloadHeader`

**kolbyml** 23:07
I will read a bit more into and make a PR to the portal-network-specs


### 2025-03-27

**kolbyml** 00:25
~~[Add Execution Headers to Beacon Network messages #385](<https://github.com/ethereum/portal-network-specs/pull/385>) here is a PR for a proposed solution~~ I talked with Etan and what I linked wouldn't work, we need to redesign our plan for the how we want to handle the last 8k blocks.

**deme1744** 08:21
<@403636673914863626> Thanks for bringing this up! I remember now this being a thing in the `ExecutionPayloadHeader` a long time back, but for some reason I did not remember or did not link it at least with its usage in the `LightClientHeader` that we rely on. Looks like a problem that we won't be able to fix cleanly solely by changes in Portal.

But here some options on how we can mitigate this currently in Portal:
a. Ephemeral headers in Portal get the same structure as the current CL version. Block bodies need to get verified by doing the `hash_tree_root` of the transactions and withdrawals instead. This is only for the recent headers. The others remain the same. This would be effort that is not "lost" completely as hopefully those merkilzation EIPs do eventually get adopted.
b. We use the `LightClientHeaders` from the beacon network only for verification of the headers (using its blockhash). And the recent headers still need to get gossiped into the network (without proof) by portal bridges. This is of course duplicate data (aside from the tx and withdrawal hashes), and as <@240180844130598912> mentioned in [PR](https://github.com/ethereum/portal-network-specs/pull/385), is a bit more timing dependent.

**kolbyml** 14:00
option a) wouldn't make sense to do, because you wouldn't get the complete history from the lightclient updates 

You would end up missing history if
- the sync aggregate participation is low
- there is a re-org

for option b) `e use the LightClientHeaders from the beacon network only for verification of the headers (using its blockhash)` we would only use a LightClientHeader to verify the head of the chain, then we would only verify via  `parent_hash` after that.

The complexity with this solution is if a re-org happens how do we inject the headers which are now required for the chain. As our nodes can't accept the headers unless they are valid. If we let nodes RFC for missing headers they would do it all at once and dos the network.

So all Portal History Nodes would need X new headers all at the same time if a re-org happens.

**kolbyml** 14:08
So instead of relying on the Beacon Network for EL headers we should instead
- only use the Portal Beacon Network for being aware of the head of the chain. 
- We would prove the latest block via `keccak256(rlp.encode(header)) == ExecutionPayloadHeader.block_hash`
- For proving all previous blocks we would use the `parent_hash`
- All ephemeral History Headers would be gossipped by a History Bridge
- We would need bridges which monitor CL re-orgs and gossip the multiple missing header's in 1 offer.
- We should ideally restrict nodes from RFC for headers in the last 64 blocks, since all the Portal nodes will end up gossiping this data throughout the Portal History node set so it would be redundent and potentially a DOS vector.

So overall our updated model isn't completely different, but for a node to stay at the front of the change there is quite a high reliance on bridges which take on a lot of complexity

**kolbyml** 14:11
An alternative path is we could include proofs for ephemeral headers, but there would be a lot complexity, as the anchor would be using block_roots it would be quite complex, as which slot would you create the proof for, so I think our modified pre-existing strat of heavily relying on `parent_hash` would be ideal.

**kolbyml** 14:21
I will make a PR to update the spec to clarify these details.

**deme1744** 14:33
How is this different from the option b?

**deme1744** 14:35
fyi, the missing history on a re-org was in any scenario already a case to consider, whether this SSZ root or not would have been used. And in those scenarios to backfill the 8192 headers or less, one would have to verify by traversing parent_hash

**deme1744** 14:38
Not even in a re-org only, also just in the case of a node that just started. It would be able to follow the latest headers, but the headers that came before that and that are not yet provided with a proof would have to be backfilled and verified as such. This is also why the range request its parameters were decided as they are: the block_hash (latest that you want) + ancestor_count (walking backwards).

**deme1744** 14:41
The main difference now is that we cannot build the EL headers from the data as we thought before. So we can either gossip them in via the bridge, like we have been doing in the past. Or use them in their CL format. The latter might have some slightly higher security risk due to the sync aggregate participation...?

**kolbyml** 14:43
What do  you mean by `Or use them in their CL format`?

**deme1744** 14:44
The `hash_tree_root` for txs and withdrawals

**deme1744** 14:44
Anyway, not necessarily for this way. I think just gossiping (from the portal bridges) the EL headers is probably the easiest way forward

**kolbyml** 14:45
I don't think it would make sense to due that, as you would have a fairly incomplete via from LightClientUpdates so it wouldn't be worth the complexity

**kolbyml** 14:50
I think our spec and option B are under-specified then. And if you think we are arguing for the same thing I think option B is what we should go for.

**kolbyml** 14:52
I think it is important to specify the information I did, because our original proposal for Ephemeral History couldn't handle the cases I mentioned, as missing EL Headers due to
-  the sync aggregate participation is low
-  there is a re-org

**kolbyml** 14:54
Our assumptions were these we would get LightClientUpdates for all the EL headers, but that isn't true in these 2 cases so I think it is important to specify what we are doing to fix the last solution.

**deme1744** 14:55
This is not really true, that was never the assumption.

**deme1744** 14:55
The spec already states currently that to prove these, you need to back track the chain of parent_hash.

**deme1744** 14:55
What to do exactly in case of a re-org or so, that is under specified, sure. But that also does not change because of this tx/withdrawals root.

**deme1744** 14:56
It is definitely useful the clarify this in the specifications, but should be kept separate from for example adding solution b) (gossip the headers in via bridges).

**deme1744** 14:56
Lets not mix up several issues or required clarifications.

**kolbyml** 14:57
```
Ephemeral block headers are not seeded into the network via traditional gossip mechanisms. Ephemeral block headers are instead expected to be side-loaded from whatever HEAD oracle the portal node is using. A client that is part of the portal beacon network can pull in headers from that network.
```

**deme1744** 14:57
Yes, that is the part that needs to change because of the tx/withdrawal root issue.

**deme1744** 14:58
As the assumption was that active nodes on the network would grab these from the beacon network and store them.

**deme1744** 14:58
Or via other means, e.g. full nodes.

**kolbyml** 14:58
This part means that there would be no way to get EL Headers which
- weren't included in a LightClientUpdate due to sync aggregate participation is low
- or a EL Header from a re-org those EL Headers wouldn't have LightClientUpdates

**kolbyml** 15:00
As LightClientUpdate's would only contain a subset of the EL Header's of the valid chain

**kolbyml** 15:01
the `tx/withdrawal root issue` isn't the main issue, it was the first apparent issue, but I think it is minor to LightClientUpdates only representing a subset of EL Blocks

**deme1744** 15:03
Sure, that could perhaps occur due to the way consensus light client works, or rather lacks backfilling of those headers. I guess that could/would be covered by either having some nodes that rely on other means. Or just by the fact that eventually those headers get in with their proof.

**kolbyml** 15:08
> Looks like a problem that we won't be able to fix cleanly solely by changes in Portal
There is no clean way to fix this, even if the EL Header and ExecutionPayloadHeader were the same aka no `tx/withdrawal root issue`

**kolbyml** 15:18
>  I guess that could/would be covered by either having some nodes that rely on other means
I think we resolve this with option b) which would make a bridge ephemeral history and monitor and manage re-orgs. Which then the EL Header would propagate to the whole network.
> Or just by the fact that eventually those headers get in with their proof.
This would cause History Nodes to have incomplete views of the last 8192 headers, potentially ones that are invalid due to being re-orged. As a EL Header proven via LightClientUpdate could be re-orged. So I think the ideal case would be for every Portal Node to store a full copy 8192 ephemeral chain, instead of best effort segment system, instead  of  waiting 27 hours to get the real valid headers with proofs.

**deme1744** 15:42
Again, lets not mix issues. You are quoting me for the wrong issue. The problem I refer to in that quote is the tx/withdrawal root.

Aside from that issue, I think the way ephemeral headers is described to work currently was/is sort of best effort and not super thought through. But it did intent do avoid bridges for latest, which was rather nice. I do think the idea was to implement this and see what's missing (at least that is the sentiment I got from it)? Reasoning around forks and specifying this is definitely missing.
Note that in case of a fork, I think the sync aggregates would not reach its threshold either (in theory, not fully sure about the security model here, beacon light client experts should chime in, perhaps <@881905303011086387> ), and thus in theory different `LightClientHeaders` should be going around too. And thus, those headers would probably not go missing...?
Note also that in our previous (0 proof) latest headers, bridges were not fork aware either (well, at least not the one of fluffy, not sure about trin). So in that sense, this was still seen as an improvement (they were actually provable).

It seems that with option b) we can resolve the actual original raised issue, by having bridges that gossip in the headers.
But your option b) is about a bit more than just that, as it should also become fork aware and re-gossip headers that were potentially missed due to fork. Which sure, can be a solution for this.

**kolbyml** 16:12
> Note that in case of a fork, I think the sync aggregates would not reach its threshold either (in theory, not fully sure about the security model here, beacon light client experts should chime in, perhaps @etan ), and thus in theory different LightClientHeaders should be going around too. And thus, those headers would probably not go missing...?
<@881905303011086387> can confirm, from my understanding with talking to him there are no `different LightClientHeaders` for this case. We would only get a LightClientUpdate for the tip of the previous-valid-side-chain and for the head of the re-orged chain, so all the EL Headers between before the re-org and the new tip, wouldn't be on our network.

> Note also that in our previous (0 proof) latest headers, bridges were not fork aware either (well, at least not the one of fluffy, not sure about trin). So in that sense, this was still seen as an improvement (they were actually provable).
Same we don't have a fork aware bridge on our side either yet

> It seems that with option b) we can resolve the actual original raised issue, by having bridges that gossip in the headers.
This would handle the original issue found `tx/withdrawal root issue` and apart of the second issue found of missing LightClientUpdates/Headers due to low sync aggregate participation 👍 

> But your option b) is about a bit more than just that, as it should also become fork aware and re-gossip headers that were potentially missed due to fork. Which sure, can be a solution for this.
This would handle the part of the second issue found with our original implementation aka Missed EL Header due to a re-org and hence EL Headers not being included in the LightClientUpdates which we originally assumed we would get updates for those


### 2025-03-28

**etan_status** 02:58
You cannot assume that every single block has a `LightClientUpdate` for it, there are blocks with 0 sync participation, and even those that have a sync aggregate cannot be trusted if it lacks any meaningful participation. Regarding "not go missing", you can only request canonical data from peers, so orphaned updates will not be provided after they are gone

**etan_status** 02:59
yes, the sync committee only signs the canonical head. if there is a deeper reorg you will see lots of blocks without any lightclientupdate for them. you receive the head only (and even that is based effort as it is based on a meaningful sync participation). you have to use parent_root or block_roots / state_roots or historical_roots / historical_sumaries to obtain ancestors

**etan_status** 03:00
I don't think tx/withdrawal root matters at all, for the issue you are discussing. you cannot reliably get a LightClientUpdate for every block, it just isn't produced

**milos88** 09:25
<@881905303011086387> any recommended reading on how all this works? Potentially, something that is easier to digest and not the spec itself

**etan_status** 11:55
"all this" is a bit broad 🙂

**milos88** 12:00
how light clients work, what information is available and under what conditions, how reogrs are handled, etc.
For example, can a light client eventually know every block header (or at least block_hash) that is part of the canonical chain (without some other source of information)?


### 2025-04-23

**milos88** 13:09
What is the status of historical summaries? Are we creating and gossiping them? <@510413979080720385> <@690224518383534174>

**ogenev** 13:10
Trin bridges do not gossip them.

**deme1744** 13:15
Ours neither, i still need to get the PR merged with the rest endpoint added

**milos88** 13:30
And without them, we can't verify post capella content, right?

**kolbyml** 17:04
Loadstar already supports an endpoint for only getting HistoricalSummaries

**kolbyml** 17:04
So far it looks like the Loadstar and Nimbus endpoints won't be standardized which is unfortunate

**kolbyml** 17:05
https://github.com/status-im/nimbus-eth2/pull/6675

**pipermerriam** 17:05
It would be valuable for us to get this data bridging into the network asap.  I recognize that probably goes without saying but I'm saying it 🙂

**kolbyml** 17:10
https://github.com/ChainSafe/lodestar/releases/tag/v1.24.0

**kolbyml** 17:11
Loadstar added support for the endpoint 5 months ago, I will enable make a PR bridging HistoricalSummaries using it quick


### 2025-04-24

**kolbyml** 00:07
The Lodestar endpoint was missing the slot+forkVersion so I made a PR to add it <https://github.com/ChainSafe/lodestar/pull/7742> other then that I need Ethpandaops to enable the `lodestar` beacon api namespace to use the endpoint

**kolbyml** 08:07
[feat: enable HistoricalSummaries bridge + use SSZ instead of JSON Beacon API by default #1777](<https://github.com/ethereum/trin/pull/1777>)

Ok here is a PR for it. Since we can't use the `HistoricalSummaries` endpoint yet, I implemented support for downloading the BeaconState from the BeaconAPI using SSZ so the bridge can generate HistoricalSummaries in like 25-30 seconds instead of a minute+ downloading the state using JSON, which isn't bad since realistically we only need to gossip these every 27 hours.

It seems like the main reason the historical summaries bridge was disabled was because fetching the BeaconState over JSON which had a high load and it was assumed the `HistoricalSummary` endpoints would be deployed quicker? It has been 6 months since then though. Using SSZ heavily reduces the load so I think we should be good.

**ogenev** 10:35
Yeah fetching ssz is not perfect, still takes ~30 secs but it is something before pandaops update their nodes.

**ogenev** 10:39
we need to gossip `HistoricalSummaries` every epoch, not every period: https://github.com/ethereum/portal-network-specs/blob/master/beacon-chain/beacon-network.md#historicalsummaries

**kolbyml** 10:41
Oh well that isn't that bad then as well, good to know 👍


### 2025-04-28

**deme1744** 15:25
I made a PR regarding the historical summaries proof that will change for Electra: https://github.com/ethereum/portal-network-specs/pull/397
I also picked up the PR again regarding the endpoint in nimbus for this (the PR already took into account the change for Electra).


### 2025-05-05

**milos88** 09:10
I created test vectors for HistoricalSummaries proof for Electra: https://github.com/ethereum/portal-spec-tests/pull/51
Would be good if other clients can verify them (not only the encoding/decoding, but that they are generated correctly from BeaconState)

**deme1744** 09:44
I will do that today for fluffy. Thank you for creating those, it was next on my todo list.

**deme1744** 09:45
And great on getting the proper fork digest in there, I remember this was an issue for the previously created test vectors.

**deme1744** 09:46
I had to adapt my test case to hard coded those in there.

**deme1744** 09:46
And it actually makes them fail now with a different fork digest.

**deme1744** 09:48
From what I remember however, that will change again after the fork. So not sure how you generated these exactly?

**milos88** 09:48
I'm not 100% sure that fork_digest is correct. I calculated it myself, but I didn't find anywhere else if that's the correct one or not (I didn't spend too much time looking, to be honest)

**milos88** 09:48
I don't think they will change, based on logic that I found. But I could be wrong

**deme1744** 09:48
Yeah, I meant, potentially correct. Because I remember that for the capella vector it is not correct.

**deme1744** 09:49
I don't remember the exact logic, I vaguely remember it has to do with the Next fork and so on. But I will investigate as I test these vectors.

**deme1744** 09:53
So yeah, it is based on the current fork + validator set at genesis: https://github.com/ethereum/consensus-specs/blob/87d4fbdcc4e6a15b1218119b4cbcc59430f52a6b/specs/phase0/beacon-chain.md#compute_fork_digest

**deme1744** 09:53
And https://github.com/ethereum/consensus-specs/blob/87d4fbdcc4e6a15b1218119b4cbcc59430f52a6b/specs/altair/beacon-chain.md#modified-compute_fork_version

**milos88** 09:53
My understanding from here: https://github.com/ethereum/consensus-specs/blob/87d4fbdcc4e6a15b1218119b4cbcc59430f52a6b/specs/phase0/beacon-chain.md?plain=1#L877 is that it depends on:
- current_version: which should be 5 for Electra
- genesis_root: which doesn't change

**deme1744** 09:53
Yes, that's right.

**deme1744** 12:15
I can confirm it is correct, test vector works for my electra changes in fluffy.

**deme1744** 12:15
I was mistaken in my explanation previously (I did not remember it right). 
The issue I had in previous test vector (it applies also to this one), was that the state used in it was a test state, but the added fork digest was based on mainnet state (instead of the `genesis_validators_root` in that consensus test file).
I think I then suggested to add this information as comment.

**deme1744** 12:15
It did however create an issue for the current deneb test vector, as in my test I do re-encode the data with fork digest based on the slot number. And that is no longer correct as that slot number is very big (and thus electra).

**deme1744** 12:23
Because of this it might be a better idea to have a reasonable epoch/slot in there, one that occurs after Electra fork but not too far ahead.

**deme1744** 16:12
ok to merge this as is? https://github.com/ethereum/portal-network-specs/pull/397

**milos88** 19:21
I think <@240180844130598912> prefers that we remove old type from the spec (little benefit waiting two days and then removing it).
I'm leaning towards that (less work in the future), but I'm not against merging it now and updating it in later this week.

**deme1744** 19:23
Sure, I can remove it if its a big deal. I just did not do it like that because in the future we should not either

**deme1744** 19:24
There would be a longer overlap time, especially considering testnets and so.

**deme1744** 19:26
Or, there would be two differently tagged spec versions perhaps

**milos88** 19:26
Well yes, if we had this discussion just one week ago, I would be on that side as well :). Since fork is in 2 days, I also see little benefit in keeping both.
But I'm not strongly against keeping it as is even now. I'm just leaning towards removing it as there are less than 2 days left

**milos88** 19:27
point being I did approve it a week ago 🙂

**deme1744** 20:11
That is true 🙂


### 2025-05-08

**jason.carver** 18:07
Beacon audits have been failing since yesterday, not immediately at Pectra activation, but presumably related. Sorry if someone already said this was expected, I just wanted to make sure it was known. They never had a high success rate, but seem pretty consistently at 0 now.
[attachment: image.png]

**kolbyml** 18:18
[attachment: image.png]

**kolbyml** 18:18
Are these audits even testing anything?

**kolbyml** 18:19
The beacon network wouldn't store block_roots from 174 days ago

**kolbyml** 18:20
It looks like only Random audits are enabled, but I am not sure that audit strategy should exist for Beacon, expessially in its current state

**jason.carver** 18:24
I don't know yet, Mike was working on some kind of revamp. But I still thought it was notable that the success dropped so hard to 0.

**kolbyml** 18:24
Oh it meant to say `Bootstrap`, not `Block Root`. I was talking with Milos and I don't think we have a way to backfill Bootstraps currently or at least with how our code was designed. We would also only store Bootstraps within the weak subjectivity period which is like 4.4 months

**milos88** 19:04
I think it's very likely that Glados needs to update ethportal-api crate and check if that Pectra content is being validated correctly.
If it wasn't updated in the last week, it's very likely it can't even decode post-P:ectra content values.
I think this would most likely explain 0 success rate

**milos88** 19:08
Also what Kolby said, audit strategy should be looked into:
- Random doesn't make much sense, but random within subjectivity period is probably ok
- latest is way more interested and useful

**kolbyml** 19:42
I went through the graph looking at previous weeks and it never shows latest beacon over 0%

**milos88** 19:51
Looking at the `audits` page, it doesn't seems like we are doing latest audits at all


### 2025-05-14

**meldsun** 18:52
We have started to plan our roadmap to implement the beacon network on Samba, and I would like to know which portal node  is more advanced on this sub-network so we can use it as reference? Thanks


### 2025-05-15

**scottypoi** 00:25
When I deserialize this `content_value`, I get a different `epoch` than the file:
```
- Expected
+ Received

- 450508969718611630
+ 450508969718611648
```

**milos88** 05:42
The epoch is part of the content key (`0xae7e346485874006`), but since it's written as little endian (or `0x0640878564347eae` as big endian).
If I manually convert this to decimal, I get 450508969718611630, as expected. Can you double check things on your side?

**milos88** 05:44
Also, if you check the content value, first 4 bytes (`ad532ceb`) is fork digest, followed by 8 bytes for epoch (`ae7e346485874006`), which matches the content key

**milos88** 05:45
Just fyi, we should probably replace that artificial example and use one from the mainnet, now that we have it.

**jason.carver** 19:45
Nice. [Glados](https://glados.ethdevops.io/?network=Beacon) shows fluffy, shisui, and trin nodes all active.
[hive](https://portal-hive-experimental.ethdevops.io/suite.html?suiteid=1747296874-f1138a01fc4944211655a0728f70ad42.json&suitename=beacon-mesh) shows fluffy and shisui consistently passing tests against themselves
One minor nit on fliffy is an [RPC test](https://portal-hive-experimental.ethdevops.io/suite.html?suiteid=1747296252-587246b54056ee7d4e8ab50e14bead8a.json&suitename=beacon-rpc-compat#test-46) that is failing.
So I guess shisui gets the badge for most passing tests at the moment, neck and neck with fluffy. trin and ultralight are a bit further behind, though trin is running a significant fleet and seems to roughly work.
Of course the ideal, theoretical answer should be that clients should be built to the spec instead of based on other implementations. 🙂 But I understand the practical value of a reference implementation

**scottypoi** 20:44
yeah, it's all good.  I'm not really sure why i was getting a false result but it's cleared up now


### 2025-11-21

**milo.yang** 08:58
Hi, I have a question. I'm trying to retrieve data related to confirmed deposits and consolidations from the beacon layer. I've tried accessing the API at http://hoodi:8545/eth/v2/beacon/blocks/1778303, but it's not returning any consolidation data; the returned field values ​​are all empty:
```
"execution_requests": {
    "deposits": [],
    "withdrawals": [],
    "consolidations": []
}
```


### 2025-11-23

**potuz** 10:07
Which client is this


### 2025-11-24

**milo.yang** 01:48
prysm

**potuz** 09:36
Thanks, let's move this to the Prysm discord channel cause this is likely a bug in Prysm cc <@308223150725005322>


### 2025-11-25

**milo.yang** 02:04
thanks


### 2026-07-20

**nixo.eth** 22:08
this channel hasn't been used in ~8 months. if no one has any objections, will archive in ~48 hours

