# #ssz

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2024-10-15

**etan_status** 11:51
<@552133098075193354> thanks for creating the channel! would it be possible to also have a telegram bridge on it?

**barnabasbusa** 12:27
could we move this to ssz-testing?

**parithosh** 12:52
I guess I'd leave that to etan? <@881905303011086387> do you intend to have a place to discuss SSZ in general or  SSZ testing/interop?

**parithosh** 12:52
Cc <@86976728848687104> about a bridge

**etan_status** 12:54
in general, right now SSZ is all spread across multiple websites, EIPs, telegram channels and DMs. having a dedicated primary channel that's public is better


### 2025-03-20

**etan_status** 15:00
SSZ links (with TG groups):
- EIP-7688 Stable Containers in the CL -> https://stabilitynow.box 
- SSZ in the EL -> https://purified-web3.box
- SSZ transaction / receipt preview -> https://eth-light.xyz


### 2025-03-30

**treyzania** 12:57
Is there any Rust SSZ crate that does *not* depend on `alloy-primitives`?  I'm trying to find a library that can be used outside of an Ethereum context.

**inspector.butters** 13:34
check here: https://github.com/ethereum/consensus-specs/issues/2138

**treyzania** 14:04
Yeah those are the ones I was aware of, plus sszb.  Wasn't sure if there was some others, thanks.


### 2025-06-06

**etan_status** 07:03
https://ethereum-magicians.org/t/eip-7773-glamsterdam-network-upgrade-meta-thread/21195/6?u=etan-status


### 2025-07-31

**robocopsgonemad** 20:45
the topic of SSZ on the EL has come up again, via EIP-7928. I don't think it is necessary for BAL, and I appreciate the desperation to get some kind of motion on updating the serialization of the EL.

**robocopsgonemad** 20:45
it's a big topic for discussion, it seems to die off because it is a lot of risk for questionable reward, but then it pops up now and again.

**robocopsgonemad** 20:47
generally i'm in favor of incremental techdebt payoff, but it is hard for me to imagine a world where we release partial serialization improvements incrementally as "ride along" EIPs in a series of hardforks. It becomes a 5 year mission.


### 2025-08-01

**_shemnon** 00:35
Do you think there is a world where we do one single sweeping migration from RLP to SSZ?

**_shemnon** 00:37
What's going to bite us is we keep adding new transaction formats for new random features, and the StableContainer/ProgressiveContainer are the way to go to make sure we don't have to add a new TX type every time there's a new execution feature we need like access lists, blobs, bring-your-own-state, etc. I'm not seeing an RLP solution that accepts that level of extensibility in the transaction definition. And TX features are not the only issue, what happens when we need to introduce new signature algorithms? L2s would love to add BLS sigs but the RLP setup is a solid barrier to progress.

**_shemnon** 00:38
So the options are big bang or incrementally (mostly through new features). Is there a third way I'm missing?  I don't want it to turn into "never SSZ"

**ajsutton** 00:41
Classic way of doing these kinds of migrations piecemeal is to use the new format for new stuff and convert at least one "old thing" per release. Takes a fair bit of discipline to always do that one conversion but if you can stick to it, you will eventually complete the process and not wind up stuck in the middle with weird tech debt forever.

**_shemnon** 00:44
I expect we will always have to support existing rlp transaction types, since the signature is over the rlp form.  But we can move p2p data such as headers and bodies over.

**ajsutton** 00:46
Yeah good point. I was thinking more about the situation of having some fields in a block by RLP and others SSZ (or similar).  Existing transaction types are indeed going to be pretty stuck on their current encoding.

**_shemnon** 00:48
But I intend to push for an ssz form the next time a new tx type shows up, so we can stop creating tx types.

**daniellehrner** 07:08
Personally I think I would never want a SSZ migration as headliner for the EL, because of the amount of work it would need to be a headliner. Piece by piece migration seems much more realistic, while doing more important headliners. Only downside of this approach is that we'll break a lot a libraries that interact with the RPC endpoints, because they will all need to do the same migration.

**_shemnon** 14:56
RPC is transient, not like a 100 year deposit contract and a pre-signed withdrawl transaction, so with proper notice we shouldn't feel bad breaking RPCs

**etan_status** 15:29
just because the signature is based on RLP doesn't mean that the transaction cannot be represented as SSZ on-chain (as part of the transactions-root). see 6404

**etan_status** 15:29
RPC endpoints consume JSON and don't verify against the roots. it doesn't break RPC

**_shemnon** 15:29
Correct, but to validate the hash it needs to be in RLP form.

**_shemnon** 15:30
In it's special no-signature-fields rlp form.

**_shemnon** 15:31
Splitting payload ffrom signature is one of the best features of the current SSZ transaction proposal, solves this ugly step.

**etan_status** 15:31
it solves it for new types, not for converted ones. but it's not additional work for ELs

**etan_status** 15:31
ELs already have an internal transaction object that they use, it doesn't have a canonical serialization

**etan_status** 15:32
RLP sighash is used to obtain the from address. that's the only use for that. it's not on-chain

**etan_status** 15:35
as part of BAL, I'd advise to at least base it on EIP-7916 / EIP-7495 progressive types to avoid breaking verifiers when the limits change or new access list kinds get added lateron..

ePBS could likewise be built on top of 7916 / 7495, to give rocketpool / lido / other apps consuming CL data forward compatibility, reducing the need for involving security council to deploy smart contract updates at forks that don't change semantics beside Merkle tree shape changes.

https://github.com/ethereum/consensus-specs/blob/master/ssz/simple-serialize.md#typing
progressive list is here today, I'll look in getting progerssive container in there as well. could be an initial scope for SSZification to get rid of the "we don't have mature SSZ libraries" argument (that argument was used for years, without any progress). then build BAL / ePBS on top of the new types.

**etan_status** 15:48
another thing that _could_ be done is a minimal form of SSZ where solely the hashes get updated initially.
but networking / db / rpc continue using whatever they currently use.
then, can add SSZ protocol on the side without needing further hard fork, and once it is widely adopted phase out the existing one, maybe initially with a rebroadcasting service that takes RLP transactions and rebroadcasts them on SSZ.
likewise, for RPC, could define a secondary binary rest RPC based on SSZ, and host it on top of JSON-RPC, and verifying clients (e.g. helios) would then just use the new one.
crucially, nothing except the hashes would need a hard fork


### 2025-08-18

**__flcl** 13:46
Stable container is not something outdated, right? Or progressive container is all we need in the future? Asking because I want to form the scope of modernizing of the current c# impl, that has only plain old containers, lists, vectors, unions for now. We need to add progressive container/progressive list/progressive union/stabler container?


### 2025-08-19

**etan_status** 16:16
ProgressiveList/ProgressiveBitlist are ready for implementation, not expecting big changes there (tests are available, too).

ProgressiveContainer/CompatibleUnion is an evolution of StableContainer/Profile, addressing feedback that has been collected since then:
- The fixed capacity [N] is gone; instead of a triangle shape with fixed size, it uses the progressive shape from the new lists. Likewise, instead of a Bitvector[N] mix-in, it is a ProgressiveBitlist mix-in. This reduces hash count and is more flexible, as N no longer needs to be properly sized
- Optionals are gone; especially in Go they were tricky to implement and made things complex
- CompatibleUnion is a more compact (especially when nested) serialization that can be used for conditional fields. Does not touch merkleization

https://pureth.guide/implementations-ssz/
I have added an implementation tracker here.

**__flcl** 18:19
Thanks, the implementation roadmap is definitely clear now!

**txtiger** 23:08
I am writing an EIP and have based it on EIP-6404, I was wondering if [this](https://eips.ethereum.org/EIPS/eip-7932) is the correct way to go about it.


### 2025-08-29

**treyzania** 15:13
Doing some archeology, when was StableContainer superseded by ProgressiveContainer?

**treyzania** 16:43
I see, it was june 30th https://github.com/ethereum/EIPs/commit/01fa73bba14cfaee77de3f954364f53c7180c3ac

But was this work happening somewhere else behind the scenes that I wasn't aware of?


### 2025-10-20

**etan_status** 19:47
here another reason why we need pureth....
[attachment: image.png]

**etan_status** 19:49
https://ethereum-magicians.org/t/eip-7495-ssz-progressivecontainer/15476 this is the most thorough changelog.

feedback was mostly happening offline (at the Pectra and Berlin Interop events, Devcon BK, in Cannes EthCc, via DMs, in SSZ telegram group), tried to summarize it / address it as good as possible.

**etan_status** 19:51
sorry I just saw that message now, originally requested a telegram bridge but I don't think it was ever set up for this channel

**etan_status** 19:53
meanwhile, the specs live in `ethereum/consensus-specs` (with thorough tests in `ethereum/consensus-spec-tests`) and a tracker on https://pureth.guide/implementations-ssz/


### 2025-10-21

**barnabasbusa** 05:06
Wouldn’t you still need to run a node to get the lightclient functionality in your wallet? Or how would pureth magically solve unavailable RPCs?

**etan_status** 07:33
pureth allows verification of the RPC responses (the helios style lightclient would live inside the wallet and verify). meaning you are no longer bound to a small number of trusted servers, but can use any public RPC that's out there. same goes for the things that currently need indexers. For example, raw eth_getLogs currently is quite unreliable / incomplete / slow to use, so even for basic use cases such as wallet history a trusted indexer is needed today. dropping the need to use trusted servers for basic use cases means backups are available

**barnabasbusa** 07:34
how can you not use any public rpc right now?

**barnabasbusa** 07:34
You can go to settings and change rpc endpoint manually

**barnabasbusa** 07:35
Wouldn't helios style lightclient also need to connect to those same public RPCs to be able to verify the proofs? 

So if lets assume all the public RPCs are hosted on AWS, you are still kinda fucked.

**potuz** 13:41
run your own node for mainnet!

**tersec** 13:46
gradually less feasible for some people as EIP-7870's requirements become more real. Not speaking for <@881905303011086387> here but this is why I view pureth as a scaling (meta) EIP precisely for that reason

**etan_status** 13:57
you need a trusted one, today's wallets don't verify anything that the RPC tells them

**etan_status** 13:57
No, with Helios you can connect to _any_ public RPC, not just trusted ones. That's the point of it!
And if AWS down, anyone can simply spin one up on Google Cloud, and then just point to that one (it cannot trick you into fake data)

However, Helios today is artificially limited by API inefficiencies (e.g., require download of multiple receipts to obtain gas_used etc), and incomplete data (e.g., logs are not feasible to verify, and are also incomplete regarding ETH transfers and staking rewards)

**etan_status** 13:58
and your own indexer? because even with the own node, it's not feasible to obtain a history of all ETH transfers pertaining to your wallet. you have to trace every single transaction for side effects using debug API to find out if someone sent you ETH with a SELFDESTRUCT/SENDALL in some tx (that's what the exchanges have to do to detect user deposits from certain smart contract wallets)

**potuz** 14:07
I was replying to your post with metamask. I do not need an indexer for my wallet

**etan_status** 14:21
if my bank would ask me to buy, run and maintain my own piece of hardware, and then still show me a balance that isn't _exactly_ the sum of all historical transfers in/out, it would freak me out quite a bit... but I guess, that prioritization differs for the various types of users


### 2025-11-04

**etan_status** 16:26
https://pureth.guide/glamsterdam/ Glamsterdam scope proposal from light client perspective

**txtiger** 18:34
<@881905303011086387> Does EIP-6404 (https://github.com/ethereum/EIPs/commit/c819006033b6b344fd87f86f64d982da311d1b80) now handle EIP-7932esk algorithms natively? If so would it be worth linking to 7932 for the algorithm registry and me moving EIP-7932 to be RLP-only, at least for the wrapper tx?

**etan_status** 21:18
true, 6404 advanced a bit into that direction, indeed (based on feedback from danno ferin)! It combines `algorithm_type`+ `signature_info` into a single `ProgressiveList[byte]` though. this could also be applied to existing transaction types (as in, anywhere where a signature is present, could just give it a different prefix). for signature algos that don't support something like ecrecover, one could also just put the pubkey into the signature as well (it's opaque after all). it's also possible to have sub-algo types (it doesn't have to be 1-byte prefix, can also be longer, if needed).

in your eip the 7932 `additional_signatures` probably should be a `ProgressiveList[AdditionalSignature]` to reduce hashcount at low signature counts (otherwise you end up hashing the full 256 capacity tree), and then just have `MAX_ADDITIONAL_INFO` as a validation rule. what is the usage here, is it for nested authorizations in 7702 transactions? if that's the case, with 6404 it's possible to just apply the algos to the inner signatures as well, rather than "overriding" them in a wrapper.

Also, applied feedback to move away from `identify_transaction_profile` to a SSZ CompatibleUnion.
The `assets/eip-6404` folder in EIPs repo contains some executable Python tests, btw (`convert_tests.py`), if you want to make sure the SSZ type actually works out.

btw in 7932 the `compute_ssz_sig_hash` in 7932 is actually pulling in 6493 as well (6404 initially only proposes a way to represent RLP txes as SSZ)

Regarding the actual registry, I think it makes sense to have it separate from 6404 so it can be maintained as a living doc. In case 6404 gets accepted, I guess 7932 would _become_ the registry EIP (as then we don't need RLP). Otherwise, EIP-7932 would be RLP-only, and EIP-6404 would have to find a way to represent it in the SSZ world.

**etan_status** 21:23
and yeah, 6493 needs a bump too (it's still based on the old identify_transaction_profile and is not updated for 7702 yet)

**etan_status** 21:28
One question I have is whether EIP-7932 has _extra_ functionality beyond what can be covered by the `ProgressiveList[byte]` style signatures

**etan_status** 21:28
Like, for the types

**etan_status** 21:29
I understand that it lays out fees, different address derivations and so on

**txtiger** 21:30
Thanks for the reply,

If we make 7932 transactions RLP only, we'd still have the `sigrecover` precompile, gas accounting mechanics, address recovery and the algorithm registry. 

I wanted to remove SSZ support, at least for the wrapper, because once SSZ becomes the prevalent TX type, and signatures are `ExecutionSignature`, `ExecutionSignatureAlgorithm` pairs. There wouldn't be any need for the wrapper anymore, so it would not make sense to keep it around. As we could just use the 7932 registry and the `secp256k1` algorithm that is already defined.

**txtiger** 21:32
There is also the ML-DSA draft which implements 7932 support: https://github.com/ethereum/EIPs/pull/10557/files#diff-788a7f8fe28526e767a1c2c716503f6e4bf565a4925dc3ba42964ffaf4d68a01R201

**etan_status** 21:33
Yeah, I think getting rid of the SSZ wrapper would be beneficial! While keeping the note that the RLP wrapper is only needed in a non-6404 world.

Is it possible to make the 7932 registry compatible with the 6404 impl? I think including the algorithm as a prefix into the signature is fine, there's not really a point in giving the algo its separate field (extra hash cost, and limited to uint8).

**etan_status** 21:33
Then can just link to the 7932 registry from 6404, as you proposed

**etan_status** 21:34
and sure, can change from 0x01 to 0xFF also. doesn't really matter

**txtiger** 21:36
As in the current `secp256k1` impl in 6404 would work with 7932?

**etan_status** 21:37
I mean more like, including `algorithm_type` as a prefix into `signature_info`, so that the entire signature is just an opaque blob rather than a pair of two things (of which `algorithm_type` is restricted to uint8)

**etan_status** 21:41
advantage is, could extend the registry with subtypes in the future, without breaking the data type schema

**txtiger** 21:43
That does seem like a better idea and is surprisingly not that much of a change

**etan_status** 21:44
What's your time zone? americas / europe+africa / middle east / far east?

**etan_status** 21:45
We could probably clean this up tomorrow, so that by the time teams submit their scope proposals on thursday it's clean

**etan_status** 21:46
I'll also bump 6493 to the latest specs (remove identify_transaction_profile and update for 7702)

**txtiger** 21:49
GMT. I have a WIP branch for 7932, this should fix the interop problem: https://github.com/ethereum/EIPs/commit/6a9d48c0be3f021c78fe47f3b886b2d836920e7a

**etan_status** 21:52
commit generally looks good to me (maybe the constants need a +1, or there is a len>0 check needed also)
UTC+1 for me. so yeah, I'll take a look tomorrow morning then, should leave us enough time to clean this up across the EIPs

**etan_status** 21:53
btw

**etan_status** 21:53
for LegacyTransaction, there is EIP-155 style which encodes the chain ID into the v field

**etan_status** 21:54
as you require 0 there, not sure if that's a problem

**etan_status** 21:54
anyway, this is much simpler in the SSZ world haha

**txtiger** 21:55
There was a reason I moved it to SSZ for a bit, but the 155 style was a headache to fix (cleanly) so the chain-id is also present in the wrapper TX.

**etan_status** 21:55
xD


### 2025-11-05

**_shemnon** 01:43
I think algo type should be a distinct field rather than a byte in a blob.  What if we have more than 55 types? (maybe not in 10 years, but plausable in 100 years)  going to 56 locks us into a 256 cap, and allowing a free int allows for smantic meanings in the nubmers, such as using FIPS numbers like 204 (0xcc) for MLDSA and doing <algo><security category> would make useful things like 2042, 2043, and 2045 for the three key strengths of MLDSA.  (And key strengths will easily chew up algos, apart from curves and whatever happens with zk standards)

**_shemnon** 01:46
Also a nit, primary signature sould be last.  when processing bytes linearly you calc the hash then have the hash ready for the signature. That's why some FIPs formats have salt before the signature fields in signatures like Falcon.

**txtiger** 07:27
If we’d have algorithm sub-types, we could have each algorithm handle those subtypes, this’ll leave it up to the algorithm to decide how to encode subtypes. Also, once we do get to the 256 cap, it wouldn’t be all that hard to implement something along the lines of a pseudo-algorithm for extending the algorithm space to a uint16 or greater.

**etan_status** 09:52
yeah, the point being, that _changing_  a field to suddenly mean something else is breaking. so, just packing it into the ProgressiveByteList leaves open this design space. like, if we define it as a uint8, the reality will be that this will eventually become some magic, that then indicates that another location should be examined for more distinguishing factors xD

**etan_status** 09:53
but yeah, numbering scheme is obviously open. could also do a 3 byte fips/secp/256k1 prefix, many options

**etan_status** 13:02
https://github.com/ethereum/EIPs/pull/10720 have moved the signature _outside_ the union as well. This should make live easier for 7932, I guess?

**etan_status** 13:03
also means, signature now covers the union selector

**etan_status** 13:10
makes more sense, overall, as this cleanly separates the tx data from the signature

**txtiger** 13:11
It would make life significantly easier for SSZ <-> 7932 interaction and is a lot cleaner.

I have a draft PR for some of the 7932 tweaks readyish https://github.com/ethereum/EIPs/pull/10721#issuecomment-3491103680

**etan_status** 13:12
OK, taking this one in. and then also doing 6493 as followup

**etan_status** 13:30
https://github.com/ethereum/EIPs/pull/10722 this one is the bump for 6493 to support the progressivecontainer and setcode transaction

**txtiger** 13:33
Do you think a formal registry definition would be a good idea? I.e. ‘dict[uint8,…..]’ like in 6404.

**etan_status** 13:34
if it's concise. executable code is good for testing, and avoids ambiguity. but it shouldn't be an elaborate framework that distracts from the relevant parts of the EIP

**etan_status** 13:35
tricky thing of setcode is that authorizations are a bit like.. nested transactions, so the combo of an SSZ transaction that contains a converted RLP authorization also exists xD but it's kinda straight-forward

**etan_status** 13:42
have looked at it / commented

**etan_status** 13:48
structure-wise, maybe the registry first, and the RLP wrapper below (as an option, if 6404 doesn't make the race)

**txtiger** 14:22
Thanks for the comments, I am sort of stumped with EIP-155 as drafting an exception specifically for it seems wrong and it is somewhat useless when wrapped because of the chain id in the wrapper.

**etan_status** 14:24
if this is only relevant in the RLP case but not SSZ, maybe fine to just sketch it out and leave it as an open question

**txtiger** 14:28
I’ll leave it as an open question as the v override only affects the RLP wrapper. 

The SSZ world is so much simpler.

**etan_status** 16:11
anyway, feel free to make a PR that bumps 6404 to link to the registry, when it's ready. the entire secp256 section can probably be moved over, cleaning up 6404 to be focused on just the transactions and nothing else

**txtiger** 17:13
I'll make a PR when it is done

**samyxandy** 20:35
this seems to be better but like the origin form where we had 2 unions with one outer union holding the rlp signature stuff one for ssz seems best 
and that was also compatible with the new ones

**etan_status** 20:46
with ProgressiveList[byte] no need for a union on signatures, it's semantically the same but uses fewer hashes

**etan_status** 20:46
it's secp256k1 sig btw, the native SSZ sig in 6493 uses the same. only compute_sig_hash differs

**samyxandy** 20:47
ah yes
progressivelist[byte] would solve the signature ambiguity

**samyxandy** 20:47
ill try to get my fork bumped to latest 6404 and 6466 version b4 devconnect for the demo

**etan_status** 21:16
test vectors https://github.com/ethereum/EIPs/blob/master/assets/eip-6404/convert_tests.py

**samyxandy** 21:31
Thnx !
I had a look into these and have been working on a branch different than the one I have a pr at Nim-eth for

**etan_status** 22:29
https://github.com/ethereum/pm/issues/1781#issuecomment-3493852905


### 2025-11-07

**txtiger** 18:08
Question about EIP-6406, I see that the transaction signature hash is calculated with `hash_tree_root` of the payload, is this the same for the `authorization_list` entries?

**etan_status** 18:12
6404 is only about a new hashing of existing RLP transactions as part of transactions_root, so that clients don't have to change their database schemes, networking etc. For these old RLP transactions, the signing hash cannot be changed. You can find conversion examples in https://github.com/ethereum/EIPs/blob/master/assets/eip-6404/convert_tests.py

6493 describes a native signature hash, for how this would look for native SSZ transactions.
and yes, it is based on a hash_tree_root of payload (with an extra domain mix-in for separation)

**etan_status** 18:13
like. 6404 defines a new transactions_root, and 6493 then expands on top of that 🙂

**etan_status** 18:14
[attachment: image.png]

**etan_status** 18:14
this would be for `SszTransactionPayload` / `SszAuthorizationPayload` which originated in native SSZ (as in, these were not converted from RLP)

**etan_status** 18:14
bc for RLP converted ones, we cannot change how they were historically signed

**txtiger** 18:15
Ah, ok. That makes more sense,

**txtiger** 18:23
I may use a pseudo-function e.g. `calculate_signature_hash` with a note about each signature hash being defined per EIP.

From a migrations standpoint, the EIP-7932 RLP wrapper would need to be unwrapped if converted to SSZ and vice versa (unless the transaction is 100% secp256k1 where it can be represented in unwrapped form).

**etan_status** 18:37
https://github.com/ethereum/EIPs/blob/master/assets/eip-6404/tx_hashes.py#L135 yeah see here

**txtiger** 18:40
This is helpful, thank you

**etan_status** 20:13
Yeah, like, there are a handful of legacy cases which need to be handled explicitly. and then there's the new, native 6493 stuff which should be clean.
Back when I originally started these EIPs was before set code and before blobs, possibly even before fee market 😅  
with every additional RLP infestation, it just adds on to the tech debt. it's still correct to get rid of it going forward.

**txtiger** 20:14
Pureth has been kicked down the curb since its inception

**etan_status** 20:15
I mean, it continued to improve. It's just not the top priority while scaling is pressing. So, let's do BAL in G* and then new chance in H* 🙂

**etan_status** 20:16
<@1045702044524236860> actually implemented the SSZ conversion for transaction as part of EPF; if you want to test in a real kurtosis, reach out to him

**samyxandy** 20:20
The main problem seems to be the lack of production ssz libs within the els

**samyxandy** 20:20
that causes the pushback from them towards this 
"not ssz now" narative in the acde

**txtiger** 20:21
Hopefully we can get 6404 into H*.

If 7932 and 6404 are included together, there'd be no point of the backwards compatible wrapper. So it may be a better idea to narrow down EIP-7932 into just the precompile + registry. Should also reduce a **load** of implementation complexity.

**etan_status** 20:23
yeah, given that 7932 also didn't seem to make it in G*, maybe better to just build it on top of 6404

**samyxandy** 20:23
we will defo push for it 
will be working on the specs + el tests after devconnect

**samyxandy** 20:23
to make a stronger case for it

**etan_status** 20:24
<@1045702044524236860> maybe we could do a branch with native SSZ storage in the DB. then it's possible to do measurements of eth_getTransactionReceipt with an RLP based DB, vs an SSZ based DB.

**etan_status** 20:25
the 6404/6466 based DB should be much faster as there are fewer DB lookups involved to piece together the response

**etan_status** 20:25
there's still the conversion to JSON, but that's the same for RLP

**samyxandy** 20:26
can defo look into it 
am a bit comfortable with the db but will need to look into coredb and aristro together a bit more

**etan_status** 20:26
I mean, just on a branch, not on mainline

**samyxandy** 20:26
like with our demo the rlp <-> ssz is a computational overload we have with the current demo

**samyxandy** 20:27
yeah seems like a good thing to work upon 
this was in my original scope for pureth lmao

**etan_status** 20:27
that's a different overhead though. it's a cost paid once on block validation, and is negligible compared to signature validation operations.
vs a cost that is paid on every single RPC call

**etan_status** 20:28
with SSZ DB, you'll have to convert back to RLP for devp2p though xD however, tha't s just for syncing anyway, which is not performance critical anyway

**samyxandy** 20:31
everywher
[attachment: 30f2oa_V1.jpg]

**samyxandy** 20:32
couldnt find a good rlp pic xd

**etan_status** 20:32
having it as precompile + registry would also de-clutter 6404 a bit. it's quite a long EIP for what it does

**txtiger** 20:39
It'd remove a large chunk of the `Signatures` section, it also has made EIP-7932 *slightly* smaller:
[attachment: image.png]

**etan_status** 20:41
regarding "computational overhead", it shouldn't be much.

Today, every transaction gets hashed at least 5 times.
1. To compute the sighash
2. To compute the RPC txhash
3. To put it into MPT (it has a little prefix, so what goes into the tree is not txhash)
4. In SSZ ExecutionPayload transactions, for hash_tree_root
5. In libp2p, for the message ID

On top of that, it gets converted to ASCII hex-string and then sent via JSON on engine. Then wrapped in an SSZ ByteList.

So, while the current conversion is annoying to do code-wise, it should be insignificant.
Computationally expensive are large number of hashes (thousands or more), then signature checks, and then ZK proofs.
So, as long as it's just arranging some bytes in slightly different ways, and then doing a hash_tree_root on it, it's fine.
Would still be good to have measurements though, you can use `let startTick = Moment.now()` and then `let endTick = Moment.now()` and then print `endTick - startTick` into a nim-metrics histogram.

**etan_status** 20:41
yeah, sounds good to me

**samyxandy** 20:57
thanks for the info 
the endtick -starttick is defo useful and will be doing that !

**samyxandy** 20:58
The computation expensive part lies at the hashes and the constantine port was for that effort but it turned out to be a regression 😂

**etan_status** 22:11
nim-ssz-serialization uses hashtree not constantine

**samyxandy** 22:24
Nah the rlp parts 
There was a pr to switch to Constantine for the hasher


### 2025-11-08

**potuz** 00:45
It's not ELs, this specific problem is  just golang and in particular just geth. Geth doesn't like the library Prysm uses, we understand, we have to maintain our own fork and have started a different library ourselves. But Peter also wrote his own and that seems to be abandoned. In other circumstances I would advice champions to just write the library for geth, but the problem is in this case that everyone has their own taste on these kinds of libraries. You can literally write a very fast and compliant ssz library in less an 3 days (<https://github.com/OffchainLabs/sszpp>) but for a client with ten developers you'll probably need ten different libraries, one for each one of them

**samyxandy** 13:08
Yeah 
thanks for that info 
the problem has been geth and its unwillingness to get ssz into the el which is bcoz they dont have a ssz lib they like (with peters being abandoned )
and repeating what you said 
"with ten developers you'll probably need ten different libraries" will also be a problem with csharp and nethermind  
they had 
https://github.com/NethermindEth/cortex-ssz
but its abandoned too
we would need an effort from the el teams to get ssz libs they like and will be willing to use moving forward

**_shemnon** 18:37
Justin from Besu also spoke against SSZ in the last call, so it's not as simple as one or two devs on the geth team.

**_shemnon** 18:40
SSZ touches almost everything, so there really needs to be a high level of reward.

**potuz** 20:22
I did not say that the geth team is the only opposed. Neither am I advocating for this in this fork, I understand that scoping is complicated and the fork is already a bit large. I only contested the EL"s" with respect to the sentence on production libraries: there's one client that lacks one (I'm pretty sure Erigon will do the same thing they did with Caplin).

**_shemnon** 20:35
I wanted to make it clear that the library isn't the only stopper, and if that truly was the case pushing it through over that objection would be viable.  But the number of places SSZ touches is very high, and I am of the opinion it's too high risk in a release where there is talk of substantial to total gas schedule alterations in the EVM.

**_shemnon** 20:39
If a SSZ transition happens I think the most likely place it would succeed is paired with zkEVM block production and validation.  Stand alone this would be a maybe given the effort/reward but paired with any other substantial work other than the zkevm changes I would be surprised if it got scheduled.

**_shemnon** 20:42
Does SSZ encoding make zk easier or harder?  That's a critical open question.


### 2025-11-09

**sky.cactus** 04:43
Just going to drop this here as it is relevant to current conversation: https://discord.com/channels/595666850260713488/688075293562503241/1403015813363011686


### 2025-11-10

**etan_status** 00:57
for "encoding", you can do that however you want. it's only the hashing that matters. it's also only about transactions / receipts / logs / headers, not about state or evm

**etan_status** 01:00
like, tree-hash vs linear hash. the current 6404+6466 proposal does that, but doesn't immediately affect storage, networking, or databases, api or engine.
I agree, though, that a more focused SSZ transition in the EL around H* (after the immediate scaling prio is done) makes more sense (https://pureth.guide/glamsterdam/).
it should be done _before_ native transactions on lean, as they need a canonical transaction format for that.
it should also be done _before_ adding any new transaction types / new signature types / hash kinds etc.
G* doesn't seem to add relevant work to SSZ so far, so doing SSZ in H* doesn't increase scope


### 2025-11-12

**txtiger** 10:55
I have drafted an update to EIP-6404 https://github.com/ethereum/EIPs/pull/10755#issuecomment-3506698742 . It is still a draft as there are still some things I am ironing out.


### 2025-11-21

**etan_status** 13:17
I should be able to give this a proper review today or tomorrow / can also meet around devconnect

**txtiger** 13:25
Sadly, I couldn’t make it to devconnect. Anyway, this is not huge priority because so many people are there. It’s a big refactor and contains a lot of changes, so I am planning to leave it for a while.

**etan_status** 13:54
can you invite me to your repo so I can commit updated tests on the branch?

**txtiger** 14:17
Done


### 2025-11-26

**etan_status** 21:27
Updated the tests serialization / hashing. there is one test that fails `    assert tx_data.gas >= calculate_base_gas_usage(tx)` if you run it

**etan_status** 21:28
so I guess there's still something wrong somewhere

**etan_status** 21:28
<@735470118577897474> if you need to regenerate, just put

```python
    assert tx.payload.selector() == test.tx_payload_selector
    print(tx.encode_bytes().hex())     # <-- 
    assert tx.encode_bytes() == test.ssz_tx_bytes

    assert compute_sig_hash(tx) == test.sig_hash
    assert compute_tx_hash(tx) == test.rlp_tx_hash
    print(tx.hash_tree_root().hex())   # <-- 
    assert tx.hash_tree_root() == test.ssz_tx_root
```

the two prints here, into `convert_tests.py`, then copy paste the values into the test case and see whether it makes sense

**txtiger** 21:32
Ok, thanks for the info.

Regarding the failed test case, it seems there is a test case with a gas limit of `5`... The original tests did not check if gas was valid, so this may be the cause of the issue

**etan_status** 21:39
yeah, have commented in the EIP.
generally, as long as it could be included in a payload in theory it should work. but I'm not sure if a tx with such a low gas limit is even acceptable into any payload (even if force included by the builder). would have to look up if there is a minimum gas that is required to even start execution (and then running into out-of-gas error)

**etan_status** 21:43
sorry for the slow processing on this one. devconnect was quite busy

**etan_status** 21:44
regarding the gas check, maybe another one to move out?

**etan_status** 21:44
like, separate it from structural valiation

**txtiger** 21:46
Should it be a completely separate function then? e.g. `calculate_transaction_intrinsic_gas(tx) -> int`

**etan_status** 21:48
I think that would be cleanest

**etan_status** 21:48
Like, the test case shouldn't just fail because we move some portion into another EIP xD

**etan_status** 21:49
and also, in STEEL tests, there are a couple synthetic tests that have valid form but also not enough gas etc

**txtiger** 21:50
That makes sense, I don't think the STEEL team would like it if we broke half their test cases.

**etan_status** 21:58
it's only a handful, if I recall correctly

**etan_status** 21:58
but yeah, splitting it makes it cleaner 🙂

**txtiger** 21:59
Luckily, I had the code already pretty separate so it was as simple as remove / rework a couple lines; https://github.com/ethereum/EIPs/pull/10755/commits/e1e85bea252e6fa19ca6433f6a0213e078644f0e

**etan_status** 22:03
thanks!

**etan_status** 22:04
yeah tests are green 🙂

**etan_status** 22:04
alright, you can mark it as ready for review and I'll give it a +1

**etan_status** 22:05
the TX_BASE_FEE can be figured out lateron

**txtiger** 22:06
Nice, I'll mark it ready

**etan_status** 22:08
approved it, thanks for the contribution!

**txtiger** 22:12
Awesome, it was my pleasure to contribute.


### 2025-12-02

**txtiger** 19:56
The python registry is now in EIP-7932, [so we can safely remove the copy from 6404](https://github.com/ethereum/EIPs/pull/10865).

~~Also, for some odd reason, the PR is waiting on editor consensus, not author consensus. So I don't know whether it'll let you approve it.~~ Fixed


### 2025-12-11

**etan_status** 15:18
implementation complexity on 7688: https://github.com/user-attachments/files/24103859/7688.pdf (last page)


### 2025-12-12

**pk910** 12:43
I've been implementing the progressive types into my dynamic-ssz library. 
The core progressive merkelize code is just about 150 additional lines, so not utterly complex, but it's the part that needs to be properly tested before use.


Bigger part of the change is to hook it up, how to mark structs and lists as "progressive",  how to mark inactive fields,  etc. 
That's not complex,  but might break on a logical level as we're overloading base types with multiple variants. (Like a container or list can now be progressive or "normal").
That's not really something that needs to be audited, but can be hard for ssz libs to implement "nice" solutions.

I think we're a bit stuck in a loop.  SSZ libs won't implement it as long as it's not needed, but it's too complex to implement, audit, test & hook it up into the client with all the related beacon type changes in the timeframe of one fork - especially if it's already packed with complex changes like epbs..
Not sure how to break that loop. it might help to commit to it that it will come in fork n+2 (`h*`), so ssz libs have enough time to get ready till `h*` implementation phase?

**barnabasbusa** 12:54
We just CFI-ed the EIP, which means SSZ libs have a clear signal to start implement these changes ASAP. 

If the ssz libs won't implement the changes even after a CFI, then they won't certainly touch it for n+2 forks. I don't think there is much more we can do to signal to ssz libs to implement the change NOW. 

So I'd call on every ssz lib to get the changes in and start testing right now. If it seems unreasonable within the timeframe, then we can always push it to the next fork, but I wouldn't start with the mentality to lets not even try for glamsterdam, because then we for sure won't have it.

**pk910** 12:55
I've not intended to exclude it from `g*`  😄
I'd like to have it in `g*`,  but I do see the problem with missing support in SSZ libs to start with..
So yea, if we can make SSZ libs start moving NOW, that would be awesome

**etan_status** 14:54
regarding testing, 7688 has only changes to merkleization, not to serialization, so the network / DB formats stay unchanged.
prog-lists don't have a max capacity with the new hash tree shape; they just grow to whatever size is actually needed, so capacity checks are now explicit rules. added spec tests for each. spec PR is here: https://github.com/ethereum/consensus-specs/pull/4630

there's 1 open feedback about whether to keep the progressive shape left-heavy (current) or change it to right-heavy.
- left-heavy is a bit simpler for multi-proofs, DFS iteration hits deeper tree firsts allows for so a simple algo that remembers a single intermediate hash and keeps mixing in hashes from the right across all data types
- right-heavy is a bit simpler for incremental tree construction, as the left side of the tree can be fully frozen / summarized, so same strategy can be reused across both the "stem" of fully finished trees, and also the latest tree still under construction.

so far, got 1 voice for both left/right, plus 2 that are neutral. if there's more support for right-heavy, will do that change after the holidays as top prio. this doesn't interfere with "implement these changes asap" (annotations etc don't change), but changing hashes to right-heavy would need to be done in a coordinated fashion. as new impls are made, post thoughts about left vs right. that's the only Q still open.

<@755590043632140352> <@1035747431461167125> I'll look into light client spec bump for gloas once #4630 is in (so I don't have to do it twice).

**potuz** 14:56
I think you may want to wait a bit on gloas, <@592004585506340885> is working on a rather big PR to change the status of builders to be non-validators. This will be a big change on the spec so probably better if you wait on a decision on that.


### 2026-01-06

**etan_status** 10:49
Received EIP-7916 feedback where some people slightly prefer changing to the Merkle tree layout in the right picture (while others slightly prefer staying on the left).

Arguments for left:
- Easier implementation, as standard left-to-right DFS iteration visits deeper branches first. O(1) memory instead of O(log(N)), or simpler algo. Also easier formulas for handling gindices.

Arguments for right:
- Later list indices are assigned a gindex further right in the tree than earlier list indices. Maybe makes incremental building (e.g., deposit contract snapshot style) a bit easier.

Same for both:
- Hash count is the same. Proof size is the same.

I'm fine with either, but will lock it down by end of week so that implementation effort doesn't get derailed.
[attachment: telegram-cloud-photo-size-4-5970013153309428683-y.jpg]


### 2026-01-08

**etan_status** 14:00
Have rebased on v1.7.0-a.0 which seems to include such changes, any further blockers or okay to proceed with 7688 progressivelist changes?
- https://github.com/ethereum/consensus-specs/pull/4630

**__flcl** 14:54
Suppose I want to analyze SSZ data that comes from RPC as binary stream and need human readable form of it. Is there any format for schema that RPC can provide along with the data?

**etan_status** 15:22
SSZ does not currently define a transmissible schema, and also uses consensus-fork-specific data structures

**etan_status** 15:23
i.e., client needs to know what to expect. server only tells them the consensus-fork that's being used (via HTTP header)

**etan_status** 16:47
From ACDC discussion, CFI non-headliners (e.g., 7688) can be merged after the headliner (ePBS) is stable on devnets. Will keep rebasing it until that is the case.


### 2026-01-14

**pk910** 09:35
Heya <@881905303011086387>,
Is there any update on this?  Has it been included or not? 🙂

I'm slightly preferring the right side, it retains the order of items and avoids a copy operation for each level in my implementation - but it's really marginal and I don't think it'll be noticeable performance wise.

I'm more worried about still changing the specs. It should really be frozen at some point.
It slready takes way too long to get the current version implemented by libs. Keep changing the specs is probably not helpful for this 😉

**etan_status** 10:16
Decision at ACDC was to give it 1 week to see if there are strong objections to the right side, and otherwise go with the right one. That's 1 more day.
7688 can move on after headliner (ePBS + BAL) is stable on devnets.

**etan_status** 10:17
- https://github.com/ethereum/EIPs/pull/11032/files
- https://github.com/ethereum/remerkleable/pull/16/files
- https://github.com/ethereum/consensus-specs/pull/4813/files
already prepared 🙂


### 2026-01-15

**etan_status** 08:46
Alright, included. Hoping that 7688 can advance soon, too...

**jtraglia** 17:59
The latter two have been merged!

**jtraglia** 17:59
Actually all have been merged. Nice.

**barnabasbusa** 20:58
is 7688 now considered to be stable spec?

**barnabasbusa** 20:59
can lib devs really get to work now?


### 2026-01-16

**etan_status** 09:12
they weren't blocked before


### 2026-02-03

**txtiger** 13:09
After reading though https://pureth.guide/heka is there any reason why the transaction revamp wants EIP-7932 without the precompile? I feel like that’d break EVM native functionality like ERC20 authorisations.


### 2026-03-11

**inspector.butters** 16:37
<@881905303011086387> are there ssz_static spec tests for progressive container? I want to test my merkleization against some beacon states.


### 2026-04-13

**matthewkeil** 15:01
Execution Engine SSZ


### 2026-05-20

**etan_status** 14:06
https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4352744403


### 2026-06-11

**mac_l** 06:44
<@881905303011086387> We've got a Lighthouse branch running EIP-7688 here. You can find the docker image/kurtosis config in the PR body as well. Should be good to go as is but let me know if you run into any issues
https://github.com/sigp/lighthouse/pull/9450

**etan_status** 07:47
Confirmed it to work 🤘 Have synced your branch into the kurtosis: https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436
Awesome work! Thanks a ton ☺️
[attachment: image.png]


### 2026-06-15

**barnabasbusa** 15:23
<@360491619402776577> this gud?

**mariusvanderwijden** 15:24
Okay

**mariusvanderwijden** 15:24
<@543071464212004864> we can use this channel to talk about rest-ssz. I will unmute it

**mariusvanderwijden** 19:36
<@583892532644151312> it was an oversight, I will update it soon


### 2026-06-16

**barnabasbusa** 08:08
So the geth we're running (mariusvanderwijden-ssz-engine-api, commit 85445ac, the latest published) advertises SSZ for amsterdam only. Earlier forks aren't in supported_forks, so consensoor has nothing to negotiate for fulu and stays on JSON-RPC there — exactly as observed.

**barnabasbusa** 08:08
I'm trying to test the branch but only seems to support amsterdam, but amsterdam is not properly implemented yet in geth

**mariusvanderwijden** 08:47
Lol sorry, will fix

**mariusvanderwijden** 08:53
Fixed, the routes were implemented, just not advertised

**junsong_eth** 08:55
yeah just had a same problem while interoping. My current local setup starts from Fusaka

**barnabasbusa** 10:23
you now stopped advertising ams? 
lol

**mariusvanderwijden** 10:25
yes, because its not done in that branch

**barnabasbusa** 10:26
ok will test fulu and pre fulu only then

**barnabasbusa** 10:44
```
INFO[2026-06-16T10:43:30Z] RESPONSE #16: [h2c] POST /engine/v2/osaka/forkchoice → engine_forkchoiceUpdated[osaka]  duration_ms=0 length=47 status=400 type=json
{
  "type": "/engine-api/errors/unsupported-fork"
}
```

**barnabasbusa** 10:47
```
  When he added earlier-fork support, he updated three things but forgot a fourth:
  - ✅ capabilities.go — now advertises ["paris","shanghai","cancun","prague","osaka"]
  - ✅ forkmap.go (ForkFor) — maps all of paris→amsterdam correctly
  - ✅ bodies.go — resolveFork(w, fork, forks.Paris) ← correctly lowered to Paris
  - ❌ forkchoice.go, payloads.go, get_payload.go — still resolveFork(w, fork, forks.Amsterdam)

```

**barnabasbusa** 10:47
your claude is running out of credits ?

**barnabasbusa** 10:48
or trying to hand code like a caveman?

**barnabasbusa** 11:09
`This is a textbook half-landed WIP PR` 😂

**barnabasbusa** 11:10
claude ain't happy

**mariusvanderwijden** 11:24
:(

**barnabasbusa** 11:27
the prysm branch seems to be hidden behind a flag ?

**junsong_eth** 11:57
You should use this flag: --engine-ssz-http for beacon node

**barnabasbusa** 11:58
yup testing with that already

**barnabasbusa** 11:58
there seems to be some more issues with geth than I initially thought


### 2026-06-17

**mariusvanderwijden** 06:36
<@412614104222531604> fixed, sorry

**mariusvanderwijden** 06:36
Its fully vibed, so I expect a bunch of issues

**mariusvanderwijden** 06:37
Again this is NOT a priority. Amsterdam takes prio over this

**tersec** 06:37
Claude doesn't like Claude's work

**lukaszrozmej** 08:26
<@360491619402776577> does the spec handle all the needed forks?

**mariusvanderwijden** 08:26
No

**mariusvanderwijden** 08:26
I will update the spec

**lukaszrozmej** 08:27
please do, I want to finish this

**mariusvanderwijden** 08:38
Why?

**mariusvanderwijden** 09:00
Okay fixed

**lukaszrozmej** 11:05
because I don't like to leave things hanging

**lukaszrozmej** 11:06
finish and move on


### 2026-06-18

**razorclients** 17:25
The first SSZ Engine API breakout call is Next Friday!

Fri, Jun 26 | 13:00 UTC (<t:1782478800:F>)

We'll discuss specification, implementation, and testing of the REST-SSZ Engine API, with status updates from the team

Agenda: <https://github.com/ethereum/pm/issues/2132>
Meeting Link: [Zoom](<https://ethereumfoundation.zoom.us/j/86111351882?pwd=k0fTLCL3yR6ebh5k0v6tTeVlbHEb9c.1>)

**0xchronos** 20:20
anyone can join this right?

**razorclients** 20:23
Yes ser 
protocol calls are open to all


### 2026-06-22

**soubhiksmp77** 11:24
<@543071464212004864> does prysm rest ssz engine api has support for post fulu?

**junsong_eth** 13:25
Yes.


### 2026-06-25

**__kasey__** 15:16
<@504202741933932544> re attestations at the fork for 7688, the serialization doesn't change for progressive containers, and so for the most part this should just be a matter of converting/casting values when integrated into a container that needs to merkleize them as progressive. I'm just checking to see if I missed any other nuances there.

**tbenr** 15:18
yes i did the conversion, not tested yet 🙂

**pk910** 15:18
rel 7688:
Is `BeaconState.historical_summaries` still expected to be a List? all other Lists were converted to ProgressiveLists

**__kasey__** 15:18
Different topic: I think one of the bigger bug risks with 7688 is moving to checking list bounds in STF rather than enforcing in types (which naturally rejects oversized values at unmarshaling time). I'm considering integrating those validations directly into unmarshaling so we still get that protection at the edge.

**tbenr** 15:20
another thing i want to see is the rebuilding of participation lists list->progressiveList at state upgrade.. and how we are good int the mutable progressive list. I don't remember ATM.

**etan_status** 15:48
the limits are in the presets file 🙂
[attachment: image.png]

**etan_status** 15:49
currently they are. but if there is consensus I'm also open to mark them progressive, don't want to block on this, though.

https://eips.ethereum.org/EIPS/eip-7688#history-accumulators
> `historical_roots` and `historical_summaries` are deliberately kept as `List` types. `historical_roots` has been frozen since Capella, and `historical_summaries` is actively used by verifiers proving against its `hash_tree_root`; converting either of them now would add churn or break verifiers without sufficient benefit. A future EIP can address both, potentially consolidating them into a single accumulator alongside related cleanups.

**etan_status** 15:51
it's just a typecast. same serialization / same limits as before

**etan_status** 15:54
yeah, the fork transition block will need measurements. right now, that's an open detail I don't have an answer for. maybe one of the devnets could be run with a large validator set (1M+) to mimic mainnet. a simple approach could be to temporarily hold two copies and maintain both in the epochs leading to the fork transition, and then drop that code again when gloas finalizes.

**tbenr** 16:09
once i complete the first round, i'll fake a transition from mainnet or hoodi and check

**tbenr** 16:12
well it is not a cast for us, we really need to wrap the bits into a new type.

**etan_status** 16:14
yeah, I would be curious about the numbers on the validators list especially

**tbenr** 17:48
i can interop with nimbus! but lodestart forks

**tbenr** 17:55
so 2 forks: lodestar and lighthouse agree, teku and nimbus agree
[attachment: image.png]

**tbenr** 17:57
can I assume etan's nimbus is right 🙂 ? I'm also passing ssz reftests.

**etan_status** 20:08
I think lodestar is not yet updated to alpha.11 <@534934855113506836>

**etan_status** 20:09
what's your branch? can add it to the kurtosis

**tbenr** 20:10
Still local, I'll push it tomorrow


### 2026-06-26

**nc1234** 00:08
Our eip-7688 branch is still on alpha.8. Need to merge alpha.11 into unstable before updating this branch.

**razorclients** 07:39
The first SSZ Engine API breakout call is today!
Fri, Jun 26 | 13:00 UTC (<t:1782478800:F>)

Agenda: <https://github.com/ethereum/pm/issues/2132>
Meeting Link: [Zoom](<https://ethereumfoundation.zoom.us/j/86111351882?pwd=k0fTLCL3yR6ebh5k0v6tTeVlbHEb9c.1>)

**mac_l** 09:13
Same with Lighthouse, we haven't merged alpha.11 quite yet

**tbenr** 13:16
<@412614104222531604> 
is there a way to add new config params from the kurtosis yaml scenario?

I implemented the new params and we are a bit strict.


```The specified network configuration had missing or invalid values for constants MAX_SIGNED_BEACON_BLOCK_SIZE, MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE, MAX_DATA_COLUMN_SIDECAR_SIZE, MAX_ATTESTER_SLASHING_SIZE, MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE```

**etan_status** 13:21
it's preset not config though

**tbenr** 13:21
mmm right

**tbenr** 13:21
let me check

**tbenr** 13:30
ok all good, sorry for the noise 🙂

**razorclients** 13:53
The following discussions were taken during the call

- Moving the fork into the header and out of the url
- Moving from engine/v2/ down to engine/v1/
- having both json and ssz co-existing and gradually making it compulsory past a certain fork per say 
- clients can start shipping this as fast as they want with a flag 
- after the fork beyond which it becomes compulosry json-engine rpc is retired
- /engine/vx/{fork}/payloads/witness would be the way to go for <https://github.com/ethereum/execution-apis/pull/773>
- progressive will not be used for now.when 7688 is sfi-ed,we can rework to make the design using progressives
- no specific devnet for this,can be added to the glamsterdam devnets and the flags can be enabled


unanswered questions/differed

- <https://github.com/ethereum/execution-apis/pull/793#issuecomment-4454204579>
- <https://github.com/ethereum/execution-apis/pull/793#discussion_r3435225563>


would request the client teams who havnt reviewed <https://github.com/ethereum/execution-apis/pull/793> to do so as it would be the single source of truth 🙂

**barnabasbusa** 13:55
thanks for organizing it

**razorclients** 13:55
the pleasure is mine 😉

**tbenr** 15:41
7688 state upgrade

**tbenr** 15:49
7688 teku alpha11 compatible image:
  `ethpandaops/teku:tbenr-progressive_ssz_gloas_testing`

**barnabasbusa** 17:37
wanna call it teku:glamsterdam-devnet-7?

**tbenr** 17:38
Later yes

**barnabasbusa** 17:38
we have ethpandaops/dora:glamsterdam-devnet-7 image

**etan_status** 20:50
7688 is being included in devnet-7, btw. you'll need progressives if you want to run ssz-engine on that devnet with 200M gas deposit reqs

**etan_status** 20:52
https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436
thanks, have added it to the kurtosis

**etan_status** 21:01
does it need extra flags? I'm getting an error:
>   == SERVICE 'cl-4-teku-nethermind' LOGS ===================================
>   Unknown option: '--Xp2p-quic-port=9001'

**tbenr** 21:06
This is a <@412614104222531604>  problem 🙂

**etan_status** 21:14
https://github.com/ethpandaops/ethereum-package/pull/1442

**etan_status** 21:22
ok it works 🙂 just missing the alpha.11 updates from lighthouse / lodestar, and the prysm / grandine impls
[attachment: image.png]

**barnabasbusa** 21:41
yeah this is kinda tricky as new branches have the new flag old ones have the old. Would be good if you guys did a bit of an overlap where the experimental and non experimental flag is both working. cc <@504202741933932544>

**etan_status** 22:06
re SSZ engine, if you want a more proper one, <@449019668296892420> has some ideas on syncing additional branches (right now not possible), monitoring sync progress vs unavailable states (right now indistinguishable) etc, and then there's also the 7807 thing that makes block_hash == hash_tree_root so that CL can do validations autonomously and no logner needs the EL to optimistically sync (i.e., the nimbus behaviour where we just load the nimbus-EL library into the cl and do kzg and block hash validation locally if the EL is under maintenance). and then there's also the time of check / time of use bug which makes exchangeCapabilities kinda meh, because there may be EL upgrades/downgrades between requests, or an EL multiplexer may choose a different EL as one goes under maintenance.

**tbenr** 22:13
we don't normally care about breaking experimental flags (and you don't normally rush into adding them in kurtosis 🙂 ) this has been a pretty rare circumstance imo

**etan_status** 23:39
thanks to <@808969530608451584> we got genesis tools updated for 7688 as well. can test by fetching latest kurtosis from here:
https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436
then change `gloas_fork_epoch` to `0` in the kurtosis.

right now, I can load it fine in nimbus, but the others seem to fail to load that genesis state

- teku fails to load the 7688 genesis <@504202741933932544>  (see screenshot, your exceptiosn are too long for discord)

- lighthouse fails to load the 7688 genesis <@818245058541125662>  (not sure if related to the alpha.11)
>   Jun 26 23:31:42.679 INFO  Starting from known genesis state           
>   Jun 26 23:31:42.684 CRIT  Failed to start beacon node                   reason: "Built-in genesis state SSZ bytes are invalid: OffsetsAreDecreasing(0)"

- lodestar fails to load the 7688 genesis <@534934855113506836> (not sure if related to the alpha.11) 
>   Jun-26 23:31:40.791[]                 info: Loaded genesis state size=83.79 KB
>    ✖ Error: First offset must equal to fixedEnd 14405 != 14277
>       at readVariableOffsets (file:///usr/app/node_modules/.pnpm/@chainsafe+ssz@1.6.0/node_modules/@chainsafe/ssz/src/type/progressiveContainer.ts:674:15)
>       at ProgressiveContainerType.getFieldRanges (file:///usr/app/node_modules/.pnpm/@chainsafe+ssz@1.6.0/node_modules/@chainsafe/ssz/src/type/progressiveContainer.ts:428:21)
>       at ProgressiveContainerType.tree_deserializeFromBytes (file:///usr/app/node_modules/.pnpm/@chainsafe+ssz@1.6.0/node_modules/@chainsafe/ssz/src/type/progressiveContainer.ts:298:30)
>       at ProgressiveContainerType.deserializeToViewDU (file:///usr/app/node_modules/.pnpm/@chainsafe+ssz@1.6.0/node_modules/@chainsafe/ssz/src/type/composite.ts:151:23)
>       at initBeaconState (file:///usr/app/packages/cli/src/cmds/beacon/initBeaconState.ts:315:76)
>       at Object.beaconHandler [as handler] (file:///usr/app/packages/cli/src/cmds/beacon/handler.ts:79:9)
[attachment: image.png]


### 2026-06-27

**razorclients** 07:32
Then we will need progressives on the engine side as well then 
Other than that ig not possible to have this tested out in the glam devnets then

**razorclients** 07:40
<@654267572107083777> did mention the part regarding the changes that might be needed to have a better top up sync 
However I’d say we can work on it and discuss regarding that in the later calls 
Honestly it does seem like a good idea and something I would support,however I’d say it would be wise to discuss this a bit later and also maybe have other teams look at it more to comment on the feature.
From this call it seemed some clients haven’t yet reviewed the pr and made a point about say the design changes,so once every has had time to look into the syncing changes,we can add them later on ?

**razorclients** 07:43
The last one is one of my concerns too however in the call it seemed that they were in favour of having the json and ssz only temporarily and then use only the ssz past maybe hegota or i-star.
That was the consensus on the call,however I can bring this point up again in the next call

**tbenr** 09:49
I'm not even sure we support it correctly independently from 7688

**etan_status** 09:54
yeah gloas genesis is a bit tricky, it changed a couple times over the recent months

**etan_status** 10:12
<@808969530608451584> <@534934855113506836> <@818245058541125662> <@504202741933932544> <@833706406699073536>, have integrated the feedback about making some more of the Gloas types progressive: 
- (1) PayloadAttestation, (2) IndexedPayloadAttestation, to align with the regular Attestation which evolved over time
- (3) ExecutionPayloadBid, (4) ExecutionPayloadEnvelope, to align with the other top level containers, which evolve frequently
- (5) EXECUTION_BLOCK_HASH_GINDEX_GLOAS light client protocol constant also got a new value as its inside the bid

Tests https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4352744403
Kurtosis https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436 (it's on gloas_fork_epoch=1, set to =0 locally to test genesis)

and for <@592004585506340885>'s feedback I opened https://github.com/ethereum/consensus-specs/pull/5402 (BUILDER_INDEX_FLAG from 2^40 to 2^63)

**etan_status** 10:13
would also appreciate giving the specs an "approve" once you think it's good. we should merge it soon so that alpha.x release can happen to give enough time to get ready for devnet 7

**etan_status** 10:14
the one open q I have is if PTC_SIZE is intended to evolve over time. or is it a fixed size similar to the sync committee that never changes

**etan_status** 10:14
if it evolves, it should be ProgressiveBitlist instead of Bitvector


### 2026-06-29

**etan_status** 17:01
thanks <@808969530608451584> , your new genesis generator works well in nimbus 🙂


### 2026-06-30

**junsong_eth** 13:40
SSZ Engine Update: Prysm just implemented as per the latest spec commit (`d39e9a2`) in the working [PR](https://github.com/OffchainLabs/prysm/pull/16901). Also submitted a PR to build the docker image for this: https://github.com/ethpandaops/eth-client-docker-image-builder/pull/393. Would be glad if this could be included! <@412614104222531604>

**etan_status** 14:02
you don't need to run a PR  for building, you can just use /build client-cl in discord 🙂 any channel on eth r&d discord works

**junsong_eth** 14:40
BN: `ethpandaops/prysm-beacon-chain:syjn99-prototype-ssz-over-http`
VC: `ethpandaops/prysm-validator:syjn99-prototype-ssz-over-http`


### 2026-07-01

**tbenr** 13:18
btw our https://github.com/Consensys/teku/tree/glamsterdam-devnet-7 is there

**barnabasbusa** 13:49
<@881905303011086387> you guys got one too for nimbus?

**barnabasbusa** 13:49
<@1443132403001589771> I know you like to be on the bleeding edge, so let me know when ethrex has a branch ready too

**barnabasbusa** 13:49
I'd suspect right now the diff for ELs between devnet6 and 7 is nil

**etan_status** 13:51
https://github.com/status-im/nimbus-eth2/tree/eip-7688

**barnabasbusa** 13:51
Could you pls rename it to match the devnet name?

**barnabasbusa** 13:52
we have a ton of automation setup that expects the devnet name to be the branch name

**edgl_dev** 13:52
making the branch now

**etan_status** 13:52
ok, will point an additional branch to the same commit that follows the naming

**barnabasbusa** 13:52
sgtm

**edgl_dev** 13:54
pushed the branch, its identical to 6, but ill look if it needs any change from 7688

**etan_status** 13:55
https://github.com/status-im/nimbus-eth2/tree/glamsterdam-devnet-7

**barnabasbusa** 13:58
I highly doubt it tbh

**etan_status** 14:02
ah is devnet7 once again _without_ 7688? I have put the 7688 branch on it. should I point it to an alias of devnet-6 instead?

**tersec** 14:02
does 7688 affect EL at all?

**tersec** 14:03
if not, then devnet-7 will be very much like devnet-6

**tersec** 14:03
for Ethrex

**edgl_dev** 14:03
yeah it doesnt affect ELs

**etan_status** 14:03
ah, missed the "for ELs" xD

**etan_status** 14:03
crucial detail haha

**etan_status** 14:03
I guess, it affects certain EL like erigon and geth who have beacon node light clients in them

**etan_status** 22:28
for lighthouse I'm getting

WARNING: Container images with different architecture than expected(arm64):
> macladson/lighthouse:eip-7688 - amd64

in kurtosis

**etan_status** 22:29
https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436 with this config

**etan_status** 22:33
but it still seems to work fine 🙂 despite the warning


### 2026-07-02

**mac_l** 06:51
Hmm weird, I'll take a look thanks!

**mac_l** 07:22
Ah it's just because I only built an x86 image locally. Once we move the image to proper tooling it'll get an arm version and this should resolve itself

**mac_l** 08:49
<@881905303011086387> There's now an image at `ethpandaops/lighthouse:glamsterdam-devnet-7`

**etan_status** 08:56
https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436
thanks, added into the kurtosis 🙂 does it still need the --enable-mplex extra param?

**mac_l** 08:57
No, we have since re-enabled mplex by default so should be fine to remove it

**etan_status** 08:58
<@777935002263617576> <@534934855113506836> <@833706406699073536>  what's the status for grandine/lodestar/prysm regarding 7688?

**sauliusgrigaitis** 09:02
We stated to implement and then discovered that it’s a huge rework for us. So if we are the only client in such situation then it would make sense to do next devnet without us, we would join later.

**barnabasbusa** 09:06
Now that we have the stable containers, how could we get rid of the 8192 deposit limit?

**barnabasbusa** 10:31
<@818245058541125662> can you please make sure you merge in all the devnet 6 changes ?

**barnabasbusa** 10:31
into your devnet 7 branch

**barnabasbusa** 10:32
https://github.com/sigp/lighthouse/pull/9337 this especially as lack of this creates forks

**etan_status** 18:44
<@592004585506340885> may have a preferred way of raising the cap. 
it is no longer a change that breaks hashing, that's what 7688 gains.

**jtraglia** 18:52
I believe we have two options: (1) Define a new `MAX_DEPOSIT_REQUESTS_PER_PAYLOAD_GLOAS` set to a higher value (say 1 million) and use this value in the payload checks. (2) Simply remove `MAX_DEPOSIT_REQUESTS_PER_PAYLOAD` by marking it as deprecated in Gloas; then we remove the `assert len(requests.deposits) <= MAX_DEPOSIT_REQUESTS_PER_PAYLOAD` check in `apply_parent_execution_payload`.

**jtraglia** 18:54
Deposits are different than the other requests (withdrawals, consolidations, etc). In my opinion, it doesn't really make sense to have a defined maximum in the CL as we cannot queue them & it's already limited by the EL's gas limit.

**jtraglia** 18:55
<@412614104222531604> btw I don't think we're going to make a release on Monday.

**jtraglia** 18:55
Maybe Tuesday though.

**barnabasbusa** 18:55
good also

**barnabasbusa** 18:55
aiming to launch wed hopefully

**jtraglia** 18:56
I think we're going to miss that deadline but 🤷‍♂️

**etan_status** 19:02
when do you want to merge the 7688 PR? the MAX_DEPOSIT_REQUESTS_PER_PAYLOAD_GLOAS or dropping of assert would come as a followup, I guess? to not mix semantic changes with hashing changes in the same pr

**jtraglia** 19:03
Hoping to merge on Monday after ADCT. And then yeah, do that in a follow up.

**jtraglia** 19:04
Waiting until Monday just gives devs more time to review.

**jtraglia** 19:04
Seems that devnet-6 has been pretty stable.

**jtraglia** 19:04
I'm dealing with the 7688 conflicts right now btw.

**etan_status** 19:04
thanks ❤️ yeah, the continuous merge conflicts are a bit tricky to deal with. right now, it's based on the latest alpha.11 release

**jtraglia** 19:06
Definitely lol. Sorry about that.

**jtraglia** 19:07
<@881905303011086387> Also, after thinking about it more, there's probably only going to be a single alpha.12 release.

**jtraglia** 19:07
Not going to make release without 7688 & then another alpha.13 with it.

**jtraglia** 19:07
It should be fine.

**etan_status** 19:09
up to you, I only described a way to make it as clean as possible for client teams

**etan_status** 19:20
done for nimbus, the glamsterdam-devnet-7 branch is now pointing to glamsterdam-devnet-6 with 7688 on top


### 2026-07-04

**nc1234** 07:04
I was gonna ask the same question. If PTC_SIZE is fixed, then `IndexedAttestation.attesting_indices` is progressive while `IndexedPayloadAttestation.attesting_indices` is not, so there is an assymetry. But if we are certain that PTC_SIZE never changes, then I guess it's fine

**etan_status** 07:11
IndexedPayloadAttestation is a fake type anyway, I'm not sure why that one even is ssz, it's not used in any container and not used over the network.
The core inconsistency is for PayloadAttestation which uses a Bitvector, vs the regular AggregateWithProof that uses a variable length list.
But if PTC_SIZE stays constant, that's intentional. It's akin to the sync committee messages / sync contributions.
<@755590043632140352> mentioned to me that he suspects PTC_SIZE will stay as this forever, but also "I'm not sure".
Bitvector vs Bitlist is the only decision to make. If PTC_SIZE can evolve, Bitlist, otherwise, Bitvector.

**nc1234** 07:46
<@412614104222531604> https://github.com/ChainSafe/lodestar/tree/glamsterdam-devnet-7

**nc1234** 07:47
Team hasn't reviewed the code thoroughly but at least it's passing spec test and AI is happy with the code. Gonna run a local kurtosis tmr

**etan_status** 08:15
thanks, updated the [kurtosis](https://github.com/ethereum/consensus-specs/pull/4630#issuecomment-4377125436)

**tersec** 08:34
probably worth keeping invariant of reference test vectors before devnet launch, whenever they do come out?

**mac_l** 09:55
Done, and I've updated the image, sorry for the delay

**potuz** 10:04
The security guarantee of PTC is independent of validator registry size. It's hard to think of any reason to change its size. You could definitely change the bitvector for a list but I kinda suspect that if we ever find in need of changing the PTC size it would mean that PTC changed its meaning and thus it was probably changed for something else

**etan_status** 10:08
yeah, it has sync-committee vibes to me, leaving it as bitvector then.


### 2026-07-06

**barnabasbusa** 08:47
<@881905303011086387> nimbus is now failing due to `  FAT 2026-07-02 14:54:54.506+00:00 Cannot load network: PresetFileError       msg="Cannot override config (required: PAYLOAD_DUE_BPS == 7500 - config: PAYLOAD_DUE_BPS=5000)" networkName=/network-configs`

**etan_status** 09:47
looking, seems unrelated to 7688

**barnabasbusa** 09:47
yeah its the change for the payload timing

**barnabasbusa** 09:48
still unmerged

**barnabasbusa** 09:48
but this value should be a config value not a preset value

**etan_status** 09:51
yeah last time I touched it (seconds --> ms + bps) I made everything configurable, as long as the order is still the same (attestations before aggregates etc), will look

**etan_status** 10:16
have updated `glamsterdam-devnet-7` with a fix that should allow it


### 2026-07-08

**inspector.butters** 12:37
<@412614104222531604> is devnet 7 today? if so, any estimate on when exactly?

**barnabasbusa** 12:37
doesn't look like we would be able to launch

**barnabasbusa** 12:37
waiting on more ELs and CLs

**inspector.butters** 12:37
alright. I'll update you when prysm is ready

**barnabasbusa** 12:37
we have lodestar/lighthouse/nimbus working locally on a kt devnet now


### 2026-07-10

**arnetheduck** 10:47
SSZ engine swagger/eth/heads

**tbenr** 17:58
i updated our devnet-7 branch. works nicely with nimbus.


### 2026-07-24

**tersec** 13:18
https://github.com/ethereum/execution-apis/pull/793
> Protocol: both HTTP/2 and HTTP/1.1 MUST be supported, with HTTP/2 preferred. Both TCP and IPC transports use cleartext(h2c for HTTP/2); JWT-on-every-request provides authentication, so TLS termination is left to a reverse proxy if the operator wants it. Servers and CLs SHOULD negotiate HTTP/2 where available(ALPN over TLS, or the HTTP/2 prior-knowledge / h2c upgrade over cleartext) and fall back to HTTP/1.1 only when the peer does not speak h2. HTTP/2 multiplexing lets a single CL→EL connection carry the full request mix (forkchoice, payload submission, blob fetches, body fetches) without head-of-line blocking; on HTTP/1.1 that benefit is lost (requests serialise per connection, or the CL opens several connections), but the API is otherwise identical — same paths, headers, bodies, and status codes. CLs that fall back to HTTP/1.1 SHOULD use connection pooling to recover some concurrency.

Question: how empirically useful is HTTP/2 in this context, specifically in an engine API context? Benchmarks might be useful

**razorclients** 13:28
We would like to move the call from 13:00 utc to a more suitable timing 
which one would you guys prefer
1)7:00 utc
2)8:00 utc
3)9:00 utc
4)10:00 utc


### 2026-08-04

**potuz** 00:28
I'm designing an allocator for a beacon state from scratch, <@881905303011086387> you just killed all the benefits of my *hashtree* library 😭

**etan_status** 06:01
howso? it's not like it hashed the entire 40 layer triangle in one go, it does like 3-4 hashes in parallel, that's still possible

**potuz** 08:38
The biggest benefit of the library is when you hash large continuous chunks. On epoch transitions these happen quite often. Same for some slices like balances per slot. But with the move to progressive containers those chunks become much smaller


### 2026-08-05

**pk910** 14:14
Your lib is a huge improvement when doing parallel hashing, so doing 1000 hashes in one go instead of doing 1000 sequentially is a huge win.
But going higher,  hashing 2000 instead of 1000 in one go doesn't give any measurable performance gain anymore.

Given that, I'm always hashing what I have in the buffer when exceeding 1000 pending hashes to gain some memory improvements instead. As storing all 1.x million validator hashes in memory is a big chunk too.

Talking about validators, there's a big  improvement possibility too:
Validators have 8 fields.  that's a power of 2 and therefore a complete tree without any zero leaves needed.
You can simply concatenate all Validator trees and collapse them in one go  instead of hashing each Validator (8 -> 4 -> 2 -> 1) individually.
That brought me far in front of the prysm htr performance when hashing big states 😉

The negative performance impact from progressive types are very small compared to these improvements.

**potuz** 14:44
> Validators have 8 fields.  that's a power of 2 and therefore a complete tree without any zero leaves needed.
We already do this

**potuz** 14:44
probably LLMs have picked this up already from our codebase 😄

**potuz** 14:45
which is why I don't buy this:
> That brought me far in front of the prysm htr performance when hashing big states 😉

**potuz** 14:45
The problem with Prysm is a signature thing

**pk910** 14:46
oh, rly? 😂  damn,  I thought I've found a major improvement 😄
Gonna recheck what prysm does right now 😄

**potuz** 14:46
instead of `[]byte` we use `[][32]byte` and often times even the worse `[][]byte` which is hard to change

**pk910** 14:48
> instead of []byte we use [][32]byte
this shares the same underlying memory layout,  so some unsafe magic can treat it the same.

**potuz** 14:50
yes but we don't cast except on one single point which is hashtree itself

**potuz** 14:50
probably should move to a thread 🙂

**pk910** 15:12
probably should move to a thread 🙂


### 2026-08-07

**razorclients** 05:45
No ssz engine api call today

**razorclients** 05:45
See you guys next to next week!


### 2026-08-14

**junsong_eth** 12:28
<@1045702044524236860> do we have SSZ Engine API call today? I couldn't see the issue agenda in ethereum/pm.

**barnabasbusa** 12:30
I see a call in my calendar

**junsong_eth** 12:31
yeah I can also see but seems like we have no agenda (do we?)

**barnabasbusa** 12:33
looks like there hasn't been much progress on https://github.com/ethereum/execution-apis/pull/793

**barnabasbusa** 12:33
past month no new commits

**barnabasbusa** 12:33
<@360491619402776577> any progress on trying to get the spec finalized?

**mariusvanderwijden** 13:07
No, I've been focused on glamsterdam topics and security work

**razorclients** 19:55
Hey no 
It became a weekly call 
Nuked it again lmao


### 2026-08-26

**razorclients** 19:38
The  SSZ Engine API breakout call #4 is this Friday!

<t:1787907600:F>
Timing has been moved up a bit!

Would like to discuss and finalize the details and maybe close the call series with one more call after this

Agenda: <https://github.com/ethereum/pm/issues/2196>
Meeting Link: [Zoom](<https://ethereumfoundation.zoom.us/j/86111351882?pwd=k0fTLCL3yR6ebh5k0v6tTeVlbHEb9c.1>)


### 2026-08-31

**lukaszrozmej** 11:29
I don't see any agenda items on todays ACDT about SSZ engine API, will you be adding any?


### 2026-09-10

**jtraglia** 18:54
FYI I've asked <@642887713246150666> to remove SSZ Engine API breakout calls from the Ethereum calendar. Since <@1045702044524236860>'s internship has ended, I no longer believe there's interest in having these calls. Please correct me if that is wrong.

**poojaranjan** 18:56
Happy to remove it, once confirmed.

**wolovim** 18:57
tmrw's call was already slated to be the last call in the series afaik

**jtraglia** 18:57
Oh okay cool. It's unclear to me if we'll have a moderator for that call.

**wolovim** 18:58
no agenda up for it yet. i would assume its done for now

**jtraglia** 18:58
Let me ask real quick. <@360491619402776577> <@628018527470616606> <@654267572107083777> are you still planning to have this breakout tomorrow?

**poojaranjan** 19:24
It seems SSZ calls are added till Jan 15, 2027. I can remove all the meetings. If devs create an agenda for tomorrow as the last meeting, it will be added to the calendar.


### 2026-09-11

**mariusvanderwijden** 07:29
I am not able to attend today

**mariusvanderwijden** 07:30
I don't know if there is much value to keep the breakout series, we can organize one-off calls if necessary

**m.kalinin** 07:52
<@360491619402776577> I have been reviewing the SSZ spec and it looks good so far. What I miss is the migration to REST+SSZ and future maintenance. If there were any decisions made regarding that, I'd appreciate if you could share it

**mariusvanderwijden** 08:20
Not yet, I think clients are currently in the stage of implementing the spec, our own implementation is a vibe coded pos. Once we have implementations and test cases, we can discuss migration paths

**m.kalinin** 12:34
makes sense to me. i am thinking about making a snapshot of Engine API at some fork and use it as the base ground for REST+SSZ, starting from which any further update to the Engine API will be applied to that spec version and at the same time deprecate JSON-RPC one. But this can be possible only when each client has an implementation


## Thread: 7688 state upgrade


### 2026-06-26

**tbenr** 15:41
current mainnet state


with 7688:

```
2026-06-26 17:12:14.441 INFO  - Gloas state upgrade
setValidators
recreating validators Optional[ProgressiveList[Validator]]
done in 166 ms
setBalances
recreating balances Optional[ProgressiveList[UInt64]]
done in 143 ms
recreating previous_epoch_participation Optional[ProgressiveList[Bytes]]
done in 114 ms
recreating current_epoch_participation Optional[ProgressiveList[Bytes]]
done in 97 ms
recreating inactivity_scores Optional[ProgressiveList[UInt64]]
done in 248 ms
recreating historical_summaries Optional.empty
done in 1 ms
recreating pending_deposits Optional[ProgressiveList[PendingDeposit]]
done in 7 ms
recreating pending_partial_withdrawals Optional[ProgressiveList[PendingPartialWithdrawal]]
done in 0 ms
recreating pending_consolidations Optional[ProgressiveList[PendingConsolidation]]
done in 0 ms
2026-06-26 17:12:16.988 INFO  - upgrade done 2547 ms
```


without:

```
2026-06-26 17:25:03.087 INFO  - Gloas state upgrade
2026-06-26 17:25:04.558 INFO  - upgrade done 1470 ms
```

**tbenr** 15:41
<@881905303011086387>

**tbenr** 17:20
so we have definitiely room for optimization for gloas transition independently by the ssz (like drill down in builder onboarding\ptc window) than we also should do a drill down on a fater way of rebuilding sszs (try to shave that additional second)

**tbenr** 17:23
oh.. seems like we drop all the caches when we do the state upgrade.. that's why is so slow.. interesting.

**etan_status** 18:42
well, it makes sense though, the tree is different

**etan_status** 20:49
thanks for the number measurements, btw. it's interesting that validators is only a tiny bit slower than balances, despite balances requiring 4x fewer hashes

**tbenr** 21:07
Not sure this include hashing tbh


### 2026-06-27

**etan_status** 09:00
I measure about ~2 seconds on nimbus as well, including the merkleization, on M4 Pro

**etan_status** 09:00
so, probably doesn't need anything fancy. just start the slot transition ~2 seconds before prior slot end, and it will work out well

**tbenr** 09:52
Or just swallow a bit of turbulence at first slot. But i believe we have something to squeeze from those numbers

**etan_status** 09:53
yeah, I mean, the primary source of turblence is the ePBS jank anyway where the entire pending deposit queue has to be BLS verified. if done naively, that takes like 50 seconds


## Thread: @Barnabas


### 2026-06-26

**barnabasbusa** 13:16
oh this is for alpha 12?

**tbenr** 13:17
this is 7688 (progressive ssz) targeted for devnet-7

**barnabasbusa** 13:17
right

**barnabasbusa** 13:17
Yeah I'll add support for this hold on

**barnabasbusa** 13:17
btw this seems wrong: MAX_SIGNED_BEACON_BLOCK_SIZE_EIP8148

**tbenr** 13:19
https://github.com/ethereum/consensus-specs/pull/4630/changes

**barnabasbusa** 13:19
<@881905303011086387> why is there 8148 stuff in this pr?

**barnabasbusa** 13:19
yes, thats the PR im looking at

**tbenr** 13:20
it is part of the rebase of feature seems like

**barnabasbusa** 13:20
ah we merged in te 8148

**tbenr** 13:20
it will override the beaconblock size, by a tiny bit

**barnabasbusa** 13:21
okay

**barnabasbusa** 13:22
will add support too all these new fields i guess

**etan_status** 13:22
builds on top of gloas

**tbenr** 13:22
wait I probably added in the wrong place

**etan_status** 13:22
that's one of the issues with letting PRs unmerged for that long, I have to maintain heze, 8148, and 8025 as well

**etan_status** 13:23
it's preset not config, don't think it needs "support"

**barnabasbusa** 13:25
oh

**barnabasbusa** 13:25
then I dont need to add support to anything

**barnabasbusa** 13:26
sounds like it then

**barnabasbusa** 13:26
sorry missed that too

**barnabasbusa** 13:33
Etan just did the quickest fix for me possible

**barnabasbusa** 13:33
lol


## Thread: Execution Engine SSZ


### 2026-04-13

**matthewkeil** 15:01
Hi! Wanted to start a thread for ssz'ing the engine API.

Spec can be found here:
https://github.com/ethereum/execution-apis/pull/764

cc: <@412614104222531604> <@604453604769923092> <@586161934425128960> <@881905303011086387>

**matthewkeil** 15:02
<@412614104222531604> what EL clients have branches that we can test against for bulding out an implementation for interop?


### 2026-04-14

**barnabasbusa** 07:36
<@687974325072035882> already implemented in erigon https://github.com/erigontech/erigon/pull/19670

**nazarhussain** 10:51
Sure I will take a look on this PR and plan to implement in the Lodestar.

**nazarhussain** 10:51
<@412614104222531604> do you have any timeline in mind to get this feature rolling for all clients?

**barnabasbusa** 10:51
By end of year ideally

**nazarhussain** 10:52
That's flexible, will try to get that a lot earlier from the Lodestar side.

**nazarhussain** 10:52
Should we enguage people from other client teams in this thread?

**barnabasbusa** 11:36
I think it would be pretty good to have a close look at the spec first, which will require the EL and Cl teams to both take a close look at the pr

**barnabasbusa** 11:36
once most ppl are happy with it we can merge it in and get to the implementation (which probably won't be the hard part)


### 2026-04-15

**funnygiulio** 12:23
https://github.com/ChainSafe/lodestar/pull/8994

**funnygiulio** 12:24
yeah sorry, for reading this late, I already implemented this in all CL but Nimbus. if you want, I can put it in a "ready for review" state

**funnygiulio** 12:24
and we can do a small kurtosis devnet CC <@586161934425128960> <@931591385545584640>

**funnygiulio** 12:25
I think this is a good first step. this way, we can definetely get this out by EOY or even EOM

**funnygiulio** 12:27
btw the PR above already works with the Erigon PR but just need cleanup


### 2026-04-16

**nazarhussain** 13:35
Posted some feedback on the PR.

**barnabasbusa** 13:46
https://github.com/ethereum/execution-apis/pull/764#discussion_r3093414254 <@604453604769923092> why would you suggest that these are protocol changes? 

Wouldn't it be just the same functionality under a different path?

**nazarhussain** 14:08
If `engine_exchangeCapabilities` RPC endpoint and `POST /engine/v1/capabilities` REST endpoint have different response formats (which is currently docuemnted) that's inconsistency we should avoid. 

If we change the response format of `engine_exchangeCapabilities` that will be a ptorocol change.

**funnygiulio** 15:04
engine api does not cause protocol changes, its outside the protocol

**funnygiulio** 15:04
the response format is the whole point of the spec


### 2026-05-20

**nazarhussain** 15:07
You can say it's outside of the chain conensus, but it's definitly part of the protocol.

**nazarhussain** 15:07
<@412614104222531604> Did you get chance to look at this feedback? https://github.com/ethereum/execution-apis/pull/764#pullrequestreview-4318154696

**funnygiulio** 16:22
Just implement it. Its already in Erigon, Prysn and Nethermind. Its not a big change

**funnygiulio** 16:23
Also it not being part of consensus makes all the difference

**barnabasbusa** 16:23
I still don’t get it how it’s a protocol change

**funnygiulio** 16:23
I would not go step by step for something like this

**nazarhussain** 16:24
If you change the response format of method defined by spec, tha'ts a protocol change.

**funnygiulio** 16:24
You add a new protocol. You dont change anything

**funnygiulio** 16:24
Its an append not an edit

**nazarhussain** 16:24
It is implemented for the Lodestar as well, but highliging ambigious specs is a sperate thing.

**nazarhussain** 16:26
Not a strong reason to hand wave an ambiguous specs, while there is a nicer way to have clear seperation between JSON-RPC and REST

**nazarhussain** 16:27
If you guys think it's not a change then why not update this section to clear up the ambigious response format capabilites 
https://github.com/barnabasbusa/execution-apis/blob/949d6a83600271d91075fe359a8e27a06c1c67a5/src/engine/common.md#capabilities

**nazarhussain** 16:29
<@412614104222531604> If you through my feedback, there is nicer way to not mix up JOSN-RPC methods and REST endpoints in existing method.


## Thread: SSZ engine swagger_eth_heads


### 2026-07-10

**arnetheduck** 10:47
for the ssz engine api, I cannot join the call but here's some feedback I would raise - full text in the [github](https://github.com/ethereum/pm/issues/2145#issuecomment-4934505945) issue:

* Migrating the spec to OpenAPI / swagger - same as beacon / web3 / builder api, the execution spec is the remaining sore thumb here
* Rooting all paths in `/eth/vX/engine` - beacon lives under `/eth/vX/beacon` so it's natural for this part to simply extend the eth namespace with another part (
* Adding `eth_getHeads` which returns an array of `(hash, number)` tuples with specific conditions (see github)

The above request moves the execution client in the direction of behaving like a "library", ie with some minimal expectations of behaviour that the CL can use to [top up](hackmd.io/siEIwl9QTlODSZ6DYH3iqg) execution blocks.


### 2026-07-13

**razorclients** 12:36
hey 
updates from the call

**razorclients** 12:43
1)that is something we would be doing in the short term,the long term goal would be to merge execution-apis into eels
2)does have support
3)reagrding this there was quite the discussion 
- axuiliary apis also exposed on the [engine api](https://github.com/ethereum/execution-apis/blob/main/src/engine/common.md#underlying-protocol). 
- the proposal for top up sync was missing the parts related to a chain-following edge case

the 2 documents ( document explaining current ETH-namespace method list on engine port, rationale, and candidates for removal and top-up sync should be circulated amongst the clients for more comment.


## Thread: We would like to move the call from 13_


### 2026-07-24

**junsong_eth** 13:31
fwiw the faster the better from my side


## Thread: https___github.com_ethereum_execution-


### 2026-07-24

**razorclients** 13:24
the best way to decide would be to have benchmark numbers per say and then decide based on those numbers  if it seems like http 2 should be the better option 
re-iterating what <@654267572107083777> raised up in the call

**arnetheduck** 13:54
what http/2 primarily offers is relief for head-of-line blocking and header packing - neither of these are really relevant for the engine api in particular - for nimbus, it requires quite some effort to support http/2 that we'd rather spend elsewhere.

**arnetheduck** 13:59
consider  that for every single _other_ api we have to maintain http/1.1 servers including cl/vc communications so having http2.0 on this one server adds a fair bit of surface for a feature that has little benefit if any


## Thread: probably should move to a thread 🙂


### 2026-08-05

**pk910** 15:12
yea, you're right. I've been benchmarking against the methodical-ssz lib,  but the prysm implementation goes a bit further. Especially that you're spreading the validator set hashing to multiple threads makes it 3x times faster 

(not sure how trustwothy these claude benchmarks are)
[attachment: image.png]

**potuz** 16:18
cc <@833706406699073536> who wrote methodical, but anyway I think the validator slice never changes enough so that we even use this method, most of the time we hash Merkle branches, and the times we hash on chunks the layers is because many leaves changed, like for balances, here hashtree does make a difference, but the validator set is always dominating on a cold hash

**pk910** 19:03
yea, hash caching on the validator containers changes the game a lot. That's obviously what real clients should do,  but not something that should be done on the ssz library level below, as it comes with some memory overhead that's only useful for some specific cases (rarely changing validator registry).

Anyway, the multi-thread approach catched me a bit 😄
I already have the machinery in place to form appropriate sized chunks for the hashtree lib,  so it's a easy win to move the hashing of these chunks to async go routines. 
clauded a bit, and ended up in the sub 100ms range for the benchmark above.  Hashing a full recent mainnet state with 8 workers takes 0.42s now, almost a 3x improvement against the 1.2s before

**potuz** 20:10
Now tell Claude to update https://github.com/OffchainLabs/sszpp and compare against that 🙂

**pk910** 20:30
sszpp wins (so far :D)

sszpp 347ms 
dynssz async 434ms 
dynssz reflection-async 645ms 
Prysm optimized 863ms 
dynssz sync 1179ms 
Prysm generated 1660 ms

**pk910** 20:30
^recent fulu mainnet state htr on a hetzner ccx33

**potuz** 20:34
wait for my newest one 😛

**potuz** 20:36
in fact what called my attention more than timings is allocations, it is crazy to be allocating 1GB for hashing

