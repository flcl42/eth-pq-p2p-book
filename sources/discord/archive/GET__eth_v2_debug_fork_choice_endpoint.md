# #GET__eth_v2_debug_fork_choice_endpoint

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-07

**nflaig** 08:10
sorry just getting back to this, let see if we can merge this today/tomorrow

**nflaig** 08:11
> I dislike Enrico's Claude that adds an explicit pending node
<@755590043632140352> this is what prysm and lodestar do?

**nflaig** 08:11
maybe you mean something else, but I also double check with claude
[attachment: image.png]

**nflaig** 08:11
my claude used it in early devnets 😁

**nflaig** 08:11
and some kurtosis runs

**nflaig** 09:40
https://github.com/ethereum/beacon-APIs/pull/615 <@755590043632140352> are you fine with merging your pr

**nflaig** 09:40
(ie. do you wanna be the author, or should Enrico or I reopen a new pr for it)

**potuz** 10:03
ah I don't care.... <@504202741933932544> you may want to get an airdrop, I don't mind eitherway, just push/merge whatever you guys want

**nflaig** 10:06
tbner has an airdrop already I am pretty sure

**nflaig** 10:07
[attachment: image.png]

**nflaig** 10:07
so I can claim you are officially and API contributor

**nflaig** 10:08
I just wanna move on, we need to cut a release soon, at this point anything is better than shipping mainnet using the v1 endpoint

**tbenr** 10:54
I don't care, i just want to merge something too. my current doubt is if prysm is ok with full checkpoints in nodes, if block root is a problem we can go back to epoch. but i don't want to restart a conversation. I believe having at leas the epoch is nice. full `Checkpoint` is just for consistency

**tbenr** 10:56
in case of doubts, we can just go back to epochs and merge this thing ASAP

**tbenr** 11:04
my fable says:
"What I would conclude for the PR. If Prysm must not store the roots, the clean option is to make the per-node fields justified_epoch and finalized_epoch, as in v1"

**nflaig** 11:04
I am happy with the current shape, and I think addressed your feedback, is teku happy with it?

**nflaig** 11:05
if other clients don't wanna participate, they just have to implement what we decide now, and raise complains later I guess, I don't know what else to do

**nflaig** 11:06
also <@412614104222531604> I see your claude's are adding hacks for dealing with wrong v1 responses from clients, is there someone from forky that can take a look maybe? I don't know any consumer and for raw debugging, I don't really care, the current shape works

**nflaig** 11:07
https://github.com/ethereum/beacon-APIs/issues/639 like what is this?

**barnabasbusa** 11:07
<@181594452228308992>

**tbenr** 11:07
sure. but i also want to have higher chance the clients support it. so i'm perfectly fine with epochs if makes prysm life easier

**nflaig** 11:08
https://github.com/ethpandaops/go-eth2-client/pull/61 claude is willing to hack around everything if it has to 😂

**tbenr** 11:08
i have my own forky (https://github.com/tbenr/protovis) and i want this to be merged

**nflaig** 11:09
lodestar has this endpoint implemented since 4 months

**nflaig** 11:09
with a weird shape, that potuz claude came up with

**nflaig** 11:09
but now the spec looks good to me

**nflaig** 11:09
https://github.com/ChainSafe/lodestar/pull/10191/

**tbenr** 11:10
teku has a preliminary v2 but waiting this to settle before doing any changes

again. i'm ok with merging as is, potentially with checkpoints->epochs rollback

**nflaig** 11:11
yep waiting for your approval Enrico then and we can merge potuz pr

**tbenr** 11:11
ok

**nflaig** 11:13
I remember in holesky, this endpoint was very important for us

**nflaig** 11:15
will there be a hosted version of this? I saw on the stream for sepolia yesterday that forky looked a bit broken, it was probably using the v1 endpoint

**tbenr** 11:16
i have it hosted on GH it self (it is a SPA, requires a backend only if you need to solve cors issues)

**tbenr** 11:16
(https://tbenr.github.io/protovis/)

**nflaig** 11:18
that my last hope if we need it, everyone else just had hteir claude hack around the v1 endpoint it seems, which I don't understand how that can expose the data we need to visulize the forkchoice tree properly

**potuz** 11:19
So the endpoint requires that for justified and unrealized justified checkpoints the each node returns the full checkpoint? Yeah prysm does not store this on forkchoice but I think I could in principle make the endpoint return them, they'd be computed rather than returned from something that is stored

**tbenr** 11:20
if you can compute easily ok. i don't want you to store stuff you don't currently store just for the API)

**potuz** 11:21
I'd definitely not store anything, I may even return 0 before storing an extra root per node

**nflaig** 11:23
v1 already requires the justified/finalized epoch per node, so that you already handle, you could zero hash the root I suppose?

**nflaig** 11:25
let's try to merge it EOD if there are no objections, also cc <@884836500037066862>

**tbenr** 11:26
good. i'll keep monitoring compatibility as clients implement this

**nflaig** 11:26
I am kinda also thinking about implementing my own forky now 😂

**nflaig** 11:30
btw this is `extra_data` that lodestar returns globally

```ts
extraData: {
  head: {blockRoot: head.blockRoot, payloadStatus: toPayloadStatusName(head.payloadStatus)},
  proposerBoostRoot: forkChoice.getProposerBoostRoot(),
  previousProposerBoostRoot: forkChoice.getPreviousProposerBoostRoot(),
  unrealizedJustifiedCheckpoint: forkChoice.getUnrealizedJustifiedCheckpoint(),
  unrealizedFinalizedCheckpoint: forkChoice.getUnrealizedFinalizedCheckpoint(),
}
```

and per node
```ts
 extraData: {
   executionOptimistic: isOptimisticBlock(node),
   gasLimit: node.executionPayloadGasLimit,
   timestamp: computeTimeAtSlot(config, node.slot, chain.genesisTime),
   target: node.targetRoot,
   unrealizedJustifiedEpoch: node.unrealizedJustifiedEpoch,
   unrealizedFinalizedEpoch: node.unrealizedFinalizedEpoch,
}
```

not sure we wanna standardize some of these, but now would be the chance to do it

**nflaig** 11:32
https://github.com/ethereum/beacon-APIs/issues/639 <@577788234810130432> I closed this, what was the reason you were trying to use v1 endpoint in gloas?

**nflaig** 11:48
https://github.com/OffchainLabs/prysm/pull/17636 <@755590043632140352> I updated the prysm endpoint to speed this up a bit, it seems like you store the checkpoint per node (or can easily reconstruct it rather) unless I am missing something, see screenshot
[attachment: image.png]

**barnabasbusa** 11:49
ser its open source, pls consider contributing

**nflaig** 11:49
yes will send a pr shortly

**barnabasbusa** 11:50
https://github.com/ethpandaops/go-eth2-client/pull/60

**barnabasbusa** 11:50
btw <@181594452228308992> just opened this a few hours ago

**nflaig** 11:50
oh nvm then, I let you guys handle it

**barnabasbusa** 11:51
I have 0 context on any of this

**nflaig** 11:51
this is annoying
[attachment: image.png]

**nflaig** 11:52
do I just implement this in every client? I feel like this is easier than yapping about it here on discord

**barnabasbusa** 11:53
[attachment: b2wl5o.png]

**nflaig** 11:54
ok my pr fixed lodestar at least

**nflaig** 11:54
maybe if we merge the spec pr other teams can point their claudes at it themselves

**nflaig** 12:19
ah just reviewing this more carefully, my claude was naughty

**nflaig** 12:19
I think it's indeed a problem for prysm to return checkpoint per node

**nflaig** 12:44
hmm <@504202741933932544> after looking at prysm code, it might be better to return `justified_epoch` and `finalized_epoch` only

**potuz** 13:10
it's not that much of an issue, I can compute it per node, the endpoint may be dossing, but I don't care much about an endpoint

**nflaig** 13:10
yeah my pr does it now like that

**potuz** 13:10
I am definitely not storing the roots, and I will not take a PR from Claude anyway so don't waste Tokens

**nflaig** 13:11
https://github.com/OffchainLabs/prysm/pull/17636/ should be spec compliant per format

**nflaig** 13:12
but may return 0x root in some cases which I guess doesn't matter

**savid** 13:31
[attachment: image.png]

**nflaig** 13:32
> I will not take a PR from Claude anyway so don't waste Tokens
mostly trying to understand how bad it is for prysm to return checkpoint

**potuz** 13:33
that's fine I can feed my own DESIGN.md to Claude and then read that it does what I told it carefully to do, OTOH reading Nico's Claude takes me 10 times the effort

**nflaig** 13:36
is this fine?
[attachment: image.png]

**potuz** 13:49
the problem is that as we prune forkchoice the earlier epoch's will always have the checkpoint already gone. In the happy case you want to return the finalized root as the justified root but that will require some heuristic

**potuz** 13:50
ah crap <@363800010518822915> added checkpoints on nodes already

**potuz** 13:50
I think I lost control over forkchoice lol

**potuz** 13:50
This must be FCR

**potuz** 13:50
leaking into this

**nflaig** 13:50
ah yeah we had the same, fcr sneaking in

**potuz** 13:50
and probably some later spectests

**potuz** 13:50
I give up... I can't keep up with Claude

**tbenr** 13:58
"Resistance is futile"

**nflaig** 14:13
`chainsafe/lodestar:next-3b56ef3` implements the latest spec and has this fixed now cc <@181594452228308992>


### 2026-10-09

**tbenr** 14:19
<@586161934425128960> https://tbenr.github.io/protovis/ should be able to load dumps and follow nodes exposing latest api

