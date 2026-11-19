# #typed-transactions

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2020-11-22

**protolambda** 04:13
A new aswesome feature, a new awesome channel

**sky.cactus** 04:13
https://eips.ethereum.org/EIPS/eip-2718

**sky.cactus** 04:13
https://eips.ethereum.org/EIPS/eip-2976

**sky.cactus** 04:14
**IF** all of the major SSZ libraries support unions, then we still have the problem of legacy transactions.

**sky.cactus** 04:15
The current top suggestion for handling legacy transactions (in my mind) is to use the already leading byte as the transaction type (of which there are 3 possible values).  This is totally not compatible with an SSZ Union.

**sky.cactus** 04:16
If we are willing to eat the problem of transaction hashes changing around the fork block, things become much simpler because we can simply define legacy transactions as some new SSZ payload (no RLP in it at all) and just define the signing scheme to RLP encode first.

**sky.cactus** 04:17
The latter would let us have SSZ for everything as of Berlin, and we could even have the transactions root and receipts root be `ssz.hash_tree_root`s.

**sky.cactus** 04:18
We wouldn't even need to worry much about deprecating legacy transactions long term, though that will happen naturally with 1559 I suspect.

**sky.cactus** 04:18
If we can't get union support in all major SSZ libraries soon enough, then things look much more bleak.

**lightclient** 04:19
I would like to explore how to handle the tx hash change at the time of the hard fork

**sky.cactus** 04:20
My thinking is that clients could maintain two mappings in-memory of hash to transaction, one for each hashing mechanism.  That way someone doing a lookup of pre-fork hash can find the transaction after the fork, and vice versa.

**sky.cactus** 04:20
They would do this for maybe a week or two around the fork block and then could delete the code for handling that.

**protolambda** 04:20
Making the roots a `hash_tree_root` would be nice w.r.t. merkle proofs: each leaf would be `H(HTR(value), type_index)`, and the tree would be a simple binary tree, with length mixed with the contents root for the final list HTR.

**sky.cactus** 04:21
Yeah, <@!364458974906548225> managed to sell me on the virtues of recursive merkle proofs, allowing us to prove individual bits of data within a transaction within a block somewhere in history without having to fetch the whole thing.

**sky.cactus** 04:21
Which is why I would really like to eventually got to a place where we have SSZ everywhere in the block.

**sky.cactus** 04:22
One worry I have is the hashing costs (computational costs) of full merklization of the transaction and receipt though.

**protolambda** 04:22
Yea, it's great if it's done in a complete way. You can navigate merkle trees through the full eth2 state and transitions history. And with some clever shortcuts too, to make proofs short

**sky.cactus** 04:33
Hmm, I just realized there is no complete SSZ library for C#.  <@!489256758989029405> does Nethermind just have its own SSZ library?

**sky.cactus** 04:33
I'm guessing <https://github.com/NethermindEth/cortex-ssz> is it, but the readme says:
> Does not yet support uint128, uint256, or union types. Does not yet support deserialization.

**sky.cactus** 04:36
<https://github.com/sgryphon/cortex-ssz> in the implementations list appears to just be a fork of the Nethermind one that is older than the Nethermind `cortex-ssz` library.

**protolambda** 04:37
So let's say a transactions list would look like the naive ssz representation:
```
MAX_TRANSACTIONS = 2**15  # Not sure, each 2 means one deeper layer in list tree for every proof
TransactionList = List[Transaction, MAX_TRANSACTIONS]
Transaction = Union[LegacyTransaction, FooBar, Example, ManyMore, FutureOptions, JustAppendThem]
```
The serialization wouldn't be pretty: A SSZ Union (as currently defined) is dynamic length (can't know the length with selecting between different types), and has a 4 byte selector.
This means that each element in `TransactionList` will have an offset (4 bytes at the start of the list), and a selector (right before the actual element).
The merkleization would be quite nice: a binary tree of transactions, of fixed depth. Wrapped with the length like `H(contents_root, uint256(length))`, and each leaf is `H(HTR(value), uint256(selector))`. So you can make nice binary proofs for any index, proof which type, and proof only a few contents of the value, if the value is SSZ typed. If the value is not SSZ typed, it would just be a `List[Byte, MAX_VALUE_LENGTH]`, and get encoded just as a flat bytes slice, and merkleized as a binary tree of 32 byte slices of it.

The merkleization looks better than a patricia tree IMHO, thanks to nice proofs and faster speed (easy to optimize logic for hashing a small binary tree).
The serialization needs work. The Union type was never used in Eth2, so we can change its definition to be more efficient. However, offsets are here to stay, focused at faster lookup speeds (See https://gist.github.com/karalabe/3a25832b1413ee98daad9f0c47be3632 for its origin, quick data lookups are neat)

**protolambda** 04:40
That link is from when SSZ was still a proposal, haha. It even used transaction lists as example:
> A previous proposal called Simple Serialization (SSZ) achieved many of the simplicity requirements for primitive data types, but it incurs O(N) access time for complex dynamic types (e.g. list of transactions). This spec defines an alternative that guarantees O(log N) access times for arbitrary nested data.

**protolambda** 04:40
SSZ then adopted the offset feature of SOS

**sky.cactus** 04:40
My only complaint about the offsets is that they are from the start of the object rather than the offset itself.

**protolambda** 04:41
You mean that offsets can encode numbers that point back to the offsets? Yea, that's a little ugly. It has some weird nice side effects, but it is what it is.

**protolambda** 04:41
Such offsets would be invalid fyi

**sky.cactus** 04:44
```
Container[uint8, List[uint8, 0xff], uint16]
// encodes as
0xaa06000000bbbbcccccc
// where `aa` is the first uint8`, `bbbb` is the uint16, and `cccccc` is the list

// would rather it encode as
0xaa02000000bbbbcccccc
```

**protolambda** 04:44
Only dynamic-length fields and elements would have an offset

**sky.cactus** 04:45
Yeah, notice the `06` vs `02` in the two examples.

**sky.cactus** 04:45
I want the offset to be "offset from here" rather than "offset from back there".

**protolambda** 04:45
A `Vector[uint8, 0xff]` doesn't have an offset

**protolambda** 04:45
it's fixed length

**sky.cactus** 04:45
Oh, sorry.  I meant the other one... `List` is it?

**protolambda** 04:46
yep

**sky.cactus** 04:46
Fixed.  🙂

**protolambda** 04:46
Sorry for nitpicking, just making sure we get this right. Nice pun, fixed the to make it dynamic

**sky.cactus** 04:47
"offset from here" has two nice properties:
1. You don't have to remember history, you are always moving forward while decoding.
2. You can prepend things on the stream without breaking the offsets.

**sky.cactus** 04:47
This came up with typed transactions where it would be nice if `ssz(type, payload)` was the same as `type || ssz(payload)` (which would be true if we used "offset from here").

**sky.cactus** 04:48
I know it is too late now to change these things, I'm just lamenting.

**protolambda** 04:48
explain point 2 please? If you are prepending things, then are you not breaking direct lookups (compared to O(n) searches), what offsets are for, completely?

**sky.cactus** 04:50
It allows for enveloping with fixed length prefixes where all you need to change is the schema, not the serialized bytes.

**sky.cactus** 04:52
```py
ContainerA = Container[uint8, List[uint8, 0xff]]
ContainerB = Container[uint8, uint8, List[uint8, 0xff]]
myBytes = 0xaabb00000000cccccc
decodedA = decode(myBytes.slice(1), ContainerA)
decodedB = decode(myBytes.slice(0), ContainerB)
assert decodedA[1] == decodedB[2]
```

**sky.cactus** 04:52
The same byte stream can be decoded with two different schemas starting from different points in the stream, as long as the only difference between the schemas is additional fixed length items on the front.

**sky.cactus** 04:53
This is convenient when you have layers of envelopes, like typed transactions.

**protolambda** 04:53
Ah that makes sense, thanks

**sky.cactus** 04:54
Another example would be if you had a byte array containing a signed transaction, where the signature came first.  You could choose to skip over the signature and deserialize only the signed data (since the signature is fixed length).

**protolambda** 04:55
Hmm, in SSZ you can just define it as an envelope then though: `ContainerB = Container[uint8, ContainerA]`, and it doesn't cost you much ~~anything~~ (another offset, ha)

**sky.cactus** 04:55
Yeah, but that assumes you are keeping the envelope around.

**sky.cactus** 04:56
```py
type = transaction.slice(0,1)
payload = transaction.slice(1)
delete transaction
switch(type) {
    case 5: return processType5(payload)
}
```

**sky.cactus** 04:56
Very trivial example meant to illustrate the point.  🙂

**sky.cactus** 04:57
Inside `processType5` we no longer have the outer layer, we only have the inner layer.

**sky.cactus** 04:57
Oh, actually I think I see what you are saying.

**sky.cactus** 04:58
I guess you are saying that you can achieve what I describe above by just throwing a Container around your variable width portion...

**sky.cactus** 04:58
```
Transaction = Container[v, r, s, nonce, gasPrice, gasLimit, value, to, Container[data]]
```

**protolambda** 04:59
Yea, pretty naive solution, but it works I guess. Let's try optimize the real thing though, not a weird example, and we may find something more useful

**protolambda** 05:00
I should use the new reply function. Above was intended for the throwing comment, not the Transaction def

**sky.cactus** 05:00
The real example is typed transactions.  Because legacy transactions exist, we want the leading type byte to be separate from the following payload, because the following payload may not always be SSZ.

**sky.cactus** 05:01
Though, I think at this point I no longer need to solve that particular problem, because there are other worse problems to deal with.  😬

**sky.cactus** 05:01
And my lamenting above isn't particularly productive anymore due to that, just me whining a bit.

**protolambda** 05:01
Such is life

**sky.cactus** 05:02
I am going to keep that "wrap the dynamic data in a Container" trick in my pocket though.  I kind of suspect it is going to come up at some point...

**sky.cactus** 05:02
And in fact, I kind of want to just *always* do that.

**sky.cactus** 05:02
~~Hmm, but isn't the container itself dynamic sized, so you have the same problem?~~ Don't answer this, it is way too into the weeds.

**protolambda** 05:03
Ok, so TLDR: something with SSZ merkleization, but encoding that is so efficient, that offsets are cheap and selectors negligible?

**protolambda** 05:05
In that case, sticking to some existing RLP encoding logic may be best, but just do the merkleization as if it were SSZ.

**protolambda** 05:06
Or we come up with something clever, and update the SSZ spec

**sky.cactus** 05:07
My current dream world of unicorns and rainbows for typed transactions:
1. All libraries implement Unions.
2. We deal with the transient dual-hashing problem separately.
3. All transactions are SSZ.
4. Legacy transaction signatures are over `keccak256(rlp(legacy_tx))`, while all others are over `ssz_tree_root(tx)` where `tx` is `Union[Container[...], Container[...], ...]` and `legacy_tx` is derived from `tx`.

**sky.cactus** 05:08
5. Optional: Unions are limited to 255 items rather than 2^32 items.

**protolambda** 05:09
In eth2 we wrap the hash_tree_root output with some signing data SSZ container, to then construct the "signing root". Can still do SSZ proof etc. on signature target, but with fork data. You might want to do something similar

**sky.cactus** 05:09
I only understand half of those words.  😬

**protolambda** 05:09
see https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#compute_signing_root

**sky.cactus** 05:09
> but with fork data
This is the half I don't understand.

**protolambda** 05:10
Basically: compute the root, add some data to make the signature purposes clear, then sign it

**sky.cactus** 05:10
What is an example of a domain?

**sky.cactus** 05:10
Oh, scroll up 4 lines.

**protolambda** 05:11
E.g. we have an attestation domain, so that any signatures in other domains can not be a valid signature for some fabricated attestation. This way you can't accidentally sign two conflicting attestations, and never get slashed for no good reason

**sky.cactus** 05:12
Would this, perhaps, be where chainID would live, rather than inside the transaction?

**sky.cactus** 05:12
Currently, `chainId` is part of the transaction, but its only purpose is to limit signature validity to a particular chain.  It isn't actually part of the transaction for any other reason.

**protolambda** 05:13
Maybe. It's omitted from the data, and assumed that the verifying context can guess it from configuration, then checks the signature, and then fails/passes

**protolambda** 05:13
See `compute_domain` definition right above that function I linked, that's what we do in eth2

**sky.cactus** 05:13
Sounds like a perfect fit for chain ID.

**sky.cactus** 05:13
Would even save us some bytes on the wire.

**protolambda** 05:13
Yea, we put the eth2 fork version there

**sky.cactus** 05:14
Is the plan with ETH2 to have each hard fork be a new fork version?

**sky.cactus** 05:14
(I'm hoping you say yes)

**protolambda** 05:14
As well as the "genesis validators root", so if some chain with different origin is similar enough to use the same fork version, they are still different

**protolambda** 05:14
Yes

**protolambda** 05:15
And things like deposits use a zeroed genesis validators root, and genesis fork version, to always be valid

**sky.cactus** 05:15
Now you are thinking with merkles!

**sky.cactus** 05:16
Someone should create a Portal derived meme for "Now you're thinking with Merkles".

**protolambda** 05:16
Anyway, hope this helped, just think we want some better encoding strategy, but hashing/signing should be clear enough for some progress. Will think about it, but have to go now

**sky.cactus** 05:16
Thanks!


### 2020-11-23

**pipermerriam** 18:36
<@!301186049323958275> I wrote some stuff down. 

https://notes.ethereum.org/71-fSPtGRi-ab-npDf2oIA

I'm not sure any of that is going to be news to you, but maybe it helps to have it written down in that manner?


### 2020-11-24

**sky.cactus** 03:16
Thanks!  You are correct, nothing new, but I am glad for the writeup as it will make it much easier to show to other people.

**sky.cactus** 03:17
If someone wants to help sell SSZ for Berlin, I think benchmarking of block merklization of some real world blocks would be very valuable.  I suspect this is likely to be a source of pushback from core devs on SSZ transaction lists.

**_shemnon** 03:29
The only way SSZ makes berlin is if it slips 6 more months.  London is a better target.

**sky.cactus** 03:32
Why do you think the introduction of SSZ will take 6 months?

**sky.cactus** 03:33
And are you referring to *any* SSZ or all transactions SSZ plus SSZ merklization?

**_shemnon** 03:34
Clients need to write SSZ serialization and integrate it.  And be satisfied it's rock solid.  Besu is in a better position as Teku's SSZ is fairly well isolated, but I don't know that the same can be said for rust, go, or C#.  And the pluming work isn't a week-long task.

**_shemnon** 03:34
If anything more gets added it slips into Q2.  No matter how "small".  Typed transaction wrapping is already too large for my taste.

**_shemnon** 03:35
Prior to that I felt we could start talking testnet blocks next week, but with the wrappers i feel that puts us a month or two from that.

**sky.cactus** 03:36
I certainly can appreciate the concern of scope creep.  The counter concern I have is that if we *don't* do all of this stuff in Berlin, then Berlin is going to introduce a bunch of technical debt that we have to pay for later.

**sky.cactus** 03:37
It is sort of the "do it fast vs do it right" problem, which doesn't always have an obviously correct answer... especially when the thing in question is holding up other stuff.

**_shemnon** 03:38
I feel the right time to introduce SSZ is on 1559 wrapped transactions.  2930 tx wrappers I feel will be a compatibility aid to un-block wedged contracts, but won't see widespread use in downstream tools.

**_shemnon** 03:39
hence my desire to keep legacy transactions as much the same as possible, to have the downstream big bang be 1559 TXes.

**_shemnon** 03:40
SSZ in the other parts (block headers, bodies, tx and receipt lists, etc) feel better at Shanghai or Cancun or Eth2 merge.

**_shemnon** 03:41
i.e. the only reason to SSZ anything existing is to get it in the form it needs to be for Eth2 merge, to not introduce unneeded technical debt bridge loans.

**sky.cactus** 03:43
* I believe everyone agrees we need 2929 in Berlin.
* 2929 without 2930 is feared to cause compatibility issues with poorly written contracts that depend heavily on gas prices being fixed.
* 2930 without 2718 means we have to introduce a new transaction shape without a mechanism to easily distinguish them.
* 2718 without 2972 or some other legacy wrapping means we have the debt of mixed processing.
* 2930 or 2972 with RLP instead of SSZ means we'll have to deprecate both legacy transactions **and** 2930 transactions at some point in the (near?) future and deal with phasing out of both.
* SSZ serialization without SSZ merklization means we'll have deal with a change in transaction hash at some point in the (near?) future.

**sky.cactus** 03:43
I would not be opposed to 2929 without 2930, but I don't think there is general support for that.  It would introduce no new technical debt, and also require no work.

**_shemnon** 03:44
making 2930 wrappers be SSZ is the same as giving up on a Q1 release of Berlin.

**sky.cactus** 03:44
I'm pretty strongly opposed to 2930 without 2718 because that feels like we are just continuing to dig ourselves into a hole that has caused us and users pain in the past.

**_shemnon** 03:45
Remember when Berlin was Q2 2020?  Pepperidge Farms remembers

**sky.cactus** 03:45
The *impression* I get is that not everyone agrees on this statement, though I may be misreading the room.

**sky.cactus** 03:46
2718 without 2972 may be reasonable, but it doesn't solve the "no SSZ" problem, and if we have SSZ for other reasons then it seems like not a big step to just have 2972 use SSZ as well.

**_shemnon** 03:46
2930 txes will be legacy anyway when 1559 ships.  wether it is rlp or ssz is a red herring.

**_shemnon** 03:47
generally speaking I don't see 2972 as needed in any form.  We can do it all without it.

**sky.cactus** 03:47
Yes, but there is a difference between "legacy" and "actually removed".  We really want to get to fully removed from the protocol, and introducing *more* stuff that we have to remove later just makes that even harder.

**_shemnon** 03:47
Nothing will be actually removed until the eth 2 merger.

**sky.cactus** 03:48
There are paths that fully remove RLP encoded transactions from blocks long before The Merge.

**_shemnon** 03:48
Regenesis is just as much work as the merge.

**sky.cactus** 03:49
We can get to "no RLP encoded transactions" by Berlin if we are willing to bite the bullet and introduce SSZ now.

**sky.cactus** 03:49
Or by London if not (though, harder if we wait until London I think).

**_shemnon** 03:49
Is that even a good thing?  There is no way downstream will be ready with rlp-free stuff by berlin.

**_shemnon** 03:50
stuff like metamask, web3.js, etc.

**sky.cactus** 03:50
```
* All transactions are SSZ serialized both for hashing, transport, and merklization.
* Legacy transactions are included in blocks and sent over the wire in SSZ format, but for the purpose of signing they are first re-encoded as `rlp(keccak256(tx))` to maintain signature compatibility.
* We solve the problem of transient dual-hashing in the clients
   * simplest solution is to just provide a bad UX around the fork block
   * better solution is to store both hashes (legacy and new) in memory for about a week around the fork block so users can lookup transactions that were submitted prior to the fork but mined after the fork
```

**sky.cactus** 03:50
Tooling doesn't need to do anything, clients can convert on receipt over JSON-RPC.

**_shemnon** 03:50
Are you trying to burn out core developers even more?

**_shemnon** 03:51
Technical debt is as much about humanity as it is about meeting deadlines

**_shemnon** 03:53
I think you have no idea the stresses this will put on the developers writing the clients.

**sky.cactus** 03:53
Which part?  The addition of SSZ or the dual hashing bit?

**_shemnon** 03:53
Yes.

**sky.cactus** 03:54
The perceived difficulty of those two things is definitely something I look forward to getting more feedback from core devs on.

**_shemnon** 03:54
What do you think this thread was?

**sky.cactus** 03:54
I agree that they are the "hard part" of this path forward.

**sky.cactus** 03:55
Your feedback is definitely valuable, and if the other core devs echo it then we will have to go down a different path.

**sky.cactus** 03:55
Unless you are saying that you feel strongly enough to cast a "veto vote" (meaning, even if all other client devs agree, you would rather fork than go down this path)?

**_shemnon** 03:56
Enough with the voice or exit BS.

**sky.cactus** 03:59
I wasn't trying to suggest an ultimatum or anything.  I was merely saying that I hope to get feedback on this proposal from all of the core dev teams to see if everyone agrees with your sentiment or not.  If they do, we'll find another way to proceed.  If they don't, we'll likely continue the discussion on this path forward.  However, it is an open secret that core clients have a limited amount of veto power that they can choose to exercise, and knowing sooner rather than later if a client will exercise that veto power is valuable so we can not waste time exploring a path forward that will end up being vetoed.

**_shemnon** 04:01
The reason it's an "open secret" is that vetos are a net negative.  Working collaboratively is net positive.  So it's best to pretend the veto doesn't exist because the mere acknowledgement of it takes value out of the equation.   So the veto should not be discussed unless it's being invoked.  So enough with the voice or exit talk.

**sky.cactus** 04:02
Eh, I'm not a fan of avoiding discussion of open secrets personally.  I have a pretty strong preference for everyone being up front with their thoughts/plans.  However, I'm also fine with not pressing the issue. 🙂

**sky.cactus** 04:02
There are also some middle-ground paths that include SSZ but no dual hashing, so better understanding if the various core devs consider both SSZ and dual hashing a problem or only dual hashing a problem can help us choose an alternative.

**sky.cactus** 04:02
<@!403707149043105803> What are your thoughts on 2929 without 2930?

**_shemnon** 04:05
Still valuable.  More valuable with 2930.  But if we want to ssz encode it  I dont see that shipping before q2.  So slipping it to London would be a viable path.

**timbeiko** 15:35
<@!301186049323958275> <@!403707149043105803> should we add this to the ACD agenda?

**timbeiko** 15:37
Although I'm not sure either of you may end up making it 😅

**lightclient** 15:48
we should probably make a decision on these questions ASAP

**_shemnon** 16:09
I do think Geth and Nethermind and OE should weigh in too.  And ACD is the most reliable place to do that.

**_shemnon** 16:13
Wrapped legacy transactions is not on the current YoloV3 list - https://github.com/ethereum/eth1.0-specs/blob/master/client-integration-testnets/YOLOv3.md - none of them specify adding SSZ support.

**_shemnon** 16:13
So this long winding discussion about double hashes, wrapped legacy, and SSZ was never _really_ scoped for berlin to being with.

**lightclient** 16:17
<@!403707149043105803> would besu plan on implementing SSZ yourselves or would you likely use the Teku library?

**_shemnon** 16:18
I see no reason to re-implement ssz when teku has a functional library.

**sky.cactus** 22:09
> should we add this to the ACD agenda?
<@552133098075193354> Yes.  I plan on putting together something that summarises the options and their pros and cons.  I have learned a lot since we discussed this in the last ACD.


### 2020-11-25

**sky.cactus** 01:01
<@!552133098075193354> When is the next ACD, and where can I see the agenda for it?

**poojaranjan** 01:05
https://github.com/ethereum/pm/issues/224

**sky.cactus** 08:06
https://notes.ethereum.org/kvDtI9BsS6qFdsLDY_YwpQ
I have typed up what I see as the options forward toward Berlin and EIP-2929.  I would love to get some initial feedback from people passionate individuals prior to broadcasting it more widely.  My goal with this document was to be as terse as possible so it can be used as a center point for discussion.  If you aren't familiar with the details one or more of the points, feel free to ask me or check to see if it is explained in <https://notes.ethereum.org/Ck-KDLVaQgCHBMfeIhZTcQ>.  I probably won't add more detail on any of the individual items, but if one of them isn't well documented elsewhere then I can work on improving external documentation.

I'm mostly interested to hear if:
1. I'm missing any Pros or Cons on any of the options.
2. I'm missing any viable options.
3. My terseness is so terse that it is just nonsensical, even to someone who understands most of this stuff.

cc <@!364458974906548225> <@!543900561460822016> <@!403707149043105803> for first set of 👀

**lightclient** 13:39
<@!301186049323958275> it appears the note is restricted to the EF domain?

**sky.cactus** 13:43
Hmm, really?  It is my first time using HackMD... let me look for a setting...

**sky.cactus** 13:43
Sorry, try again.

**lightclient** 13:44
working now, ty

**pipermerriam** 14:55
@Micah are your aware of any discussion around the idea of using a precompile to maintain support for legacy transaction types? Drop support for legacy transactions at the protocol layer but still have a magic precompile address they could be sent to which would still let them be executed?

**pipermerriam** 15:24
<@!203220829473996800> for ssz `Union` types, they currently use a flag to encode the type.  that flag is currently dictated to have a width of 4-bytes (32-bit).  It seems like we could improve things a little by either using the minimum *width* necessary to encode all of the possible type indices **or** define unions as: `Union[Type0, Type1, Type2, max_types=xxx]` and derive the minimum width from the `max_types` parameter.    1) I would be happy to code up a PR to update the spec with one of these options (preference towards the `max_types` approach) and 2) it seems like this is a place where changing the spec at this stage is acceptable as I'm unaware of any current usage of the existing `Union` type *and* the `max_types` approach allows for some form of backwards compatibility.


### 2020-11-26

**sky.cactus** 02:18
It has been brought up before, and may be reasonable as a long term strategy (e.g., after 1559), but it will likely break most tooling so it isn't considered a viable short term option.

**sky.cactus** 02:19
For example, we may say something like "legacy transactions will stop working in a year. After that you'll need to submit them through a precompile".

**pipermerriam** 02:21
it just hadn't occured to me yet and it seems like a nice way to both be able to fully deprecate them **and** still have a route where the long dormant paper wallet pre-signed something something legacy transaction can still be executed, albeit maybe with a little hoop jumping.

**sky.cactus** 11:47
Re: https://discordapp.com/channels/595666850260713488/779922457631916064/781068173079347220
<@!211091239112671234> any chance you could take a look at the document there?  It would be great to get some initial feedback from you and the Geth team on this prior to the ACD meeting.

**sky.cactus** 11:47
<@!489256758989029405> as well.


### 2020-11-27

**sky.cactus** 15:43
At the All Core Devs call we decided on no SSZ for Berlin.  This means we can narrow down to one of these two options for the encoding of 2930 transactions (see above for advantages/disadvantages):
```py
// RLP multi-pass
1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list, sendrV, senderR, senderS])
// RLP single-pass
1 || rlp([[senderV, senderR, senderS], rlp([1, chainId, nonce, gasPrice, gasLimit, to, value, data, access_list])])
```
cc <@!211091239112671234>

**holiman** 15:52
Cc <@194432762315407360>

**holiman** 15:53
I'm slightly in favour of multipass personally

**sky.cactus** 15:58
<@!364458974906548225> Multipass is the first one.  I call it that because in order to validate the transaction, you first have to deserialize it, then extract some pieces, then serialize it, then validate the signature.

**sky.cactus** 15:58
The second option has the signed_data already serialized in the proper format while on the wire.

**pipermerriam** 15:58
No, my ❓ was intended to ask for the reason behind that preference from <@!211091239112671234>

**sky.cactus** 15:59
<@!211091239112671234> Oops, those samples don't include ChainID.  I'll fix that but it doesn't change much.

**holiman** 16:09
Because it's what we already use, more or less. I suspect the gain from rlp singlepass is not that great compared to sig verification. Plus one would probably decode/encode anyway to ensure its canonicalized

**sky.cactus** 16:12
Hmm, a non-canonical transaction is valid in a block or over the wire?

**sky.cactus** 16:12
Or are you saying they *aren't* valid, and you need to check that as part of your validation logic?

**pipermerriam** 16:18
I think he's saying that you would still need to actually decode the *other* part to do the additional pieces of validation logic like checking the nonce (or even just checking that it is actually well formed)

**pipermerriam** 16:20
But I don't see that as a reason to prefer multi-pass.  Since we're going to have to change the logic anyways, I think the "single-pass" approach is a more intuitive API/structure. (assuming I interpreted your (martin) reasoning correctly)

**sky.cactus** 16:21
Are secp256k1 signatures more expensive to generate than validate?

**sky.cactus** 16:22
One argument for single pass is that it minimizes the amount of work you do before validating that a potential attacker did *more* work.  I think the counterargument here is that RLP encoding/decoding has epsilon cost so this won't have any real impact.

**sky.cactus** 16:23
That argument assumes that secp256k1 signature generation is more costly than signature validation, but I don't know if that is true.


### 2020-11-28

**holiman** 08:28
I am not really arguing, just tried to explain my slight bias towards what appeared to be closest to status quo.

 A non-canon tx, e.g. using wrong empty-encoding for a list, could be sent over the wire. We now explicitly error on it, but previously we didn't. However, it wasn't an issue, both geth and parity (not aleth) would re-encode (thus correcting it) before checking hash/sig. But decode-encode is a pretty good defensive measure to avoid trusting the data received.


### 2020-12-01

**0xraino** 14:48
Implementing the EIP now and want to make sure I understand the serialization correctly. In a block body for example, we enter the rlp list for the transactions, learning how many transactions there are, and then the next byte is either  `BEGIN_LIST` for a legacy tx OR it's the tx type byte which should essentially be tossed after learning what the type is and rlp decoding should pick up at the next byte, which, is a `BEGIN_LIST`, correct?

**sky.cactus** 14:48
<@!213672586264051717> Implementing 2718 and 2930?

**0xraino** 14:48
yup

**lightclient** 14:50
that's correct

**sky.cactus** 14:54
Step 1: read the first byte off of the byte array.
Step 2: switch on that byte
Step 3a: if its value is `1` then you pass the remaining bytes to your 2930 processor function.
Step 3b: if its value is `f8`, `f9`, or `fa` then pass the entire byte array (including the first byte) to your legacy processor function.


### 2020-12-02

**draganrakita** 09:10
For EIP-2930, hash data is set as `rlp([1, chainId, nonce, gasPrice, gasLimit, to, value, data, access_list])`, just wanted to check if it stays like this or is maybe going to be changed to something like `1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list])`?

**sky.cactus** 09:11
<@429719902363058177> EIP was just updated today, it is the latter.

**sky.cactus** 09:11
Oh, wait.

**sky.cactus** 09:12
So the signed data is the first.  The actual transaction is the latter, but with 3 more parameters (signature).

**sky.cactus** 09:14
Hmm, you bring up a good point though.  I don't think the EIP specifies how to hash, nor receipt format.

**draganrakita** 09:14
I am talking about data that is going to be hashes, without signature

**sky.cactus** 09:14
Once power comes back I'll fill those details in.

**draganrakita** 09:14
It is this part of EIP `The signing hash would be the hash of the RLP of the entire data structure but popping the last three items representing the signature, and prepending the transaction type: rlp([1, chainId, nonce, gasPrice, gasLimit, to, value, data, access_list]).`

**sky.cactus** 09:15
Wording could use some love there, along with popping off signature, we also prepend with 1.

**sky.cactus** 09:15
Hashing for wire transmission and hashing for signature aren't over the same data.

**sky.cactus** 09:16
Hash for merklization is different from signing hash as well.

**sky.cactus** 09:18
Once I get power back I'll submit a PR to update the EIP with hashing scheme and receipt scheme.


### 2020-12-03

**draganrakita** 09:26
Aren't hash for wire transmission and merklization same, just asking if I need to check that?

**draganrakita** 09:27
Hash for signed data i first implemented hash on `1 || rlp([...])`  but will change to be as specified `rlp([1,...])`

**sky.cactus** 09:28
They should be.

**sky.cactus** 09:30
<@!429719902363058177> Does this seem reasonable to you?
```
keccak256(1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list, yParity, senderR, senderS]))
```

**draganrakita** 09:31
I am fine with both but like more that one.

**sky.cactus** 09:32
`rlp([status, cumulativeGasUsed, logsBloom, logs])` for receipt?

**draganrakita** 09:33
seems okay

**sky.cactus** 09:34
Hmm, I don't think we actually hash transactions in consensus, only in the networking and interface layers?

**sky.cactus** 09:42
I just realized that all of this stuff is defined in EIP-2718 and EIP-2976, so there is no need to redefine it in 2730.

**lightclient** 23:43
It's seems like there are two possible interpretations of EIP-2718 transaction list encodings.

1. Wrap the EIP-2718 transaction in an RLP bytes wrapper.
2. Use the EIP-2718 transaction serialization directly.

I believe this only affects devp2p as the transaction root is generated without wrapping typed txs (correct me if I'm wrong).

Originally, I thought that following 2) would lead to an invalid RLP encoding, however after looking at it more I think that is false. In RLP terms, the stream should look something like: `list length || legacy tx bytes || uint(1) || typed tx bytes`. 

I believe this is a valid RLP list - it would just have the type byte scoped to the outer list and that list would be heterogeneous. In the case of 1), the list is also heterogeneous (elements are either a legacy tx or a byte string) so there isn't a major discrepancy there.

One slight advantage of 2) is that it is not necessary to pass over typed txs multiple times. If we're decoding a tx list, and we're beginning to decode a new item, we can check whether that item is a list or a single byte. If it is a list, it's a legacy tx and we can decode. If it is a byte, it's a typed tx and we can decode. Following 1), to decode a typed tx, we'd encounter a string length byte (`[0xb8, 0xbf]`) and then we'd have to read that string to a buffer before proceeding to decode it.

I don't have a strong preference. I've reread the EIP-2718 eth magicians thread and Micah does clearly state that the correct approach is 1). I slightly prefer 2), but could be convinced of 1) rather easily - so let me know if I'm missing anything

cc: <@!301186049323958275> <@!429719902363058177> <@!213672586264051717>

**lightclient** 23:44
if it helps, here is gist detailing the rlp encoding of a block following 2): https://gist.github.com/lightclient/af944a74f6e8debcbb1232ac007df3cc


### 2020-12-04

**sky.cactus** 01:50
IIUC, you are proposing the following?
```
rlp([Type0, Payload0, Type1, Payload1, ..., TypeN, PayloadN])
```

**lightclient** 01:55
Yes, that’s it

**sky.cactus** 02:07
I'm not personally a fan.  Heterogeneous lists are more complex to process than homogeneous lists, and the type and the payloads are tightly coupled tuples which I dislike splitting (again, because it slightly complicates processing).

**lightclient** 02:07
In both cases, the lists are heterogeneous

**sky.cactus** 02:08
~~I don't believe this is true?~~

**sky.cactus** 02:09
Ah, it depends on how you handle legacy internally.

**lightclient** 02:09
1) we have tx items and byte arrays
2) we have tx items, type bytes

**sky.cactus** 02:10
If you treat legacy transactions as typed transactions with types `0xf8-0xfa` then it is heterogeneous.

**lightclient** 02:13
I’m not sure how they can be homogeneous? Unless you wrap legacy txs in a byte array?

**sky.cactus** 02:21
At the list chunking stage of processing, treat them all as Typed Transactions.

**sky.cactus** 02:21
Which means switch on the first byte, dispatch to appropriate transaction processor based on that byte.

**lightclient** 02:23
But that means we’d have to wrap legacy txs in byte arrays?

**lightclient** 02:25
If we wanted them homogeneous, I think the only ways is to byte array wrap each tx - otherwise txs with types will always be different. Switching on the length byte of legacy txs is different than a type byte because after the type byte is the length prefix of the payload.

**sky.cactus** 02:28
No, you can just treat the first byte of legacy transactions as a type byte.  There are only 3 possible (in reality) leading bytes.

**sky.cactus** 02:29
So there would be 3 legacy transaction types in this model.

**lightclient** 02:30
But that is different than a typed tx - the typed tx goes `type || payload len || payload` and the legacy tx goes `type (also length) || payload`

**sky.cactus** 02:35
Correct.  It really depends on how you architect things internally.
```py
for (transactionBytes in transactionList):
  switch (transactionBytes[0]):
    case 1:
      process2930(transactionBytes.slice(1))
      break
    case 0xf8:
    case 0xf9:
    case 0xfa:
      processLegacy(transactionBytes)
      break
    default:
      throw
```

**sky.cactus** 02:36
There are some other designs of course, that is just one that is made possible and is nice and simple if you have a homogeneous list.

**sky.cactus** 02:38
```py
type = txBytes[0]
payload = txBytes.slice(1)
switch (type)
  case 1: process2930(payload)
  case 0xf8:
  case 0xf9:
  case 0xfa:
    processLegacy([type, ...payload])
``` is another similar and possible design.

**lightclient** 03:05
Back to the original point though, to get to the two designs you’ve shown, we’d need to first parse out those bytes of an RLP byte array

**lightclient** 03:11
It’s more optimal to not do that. I’m not sure if there is a downside I’m missing to approach 2?

**sky.cactus** 03:43
Hmm, why is it optimal to not parse the RLP array?

**lightclient** 03:44
I believe have to parse the full array to check the bounds, then parse to get out the actual tx

**sky.cactus** 03:45
```py
txList = rlp_decode(messageBytes)
for (txBytes in txList):
  type = txBytes[0]
  payload = txBytes.slice(1)
  switch (type):
    case 1:
      process2930(payload)
      break
    case 0xf8:
    case 0xf9:
    case 0xfa:
      processLegacy([type, ...payload])
      break
 ```

**sky.cactus** 03:45
Hmm, can you type up some pseudocode to show what you mean?  I don't think I'm following.

**sky.cactus** 03:46
Ah, you are using a streaming RLP decoder perhaps?

**lightclient** 03:46
Yes it’s a streaming decoder

**sky.cactus** 03:49
You *should* still be able to stream process I think?

**lightclient** 03:49
In your example, it seems like you’re assuming that every txs is a byte array, but 2718 only defines typed txs to be a byte array - legacy are RLP elements

**sky.cactus** 03:49
The first bytes of an RLP list item are its length IIRC.

**sky.cactus** 03:50
It is a byte array from the perspective of the outer RLP list.

**lightclient** 03:51
A byte array is prefixed by b8-bf, this is slightly different than an RLP element

**sky.cactus** 03:52
```
rlp([
  rlp([nonce, gasPrice, gasLimit, to, value, data, v, r, s]),
  1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list, yParity, r, s])
  ...,
])
```

**sky.cactus** 03:52
Both of those list items are byte arrays according to the outer `rlp` list.

**sky.cactus** 03:52
So really it is the following in terms of rlp types:
```
rlp([bytes, bytes])
```

**sky.cactus** 03:53
Hmm, though perhaps people don't realize this and don't agree with it.

**lightclient** 03:54
```py
for (el in rlpStream):
  switch el.type():
    case rlp.List:
      processLegacy(el)
      break
    case rlp.String:
      payload = el.toString()
      type = payload[0]
      process2718(type, payload)
      break
```
this is what it would currently look like from my perspective

**sky.cactus** 03:54
Maybe everyone is assuming that legacy transactions are just lists in the outer array...

**lightclient** 03:54
that's what i've been assuming

**sky.cactus** 03:54
That isn't how the spec is written, but I am worried now that other people have the same misunderstanding as you do.

**sky.cactus** 03:55
https://eips.ethereum.org/EIPS/eip-2976 is explicit on this subject, but I can see how it would be easy to overlook.

**lightclient** 03:55
so 2718 is supposed to wrap all txs in an RLP byte array?

**sky.cactus** 03:55
2718 doesn't.  2976 does.

**sky.cactus** 03:56
2718 doesn't define how transactions are gossiped.

**sky.cactus** 03:56
2718 only defines how they are prepared for merklization.

**lightclient** 03:56
ah okay, there are no lists of transaction in the consensus mechanism

**sky.cactus** 03:58
```py
TransactionPayload = Bytes # dependent on TransactionType
LegacyTransaction = Bytes # rlp([...])
Transaction = (TransactionType | TransactionPayload) || LegacyTransaction

transactionRoot = patriciaTrie(rlp(Index) => Transaction)
```

**lightclient** 03:58
hmm 2976 says that legacy txs are an RLP encoded array of the form [nonce, ...] - this would be different then saying they are the rlpByteArray(rlp(tx)), no?

**sky.cactus** 03:59
The return type of `rlp_encode(x)` is a byte array.

**lightclient** 04:00
yes, but that array starts with `f8|f9|fa` were an RLP byte array starts with `b8|...|bf`

**sky.cactus** 04:01
```
rlp([rlp([...])]) != rlp([[...]])
```

**sky.cactus** 04:01
This isn't SSZ.  😉

**lightclient** 04:02
i guess i'm confused - if i want to encode raw opaque bytes in RLP, that is an RLP byte array starting with `b8|...|bf` no?

**sky.cactus** 04:04
According to 2976 as currently written, a legacy transaction is RLP encoded, which returns a byte array (we can ignore what bytes are in that array for now).  That byte array is then an item in the transaction list which is then RLP encoded.

**sky.cactus** 04:05
```py
transaction1 = rlp_encode([nonce1, ...])
transaction2 = rlp_encode([nonce2, ...])
transaction3 = Bytes.concat(1, rlp_encode([chainId3, ...]))
transaction4 = Bytes.concat(1, rlp_encode([chainId4, ...]))
transactionList = rlp_encode([transaction1, transaction2, transaction3, transaction4])
```

**lightclient** 04:06
I'm talking about the RLP type "byte array" not the bytes that represent some RLP structure

**sky.cactus** 04:07
To make sure we are on the same page, this is the type of the parameter to `rlp_encode` and the type of the return value of `rlp_decode`:
```ts
// | is the union operator
type RlpItem = ByteArray | RlpItem[]
```

**lightclient** 04:09
okay got it, RlpItem is either a byte array or a list of other rlp items

**sky.cactus** 04:09
In the case of the `transactionList` for devp2p, it is an RLP encoded array of ByteArrays.  There are no nested `RLPItem[]` in this particular data structure.

**lightclient** 04:11
okay, this means that on the wire a single tx list would start something like `f8 XX b9 XX f8 XX ...payload`

**lightclient** 04:12
the outer length is the length of the whole list, the inner `b9 XX` is denoting how long the tx's bytes are then we have the legacy tx bytes starting with `f8`

**sky.cactus** 04:12
Sec, let me crack open my RLP encoder...

**lightclient** 04:13
you don't just always have it open? 🤔

**sky.cactus** 04:15
What you have looks right at a glance, yes.

**sky.cactus** 04:20
The outer transaction list is a list of rlp items, which means it starts with `f8-ff` (almost always `f8` though in our case).  Every item in this particular list is a byte array, so it is length prefixed with something between `00-bf`.  In our case this will always be more than 55 bytes so we'll need length bytes which means `b8-bf` (pragmatically, always `b8 or b9` in our case) followed by one or two length bytes and then the bytes themselves.

Those bytes are themselves an RLP encoded list in the case of legacy transactions, or it will be a `concat(type, payload)` for a 2718 transaction.  In your example it is a single legacy transaction, which means the first byte is going to be `f8-fa`.  If it was 2930, it would start with `1`.

**sky.cactus** 04:20
So yeah, I think your thing is correct.

**lightclient** 04:20
alright got it, on the same page now

**sky.cactus** 04:21
Soo.... this makes me wonder if this is compatible with Peter's plan for `eth/xx`.  😖

**sky.cactus** 04:21
I think it is only compatible with the version of his plan (which I can't seem to find in Discord) where Berlin+ only supports `eth/xx` or higher.

**sky.cactus** 04:22
Found it: https://discordapp.com/channels/595666850260713488/745077610685661265/778217548893126666

**lightclient** 04:22
yeah i'm really not sure

**sky.cactus** 04:22
So either we need to agree to follow <@!206016661470314496>'s plan A, or we need to change the spec for 2976.

**lightclient** 04:23
okay sounds like something we should try to discuss before next friday ACD

**sky.cactus** 04:23
The temperature of the room from the last call makes me suspect that "change the spec" is going to be where we land, though that does make me sad.

**sky.cactus** 04:23
It is going to complicate transaction processing a bit, as you described originally, I think.

**lightclient** 04:24
is it too late to goto SSZ?

**sky.cactus** 04:26
Proposed example with spec changed:
```py
rlp([
  [nonce1, ...],
  Bytes.concat([1], rlp([chainId2, nonce2, ...])),
  [nonce3, ...],
  Bytes.concat([1], rlp([chainId4, nonce4, ...])),
])
```

**sky.cactus** 04:26
IIUC, this is how you originally thought we were doing things <@!543900561460822016>?

**lightclient** 04:27
yep, that's what i originally thought (erroneously)

**sky.cactus** 04:28
Bleh.  Decoding that is ugly, I agree with your original sentiment.

**sky.cactus** 04:28
Rereading your original suggestion now that I understand, and since it is possible we may end up doing ☝️

**sky.cactus** 04:30
```py
rlp([
  [nonce1, ...],
  1,
  rlp([chainId2, nonce2, ...]),
  [nonce3, ...],
  1,
  rlp([chainId4, nonce4, ...]),
)]
```
<@!543900561460822016> is this what you had in mind then?

**lightclient** 04:31
would `Bytes.concat` convert to an RLP byte string starting with ~`b8`?

**lightclient** 04:32
because I believe i was thinking the spec was actually the latter one

**sky.cactus** 04:32
`Bytes.concat` just does what it says on the tin.  🙂  Concatenates bytes and byte arrays and spits out a new byte array.  😄

**lightclient** 04:33
got it 🙂

**lightclient** 04:33
alright i actually need to hop off now, but will continue thinking about this

**lightclient** 04:34
thanks <@!301186049323958275> for helping me get on the same page

**sky.cactus** 04:38
I think I still prefer https://discord.com/channels/595666850260713488/779922457631916064/784274373883985950 over https://discord.com/channels/595666850260713488/779922457631916064/784274373883985950

**draganrakita** 09:15
hm for option two, splitting type and then encoding payload in RLP seems like we separating things that should be together. I am proposing option three where we are looking at typed transaction as byte array:
```
rlp([
  [nonce1, ...],
  rlp(1 || payload1),
  [nonce3, ...],
  rlp(1 || payload2),
)]
```

**draganrakita** 09:15
This is how it is currently implemented in OE.

**sky.cactus** 09:37
<@429719902363058177> Why the extra rlp in there?

**draganrakita** 09:39
As i understood option 1 just concatenates new transaction and with that breaks outer list, `rlp` is there to express that this need to be encoded.

**sky.cactus** 09:41
Hmm, I'm not following.  RLP can encode ByteArrays (in fact, that and lists are the *only* things RLP can encode).

**sky.cactus** 09:42
Taking a byte array and RLP encoding it (which just returns a slightly longer byte array) just to then put it into an RLP list seems wasteful.

**draganrakita** 09:46
I thought that option 1 is this: https://gist.github.com/lightclient/af944a74f6e8debcbb1232ac007df3cc
For clarification: does option 1 breaks outer list, if it does not, that option1 and option3 are same.

**sky.cactus** 09:47
A. https://discord.com/channels/595666850260713488/779922457631916064/784269200700473356 is current spec.

B. https://discord.com/channels/595666850260713488/779922457631916064/784274373883985950 is my proposed alternative spec.

**sky.cactus** 09:47
C. https://discord.com/channels/595666850260713488/779922457631916064/784275462343229540 is lightclient's proposed alternative spec.

**draganrakita** 09:48
got it

**draganrakita** 09:48
I like option1 more 🙂

**sky.cactus** 09:49
Which one is option 1?  You mean the current spec?

**sky.cactus** 09:50
Or my proposed alternative?

**draganrakita** 09:50
https://discord.com/channels/595666850260713488/779922457631916064/784274373883985950 this

**draganrakita** 09:50
I proposed same as you did, or thought that it is proposed that 🙂

**sky.cactus** 09:50
(I labeled them A, B, C, the one you pointed at is B)

**sky.cactus** 09:51
I prefer A, but I suspect I'll lose that battle since it would require all clients implementing a new protocol and releasing those changes before Berlin and everyone dropping support for old protocols as of Berlin.

**0xraino** 13:44
If I follow, I think I implemented it as B

**sky.cactus** 15:27
It seems that everyone did.  😖

**sky.cactus** 15:27
Which further increases the chances that B is what we'll end up going with I suppose.

**lightclient** 16:27
FWIW I implemented C!

**0xraino** 16:30
So your outer rlp list is of length `num_legacy_txs + 2*(num_typed_txs)`?

**lightclient** 16:31
<@!213672586264051717> no it would just be the number of bytes of the inner elements

**lightclient** 16:31
this is an example: https://gist.github.com/lightclient/af944a74f6e8debcbb1232ac007df3cc

**0xraino** 16:39
Wait so how do B and C differ? The encoding of the tx type will always be itself doesn't it collapse into byte concatenation?

**0xraino** 16:40
Also, this message was just a misunderstanding of rlp list lengths, disregard.

**sky.cactus** 17:03
Hmm, maybe you are right and B and C are the same because transaction type is >55?

**lightclient** 19:04
I’m pretty certain B and C aren’t the same. As you see in my example for C, there is no RLP item wrapping the tx type - it stands alone in the outer list. In B, it would be wrapped with an RLP length prefix

**ryanleeschneider** 20:09
whats the expected response to `eth_getTransactionByHash` for an EIP-2718 tx?  Or more specifically an EIP-2930 tx?  Would the `access_list` be included in the response for example?  Same goes for `eth_getBlockByNumber(..., true)` for a block that includes an EIP-2930 tx.  Do we need to prevent "collisions" between EIP-2930 "access list" and some other tx type that _also_ defines a different "access list" in the JSONRPC responses?  Will the tx type be returned as well?

**lightclient** 20:24
<@!388751025789468672> it should be the same json object you'd get with legacy txs + `chainId`, `type`, and `accessList`: https://github.com/ethereum/go-ethereum/blob/7a22d848c851b1dcc89344049e5be9833fde1e97/core/types/gen_tx_json.go#L15

**lightclient** 20:25
> Do we need to prevent "collisions" between EIP-2930 "access list" and some other tx type that also defines a different "access list" in the JSONRPC responses?
hmm i don't believe so - the tx hash should be collision resistant  and you'll have the type of the tx

**ryanleeschneider** 21:07
Thanks, is there an EIP describing these new fields?   Something like EIP-3041 and friends?

> the tx hash should be collision resistant  and you'll have the type of the tx

I meant more a collision in the "schema" of the JSONRPC response, for example it could get complicated to build proper JSON parsing if in EIP-2930 txs `"accessList"` is an object but in EIP-XXXX (some future EIP) `"accessList"` is an array, for example.  I agree that having the `"type"` makes parsing _possible_ but it doesn't mean it'll be elegant.

**lightclient** 21:18
There isn't an EIP for these new fields yet unfortunately.

It's definitely possible to have another transaction type in the future also have an `accessList`. Is it an issue to check the `type` before converting the json object into a native object?

**ryanleeschneider** 21:42
> Is it an issue to check the type before converting the json object into a native object?

It's definitely doable but potentially more error prone depending on the language doing the parsing.  I could also see the repeat of a lot of small DX bugs we've seen in the past like clients returning a `{ ... "accessList": null }` on a non-EIP-2930 tx.

I'm also worried about someone trying to retrofit some sort of schema on the JSON ala OpenAPI, I don't believe it'd be easy to make the schema for different fields depend on the value of another field.  In which case putting all "non-standard" fields in their own object keyed by the tx type might be easier to validate, something like:

```
{
   "type": "0x1",
   "typeDependentFields": {
      "0x1": {
         "accessList": "..."
      }
   }
}
```

I'm not happy with that exact schema but the key feature is that the path `.typeDependentFields["0x1"].accessList` is unique to EIP-2930 txs.  One could still create an invalid tx JSON where type's value isn't the only key in typeDependentFields but the goal IMO is to make valid txs easy to parse.

My goal isn't to bike shed just to make sure that a) there's a decent chance that all the clients return the same JSON and b) wallets and frameworks like web3.js and ethers.js have an easy time handling the new tx types.

**0xraino** 23:08
Ah yes, you're right. But this would be the same as yours:
```
rlp([
  [nonce1, ...],
  Bytes.concat(1, rlp([chainId2, nonce2, ...])),
  [nonce3, ...],
  Bytes.concat(1, rlp([chainId4, nonce4, ...])),
])
```
right?

**lightclient** 23:09
<@!213672586264051717> not quite, the `Bytes.concat(..)` would be wrapped in a RLP length prefix as well

**0xraino** 23:11
Ah right, because then it would be an opaque byte stream. That means Option C is the only one that has keeps rlp list initiators only at the beginning of txs

**lightclient** 23:12
yes exactly

**0xraino** 23:12
In that case, I implemented Option C


### 2020-12-05

**sky.cactus** 02:10
A single byte with a value less than 55 doesn't get a length prefix IIRC.

**sky.cactus** 02:11
However, the following transaction would get a length prefix, which would be in a different location between B and C.

**0xraino** 02:11
You can have a list with one byte in it and one byte, is that where the difference comes from?

**sky.cactus** 02:12
`type || length || payload` vs `length || type || payload`

**0xraino** 02:14
I have it as the first right now

**sky.cactus** 02:14
So you have C then it sounds like.

**0xraino** 02:14
Yup

**sky.cactus** 02:16
```py
# A
transaction1 = rlp_encode([nonce1, ...])
transaction2 = Bytes.concat(1, rlp_encode([chainId2, nonce2, ...]))
transaction3 = rlp_encode([nonce3, ...])
transaction4 = Bytes.concat(1, rlp_encode([chainId4, nonce4, ...]))
transactionList = rlp_encode([transaction1, transaction2, transaction3, transaction4]) 

# B
rlp([
  [nonce1, ...],
  Bytes.concat([1], rlp([chainId2, nonce2, ...]))
  [nonce3, ...],
  Bytes.concat([1], rlp([chainId4, nonce4, ...])),
]) 

#C
rlp([
  [nonce1, ...],
  1,
  rlp([chainId2, nonce2, ...]),
  [nonce3, ...],
  1,
  rlp([chainId4, nonce4, ...]),
)] 
```

**sky.cactus** 02:18
I'm surprised C is what naturally fell out for you <@213672586264051717>.  Any idea why?  Do you find it the most ergonomic?

**0xraino** 02:21
It didn't feel that natural tbh haha. That's why I reached out with this message. I didn't realize when I was implementing it that it is valid rlp that represents a structure like C. I thought it was some hodge-podge of rlp and a random byte thrown in there.

**0xraino** 02:21
I agree, I wouldn't have come up with C had I thought about the structure it validly represents

**0xraino** 02:28
If you see in that message I refer to "rlp decoding [picking up] at the next byte". In my head it was an exception to rlp, not valid rlp, which didn't raise alarms for me because this is the first time I've seen byte concatenation used in serialization as opposed to just another rlp list wrapping the value `rlp_encode([tx_type, rlp_encode([chainId...]))`

**0xraino** 02:29
On a human level, I think I didn't promote my confusion to objections because I didn't have enough trust in my understanding of all the nuances.


### 2020-12-06

**sky.cactus** 03:07
I have been thinking about the current spec a bit more (option A) and I'm starting to un-convince myself that it is incompatible with Option B of <@!206016661470314496>'s devp2p proposals that we decided to go with.

**sky.cactus** 03:10
We could say that `[nonce1, ...]` is still valid and to be interpreted as a legacy transaction, but `rlp([nonce1, ...])` is *also* valid and strongly preferred after fork block.  We could even go so far as to say that something like `n` weeks after the fork block clients can stop supporting `[nonce1, ...]` which is a step toward what the Geth team wants in terms of removing old networking code paths.

**sky.cactus** 03:31
<@!543900561460822016> Reading over your original argument for option C, I think I may have mis-represented it.

**sky.cactus** 03:32
Which of these aligns with what you were thinking?
```py
rlp_encode([
    [nonce1, ...],
    0x01,
    rlp_encode([chainId2, nonce2, ...]),
    [nonce3, ...],
    0x01,
    rlp_encode([chainId4, nonce4, ...]),
)]
``````py
rlp_encode([
    [nonce1, ...],
    0x01,
    [chainId2, nonce2, ...],
    [nonce3, ...],
    0x01,
    [chainId4, nonce4, ...],
)]
```

**lightclient** 03:32
I was thinking the second

**sky.cactus** 03:33
That won't work past Berlin because 2718 transaction payloads are not all RLP.

**sky.cactus** 03:34
Though, I suppose we don't *have* to share encoding between devp2p and hashing and signing.  🤔

**lightclient** 03:34
technically there shouldn't be a difference between the two examples you have

**sky.cactus** 03:34
I do think I have had it stuck in my head that we need to share encoding schemes across different parts of the system (signing, transport, block), but that isn't necessarily true.

**lightclient** 03:34
unless you mean `rlpBytes` for the inner list

**sky.cactus** 03:35
What does `rlp(...)` mean to you?

**sky.cactus** 03:35
Maybe I should change that to `rlp_encode(...)` for clarity?

**sky.cactus** 03:35
Anywhere I put `rlp(...)` I mean `rlp_encode(...)` which is a function that returns a byte array.

**lightclient** 03:36
that confuses me because there are bytes which represent rlp and then there are bytes which are encoded *in* the rlp as a byte string

**lightclient** 03:36
i have encoded the typed tx payload as an rlp item with a list length prefix

**lightclient** 03:36
these are those raw bytes https://gist.github.com/lightclient/af944a74f6e8debcbb1232ac007df3cc

**sky.cactus** 03:37
```ts
type RlpItem = RlpItem[] | ByteArray
function rlp_encode(item: RlpItem): ByteArray
```

**sky.cactus** 03:38
I think you are the only one who can read encoded RLP directly with your eyeballs.  😬

**sky.cactus** 03:40
I'll change to `rlp_encode` to add more clarity.  Though, I find it surprising that you see `rlp(...)` as a no-op when it shows up inside another `rlp(...)`.  I would be curious to better understand why you make that assumption.  I'm guessing it has something to do with the way your encoder/decoder is written?

**sky.cactus** 03:41
(note ☝️ is purely to satiate my curiosity)

**lightclient** 03:50
actually, I thought there was a conversation a while back where someone said that `rlp([x, rlp([y, z])])` was the same as `rlp([x, [y, z]])` so there was no need for the inner `rlp` but now I can't find any reference to that!

**sky.cactus** 03:51
Perhaps you are thinking of SSZ where that *is* a major feature?

**sky.cactus** 03:52
If I allow myself to be open to the idea of having different transport encoding vs merklization encoding vs hash encoding, then I think there is another option available:
```py
rlp_encode([
    [nonce1, ...],
    [1, [chainId2, nonce2, ...]],
)]
```

**lightclient** 03:52
I'm not sure I agree with this though - we should be switching off the tx type to determine how to decode the payload. Once we see it is an rlp decoder, we can decode it immediately - we shouldn't need to first decode and rlp byte list

**sky.cactus** 03:52
The problem with this and your suggestion is that it means we need to define devp2p encoding separately for *every* new typed transaction.

**sky.cactus** 03:54
This isn't the end of the world, but I do find it a bit unfortunate.  If we share a devp2p encoding with merklization encoding then we don't need to define multiple encoding mechanisms for every typed transaction.

**sky.cactus** 03:54
I *think* you are assuming that everyone does manual stream decoding?  This strategy very much will not work for my RLP decoder for example.

**sky.cactus** 03:56
For example, my RLP decoder (not a stream decoder) simply is `function rlp_decode(bytes: ByteArray): RlpItem`.

**sky.cactus** 04:02
*grumble* we also need to define how typed transactions are hashed I think.

**sky.cactus** 04:03
I thought I defined this somewhere, but now I can't find it.  😢

**sky.cactus** 04:06
My gut tells me that the client devs aren't going to like having a different encoding for hashing, merklization, and devp2p.  The idea is growing on me personally though.

**sky.cactus** 04:17
<@213672586264051717> Which of these did you implement?  https://discordapp.com/channels/595666850260713488/779922457631916064/784985515899486209

**sky.cactus** 07:14
<@543900561460822016> can you check out https://github.com/ethereum/pm/issues/231#issuecomment-739465644 and provide feedback?  I'm trying to simplify the discussion as much as possible so we can (hopefully) resolve this issue rapidly.

**sky.cactus** 07:14
(the linked comment specifically)

**0xraino** 18:48
I took <@!543900561460822016> 's block rlp and tried to parse it. While I had to fix an unrelated bug and I haven't implemented 2930 yet, I can confirm that it would parse it correctly.


### 2020-12-07

**lightclient** 07:13
I responded with some of my thoughts: https://github.com/ethereum/pm/issues/231#issuecomment-739720482

**sky.cactus** 07:25
You make a very good point that I failed to consider that RLP Envelope and Custom RLP Encoding both have discrimination problems!

**sky.cactus** 07:26
I think for me that puts me strongly against both of them.

**sky.cactus** 07:26
Leaving the two you picked out as your choices as the only "viable" options.  I still favor opaque bytes personally.

**lightclient** 15:44
decisions from the call: https://github.com/ethereum/pm/issues/231#issuecomment-739998185

**sky.cactus** 15:55
Can you add that last note to your summary <@543900561460822016>?  The thing about "MUST NOT propagate typed transactions prior to fork block".

**lightclient** 15:55
will do


### 2020-12-08

**sky.cactus** 03:53
Does anyone have any thoughts on how to layout 2976 since we aren't introducing a new protocol and instead doing a weird sort of backport?


### 2020-12-09

**0xraino** 23:50
I can't find in the spec how we're supposed to encode the chainId for 2930 transactions, am I just missing something obvious?


### 2020-12-10

**sky.cactus** 01:33
It is just a number in an RLP list, same way as all numbers are encoded in Ethereum RLP.

**sky.cactus** 01:34
Unsigned int as twos complement big endian byte array, strip leading 0 bytes, RLP encoded as byte array.


### 2021-01-05

**holiman** 12:39
<@!213672586264051717> do you have any data that could be used for cross-checking the encoding of typed transactions? E.g transactions in wire-form, with their respective hash, and transaction lists and their root hash?

**0xraino** 15:22
I'll generate some from my round trip tests

**0xraino** 15:23
Will report back here

**0xraino** 15:39
Turns out I only have a block _body_ roundtrip right now:
```
0xf901d0f901ccf84e2a028309fbf180820539801ca0f4af6a11649d2993a70d670d89c8c88973e89f84303bef9f1702f29ffb8db468a05a0e9624a7895e067c4986933c6a257125f2fd4a653cc6e2763e19764d459602b9017901f9017501018201f4830186a094971a5500ac36bc02d897fbaea8223a2924827b7c0180f9010fd69473d51abbd89cb8196f0efb6892f94d68fccc2c35c0f85994f0b84609e5f12c55dd85aba8d5d9bef76808f3b5f842a0e4aed78db15d7bf2fc0c34e9a99de4ef3bc2b17c8137ad659878f9e93df1f658a0367aca286452474b9ef3765e24e9a88173724dddfb04b01dcceb0c8aead641c5f89b9472e5900112b81927ba5bb5f67e1bda28b4049bf0f884a08dad569581baeea87c10d40a47902028e61cfdc243d9d16008aabc9fb77cc723a0a56017e14f1ce8b1698341734a6823ce02043e016b544901214a2ddab82fec85a0c0b9fe0549c475be5b887bb4b8995b24fb5c6846f88b527b4f9d4c1391f1678ba023ba4f9c9cd7bc93eb5776f4f03675344864294661c5949faf17b130fcf6482f00a0e662f0e1595d4e2c4f257bc9433a1686cafacfea30647b933bf3eeb68bdfb916a03f234cc2c8a373ff426d20a1fe0852856421501f9a2d46599705f75607c20fc5c0
```

**0xraino** 15:40
I'll work on making a block roundtrip so I can get something with the root hashes


### 2021-01-06

**holiman** 14:09
<@!213672586264051717> what exactly is that supposed to decode into? A body like this: 
```
type Body struct {
    Transactions []*Transaction
    Uncles       []*Header
}
```
?

**holiman** 14:13
I'm getting an error decoding it, the acl-tx has `rlp: non-canonical integer (leading zero bytes) for *big.Int, decoding into (types.Body).Transactions[1](*types.AccessListTransaction).V`

**holiman** 14:14
This appears to be the v, r, s
```
  00,
  e662f0e1595d4e2c4f257bc9433a1686cafacfea30647b933bf3eeb68bdfb916,
  3f234cc2c8a373ff426d20a1fe0852856421501f9a2d46599705f75607c20fc5,
```

**holiman** 14:16
If I change the `00` to `01`...
```
f901d0f901ccf84e2a028309fbf180820539801ca0f4af6a11649d2993a70d670d89c8c88973e89f84303bef9f1702f29ffb8db468a05a0e9624a7895e067c4986933c6a257125f2fd4a653cc6e2763e19764d459602b9017901f9017501018201f4830186a094971a5500ac36bc02d897fbaea8223a2924827b7c0180f9010fd69473d51abbd89cb8196f0efb6892f94d68fccc2c35c0f85994f0b84609e5f12c55dd85aba8d5d9bef76808f3b5f842a0e4aed78db15d7bf2fc0c34e9a99de4ef3bc2b17c8137ad659878f9e93df1f658a0367aca286452474b9ef3765e24e9a88173724dddfb04b01dcceb0c8aead641c5f89b9472e5900112b81927ba5bb5f67e1bda28b4049bf0f884a08dad569581baeea87c10d40a47902028e61cfdc243d9d16008aabc9fb77cc723a0a56017e14f1ce8b1698341734a6823ce02043e016b544901214a2ddab82fec85a0c0b9fe0549c475be5b887bb4b8995b24fb5c6846f88b527b4f9d4c1391f1678ba023ba4f9c9cd7bc93eb5776f4f03675344864294661c5949faf17b130fcf6482f01a0e662f0e1595d4e2c4f257bc9433a1686cafacfea30647b933bf3eeb68bdfb916a03f234cc2c8a373ff426d20a1fe0852856421501f9a2d46599705f75607c20fc5c0
```

**holiman** 14:16
Then I get
```
{"type":"0x0","chainId":null,"nonce":"0x2a","gasPrice":"0x2","gas":"0x9fbf1","to":null,"value":"0x539","input":"0x","accessList":null,"v":"0x1c","r":"0xf4af6a11649d2993a70d670d89c8c88973e89f84303bef9f1702f29ffb8db468","s":"0x5a0e9624a7895e067c4986933c6a257125f2fd4a653cc6e2763e19764d459602","hash":"0xe2336d6ec6abcaa38352b92bb0c8191c9fd96b6d5f36887b5eda60708177776e"}
{"type":"0x1","chainId":"0x1","nonce":"0x1","gasPrice":"0x1f4","gas":"0x186a0","to":"0x971a5500ac36bc02d897fbaea8223a2924827b7c","value":"0x1","input":"0x","accessList":[{"address":"0x73d51abbd89cb8196f0efb6892f94d68fccc2c35","storageKeys":[]},{"address":"0xf0b84609e5f12c55dd85aba8d5d9bef76808f3b5","storageKeys":["0xe4aed78db15d7bf2fc0c34e9a99de4ef3bc2b17c8137ad659878f9e93df1f658","0x367aca286452474b9ef3765e24e9a88173724dddfb04b01dcceb0c8aead641c5"]},{"address":"0x72e5900112b81927ba5bb5f67e1bda28b4049bf0","storageKeys":["0x8dad569581baeea87c10d40a47902028e61cfdc243d9d16008aabc9fb77cc723","0xa56017e14f1ce8b1698341734a6823ce02043e016b544901214a2ddab82fec85","0xc0b9fe0549c475be5b887bb4b8995b24fb5c6846f88b527b4f9d4c1391f1678b","0x23ba4f9c9cd7bc93eb5776f4f03675344864294661c5949faf17b130fcf6482f"]}],"v":"0x1","r":"0xe662f0e1595d4e2c4f257bc9433a1686cafacfea30647b933bf3eeb68bdfb916","s":"0x3f234cc2c8a373ff426d20a1fe0852856421501f9a2d46599705f75607c20fc5","hash":"0xd189830fc8544ad2a2a4c03bf10baa0cf866ba961fb62eb060e3746abe402556"}
```

**holiman** 14:58
<@!213672586264051717> I added 10 test-files here: https://github.com/ethereum/go-ethereum/pull/21502/commits/62e408cb73a8d563918220df301f0b7e319ca89c#diff-3772959a697418b12affefaa89d43689e78c39b7e1fc23f5f7cc3ba3120d8054

**holiman** 14:59
IT's blocks with varying number of acl-transactions, with varying number of access items. You can use it to cross-check the root calculation and sender derivation. The blocks are not hash-contiguous, and the gasUsed is not correct either

**holiman** 15:00
cc <@!543900561460822016>

**0xraino** 15:28
<@!211091239112671234> thanks! Let me take a look and see why my signature is off


### 2021-01-11

**holiman** 14:20
<@!213672586264051717> any update ?

**0xraino** 14:22
Sorry, a lot of unrelated things randomly happened at the same time in my life in latter half of last week, will know more soon

**holiman** 14:57
I just committed new testfiles

**0xraino** 14:57
Cool, I'll redownload them

**0xraino** 19:24
Why do the frontier txs have a 0 type? Shouldn't they just not have that field?

**lightclient** 19:25
<@!213672586264051717> that should just be a placeholder for differentiation in code - i don't believe it is ever serialized anywhere

**0xraino** 19:27
For sure, but it's still differentiable based the presence/absence of that field. Not the end of the world but would make the test resouces cleaner

**lightclient** 19:31
Oh is it coming through in the json files?

**0xraino** 19:31
Yeah

**lightclient** 19:34
And it’s preferable to you for legacy txs to omit the type field altogether?

**0xraino** 19:35
Yup! I think it's also better for anyone debugging later. It should be clearer that there is no tx type for frontier

**holiman** 21:03
It's defined as 'omitempty', but that might not work for int-types, as opposed to pointer-types. Zero is not empty


### 2021-01-12

**holiman** 11:45
My bad. For receipts, it was `omitempty`, and type `0` were correctly omitted.

**0xraino** 22:14
decoding looks good right now, gonna check the transaction and receipt roots now

**0xraino** 23:18
The first test has only 1 legacy transaction, so it makes sense that the receipt root for that test should remain unchanged before and after 2718/2930 changes. I get the same root before and after 2718/2930 changes `0xaeacd02adac6f41d828cbbb411dd3b85b3bf0183d26882325a058c414952845e` but you guys have your receipt root as `0x47aa18b09c6baf3768802156b2aa811734a73a2d27ca48eb6446b06212297375`

**0xraino** 23:19
`acl_block_0.json`


### 2021-01-13

**0xraino** 14:19
I think I know why my hash might be wrong.

**0xraino** 14:48
Nvm, I'm getting the same hash still

**0xraino** 14:49
I think it'd be worth doing a sanity check to see if you get the same hash for the receipt root in that json file before and after 2718/2930 changes

**0xraino** 14:53
Are you just concatenating the type byte with the receipt payload or doing that and then wrapping it in rlp bytes?

**holiman** 15:05
Will get back to you about that. Receipts were kind of hacked on, since the txs are not actually executed, so maybe they weren't properly accounted in the block

**lightclient** 15:13
i believe that we shouldn't be doing either for legacy txs

**0xraino** 15:13
Oh yeah

**0xraino** 15:14
Got ahead of myself and was looking at the other tests.

**0xraino** 15:14
Let's solve the mismatch with the 0 test first

**0xraino** 15:28
Actually, I might have an issue with the decoding as well. The `yParity` value, should that be an rlp byte? Because I think it's `0x80` in `acl_block_0.json`

**sky.cactus** 16:08
0x80 is `0` for a QUANTITY in RLP IIRC?

**sky.cactus** 16:09
~~Hmm, or is `0x80` a zero length byte array... I always forget.~~ Everything in RLP is a byte array or a list, so this statement doesn't make sense.

**sky.cactus** 16:10
It should just be a `0` byte or a `1` byte I believe.

**sky.cactus** 16:11
~~Oh, actually 0x80 may be a special case in Ethereum's pre-RLP encoding step...~~ Also wrong.

**sky.cactus** 16:12
I'm pretty sure `yParity` should always be 0 byte or 1 byte after RLP encoding.

**0xraino** 16:12
Ok, that's what I thought. So it ends up as `00` or `01`, correct?

**sky.cactus** 16:13
0x80 is a 0-length byte array.

**sky.cactus** 16:13
Oh, but Ethereum is dumb.

**sky.cactus** 16:13
`The integer 0 = [ 0x80 ]`

**sky.cactus** 16:13
😖

**sky.cactus** 16:14
`The encoded integer 0 (’\x00’) = [ 0x00 ]`

**sky.cactus** 16:14
What does that even mean?!

**0xraino** 16:14
I'm looking at the same page as you and I am confounded haha

**sky.cactus** 16:14
(I have been over this a dozen times over the years, and even written an RLP encoder and decoder and *every* time I am confused.

**0xraino** 16:15
Glad I'm not the only one haha. I think in this case, since it's never going to need more than 1 byte to encode, we go with `00`, `01`

**sky.cactus** 16:16
```
def to_binary(x):
    if x == 0:
        return ''
    else:
        return to_binary(int(x / 256)) + chr(x % 256)
```

**sky.cactus** 16:17
Pretty sure the protocol just straight up special cases `0` for some reason.

**sky.cactus** 16:17
> positive RLP integers must be represented in big endian binary form with no leading zeroes (**thus making the integer value zero be equivalent to the empty byte array**).

**sky.cactus** 16:18
It is a side effect of the zero stripping that happens prior to RLP encoding.

**sky.cactus** 16:18
When you strip all of the leading zeros off of `0`, you get null.

**0xraino** 16:18
I see, so `80` and `01` then?

**sky.cactus** 16:18
If you want to keep your code clean, that should happen *prior* to RLP.

**sky.cactus** 16:19
Since RLP (the encoding system) *only* knows how to encode byte arrays and lists.  It doesn't have any concept of numbers.

**sky.cactus** 16:19
Ethereum has an un-named encoding scheme for turning various types of data into byte arrays and lists that it applies to things prior to RLP encoding them.

**sky.cactus** 16:20
In the RLP document it says:
> encoding specific data types (eg. strings, floats) is left up to higher-order protocols
And then literally the next words are:
> but positive RLP integers must be represented in big endian binary form with no leading zeroes

**sky.cactus** 16:20
So that is the "higher level protocol".  😬

**holiman** 18:31
<@!213672586264051717> as for that receipt-root, this is the encoded receipt, itself. Which is later placed into a trie for producing the root. I suspect the root of our mismatch should be here. `f90129a000000000000000000000000000000000000000000000000000000000000000008301e241b9010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000c0`

**holiman** 19:04
Ah. Oh. Yeah this is my bad.

**holiman** 19:08
I'll update them tomorrow, but it's due to a different hasher being used, not based on the trie 🙂

**0xraino** 20:01
No worries!


### 2021-01-14

**holiman** 07:50
I'm getting `0xb76720f865be48af97cc5c8a33024bd967eb78db21e1aeac8a07f80bdce228f7` as receipt root now <@!213672586264051717> . PTAL at https://gist.github.com/holiman/da7ea388dfe503ebb53a48c884bd5212

**holiman** 10:08
<@!213672586264051717> I regenerated them here now: https://github.com/lightclient/go-ethereum/tree/impl-eip-2718/core/testdata -- it's now a segment of 10 contiguous blocks, and I dumped the genesis in there aswell (it's a yolov2:ish genesis, but don't bother verifying any header PoW or PoA)

**0xraino** 13:51
<@!211091239112671234> all the `receipts` fields are `null`. Is that intentional?

**holiman** 14:13
Oh, right. Myeah, not quite _intentional_, more like I didn't explicitly pull them out from the executor and expose them...

**holiman** 14:13
I was hoping that wouldn't be needed

**0xraino** 14:19
Because now we can actually execute the transactions and generate the receipts since they're continguous?

**holiman** 15:21
Yes. But I can dig them out for you

**0xraino** 16:49
It's ok, I can change the test to just import the blocks.

Also, I haven't looked into what kinds of reference tests are possible, are we straying into that territory right now? If so, maybe it's worth it to just go straight there?

**sky.cactus** 17:13
<@!211091239112671234> or <@273808422753796097> Any chance you can review https://github.com/ethereum/EIPs/pull/3150 ?  Waiting on an approval for a while on it from one of you so it can get merged.

**sky.cactus** 17:13
I *think* it aligns with what people have implemented, was just missing from the spec.

**holiman** 17:20
Yes, this is bordering reference tests, but if we can iron out some kinks now, might be good. I don't know if retesteth needs to be modified in order to make the _actual_ reference tests

**0xraino** 17:21
Sounds good


### 2021-01-18

**holiman** 13:12
<@!213672586264051717> did you get it working?

**0xraino** 20:49
hey <@!211091239112671234> , out for MLK day today but the last issue I had was I think our hashes are mismatching because you have a null difficulty in the genesis. Do you just not write that field in the rlp for clique? As our code is currently written, it assumes the presence of a difficulty value.

**0xraino** 20:57
In our own clique genesis and in some I've seen online, it looks like a placeholder of `0x1` is used. Is that just convention or does that value actually end up going into the header hash preimage?

**holiman** 21:12
Hm, don't know, can look into it tomorrow


### 2021-01-20

**draganrakita** 10:40
Hi, little bit late but nevertheless, block encrypt/decrypt was okay for me. I tried to setup test chain with Martin block but I have some trouble I am getting different genesis hash then needed.


### 2021-01-21

**holiman** 09:10
I could regenerate it with PoW instead... ?

**draganrakita** 11:24
In my opinion it is not needed, if receipts in EIP-2930 are same as legacy, usage of  legacy receipts should be same as usage for eip2930. Either way we will have yolov3 as test to verify it.

**sky.cactus** 13:06
I'm not fully following the conversation, but keep in mind that receipts are typed as well, not just the transactions.

**sky.cactus** 13:06
IIRC, 2930 receipts are the same as legacy receipts other than the 2718 envelope around them, but that will change with EIP-1559.

**draganrakita** 14:11
Thanks Micah, I misread that receipts are same as legacy and it is written that Payload is same as legacy. Good that i didn't merge that change.

**0xraino** 14:16
If you want to use clique then I need to know how you write the difficulty in your header hash preimage. You might need to push up new files if "0x1" is the enshrined placeholder difficulty value. It looks like that's what we do.

Or put up new ones with ethash. (This is probably simpler)

**holiman** 15:20
I'll generate it as pow. Also, I'm updating our t8ntool so we can use it to generate official reference tests


### 2021-01-22

**holiman** 11:19
Ok, I've generated them as 'fake-pow'. You can take a look here on how I import them via geth, and then do a transaction trace on one of them: https://github.com/holiman/go-ethereum/blob/gen_blocks/test_2930.sh

**holiman** 11:19
cc <@!429719902363058177> <@!213672586264051717>

**holiman** 11:22
Note: I put it into a different branch, to not muck up the PR too much

**0xraino** 15:21
Ugh, different genesis hash. Investigating.

**0xraino** 15:49
<@!211091239112671234> , how does this compare to your genesis?
```
BlockHeader{
hash=0x16ef0680378d05395929e4ab0f2048ee4b8d279e679f70edb092756cf3ae755b
parentHash=0x0000000000000000000000000000000000000000000000000000000000000000
ommersHash=0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347
coinbase=0x0000000000000000000000000000000000000000
stateRoot=0xf24461ff2b080dba58ee5fa4b546efbadb7b74b33b8ce3ac5b8bf84b5cad5d27
transactionsRoot=0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421
receiptsRoot=0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421
logsBloom=0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000
difficulty=131072
number=0
gasLimit=0
gasUsed=0
timestamp=0
extraData=0x
baseFee=null
mixHash=0x0000000000000000000000000000000000000000000000000000000000000000
nonce=1337}
```

**draganrakita** 16:56
This was helpful for me. I run Martin genesis in geth and got zero block with rpc:
`{"jsonrpc":"2.0","id":1,"result":{"difficulty":"0x20000","extraData":"0x","gasLimit":"0x47e7c4","gasUsed":"0x0","hash":"0xf0962fddf00ed1647996646504666df666ecc558eb8a5bcd65af206a64e79a93","logsBloom":"0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000","miner":"0x0000000000000000000000000000000000000000","mixHash":"0x0000000000000000000000000000000000000000000000000000000000000000","nonce":"0x0000000000000539","number":"0x0","parentHash":"0x0000000000000000000000000000000000000000000000000000000000000000","receiptsRoot":"0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421","sha3Uncles":"0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347","size":"0x1fb","stateRoot":"0xf24461ff2b080dba58ee5fa4b546efbadb7b74b33b8ce3ac5b8bf84b5cad5d27","timestamp":"0x0","totalDifficulty":"0x20000","transactions":[],"transactionsRoot":"0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421","uncles":[]}}`

**holiman** 17:15
Oh, looks like `gasLimit` differs - `0` in <@!213672586264051717> 's genesis, and `0x47e7c4` in ^

**holiman** 17:17
That's very strange.. https://github.com/holiman/go-ethereum/blob/gen_blocks/core/testdata/acl_genesis.json#L20 has it at `0`

**holiman** 17:23
Ah, there's a constant... 
```
    GenesisGasLimit      uint64 = 4712388 // Gas limit of the Genesis block.
```

**holiman** 17:25
I pushed a commit now

**holiman** 17:25
Updated the genesis json

**draganrakita** 17:25
In OE  gas_limit could not be zero, maybe there is similar thing in geth

**holiman** 17:25
Yes, probably


### 2021-01-25

**draganrakita** 09:07
I am currently getting StateRoot mismatch while trying to insert first test block:  `expected: 0x007b54c20187b01cb2caad4dd377234b591ffc3502590d7b05ef2949785542b2, found: 0x057ee220b17a5a0ada5aaf554d9c311913774b9796b88699c4b076699167e3e5`. Will need to dig deeper to see what's the issue.

**draganrakita** 10:53
Okay, got it working by copying config from berlin_test. Execution of all test blocks are passing now.

**holgerd77** 11:38
Hi everyone, we are in the process of implementing `EIP-2718`  (typed txs) and `EIP-2930` (optional access lists) for EthereumJS https://github.com/ethereumjs/ethereumjs-monorepo/pull/1048 in TypeScript (respectively <@!508125616940515329> is doing the implementation, I am currently reading up a bit on the EIPs for review).

One meta question which arises on our side when thinking about the implementation: while the tx types are meant to be *opaque*  by EIP (so - as far as I understand: they can contain all sorts of properties and functionality) in practice the new `EIP-2930` and the legacy transactions still share a lot of common functionality and properties.

Would it eventually make sense to define more narrowly what this common ground currently is? E.g. it might be useful to have something similar to an ERC-20 specification for (a set of) transaction types? Or is something like this is already in the works or has been discussed somewhere, happy to be given a reference here?

(from the implementation perspective this question materialized in the question if we should actually do a shared base transaction class with the shared functionality for `EIP-2930`  and legacy txs or do two distinct implementations (where we would copy a lot of code).

Curious on some answers here! 😄

**sky.cactus** 11:47
> Would it eventually make sense to define more narrowly what this common ground currently is? E.g. it might be useful to have something similar to an ERC-20 specification for (a set of) transaction types?
This is the thing we are explicitly trying to get away from.  Right now we have an ultra specific "standard" for transactions, which is what makes it hard to actually build new things.

**sky.cactus** 11:48
The idea with 2718 is explicitly that transactions can do anything they want as long as the first byte is the transaction type.  New signature schemes, new serialization mechanisms, new fields, etc.

**sky.cactus** 11:49
2930 is fairly simple, though it does get rid of some tech debt like the chain ID stuff and it adds a new field.  1559 is *probably* the next new transaction type and it removes `gasPrice` and introduces two new fields, and also adds a new field to the receipt.

**sky.cactus** 11:49
There are other transaction type proposals floating around that are bigger moves away from the legacy structure and Account Abstraction potentially could mean transactions without a signature at all.  Plus there is talk about using SSZ instead of RLP for transaction encoding going forward.

**holiman** 11:52
<@!429719902363058177> that's great! If <@!213672586264051717> gets it to work on Besu, then I think we might aswell spin up a yolov3.

**holiman** 12:10
<@!429719902363058177> <@!213672586264051717> <@!301186049323958275> <@!543900561460822016> Do any of you want some pre-allocated funds in the yolov3 genesis? Paste some addresses here, in that case, and I can add it. Otherwise you'll have to use the faucet, and faucets are sometimes flaky

**sky.cactus** 12:11
I almost certainly won't use it, but since the cost is literally the 10 seconds it takes you to add a line to genesis file... `0x799D329e5f583419167cD722962485926E338F4a`

**holiman** 12:12
Yup

**sky.cactus** 12:12
And if someone else needs some for testing I can always use it for that.

**ricmoo** 12:23
If you are adding genesis things, I always need ether for random testnets if you’re poking around there anyways; thanks! 0x8ba1f109551bD432803012645Ac136ddd64DBA72

**draganrakita** 12:57
Yep, glad to have it: `0x0e89E2AedB1cFcDb9424D41A1f218f4132738172`

**lightclient** 13:53
yes please: `0x60AdC0F89a41AF237ce73554EDe170D733ec14E0`

**0xraino** 15:12
`0x7cF5b79bfe291A67AB02b393E456cCc4c266F753`

**0xraino** 15:22
I'm getting a transaction root mismatch at `acl_block_1`. Here are the bytes for the access list transaction in that block: 
```
0xb8c101f8be01010a8301e24194000000000000000000000000000000000000aaaa8080f85bf859940000000000000000000000000000000000000000f842a00000000000000000000000000000000000000000000000000000000000000000a0000000000000000000000000000000000000000000000000000000000000000080a082dc119130f280bd72e3fd4e10220e35b767031b84b8dd1f64085e0158f234dba072228551e678a8a6c6e9bae0ae786b8839c7fda0a994caddd23910f45f385cc0
```

What do you guys have? <@!429719902363058177> <@!211091239112671234>

**draganrakita** 16:14
Yes this seems like acl transaction from block. Just a note, I had problem when i did it, when you calculate transaction trie root you need to abandon rlp size prefix `0xb8c1` and do processing only on raw tx `01f8be01...5f385cc0`.

**0xraino** 16:21
Ah, that's probably the discrepancy then

**0xraino** 16:26
Would using the bytes wrapped form in the transaction trie make your guys' code cleaner? As I have it written now, I would have to break my transaction encoding function up further in order to use use the version without the bytes wrapping. cc: <@!301186049323958275>

**0xraino** 16:29
If we wrap it with the byte string then I can just use the same function that encodes the txs for the wire.


### 2021-01-26

**sky.cactus** 04:21
Request: Can we stop calling access lists ACLs please?  😄  An ACL is an Access Control List, which is completely unrelated to the thing we are including in 2930 transactions.

**eyeconforever** 04:21
Or in our knee

**sky.cactus** 04:23
What do you mean by "bytes wrapped form"?

**sky.cactus** 04:23
The transaction trie should already be `rlp(index) => transaction_bytes`.

**lightclient** 05:27
<@!301186049323958275> i assume he means the format they are sent over the wire, e.g. `rlp(1 || payload)`

**lightclient** 05:28
currently, the spec specifies that the byte representation of a 2930 tx is `1 || payload` - so that is what `transaction_bytes` would be in the transaction trie, rather than the wrapped version

**sky.cactus** 05:35
Ah.

**sky.cactus** 06:24
I think the correct change would be the other way around, and in fact we sort of tried this but it didn't go over well on the Berlin timeline so we dropped it.

**sky.cactus** 06:24
Actually, I don't think it is `rlp(1 || payload)` over devp2p right now?

**sky.cactus** 06:24
I think it is `rlp([1 || payload, 1 || payload, legacy, legacy, 1 || payload])`

**holiman** 07:42
<@!213672586264051717> I'm not 100% sure what you mean either. Could you make a concrete example of exactly what you would rather do, in which context?

**0xraino** 15:29
Hmm. As I understood it from https://github.com/ethereum/pm/issues/231#issuecomment-739998185, _each_ transaction is has the byte string prefix. Does that align with what others were thinking? <@!543900561460822016> <@!429719902363058177> 

here's what I'm talking about concretely, <@!211091239112671234>
*Opaque Bytes* (used for the wire)
```
0xb8c101f8be01010a8301e24194000000000000000000000000000000000000aaaa8080f85bf859940000000000000000000000000000000000000000f842a00000000000000000000000000000000000000000000000000000000000000000a0000000000000000000000000000000000000000000000000000000000000000080a082dc119130f280bd72e3fd4e10220e35b767031b84b8dd1f64085e0158f234dba072228551e678a8a6c6e9bae0ae786b8839c7fda0a994caddd23910f45f385cc0
```
*What You Guys Have For Transaction Trie Values*
```
0x01f8be01010a8301e24194000000000000000000000000000000000000aaaa8080f85bf859940000000000000000000000000000000000000000f842a00000000000000000000000000000000000000000000000000000000000000000a0000000000000000000000000000000000000000000000000000000000000000080a082dc119130f280bd72e3fd4e10220e35b767031b84b8dd1f64085e0158f234dba072228551e678a8a6c6e9bae0ae786b8839c7fda0a994caddd23910f45f385cc0
```
(The only difference is the byte string prefix at the front I believe)

If my understanding above is correct in my response to <@!301186049323958275>  that _each_ transaction is byte string prefixed for the wire, I think it might be more elegant to have that be the value inserted into the transaction trie as well.

**holiman** 15:35
<@!206016661470314496> any thoughts on the matter?

**holiman** 15:38
<@!213672586264051717> in your example, where we 'wrap'  transaction going into the trie... What would a legacy-transaction going into the trie look like? Would it also be wrapped into a list?

**0xraino** 15:39
It would look like the legaxy tx here: https://github.com/ethereum/pm/issues/231#issuecomment-739998185

**0xraino** 15:43
So legacy txs would be inserted into the trie how they've always been

**sky.cactus** 15:47
The thing lightclient posted is correct I believe, but that doesn't align with what I'm interpreting you to be saying.

**sky.cactus** 15:47
I suspect I'm misinterpreting what you are saying.

**draganrakita** 15:49
This is correct. My thought about matter is that wrap bytes (in this case `0xb8c1`) are needed for wire transfer and that is why we use them, but are not needed in calculating trie root and can be omitted.

**draganrakita** 15:50
If we want in future to use ssz or other format, using rlp wrap here is one more downside


### 2021-01-27

**0xraino** 00:43
I checked if I can import the blocks with what y'all did and I can, it's all good. 🥳

**holiman** 15:11
Ok, I've prepped a genesis: https://gist.github.com/holiman/b2c32a05ff2e2712e11c0787d987d46f

**jochembrouwer** 22:22
Just to verify, the `yParity` in EIP-2930, this is the recovery bit of the ECDSA signature, right?

**lightclient** 23:01
<@!508125616940515329> yes

**jochembrouwer** 23:06
Thanks 🙂


### 2021-01-28

**sky.cactus** 03:21
To be explicit:
> The parity (0 for even, 1 for odd) of the y-value of a secp256k1 signature.

**jochembrouwer** 10:13
Does someone have some EIP2930 sample transactions? I want to check if the hash of my transaction and the signature is correct. A test block would be fine too.

**sky.cactus** 10:40
We should try to get some test cases into the EIP at this point I think.

**sky.cactus** 10:41
So once you *do* find some, it would be valuable to format them in an easy to re-use way and get them included.

**sky.cactus** 10:41
`{ <transaction_object> } => <transaction_hash>` or something?

**sky.cactus** 10:41
Where `transaction_object` is a JSON structure perhaps?

**sky.cactus** 10:41
The goal being to make sure everyone is going all the way from JSON => RLP => hash the same way.

**jochembrouwer** 12:39
Yes or some ethereum/tests cases in general, that'd be great

**jochembrouwer** 12:39
Especially Blockchain tests

**jochembrouwer** 12:58
Does your PR in Geth have blockchain test cases <@543900561460822016> ?

**jochembrouwer** 12:58
(For EIP2930)

**jochembrouwer** 13:36
<@!301186049323958275> I am slightly confused about `TransactionType || TransactionPayload`. Your EIP (2718) states that `TransactionType` is a byte, and `TransactionPayload` is a byte array. If I concatenate those, do I get a byte *array* or a byte? This depends on how this byte(-array) concatenation operation is defined. I'm assuming this should return bytes?

**sky.cactus** 13:46
Yes, you get a byte array out.

**sky.cactus** 13:47
```
0x5 || [0x1, 0x2, 0x3, 0x253, 0x254] => [0x5, 0x1, 0x2, 0x3, 0x253, 0x254]
```

**sky.cactus** 13:47
In JS this would be presented as the spread operator:
```ts
[TransactionType, ...TransactionPayload]
```

**lightclient** 13:55
<@!508125616940515329> : Yes, <@!211091239112671234> made some block tests in `core/testdata` and there some individual tx tests in `core/types/transaction_test.go`:
* https://github.com/ethereum/go-ethereum/tree/ac8e5900e6d38f7577251e7e36da9b371b2e5488/core/testdata
* https://github.com/ethereum/go-ethereum/blob/ac8e5900e6d38f7577251e7e36da9b371b2e5488/core/types/transaction_test.go#L118

**jochembrouwer** 13:55
Great, thanks 😄

**jochembrouwer** 14:08
<@!543900561460822016> if I take the RLP of https://github.com/ethereum/go-ethereum/blob/ac8e5900e6d38f7577251e7e36da9b371b2e5488/core/testdata/acl_block_1.json, and decode it, I get the first transaction (so the access list one), which is of type Byte, and the second transaction (legacy) is of type ByteArray. Doesn't this violate <@!301186049323958275>'s spec? Shouldn't the access list tx be encoded as `[0x01, RLP(EIP2930Transaction)]` ?

On the other hand, I guess this makes more sense, otherwise you could have typed transactions which have a byte array of length of the legacy transaction, and then you don't know what transaction it is (since first field of legacy transaction is nonce)

**lightclient** 14:17
in the block, the typed txs should be encoded `rlp(type || rlp(payload)`

**lightclient** 14:17
are you seeing something different?

**jochembrouwer** 14:18
If I RLP decode the block, then the transaction at index 0 is a Byte array for me which starts with 0x01. I cannot RLP decode that one

**jochembrouwer** 14:19
Sorry, it is actually a bytes type, but I should be able to decode that if it should be encoded `rlp(type || rlp(payload))`

**lightclient** 14:22
i think the bytes type you're seeing is already the outer `rlp` byte array, so to decode the rest i assume you'll need to pop off the type then use that to choose a decoder for the `payload` (not much of a choice atm)

**jochembrouwer** 14:22
Yeah that would work, I'm just wondering if this violates the spec or not. It doesn't really matter if it violates the spec, but if it does, then the spec should be updated 🙂

**jochembrouwer** 14:23
Just checked, can indeed decode it if I pop off the first byte

**lightclient** 14:23
okay great

**lightclient** 14:26
since tx lists are not "consensus" items, the EIP doesn't specify how they should appear in a list

**lightclient** 14:27
i'm not sure what EIP specifies this, but there was a decision a while back to wrap typed txs in rlp byte strings when they were in lists: https://github.com/ethereum/pm/issues/231#issuecomment-739998185

**jochembrouwer** 14:29
Okay great, thanks for the reference 😄

**sky.cactus** 14:41
https://eips.ethereum.org/EIPS/eip-2976

**0xraino** 16:15
Aren't we supposed to have a `yolov3block` or `berlinblock` field?

**holiman** 16:54
Yup, most def. My bad (doesn't affect the hash though)

**0xraino** 17:04
ok, I added
```
    "yolov3Block": 0,
```

**holiman** 20:14
I've updated the gist now. I'll try to get this (https://github.com/ethereum/go-ethereum/pull/22213) merged first, then rebase the 2718-PR on top of it, and then I can run yolov3 off the 2718-PR. Hoping to get something up tomorrow


### 2021-01-29

**holiman** 10:00
So, so the 2565 is merged, the 2930 is rebased. I can now run yolov3 off the 2718-PR, and I'll try to get the sealer + explorer + faucet deployed today. I'll reuse the same nodekey and ip as the yolov2, so the same bootnode can be reused

**holiman** 10:00
cc <@!213672586264051717> and <@!429719902363058177> and <@!489256758989029405> ^

**draganrakita** 10:12
<@!211091239112671234> can you share bootnodes for yolo3 or point me to geth file? i dont have yolo2 spec in OE.

**holiman** 10:15
I'm hoping to be able to reuse this: 
```
var YoloV3Bootnodes = []string{
    "enode://9e1096aa59862a6f164994cb5cb16f5124d6c992cdbf4535ff7dea43ea1512afe5448dca9df1b7ab0726129603f1a3336b631e4d7a1a44c94daddd03241587f9@3.9.20.133:30303",
}
```

**holiman** 11:19
(it looks like I can, have the IP and the nodekey. Unfortunately I've got to go AFK for a couple of hours, but will try to get it up during the afternoon)

**holiman** 15:01
First typed transaction on an ethereum network: https://explorer.yolov3.ethdevops.io/tx/0xaa59231b56a1574aa7c068fbec11f1bf268c7c7f9e7ee4770085c9f130e984c8/internal-transactions

**0xraino** 15:07
It looks like I'm already importing block ~155,000 even though it should only be on block ~300?

**0xraino** 15:07
Are there still yolov2 nodes in the bootnode's peer table?

**holiman** 15:08
We don't run any

**holiman** 15:08
The network id is changed, though,

**holiman** 15:09
So you need to bump it by one

**holiman** 15:09
It's a different genesis hash though, so that really shouldn't happen either way

**0xraino** 15:09
true

**0xraino** 15:29
```
2021-01-29 09:27:53.272-06:00 | EthScheduler-Services-5 (importBlock) | INFO  | FullImportBlockStep | Import reached block 200 (0x6ebc..71e5), - Mg/s, Peers: 1
2021-01-29 09:27:53.372-06:00 | EthScheduler-Services-5 (importBlock) | WARN  | MainnetTransactionProcessor | Invalid transaction: transaction was meant for chain id 133519467574834 and not this chain id 133519467574835
2021-01-29 09:27:53.373-06:00 | EthScheduler-Services-5 (importBlock) | INFO  | AbstractBlockProcessor | Block processing error: transaction invalid 'WRONG_CHAIN_ID'. Block 0xddcb09d97c89ba1b901d32164e269ab12d66e4785922248e9282e8f6b34da24f Transaction 0xb923c84072725fd48035d7c1fcd178aa2ff9a187e9ee3fc984df641577d7ce94
2021-01-29 09:27:53.381-06:00 | EthScheduler-Services-5 (importBlock) | WARN  | PipelineChainDownloader | Invalid block detected.  Disconnecting from sync target. Failed to import block: Invalid block at #278 (0xddcb09d97c89ba1b901d32164e269ab12d66e4785922248e9282e8f6b34da24f)
```

**0xraino** 15:39
It's a legacy tx and seems to have the yolov2 chainid 🤔

**draganrakita** 16:43
Okay getting same error as <@213672586264051717> "Stage 1 block verification failed for 0xddcb…a24f: Error(Transaction(InvalidChainId),"

**holiman** 17:08
Oh cool!

**holiman** 17:09
That's interesting. I guess we'll have to wipe some blocks then. Thanks for joining up and help discovering it!

**holiman** 17:10
Don't expect it to be up again tonight, but I'll let you know when it's debugged, fixed and up again

**holiman** 17:23
Ah, may actually be very trivial
```
> eth.chainId()
"0x796f6c6f7632"
```
Which is `133519467574834`. Must have missed some copy-replace somwhere...

**holiman** 17:27
Yup, found it, pushed a fix, now getting
```
ERROR[01-29|18:27:14.658] 
########## BAD BLOCK #########
Chain config: {ChainID: 133519467574835 Homestead: 0 DAO: <nil> DAOSupport: true EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, YOLO v3: 0, Engine: clique}

Number: 278
Hash: 0xddcb09d97c89ba1b901d32164e269ab12d66e4785922248e9282e8f6b34da24f


Error: invalid chain id for signer
##############################
```

**holiman** 17:45
Hm, went quicker than I thought, it's up again, I wiped all old data and started over from genesis

**holiman** 17:45
I'll shoot in some transactions again

**holiman** 17:53
Sent out a few txs now, like this: 
```
addr="0x0000000000000000000000000000000000001337"
skey="0x0000000000000000000000000000000000000000000000000000000000000000"
al =  [{"address": addr,"storageKeys": [skey]}]
eth.sendTransaction({from: eth.accounts[0] , to: eth.accounts[0] , accessList: al })
al[0].storageKeys.push("0x0000000000000000000000000000000000000133700000000000000000000000")
eth.sendTransaction({from: eth.accounts[0] , to: eth.accounts[0] , accessList: al })
eth.sendTransaction({from: eth.accounts[0] , to: eth.accounts[0] , accessList: al })
eth.sendTransaction({from: eth.accounts[0] , to: eth.accounts[0] , accessList: al })
al.push(al[0])
al.push(al[0])
eth.sendTransaction({from: eth.accounts[0] , to: eth.accounts[0] , accessList: al })

```

**holiman** 17:53
There's nothing meaningfully deployed yet, next step would be to populate some contracts which can read/write slots

**holiman** 17:54
One issue with geth is that `eth.getTransaction` displays all txs as if they were of the old type

**holiman** 17:54
(in the console, at least)

**holiman** 18:07
ok, fixed 
```
> eth.getTransaction("0x70c0d568f790ee752c9f86073f7687e286b919add9e1d768dc6c5f1812a364f7")
{
  accessList: [{
      address: "0x0000000000000000000000000000000000001337",
      storageKeys: ["0x0000000000000000000000000000000000000000000000000000000000000000", "0x0000000000000000000000000000000000000133700000000000000000000000"]
  }, {
      address: "0x0000000000000000000000000000000000001337",
      storageKeys: ["0x0000000000000000000000000000000000000000000000000000000000000000", "0x0000000000000000000000000000000000000133700000000000000000000000"]
  }, {
      address: "0x0000000000000000000000000000000000001337",
      storageKeys: ["0x0000000000000000000000000000000000000000000000000000000000000000", "0x0000000000000000000000000000000000000133700000000000000000000000"]
  }],
  blockHash: "0xb9d10ad1627ecdb153d857e5f71b0f6fc7d8b2f1c0b174673a1d80ae3a7cf133",
  blockNumber: 38,
  chainId: "0x796f6c6f7633",
  from: "0x0000000000000000000000000000000000000000",
  gas: 39600,
  gasPrice: 1000000000,
  hash: "0x70c0d568f790ee752c9f86073f7687e286b919add9e1d768dc6c5f1812a364f7",
  input: "0x",
  nonce: 4,
  r: "0x9e41e382c76d2913521d7191ecced4a1a16fe0f3e5e22d83d50dd58adbe409e1",
  s: "0x7c0e036eff80f9ca192ac26d533fc49c280d90c8b62e90c1a1457b50e51e6144",
  to: "0x8a8eafb1cf62bfbeb1741769dae1a9dd47996192",
  transactionIndex: 0,
  type: "0x1",
  v: "0x0",
  value: 0
}
```

**holiman** 18:07
(`from` field is screwed up though)

**lightclient** 21:33
is there a password for the ethstats?

**lightclient** 21:36
```
Stats login failed                       err=unauthorized
```

**0xraino** 21:37
I don't need to enter anything at https://yolov3.ethdevops.io/

**lightclient** 21:38
oh i meant for sending stats from my client

**0xraino** 21:38
ahh

**0xraino** 21:38
I haven't set that up yet

**draganrakita** 21:43
It seems fine now, currently importing: `Imported #958 0x2be3…90aa (0 txs, 0.00 Mgas, 1 ms, 0.59 KiB)`

**0xraino** 23:24
Yup, also importing `{"timestamp":"2021-01-29T23:23:57,221","level":"INFO","thread":"EthScheduler-Workers-3","class":"PersistBlockTask","message":"Imported #1,365 / 0 tx / 0 om / 0 (0.0%) gas / (0x78d8c49d571c204f2c973e9f8578772bd663d9606d71c38e4be035b64369f106) in 0.001s. Peers: 1","throwable":""}`


### 2021-01-30

**holiman** 08:13
'yolov3' I think. Same as last + 1

**holiman** 08:13
I can verify it later

**lightclient** 14:18
okay that was it, thanks

**holiman** 18:28
I've added some contracts, which can read/write arbitrary slots, and also some proxy contracts which can proxy in various ways: https://gist.github.com/holiman/cda85f948d7b701de9baa5c90a330ad3


### 2021-02-01

**0xraino** 16:05
how's <@&652918665943056397> going on yolov3 support?

**tkstanczak** 17:02
hi <@!213672586264051717>, I think we will sync it the next weekend, we have the code so I think it will go smoothly

**tkstanczak** 17:02
<@!429719902363058177> can you share the chainspec with us?

**tkstanczak** 17:02
have you already converted from the geth format?

**tkstanczak** 17:02
(it will allows us to avoid having inconsistencies with your chainspec format for the new eips)

**tkstanczak** 17:03
we can share our EIP-1559 chainspec that you can use if you haven't synced there yet

**tkstanczak** 17:04
(https://github.com/NethermindEth/nethermind/blob/master/src/Nethermind/Chains/eip1559.json)

**draganrakita** 17:05
Hello <@!489256758989029405>. Here is spec: https://github.com/openethereum/openethereum/blob/dev/crates/ethcore/res/chainspec/yolo3.json

**draganrakita** 17:07
Maybe can be useful, here is json test in format of state test from `ethereum/tests`. https://github.com/openethereum/openethereum/blob/dev/crates/ethcore/res/local_tests/chain/eip2930.json

**draganrakita** 17:09
And here is spec for that test: https://github.com/openethereum/openethereum/blob/dev/crates/ethcore/res/chainspec/test/eip2930_test.json


### 2021-02-02

**tkstanczak** 13:45
thanks a lot


### 2021-02-04

**tkstanczak** 21:38
is there ethstats for YOLOv3?

**lightclient** 21:47
<@!489256758989029405> should be here: https://yolov3.ethdevops.io/

**tkstanczak** 23:11
thanks <@!543900561460822016>

**tkstanczak** 23:40
this is not accepted: eth.65 chain: 133519467574835 | diff: 1 | best: 0x374f07...14101a | genesis: 0x374f07...14101a | fork: d868ad56 0

**tkstanczak** 23:40
are the values correct from your perspective?

**tkstanczak** 23:44
hmm genesis hash is same as in holiman's info

**tkstanczak** 23:56
ok, I am getting these from other nodes so should be fine: eth.65 chain: 133519467574835 | diff: 72107 | best: 0x822aff...da7f82 | genesis: 0x374f07...14101a | fork: d868ad56 0


### 2021-02-05

**tkstanczak** 00:32
any idea why Geth would disonnect us after we send the GetBlockBodiesMessage?
[attachment: unknown.png]

**lightclient** 00:36
i think the only time geth disconnect is if it can't decode a message

**lightclient** 00:39
<@!489256758989029405> if you try connecting to me i can check my logs and see the disconnect reason

**lightclient** 00:39
`enode://ad67cc27a6e0049948b8cb38a62039ce79371521743e656e38fc7029d0acebcddac0150718e1f577b5cc370aabf28763b050ae831c77ad54e2a0288c1ee13c91@quilt.link:30307`

**tkstanczak** 00:40
ooh, thanks, let me try now

**lightclient** 00:40
just let me know the timestamp of the disconnect and i'll check

**tkstanczak** 00:41
yeah, will send you the trace in a moment

**tkstanczak** 00:41
already got a disconnect

**tkstanczak** 00:42
[attachment: message.txt]

**tkstanczak** 00:42
00:41:41.410971 DISCONNECT Remote ClientQuitting channel disconnected

**lightclient** 00:43
sorry, could you try once more? i needed to increase my log level

**tkstanczak** 00:43
sure

**tkstanczak** 00:46
00:45:16.341322 DISCONNECT Remote ClientQuitting channel disconnected

**tkstanczak** 00:46
00:45:15.780501 <<< p2p Hello(Nethermind/v1.10.17-13-736553014-20210205/X64-macOS/5.0.1-servicing.20575.16, eth62, eth63, eth64, eth65, wit0)
  00:45:15.780833 >>> p2p Hello(Geth/v1.9.26-unstable-03b652e5-20210129/linux-amd64/go1.15.6, eth64, eth65)
  00:45:15.780992 <<< eth65 eth.65 chain: 133519467574835 | diff: 1 | best: 0x374f07...14101a | genesis: 0x374f07...14101a | fork: d868ad56 0
  00:45:15.812318 >>> eth65 eth.65 chain: 133519467574835 | diff: 72501 | best: 0x01bc55...329596 | genesis: 0x374f07...14101a | fork: d868ad56 0
  00:45:15.812394 adding node to refresh queue
  00:45:15.812556 <<< eth65 GetBlockHeadersMessage(0|0x01bc55951b31ca00ba96d5af70d68a943ec2295e273d4eb4d103cbb171329596, 1)
  00:45:15.844464 >>> eth65 BlockHeadersMessage(1)
  00:45:16.237371 <<< eth65 GetBlockHeadersMessage(0|, 192)
  00:45:16.307843 >>> eth65 BlockHeadersMessage(192)
  00:45:16.308398 <<< eth65 GetBlockBodiesMessage(4)
  00:45:16.341322 DISCONNECT Remote ClientQuitting channel disconnected

**tkstanczak** 00:47
messages sent by you are >>>

**tkstanczak** 00:47
sent by us are <<<

**tkstanczak** 00:47
so you respond with headers

**tkstanczak** 00:47
and then we asked for bodies

**tkstanczak** 00:47
and this does not come back

**lightclient** 00:48
this is what's showing up for me as the disconnect reason:
```
DEBUG[02-05|01:44:45.713] Message handling failed in `eth`         id=a26bdd56
bbd54ff1 conn=inbound err=EOF
```
i think EOF usually means it was trying to decode the message, but reached EOF before completing the decode, but let me see

**tkstanczak** 00:49
:0

**tkstanczak** 00:49
amazing

**tkstanczak** 00:49
you think it is more likely the frame or the RLP serializer?

**lightclient** 00:50
i would guess the serializer, but i'm trying to check where this error bubbles up from

**lightclient** 00:51
i take that back, i think it reached EOF trying to read the frame

**lightclient** 00:53
hmm actually i can't tell between the two, would need to add some more info to the log to tell

**tkstanczak** 00:56
what would help you the most, our frame with macs or just the payload?

**tkstanczak** 00:58
SENDING Nethermind.Network.P2P.Subprotocols.Eth.V62.GetBlockBodiesMessage
158601f085f884a0c7ece0d6e40a7007
4d02a98515d93a2f3ca335c33aca63a7
f75e952e7f35cae2a0da597479bfc052
ce18fe5aa53fca3a20e7a3bdae33883c
7129c2e89ab0bcc4fea0b9d10ad1627e
cdb153d857e5f71b0f6fc7d8b2f1c0b1
74673a1d80ae3a7cf133a0aab40151d6
f461753740dd40ca56b2746da428c677
f483bfbacc4671695273cb0000000000

**tkstanczak** 00:58
0s are padding at the end

**tkstanczak** 00:59
a0 is where each of the hashes starts

**tkstanczak** 01:00
a0c7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2

**tkstanczak** 01:01
a0da597479bfc052ce18fe5aa53fca3a20e7a3bdae33883c7129c2e89ab0bcc4fe

**lightclient** 01:01
is the long string your payload?

**tkstanczak** 01:01
yes

**tkstanczak** 01:02
not sure about the start of it yet

**tkstanczak** 01:02
1586

**lightclient** 01:02
okay, i can't seem to decode it with rlp

**lightclient** 01:02
```
rlpdump --hex 158601f085f884a0c7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2a0da597479bfc052ce18fe5aa53fca3a20e7a3bdae33883c7129c2e89ab0bcc4fea0b9d10ad1627ecdb153d857e5f71b0f6fc7d8b2f1c0b174673a1d80ae3a7cf133a0aab40151d6f461753740dd40ca56b2746da428c677f483bfbacc4671695273cb0000000000
15
01f085f884a0
[
rlp: element is larger than containing list
```

**tkstanczak** 01:02
it is not RLP

**tkstanczak** 01:02
it starts later, let me fin the beginning

**lightclient** 01:02
oh i see

**lightclient** 01:03
```
rlpdump --hex f884a0c7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2a0da597479bfc052ce18fe5aa53fca3a20e7a3bdae33883c7129c2e89ab0bcc4fea0b9d10ad1627ecdb153d857e5f71b0f6fc7d8b2f1c0b174673a1d80ae3a7cf133a0aab40151d6f461753740dd40ca56b2746da428c677f483bfbacc4671695273cb
[
  c7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2,
  da597479bfc052ce18fe5aa53fca3a20e7a3bdae33883c7129c2e89ab0bcc4fe,
  b9d10ad1627ecdb153d857e5f71b0f6fc7d8b2f1c0b174673a1d80ae3a7cf133,
  aab40151d6f461753740dd40ca56b2746da428c677f483bfbacc4671695273cb,
]
```

**lightclient** 01:03
this looks like it

**tkstanczak** 01:03
yeah, so this message has it

**tkstanczak** 01:04
not sure about this: 158601f085

**tkstanczak** 01:08
was there any change in framing / serialization in this version of Geth?

**tkstanczak** 01:08
(I assume it is us but just in case, I ask)

**tkstanczak** 01:09
it can be: 1) framing 2)snappy 3) rlp

**lightclient** 01:09
i don't believe there was

**lightclient** 01:09
but i'm not familiar enough with the rlpx impl to determine what's going wrong if the error is happening there

**tkstanczak** 01:10
15 is the packet type I think

**tkstanczak** 01:10
not sure about this yet: 8601f085

**tkstanczak** 01:17
0x15 is 21 which is adaptive id 16(p2p) +5(eth62.getblockbodies)

**tkstanczak** 01:18
then 0x86 is 134 which is content length

**tkstanczak** 01:22
then 0x01 which length of length (1)

**tkstanczak** 01:51
this is snappy: 01f085

**tkstanczak** 01:51
header for the snappy message

**tkstanczak** 01:51
all looks good when sending

**tkstanczak** 01:56
ok, interesting

**tkstanczak** 01:56
you are actually sending bodies back

**tkstanczak** 01:56
our logger just not very good

**tkstanczak** 01:57
interesting that you found in your logs EOF

**tkstanczak** 01:57
might be something else, unrelated

**tkstanczak** 04:38
all good I think

**draganrakita** 07:59
<@!211091239112671234>, <@!213672586264051717>  just to sync on jsonrpc, what field did you use for access list tx and receipt. For type i can see it as "type":0, "type":1 and for access list is "accessList", for field inside access list "address" and "storageKeys"?

**holiman** 08:03
Yes, looks right. See example here: https://github.com/ethereum/go-ethereum/pull/21502#issuecomment-758659399

**holiman** 08:04
So it's all good then? Ping again if we need to investigate something more

**adria0** 08:27
But are we changing the JSON-RPC object schemas to add information about typed transactions, or not yet? I expected this to be in a future EIP

**holiman** 08:39
It's not changing for legacy txs... but yes, I see it as a given that we need to extend the json-rpc format to convey the new information


### 2021-02-06

**ryanleeschneider** 00:16
The EIP-2930 spec doesn't explicitly say that the tx hash of an access list tx is `keccak256(rlp([1, chainId, nonce, gasPrice, gasLimit, to, value, data, access_list]))` but I assume that's the case since that's what the signature values are over?

**lightclient** 00:47
<@!388751025789468672> no it's actually `keccak(1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list])`

**lightclient** 00:48
although it isn't really explicit, it is implicit since the inner value above is the "consensus" serialization of the tx and a tx hash should be the keccak of the consensus serialization

**ryanleeschneider** 00:59
Thanks ya that makes sense, it might make the EIP a little more readable/easier to implement if that part was spelled out but not sure if we want to make changes to the EIP at this stage.

**0xraino** 01:00
Hmm, i need to double check that in the besu code then. We might have the hash calced differently right now

**ryanleeschneider** 01:04
My reading of the besu code was that it's the same since besu takes the hash of the output of `encodeForTransactionTrie` but entirely possible I'm reading it wrong.

**sky.cactus** 01:28
I believe it is specified explicitly in 2718.

**sky.cactus** 01:28
<@388751025789468672>

**sky.cactus** 01:29
Oh, no, sorry.  There is another EIP for typed transactions over gossip.

**0xraino** 01:32
<@!543900561460822016> Can I get the output of
```
curl -X POST --data '{"jsonrpc":"2.0","method":"eth_getTransactionByBlockNumberAndIndex","params":["5933", "0x1"], "id":1}' http://localhost:8545 | jq .hash
```
?

**sky.cactus** 01:35
<@388751025789468672> My weak vote would be `number` for the transaction type since we know it fits within 52 bits.

**lightclient** 03:23
<@!213672586264051717>:
```
$ curl -H "Content-Type: application/json" -X POST --data '{"jsonrpc":"2.0","method":"eth_getTransactionByBlockNumberAndIndex","params":["0x172d", "0x1"], "id":1}' http://localhost:8845
{"jsonrpc":"2.0","id":1,"result":{"blockHash":"0xd7d23c3e1c53d2eab693e3634919734862de721d4b62b363df7cd1ca2f945147","blockNumber":"0x172d","from":"0x8a8eafb1cf62bfbeb1741769dae1a9dd47996192","gas":"0x1aa3d","gasPrice":"0x3b9aca00","hash":"0xecaae71dd7a18d9285b3066fb73b367e7032918c9ef0d9cd0ee6d3b3682bc298","input":"0x608060405234801561001057600080fd5b50610102806100206000396000f3fe608060405260043610601f5760003560e01c8063776d1a0114603c576020565b5b600054366000803760008036600034855af13d6000803e3d6000f35b348015604757600080fd5b50608760048036036020811015605c57600080fd5b81019080803573ffffffffffffffffffffffffffffffffffffffff1690602001909291905050506089565b005b806000806101000a81548173ffffffffffffffffffffffffffffffffffffffff021916908373ffffffffffffffffffffffffffffffffffffffff1602179055505056fea2646970667358221220760de2cebae79f98c3d8942612054e6b07c58ddfa7c1e444279be7f14203fb9f64736f6c63430007040033","nonce":"0x9","to":null,"transactionIndex":"0x1","value":"0x0","v":"0xf2ded8deec8a","r":"0xede1aa481056999cbb47115822eec5eb146ec5ef014168f922c500ddd6533218","s":"0x283ad325bc33d15407c0fe7bf04bf736b50acc6358b9975dd3419ef49bf8109c"}}
```

**sky.cactus** 14:11
Soo... the spec for 2930 needs to be updated.  😖

**sky.cactus** 14:12
From 2718 (for very good reason):
> All signatures for future transaction types **SHOULD** include the TransactionType as the first byte of the signed data. This makes it so we do not have to worry about signatures for one transaction type being used as signaturese for a different transaction type.
> 
> While it is strongly recommended that all future transactions sign the first byte to ensure that there is no problem with signature reuse, the authors acknowledge that this may not always make sense or be possible. One example where this isn’t possible is wrapped legacy transactions that are signature compatible with the legacy signing scheme. Another potential situation is one where transactions don’t have a signature in the traditional sense and instead have some other mechanism for determining validity.

**sky.cactus** 14:13
Then over in 2930:
> The `yParity, senderR, senderS` elements of this transaction represent a secp256k1 signature over `keccak256(rlp([1, chainId, nonce, gasPrice, gasLimit, to, value, data, access_list]))`.

**sky.cactus** 14:13
The transaction type is *not* the first byte of the signed data, which can lead to signature collisions between transaction types.

**sky.cactus** 14:14
It should be:
```
keccak256(1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list]))
```

**sky.cactus** 14:17
https://github.com/ethereum/EIPs/pull/3253

**sky.cactus** 14:18
Thanks for catching that <@489256758989029405>!

**draganrakita** 16:43
Hm, i already asked about this here: https://discord.com/channels/595666850260713488/779922457631916064/783622165220032533
In OE, hash for **signing** is implemented as in spec `keccak256(rlp([1, chainId, nonce, gasPrice, gasLimit, to, value, data, access_list])`.

**draganrakita** 16:45
Should i change this, it makes a lot of sense for it to be `keccak256(1 || ...)`.

**sky.cactus** 22:36
Yes.  Spec already updated.  🙂

**tkstanczak** 22:49
how about using the same format for the wire and for the TxRoot calculation? (so remove the rlp wrapper from the wire?

**tkstanczak** 22:50
then we have the same thing in txroot, eth protocol and signing

**tkstanczak** 22:50
1||rlp(...)

**tkstanczak** 22:50
now in the wire we do rlp(1||rlp(...))

**tkstanczak** 22:52
now we send bloks with transaction lists that are inconsistent in format with the format used for txroot calculation

**sky.cactus** 22:59
I believe it is already the same format on the wire?

**sky.cactus** 23:00
This isn't what is on the wire I believe.  `rlp([1||rlp(...), 1||rlp(...), ...])`

**tkstanczak** 23:01
nope

**sky.cactus** 23:01
Hmm, actually maybe that is what it used to be.

**sky.cactus** 23:01
I vaguely remember a debate about this...

**tkstanczak** 23:01
on the wire currently we have rlp(rlp(1||rlp(...)), rlp(1||rlp(...)), rlp(1||rlp(...)) ...

**tkstanczak** 23:02
how the hell this got censored

**sky.cactus** 23:02
You need code block, `||` is spoiler tag in discord.

**tkstanczak** 23:02
cool

**tkstanczak** 23:03
||I can see dead people||

**sky.cactus** 23:09
Looking at the spec, this is not what I see.

**sky.cactus** 23:11
I see `rlpEncode([1||rlpEncode(...), 1||rlpEncode (...), ...])`

**tkstanczak** 23:14
looking at what I receive from the network on yolov3 this is what I receive, hmmm

**tkstanczak** 23:14
each tx is packed with its own rlp

**tkstanczak** 23:15
maybe so far I only got blocks with one transaction

**tkstanczak** 23:15
but then I would detect additional rlp wrapping on the sequence anyway

**sky.cactus** 23:15
Given that RLP is recursive, you will have a leading length byte for each item in the array.

**sky.cactus** 23:15
This is just how you encode RLP lists of byte arrays.

**tkstanczak** 23:16
hmmm

**tkstanczak** 23:16
so it is treated as byte arrays, I see

**tkstanczak** 23:16
ok

**sky.cactus** 23:16
The wire payload for transaction list is `rlp([bytes, bytes, bytes, ...])`

**tkstanczak** 23:16
makes sense

**sky.cactus** 23:17
Actually, that may not be strictly true... Legacy transactions may be lists... We discussed and I don't remember what we landed on...

**tkstanczak** 23:18
hmmmm

**sky.cactus** 23:18
Yeah, legacy is a list.  So `rlp([bytes, [...], bytes, bytes, [...], ...])`

**tkstanczak** 23:18
did we change Receipts eth message format so it includes tx types?

**tkstanczak** 23:18
otherwise we cannot verify receipt root when receiving the data from peers

**sky.cactus** 23:18
Where `bytes` is a typed transaction and `[...]` is a legacy transaction.

**tkstanczak** 23:18
hmmm, can we

**tkstanczak** 23:18
we can

**tkstanczak** 23:19
but need to match it with transactions

**tkstanczak** 23:19
ok

**sky.cactus** 23:19
Yeah: https://eips.ethereum.org/EIPS/eip-2718#receipts

**sky.cactus** 23:20
Basically the exact same enveloping as for transactions in a block.

**sky.cactus** 23:20
Hmm, does devp2p have receipts?  It appears I may have forgotten to add them to the wire spec.

**tkstanczak** 23:21
eth63

**tkstanczak** 23:21
fast sync uses receipts

**tkstanczak** 23:22
now you will not be able to verify them without loading block bodies

**tkstanczak** 23:22
and deserializing it

**tkstanczak** 23:22
to extract the tx types

**tkstanczak** 23:22
so you can guess what tx types are there

**tkstanczak** 23:22
but I think

**tkstanczak** 23:22
we will actually send these receipts concatenated

**sky.cactus** 23:22
I'll get the receipts added to spec when I'm at a computer.  Will be the same as transactions in how it works.

**tkstanczak** 23:22
so this is fine

**tkstanczak** 23:23
I think it is already there: TransactionType || TransactionPayload is a valid transaction and TransactionType || ReceiptPayload is a valid transaction receipt where TransactionType identifies the format of the transaction and *Payload is the transaction/receipt contents, which are defined in future EIPs.

**tkstanczak** 23:24
just worth to mention that et62 Transactions and eth Receipts are changing

**tkstanczak** 23:24
but they are not really changing

**tkstanczak** 23:24
they still send receipts and transactions

**tkstanczak** 23:24
I even have it here:

**tkstanczak** 23:24
public class TxReceipt
    {
        /// <summary>
        /// EIP-2718 transaction type
        /// </summary>
        public byte TransactionType { get; set; }

**sky.cactus** 23:27
<https://eips.ethereum.org/EIPS/eip-2976> needs to define the change to `GetReceipts` and it's associated response.

**sky.cactus** 23:56
Is there no devp2p endpoint for asking for specific receipts by hash?


### 2021-02-07

**pipermerriam** 14:54
Nether receipt or transaction. Only referenced by block hash

**sky.cactus** 15:04
There is `GetPooledTransactions` which appears to fetch transactions by hash.  I'm just surprised there isn't a similar one for receitps.

**pipermerriam** 15:12
Only available for transactions in the pool

**pipermerriam** 15:13
(and in theory only for transactions that have been advertised )

**sky.cactus** 15:13
Not available for historic transactions?

**pipermerriam** 15:45
Not that I'm aware of

**pipermerriam** 15:45
In theory clients could do so but I'm not sure whether any actually do

**holiman** 18:05
Only for advertised and still in pool ,iirc it says explicitly in the eip (or rather strongly recommends)


### 2021-02-08

**0xraino** 15:00
<@!543900561460822016> , compare output for this command?
```
 7 ~/wrk/besu yolov3 ⁘ curl -X POST --data '{"jsonrpc":"2.0","method":"eth_getTransactionByBlockNumberAndIndex","params":["0x1d", "0x0"], "id":1}' localhost:8545
{
  "jsonrpc" : "2.0",
  "id" : 1,
  "result" : {
    "blockHash" : "0xc7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2",
    "blockNumber" : "0x1d",
    "chainId" : "0x796f6c6f7633",
    "from" : "0x8a8eafb1cf62bfbeb1741769dae1a9dd47996192",
    "gas" : "0x62d4",
    "gasPrice" : "0x3b9aca00",
    "hash" : "0x4443a27a9b95505b8522307937be52a6be5b530d6267de0eb39717a4fd306ce4",
    "input" : "0x",
    "nonce" : "0x0",
    "publicKey" : "0x78988201fbceed086cfca7b64e382d08d0bd776898731443d2907c097745b7324c54f522087f5964412cddba019f192de0fd57a0ffa63f098c2b200e53594b15",
    "raw" : "0xb8a701f8a486796f6c6f763380843b9aca008262d4948a8eafb1cf62bfbeb1741769dae1a9dd479961928080f838f7940000000000000000000000000000000000001337e1a0000000000000000000000000000000000000000000000000000000000000000080a0775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021a06c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9",
    "to" : "0x8a8eafb1cf62bfbeb1741769dae1a9dd47996192",
    "transactionIndex" : "0x0",
    "value" : "0x0",
    "v" : "0xf2ded8deec89",
    "r" : "0x775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021",
    "s" : "0x6c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9"
  }
}% 
```

**lightclient** 15:06
AFK for next 2 hours but will when I return

**draganrakita** 15:24
I changed sign hash and first test data (those 10 blocks that we had as first test) fails with wrong nonce:
```Bad block detected: Error(Execution(InvalidNonce { expected: 0, got: 1 }), State { next_error: None, backtrace: InternalBacktrace { backtrace: None } })```

**draganrakita** 15:26
on block 2:
[attachment: message.txt]

**lightclient** 17:25
<@!213672586264051717> i get the same response

**draganrakita** 17:35
<@!213672586264051717>  <@!543900561460822016> your raw tx has wrapper bytes is that expected?

**lightclient** 17:36
only typed txs have wrappers in the block body

**draganrakita** 17:38
I get that, but you are putting wrapper as part of raw transaction

**draganrakita** 17:38
I would expect there to be only transaction without wrapper

**sky.cactus** 17:42
I would expect similar.

**sky.cactus** 17:42
The raw transaction is the byte array, not an RLP encoded byte array.

**lightclient** 17:44
<@!429719902363058177> i'm not sure i follow?

**sky.cactus** 17:44
I guess I kind of get where the other side is coming from as well.  It leaves a sour taste in my mouth though since legacy transactions are the "sucky thing that we have to lug around" so I'm not a fan of having them dictate the raw format for all future transactions.

**sky.cactus** 17:45
`1||rlp([chainId, ...])` is the raw transaction bytes for typed transactions IMO.

**sky.cactus** 17:46
And `rlp([nonce, ...)])` is the raw transaction for legacy IMO.

**sky.cactus** 17:47
(I realize I may have misread above, if the above is what you already do ignore me)

**draganrakita** 17:50
It is what Micah said. I was talking about "raw" field in rai response.

**lightclient** 17:53
ah okay, yeah in the RPC that seems reasonable

**draganrakita** 20:06
and "hash" in rai response is done over its "raw" transaction and not over  `1|rlp([chainId, ...])`

**draganrakita** 20:08
btw are we nuking yolo3, with change in spec, we will need new test network.

**lightclient** 20:34
<@!213672586264051717> sorry, i made a mistake generating the diff and used your input for both side 😆  here is the correct diff (x is me, y is you):
```
$ diff x y
6a7
>       "chainId":"0x796f6c6f7633",
10c11
<       "hash":"0x212a85be428a85d00fb5335b013bc8d3cf7511ffdd8938de768f4ca8bf1caf50",
---
>       "hash":"0x4443a27a9b95505b8522307937be52a6be5b530d6267de0eb39717a4fd306ce4",
12a14,15
>       "publicKey":"0x78988201fbceed086cfca7b64e382d08d0bd776898731443d2907c097745b7324c54f522087f5964412cddba019f192de0fd57a0ffa63f098c2b200e53594b15",
>       "raw":"0xb8a701f8a486796f6c6f763380843b9aca008262d4948a8eafb1cf62bfbeb1741769dae1a9dd479961928080f838f7940000000000000000000000000000000000001337e1a0000000000000000000000000000000000000000000000000000000000000000080a0775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021a06c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9",
16,26c19
<       "accessList":[
<          {
<             "address":"0x0000000000000000000000000000000000001337",
<             "storageKeys":[
<                "0x0000000000000000000000000000000000000000000000000000000000000000"
<             ]
<          }
<       ],
<       "type":"0x1",
<       "chainId":"0x796f6c6f7633",
<       "v":"0x0",
---
>       "v":"0xf2ded8deec89",
```

**lightclient** 20:35
sorry, are you getting the same hash as geth is in the input above? (`0x212a85be428a85d00fb5335b013bc8d3cf7511ffdd8938de768f4ca8bf1caf50`)

**draganrakita** 21:11
yes, it is same. <@!543900561460822016> 
```
{"jsonrpc":"2.0","result":{"accessList":[["0x0000000000000000000000000000000000001337",["0x0000000000000000000000000000000000000000000000000000000000000000"]]],"blockHash":"0xc7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2","blockNumber":"0x1d","chainId":"0x796f6c6f7633","condition":null,"creates":null,"from":"0x8a8eafb1cf62bfbeb1741769dae1a9dd47996192","gas":"0x62d4","gasPrice":"0x3b9aca00","hash":"0x212a85be428a85d00fb5335b013bc8d3cf7511ffdd8938de768f4ca8bf1caf50","input":"0x","nonce":"0x0","publicKey":"0x78988201fbceed086cfca7b64e382d08d0bd776898731443d2907c097745b7324c54f522087f5964412cddba019f192de0fd57a0ffa63f098c2b200e53594b15","r":"0x775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021","raw":"0x01f8a486796f6c6f763380843b9aca008262d4948a8eafb1cf62bfbeb1741769dae1a9dd479961928080f838f7940000000000000000000000000000000000001337e1a0000000000000000000000000000000000000000000000000000000000000000080a0775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021a06c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9","s":"0x6c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9","standardV":"0x0","to":"0x8a8eafb1cf62bfbeb1741769dae1a9dd47996192","transactionIndex":"0x0","type":1,"v":"0xf2ded8deec89","value":"0x0"},"id":1}```

**holiman** 23:04
Ok, so I'll nuke yolov3 tomorrow then?

**holiman** 23:05
Should we update the networkid / chainid to make syncing easier, or not?

**0xraino** 23:16
I think there's few of us on it so let's just not change anything and resync haha

**0xraino** 23:19
I'll shut mine down now


### 2021-02-09

**holiman** 07:16
To clarify:
```
        {
            rlpData:  "0xb8a701f8a486796f6c6f763380843b9aca008262d4948a8eafb1cf62bfbeb1741769dae1a9dd479961928080f838f7940000000000000000000000000000000000001337e1a0000000000000000000000000000000000000000000000000000000000000000080a0775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021a06c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9",
            sigHash:  common.HexToHash("f8eb2089f9add782b02e4c0ce41540817688bf579c14736576cb1d6d562c2f6b"),
            fullHash: common.HexToHash("212a85be428a85d00fb5335b013bc8d3cf7511ffdd8938de768f4ca8bf1caf50"),
        },
```
These are the expected values, right?

**holiman** 07:17
If you have some more examples from your codebase, I'll add them to our (internal) testbed

**sky.cactus** 07:17
What does `rlpData` represent?

**holiman** 07:18
The raw data from which I parse up a transcation, to later take the sighash and hash of

**sky.cactus** 07:18
Doesn't look right in that case.  It should start with `0x01`.

**sky.cactus** 07:19
> The `yParity, senderR, senderS` elements of this transaction represent a secp256k1 signature over `keccak256(1 || rlp([chainId, nonce, gasPrice, gasLimit, to, value, data, access_list]))`

**holiman** 07:20
It's the `raw` from <@!213672586264051717> above

**sky.cactus** 07:21
Is this a legacy transaction or a 2930 transaction?  The object doesn't have access list, which makse me uncertain.

**sky.cactus** 07:22
Assuming that is a 2930 transaction, then I contend that the JSON-RPC "raw transaction" should be "the thing that is signed", which starts with `0x01` for a 2930 transaction.

**sky.cactus** 07:24
What is up with that `v` as well?  ~~Is this a legacy transaction with a *huge* chain ID?~~ looks like it is maybe.

**holiman** 07:25
It begins with `b8a70` because it's a `rlp( 1 || rlp([...]))`

**sky.cactus** 07:29
Yeah, that isn't what should be signed.

**sky.cactus** 07:30
`1 || rlp([...])` is what should be signed.

**holiman** 07:33
I think we're talking about different things.. I'm sanity-checking the sighash + hash of a transaction, in an internal testcase. But you're talking about RPC responses, right?

**sky.cactus** 07:35
The hash of a 2930 transaction is `keccak256(1 || rlp([chainId, nonce, ...]))`.

**sky.cactus** 07:36
It is *not* `keccak256(rlp(1 || rlp([chainId, nonce, ...])))`.

**holiman** 07:36
Right

**holiman** 07:36
That's what I now changed for geth

**holiman** 07:37
https://github.com/ethereum/go-ethereum/pull/21502/commits/0fe3130a21de3ea018971f787fe98f9adad79026

**sky.cactus** 07:37
It is weird to me that you have `rlp(transaction2930)` somewhere in your code, but 🤷 maybe you have a reason.

**holiman** 07:38
We can't just call anything "rlp". We can call it rlp if it's `rlp(blob-of-opaque-data)`, but `blob-of-opaque-data` isn't rlp

**holiman** 07:39
So if I want my rlp library to decode data into `AccessListTx`, then I better have proper rlp data for the unmarshalling

**sky.cactus** 07:40
The only place a 2930 transaction is RLP encoded is when it is part of a transaction list being sent as a `PooledTransactions (0x0a)` devp2p message.  In that case, you have `rlp([1||rlp([...]), 1||rlp([...]), ...)`

**sky.cactus** 07:40
My guess is that perhaps your RLP decoder isn't automatically recursive?

**sky.cactus** 07:41
I assumed that if you received a `PooledTransactions` message over the wire, you would `rlp_decode(payload)` and from that you would get a vector of byte arrays, so you would never see/deal with the transaction as an RLP encoded byte array directly.

**sky.cactus** 07:45
At a glance the hashing code looks correct to me.

**holiman** 07:47
With that change, I get 
```
########## BAD BLOCK #########
Chain config: {ChainID: 133519467574835 Homestead: 0 DAO: <nil> DAOSupport: true EIP150: 0 EIP155: 0 EIP158: 0 Byzantium: 0 Constantinople: 0 Petersburg: 0 Istanbul: 0, Muir Glacier: <nil>, YOLO v3: 0, Engine: clique}

Number: 29
Hash: 0xc7ece0d6e40a70074d02a98515d93a2f3ca335c33aca63a7f75e952e7f35cae2


Error: could not apply tx 0 [0x212a85be428a85d00fb5335b013bc8d3cf7511ffdd8938de768f4ca8bf1caf50]: insufficient funds for gas * price + value: address 0x0F2D2eA7159C179ef0968DD0F68175eCac46E085 have 0 want 25300000000000
##############################
```

**holiman** 07:51
<@!301186049323958275> yeah it's a bit of a mix-n-match...

**holiman** 07:56
I left a comment on the PR

**holiman** 08:12
> When designing a new 2718 transaction type, it is STRONGLY recommended to include the transaction type as the first byte of the signed payload. If you fail to do this, it is possible that your transaction may be signature compatible with transactions of another type which can introduce security vulnerabilities for users.

Actually, that security requirement would have been fine, as long as the first element of the rlp list contains the type. I think it's a bit scary that we now sign things that are not rlp-lists. Prior signature-schemes (e.g signing text) could always rely on "as longs as we prefix with something to make it NOT valid rlp, then at least it cannot be abused to sign a transaction". Now we're changing that

**holiman** 08:16
Like, if we ever use a typed transaction with the byte type  `0x19` then we're suddenly in the same signing-space as EIP-191/712

**sky.cactus** 08:21
> Actually, that security requirement would have been fine, as long as the first element of the rlp list contains the type.
This is only true if we have a hard requirement that all future transaction types are rlp encoded.  Since moving away from RLP encoding is a long term goal that many people would like to see, requiring that all future typed transactions be RLP encoded would put a hard limit on our ability to do that.

**sky.cactus** 08:22
You make a good point about type 0x19.  Probably worth including in EIP-2718 that type 0x19 is off limits.

**sky.cactus** 08:24
> NOT valid rlp
I believe all bytes are possible with RLP?  There are some that are certainly *unlikely* like 1-50 (as that would be a single byte signed payload), but I am a bit loath to bake in such assumptions.  This is partly because I don't see a big benefit to it.

**holiman** 08:45
I agree about that, we should return the 'canon' representation, which is unwrapped for typed txs

**holiman** 09:16
<@!301186049323958275> is the wire-encoding specified somewhere? EDIT found it: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2976.md

**holiman** 10:02
<@!213672586264051717> and <@!429719902363058177> -- what does Besu / OE return over RPC? The opaque blobs or wrapped into a list?

**holiman** 10:02
It seems besu returns wrapped, OE opaque

**holiman** 10:31
I might not relaunch yolov3 today. I would like to iron out the quirks from the geth PR, and make rlp marshalling more stringent

**0xraino** 16:07
Yeah, I hadn't thought of that distinction for the rpc. I'm ok with changing besu to return opaque blobs

**ryanleeschneider** 17:20
IMO `raw` should be able to be dropped into a `eth_sendRawTransaction` RPC request as the param so should match whatever that RPC accepts, which I assume would be the hex representation of the byte sequence `1 || rlp([..2930 fields])`

**0xraino** 21:07
For legacy transactions the rpc is unchanged right? There's no `type` or `accessList` fields?

**holiman** 21:29
Yes

**holiman** 21:29
...?

**ryanleeschneider** 21:52
IMO there shouldn't be an `accessList`, I think we can argue the merit of including `type: "0x0"` on legacy transactions if someone can think of a use case this makes easier but so far I've been assuming it won't exist on them.


### 2021-02-10

**sky.cactus** 02:04
We discussed a legacy transaction type, and an EIP was even created for it.  However, people didn't like it for reasons I no longer remember: https://eips.ethereum.org/EIPS/eip-2972

**draganrakita** 09:49
i did include `type: "0x0"` in rpc for legacy transaction, i will remove it.

**draganrakita** 09:51
One question, did you include `type: "0x1"` in receipts for accesslist?

**sky.cactus** 09:56
Yes, see 2718 spec.

**sky.cactus** 09:57
<https://eips.ethereum.org/EIPS/eip-2718#receipts>


### 2021-02-11

**ryanleeschneider** 20:58
I'm a little unclear on the format of the `access_list` in 2930, is it supposed to be in RLP format (e.g.`rlp([[addr1,[key1a,key1b]],[addr2,[key2a]]])`) or just the data binary packed together (`addr1 || key1a || key2a || addr2 || key2a`)?  My assumption has been RLP encoded but I don't see that fully spelled out.  I'm happy to provide a PR clarifying either way once I'm sure which it should be.

**0xraino** 21:00
The first.

**ryanleeschneider** 21:01
Awesome I'll try to come up with a PR with wording that makes that more obvious.

**ryanleeschneider** 21:05
Actually one more question: the overall `access_list` can be empty, but can the list of storage keys?  That is to say,  is `rlp([[addr1, [] ]])` a valid storage list?  If not I think the grammar needs to be further clarified since the "zero or more" implies an empty list is acceptable.

**0xraino** 21:05
Sure since you don't need any storage slots if you just need to update the balance of an account.

**ryanleeschneider** 21:05
oh wait the example actually shows the 2nd one as empty 🙂

**ryanleeschneider** 21:07
ok cool, got it!  The fact that the lists can be empty kind of forces RLP encoding vs binary packing, since the binary packed format could be ambiguous.

**ryanleeschneider** 21:29
Hopefully last question: for EIP-2930/1559, would one expect the `v` field in the JSON response for say `eth_getTransactionByHash` to be of the form `0x0|0x1` or continue to be in the EIP-155 `chainId * 2 + 35 + y` format?  My vote/inclination is for 0x0 or 0x1, but am also a little unclear on the history of why it was `27 + 0|1` before EIP-155.

**lightclient** 22:00
<@!388751025789468672> yeah should be 0x0 or 0x1 -- 27 comes some ECC in old implementations (https://bitcoin.stackexchange.com/questions/83035/how-to-determine-first-byte-recovery-id-for-signatures-message-signing)

**draganrakita** 22:37
for `v` we have both `v` and `standardV` field even for legacy transaction


### 2021-02-12

**sky.cactus** 00:38
Access list should be an array of tuples.  It isn't directly RLP encoded, but it is part of a larger data structure that is RLP encoded (transaction payload).

**ryanleeschneider** 00:47
True, my PR might be falsely interpreted as needing to double-encode the access_list, I'll close it.

**holiman** 23:27
I've added some RPC response examples in this gist: https://gist.github.com/holiman/baf6074b65cbc120b16a1f4c37f65ebe . Other devs maybe can do the same calls on their clients (same txhash on yolov3), so we can compare more easily.


### 2021-02-13

**ryanleeschneider** 01:00
FWIW I've confirmed my own tx parsing code is returning the same fields as you for the raw tx w/ hash `0xce9111837780b4ab7c62b7b45ac5a35ca55d3966cbd6d2e27d4b0e6baa0e15d1` in the above gist (haven't pushed it anywhere public yet)

**sky.cactus** 01:39
Left some comments on the gist.

**holiman** 14:30
New genesis: https://gist.github.com/holiman/c6ed9269dce28304ad176314caa75e97 . Haven't deployed anything yet. OBS: New network id and chainid

**holiman** 14:49
I'll deploy components a bit later today

**0xraino** 17:43
Is it just the infra that isn't deployed or the bootnode as well?

**holiman** 17:57
Nothing yet, I wanted some general 'ack's first

**holiman** 17:57
Doing it now though

**holiman** 18:18
It's up now, except for the blockscout (explorer)

**draganrakita** 20:12
For some reason I cant connect to other nodes on yolo3x. Generated genesis hash is okay, but i dont receive other blocks.

**draganrakita** 20:18
Here is diff to spec if somebody needs it: https://gist.github.com/rakita/d26c48caf82acd1492a433ef3f30fab5

**ryanleeschneider** 20:33
I'm getting this error when using `--syncmode full`:
```
INFO [02-13|12:29:14.199] Block synchronisation started
INFO [02-13|12:29:14.818] Looking for peers                        peercount=1 tried=90 static=0
WARN [02-13|12:29:16.026] Node data write error                    err="trie node b205a0…769afa failed with all peers (1 tries, 1 peers)"
INFO [02-13|12:29:16.026] Downloader queue stats                   receiptTasks=0 blockTasks=0 itemSize=0.00B throttle=8192
WARN [02-13|12:29:16.026] Synchronisation failed, retrying         err="trie node b205a0…769afa failed with all peers (1 tries, 1 peers)"
```

if I try `--syncmode snap` it grabs the headers but isn't pulling any states/receipts.  This is using `Geth/v1.10.0-unstable-0ebac584-20210213/darwin-amd64/go1.15.5` from `lightclient/impl-eip-2718` maybe I should be using a different branch?

**ryanleeschneider** 20:34
`--syncmode fast` gives the same error about trie b205a0

**ryanleeschneider** 20:37
did you change the chainId as well as the network id? https://github.com/ethereum/go-ethereum/pull/21502/commits/0ebac58401a9ab6893705900f6c7275b10e42da6#diff-10ff00a15ef58da7485fedeca3906c73cb236fde4b143a9d61601c63cbf1ffe8R218

**draganrakita** 20:38
ChainID if not set, becomes same as NetworkID

**holiman** 21:20
Both networkid and chainid changed, yes

**holiman** 21:21
That commit ^ contains changes to both

**holiman** 21:21
See my gist

**holiman** 21:24
<@388751025789468672> did you wipe the datadir first?


### 2021-02-14

**ryanleeschneider** 03:31
I _thought_ I had but I must've left something as now when I fully deleted it this time I get a different error (`panic: impossible case: address was not present in access list during sstore op`) a couple blocks in:  https://gist.github.com/ryanschneider/f5e489ed1cb25c0fc501454717453dea
[attachment: message.txt]

**ryanleeschneider** 03:34
ok now that's weird I didn't get the panic the second time, it started on block 120 and seems to now be sync'ed with head:

```
INFO [02-13|19:32:04.789] Loaded most recent local fast block      number=120 hash="f79949…86e93f" td=241 age=8h59m16s
WARN [02-13|19:32:04.789] Head state missing, repairing            number=120 hash="f79949…86e93f" snaproot="18fe57…9e35e3"
```

**ryanleeschneider** 03:35
block 120 doesn't have any txs though so the panic must've been from a different block, lemme see how reproducible this seems to be.

**ryanleeschneider** 03:37
it _seems_ to happen for me every time I start a full sync from an empty db, same panic with same log messages right before it

**ryanleeschneider** 03:38
I might not be available much more this weekend but I'll leave my client in this current state in case there's more data you want me to get, in the mean time might be worth it for someone else to try to full sync the same geth version to see if it's somehow just me

**holiman** 06:39
<@388751025789468672> thanks, that should be sufficient info - it's the prefetcher acting up

**holiman** 13:21
Fixed the panic, looking into what the fast-sync issue can be

**ryanleeschneider** 16:32
Cool confirmed the panic is fixed for me as well.

**ryanleeschneider** 19:21
<@!489256758989029405> this is the new genesis I referred to in reply to your message in <#745077610685661265>

**tkstanczak** 22:14
the chain seems inconsistent with our Clique validator:

**tkstanczak** 22:14
if (parent.Timestamp + _cliqueConfig.BlockPeriod > header.Timestamp)
            {
                if (_logger.IsWarn) _logger.Warn($"Incorrect block timestamp ({header.Timestamp}) - should have big enough difference with parent");
                return false;
            }

**tkstanczak** 22:14
your spec says 30 seconds period

**tkstanczak** 22:15
checking more

**tkstanczak** 22:16
it is 15 seconds apart

**tkstanczak** 22:17
with 15 seconds we crash at block 69 (probably because we do not yet have the change from Micah


### 2021-02-15

**holiman** 16:49
Yes I don't know why it spits out blocks every 15

**holiman** 16:50
<@489256758989029405> you said "In sync" earlier...?

**tkstanczak** 17:27
yes, we managed to get all the blocks synced

**holiman** 17:52
The fast sync issue is fixed. Don't know what happened, the sealer refused to deliver the state root, but when I shut it down it happily saved it to disk, and delivered after restart. Also, syncmode=snap works too

**ryanleeschneider** 19:47
I still have an issue w/ `syncmode=snap` where it seems like the states are never pulled:
```
> eth.syncing
{
  currentBlock: 11838,
  highestBlock: 11903,
  knownStates: 0,
  pulledStates: 0,
  startingBlock: 9851
}
```

even though new headers are imported fine as they come in.

**ryanleeschneider** 19:49
confirmed fast sync is working for me though (and full sync continues to work)

**ryanleeschneider** 19:52
also I mentioned this in the PR but jsut in case you didn't see I'm also seeing that the `from` field in `eth_getTransactionReceipt` is always `0x00...` for EIP-2930 txs.  I'm guessing maybe the EC recover is failing?  Perhaps the receipt recovery hasn't been updated yet?

**holiman** 20:48
Not sure we update the state counter for snap... Snap works differently. Dp you import headers or blocks?

**holiman** 20:48
Yeah I know we have receipt rpc issues


### 2021-02-16

**ryanleeschneider** 02:47
Ah you're right, it's headers not blocks/chains that it's importing once caught up:

```
INFO [02-15|18:46:15.400] Imported new block headers               count=192 elapsed=35.687ms    number=13440 hash="1f3446…3c32ed" age=36m9s
INFO [02-15|18:46:15.403] Imported new block receipts              count=192 elapsed="557.839µs" number=13440 hash="1f3446…3c32ed" age=36m9s     size=768.00B
INFO [02-15|18:46:18.859] Imported new block headers               count=142 elapsed=21.576ms    number=13582 hash="032a2c…71b618"
INFO [02-15|18:46:18.861] Imported new block receipts              count=77  elapsed="351.171µs" number=13517 hash="852f83…080675" age=16m57s    size=308.00B
INFO [02-15|18:46:22.154] Imported new block headers               count=1   elapsed="491.123µs" number=13583 hash="06bdea…9bd87e"
INFO [02-15|18:46:38.107] Imported new block headers               count=1   elapsed="803.795µs" number=13584 hash="b4313f…6570b2"
INFO [02-15|18:46:54.197] Imported new block headers               count=1   elapsed="355.226µs" number=13585 hash="cced7b…d2e707"
```

**ryanleeschneider** 02:52
It's not just the counter, the state tries themselves are missing, e.g. `eth_getBlockByNumber("0x100", false)` gives back `missing trie node b205a05b6fbe95873b829eeea45f562d35c825a128234191f40e388773769afa`  AFAICT none of the state beyond the genesis block has been pulled.

**ryanleeschneider** 02:54
oh weird, it pulled _some_ state but stopped at block `0x44`:

```
> eth.getBalance("0xdf0a88b2b68c673713a8ec826003676f272e3573", "0x44")
9.04625697166532776746648320380374280103671755200316906558262375061821325312e+74
> eth.getBalance("0xdf0a88b2b68c673713a8ec826003676f272e3573", "0x45")
Error: missing trie node b3f2ae3bb3dec1c9a4a700b7f48f48e43f31fc11a54ebfb8a236fc1ce937650a (path )
    at web3.js:6347:37(47)
    at web3.js:5081:62(37)
    at <eval>:1:15(5)
```

Is it possible the sealer is still having issues delivering state?

**ryanleeschneider** 02:59
It considers `"latest"` as block `0` still as well.

**ryanleeschneider** 03:01
oh actually the missing tries probably makes sense, since they were pruned.  I guess the weirder thing is that it has state tries for the first 0x44 blocks now that I think about it.  So maybe it's just that the block number is stuck at 0, lemme try again and see if later blocks work when manually queried for state.

**ryanleeschneider** 03:04
hmm nope actually seems like the newer tries are missing, and trying to get recent block headers fails too:
```
> eth.getBlockByNumber("0x354d", true)
null
> eth.getBalance("0xdf0a88b2b68c673713a8ec826003676f272e3573", "0x354d")
Error: missing trie node 143730750486bc4d31334589a94a634c3c0186f1cdadc9351d443c784ab5363f (path )
    at web3.js:6347:37(47)
    at web3.js:5081:62(37)
    at <eval>:1:15(5)
```

**ryanleeschneider** 03:09
Oh ya on shutdown you can see that the last full block is still `0`:

```
INFO [02-15|19:06:24.886] Imported new block headers               count=31  elapsed=5.869ms     number=13663 hash="050a3e…41ce81"
INFO [02-15|19:06:30.019] Got interrupt, shutting down...
INFO [02-15|19:06:30.020] IPC endpoint closed                      url=/Users/ryans/Library/Ethereum/yolo-v3/geth.ipc
INFO [02-15|19:06:30.078] Deallocated state bloom                  items=365 errorrate=0.000
WARN [02-15|19:06:30.078] Rewinding blockchain                     target=11614
INFO [02-15|19:06:30.227] Loaded most recent local header          number=11614 hash="2e6c18…b5ba0c" td=23229 age=8h32m54s
INFO [02-15|19:06:30.227] Loaded most recent local full block      number=0     hash="f1f287…6967b7" td=1     age=2d12h58m
INFO [02-15|19:06:30.227] Loaded most recent local fast block      number=11614 hash="2e6c18…b5ba0c" td=23229 age=8h32m54s
INFO [02-15|19:06:30.227] Loaded last fast-sync pivot marker       number=13599
WARN [02-15|19:06:30.227] Rolled back chain segment                header=13663->11614 fast=13598->11614 block=0->0 reason="syncing canceled (requested)"
```

Anyways this is probably a bit off-topic for this channel, and fast and full sync seem to be fine.


### 2021-02-17

**holiman** 18:28
<@!388751025789468672> I recally you talking about something being wrong wiht receipts over RPC. Could you refresh my memory what it was?

**holiman** 18:31
Also, the issues re fast-sync was ironed out ( 1: a receipt decoding bug, 2: a super-rare edgecase that happens if you mine a chain from scratch and don't set syncmode=full, and also don't restart, the statebloom is allocated but empty and geth thinks it doesn't have the requested state), and snap-issues are "fixed" but still to-be-merged ( the sealer did not have access to the snapshot). Nothing specifically related to yolov3.

**holiman** 18:32
TLDR: fast-sync works, snap-sync from the sealer still doesn't work

**ryanleeschneider** 19:37
Yup <@!211091239112671234> two issues:
- the `from` field is `0x00..00` for EIP-2930 txs (seems fine for legacy txs)
- the `type` field is missing (I know we haven't fully landed on a spec for the JSONRPC responses but IMO the type should be included in -2718 receipts since it's part of the receipt patricia trie)

**ryanleeschneider** 22:20
I have a fix for the receipts RPC issue, I'm not sure how idiomatic my code is but it's a pretty isolated change to `PublicTransactionPoolAPI.GetTransactionReceipt` I'll post about it in lightclient's PR.

**ryanleeschneider** 22:38
https://github.com/lightclient/go-ethereum/pull/9 (or just cherry-pick https://github.com/ryanschneider/go-ethereum/commit/0605d71787ec95c5048fe046c7e30ca70a711ad5 into his PR branch)


### 2021-02-19

**ryanleeschneider** 00:29
How would one usually go about generating the access list for an EIP-2930 tx?  My guess is you'd want to trace the tx once to see what storage keys it reads, then estimate gas on it with an access list from those keys and see if it comes out cheaper?

**sky.cactus** 04:11
Really 2930 is just there as a way to do targeted fixes for broken contracts.  I don't think anyone expects it to be used generally at this point.

**sky.cactus** 04:11
But yeah, running a local trace is how I would do it, or manually construct it.

**holiman** 09:21
<@!360491619402776577> has a PR towards that effect. It needs some rebasing and reviewing, I guess we'll focus on getting the core stuff in first


### 2021-02-20

**ryanleeschneider** 00:54
Just out of curiosity I did a little tracing into any potential cost savings with EIP-2930, using a random Tether transfer I found on etherscan (tx hash 0x1378e6a020918719bfa8169d21fba63eff6d1db4556aeb7612f949e0a56251ae).  If anyone wants to double check my math 🙂 

- This transfer uses 7 `SLOAD` ops which will go from costing (800 * 7) = `5600` to (2100 * 7) = `14700` after Berlin
- Building an Access List for 1 address w/ 7 storage keys costs (1 * 2400) + (7 * 1900) = `15700` gas, plus (100 * 7) = `700` for the warm reads, so `16400` total.

So at least for simple transactions an Access List will be marginally more expensive, but could be cheaper with more `SLOAD` ops from the same address.  Basically the access list costs `2400` but makes each `SLOAD` 100 cheaper (2100 vs 1900 + 100).

**sky.cactus** 01:36
I thought it was supposed to result in the same gas costs in all cases?

**sky.cactus** 01:36
(I may be mixing up my EIPs)

**holiman** 12:03
I added a specific rpc debug endpoint for doing exactly that. You need to calc the sstores too.

**holiman** 12:03
There's a 10% discount on 2930 declarations

**jochembrouwer** 15:47
Hi guys, does someone have a hash test for EIP2930? The Geth implementation has something which looks like it, but does not have a hardcoded hash (https://github.com/ethereum/go-ethereum/blob/6a18663c677eca546c92482e74af822667c7f35d/core/types/block_test.go#L72). 

I'd like the input transaction data and the corresponding hash (hardcoded) so I can verify that my implementation has the right hash. (For both the entire signed transaction and the message to sign).

**jochembrouwer** 16:03
Could maybe <@&595684226221735986> or <@&652918665943056397> point me to some test cases?

**holiman** 17:00
Tx root hash or header hash?

**holiman** 17:01
Or tx signing hash?

**jochembrouwer** 17:51
<@!211091239112671234> the raw transaction hash (so the hash which we sign using a private key) and also the transaction hash of the signed transaction (this one would be used in the transactions trie)

**jochembrouwer** 17:52
This thing went wrong in the Geth implementation which you fixed like ~2 weeks back <@!211091239112671234>

**holiman** 18:20
Yes. I'll generate a bunch and make a PR as transaction testcases in the test repo.

**ryanleeschneider** 18:37
FWIW I often use the private key from this page on my tests since it's already publicly compromised: https://goethereumbook.org/transfer-eth/

I have some sample tx tests here for my EIP-2930 implementation (which mainly focuses on readability/my own understanding of the process vs performance): https://github.com/INFURA/go-ethlibs/blob/master/eth/transaction_from_raw_test.go#L28

The first one uses an example tx from one of Martin's gists, the second uses modified versions of the txs from NetherMind's tests (both linked in the comments).  I actually forgot to add a new explicit EIP-2930 signing test but will do so on Monday.

**jochembrouwer** 18:53
This is great 😄 Thanks 👍

**tkstanczak** 22:28
<@!508125616940515329>
[attachment: message.txt]

**jochembrouwer** 22:30
Thanks! These are EIP2930 transactions? Why do they not start with the 0x01 byte?

**ryanleeschneider** 23:28
The first five txs in the Nethermind test cases are EIP-2930 txs, but for some reason wrapped in an RLP list (I assume to make the test output compatible with a legacy test harness), those are the same ones I used in my test, I just stripped off the RLP list prefix.

**jochembrouwer** 23:37
Ah, makes sense, thanks 👍


### 2021-02-22

**ryanleeschneider** 19:17
Has anyone deployed any ERC-20 contracts to yolov3 already?  I'm still getting that the EIP-2930 access list is slightly more expensive when including the gas changes to SSTORE but am most likely missing something still, would be nice to trace a token xfer on yolo w/ and w/o an access list to get an idea of what I'm missing.  Time permitting I'll try to deploy a token contract there later today if no one else has already.

edit: I deployed a copy of the WETH contract to 0xaba8241bced7c326887657fff0116042e0c763d7, figured it'd be useful to have an easy way to get tokens from yETH.


### 2021-02-23

**sky.cactus** 05:49
Moving from <#745077610685661265> re: 3074

**samwilsn** 05:50
https://discord.com/channels/595666850260713488/745077610685661265/813648764489039932

**sky.cactus** 05:50
Is there a canonical ABI encoding?

**sky.cactus** 05:50
Transaction is signed over `rlp(...)` but I wonder if it would be a tad easier to sign over `abi_encode(...)` instead.

**sky.cactus** 05:51
RLP inside the EVM is hard, ABI encoding inside the EVM is easy.

**samwilsn** 05:51
Someone else wanted EIP-712 encoding

**sky.cactus** 05:51
Why?

**samwilsn** 05:51
Wallet support, I would assume

**sky.cactus** 05:51
How does that provide wallet support?

**samwilsn** 05:52
You could sign a transaction-like package with the same calls as signing an EIP-712 message I guess

**sky.cactus** 05:53
That is not a compelling reason for me, especially given how much bigger the payload would need to be or how much more complexity you would introduce in code that executes inside the EVM to construct the thing to sign over.

**samwilsn** 05:53
I thought EIP-712 was a constant abi-encoded with the fields?

**samwilsn** 05:54
I haven't used it in a hot minute, so I might be mistaken.

**sky.cactus** 05:54
712 is too many things IMO.  😢

**samwilsn** 05:54
lol, yeah.

**samwilsn** 05:54
Has it been completed yet?

**sky.cactus** 05:54
Still draft.

**samwilsn** 05:55
Ugh, that's a reason to avoid it.

**samwilsn** 05:56
(On that note, I don't mind the idea of prefixing it with a byte to further mitigate collision attacks.)

**sky.cactus** 05:56
This should definitely have a TransactionType (EIP-2718).

**sky.cactus** 05:56
In fact, I would outright oppose it without that.

**samwilsn** 05:57
Like reserving a transaction type for it?

**sky.cactus** 05:57
Yeah.

**samwilsn** 05:57
But not implementing it like one

**samwilsn** 05:57
Yeah, I'm fine with that.

**sky.cactus** 05:57
It needs the number and it needs to follow the signing rules.  But it doesn't show up in block bodies or receipts so it wouldn't technically be a 2718 transaction.

**samwilsn** 05:58
Noted it down for my next pass.

**sky.cactus** 06:15
Invoker:
```ts
function sponsor(
    bool yParity,
    uint256 r,
    uint256 s,
    bytes32 extra,
    uint64 mingas,
    address to,
    uint256 value,
    address invoker,
    bytes data
) {
    data = abiencode(yParity, r, s, extra, mingas, to, value, invoker, data);
    gas = signed_data.mingas + PRECOMPILE_GAS_OVERHEAD;
    require(call(gas, CALL_PRECOMPILE, value, data, data.length));
}
```
`CALL_PRECOMPILE` pseudocode:
```ts
function call_precompile(
    bool yParity,
    uint256 r,
    uint256 s,
    bytes32 extra,
    uint64 mingas,
    address to,
    uint256 value,
    address invoker,
    bytes data
) returns (bool) {
    gas_provided = gasleft();
    require(mingas <= gas_provided);
    require(invoker == msg.sender);
    require(value == msg.value);
    signed_data = abi_encode(extra, mingas, to, value, invoker, data);
    address caller = recover(yParity, r, s, keccak256(TYPE || signed_data));
    // NOTE: caller() == caller within the following call
    return to.call(gas_provided, to, value, data, data.length);
}
```

**samwilsn** 06:16
Would you still encode chainid in there?

**sky.cactus** 06:16
No, I still think chainid should be a problem for the sponsor, not call_precompile.

**sky.cactus** 06:18
Notes from above:
~~abi_encode rather than RLP encode.  RLP decoding in the EVM is a pain, ABI decoding is not.  I would also accept SSZ.  😄~~

**sky.cactus** 06:19
~~Specifically, it needs to be easy for the sponsor to be able to pluck data out of the signed_data structure, so we don't want that to come into the contract as RLP.  We also need to be able to pass the signed data to the call in a consistent format, and ABI encoding is *usually* how this is done in the EVM.~~

**sky.cactus** 06:20
~~I wouldn't be opposed to avoiding tuples here if that simplifies things substantially.~~

**sky.cactus** 06:21
~~```
abi_encode(yParity, r, s, extra, mingas, to, value, invoker, data)
```~~

**sky.cactus** 06:22
* Signature is up front, and data (the only variable length field) last.  Just makes some things a bit simpler in various places.

**sky.cactus** 06:22
* `yParity` and not `v`.  We should be getting rid of the concept of `v` anywhere we can, and 2930 and 1559 both have dropped it in favor of `yParity`.

**sky.cactus** 06:23
* Naming: `mingas` rather than `gaslimit` to better show what exactly it represents.

**sky.cactus** 06:23
* 2718 `TYPE` is the first byte in the signature.

**sky.cactus** 06:25
* code above uses `abi_encode(signed_data)` for the signature, but I'm a bit ambivalent.  I have a mild preference for `abi_encode` since it is generally easier to construct by hand and we don't care about size compression.

**sky.cactus** 06:33
Hmm... <@689161464829050960> doesn't this spec allow someone to call functions from random addresses?  Is there any problem with that?

**sky.cactus** 06:34
I think it isn't a problem.

**samwilsn** 06:57
Couldn't you call functions from random addresses anyways?

**sky.cactus** 06:58
If you have a private key for them, yes.

**holiman** 06:58
If someone can call `withdraw` on some random erc20 token, from the `0x00..` address, that'd be a problem

**sky.cactus** 06:58
You can't control the from address, just that you don't actually need the private key for it.

**holiman** 06:58
But maybe I'm missing some detail?

**samwilsn** 06:58
Yeah, you'd still need to brute-force to get a particular address

**sky.cactus** 06:59
Essentially the issue is that you can recover pretty much *any* inputs and you'll get *an address* out the other side.

**sky.cactus** 07:00
`recover(false, randomNumber, randomNumber, randomNumber)` will in many cases yield a valid address out.

**holiman** 07:00
So that precompile above internally calls another precompile?

**sky.cactus** 07:00
No, what I have above is just a pseudocode.

**samwilsn** 07:00
Not necessarily, but it does verify a signature

**sky.cactus** 07:00
*recover an address from a signature

**samwilsn** 07:00
Yes, that.

**sky.cactus** 07:01
We actually *don't* want to use the `ecrecover` precompile because that one is malleable (there are two valid signatures for any given data, and you can get one signature from the other).

**sky.cactus** 07:02
🤔 actually, maybe with the changes we discussed most recently that is no longer the case.

**sky.cactus** 07:02
<@689161464829050960> Are you interested in pushing for this in London?

**samwilsn** 07:03
If there's enough interest, for sure

**samwilsn** 07:03
I actually have a call tomorrow to get some feedback.

**samwilsn** 07:03
... later today.

**sky.cactus** 07:03
I'm definitely interested.  The lack of sponsored transactions has been a thorn in the side of dapps for quite some time.

**samwilsn** 07:04
I think it'd be worth going for london then 🙂

**sky.cactus** 07:10
Let me know if you want help on making any of the changes I proposed above to the EIP, or shepherding it through the EIP process.  The quicker we can get to Review state, the more likely we'll be able to get included in Berlin.

**samwilsn** 07:19
Will do!

**ryanleeschneider** 23:50
I've been thinking a bit about how EIP-3074 could be implemented in geth, I see two things that would make it easier to implement:

- The current `PrecompiledContract` interface assumes precompiles are "pure" functions w/o any side effects and static gas costs, I think it'd probably be cleaner to define a new interface for precompiles that need a reference to the EVM itself and consume a variable amount of gas.  `evm.precompile` would then maybe return an enum instead of `isPrecompile bool` (and probably need to be renamed).
- Currently `Message` assumes that `from` is the caller, might be cleaner to have separate `.From()` and `.Caller()` accessors that for current txs always return `from` but at least signal the intended usage.  Or maybe caller needs to be a field on the EVM instance that the 3074 precompile could update (and revert once the inner message is processed), not sure which is cleaner.


### 2021-02-24

**sky.cactus** 03:26
There are a number of EIPs that propose adding precompiles that are not pure, so a generalized solution would be valuable.

**jochembrouwer** 15:18
If I RLP decode these transactions, then I get a Buffer, which starts with 0x01. I do not think this is correct.

**sky.cactus** 15:46
*grumble*

**sky.cactus** 15:46
I don't understand why everyone wants to RLP encode transactions everywhere...

**sky.cactus** 15:56
<@508125616940515329> Is the keccak hash for each the hash of the bytes before decoding, or the hash of the bytes after RLP decoding?

**sky.cactus** 15:56
I suppose I can answer this myself pretty easily...

**ryanleeschneider** 15:58
Looking around at other clients, I see besu has implementations of two "non pure" precompiles related to private transactions: 

https://github.com/hyperledger/besu/blob/master/ethereum/core/src/main/java/org/hyperledger/besu/ethereum/mainnet/precompiles/privacy/OnChainPrivacyPrecompiledContract.java#L103

They are passing the message frame to even the "pure" precompiles so maybe just adding an `evm` method param to `PrecompiledContract.Run` is acceptable as well.

And I guess in the case of 3074 the `RequiredGas` would just return the "fixed" gas cost (the cost of the ECRecover on the signature and "normal" call costs as outlined in the EIP) and `Run` would deduct that actual gas of the called contract method.

**sky.cactus** 16:00
What is the hash of?

**jochembrouwer** 16:00
I haven't checked, but I suppose that this is the hash of the RLP data (which should be hashed). I am correct that the serialized tx starts with 0x01 right? So we hash over ( `0x01 | payload` ).

**jochembrouwer** 16:01
I will just check now what happens if I hash the raw rlp

**sky.cactus** 16:01
Yes.  A TypedTransaction is `0x01 | payload`.

**sky.cactus** 16:01
And the hash of that transaction is a hash of `0x01 | payload`.

**jochembrouwer** 16:02
```
> const rlpdata = Buffer.from('b8a701f8a486796f6c6f763380843b9aca008262d4948a8eafb1cf62bfbeb1741769dae1a9dd479961928080f838f7940000000000000000000000000000000000001337e1a0000000000000000000000000000000000000000000000000000000000000000080a0775101f92dcca278a56bfe4d613428624a1ebfc3cd9e0bcc1de80c41455b9021a06c9deac205afe7b124907d4ba54a9f46161498bd3990b90d175aac12c9a40ee9', 'hex')
undefined
> keccak256(rlpdata)
<Buffer 44 43 a2 7a 9b 95 50 5b 85 22 30 79 37 be 52 a6 be 5b 53 0d 62 67 de 0e b3 97 17 a4 fd 30 6c e4>
> keccak256(Buffer.concat([Buffer.from('01', 'hex'), rlpdata])
... )
<Buffer 37 5b 62 c5 1d f0 29 e0 e8 6d bc 28 b9 31 1c 14 32 64 75 13 20 b8 18 f3 cd 57 7b 59 f8 ab 3c b5>
> keccak256(Buffer.concat([Buffer.from('01', 'hex'), rlpdata]))
<Buffer 37 5b 62 c5 1d f0 29 e0 e8 6d bc 28 b9 31 1c 14 32 64 75 13 20 b8 18 f3 cd 57 7b 59 f8 ab 3c b5>
```

**jochembrouwer** 16:02
Hash should be 0x8d6c458a40d2b06f56310eb1e1322138ee4fb2d78a1dc35e96ac166600529ce6

**jochembrouwer** 16:02
No idea how this works

**sky.cactus** 16:04
Just tested myself, I have no idea where those hashes are coming from.

**jochembrouwer** 16:04
It would be great if someone can create a simple test case where we have an access list transaction, together with what the serialized transaction should be, and what the hash should be. (In serialized we verify that signed data is correct since we need the correct v/r/s values)

**jochembrouwer** 16:05
I took a test case from ethereum/tests, the signed data is correct but I cannot generate the correct transactions trie

**jochembrouwer** 16:05
```
> const rlpDecoded = rlp.decode(rlpdata)
undefined
> rlpDecoded
<Buffer 01 f8 a4 86 79 6f 6c 6f 76 33 80 84 3b 9a ca 00 82 62 d4 94 8a 8e af b1 cf 62 bf be b1 74 17 69 da e1 a9 dd 47 99 61 92 80 80 f8 38 f7 94 00 00 00 00 ... 117 more bytes>
> keccak256(rlpDecoded)
<Buffer 21 2a 85 be 42 8a 85 d0 0f b5 33 5b 01 3b c8 d3 cf 75 11 ff dd 89 38 de 76 8f 4c a8 bf 1c af 50>
```

Also not ok 😦

**sky.cactus** 16:06
Your results match mine.

**ryanleeschneider** 16:07
I actually added a test like that to my code yesterday: https://github.com/INFURA/go-ethlibs/blob/master/eth/transaction_signing_test.go#L87

**ryanleeschneider** 16:08
hah oops wrong link 🙂 (editted to correct one)

**jochembrouwer** 16:08
Great 😄

**jochembrouwer** 16:09
Okay this is really great, thanks 😄

**sky.cactus** 16:25
Hmm, "raw" unsigned transaction is weird to me.  Is that actually used anywhere?

**ryanleeschneider** 16:58
Do you mean the "raw" output from `eth.fillTransaction`?  I don't use it in my code anywhere, I only call .RawRepresentation on already signed txs (mainly because my code doesn't generally handle unsigned txs yet).  As for geth I don't think it's used anywhere either, in that `eth.signTransaction` takes a tx object not a raw, and I don't see a `eth.signRawTransaction` or such anywhere.  What looks weird to you?

**sky.cactus** 16:59
I find it odd/weird to have an endpoint/function that returns a value that no one wants.  🙂

**ryanleeschneider** 17:06
Looks like `fillTransaction` was added for external signers (so maybe clef?): https://github.com/ethereum/go-ethereum/pull/19915  I guess if someone wants to use that value they need to decode the raw tx, then sign it and update the R,S,V values?  (Presumably first showing the decoded tx to the user for confirmation)

**sky.cactus** 17:07
I feel like it should have just returned JSON....

**sky.cactus** 17:07
Rather than returning an encoded thing, and then making the recipient decode it for user presentation, and then re-encode it.

**ryanleeschneider** 17:08
it returns the JSON as well, it returns an object w/ two fields (`raw` and `tx`, tx is the transaction as JSON)

**sky.cactus** 17:09
*grumble*

**samwilsn** 17:52
Had a great talk with the ITX people, and 3074 has some sweet changes coming!

**samwilsn** 17:52
(IMO 😉 )

**sky.cactus** 17:52
Soon enough to stand a chance for London?

**samwilsn** 17:53
Doesn't the identity precompile consume a variable amount of gas?

**samwilsn** 17:54
Hopefully. Going to try and get a new revision out today.

**ryanleeschneider** 18:58
True it does, but the gas consumed is still just a function of the input size so it can be calculated before actually calling the precompile (which is what geth currently does).  For EIP-3074 to work in geth my _hunch_ is that breaking up the gas into a "fixed" portion and the gas consumed by the called contract will still be the easiest way to implement it.

**samwilsn** 19:01
Ah, okay. Since `CALL_PRECOMPILE` calls back out, it really does have variable gas usage.

**samwilsn** 20:37
<@!301186049323958275> one outstanding question is whether to set `tx.origin`. I'm partial to doing it.

**jochembrouwer** 21:27
Yeah this thing is indeed weird, because this raw one sets the /v/r/s/ values to empty buffers, but this structure is used nowhere (like in the serialized tx (data to be put in block), or the hash, or the message to sign...)

**jochembrouwer** 21:27
Wait, never mind

**jochembrouwer** 21:27
I'm confusing things, it's indeed probably for signing stuff

**ryanleeschneider** 21:49
Ya legacy EIP-155 txs require the RLP list that's signed to contain placeholder `r` and `s` zero-values when signing, EIP-2930 signs a more straight-forward list w/o the placeholder r and s values.  Come to think of it, I should update my code to make RawRepresentation private and instead just check `.SigningHash()` in the unit test since that's really the item that needs to be correct, and maybe export and verify `.SigningPreimage` as well.


### 2021-02-25

**sky.cactus** 03:31
I want to, but I don't have a good argument other than I hate that opcode and want it to die.  I feel like if we want to kill it, we should just kill it as a separate EIP.

**sky.cactus** 03:33
Legacy transactions with a chain ID set will include 9 fields, legacy transactions without chainID will include 6 fields.

**samwilsn** 04:46
Still going to be a few more changes tomorrow, but https://github.com/quilt/EIPs/blob/eip-3074-replay-party/EIPS/eip-3074.md has been updated

**samwilsn** 04:50
Remaining TODOs:

 - Specify behavior for CALL, STATICCALL, DELEGATECALL, and CODECALL
 - Return gas used after success bool (everything after the call into the precompile)
 - Walk through using an ERC-20 to pay for gas to make sure it works
 - Don't use RLP
 - Rename v to yParity
 - Rename gaslimit to mingas
 - Gas cost

**sky.cactus** 04:51
Recommend grabbing TransactionType `3` instead of `7f`.

**sky.cactus** 04:51
It will be much easier to keep track of "consumed" numbers if they are approximately sequential.

**samwilsn** 04:51
Even though it's a reservation, and not a true transaction type?

**sky.cactus** 04:51
Yeah.

**sky.cactus** 04:52
I am weakly trying to avoid having to track "consumed" numbers somewhere.  So far, we have a small enough number of new "types" that we can just track "last used" pretty easily without any explicit tracking system.

**sky.cactus** 04:52
Also, I think there may have been some problems with 7f that someone brought up...

**sky.cactus** 04:53
Oh, no.  It was 0x19 that is problematic because signed messages use that.

**sky.cactus** 04:58
The stuff currently in Security Considerations should be moved to Rationale I think.  Though, there probably should *also* be a mention about the ORIGIN change in backward compatibility.

**sky.cactus** 05:00
Re: `ORIGIN` argument.  You are missing (4) the call cannot be conditional.  This property is already invalidated by the fact that a miner can conditionally include a transaction.

**samwilsn** 05:10
Think so? It's definitely security related for existing contracts.

**samwilsn** 05:11
Ah, that's a good one! It does mean the transaction can be included _only if specific conditions are met_

**sky.cactus** 05:11
It may be worth mentioning it in the Security section, but worded differently.

**samwilsn** 05:11
Even _post_ conditions.

**sky.cactus** 05:12
Security section items should be warnings to implementors and users basically.
> Transactions will no longer be able to prevent call preconditions or post conditions using `ORIGIN`

**sky.cactus** 05:12
The rationale section is the appropriate place to go into more detail on your *reasoning* for making a decision.

**samwilsn** 05:13
Ah, okay. So in security considerations, just list the changes, but put the reason why I don't care in rationale.

**sky.cactus** 05:13
There is value in keeping the security considerations section short, because it increases the chance people will actually read it.  If they want more details they can go to the rationale.

**samwilsn** 05:36
Hm, is it a problem if an account's balance decreases without changing the nonce?

**sky.cactus** 05:43
Ugh.

**sky.cactus** 05:43
It is a problem if an accounts balance can decrease outside of a transaction signed by that account because it is a way to invalidate a transaction after it has been gossiped.

**samwilsn** 05:44
Right, but that's a fairly trivial check, no?

**sky.cactus** 05:44
<@!211091239112671234> probably can be more insightful on the impact this could have on the pending pool.

**samwilsn** 05:44
(also updated my branch)

**holiman** 07:29
Skimmed through the missed convo above.. First of all re  `rawTransaction` , I'm not 100% sure, but it might be that `clef` is able to take a raw unsigned transaction as input (alternatively, that I planned to do that but never got around to it).

**holiman** 07:33
I need to read up on it a bit before I have anything meaningful to say, will try to get some time for that in the near future

**samwilsn** 16:53
Ugh, I'm going back and forth on using EIP-712 for encoding the arguments... It would be so _nice_.

**lightclient** 16:55
wouldn't that allow for dapps to potentially conflict with the 3074 tx?

**samwilsn** 16:56
The domain separator and typehash would prevent that, no?

**lightclient** 16:56
oh okay, i was thinking of the format that just prepends "Ethereum signed msg"

**samwilsn** 16:57
Oh, no lol

**lightclient** 16:57
what's the advantage of 712 encoding?

**samwilsn** 16:57
Wallets support it, solidity can encode it efficiently

**samwilsn** 16:58
Downsides: it isn't finalized.

**pipermerriam** 17:00
Well, I'm pretty sure web3.py implements it, finalized or not

**samwilsn** 17:00
Yep. I think metamask has three versions of it.

**lightclient** 17:00
is there any precedent for a core change to depend on and ERC?

**samwilsn** 17:05
Are there EIPs that use `abi.encode`? That would be a similar dependency.

**sky.cactus** 17:05
Can you walk me through exactly how 712 encoding would work?

**sky.cactus** 17:05
And how it would be leveraged in a meaningful way?

**sky.cactus** 17:06
If the goal is just to make life easier for developers, *everyone* has tools for ABI encoding, certainly far more than have tools for 712 encoding.

**sky.cactus** 17:06
Also, I would rather design things well and have people build appropriate tools than have the design cater to *current* tools.  EVM changes are for life, tools are temporary.

**samwilsn** 17:42
Would be something like this in the invoker:

```
function invoke(address sponsee, uint256 nextra, address to, uint256 mingas, uint256 value, bytes calldata, uint8 v, bytes32 r, bytes32 s) {
    bytes memory arguments = abi.encode(sponsee, nextra, to, mingas, value, calldata, v, r, s);
    call_precompile(arguments);
}
```

Then in the precompile, you'd do something like:

```
DOMAIN_SEPARATOR = keccak256(abi.encode(
    keccak256("EIP712Domain(uint256 chainId,address verifyingContract)"),
    chainid(),
    address(invoker)
));

TYPEHASH = keccak256("Eip3074(address sponsee,uint256 nextra,address to,uint256 mingas,uint256 value,bytes calldata");

bytes32 digest =
    keccak256(abi.encodePacked(
        "\x19\x01",
        DOMAIN_SEPARATOR,
        keccak256(abi.encode(TYPEHASH,
                             sponsee,
                             nextra,
                             to,
                             mingas,
                             value,
                             calldata))
));

require(sponsee == ecrecover(digest, v, r, s));
call_set_sender{value: ...}(calldata...);
```

**sky.cactus** 17:47
And what advantage does that provide over RLP or ABI encoding?

**sky.cactus** 17:49
At the least, it requires *more* infarstructure than ABI encoding since ABI encoding is a subset of it.  🙂

**sky.cactus** 17:49
I feel like signing `Type || abi.encode(...)` is significantly simpler.

**samwilsn** 17:53
It's easier to encode in Solidity, so that's a little nicer than RLP.

I don't think 712 is significantly harder to sign. It's `keccak256(abi.encode(...)) ++ some_constant ++ abi.encode(...)`

**sky.cactus** 17:56
```
bytes32 digest = keccak256(abi.encodePacked(Type, abi.encode(
    sponsee,
    nextra,
    to,
    mingas,
    value,
    calldata
)));
require(sponsee == ecrecover(digest, v, r, s));
call({ from: sponsee, value: ... }(calldata...);
```

**sky.cactus** 17:56
That seems *way* simpler to me than what you have above.

**sky.cactus** 17:56
I think we are debating over the margins though, so to me the question is "what do we gain?"

**samwilsn** 18:05
Benefits of EIP-712:
 - Reusing structured signature code in wallets

Downsides of EIP-712:
 - Two extra keccaks over naively `abi.encode`-ing the calldata

**jochembrouwer** 18:15
Hi guys, what chain ID are you using in the state tests of EIP2930? Tests do not define chain id, is it 0?

**sky.cactus** 18:23
Why is it better to reuse "structured code" in wallets over reusing ABI encoder in wallets?

**samwilsn** 18:26
Yeah, I mean I guess I don't really care that much. I'll just `abi.encode` the arguments together

**sky.cactus** 18:30
It is unclear to me what the purpose of the domain separator is after reading 712, including the rationale for why the domain separator exists.  😖

**sky.cactus** 18:30
And the domain separator in your example feels weird, given that we don't include chain ID or a contract address.

**samwilsn** 18:33
In mine, I do include the invoker address and the chain id

**samwilsn** 18:34
The domain separator, at least as far as I understand, is to keep EIP-712 packages for contract A from being valid for contract B

**sky.cactus** 18:34
Invoker doesn't *have* to be a contract though.

**samwilsn** 18:35
No, but that's fine

**samwilsn** 18:35
Still has an address

**sky.cactus** 18:35
I don't see how that domain seperator given any guarantee of signature uniqueness across applications.

**sky.cactus** 18:35
You would need some sort of globally unique application ID.

**samwilsn** 18:35
Oh, this is actually missing `invoker`

**samwilsn** 18:36
Isn't that `verifyingContract`?

**sky.cactus** 18:37
An invoker (especially an EOA invoker) can be a verifier for multiple applications.

**sky.cactus** 18:37
Under normal circumstances I think you would be right that invoker would provide uniqueness guarantees, but in this specific special case I don't think it does.

**samwilsn** 18:37
Ah, you meant specifically for EIP-3074

**sky.cactus** 18:38
Yeah.

**sky.cactus** 18:38
I suppose maybe it works out since the invoker is how you are managing reply attacks anyway.

**samwilsn** 18:38
Yeah, it really doesn't add anything for EIP-3074, beyond just signing over the invoker address.

**lightclient** 21:31
<@!301186049323958275> do you have any thoughts on whether 3074 should be a precompile or opcode? Originally, 3074 expected to have a storage trie underneath to store nonces. Now that's no longer the case, so I am leaning farther towards the opcode route.

Pros:
* precompiles are generally pure functions, this wouldn't be pure
* less things to reason about, e.g. no need to deal with call vs. delegatecall vs. callcode - etc
* seems like a logical extension to the `*CALL` family

Cons:
* requires a lot of inputs, so it may be a bit unwieldy
* ?

can't think of so many cons, maybe <@!689161464829050960> can fill some in?


### 2021-02-26

**sky.cactus** 02:31
Precompile can be called by an EOA.

**lightclient** 02:44
EOAs calling the precompile should be relatively rare though

**sky.cactus** 02:53
I can imagine people using it to sponsor their own transactions.

**sky.cactus** 02:53
E.g., get airdrop tokens out of their own accounts and to sweep accounts and such.

**samwilsn** 03:42
Aight, so how likely are UNGAS or other gas unobservability type proposals?

**sky.cactus** 03:52
Why does UNGAS matter?

**samwilsn** 04:10
One of the changes suggested was returning the gas used for the call, that way even if UNGAS or something similar would come around and disable `GAS`, this particular use case would continue to work.

**samwilsn** 04:11
I do generally dislike planning an EIP around what _may_ come in the future though.

**sky.cactus** 04:14
Which use case are you trying to solve for exactly?

**sky.cactus** 04:14
The one where someone loops until they are out of gas?

**samwilsn** 04:14
Yeah. Basically where you have to reserve gas so something can run after `CALL_PRECOMPILE`

**sky.cactus** 04:22
That won't help you reserve gas I don't think?  It will just tell you that you ran out.

**samwilsn** 04:24
It's kind of a two part problem:

You need gas observability even if `GAS` is nerfed, so we return `usedgas`.

There is a lower bound guaranteed to be specified off-chain (with `mingas`), so it's safe to strictly set the gas sent with the transaction.

**sky.cactus** 04:25
Doesn't the fact that you can limit gas provided to the call entirely solve the problem?

**samwilsn** 04:26
Yes, but at least one (and I can't remember which) ungas-styled proposal changes CALL to always forward all gas.

**samwilsn** 04:28
It would just be safe to _not_ forward all gas because `mingas` is set off-chain

**samwilsn** 04:30
@/vbuterin goes into it a little bit here: https://ethresear.ch/t/counter-proposal-to-oil-karma-per-account-gas-limits/7433

**sky.cactus** 04:33
I think I'm ambivalent.  If the options are "return gas used" vs "return void", then even though I don't care much about returning gas used, it seems pretty low cost.

**sky.cactus** 04:33
Though, maybe it increases implementation complexity to return gas used?

**samwilsn** 04:34
Right now the returndata from `CALL_PRECOMPILE` is one byte (1 == success, 0 == failure), followed by the returndata from the callee.

**samwilsn** 04:34
Since there's already that one extra byte... I don't think I'd mind adding gas used.

**sky.cactus** 04:39
What do you mean "that one extra byte"?

**sky.cactus** 04:39
I forgot that in the EVM there are no exceptions, only returns.  That puts me pretty firmly into the "don't return gas used" camp.

**samwilsn** 04:41
The return data from `CALL_PRECOMPILE` is `SUCCESS || returndata(callee)`. The extra byte I'm referring to is `SUCCESS`.

**samwilsn** 04:41
So instead it would be `SUCCESS || GAS_USED || returndata(callee)`

**sky.cactus** 04:41
`returndata(callee)` is done through memory I thought?

**samwilsn** 04:41
All three are

**sky.cactus** 04:41
success/failure isn't done through the stack?

**samwilsn** 04:42
success/failure of the precompile has to be separated from success/failure of the callee, no?

**sky.cactus** 04:42
Why?

**samwilsn** 04:42
If the callee failed, it should increment whatever replay protection the invoker is using

**sky.cactus** 04:42
Feels like it would be simpler to have the precompile revert on failure, which includes failure of the inner call (in which case it would propogate the revert).

**sky.cactus** 04:43
That is up to the caller to do.

**samwilsn** 04:43
What is caller? Like the sponsor, or the invoker?

**sky.cactus** 04:43
Invoker.

**sky.cactus** 04:44
(or the sponsor, depends on how you have things setup I suppose)

**samwilsn** 04:44
Yeah, for sure. For this scenario there would have to be an invoker contract (because when sponsor == invoker, you don't have any replay protection for the sponsee)

**samwilsn** 04:45
Alright, so the callee reverts, but the sponsor still wants to deduct value from the sponsee's balance.

**samwilsn** 04:45
How does the invoker know if the call reverted because of a bad signature, or because the inner call reverted?

**samwilsn** 04:47
(on a weird sidenode, discord seems to spike to 100% CPU usage when you type 🤣 )

**sky.cactus** 04:47
It doesn't, and I don't think it needs to.

**samwilsn** 04:48
So you'd penalize the sponsor in that case?

**sky.cactus** 04:48
Why would it penalize the sponsor?

**samwilsn** 04:48
Sponsor sends the transaction-like package. `CALL_PRECOMPILE` fails, sponsor doesn't get funds.

**sky.cactus** 04:49
I see, the idea is that the invoker may be withdrawing funds from the sponsee as a next step.

**samwilsn** 04:49
Yeah, or approving an ERC-20 or something.

**sky.cactus** 04:49
I feel like this is a problem to be solved at a higher layer?

**sky.cactus** 04:50
By the time `CALL_PRECOMPILE` is called the invoker should be very confident it will not fail for malformed data reasons.

**sky.cactus** 04:50
And the sponsee should not be using invokers that are malicious (e.g., that have the *ability* to send less than mingas or not forward value).

**samwilsn** 04:51
Won't that end up duplicating a lot of checks? Like two `BALANCE` checks, two ecrecovers, etc

**sky.cactus** 04:51
`CALL_PRECOMPILE` failures should, IMO, be considered a programming error.

**sky.cactus** 04:52
I suspect in most cases the invoker will blindly forward all attached value, not be chipping in some of its own, so it doesn't need to do any balance checks.

**sky.cactus** 04:52
Signature validation is a fair argument though.

**sky.cactus** 04:53
How about this:  CALL_PRECOMPILE can have well defined revert reason codes, and when the callee reverts it can verify that the callee isn't trying to spoof one of its error codes (and if it is it will rewrite to CALL_PRECOMPILE error code).

**sky.cactus** 04:56
Inside CALL_PRECOMPILE:
```ts
result = call{from: signer, value: value}(data)
if (result == false) {
    if (returndata == BAD_SIG || returndata == WRONG_GAS || ...) {
        revert(CALLEE_OVERLAPPED_REVERT_CODE)
    } else {
        revert(returndata)
    }
} else {
    return(returndata)
}
```

**sky.cactus** 04:56
(pseudocode of course)

**sky.cactus** 04:58
Given page size for return data is 32 bytes, we can choose randomly selected values for revert reason constants such that the only way an overlap could occur is if the callee was maliciously trying to overlap.

**sky.cactus** 04:59
Alternatively, we could do UTF-8 encoded reverts with something like `precompile error: xxxxxxxxxxxxxx` which again should only overlap with a callee revert reason if they are being malicious (strings have the nice property of being easier to debug).

**samwilsn** 05:00
You think that's significantly better than a constant one byte prefix?

**sky.cactus** 05:00
I'm pretty against bitpacking.

**sky.cactus** 05:00
It adds complexity that *everyone* needs to deal with and understand.

**sky.cactus** 05:01
Revert reasons are something that every tool and dapp developer already "gets" so they'll do the right thing for free.

**samwilsn** 05:09
Revert reasons are already pretty complicated, but that's hidden in solidity.

**samwilsn** 05:09
(for some definition of complicated)

**sky.cactus** 05:10
Sure, but it is something that everyone already has to deal with (tools, users, contracts, etc.) and it is a well established/defined pattern.

**sky.cactus** 05:11
I would want to see a pretty compelling argument to have a special one-off mechanism for dealing with call failures that doesn't align with the way *everything else* deals with failure.

**samwilsn** 05:19
I _think_ this is how GSN does it: https://github.com/opengsn/gsn/blob/9856bdd7b55a779452fa7f30eebe39ef36a7b411/contracts/RelayHub.sol#L212

**sky.cactus** 05:22
Yeah, I'm not a fan of that (for the reasons above).

**samwilsn** 05:33
This is one reason to go for an opcode

**sky.cactus** 05:56
Why does an opcode change things here?

**sky.cactus** 05:57
re: opcode vs precompile I would likely defer to client developers on this.  In my mental model of how I would build a client, precompiles are easier to add than opcodes, but that may be an inappropriate intuition.

**samwilsn** 06:05
They're both fairly easy

**samwilsn** 06:05
But a precompile can only return one boolean plus a blob of bytes, where an opcode can push multiple values.

**sky.cactus** 06:07
As mentioned above, I don't care much about that benefit.  🙂

**sky.cactus** 06:07
Not having to deal with delegatecall as <@543900561460822016> mentioned above would be nice though.

**samwilsn** 06:08
Delegatecall isn't much of a problem, really. You can just treat it as a regular call like the other precompiles.

**samwilsn** 06:08
`CALL_PRECOMPILE` doesn't read/write any state (anymore)

**sky.cactus** 06:09
What about `STATIC_CALL`?

**samwilsn** 06:11
Would behave like static calling into the callee normally, but setting sender and origin

**samwilsn** 06:11
No idea why you'd want to do that, but maybe someone would want to?

**holiman** 13:51
shower thought: with the proposed schema, it would be possible to wrap multiple levels of sponsoring, right? So entering CALL_PRECOMPILE `n` times and each time entering a new `origin`, and then recursively backing out again. No practicalities in mind, just a thought.. ?

**holiman** 13:53
Also, I don't think the evm-level implementation should be too coloured by solidity or how wallets are constructed today, but rather focusing on what's best for the platform

**sky.cactus** 13:54
Do you think this would be better suited as a precompile or an opcode in the call family?

**holiman** 14:07
Not sure. On one hand, it 'feels' like a precompile. But precompiles are a bit nasty, since you can call them in N ways (call, static, delegate, codecall) and the semantics of that can be a bit funky to determine. But opcodes are problematic because they're evaluated differently... And then again, this could be it's own call-type, so it would fit snugly along `call` as `sponsoredcall`... I don't know

**holiman** 14:08
I guess it's a bit strange to have four call-type opcodes, and one call-type precompile, which you need to call to make it call

**holiman** 14:09
So right now I'm leaning towards it feeling more like an opcode, but I'm swaying like grass in the wind

**sky.cactus** 16:23
<@543900561460822016> also made the good (IMO) argument that this would be the first precompile that isn't pure.

**samwilsn** 16:29
It would break anyone using `tx.origin == msg.sender` as a reentrancy guard

**sky.cactus** 16:30
Only if we change ORIGIN semantics though, right?

**lightclient** 16:33
yes

**ryanleeschneider** 17:44
FWIW I also feel like an opcode makes more sense, with the nonce/replay protection moved out of the precompile that precompile feels a bit less self-contained.  Also from an implementation stand-point as someone just now looking at how the EVM and precompiles are implemented I can see a clear way to implement it as an opcode, but implementing it as a precompile requires larger refactors (because it's the first "impure" precompile so would need access to the EVM and StateDB).

**jochembrouwer** 21:34
I get a https error on https://explorer.yolov3.ethdevops.io/

**ryanleeschneider** 21:54
I don't think it came back up when the network was reset for the 2930 changes, even if I bypass the cert warning I still get a 503.

**jochembrouwer** 21:59
Can someone give me the state root of block 0 of yolov3?

**ryanleeschneider** 22:03
ya just a sec

**ryanleeschneider** 22:05
`0x18fe5753b162ee86c08809d8cfde565e2ca40c869c5f34b19f9e4478759e35e3`

**jochembrouwer** 22:06
Thanks! 😄

**ryanleeschneider** 22:07
Full block just in case you need it: https://gist.github.com/ryanschneider/18d1bb10354c5d3e4d3de772cda6e70e

**jochembrouwer** 22:07
Ah great! 😄

**jochembrouwer** 22:11
Don't I need the fork hashes to sync with the network? Due to devp2p? Do you maybe have the fork hashes? <@!388751025789468672>

**ryanleeschneider** 22:13
I'm not 100% sure I know what that means 🙂  Do you mean from before the reset?

**jochembrouwer** 22:14
These fork hashes https://eips.ethereum.org/EIPS/eip-2124

**jochembrouwer** 22:14
It is to check that we are on the correct chain, mainly to ensure we are not connecting to eth classic nodes

**ryanleeschneider** 22:17
Thanks, today I learned. 🙂  I'll see if I can find them in the geth codebase.

**ryanleeschneider** 22:18
Might also be in the genesis config Martin posted some time back.

**jochembrouwer** 22:19
Ah I checked Martin's file, but sadly these do not note the fork hashes

**ryanleeschneider** 22:22
Ya I don't see it defined in geth either (`.EIP150BlockHash` would be set if it were): https://github.com/ethereum/go-ethereum/blob/744707a490705f292b0558aa6807b3848a9c4bf9/params/config.go#L226

**ryanleeschneider** 22:24
Isn't the networkId and chainId being unique enough though?

**jochembrouwer** 22:25
Sadly I don't know enough about this specific EIP, only that it uses these hashes to filter out the wrong peers, which would be my initial thought where a problem could be if I have a bootnode but cannot sync

**samwilsn** 23:11
<@!543900561460822016> ran into something like this, I think.

**ryanleeschneider** 23:12
Oh which sync protocol are you trying?  IIRC fast sync was broken on the bootnode at some point and I'm not sure if it was re-deployed after being fixed, I've been using full sync

**ryanleeschneider** 23:16
I guess you could also trying setting the fork hash to `0xf1f2876e8500c77afcc03228757b39477eceffccf645b734967fe3c7e16967b7` (the hash of block 0)

**ryanleeschneider** 23:19
I just did that in geth and it seems to be working (I'm resyncing ok from an empty chain)

**ryanleeschneider** 23:23
(oh but setting it to an invalid hash _also_ works so I must be missing something else to fully turn on the feature)

**ryanleeschneider** 23:26
Actually n/m EIP-150 is a totally different "verify fork hash" step 😊

**ryanleeschneider** 23:44
Ok, found it: https://github.com/ethereum/go-ethereum/blob/e01096f531862b982833732514376cead8d58e82/eth/handler.go#L257

I don't see it exposed anywhere so added a logger to dump it am getting `0xa308affe`


### 2021-02-27

**jochembrouwer** 13:59
We are getting the same fork hash. We just fixed the problem, and have connected to YoloV3 😄 Thanks <@!388751025789468672>

**jochembrouwer** 14:38
Is there a fuzzer online for YoloV3? Looks like there are a lot of transactions.

**jochembrouwer** 15:11
Can report that JS just succesfully synced to YoloV3 😄


### 2021-03-01

**yahgwai** 16:49
<@!689161464829050960> does the `valueSponseeMax` parameter in 3074 break some current mempool invariants? Before 3074 it wasn't for the balance of an external account to decrease unless a transaction emanated from the account, this wouldn't be true after 3074. Do miners rely on this invariant for computing transaction validity when packing transactions?

**samwilsn** 16:50
It does, yes. `valueSponseeMax` is probably the first to go if anyone has an issue with it.

**yahgwai** 16:53
hmm, shame. Also what's the envisioned purpose of this being a max value?


### 2021-03-02

**sky.cactus** 04:07
<@689161464829050960> plan on proposing call precompile/opcode to London?  Now is the time!  https://discord.com/channels/595666850260713488/745077610685661265/816061192187150347

**samwilsn** 05:56
https://github.com/ethereum/pm/issues/260

**sky.cactus** 09:29
<@689161464829050960> I *think* the consensus in here was that 3074 should be an opcode rather than a precompile.  It was weak, but I didn't hear anyone defending precompile and there were non-zero people weakly lobbying for opcode.

**sky.cactus** 09:29
I'm also weakly in opcode camp now as well.

**samwilsn** 16:40
I'll make the switch


### 2021-03-03

**samwilsn** 00:14
https://github.com/ethereum/EIPs/pull/3312

**samwilsn** 00:14
I think that's acceptable, but 🤷

**sky.cactus** 05:13
<@689161464829050960> What are your thoughts on `CALL_FROM` as the opcode name?

**lightclient** 05:14
it breaks the `*CALL` scheme though 😦

**sky.cactus** 05:14
`FROMCALL`?  😬

**sky.cactus** 05:14
`SPONSOREDCALL`?

**sky.cactus** 05:15
`IMPERSONATEDCALL`?

**lightclient** 05:15
we came up with a couple: `TXCALL` `SIGNEDCALL`

**sky.cactus** 05:15
`TXCALL` is what is currently in the EIP.

**sky.cactus** 05:15
I'm not a fan of it personally, as I don't think it accurately captures what it is doing.

**lightclient** 05:15
i agree, not quite a tx

**sky.cactus** 05:16
`SIGNEDCALL` I like more, but I still feel it isn't a *great* description of the *what*, but rather a description of the *how*.

**sky.cactus** 05:16
I generally think functions should be named after their *what* not their *how*.

**sky.cactus** 05:16
(and opcodes are like little tiny functions)

**lightclient** 05:17
`IMITATECALL`

**sky.cactus** 05:17
This is most certainly not a hill I want to die on, or even spend a large amount of time fighting on.  I would just prefer to come up with a name that indicates *what* this does rather than *how* it does it.

**sky.cactus** 05:17
I think `IMPERSONATE` is used more often in software for this purpose than imitate.

**lightclient** 05:18
`CALLAS` and `CALLFROM` are the best IMO if it were not for breaking the naming convention

**sky.cactus** 05:18
Both imitate/impersonate I think are basically the same though.

**lightclient** 05:18
i went to the thesaurus result for impersonate 😄

**sky.cactus** 05:19
I like `IMPERSONATECALL` the best so far.

**sky.cactus** 05:19
Or `CALLAS` if we are willing to break the convention.

**lightclient** 05:20
we would be stealing `IMPERSONATECALL` from 2997 (not that it's a very big deal)

**lightclient** 05:20
maybe we float `CALLAS` to broader community?

**sky.cactus** 05:20
Are we allowed to use underscores?  😬

**sky.cactus** 05:20
`CALL_AS`

**lightclient** 05:21
i mean, if we're breaking conventions - why not!

**sky.cactus** 12:56
<@689161464829050960> Did you disagree with the additional changes I proposed in https://ethereum-magicians.org/t/eip-3074-sponsored-transaction-precompile/4880/5, or have you just not yet had a chance to read about/think about/integrate them?  If it is the latter, I would be curious to hear your arguments on the matter.

**sky.cactus** 12:57
Also, I have submitted two PRs related to some stuff we have discussed in here on 3074.  My hope is to give us a place to catalog discussion and (if you ultimately agree) to make it easy to make the change.

**samwilsn** 16:03
I forgot about the reordering, so I'll get to that. I really don't think we should remove chainID though.

**sky.cactus** 16:12
Can you remind me why, or better yet encode your reasoning in the magicians thread so I don't keep asking you.  😄

**samwilsn** 16:19
Sure thing!

**samwilsn** 16:19
tl;dr is that I think chain-id agnostic invokers will be exceedingly rare.

**sky.cactus** 16:35
Is there a reason you think that contracts cannot implement replay handling logic?

**sky.cactus** 16:35
Or do you just think the EVM should be programmed to do that for the user?

**sky.cactus** 16:47
<@689161464829050960> Can you help me understand the `sponser != sponsee` check?

**sky.cactus** 16:47
What is the attack vector where a sponsor sponsors themselves?

**ryanleeschneider** 16:49
This one is my initial favorite, but might be overly specific RE: the "what" vs "how"

**samwilsn** 16:50
The chain-id check can be implemented in the invoker, but it's gonna be in practically every invoker, no?

**samwilsn** 16:51
If a contract currently assumes that `tx.origin == msg.sender` only happens in the top-level stack frame, they might rely on it for reentrancy protection.

**sky.cactus** 16:53
In my PR where I removed the changes to `ORIGIN`, I mentioned that I hated it but didn't like coupling the change of semantic meaning of `tx.origin`.  However, I have zero problem breaking contracts that use it despite security experts and core developers telling them not to for half a decade.

**sky.cactus** 16:53
So my preference is to leave `ORIGIN` to still mean `ORIGIN`, but not create additional checks in the opcode execution to protect people who are doing things they were advised against doing.

**sky.cactus** 16:55
To put it another way, I don't think we should go out of our way at all to help people who have been using `tx.origin`.

**sky.cactus** 16:55
The primary use case for replayable transactions is one-time contract deployments.

**sky.cactus** 16:55
Though, thinking more on this I guess this cannot be used for sponsored deployments since we don't do a `CREATE` in the case where `to == 0`?

**samwilsn** 16:57
Yeah, you'd have to call into a standardized deployer contract to do it.

**sky.cactus** 16:57
Do we *want* to enable sponsored contract deployments?

**sky.cactus** 16:57
`if (to == 0) create(...) else call(...)`

**samwilsn** 16:58
<@!415548822983278593> was arguing for that as well.

**samwilsn** 16:58
`CALL` doesn't create a new contract, so for consistency, I think we shouldn't do that.

**samwilsn** 16:59
And you _can_ still create contracts, just less ideally.

**samwilsn** 18:05
I think the only thing that I'm undecided on is returning gas used.

**samwilsn** 18:05
(took `valueSponseeMax` back out since it has weird mempool implications)

**sky.cactus** 18:07
Meaning you cannot send value to the sponsored transaction from the sponsee?

**sky.cactus** 18:08
FWIW I'm still pretty against this.  It doesn't align with how any CALL opcodes behave and we don't have a good place to put it that doesn't totally change the behavior of how call semantics works.

**samwilsn** 18:09
Exactly. Any value has to come from the invoker.

**samwilsn** 18:09
We can put it on the stack, no?

**samwilsn** 18:09
Much easier as an opcode.

**sky.cactus** 18:09
Oh, so you still can pass value along?

**lightclient** 18:09
is the reason for gas used incase gas becomes unobservable?

**samwilsn** 18:09
Yes

**samwilsn** 18:09
Exactly.

**sky.cactus** 18:10
This would be a surprising behavior seeing as how none of the other CALL opcodes push more than just success boolean onto the stack.

**sky.cactus** 18:10
And I feel like adding gas observability in case we remove gas observability isn't a great argument.  🙂

**sky.cactus** 18:11
We don't want to remove gas observability in a way that makes it still observable, we want to remove gas observability period.

**sky.cactus** 18:11
And force developers to come up with paradigms that don't require gas observability.

**lightclient** 18:11
gas observability is a requirement of sponsored txs

**samwilsn** 18:11
We're already pushing two stack elements 😉

**sky.cactus** 18:11
Hmm, really?  What?

**sky.cactus** 18:11
I thought it was just the success/failure?

**sky.cactus** 18:12
*grumble* (found it)

**samwilsn** 18:12
https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3074.md#outputs

`success` and `calleeSuccess`

**sky.cactus** 18:13
I'm against that for the same reason I was before.

**sky.cactus** 18:13
We should be returning a single success boolean and an appropriate revert reason.

**samwilsn** 18:13
This particular flavor of gas observability is safe, so it shouldn't be a problem.

**samwilsn** 18:13
No other opcodes set a revert reason though, and none of them modify a user supplied revert reason, afaik

**sky.cactus** 18:14
What prevents people from using `TXCALL` to gain access to gas observability?

**samwilsn** 18:14
They could!

But the contract can never reduce the amount of gas below what the EOA signed, so there's always a way for a human to set the gas limit.

**sky.cactus** 18:15
> No other opcodes set a revert reason though
Perhaps they should. 🙂

**sky.cactus** 18:15
Useful errors are useful.  Consistent error mechanics are useful too.

**sky.cactus** 18:18
I'm getting quite tired (very late here), would you mind writing up your arguments for gas observability (why we want them, and why they aren't bad, and why it wouldn't create a way to get around gas observability removal) and also why you think two return values is better than one return value and a revert reason.  I would like to continue to press on getting 3074 into a state everyone is happy with so it has a high chance of landing in Berlin, but I acknowledge that I'm below useful in a discussion at the moment.

**sky.cactus** 18:19
Perhaps on the discussions-to thread.

**samwilsn** 18:21
I can do that, sure. I really appreciate your input!


### 2021-03-04

**sky.cactus** 14:14
I feel like we should be using the stack more for parameters to the opcode rather than `argsOffset/argsLength`.  Especially the arguments that need to be validated by the opcode itself.

**sky.cactus** 14:19
```
push gas
push value
push y_parity
push r
push s
push sponsee
push type
push signed_data_offset
push signed_data_length
push return_data_offset
push return_data_length
txcall
```

**sky.cactus** 14:20
It does appear you are intentionally leaving out `invoker` and `chainid` to save resources, this should be discussed in the rationale.  I would personally prefer that the entire signed data package is included in the transaction as I tend to prefer readability over micro-optimizations (saving 24 bytes), but I can appreciate the argument against that in this case.  If `invoker` and `chainid` are not explicitly included, I think we should just put everything on the stack and not have an `args`.

**samwilsn** 17:40
I was actually thinking about that. It seems like it should be possible to structure your function arguments so that they can be straight `calldatacopy`'d into memory for the opcode, no?

I'd like to put all the signed arguments in memory, and the unsigned arguments on the stack. Seems... appropriate?

As more of a moonshot argument, if we use `type`  we could introduce more types of TLPs and if all of the signed arguments are in memory, we won't need to introduce new opcodes.

**sky.cactus** 17:55
This *feels* like an over-optimization.  I *suspect* that most contracts will be written in Solidity and are unlikely to benefit from such things.  Also, the cost of pulling 10 extra fixed size (less than 32 bytes) items out of calldata and pushing them onto the stack is quite negligible.

**sky.cactus** 17:55
The problem with over-optimizations, of course, is that they are really difficult to argue against.  🙂

**sky.cactus** 17:56
The argument against is basically, "I have over-optimized before in my life, and it did not end well."

**samwilsn** 17:56
I'd actually say that's a nice property, and not a real argument for putting everything in memory.

**lightclient** 17:56
aren't the arguments always in memory already as part of `CALLDATACOPY`?

**sky.cactus** 17:56
Yeah.  I'm proposing moving them to the stack, which would require pulling them *out* of memory.

**lightclient** 17:57
the advantage being it more closely follows existing `*CALL` ops?

**sky.cactus** 17:57
Yeah.

**sky.cactus** 17:57
Lower chance of bugs and all of that abstract stuff around "consistency is valuable".


### 2021-03-05

**ansgar.eth** 00:53
I tried to come up with a (relatively) simple example for an invoker contract for EIP-3074:

**ansgar.eth** 00:53
https://gist.github.com/adietrichs/ab69fa2e505341e3744114eda98a05ab


### 2021-03-06

**sky.cactus** 23:51
<@543900561460822016> why `SIGNEDCALL`?


### 2021-03-07

**lightclient** 03:16
It follows the `*CALL` scheme and I think it is the most accurate mnemonic

**sky.cactus** 03:20
Why do you find it more accurate than impersonate?

**sky.cactus** 03:21
The same question could be asked in reverse, but I don't have a good answer on the tip of my tongue so I'm hoping you can lead the discussion.  😬

**sky.cactus** 03:21
My gut finds impersonate more accurate, but I don't know exactly why at the moment.

**lightclient** 03:22
I think impersonate has a more neutral to negative connotation, whereas signed is strictly a positive, secure connotation

**sky.cactus** 03:22
I think I like impersonate because it is used in other languages/frameworks for almost this exact thing (making a call under the guise of another user).

**sky.cactus** 03:23
Like you may "impersonate" root when using `su`/`sudo`.

**lightclient** 03:23
Is that the actual language for that? I’m not sure

**sky.cactus** 03:23
It is somewhere, I want to say .NET uses it at least?

**sky.cactus** 03:23
I *feel* like I have run across that terminology a couple times but it was a long time ago in a past life so could be mistaken.

**lightclient** 03:24
impersonate: "pretend to be (another person) as entertainment or in order to deceive someone."

**sky.cactus** 03:24
https://docs.microsoft.com/en-us/dotnet/api/system.security.principal.windowsimpersonationcontext?redirectedfrom=MSDN&view=netframework-4.8

**lightclient** 03:25
given the first definition of impersonate has "pretend" in it, i'm pretty strongly against mixing that terminology with something that should be cryptographically secure

**sky.cactus** 03:25
Masquerade?

**sky.cactus** 03:25
We literally are lying about the `CALLER`.

**sky.cactus** 03:25
I feel like pretend/impersonate/masquerade all accurately capture that.

**sky.cactus** 03:26
And while we are doing it in a cryptographically secure way, we *are* lying none the less.

**lightclient** 03:26
i guess it depends on how you think about `CALLER`, I think about it as "the caller said it was okay to do this"

**sky.cactus** 03:27
Apparently `personate` is a word that means the same thing (basically) as `impersonate` but without the negative connotation.  😄

**sky.cactus** 03:27
> play the part of (a character in a drama).

**lightclient** 03:27
personate: pretend to be (someone else), especially for **fraudulent** purposes such as casting a vote in another person's name.

**sky.cactus** 03:27
Meh, that is the second definition.  😛  Doesn't count.  😆

**lightclient** 03:27
haha

**sky.cactus** 03:28
Imitate?

**sky.cactus** 03:29
The reason I'm against `signed` is because it describes the how, not the what.  I am a firm believer that function names (and opcode names) should describe *what* the thing does, not *how* it does it.

**sky.cactus** 03:30
The how is an "implementation detail".

**lightclient** 03:32
ugh you make good points

**sky.cactus** 03:32
I'm sorry.  😢

**lightclient** 03:32
i guess i'm back to preferring `CALLFROM`

**sky.cactus** 03:32
I like that one and wouldn't fight against it.

**sky.cactus** 03:32
It does break the pattern of `*CALL`, but otherwise it is my first pick.

**sky.cactus** 03:33
`IMPERSONATE` is basically me trying to come up with a synonym for `FROM` word that can go in a different position in a sentence.  I don't actually like it more than `FROM`, it is just trying to solve the ordering problem.

**lightclient** 03:34
makes sense

**lightclient** 03:35
```
EOACALL
USERCALL
ACCOUNTCALL
```

**sky.cactus** 03:38
Meh.  I like `CALLFROM` better than all of those.

**sky.cactus** 03:38
`USERCALL` *maybe*?

**sky.cactus** 03:38
`ALTUSERCALL`?

**sky.cactus** 03:38
`ALTFROMCALL`?


### 2021-03-08

**samwilsn** 02:48
... how about `SUDO`

**sky.cactus** 02:52
`UDO`?

**samwilsn** 02:54
This is actually my personal favorite, if it wasn't so long 😦

**samwilsn** 02:55
Has anyone thought much about the ｍｉｎｉｍａｌ version? I think I'm going to switch to that tonight if I don't hear any objections.

**sky.cactus** 02:56
Minimal version?

**samwilsn** 03:06
https://ethereum-magicians.org/t/eip-3074-sponsored-transaction-precompile/4880/22?u=samwilsn

**samwilsn** 03:07
tl;dr only sign over type, invoker, chainid, and some hash value.

**sky.cactus** 03:08
Ugh, I hate that Discourse doesn't auto-subscribe you to things you reply to.

**samwilsn** 03:08
I don't really like Discourse much at all ^^;;

**sky.cactus** 03:09
Ahah!
[attachment: unknown.png]

**ryanleeschneider** 16:27
FWIW Microsoft does use the term "impersonate" in their security contexts for things kind of "su-ish" (it's been forever since I've done any Win32 programming so don't remember the specifics): https://docs.microsoft.com/en-us/windows/win32/secgloss/i-gly

**lightclient** 16:34
i realized the other day that `CALLCODE` already break the `*CALL` scheme, so i don't see any reason to not go with `CALLFROM` or `CALLAS` now

**lightclient** 16:34
my preference is `CALLFROM` as it is more readable

**samwilsn** 16:53
That's three for `CALLFROM`

**samwilsn** 16:53
I prefer `CALLAS` because we don't set origin.

That said, I think this is as close as we're gonna get to consensus on a name 😛

**sky.cactus** 16:59
I don't consider `ORIGIN` to have anything to do with `FROM`, so it makes `CALLFROM` an easier choice for me.  😄

**samwilsn** 20:40
Transactions don't come from the origin?

**samwilsn** 20:40
In any case, here's the next revision of 3074, hot off my keyboard: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3074.md


### 2021-03-09

**samwilsn** 00:07
Annnd another change. Less minor. Added `depthLeft` argument, among other things.

**sky.cactus** 02:52
Transactions do, calls dont.  🙂

**sky.cactus** 03:30
<@689161464829050960> I recommend following RFC 2119 for word choices, which means `**MUST**` instead of `shall`.

**samwilsn** 03:31
Sure, I can do that.

**underbasic** 03:31
I am new around here, but I have been involved in a number of protocol discussions to do with networking etc, I think using the RFC structure for EIP's wouldn't be the worst you know

**underbasic** 03:31
sorry if that is off topic

**samwilsn** 03:32
No worries! Probably the best place to discuss would be <#746566142700814426> ?

**samwilsn** 03:34
Welcome to the party 🎉

**sky.cactus** 03:35
<@689161464829050960> I feel like the call arguments are in the wrong order?

**sky.cactus** 03:36
It says `top-0` is the "most recently pushed item on the stack", but I believe that the order is effectively opposite for the other call opcodes?

**sky.cactus** 03:36
Where `retLength` is the last thing pushed on the stack before the call.

**sky.cactus** 03:37
(I may be wrong here, been a bit since I have looked at the EVM that closely and <@161241965181140994> could probably give an immediate answer)

**samwilsn** 03:37
https://github.com/ethereum/go-ethereum/blob/44c0bb2b44ca71790ccf8a842eccaa72619a2a02/core/vm/instructions.go#L642

**samwilsn** 03:37
I've done quite a bit of calling in my day 😉

**samwilsn** 03:38
gas is the most recent, then addr, value, inOffset, etc

**sky.cactus** 03:38
Huh.  TIL.

**samwilsn** 03:39
I had to double check myself, which is why I had the link handy 😉

**samwilsn** 03:40
I _think_ EIP-3074 is shaping up nicely.

**samwilsn** 03:40
I might be biased though

**sky.cactus** 03:40
I'm hoping we can get it into Review soon to increase its chances of London inclusion.

**sky.cactus** 03:41
Recommend removing the extraneous `valid` here:
[attachment: unknown.png]

**sky.cactus** 03:41
Same for `success` below it.

**sky.cactus** 03:41
Or turn them into `#####` headings.

**samwilsn** 03:43
https://github.com/ethereum/EIPs/blame/master/EIPS/eip-3074.md#L114

**samwilsn** 03:43
I think they already are

**samwilsn** 03:43
Just doesn't render well

**sky.cactus** 03:43
Ah, yeah.  If they have the \`...\` around them then that style overrides the heading style.

**samwilsn** 03:44
It doesn't always though :\

**sky.cactus** 03:44
In this case, I would probably remove the code block (though I can appreciate why you have it there).

**samwilsn** 03:44
I just wanted monospace headings 😛

**sky.cactus** 03:44
Yeah, I would have defaulted to the same thing as you I think.

**sky.cactus** 03:45
Maybe change the heading to something like this?
```
Return Value - `valid`
Return Value - `success`
```

**sky.cactus** 03:46
Just to help make it more clear when rendered that it is a heading line?

**samwilsn** 03:46
Sure!

**sky.cactus** 03:47
Is the idea with removing `gas` from the check that a user should verify that the sponsor contract does the right thing before using it, so we don't have to sign over it?

**samwilsn** 03:48
Yeppers

**sky.cactus** 03:48
Why not also include `chainId` in `extra` then (for the same reason)?

**samwilsn** 03:48
Yeah... I think it can go as well.

**samwilsn** 03:48
It just feels like checking chain id is the common case

**samwilsn** 03:49
Where gas... maybe not so much with trusted sponsors?

**sky.cactus** 03:49
Do we gain something significant by trying to guess and then optimize the common case here?

**samwilsn** 03:49
The tiniest of gas savings, and a tiny bit less complexity in the invoker?

**sky.cactus** 03:50
Having more explicit checks in the invoker rather than implicit checks by `CALLFROM` may lend itself to auditability/readability.

**sky.cactus** 03:50
The gas savings should be on the order of less than 1 I would imagine?

**samwilsn** 03:51
like 15 or so

**sky.cactus** 03:51
We still have to look up and check the `chainid` in either case, putting the check inside the opcode just means we don't have to do gas accounting between operations.

**samwilsn** 03:51
Yeah, I'll take it out

**samwilsn** 03:52
<@!543900561460822016>'s been pushing to remove `type` as well, and just stick a double zero at the start of the signed bytes.

**sky.cactus** 03:52
You mean change `SPONSORED_TYPE` to `0x0`?

**samwilsn** 03:52
No, use 0x00 0x00

**sky.cactus** 03:52
That would be `SPONSORED_TYPE` `0x0`.

**lightclient** 03:52
It would just be a magic 2byte

**samwilsn** 03:52
uint16 vs uint8 I think

**sky.cactus** 03:53
That is, it would consume the signature space for type `0`.

**lightclient** 03:53
Idk what serialization scheme would start with a 0x00?

**sky.cactus** 03:53
Anything after the first byte can be whatever we want.  What matters is that it is consuming the transaction type 0 signature space.

**lightclient** 03:53
I know RLP wouldn’t, maybe SSZ would?

**lightclient** 03:54
I’d be happy if we came up with something that wouldn’t collide with those two

**sky.cactus** 03:54
The idea with typed transactions is that we shouldn't have to *ever* worry about signature collision between transaction types.  That is, when developing a new transaction type, no one should have to think harder than "is my first byte unique".

**sky.cactus** 03:54
RLP today, SSZ tomorrow, something else after that, raw message signing after that, etc.

**sky.cactus** 03:55
Nothing should ever possibly collide as long as you follow the **one** simple rule of "unique first byte".

**sky.cactus** 03:55
In hindsight, the name `Transaction Type` is a misnomer, it should be `Signature Type`.

**samwilsn** 03:55
"Envelope"

**sky.cactus** 03:55
🤔 I wonder if it is too late to rename it...

**samwilsn** 03:56
Don't let your dreams be dreams!

**sky.cactus** 03:56
"Signed Data Envelope Type"

**lightclient** 03:56
Nah, we haven’t shipped it yet

**lightclient** 03:56
Easy fix

**sky.cactus** 03:56
Unfortunately 2718 actually includes more than just that, it also specifies merkle trie encoding, receipt encoding, etc.  😢

**sky.cactus** 03:57
Apparently I failed at following my own rule of "don't confound concerns in EIPs"!

**samwilsn** 03:58
Sorry to change the topic, but I am somewhat worried about the whole `tx.origin == msg.sender` thing. The safest option is still to ban self-sponsoring.

**sky.cactus** 03:58
What are you worried about?

**samwilsn** 03:58
Anyone who ever uses that check for any reason lol

**sky.cactus** 03:58
There *will* be contracts that break.  We (security community) have been telling people to **not** do those checks for half a decade.

**sky.cactus** 03:59
I think at some point, people need to take responsibility for not listening, and for me this crosses that threshold.

**sky.cactus** 04:00
~~Actually, what would break exactly <@689161464829050960>?~~

**sky.cactus** 04:01
* `tx.origin == me`
* `tx.to == my contract`
* my contract then conditionally calls external contract
* `msg.sender == me`
* external contract does `require(tx.origin == msg.sender)` which passes

**sky.cactus** 04:02
Such defenses were already broken since miners could conditionally call a contract anyway.

**sky.cactus** 04:02
And this includes MEV Geth, which allows any bot author to conditionally call contracts.

**sky.cactus** 04:03
To put it another way, I don't believe we are breaking anything that wasn't already broken.

**samwilsn** 04:04
If you had an ERC-721 guarded by `require(tx.origin == msg.sender)`, and you called back into it during an `onERC720Received` callback

**samwilsn** 04:05
As an example

**sky.cactus** 04:05
Does that pattern exist in the wild (reentrancy protection via origin check)?

**samwilsn** 04:05
No idea

**samwilsn** 04:05
I was going to look, but am lazy.

**samwilsn** 04:06
Is there a giant database of deployed contracts I can just... grep? 😉

**sky.cactus** 04:06
🤷

**samwilsn** 04:06
Same

**samwilsn** 04:06
Wouldn't be too hard to check, I think.

**samwilsn** 04:07
Just search for ORIGIN in compiled bytecode. I don't think it's super common.

**samwilsn** 04:07
Or even contracts containing both ORIGIN and SENDER.

**sky.cactus** 04:07
Finding all contracts with `require(tx.origin == msg.sender)` wouldn't be hard.  Figuring out *why* they are using it is harder.

**samwilsn** 04:07
Agreed

**sky.cactus** 04:08
There are a lot of contracts that mistakenly think `require(tx.origin == msg.sender)` protects them from conditional execution.

**sky.cactus** 04:08
Like gambling games, for example.

**samwilsn** 04:08
Yeah, I noted that in the security section.

**samwilsn** 04:08
This certainly makes conditional execution easier lol

**sky.cactus** 04:19
<@!187490121698770945> What are your thoughts of putting a "list" into eth1.0-specs for the various transaction types?  We need to make sure they never collide, which means we need to track which ones are "used".  We have legacy transactions (which I think consume two types), 2930, 1559, and now 3074.

**sky.cactus** 04:19
It is eventually going to be hard to track down all of the "used" types, and EIPs aren't a great place for lists that change with time.

**samwilsn** 16:29
Huh, "shall" and "required" are also valid RFC2119

**lightclient** 20:07
<@301186049323958275> FYI https://twitter.com/ricmoo/status/1369378019949809668?s=21

**samwilsn** 20:51
Would <@!543900561460822016>, <@!415548822983278593> or <@!301186049323958275> object to being added as authors on 3074? You've all contributed more than enough to get some credit.

**lightclient** 20:53
No objection


### 2021-03-10

**sky.cactus** 02:58
I definitely agree to adding that if we can find a place to put the list I mentioned above.

**sky.cactus** 02:59
No objection, but also no desire.  I have argued in the past that the author line should be removed on final.  😄

**samwilsn** 03:00
I'll vote in favor of removing the author line when the EIPs get stuck into a cohesive document describing actual clients.

Until then, I think knowing who to poke for more information is essential 😉

**samwilsn** 03:00
(Not that my vote counts for anything 🤣 )

**ansgar.eth** 11:12
Our Great Dictator might favourably consider your opinion though when making his unilateral decision 😉

**ansgar.eth** 11:13
No objection

**ansgar.eth** 11:33
I have been thinking about a somewhat substantive change to EIP-3074, namely splitting it up into two opcodes, one for signature validation and one for the actual call. I wrote up the details here:

**ansgar.eth** 11:33
https://ethereum-magicians.org/t/eip-3074-sponsored-transaction-precompile/4880/41?u=adietrichs

**jason.carver** 17:30
I haven't personally verified it, but this seems to be a repository of all Etherscan-validated solidity sources on mainnet & ropsten: https://github.com/tintinweb/smart-contract-sanctuary

**samwilsn** 17:47
https://github.com/tintinweb/smart-contract-sanctuary/blob/master/contracts/mainnet/c7/c7EE21406BB581e741FBb8B21f213188433D9f2F_VaultUSDT.sol#L978

**samwilsn** 17:48
That's interesting. `VaultUSDT` seems to have a blocklist for contracts that can be bypassed if `msg.sender == tx.origin`.

**ansgar.eth** 21:37
do we know what kinds of contracts are usually greylisted?

**ansgar.eth** 21:38
because if it is really only about "sender is EOA", then this is still true under 3074

**ansgar.eth** 21:53
I found other versions of this contract that use the openzeppelin `isContract` library function in that place instead

**ansgar.eth** 21:54
https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/contracts/utils/Address.sol

**ansgar.eth** 21:55
So the `isContract` pattern in general is probably relatively common. I think any version of programmable sponsored transactions breaks some assumptions there.

**ansgar.eth** 21:56
Although invariants like "I can reliably send ETH to it without triggering any execution" of course still hold.


### 2021-03-11

**sky.cactus** 03:48
<@689161464829050960> I'm not convinced that the `depthLeft` limit removal is safe.

**sky.cactus** 03:48
In particular, what if gas costs change in the future such that reaching max depth is possible?

**samwilsn** 03:51
Certainly a problem, but I don't know how much we can future-proof against that.

**samwilsn** 03:51
How enshrined is the 63/64th rule?

**sky.cactus** 03:57
🤷

**samwilsn** 07:30
I mean, sponsors make do without it today... Not much of an argument because you can always deploy new contracts, and changing an opcode is more difficult.

They'd have to remove or significantly alter the 63/64th rule to break the limit though. Minor call repricing shouldn't make that much of a difference.


### 2021-03-12

**sky.cactus** 04:36
<@689161464829050960> What are your thoughts on <@415548822983278593>'s suggestion to rework 3074?  I'm starting to come around to the argument a bit...

**samwilsn** 04:36
I love it.

**sky.cactus** 04:36
It is essentially an "approve" transaction for the entire blockchain (not just ERC-20s).

**sky.cactus** 04:36
"This is my representative, they can do whatever they want (or whatever they are programmed to do) as me".

**samwilsn** 04:36
Yeah! Sorta like dai's `permit(...)`

**sky.cactus** 04:37
Interestingly, you could could create contract wallets this way...

**samwilsn** 04:37
Couple outstanding points I'm undecided on though

**sky.cactus** 04:37
Create a one-time use address which gives a replayable approval to a particular contract.

**samwilsn** 04:38
Yep, exactly. <@!415548822983278593> has really been exploring that space

**sky.cactus** 04:38
The address would have no known private key associated with it, so the contract would be the sole owner of the assets.  However, the account would *appear* to be an EOA.

**samwilsn** 04:38
Biggest one is that I kinda want to reserve a stack argument for "value from sponsee"

**samwilsn** 04:39
Exactly. You can trustlessly transfer control of an EOA that way.

**samwilsn** 04:39
It's super elegant.

**sky.cactus** 04:39
Input argument to the `AUTHORIZEDCALL`?  Why do you think this is necessary?

**samwilsn** 04:39
I would like to be able to deduct funds from the sponsee's account

**samwilsn** 04:40
But you can't without a new transaction type

**sky.cactus** 04:40
It already has a `value` input.

**samwilsn** 04:40
That's value from the invoker though

**samwilsn** 04:40
Just like a normal call

**sky.cactus** 04:41
🤔

**sky.cactus** 04:41
I guess I assumed it was from the sponsee!

**samwilsn** 04:41
Unfortunately not 😦

**sky.cactus** 04:41
In fact, I think it *should* be from the sponsee.

**samwilsn** 04:41
Yeah, so does everyone *sigh*

**sky.cactus** 04:41
If the invoker wants to send money to the sponsee first, it can do that via regular `CALL`.

**samwilsn** 04:42
You just can't, without changing the mempool rules

**sky.cactus** 04:42
Hmm, this is the issue with having an account's balance change without a transaction signed by the account holder?

**samwilsn** 04:42
`value` doesn't go to the sponsee though, it goes along with the `AUTHORIZEDCALL`

**samwilsn** 04:43
Yeah, you could invalidate a bunch of txs from `A` if `A` is sponsored by `B`

**samwilsn** 04:43
Even worse, you could invalidate transactions from dozens (or more) accounts with a single transactions from `B`.

**sky.cactus** 04:44
Can we mitigate this by having `AUTHORIZEDCALL` cost ~21,000 gas?

**sky.cactus** 04:44
(as a starting point for discussion, maybe lower once we get into the details)

**samwilsn** 04:44
Huh. So the same idea as commit_gas from AA?

**sky.cactus** 04:45
Currently, you can invalidate all transactions in the mempool from account A at a cost of 21,000 gas.

**samwilsn** 04:45
I'll think about that. It certainly sounds plausible...

**sky.cactus** 04:45
It seems like if we keep that invariant, then we at least aren't *increasing* the DoS risk (which I believe is the primary concern).

**samwilsn** 04:45
Yep

**samwilsn** 04:46
It does kinda hurt the case for batched transactions though

**sky.cactus** 04:46
If we agree on that, we can then discuss how much of the 21,000 gas is "DoS protection" and how much is stuff like "bytes in a block".

**sky.cactus** 04:46
You can still batch, you just don't get a gas savings.  I have never been a fan of transaction batching for gas savings though since you are still consuming just as much resources in a batch vs individually.

**sky.cactus** 04:47
With perhaps a minor exception due to calldata compression that a contract may be able to achieve.

**samwilsn** 04:47
My alternative thinking was to introduce a couple new transaction types anyway:

 - expiring transactions
 - account access lists

**samwilsn** 04:48
And then use the new stack element, or introduce an `AUTHORIZEDTAKE` opcode.

**sky.cactus** 04:48
We still have to validate a signature, warm two accounts, update two balance, etc. so 21,000 gas seems like an appropriate gas cost for `AUTHORIZEDCALL` anyway.

**samwilsn** 04:49
That's only true if you're sending value though. If you aren't, it should be much cheaper, no?

**sky.cactus** 04:49
You don't have to update balances, so maybe we can have the gas cost vary depending on whether value is set or not?

**samwilsn** 04:49
Yeah... hm...

**samwilsn** 04:50
I still almost prefer the `authorizedtake` approach, just because `authorizedcall` is then, well, just a call.

**sky.cactus** 04:50
Yes, but IMO `authorizedcall` should act as though it was called directly by the signer.

**sky.cactus** 04:50
Which means `value` is pulled from the signer.

**sky.cactus** 04:50
And `SENDER` is the signer.

**samwilsn** 04:51
`SENDER` is the signer, no?

**sky.cactus** 04:51
I think it will be weird if `msg.sender.balance` doesn't refer to the balance of the account that `msg.value` is from.

**sky.cactus** 04:52
It would introduce a gotcha that future contract authors would have to deal with.

**samwilsn** 04:52
What use case would require checking the sender's balance?

**samwilsn** 04:52
Seems like a weird pattern

**sky.cactus** 04:52
I'm sure some ponzi scheme uses it for something.  😛

**samwilsn** 04:53
"send 100% of your ether, and we'll send back 200% of what you have left!"

**samwilsn** 04:54
You get a lot more flexibility with `value` coming from the invoker though, no? Assuming that we later have `authorizedtake`.

**sky.cactus** 04:54
I think the opposite?

**sky.cactus** 04:54
The invoker already can send ETH to the sponsee and then execute an authorized call if you want.

**sky.cactus** 04:56
Which is why you need an *additional* opcode (`authorizedtake`) to fulfill the same set of possible behaviors.

**sky.cactus** 04:57
In the contract wallet case, the assets would all be held by the sponsee, not the invoker I would assume.

**samwilsn** 04:57
True

**sky.cactus** 04:57
(worth noting, AA is still desirable because it allows the contract to pay for gas)

**samwilsn** 04:58
Ah, that's a good point. An AA contract can't check an EOAs balance before `PAYGAS`

**samwilsn** 04:58
But a user could deposit ETH into the AA contract ahead of time.

**sky.cactus** 04:58
Would an AA contract be able to PAYGAS via authorizedcall?

**samwilsn** 04:59
It would check the signature and all that, then `PAYGAS`, then `AUTHORIZE` and `AUTHORIZECALL`.

**samwilsn** 05:00
Buuut the user could deposit funds in the AA contract, then the AA contract could send them after `PAYGAS`, so that would be safe.

**sky.cactus** 05:00
If I was combining AA and `AUTHORIZEDCALL` I would want to be able to PAYGAS with funds from the EOA directly.

**samwilsn** 05:00
Hm, how would that work?

**sky.cactus** 05:00
Otherwise we are back where we are now with contract wallets, where you have to "fund" the caller as a separate transaction essentially.

**samwilsn** 05:01
AA contracts would let you do transactions with Dai without a sponsor, at least.

**samwilsn** 05:01
(Or any ERC-20)

**sky.cactus** 05:01
How?

**sky.cactus** 05:01
(the short version, enough to remind me since I probably already know)

**samwilsn** 05:03
Welllll, either the token contract is the AA contract, or you have to deposit your ERC-20s into the AA contract.

There may have been a better scheme, but it's been awhile for me too ^^;;

**ansgar.eth** 10:18
Hm interesting, I think I like Micah‘s idea. Have `value` be paid from the EOA, but make it costly if not set to `0`.

**ansgar.eth** 14:23
btw, just looked at the `CALL` gas cost and a non-zero value transfer is already priced at `9000` today. So maybe increasing that cost to `21000` for `AUTHORIZEDCALL` would not be all that unreasonable...

**ansgar.eth** 14:33
The one thing it does break though is the invariant that miners can independently select txs to include in a block. Now these can invalidate each other (without any indication from the outside)

**ansgar.eth** 14:34
While I generally think that’s okay, it might just be pushing the amount of untested security assumptions for this EIP to a level that’s too much for London, given the short timeline here.

**ansgar.eth** 14:36
One alternative would be to just force value to be 0 for now and lift that with the next hard fork. Not sure we would need the alternative option to pass in value from the invoker though, given that EOAs with ETH can always just send a tx directly. So maybe just not having a way to pass in ETH for now might be okay...

**sky.cactus** 14:48
I like the idea of just saying that the `value` must be `0` for now.

**sky.cactus** 14:48
It gets us most of the features in London, and we can continue to discuss (with a wider audience) how `value` should be handled.

**sky.cactus** 14:48
Spitballing a bit: What about `AUTHORIZEDDELEGATECALL` instead?  😬

**lightclient** 15:07
i'm not a big fan of having a noop argument for something that *may* happen in the future

**sky.cactus** 15:51
The idea is that it would *definitely change* in Shanghai, this would just allow us to delay the "hard decision" of how to handle `value` until after London.

**lightclient** 16:22
Why would it “definitely change”?

**sky.cactus** 17:00
Perhaps definitely is a strong word.  My point is that one of the two uses will be chosen eventually, it isn't just "reserved space for unknown future thing".

**sky.cactus** 17:01
We can hit London with `value==0` as a requirement, then in Shanghai make use of it since that is likely to be the biggest point of contention and delay.

**sky.cactus** 17:01
No need to hold up the entire feature because there is uncertainty around one part of the feature that isn't strictly required.

**lightclient** 18:12
my point is that the `value==0` restriction may always exist and then it would be a `noop` argument for something that *may* happen in the future?

**sky.cactus** 18:22
I would agree with you if we had the ability to ever deprecate anything in the EVM.

**sky.cactus** 18:22
As it is, if we launch without the parameter then in Shanghai or later want to add `value` (which we almost certainly do), we would have to use a new opcode.

**lightclient** 18:23
that sounds great?

**lightclient** 18:23
`AUTHORIZETAKE`

**sky.cactus** 18:23
Opcodes are a limited resource.

**lightclient** 18:23
meh

**sky.cactus** 18:23
No, I mean like `AUTHORIZEDCALL2` or `AUTHORIZEDWITHVALUECALL`.

**lightclient** 18:24
if i thought there was a reasonable chance of taking sponsee value then maybe i'd be on board, but i don't see it happening in the near future

**sky.cactus** 18:24
Because of the invalidation issue?

**lightclient** 18:25
yep, that's a fundamental invariant

**sky.cactus** 18:25
Do you not think that setting an appropriately high gas cost is sufficient mitigation?

**lightclient** 18:25
it may mitigate ddos, but it's not clear what the future impacts are

**sky.cactus** 18:26
I would want a more compelling argument than "maybe something else will benefit from the invariant in the future".

**sky.cactus** 18:26
(though, doesn't have to be much more)

**lightclient** 18:27
you could possibly grief MEV bots by submitting txs that look like they will move a market, but invalidate it with another tx that transfers all eth out of the account

**lightclient** 18:28
i'm guessing there are more things of that format that we may care about more than MEV bots

**sky.cactus** 18:28
Wouldn't work against current MEV bots since they always run at the head of the block.

**lightclient** 18:29
only ones with miner relationships

**sky.cactus** 18:29
Or any that win the PGA.

**lightclient** 18:29
GPA?

**sky.cactus** 18:30
You can already invalidate all of an account's transactions via RBF, so there shouldn't be any particularly strong invariants around this.

**sky.cactus** 18:31
I would love to give you an extra 3-6 months to come up with some good example scenarios.  😉  I just don't want to delay all of the EIP while we think hard on the subject.

**lightclient** 18:31
i think this is exactly why we shouldn't worry about it at all 🙂

**sky.cactus** 18:32
And I don't want to launch with the weird "invoker pays" behavior (and possibly a need for `AUTHORIZEDTAKE`) just because we didn't have time to vet "sender pays" thoroughly.

**lightclient** 18:32
this is much more in line with `CALL` though

**samwilsn** 18:35
I just want to comment, Micah, you're an absolute machine for reviewing EIPs.

**samwilsn** 18:36
`2AUTHORIZED2CALL`

**sky.cactus** 18:37
1. Launch with sender pays in London.
2. Launch with invoker pays in London.
3. Launch with `reqeire(value==0)` in London.
1a. Realize there was a scenario we didn't fully consider and now we are stuck with more tech debt.
1b. Get lucky and realize sender pays is good.
2a. Realize sender pays is what we really wanted, and launch `AUTHORIZEDCALL2`.
2b. Get lucky and find an issue with sender pays after London, before Shanghai.
3a. Remove constraint is Shanghai with confidence in sender pays.
3b. Remove constraint in Shanghai glad we waited to think harder.

**samwilsn** 18:37
We're literally on a zoom call talking about this.

**samwilsn** 18:37
Wanna join?

**sky.cactus** 18:38
I'm supposed to be sleeping.

**lightclient** 18:38
sorry to upset you so late

**sky.cactus** 18:38
Construction starts on the floor above me in 7.5 hours.  😖

**sky.cactus** 18:39
Heh, I was already up too late before you got here.  😜

**samwilsn** 18:39
So I think the _safest_ option is to require `value == 0` for now.

**sky.cactus** 18:40
This came up in the last EIPIP call.  Turns out, being a machine is unsustainable.  😖

**sky.cactus** 18:40
At least, for now...

**samwilsn** 18:41
Go sleep 😠

**samwilsn** 19:35
What's New in EIP-3074
=================

These are the options for `value`:

1. Value from sponsee
2. Value from invoker
3. Undecided (require `value == 0`)
4. Have `valueFromInvoker` and `valueFromSponsee`.

We've settled on (2), and not without a lot of debate. Our thinking is that sending value from the invoker _has_ definite use cases, and is easy to implement, so we go with that for London. Adding an `AUTHORIZEDTAKE` opcode is harder, and can be added down the road.

---

We've agreed to ban self-sponsoring for London. It blocks what we believe to be an uncommon use-case, but also means we don't have to reason about an entire class of possible security issues in contracts.

If someone, down the road, makes the case for allowing self-sponsoring and does the work to prove it is safe, removing the restriction should be trivial.


### 2021-03-13

**sky.cactus** 03:32
*grumble* on both.  😢

**sky.cactus** 03:33
I have a usecase for you: approve/permit

**sky.cactus** 03:34
The pattern occurs in probably the majority of Ethereum transactions, and self sponsorships would make it so we no longer need either.

**sky.cactus** 03:34
Approve is a horrible UX of ERC20 that *everyone* would love to get rid of and self sponsoring would achieve this goal.

**sky.cactus** 03:35
So I see this as *the most common* use case, not an uncommon one.

**samwilsn** 06:16
Ooo, that's a good one.

**samwilsn** 06:20
So instead of approving, you call into uniswap V4 with a TLP?

**sky.cactus** 06:20
TLP?

**samwilsn** 06:20
The old name for the signed bundle

**samwilsn** 06:20
sorry 😛

**samwilsn** 06:21
"transaction-like package" - back when it had gas/value/etc

**sky.cactus** 06:22
https://eips.ethereum.org/EIPS/eip-2612

**samwilsn** 06:22
Yep

**samwilsn** 06:22
I've used it (or something similar) with dai

**sky.cactus** 06:22
This pattern could be replaced *globally* with `AUTHORIZEDCALL`, but only if origin == sponsee are allowed.

**sky.cactus** 06:23
On top of that, we could allow single-transaction approve + call pattern, but again only if origin == sponsee is allowed.

**samwilsn** 06:24
Who would act as the invoker though?

**samwilsn** 06:24
Have some standard contract that calls approve?

**sky.cactus** 06:24
Some smart contract.  Could be a globally shared one, or each dapp could build their own.

**sky.cactus** 06:24
That is a solvable problem though in either case.

**samwilsn** 06:24
For sure

**sky.cactus** 06:25
I *believe* that those two use cases improve the user flow for the majority of transactions on Ethereum today.

**sky.cactus** 06:25
Users would no longer need to pre-approve all, for example.  Which helps protect users.

**sky.cactus** 06:26
And transaction ordering and complications go away (e.g., stuck pending transactions).

**sky.cactus** 06:26
There is just sooo much good that comes of allowing origin == sponsee IMO that I am very reticent to disallow it.

**sky.cactus** 06:26
The one saving grace to your argument though is that we can always loosen constraints later pretty easily.

**sky.cactus** 06:27
Which is basically the same argument I was making for `require(value == 0)`.  We can launch with that to "buy us time" to figure out the best path forward so we don't have to feel like we are rushing to make a decision.

**sky.cactus** 06:27
> sending value from the invoker has definite use cases
Can you share or do you have these use cases written up?

**samwilsn** 06:31
Only holding wrapped eth (or other ERC-20) and swapping it for the sponsee is the first that came to mind.

**samwilsn** 06:31
You can definitely do it by sending it to the sponsee and then taking from their account.

**samwilsn** 06:31
<@!543900561460822016> had another one IIRC

**sky.cactus** 07:27
I think in the case of WETH, it actually is *harder* to do it with invoker pays.

**samwilsn** 07:28
Really? `AUTHCALL` to transfer to the invoker, unwrap, `AUTHCALL` with value?

**samwilsn** 07:29
I guess you can just straight up unwrap in a single authcall.

**sky.cactus** 07:29
```
// invoker pays
authorize(signature)
weth.transfer{type: authorizedcall}(this, amount)
weth.withdraw(amount)
target.method{type: authorizedcall, value: amount}()

// sponsee pays
authorize(signature)
weth.withdraw{type: authorizedcall}(amount)
target.method{type: authorizedcall, value: amount}()
```


### 2021-03-15

**sky.cactus** 06:54
In the abstract, probably would be good to specify that it is a `secp256k1` signature rather than the much more vague `ECDSA` signature. <@689161464829050960>

**sky.cactus** 06:55
It may be worth adding to the `Motivation` section the use case of "approve and call" and replacing the "permit" design common in many newer tokens with a generalized layer 1 solution.


### 2021-03-18

**lightclient** 16:11
just forwarding these msgs i posted in acd for <@456226577798135808>:

> how do you expect the data for the sponsored txs to be authenticated? if they sign the outer tx, i the data will be inside somewhere i'm just not sure how it should be authenticated
> basically, how is malleability avoided where the sponsor can make a different call than the user anticipated

**lightclient** 16:15
for example, let's say there is user U and sponsor S. U tells S they want to buy a mooncat and gives them the data. S crafts a transaction to make this work (i expect they would have a tx that sends a call to a contract that uses `call2` ). S sends it back to U and asks them to sign the tx. Now S signs the tx. Now this is a valid tx to send to the network. The question is, how is the user protected from malleability? We'll assume contract can't selfdestruct or be upgraded. I guess that we can trust if the user signed the outer tx, they're okay with the result?

**lightclient** 16:17
that seems like it protects the user okay

**lightclient** 16:18
the contract with `call2` we can say is the "invoker" contract - it can implement some things based on the calldata like a nonce check. this could allow the sponsee to send a tx to get out a bad sponsor relationship (e.g. they signed a tx for a sponsor, but the sponsor is holding on to it and there should be a way to invalidate the tx)

**lightclient** 16:23
one issue with this tx is that it doesn't easily allow sponsored txs from other users - with 3074 the user can immediately sign a message and the relayer can include it as soon as it can and the user can go offline 

in this case, the sponsee needs to stay online until the sponsor has built a "full" sponsored tx. in practice this may be like:
at 12:00:01 i request a sponsor to send my tx
at 12:00:02 they say they will
at 12:00:45 they "ok, bundle ready i've got 10 other txs from 10 other accounts here, i need everyone to sign"
at 12:00:46 I sign
at 12:01:25 everyone has signed (there was latency) and the tx is submitted

therefore i had to be online for that whole minute and half ready to sign a batch (it's possible i would've needed to sign another batch if one user in the old batch stopped responding)

**lightclient** 16:23
the nice property of this scheme is that due to the sponsor's nonce being incremented, the signatures from the users *cannot* be replayed even if the invoker is bad

**lightclient** 16:25
other than that, i don't see how this protects users anymore -- if they can be convinced to sign something bad, they're entire account can be stolen (if batching via call2 is allowed) or their most valuable asset can be stolen if not

**lightclient** 16:28
it also doesn't solve any annoyances with 3074:
* you can't "self-sponsor"
* you can't transfer value from the account (this would make mempools much more complex)
* there isn't a protocol commitment to what is going to be done by the EOA - it's possible the invoker could be malicious and it could do arbitrary things with the user's account

**Deleted User** 16:31
So by malleability you mean that one can add and remove signatures at will, without invalidating the transaction?

**Deleted User** 16:33
One solution I see (which also has some added benefits) is to include signer addresses into the signed payload. The extra benefits is that you don't have to always keep recover the signer addresses from signatures if you have already done so (we do it in turbo-geth, for example, and store signers in a separate table)

**lightclient** 16:34
malleability i mean, user 1 wanted to mint a cryptokitty, but there is nothing in the protocol that forces the sponsor to make that action happen in the tx

**lightclient** 16:34
or maybe they can change the amount of gas that the call sends (so it fails) and grief the user out of their funds

**lightclient** 16:35
the user can run the tx locally and see that it does do what they want, but maybe the invoker contract is upgraded or selfdestruct and then it does something different

**Deleted User** 16:36
Ok, I think I am starting to understand. I think then the `CALL2` opcode is not required, and no need for the invoker contract

**lightclient** 16:36
so the tx would start out immediately calling as the user with sponsor paying the gas?

**Deleted User** 16:36
yes

**lightclient** 16:37
so in this case, we'd imagine this as the transaction just has a "gas_payer" signature appended on

**Deleted User** 16:37
and if you specify the same signer for number 1 and 2, you get our usual transactions

**Deleted User** 16:38
later, we can add opcodes to inspect all the signers from the contract

**lightclient** 16:38
one unfortunate outcome of this is that a user could get a sponsor to sign a msg and never send it onchain

**lightclient** 16:38
eh i guess the sponsor signed it so they could just relay it

**Deleted User** 16:39
sponsor can require the user to sign first

**lightclient** 16:39
yep

**Deleted User** 16:39
so that they cannot be DOSed by the user

**Deleted User** 16:40
because sponsor's nonces do get incremented, but other signers' nonces - do not

**lightclient** 16:40
this will definitely work and was the original vision for 2711 (a few extra things were added, but this is still the core)

**Deleted User** 16:40
and what happened to 2711?

**lightclient** 16:40
<@!301186049323958275>

**Deleted User** 16:40
was it too complicated?

**sky.cactus** 16:41
Not too complicated per say, but each of the features it proposed ran into problems or there were better solutions found.

**sky.cactus** 16:42
ValidUntil, for example, has potential to open up a spam vector.  You can create transactions that you are pretty confident won't ever get mined, and also won't jam up your account (won't consume a nonce).

**sky.cactus** 16:42
e.g., valid until next block, but with gas price too low to reasonably mine next block.

**sky.cactus** 16:42
In theory that could be solved with more complex propagation logic, but that was unexpected work when I originally put together the EIP.

**lightclient** 16:43
2711 is much less flexible than 3074, but it does have the nice property that it binds via consensus rules to actions

**lightclient** 16:43
where 3074 is up to interpretation by the invoker

**sky.cactus** 16:45
2711 was where we started, and after a *lot* of discussion on various strategies we kind of ended up with 3074.

**lightclient** 16:45
i think 3074 is a much better approach because it is *very* extensible and imo better represents the original ethereum vision of programmable consensus rules

**sky.cactus** 16:45
There are 2 or 3 other proposals we have passed over along the way.

**sky.cactus** 16:46
I don't remember specifically what it was about transaction sponsorship that caused pushback.  🤔

**Deleted User** 16:46
No problem

**lightclient** 16:47
originally, the issue was that if gas became unobservable in the evm it wouldn't be possible to know how much an inner call used to pay the sponsor

**sky.cactus** 16:47
I think it was the age old problem of core devs not wanting `value` changes for an account when anyone *other* than the transaction signer does something.

**sky.cactus** 16:47
Ah, right.  Gas observability was another issue.

**lightclient** 16:47
(at least how i remember)

**sky.cactus** 16:47
Though, I think most of these solutions break one or both of those things.

**sky.cactus** 16:47
It is just the nature of sponsorship.

**sky.cactus** 16:48
And I think that we *should* be willing to break those invariants here because the gains are so nice.

**Deleted User** 16:49
the reason I was going to suggest the multi-sig-based sponsored transactions is to stay constructive in my criticism of EIP-3074, but I do not have capacity of doing EIP on my own

**Deleted User** 16:49
so I do not have specific agenda

**sky.cactus** 16:49
I think your concern about 3074 is understood and valid, I just don't think it is strong enough given the benefits.

**Deleted User** 16:50
This is up to the opinions 🙂

**sky.cactus** 16:50
It *does* create a new way for users to shoot themselves in the foot if wallets allow for it, but I think the benefits it provides are good enough especially since wallet providers *can* protect users from the foot gun.

**sky.cactus** 16:50
I don't think the EVM is the right place to be protecting users from foot guns, I think that is up to other layers.

**sky.cactus** 16:51
The EVM is the place to provide powerful tools, and then it is up to Solidity + Wallets to make those tools safely useable.

**Deleted User** 16:51
it does however create a very lucrative scheme of rouge wallet provider who can harvest user's signatures for a while and then "upgrade" their contract

**sky.cactus** 16:51
By default, no user will reasonably have access to auth transactions, so we don't have to worry about some wallet "accidentally" screwing their users.

**sky.cactus** 16:51
Do you mean rogue contracts?

**lightclient** 16:51
can't rouge wallet providers already have immediate access to the users private key?

**Deleted User** 16:52
Sorry, I meant rouge invoker

**Deleted User** 16:52
i.e. sponsor

**sky.cactus** 16:52
I think it is up to wallets to protect users from that.  The easiest solution would be for wallets to whitelist invokers.

**lightclient** 16:53
ah gotcha - yeah agreed, wallets should ship with trusted invokers sort of like computers ship with trusted certificate authorities

**Deleted User** 16:53
I mean someone comes with with an invoker, runs an advertising campagn offering 0% fees for 6 months, and some rumours of Uniswap-like airdrop for all users

**sky.cactus** 16:53
Wouldn't matter if no wallet adds support for them.

**lightclient** 16:53
the wallets should simply not allow users to sign a message to an untrusted invoker

**lightclient** 16:53
an invoker is like a wallet extension

**Deleted User** 16:54
and then, when they harvested enough signatures, they can upgrade the invoker and steal all their customer's tokens

**sky.cactus** 16:54
Your wallet allowing you to sign such a thing would be akin to your wallet handing out your private keys to a sketchy third party.  🙂

**Deleted User** 16:55
No, because I use metamask without giving it my private keys, for example

**sky.cactus** 16:55
Via hardware wallet you mean?

**Deleted User** 16:55
so if someone creates an alternative to metamask, but with sponsored txs

**Deleted User** 16:55
yes, with the hardware wallet

**lightclient** 16:55
hardware wallets should also not allow untrusted invokers

**Deleted User** 16:56
you are assuming that there cannot be new wallets

**sky.cactus** 16:56
The hardware wallet is the thing that would need to support signing a particular invoker.  MetaMask cannot do it without ledger adding support.

**Deleted User** 16:56
Now you are turning this around - now hardware providers have to hard-code invokers, ok

**lightclient** 16:57
i think this has been expected for a while

**sky.cactus** 16:57
Not turning it around, improving clarity on the constraints.  🙂

**Deleted User** 16:57
I am not going to argue anymore, need to do something else 🙂

**sky.cactus** 16:57
Basically, whatever has your private keys is the thing that needs to be updated to support signing a new transaction type.  When a wallet (hardware or software) adds support for the 3074 type, they would (if they are an honest wallet) create protections for the user to limit what invokers they can sign over (or some other novel protection scheme).

**sky.cactus** 16:58
If the wallet with your keys (hardware or software) doesn't add 3074 support, then it will be unable to sign 3074 transactions and the user is protected by default.

**sky.cactus** 16:59
If the wallet with your keys (hardware or software) adds 3074 support in an insecure way, then you will be enabled to shoot yourself in the foot with that wallet.

**lightclient** 16:59
imo thinking of 3074 as a wallet extension is good way to understand how seriously wallets should take signing a tx for certain invoker - a wallet wouldn't allow rouge software to touch your private key

**sky.cactus** 16:59
So the threat model here is something like "wallet implements 3074 insecurely, then user naively signs over a malicious invoker".

**lightclient** 17:00
this is the same as "wallet doesn't show tx parameters on lcd display properly, then user naively signs over malicious tx"

**sky.cactus** 17:00
A bit worse than that, because this allows the bad actor to steal *everything*, not just one asset.

**Deleted User** 17:00
it is like adding a function into the API, with comment "don't call this function unless from the code that looks like this" 🙂

**sky.cactus** 17:01
Slight modification: "Don't call this function unless you have reviewed and understand the security considerations around it."

**Deleted User** 17:01
vs not adding such functions in the first place

**sky.cactus** 17:01
If the function added nothing useful I would 100% agree with you.

**sky.cactus** 17:01
However, in this case it adds a whole bunch of useful features in one small change.

**sky.cactus** 17:02
Sponsorship, batching, and conditional execution.

**Deleted User** 17:03
I am not arguing against the benefits, I do not like the security compromise. If I find some time to write an alternative EIP, I will

**sky.cactus** 17:04
I am open to seeing alternatives.  Just be aware that this is like the 5th attempt to solve one or more of these particular problems.  🙂  You aren't going into a greenfield space where no one has tried anything else.

**sky.cactus** 17:04
That isn't to say a better solution doesn't exist, but it isn't that it hasn't been found due to lack of effort.

**Deleted User** 17:04
I don't care. As I said, I do not have an agenda

**sky.cactus** 17:04
<@425279588009246720> has a hackmd somewhere that discusses a number of different options, maybe a good place to start.

**sky.cactus** 17:05
https://notes.ethereum.org/@axic/Hyrc1i7ED

**lightclient** 17:06
imo, the alternative class of solutions that is most promising is a sort of `masqueradecall` that calls as address (not an eoa) generated via a `create2` address scheme

**lightclient** 17:06
that mechanism doesn't support eoas though, which is big downside


### 2021-03-19

**sky.cactus** 03:52
Is there anything I can do to convince us to have `require(value == 0)` for initial launch and defer decision on its provenance to a future hard fork?

**sky.cactus** 03:53
The arguments against value from sponsee feel like FUD to me, and I feel like we should have a good reason for choosing value from sponsor besides uncertainty and fear.

**sky.cactus** 03:54
`require(value == 0)` as a solution is essentially the "lets take time to resolve or validate our fears before making a decision that we cannot undo".

**sky.cactus** 03:54
You can all thank <@415548822983278593> for reminding me with their recent PR to rationale.  😛

**sky.cactus** 03:55
I'm not really convinced by either of the newly introduced rationale items.  They both come off like FUD to me.

**sky.cactus** 03:55
For example, I don't think the behavior described for transaction selection is how any miners *actually* function today (and it seems like a kind of silly pattern to follow for a miner).

**sky.cactus** 03:57
I'm also pretty sure we are going to have to break the other mentioned invariant at some point because it has constrained us on a number of different fronts and I'm not sure it is *actually* providing significant value.  I think the real constraint is that we need to ensure that invalidating an account's pending transactions costs sufficient gas to protect against DoS, not that only a top level transaction can invalidate an account's transactions.

**lightclient** 04:22
it's not just how miners function though, you can get an amplification effect across the network with non-mining nodes gossiping txs that are invalid - they just don't know it because they aren't fully executing the tx

**lightclient** 04:23
i don't really see a reason to require value to be set to 0 to start - taking value from the invoker will *always* be cheaper than getting it out of the EOA and is therefore functionality we would want to support

**lightclient** 04:31
if you can deduct value from the sponsee, you can invalidate an arbitrary number of pending txs (e.g. make 100 `AUTHCALL`s to empty sponsee accounts that also had pending txs) and now you wasted compute and bandwidth on those) - it *seems* like if we make these transfers very expensive (25-30k gas) then it wouldn't be an ddos vector, but again, it would be nice to be able to also send the funds to an invoker 1 time and access them for cheap later

**sky.cactus** 04:32
You can already do this by sending the following set of transactions:
nonce 1: send all ETH away
nonce 2: do something
nonce 3: do something
nonce 4: do something

**sky.cactus** 04:33
The rationale section should (IMO) include the reasoning why we should take value from the invoker.  Right now it just says why we *don't* take value from the sponsee (and the reasons are very weak and FUD like IMO).

**lightclient** 04:34
yes but this can be validated by non-mining nodes statically

**sky.cactus** 04:34
It cannot.  The first transaction may result in the account *receiving* ETH by the end.

**sky.cactus** 04:35
We **could** disallow that on the network, but that isn't currently an invariant we have.

**lightclient** 04:35
this is inverse of what we're talking about though, it wouldn't lead to an amplification of invalid txs across the network because the later nonces would be valid?

**sky.cactus** 04:36
I'm saying you cannot statically validate that the first transaction results in the account not having gas money for the following transactions.

**sky.cactus** 04:36
The only way to validate that is to run the transactions.

**lightclient** 04:36
i'm saying that i can make N txs and have 1000s of nodes propogating them, knowing full well in the next block i'll have a 3074 tx invalidate them all

**lightclient** 04:36
you can't do that today

**sky.cactus** 04:36
Sure you can.

**sky.cactus** 04:36
https://discord.com/channels/595666850260713488/779922457631916064/822326629254037514

**sky.cactus** 04:36
Repeat 1000 times.  🙂

**lightclient** 04:37
nodes would drop nonce 2 because it would see the account can no longer pay, therefore would not amplify the txs

**sky.cactus** 04:37
I don't believe that is true at the moment.

**sky.cactus** 04:38
I don't think nodes currently statically account for value sends when determining account balance for future nonces.

**lightclient** 04:39
i believe they don't currently because it hasn't been attacked

**sky.cactus** 04:39
👍 My point is that we wouldn't be *introducing* a DoS vector with sponsee value in 3074.

**lightclient** 04:39
but we *can* prevent these attacks, even if they aren't being taken advantage of today

**lightclient** 04:40
with 3074 we would not have the ability to prevent this

**sky.cactus** 04:41
I will concede that we are "closing a door".  I think it is an acceptable door to be closed and would like to have more time to debate this since I *feel* like the current debate is being shut down hurriedly in order to try to get 3074 into London, rather than because the arguments against sponsee pays are strong.  Which is why I want `require(value==0)` so we have more time to properly debate this.

**lightclient** 04:41
do you think that sending value from the invoker is just not valuable?

**sky.cactus** 04:41
I haven't seen any meaningful utility from it.

**lightclient** 04:41
it's going to be much cheaper than deducting from an EOA

**sky.cactus** 04:42
Why?

**sky.cactus** 04:42
Because of the DoS protection we would need?

**lightclient** 04:42
because you need to charge at least 25k gas for the potential txs you'll invalidate

**sky.cactus** 04:42
Why 25k instead of <21k?

**sky.cactus** 04:42
Presumably some portion of that 21k is "signature validation" and "state loading" which we are already doing so can be discounted.

**lightclient** 04:43
i don't recall how the numbers were calculated, i'll see if i can find the document

**lightclient** 04:44
this was research done to determine the feasibility of different AA schemes

**sky.cactus** 04:44
That is, the 21k for transactions is an aggregation of several "costs" to the network including state access, state mutation, pending transaction cancellation, signature validation, etc.  We already are accounting for a few of those costs when the `AUTH` call happens (signature validation and state access I think), so we only need to cover state mutation and pending transaction cancellation costs additionally.

**sky.cactus** 04:44
Oh, the 21k *also* accounts for block body size increase (state growth) which is already accounted for in this case (by way of transaction calldata).

**lightclient** 04:45
regardless of the exact number, i think we can agree that deducting from sponsee is several thousand gas more expensive (at minimum)

**sky.cactus** 04:45
Yes, but I cannot imagine a useful situation where you *wouldn't* want to have the sponsee pay.

**sky.cactus** 04:46
We won't *actually* gain anything if every sponsee just has to do two transactions: 1 to transfer ETH to the invoker and then 2 to use that ETH in a call.

**sky.cactus** 04:46
Especially since that will likely result in even more gas costs due to needing to track sponsee balances across transactions in the invoker.

**lightclient** 04:46
i) we aren't even sure if it's *possible* to have the sponsee pay ii) if it is possible, it is with almost *certainty* going to cost much more

**lightclient** 04:47
this would be done once and be used for many use cases?

**sky.cactus** 04:47
For (i) I'm willing to debate that more.  I'm not convinced but am open to being convinced, which is why I want `require(value == 0)` so you all have time to convince me.  😄

**sky.cactus** 04:47
For (ii), I'm not convinced of this in the real world.  I *suspect* that when it comes to real world use cases we won't actually save anything because ultimately the sponsee is the one that wants to send ETH, so they need to send ETH *somehow*.

**sky.cactus** 04:49
Perhaps it would help if someone wrote down the actual *use cases* for invoker pays (meaning where the invoker is actually the source of funding, not just that the ETH was routed through the invoker but is sourced from the sponsee in a round about way).

**lightclient** 04:49
this is really a hack and says 3074 isn't ready imo

**lightclient** 04:49
i think as-is, 3074 is very ready and will provide a lot of utility -- i think we can add future support via an opcode if we can make it work

**sky.cactus** 04:49
I don't think so.  I think it is saying that there is significant value to be had from 3074 transactions without being able to send ETH in them, and we can defer that decision to a later time and gain the rest of the value of 3074 sooner rather than later.

**lightclient** 04:50
i think we'll have to disagree on this

**sky.cactus** 04:50
You think there isn't value in 3074 if you can't attach ETH?

**sky.cactus** 04:50
Approve & Call alone is a *massive* usability improvement by itself IMO.

**lightclient** 04:50
there is definitely value, but it is a hack because we're trying to rush something

**sky.cactus** 04:50
Someone can create, audit, deploy an invoker *just* for that and MM can reference it and approvals can go away entirely.

**lightclient** 04:51
"we weren't sure if we could do this, so we just turned it off until we could figure it out"

**sky.cactus** 04:51
I think we are trying to build an MVP that doesn't constrain future choices.  We shouldn't try to solve every problem at once if we can defer *some* decisions until later while still gaining significant value today.

**sky.cactus** 04:51
I think this is an amazingly great strategy and wish *more* changes followed it!

**lightclient** 04:51
we aren't at all constraining future choices

**sky.cactus** 04:52
We are, we are constraining our ability to do sponsee pays.

**lightclient** 04:52
we can add `AUTHCALL2` that sends value from the sponsee

**sky.cactus** 04:52
Which adds technical debt from opcode bloat (we have relatively few opcodes available).

**lightclient** 04:52
this is trivial to add

**lightclient** 04:53
there are great approaches to increase the opcode space

**sky.cactus** 04:53
Which would be nice if we didn't need.  😄

**lightclient** 04:53
i mean we'll need it eventually

**sky.cactus** 04:53
I'm not convinced of that.

**sky.cactus** 04:54
If we do EVM versioning and we can drop some opcodes, then we may never need to expand.

**sky.cactus** 04:54
However, if we run out of opcodes *before* EVM versioning lands then we'll have to expand the opcode range.

**sky.cactus** 04:54
If we can delay running out of opcodes until *after* EVM versioning, then we may never need to expand the opcode range.

**lightclient** 04:56
this is getting off topic - i'm as certain as i can be that deducting the balance from the `sponsee` will *never* be cheaper than from the `invoker` and i believe that is good enough reason to give developers the ability support use cases where those gas savings matter

**sky.cactus** 04:56
I suggest you write up some reasons why deducting from the invoker is *useful*.

**sky.cactus** 04:56
That would certainly help I think.

**lightclient** 04:57
it's useful because it is the cheapest way to transfer ether via a sponsored call

**sky.cactus** 04:57
Every use case I can think of is just a more expensive/complex/indirect mechanism for deducting from sponsee.

**lightclient** 04:57
there is no other use case

**sky.cactus** 04:57
This only is true if the funds aren't being *sourced* from the sponsee.

**sky.cactus** 04:58
If you just require the sponsee to do two transactions (one to fund the invoker, then second to have the invoker send those funds) you aren't actually saving anything, you are just shuffling gas costs around.

**sky.cactus** 04:58
Or if you introduce an `AUTHORIZEDTAKE` later, you again are just moving gas costs around and not actually saving anything.

**sky.cactus** 04:58
We need a use case where the invoker *actually* pays.

**lightclient** 04:59
at worst case it's as expensive as shuffling around, at best it's amortized over many txs

**lightclient** 04:59
if the invoker was going to pay, it could always first send ether to the sponsee and then make the `AUTHCALL`

**sky.cactus** 04:59
(for context re: above, the JVM has less than 255 opcodes)

**lightclient** 05:00
i don't disagree that it would be better if the sponsee can just pay, i'm just saying that from our experience with AA this is a big can of worms

**sky.cactus** 05:00
Yeah, I think we agree that invoker pays is possible (ignoring operational costs) in all cases.

**sky.cactus** 05:01
It is a can of worms that in my experience is *mostly* FUD.  I don't like making decisions by FUD.

**lightclient** 05:01
i don't understand what you mean by FUD

**sky.cactus** 05:01
Fear, Uncertainty, and Doubt.

**lightclient** 05:01
we spent roughly 6 months working on AA, so we have more than FUD of breaking this tx pool invariant

**lightclient** 05:02
i'm not sure what can convince you this is a problem? you agree that 3074 makes an attack that we can stop today impossible to stop?

**sky.cactus** 05:02
Perhaps <@689161464829050960> has a document that explains why the transaction pool invariants cannot be broken?

**lightclient** 05:02
or <@!415548822983278593>

**sky.cactus** 05:03
It is possible I'm missing some context or some arguments as to why we cannot break this invariant, but every time I have debated people about it I have heard *basically* the same things you are saying, which IMO aren't particularly strong arguments.

**sky.cactus** 05:04
* We may one day need to close this attack vector that has been open for 6 years and no one has ever really cared about.
* Gas costs would have to be higher.

**lightclient** 05:04
i don't understand what isn't strong about "this will make a ddos vector impossible to stop"?

**lightclient** 05:04
maybe there is less value in exploiting something that can be pretty easily patched?

**sky.cactus** 05:04
Why haven't we bothered to close it in the last 6 years it has been open?

**sky.cactus** 05:05
Also, I think that we have run into the "invaliding transactions in the pool" invariant repeatedly over the last couple years and it is clearly an invariant that is causing us a huge amount of pain.  The arguments for keeping such an invariant need to be incredibly strong IMO.

**sky.cactus** 05:06
FWIW, I *do* think that arguing that avenue is the best way to go to convince me.  The "costs are higher" I think is simply incorrect and instead you are just moving costs around.

**lightclient** 05:07
the cost is higher though

**lightclient** 05:07
the only time it isn't if it is a 1 for 1 transfer

**lightclient** 05:07
most people will hold their ether balance in the invoker

**sky.cactus** 05:07
Only if the source of funds is the invoker, which I don't think is ever going to be the case.

**lightclient** 05:07
the invoker is like a smart contract wallet, it stores their nonce

**sky.cactus** 05:07
Ah, this may be where we disagree.

**lightclient** 05:07
no issues with storing ether there

**sky.cactus** 05:08
One of the big arguments for why we need full AA is because it sucks having to store your ETH in two different accounts, one to pay for gas and one to actually spend.

**lightclient** 05:08
i don't disagree, but i don't think we're going to have full AA for a long time

**sky.cactus** 05:08
I currently use a contract wallet and can agree that this is really annoying.

**sky.cactus** 05:09
My point is that I don't think people will actually follow this pattern.

**sky.cactus** 05:09
They *could have* for all this time yet they don't because it is a UX PITA.

**lightclient** 05:09
with 3074, at least if you have ether in your account you can afford to send it to the invoker to use - in fact if we could get rid of the self sponsoring issues we could send it to the invoker during a routine call!

**sky.cactus** 05:09
I think the way invokers will *actually* be used is for call batching like approve & call.

**lightclient** 05:10
i think getting rid of self sponsoring is *far* more likely than deducting value directing from the user

**sky.cactus** 05:10
That means you cannot send ETH via invoker if your transaction is sponsored though.  That being said, sponsored transactions are notably less useful if you have ETH.

**lightclient** 05:10
why not?

**sky.cactus** 05:11
Because you don't have an initiating transaction to send the ETH to the invoker so the invoker can then send that ETH along on your behalf.

**lightclient** 05:11
if you call the invoker yourself with value, it just passes it on?

**sky.cactus** 05:11
Which isn't a sponsored transaction.  🙂

**lightclient** 05:12
yes but it could be batched or expiring

**lightclient** 05:12
you don't need sponsored tx if you can pay

**sky.cactus** 05:12
Sponsored Transaction: Someone else pays for gas, you cannot pass along ETH.
Self Sponsored Transaction: You pay for gas, you can pass along ETH.

**lightclient** 05:12
sure

**sky.cactus** 05:13
I agree that the use cases for sponsorship when the sponsee has ETH are relatively few.

**lightclient** 05:13
but if you have the eth, it shouldn't matter to you - in fact, there could be complex scheme which sends the eth to a sponsor and you are deducted dai

**lightclient** 05:13
IMO if we can convince people to accept one of the potential mechanisms to allow self sponsoring then we're 98% of the ideal solution

**lightclient** 05:14
it's slightly less nice in the flow that you might have to originate a tx yourself sometime, but wallets + sponsors should fully abstract that

**lightclient** 05:14
it's *almost* the same as deducting value from the sponsee

**sky.cactus** 05:16
One use case:
I have a bunch of USDC and I want to call a contract that requires ETH.  I use a sponsor + invoker to batch a sequence of calls that will swap my USDC for ETH and then send that ETH along.

To do that with invoker pays, I would have to use a specialized invoker that knows how to swap USDC for ETH and then have them transfer my USDC to the invoker, swap it for ETH, then pass the ETH along to the target contract.

To do that with sponsee pays, I would just batch a swap of USDC to ETH and then the target contract call.

**sky.cactus** 05:16
The latter uses a *very* generic sequencing invoker that is likely to be supported by most wallets.  The former needs a highly specialized invoker, which is opinionated about what exchange it uses.

**sky.cactus** 05:17
🤔 some exchanges allow swap-and-send, which would mitigate this, but I don't think all exchanges support that functionality (that functionality is a huge opportunity for scammers in Uniswap v2 and I wouldn't be surprised if they removed it in Uniswap v3).

**lightclient** 05:18
okay, self-sponsoring would only work for deducting value at the beginning of a tx

**lightclient** 05:18
not much help during

**lightclient** 05:19
but these *can* be solved at the application level

**sky.cactus** 05:20
You mean by using specialized invokers?

**lightclient** 05:21
i think there are quite a few ways to solve 
* specialized invokers
* standard for receiving eth for a certain account in an invoker
* specialized sponsor that understands the invoker
* probably others

**lightclient** 05:21
but sure, ideally it would just increment the user's account balance

**lightclient** 05:23
okay i need to get offline, but to recap - i'd like to allow invokers to send value. it's not as ideal as the sponsee, but it can be made pretty good. if we don't allow it, we completely disallow a whole class of use cases. it would be great if we could self-sponsor, i think the approaches we laid out in the EIP are very viable, we just need people to agree to it and that would help alleviate the need for sponsee deductions

**lightclient** 05:24
worst case, we can figure out how to do sponsee deduction and we'll add another opcode (if opcodes are really that scarce, we can just do a precompile)

**sky.cactus** 05:24
The two things I would like to see (and be convinced by) before I back down on `require(value == 0)`:
1. Clearly drafted arguments for the specific attack vectors we are trying to protect against by disallowing account balance changes outside of top level transactions.  I would like to not debate against straw men, and I feel like there is enough nuance that we need something more permanent than repeated Discord debates.
2. Reasons why invoker-pays is useful **other** than as a hack around the fact that we don't support sponsee-pays.

**sky.cactus** 05:25
(for (2), it may be that is really the *only* reason it is useful, in which case really (1) is the only point of debate)

**sky.cactus** 17:56
https://eips.ethereum.org/EIPS/eip-191


### 2021-03-21

**sky.cactus** 11:18
For signature first-bytes?  https://github.com/ethereum-lists

**jochembrouwer** 19:44
Should there be an addition to EIP2718 which says we don't want any Tx type of type 0x19 ? https://eips.ethereum.org/EIPS/eip-191


### 2021-03-22

**sky.cactus** 00:27
There needs to be a list of signature first bytes.  In that list would include 0x19, 1,2,3, some RLP starters, etc.

**sky.cactus** 00:28
We just don't know where to put such a list, as Ethereum community doesn't have a good place for mutable lists.

**jochembrouwer** 00:36
Right, in that case the EIPs which would propose any signature which could conflict would need a thorough security analysis.

**sky.cactus** 00:38
There should be no double usage of leading bytes between EIPs.  The whole point is to avoid having to do that security analysis.

**jochembrouwer** 00:41
Right, well as far as I know the 0x19 message scheme is very widely spread and the standard to sign messages (I don't know why EIP 191 is still in draft) - if that is the case, then 0x19-prefixed transactions should be rejected for this reason.

**sky.cactus** 00:44
I agree that 0x19 should be on the list.

**sky.cactus** 00:44
The only open question is where the list lives.  I don't disagree with you that 0x19 should be on it.  😄

**jochembrouwer** 00:50
Great 🙂 I don't know what the right approach here is, I think step 1 is to figure out why EIP 191 is still in draft 🤔  - this is a generally accepted as "the" signing scheme for arbitrary messages such as logins...

**sky.cactus** 01:00
It is very bad for people to implement draft EIPs in production environments.  There is a reason EIPs go through phases, and it is partly to ensure they get proper feedback and people looking at them.

**sky.cactus** 01:01
When people go and implement a production app based on a draft EIP there are two possible options:
1. The EIP cannot be changed because people already implement it.
2. The EIP does change and now you have a bunch of non-standard apps out there claiming to be compliant when they aren't.

**sky.cactus** 01:01
Both are bad situations for standardization, so people should not be building production software around draft EIPs.

**sky.cactus** 01:02
ERC20 has this exact problem.  It didn't get proper review before everyone can off and implemented it which has resulted in years of pain for the community.


### 2021-03-23

**timbeiko** 16:49
<@!135612611923279872> does MetaMask plan to support EIP-2930 access lists with Berlin? Curious what it would take for them to be the default (or "smart default", i.e. only use it if it lowers gas costs) in the wallet.

**danfinlay** 17:12
Not currently planned. My impression is the expected savings are very small, and we're already working to deliver things that we expect will provide more significant savings.

**timbeiko** 17:28
Got it. I think for things like swaps the savings could actually be significant because of the number of state accesses, but definitely haven't run the numbers myself 😅

**danfinlay** 18:43
We'll run the numbers 🙂

**timbeiko** 18:46
TY!

**danfinlay** 18:51
Do you know if there's a way to detect which type of transactions a node supports? (Related to https://ethereum-magicians.org/t/rfc-signer-feature-detection-over-json-rpc/5773 )

**timbeiko** 18:52
I'm not aware of it, no. Maybe <@!574864862338088960> or <@!213672586264051717> would know how Besu handles 1559 vs. legacy vs. 2930

**timbeiko** 18:52
This is maybe a dumb approach, but couldn't we just add a JSON RPC call that returns the list of supported transaction types 🤔 ?

**danfinlay** 18:54
I don't think that's dumb, I think it's a totally credible solution to this immediate problem, an approach just needs to be chosen and standardized, basically asap if we want signers that can hop between evm chains and support all these features.

**timbeiko** 18:55
I guess the problem I could see with that is you only get the info once, and need to assume the node behind didn't change?

**timbeiko** 18:55
But that's perhaps something the wallet can detect?

**danfinlay** 19:00
It's not the worst thing. Worst case the node adds features during a session. As long as the wallet checks on boot what features are supported, it should support adding new chain features "within a day" or so, which I think would be fine.

**danfinlay** 19:00
Could poll if it really cared.

**danfinlay** 19:01
One debate on that thread is whether the features should be identified by EIP number or feature name, just little things like that have to just get chosen and executed.

**timbeiko** 19:43
I'm pretty sure i'd be much simpler at the EIP level for clients. I understand this may not work well for "non-Ethereum" EVM chains but frankly it's not a use case I think we should overly optimize for

**timbeiko** 19:43
EIP-level would work for all Ethereum networks (testnets + mainnet), and I think would also work for Ethereum-based private networks

**ryanleeschneider** 22:22
Personally I think it's ok if the capability payload is called something like `{"supportsEIP1559": true}`.  As I suggested on the E-M thread we might want to just stick to transaction-format discovery for now rather than trying to get all the clients to agree on a general capabilities format in time for London (but would totally support either effort).


### 2021-03-24

**sky.cactus** 02:32
You are also not a multi-chain wallet provider.  😉

**sky.cactus** 02:33
I suspect multi-chain wallet providers care a whole lot more about cross-chain solutions than Ethereum core devs and EF people care about cross-chain compatability.

**timbeiko** 04:06
Yep, that’s fair! Doesn’t change my opinion though: if Celo calls its 1559 implementation something different, then odds are that’s not the only custom bit of work you need to do to integrate Celo.

**timbeiko** 04:09
And, similarly, if a network _is_ that easy to integrate., I suspect they have likely forked geth and this approach should work for them too

**sky.cactus** 04:47
It won't even work for ETH2, which has this type of transaction natively.

**sky.cactus** 04:47
We could call it "EIP-1559", but that would be a misnomer in that environment since they *started* with it.

**ajsutton** 04:50
ETH2 only picks up 1559 transactions *from* EIP1559.  Currently it has no transactions at all and when it does it will be because it inherited the current PoW chain.

**sky.cactus** 05:05
Well, I guess another way to phrase it would be that ETH2 will have the concept of a base fee and whatnot even if EIP-1559 fails, or changes, or whatever.

**sky.cactus** 05:05
It is likely that 1559 will go into ETH1 and then the transaction format will be the same or similar come ETH2, but that isn't a hard requirement.

**ajsutton** 05:14
But if 1559 doesn't go into Eth1 then when the merge happens Eth2 will just inherit the non-1559 transactions from Eth1.  There's no change to Eth1 transactions proposed for the merge as it's aiming to be as minimal as possible.

**ajsutton** 05:14
Basically Eth2 is just a continuation of Eth1 so if it makes sense in Eth1 it also makes sense in Eth2 unless its specifically about PoW consensus.

**sky.cactus** 05:44
For the quick merge, yes.  However, my understanding is that once the beacon chain (or its spiritual successor) takes over transaction processing it will/would have supported base fee style regardless of whether 1559 went in previously or not.

**sky.cactus** 05:45
Of course "what is The Merge" has gone through a lot of iteration recently so that statement may no longer make sense.  😄

**ajsutton** 05:55
1559 style mechanics were always planned for the future of Ethereum and eth2 is the future of Ethereum so yeah it was expected to have it. 
But if 1559 failed on eth1 then my guess is that would have to be reconsidered. 

But I think the overriding principle has been that eth2 is a continuation of eth1.

**ryanleeschneider** 14:58
This above conversation is why I think any capabilities system should be as concrete as possible.  My understanding is <@!135612611923279872> is specifically looking for a way to know if a certain chain at a certain fork supports the `0x2` transaction type on `eth_sendRawTransaction`.  If that's the issue, one option instead of querying the provider would be to maintain a computer-readable document somewhere (say github) that enumerates what transaction types become available at what block number per chainId.  The plus side of this approach is it doesn't really require the clients to agree on a query format, the downside is it's maintained "out of tree" so can become stale.

**sky.cactus** 15:00
Where is the call?

**sky.cactus** 15:00
cc <@543900561460822016>

**danfinlay** 15:00
https://consensysmesh.zoom.us/j/96923822358?pwd=bmVod1dJRUZiUE0za09RTWNLNmFxUT09

**sky.cactus** 15:00
Doesn't appear to be in the lounge this time.  😛

**danfinlay** 15:00
per https://github.com/ethereum/pm/issues/283

**timbeiko** 15:21
Yeah, I feel like this is easy for clients to support via an endpoint, and to update as things change. If legacy txns get dropped post-merge, then whatever that endpoint returns would have to be updated. I don't see what the big problem with that is 🤔 ?

**danfinlay** 16:07
Requires centralized curation, instead of fully decentralized endpoint-specified configuration. If we prepare for a world with any number of chains with any number of features, including test and development networks, then no central repository makes sense to try to maintain.

**timbeiko** 16:09
Yeah, so I guess there needs to be a mapping of chainId => supported txn types _somewhere_, and the question is where?

**timbeiko** 16:09
That mapping implicitly happens for mainnet + testnets by looking at the EIPs, but it isn't great

**danfinlay** 16:30
Yes, and as a wallet that wants to be evm-chain agnostic, I want to be able to trust a chain itself, not "yet another centrally maintained github registry".


### 2021-03-27

**jochembrouwer** 17:10
Is the YoloV3 bootnode down?

**jochembrouwer** 17:10
Could someone post a bootnode for me? I am using YoloV3 to update our clients' logic when we have arrived at the tip of the chain using full sync. Seems that <@&595684226221735986> has an online node


### 2021-04-01

**marekm3498** 07:20
Are there any plans for EIPs that define how we should send new 1559 transactions over RPC? I know that we have sendRawTransaction. However, are we planning to modify sendTransaction, getTransactionByHash...?

**sky.cactus** 11:47
<@574864862338088960> may know what the status of the new JSON-RPC endpoints is.

**abdel.stark** 11:48
getTransactionBy*** are going to be modified for sure yes

**abdel.stark** 11:48
they already have EIPs BTW

**abdel.stark** 11:48
but they are not up to date

**sky.cactus** 11:48
Do you happen to have links for <@758579010027782144>?

**marekm3498** 12:53
<@!574864862338088960> It would be great if you sent me links. I only found EIP-3041, EIP-3044, EIP-3045, EIP-3046, but they are about blocks, not transactions

**abdel.stark** 12:56
oh yes you are right i thought i created the EIPs for transactions but not yet

**abdel.stark** 12:56
<@!758579010027782144> do you think you could start them since you are the most advanced in terms of implementation

**abdel.stark** 12:56
I still have to update the transaction receipt generation


### 2021-04-03

**jochembrouwer** 18:43
It would be great to have EIPs for the RPC stuff here 😄


### 2021-04-06

**marekm3498** 08:22
How do you see the new RPC? Should we just add two fields to transaction RPC: GasPremium and FeeCap?


### 2021-04-10

**.fjl** 10:04
<@!301186049323958275> I have updated the eth wire protocol spec with EIP-2718

**.fjl** 10:04
Please review it: https://github.com/ethereum/devp2p/pull/177

**.fjl** 10:05
maybe also interesting for <@!543900561460822016> because he asked for this

**sky.cactus** 10:11
<@194432762315407360> This doesn't align with https://eips.ethereum.org/EIPS/eip-2976, I'm not sure if intentional or not.

**sky.cactus** 10:11
According to 2976, `typed-tx = rlp(tx-type || tx-data)` should be `typed-tx = tx-type || tx-data`

**.fjl** 10:12
But we've been over this, it is not possible to include non-RLP in RLP

**sky.cactus** 10:12
There is no RLP list encoding here, it is just a byte array (which may later be included in an RLP list or SSZ, or whatever).

**.fjl** 10:12
The way I have documented it is the way we have implemented it in all clients

**sky.cactus** 10:12
`rlp([tx, tx, tx])` is fine for the higher level protocol.

**sky.cactus** 10:13
But individual transactions are never RLP encoded in isolation.

**sky.cactus** 10:13
A transaction is *just a byte array* for the networking protocol.

**.fjl** 10:13
Yes, and this is how it is documented in the spec right now

**.fjl** 10:13
The spec says that typed transactions are RLP byte arrays

**sky.cactus** 10:13
Since the networking protocol puts these byte arrays into lists, they end up getting RLP encoded *as a side effect of being in an RLP list*.

**sky.cactus** 10:14
Perhaps we are saying the same thing and I am just confused by the language used in the spec?  🤔

**.fjl** 10:14
Yeah, we just have different understanding of the notation

**.fjl** 10:14
I will write a meta-spec for this RLP notation at some point

**.fjl** 10:15
But we mean the same thing

**.fjl** 10:15
typed transactions in RLP are byte arrays

**sky.cactus** 10:16
IIUC, the idea is that since `rlp([a, b, c])` (where a, b, and c are byte arrays) is identical to `rlp([rlp(a), rlp(b), rlp(c)])`, in the spec you say that the list is of RLP encoded byte arrays?

**.fjl** 10:17
I just put the `rlp(...)` because I don't want to mix the bytes concatenation `||` with the RLP notation

**.fjl** 10:17
let me check if we have precedent for this

**.fjl** 10:17
I'm OK with removing the `rlp(...)` if you want

**.fjl** 10:17
just want it to be consistent

**sky.cactus** 10:18
I also agree that consistency is king in this context.

**sky.cactus** 10:18
My mild fear (not a hill I will die on at all) is that people will think that we should be RLP encoding typed transactions elsewhere if one of the specs says "A typed transaction is `rlp(type || details)`".

**sky.cactus** 10:19
While we do RLP encode typed transactions in some places, that is just a side effect of the higher level datastructures they are being stored in.

**.fjl** 10:19
I get it

**.fjl** 10:21
looks like there is no precedent for this, it seems that for the last 5 years we have somehow managed to avoid specifying RLP structures where one of the byte arrays has a specific format

**.fjl** 10:22
BTW, this metalanguage consistency problem has been haunting me forever

**.fjl** 10:22
Really need to formally specify it soon

**.fjl** 10:23
I think Gavin invented this notation like `[value: P, data: B, hash: B_32]`

**.fjl** 10:23
it's not too bad, a lot of things can be described with that

**.fjl** 10:24
but it doesn't cover the case where the value is a byte array and you want to say what the internal format of it is

**.fjl** 10:26
in the other p2p specs, we use the bytes concatenation ( `||`)  and some pseudo-functions like `keccak256(...)` to formally describe binary data

**.fjl** 10:27
AFAIK no commonly-agreed notation has been invented for that, people just use whatever in specs

**.fjl** 10:28
(more about this problem in https://github.com/ethereum/devp2p/issues/139)

**.fjl** 10:28
Let me know if you find other inconsistencies in the PR

**sky.cactus** 11:00
I'm a fan of writing specs in a common and easy to read programming language, ideally a statically typed one with a good type system.

**sky.cactus** 11:01
Though, even that doesn't work great when you have things that are like "a 3 byte unsigned integer".

**.fjl** 11:04
SSZ can also be used for this in some cases, it's basically a language for describing binary data with some conventions added for variable size stuff

**.fjl** 11:04
Anyway, let me know by Monday if you want something changed in the eth spec update

**.fjl** 11:04
Thanks for checking it so fast today


### 2021-04-11

**sky.cactus** 03:04
<@194432762315407360> 🤔 more... `rlp([rlp(byteArray), rlp(byteArray)])` is **not** the same as `rlp([byteArray, byteArray])`, which I think is why the current syntax bothers me.

**sky.cactus** 03:06
If you were to execute the former, the inner `rlp(byteArray)` would spit out a new byte array with 1-5 leading RLP bytes.  Then when you do the outer encoding of the `rlp([encodedByteArray, encodedByteArray])` you would encode each already encoded byte array *again*.

**sky.cactus** 03:06
IIRC, we actually had someone implement exactly this for 2930, because they read somewhere that the transaction is "RLP encoded as a byte array", which they then threw into a list that was later RLP encoded, thus giving them the wrong result.


### 2021-04-13

**.fjl** 21:16
<@!301186049323958275> I have some updates for you in https://github.com/ethereum/devp2p/pull/177


### 2021-04-14

**.fjl** 11:29
<@!301186049323958275> thanks for the review

**.fjl** 11:29
It's updated again

**sky.cactus** 11:29
(not done yet, had to eat dinner)

**.fjl** 11:30
About the rlp, I've also written my opinion on github, want to leave as-is for now

**.fjl** 11:30
Honestly, at this point, I just want to get the change in and focus on documenting eth/66 next

**.fjl** 11:30
Some docs is better than no docs at all

**.fjl** 11:31
I appreciate you reviewing it in detail though, it does help to make it more correct

**.fjl** 12:05
Just let me know if you think it's OK to merge, or whether you feel very strongly about changing something still

**sky.cactus** 12:12
Just read your comment, your response makes me think that this may not be a disagreement on terminology, but actually a disagreement on the specification itself.

**sky.cactus** 12:12
> we have to formally describe that the typed transaction is a RLP byte array
The transaction is **not** an RLP byte array.

**sky.cactus** 12:12
It is a **non**-RLP byte array.

**sky.cactus** 12:13
Just regular sequence of bytes, with the first byte being the transaction type.  There is **no** length prefix.

**sky.cactus** 12:14
Also, so far this is the only point of contention I have so far that I think is worth holding up a merge for because I believe it it to be *incorrect*, and incorrect is worse than nothing when it comes to documentation IMO.

**sky.cactus** 12:14
Everything else is feedback on how I think the spec could be improved, but that can happen iteratively over time.

**.fjl** 12:27
OK

**.fjl** 12:27
So for the purpose of the networking protocol, the typed transaction is a RLP byte array

**.fjl** 12:28
If you get a RLP list of transactions, the elements of the list are RLP objects

**.fjl** 12:28
We have two types

**.fjl** 12:28
If the object is RLP list, it's a legacy transaction

**.fjl** 12:28
If the object is RLP byte array, it's a typed transaction

**.fjl** 12:29
I know that for hashing and `eth_sendRawTransaction` RPC, typed transactions are not RLP

**.fjl** 12:30
But it's different in the networking

**.fjl** 12:31
In the spec, I'm not trying to say anything about typed transactions in general

**.fjl** 12:31
I'm just trying to define clearly how they are encoded on the wire

**sky.cactus** 12:36
When you say "RLP Byte Array" do you mean "byte array with a length prefix as the leading bytes in the array" or do you mean "A byte array that *can* be RLP encoded at a future step in the process"?

**sky.cactus** 12:36
In the networking, it is *also* not an RLP encoded byte array.

**sky.cactus** 12:36
It is a byte array that is put into a list and then that *list* is RLP encoded.

**sky.cactus** 12:37
This gives a different result from RLP encoding the byte array and then putting it into a list that is then RLP encoded.

**.fjl** 12:37
Damn it, why does it feel like we are talking about two different things

**sky.cactus** 12:37
Possibly because we are?  😄

**.fjl** 12:37
So in RLP, there are two types of objects that can be encoded:

**.fjl** 12:37
Lists and byte arrays

**sky.cactus** 12:37
This is a byte array.

**.fjl** 12:37
When I say RLP byte array, I mean an RLP object of byte array type

**sky.cactus** 12:37
Legacy transactions are a list.

**.fjl** 12:38
i.e. it's a couple of bytes with a length prefix specifying the bytes type

**sky.cactus** 12:38
I see.  So you are referring to a "byte array that *can* be RLP encoded", not a byte array that *has* been RLP encoded?

**sky.cactus** 12:38
No, it has no length prefix (yet).

**.fjl** 12:38
This is where our misunderstanding is

**sky.cactus** 12:38
If you prematurely length prefix it then you'll end up double length prefixing it when you encode the list that contains it later.

**.fjl** 12:39
I never think about it this way

**sky.cactus** 12:39
`rlp_encode([rlp_encode(bytes)]) != rlp_encode([bytes])`

**.fjl** 12:39
When I think about RLP structures, it would never occur to me that one has to be careful not to doubly add the length prefix

**sky.cactus** 12:40
I *think* maybe in your head the actual functions are more like:
`lp_encode([lp_encode(bytes)]) == rlp_encode([bytes])`

**sky.cactus** 12:40
If you *non-recursively* encode the outer list, then I think your thinking makes sense.

**sky.cactus** 12:40
But then it isn't **R**LP anymore, it is just LP.  🙂

**.fjl** 12:41
I'm still not sure how to resolve this discussion

**.fjl** 12:41
Let me give an example

**.fjl** 12:41
Let's say we have some bytes 0x010203

**.fjl** 12:42
They are just bytes

**sky.cactus** 12:42
Do a poll of 1000 random developers and see which mental model aligns closer to their natural one.  😉

**.fjl** 12:42
let's define the object `x` to be the bytes `0x010203`

**sky.cactus** 12:42
I wouldn't call it an object, but that may not matter so we can move on without resolving that for now.

**.fjl** 12:43
if i say "the RLP byte array of x", I mean `0x83010203`

**sky.cactus** 12:44
That is also what I mean when I say that same phrase.

**.fjl** 12:44
i.e. an RLP byte array is the bytes of x with the length prefix

**.fjl** 12:44
For the purpose of the spec, when I say "the object foo is `foo = [x, y, z]`"

**.fjl** 12:45
then I assume that it is implied that x, y and z are RLP

**sky.cactus** 12:45
In your mind, what happens when you do `rlp_encode([bytes1, bytes2])`?

**sky.cactus** 12:46
Where `bytes1` and `bytes2` are byte arrays.

**.fjl** 12:46
What's the `[` in there btw?

**.fjl** 12:46
you mean it's an array?

**sky.cactus** 12:46
An array.  In this case an array of two items (or a list of two items or a tuple of two items depending on language/terminology).

**.fjl** 12:46
OK

**.fjl** 12:47
so it depends

**.fjl** 12:47
if `bytes1` is RLP, then it just gets included in the RLP list without encoding it another time

**.fjl** 12:47
if `bytes1` is not RLP encoded, then it does get encoded

**sky.cactus** 12:47
I see.  So in your mind an RLP encoded byte array can be differentiated from a non-RLP encoded byte array?

**.fjl** 12:47
yes

**.fjl** 12:48
it's not just in my mind actually, we also have the exact same distinction in go-ethereum

**sky.cactus** 12:48
Meaning `rlp_encode(...)` does *not* return a byte array, it returns an object that contains a byte array and some metadata about the fact that it is RLP encoded?

**.fjl** 12:49
the notation in the spec is not a computer program, it's more like math notation

**sky.cactus** 12:50
Unfortunately, everyone who reads the spec will be a computer programmer, not a mathematician.  😄

**sky.cactus** 12:51
My fear is that we'll see what we have already seen, which is that people interpret `rlp(...)` to mean "rlp encode and return a byte array", which they then include in a list and then RLP encode that list later.

**sky.cactus** 12:51
And I *suspect* that the common implementation (the naive one that most people do) will not carry around metadata indicating whether or not something is *already* RLP encoded or not.

**sky.cactus** 12:52
This becomes even *more* confusing I think when you have items that actually *are* supposed to be double encoded, like the EIP-2930 payload.

**.fjl** 12:52
in the implementations, RLP encoding is generally handled by a library that takes an object and encodes it all recursively

**sky.cactus** 12:52
That is what I have seen.

**sky.cactus** 12:52
And which is why `rlp_encode([rlp_encode(bytes)])` will result in the *wrong* output.

**sky.cactus** 12:53
But it sounds like Geth will encode ☝️ correctly (not double encoded)?

**.fjl** 12:53
What I'm trying to tell you is that this `rlp_encode([rlp_encode(bytes)])` will never occur in the implementation code

**.fjl** 12:54
In geth, when we deal with transactions, we always deal with them as an object of type `*types.Transaction`

**.fjl** 12:54
You can RLP encode it, and that gives `[]byte`

**.fjl** 12:54
(you can also encode it in other ways)

**sky.cactus** 12:54
It is exactly how someone implemented 2930 because someone read a specification the way I'm suggesting people will read the specification.  🙂

**sky.cactus** 12:55
Resulted in a consensus failure and a bunch of discussion (very similar to this conversation) trying to figure out who was right.

**sky.cactus** 12:56
"The spec says we should RLP encode typed transactions, so I did that and then put them into the list which I gave to my wire protocol handler." (paraphrased)

**sky.cactus** 12:57
Keep in mind, that a list of a single EIP-2930 transaction is:
```
rlp([concat(1, rlp([chainId, nonce, gasPrice, ...]))])
```

**sky.cactus** 12:57
So nested RLP encoding *is* a thing that happens in the protocol now.

**.fjl** 12:57
Yeah, I hate it

**.fjl** 12:58
This is what you get for trying to make consensus objects not RLP in the first place 😛

**sky.cactus** 12:58
Which is part of why I think it is very clear at what stage something should be RLP encoded.

**sky.cactus** 12:58
You should mentally prepare, it is *going* to happen.  🙂

**.fjl** 12:58
I know, and of course I'm joking

**sky.cactus** 12:59
The consensus client (ETH2) doesn't have a dependency on RLP (only SSZ), and probably never will.

**.fjl** 13:00
But you should know that we didn't have any issues with RLP up until the point where the second generation of ethereum enthusiasts starting digging in and didn't get it

**.fjl** 13:00
The idea behind RLP is that all complex values are lists, and simple leaf data is byte array

**.fjl** 13:00
If you start messing with it too much, odd things will happen

**.fjl** 13:01
I also think RLP has its downsides, but the original idea behind it was kind of solid

**.fjl** 13:01
Anyway, what should I write in the spec now?

**sky.cactus** 13:01
Things would have been less murky if I got my way and 2930 was SSZ.  😉

**.fjl** 13:02
Yeah, I'm not sure why we didn't go with SSZ

**sky.cactus** 13:03
Ultimately, I'm a huge fan of ownership and you are the owner of that particular specification.  If you decide to ignore this particular feedback I won't hold it against you in any way and will support you continuing to own the networking spec.  I *do* disagree with the current wording because I fear it will lead to more confusion in the future similar to the confusion we have seen in the past, but I may be wrong and as not-the-owner and also not-volunteering-to-become-owner, my position is merely advisory and should not be given undue weight.

**sky.cactus** 13:03
If it were me, I would just say that it is a byte array, not an RLP byte array.

**.fjl** 13:04
What should be in the formula?

**.fjl** 13:04
I promise that I will write a meta-spec about the RLP notation later

**.fjl** 13:04
We're really missing that now

**sky.cactus** 13:05
I *think* I would just put:
```
typed-receipt = tx-type || receipt-data
```

**.fjl** 13:05
It's good you reminded me that this model of thinking where it's implicit whether something is 'already RLP' is not universally understood

**sky.cactus** 13:05
Since you have already defined `||` to mean "byte concatenation" in the RLPx spec.

**.fjl** 13:05
Yeah, we use it in all specs

**sky.cactus** 13:06
In all of the code I have written, `rlp_encode` just returns a byte array that is indistinguishable from any other byte array.  When `rlp_encode(...)` encounters any byte array during its recursive encoding, it length prefixes it as part of the encoding process.  Which is why `rlp_encode([rlp_encode(bytes)])` does something different than it sounds like it would in Geth.

**.fjl** 13:06
yes, this is true for all implementations, I think

**sky.cactus** 13:07
(though I still may be misundestanding exactly how Geth is identifying "already length prefixed" byte arrays)

**.fjl** 13:07
we don't

**.fjl** 13:07
I meant something else

**.fjl** 13:08
let's say that, in some part of geth we have a list of transactions `txs`

**.fjl** 13:08
if you `rlp.EncodeToBytes(txs)` it gives `[]byte`

**.fjl** 13:08
during this encoding process, for each transaction in `txs`, the method `tx.EncodeRLP` will be invoked

**.fjl** 13:10
this is done by the RLP encoder, and it obviously does know what's encoded and what's not encoded

**.fjl** 13:10
sure, if you would then encode the `[]byte` output again, it would be doubly length-prefixed

**.fjl** 13:10
but this doesn't happen because it is not encoded another time

**sky.cactus** 13:11
Yeah, same (pre 2930) for my code.  I only RLP encode *right* before I put something on the wire or *right* before I sign.

**.fjl** 13:11
(just to make it clear, the Go type of the input `txs` here is `[]*types.Transaction`)

**sky.cactus** 13:11
It is the last step, and everything is more useable objects right up until that single `rlpEncode` call.

**.fjl** 13:11
You need to understand the spec notation in the same way

**sky.cactus** 13:11
Ah, interesting.  So your RLP encoder isn't agnostic?

**sky.cactus** 13:12
My RLP encoder literally only knows how to encode bytes and lists (recursively).

**sky.cactus** 13:12
I have to *first* run my object through an XXEncoder to turn a transaction into a lists of lists of byte arrays (it angers me greatly that there is no name for this protocol and my functions have weird ambiguous names).

**.fjl** 13:13
The go-ethereum one is based on reflection, so it is essentially a two-way mapping between the Go type system and the RLP type system

**sky.cactus** 13:13
```ts
    const toEncode = [
        stripLeadingZeros(bigintToUint8Array(transaction.nonce, 32)),
        stripLeadingZeros(bigintToUint8Array(transaction.gasPrice, 32)),
        stripLeadingZeros(bigintToUint8Array(transaction.gasLimit, 32)),
        stripLeadingZeros(transaction.to !== null ? bigintToUint8Array(transaction.to, 32) : new Uint8Array(0)),
        stripLeadingZeros(bigintToUint8Array(transaction.value, 32)),
        new Uint8Array(transaction.data),
    ]
    if (!isSignedTransaction(transaction)) {
        toEncode.push(stripLeadingZeros(bigintToUint8Array(transaction.chainId, 32)))
        toEncode.push(stripLeadingZeros(new Uint8Array(0)))
        toEncode.push(stripLeadingZeros(new Uint8Array(0)))
    } else {
        toEncode.push(stripLeadingZeros(bigintToUint8Array(transaction.v, 32)))
        toEncode.push(stripLeadingZeros(bigintToUint8Array(transaction.r, 32)))
        toEncode.push(stripLeadingZeros(bigintToUint8Array(transaction.s, 32)))
    }
```

**.fjl** 13:13
aaaaaaaaaaaaaa

**.fjl** 13:13
That looks so horribly wrong

**sky.cactus** 13:14
RLP, as a specification/standard, does not know how to encode transactions.

**.fjl** 13:14
The reflection-based approach is nice because the Go type system is limited

**sky.cactus** 13:14
I have a library for RLP encoding that is not Ethereum specific, it *only* knows how to RLP encode, not Ethereum pack.

**sky.cactus** 13:14
So I have to prep a transaction before I can pass it to the RLP encoder.

**.fjl** 13:14
In Go, we only have basic types `struct { ... }` , slice, array, map, integer, boolean

**.fjl** 13:15
So what we have defined in the RLP encoder is how each of the basic Go types is encoded

**.fjl** 13:15
For example, if transaction is defined like

**.fjl** 13:16
```
type Tx struct{ Nonce uint64; Gas uint64; Input []byte }
```

**sky.cactus** 13:16
Your RLP encoder is essentially Ethereum aware?

**sky.cactus** 13:16
Or are you saying that you iterate over the struct in declaration order and use reflection to determine the type, and then encode based on that reflected type?

**.fjl** 13:16
Yes, the latter

**.fjl** 13:16
It's not specific to the type

**.fjl** 13:16
The mapping is generic

**.fjl** 13:17
(and goes both ways, so we also decode the same way)

**.fjl** 13:18
We do all encoding/decoding this way

**.fjl** 13:18
For example, here is the definition of the BlockBodies message of eth

**.fjl** 13:18
https://github.com/ethereum/go-ethereum/blob/master/eth/protocols/eth/protocol.go#L214

**.fjl** 13:18
It's quite a complicated message, but if you want to convert it to RLP, you can just

**.fjl** 13:19
`rlp.EncodeToBytes(msg)`

**.fjl** 13:19
and to decode, you can

**.fjl** 13:19
```
var msg BlockBodiesPacket66
rlp.DecodeBytes(input, &msg)
```

**.fjl** 13:19
without ever thinking about length-prefixing, or double length-prefixing

**sky.cactus** 13:20
TypeScript doesn't have ordered named objects.

**sky.cactus** 13:20
Well, that isn't quite true.  I think they added named tuples in the most recent update?  I haven't figured out how they work yet though.

**.fjl** 13:22
I don't know anything about TypeScript

**.fjl** 13:23
Anyway, I'm OK with removing the `rlp(...)` in the spec, so will do that now

**.fjl** 13:23
it's removed

**.fjl** 13:23
now can you please approve it?

**sky.cactus** 13:24
Ah, I didn't realize you were wanting an actual PR approval.  Let me finish reading over it.

**sky.cactus** 13:25
FWIW, I really would love one day to see this spec expanded to actually include definition of all of the transaction types.

**sky.cactus** 13:25
I think that may be out of scope *today*, but would be nice to have I think and would allow being more explicit about expectations.

**sky.cactus** 13:25
(like defining how to do signature validation for each transaction)

**.fjl** 13:29
btw, if you are interested in the actual Go <-> RLP type system mapping, it's defined here: https://pkg.go.dev/github.com/ethereum/go-ethereum/rlp#hdr-Encoding_Rules

**.fjl** 13:30
(but don't get confused by the terminology, "RLP byte array" is called "RLP string" in those docs)

**.fjl** 13:30
it might be useful for you if you ever want to implement something like that in TypeScript

**sky.cactus** 13:54
TypeScript doesn't support reflection, so the same strategy doesn't work.

**sky.cactus** 13:55
There are other things you can do to achieve similar results, but I think they end up being sufficiently different.

**jochembrouwer** 15:16
Do we have any examples of contracts which are broken due to 2929 but are "fixed" with 2930?

**Deleted User** 16:09
So I have just realised that new TxType prefix for EIP-2718 is added for constructing transaction RLP when computing TxHash, and when forming a receipt RLP, but not when transaction is encoded inside a block, or inside network packets... Is this intentional? I have probably missed relevant discussions, and was assuming that TxType byte is added everywhere, but now noticed it is not...

**Deleted User** 16:10
Or perhaps I have mis-interpreted the tests

**Deleted User** 16:12
Ah, sorry, I am wrong. I now realised it is an extra added envelope

**Deleted User** 16:12
ignore my message above

**Deleted User** 16:26
now I realise parsing those things are harder than I thought it would be. Because you open the envelope, and there you need to read first item, it can either be a Nonce of a LegacyTx, or TxType of non-legacy Tx. Not enough to distinguish. Then you go to the second element. For legacy Tx, it is GasPrice (byte string), and for non-legacy transaction it is a structure. Only here you can distinguish between them

**Deleted User** 16:28
now I understand why the code in geth was written in the way it was - lets try to parse it as LegacyTx, and if it fails, re-parse it as non-LegacyTx. I wanted to do it properly and now I am several days into refactoring 🙂

**Deleted User** 16:30
but now it is becoming clearer

**Deleted User** 16:33
The similar situation for parsing receipts

**.fjl** 17:05
I don't understand this part

**.fjl** 17:06
We don't really try to parse as legacy tx first

**.fjl** 17:06
It's always possible to decide if it's a legacy tx or typed tx: https://github.com/ethereum/go-ethereum/blob/master/core/types/transaction.go#L120

**.fjl** 17:06
https://github.com/ethereum/go-ethereum/blob/master/core/types/transaction.go#L151

**.fjl** 17:07
They even restricted the range of tx-type values to 1..127 to make it impossible to have a conflict between valid RLP prefix bytes and tx type

**holiman** 17:09
https://github.com/holiman/eip2929-stats

**Deleted User** 17:11
<@!194432762315407360> thank you, I must have been looking at the wrong code, need to un-confuse myself again

**.fjl** 17:11
I'm actually really happy with the way we integrated typed tx in go-ethereum

**.fjl** 17:12
There were no API changes to core/types, and the API for creating txs is now better than ever with the `NewTx` constructor

**Deleted User** 17:15
BTW, why is this line not checking for `rlp.Byte`: https://github.com/ethereum/go-ethereum/blob/a50251e6cbfecfaf26040d42c70d2812bc422a4a/core/types/transaction.go#L132  ?

**.fjl** 17:15
Because transactions must be larger than 1 byte

**Deleted User** 17:15
Ah, I see

**Deleted User** 17:15
Yeah, I confused it with the TxType, thanks

**Deleted User** 17:17
Ok, I think I have now understood my confusion

**Deleted User** 17:17
The tx envelope which contains `TxType || TransactionPayload` is a string, not a struct as I thought

**Deleted User** 17:18
now it is cleared up, thanks for your help

**Deleted User** 17:18
now I understand why the spec uses `||`

**.fjl** 17:19
yea

**.fjl** 17:19
BTW, let it be known that I hate this design

**.fjl** 17:19
but people really wanted a way out of the whole RLP situation

**.fjl** 17:20
we even discussed encoding the tx data as SSZ, but it didn't happen for some reason

**.fjl** 17:21
I don't like it because it makes the specs and the parsing more complicated/inefficient

**.fjl** 17:21
I guess we will be able to revamp it when blocks become SSZ at some point

**Deleted User** 17:21
Yes, I am trying to get rid of buffering here:

**Deleted User** 17:21
```
var b []byte
        if b, err = s.Bytes(); err != nil {
            return err
        }
        inner, err := tx.decodeTyped(b)
```

**.fjl** 17:22
If you are still using go-ethereum package rlp, it's not possible for now

**Deleted User** 17:22
Yeah, I know

**.fjl** 17:22
I wanted to add a helper for it, but we also wanted to get it done, so it didn't happen in time

**Deleted User** 17:22
that's why I needed to change a lot of things 🙂 but if I hadn't done it, I would not have understood the design 🙂

**.fjl** 17:23
What could be done quickly is adding a method like ReadBytes on rlp.Stream, where the caller supplies the buffer

**.fjl** 17:24
Alternatively, we could create a way to get an io.Reader for the content of the next bytes in stream

**.fjl** 17:24
but I didn't want to hack the internals of package rlp for the integration of typed txs

**Deleted User** 17:24
I am using a different approach, which might take longer (step by step), but lead to what I would like. Trying to de-compose RLP encoding/decoding in certain places, and then re-compose again in a more efficient way

**.fjl** 17:25
I don't really care about the buffering for now because for us, allocation is not the problem

**.fjl** 17:25
There are always ways to reduce allocs at the expense of making the code super complicated

**.fjl** 17:26
But I think life is too short for microoptimizing all the time

**.fjl** 17:26
Better to focus on the high-level stuff, we can always make it faster later if it actually shows on the alloc profile

**Deleted User** 17:28
ha-ha, we are also doing quite a lot of high-level stuff (as you know), and these low-level optimisations are an experiment to see if it ever leads to some kind of "localised implosion of complexity" 🙂

**lightclient** 17:42
https://github.com/holiman/eip2929-stats

**lightclient** 17:43
oh sorry i see martin already sent that 🙂

**jochembrouwer** 18:26
Thanks!


### 2021-04-16

**pscott1337** 19:15
Hey 🙂
I’m looking for test vectors for EIP2930 RLP-encoded Transactions 🙂 If anyone has an idea of where I could find some, please let me know ! 🙂


### 2021-04-18

**lightclient** 13:40
https://github.com/ethereum/tests/blob/develop/GeneralStateTests/stEIP2930/transactionCosts.json
https://github.com/ethereum/go-ethereum/blob/f79cce5de98332e6d54eb298fce85c69d1082ee2/core/types/transaction_test.go#L104-L214

**lightclient** 13:45
EIP-2930 related:

What are people's thoughts on discounting addresses that are already added to the EIP-2929 access list (from, to, createAddr)? Right now, if I want to create an access list for elements I touch in `to` I have to pay the full `2300` even though that address is already included at the beginning of execution per EIP-2929. To keep EIP-2930 simple and continue allowing duplicates w/o allowing free calldata, <@!415548822983278593> had the idea to just reduce the cost of the first instance of each of the first 3 addresses to just 320 (cost of calldata). This could easily be track with 3 booleans that are flipped while calculating the EIP-2930 cost.


### 2021-05-12

**0xraino** 15:03
Why not charge the cost of call data for all instances of those addresses in the access list?

**lightclient** 15:05
<@!213672586264051717> really no reason you couldn't do that, but also no reason people should have duplicates

**0xraino** 16:11
I think it's worth it to do it like that since it'd actually be cleaner to implement generally instead of for just the first instances. Then we also get the added bonus of saving them some gas on a badly created access list


### 2021-05-18

**dock_boss** 19:53
Could anyone recommend any more reading or information on this topic? I think I have all the info about it, but I just want to make sure I  am up to date on it

**lightclient** 20:13
<@!181920051333431296> what exactly are you interested in? The EIPs (EIP-2718 + EIP-2930 + EIP-2929) and their `discussions-to` links are where the majority of the conversation was

**dock_boss** 20:17
I just wanted to know if was missing information on any other proposed transaction types yet. This is cool its still in its early stages. Thank you for your help

**lightclient** 20:19
right now, i think 1559 is the only other tx type in active development


### 2021-05-19

**dock_boss** 14:20
I am curious is there plans to remove the legacy tx in the future? I saw there was debate over it  but I did't see where it ended

**lightclient** 14:25
I think it's possible sometime in the future when we switch over to SSZ encoded txs. However, sunsetting the legacy transaction is tricky business as we don't know if their are people out there relying on the RLP format of the signatures. I think if we were to remove legacy txs, it's quite possible we'd allow a precompile or something to still accept them when wrapped with an SSZ tx to maintain compatibility.


### 2021-05-21

**dock_boss** 01:46
I am not sure if I am missing something or not but why is EIP-1559 a  new transaction type from EIP-2930?

**sky.cactus** 01:46
Because it introduces two new properties and removes one.

**dock_boss** 01:52
So then could I just use the transaction type 1 if I didn't want my gas being burned? Is that how it works or am I missing something. A better way to ask is there any advantage to use one or the other?

**sky.cactus** 01:55
All transactions get "upgraded" to 1559 transactions during the block production and validation process.  It is strictly worse to use 2930 or legacy transactions compared to 1559 transactions.

**sky.cactus** 01:56
The automatic upgrade results in the worst possible 1559 transaction for you essentially.

**dock_boss** 02:12
I see, does that mean that 2930 transactions are already obsolete?

**sky.cactus** 02:15
They will continue to work, but I wouldn't recommend using them if you have the option to use 1559.  Same with legacy transactions.


### 2021-05-28

**ricmoo** 19:34
Is it safe to assume type 0 is reserved and won’t be used? In an API, can I let type 0 refer to “use legacy transaction serialization”?

**ricmoo** 19:34
(For when a person explicitly wants to use old-school transactions)

**ricmoo** 19:36
If so, can we get that added somehow? I think <@301186049323958275> suggested a registry or something at some point where reserved totes could be added. 0x19 should be added too, to prevent EIP-191 conflicts.

**sky.cactus** 19:38
I don't recommend making that assumption.

**sky.cactus** 19:38
`undefined` seems to make more sense to me for legacy transactions.

**sky.cactus** 19:39
If you really wanted a sentinel value you could use one of the leading bytes legacy transactions uses, which are guaranteed to not be used by other transaction formats in the foreseeable future.

**ricmoo** 19:39
Ok. The problem is I want to use undefined for “use the network default” type. I may make -1 force legacy then.

**sky.cactus** 19:39
Stylistically, I would use a string union for TS/JS rather than numbered types.

**sky.cactus** 19:39
Numbers are for computers, strings are for humans.

**ricmoo** 19:40
I don’t want people to have to explicitly specify 2 to make sane choices. Then when type 3 comes along, all that pls code needs to be updated just to make things work.

**sky.cactus** 19:40
`'default' | 'legacy' | '1559'`

**ricmoo** 19:40
Yeah. I was thinking that, but the “EIP-2930” and “EIP-1559” fall out of order. 🙂

**sky.cactus** 19:41
String unions aren't ordered?

**ricmoo** 19:41
I mean, as a developer, new to Ethereum, it is not obvious the string “1559” is a newer standard than “2930”.

**ricmoo** 19:42
If you were looking at the docs trying to pick the latest standard.

**sky.cactus** 19:42
If you don't know what they mean, you should use `default`.

**ricmoo** 19:42
There is no ideal solution, is all I mean. There is also a need to maintain some backwards compatibility. But I won’t use 0. And will mull on strings. Maybe strings for v6 in a few months. 🙂

**sky.cactus** 19:43
Also, you very much should not assume transaction types are "ordered" and one is better than another.

**sky.cactus** 19:43
It just so happens to bet he case with 1559, but that isn't expected to be the norm.

**ricmoo** 19:43
The word “default” also get confusing in JavaScript. 😉

**sky.cactus** 19:43
Transaction type 4 may be "CancelationTransaction" for example.

**ricmoo** 19:43
Yeah.

**sky.cactus** 19:43
`'legacy' | '1559' | 'ricmoo decides'`

**ricmoo** 19:43
Lol!

**ricmoo** 19:44
“leap-of-faith”

**ricmoo** 19:46
Thanks. 🙂


### 2021-06-22

**ricmoo** 04:46
It seems the JSON-RPC is returning 0 as the type for legacy transactions. So I think it may be safe to assume that it is reserved for I typed transactions?

**sky.cactus** 05:05
Someone should create and maintain a document (not an EIP) that tracks the reserved types.

**timbeiko** 15:45
Ok so this conversation is spanning a few channels 😅 

<@!358385024573243393> I think your page here is a good idea: https://github.com/ricmoo/eth1.0-specs/tree/master/lists/transaction-types 

It's worth noting that we also created https://github.com/ethereum/eth1.0-apis to eventually move the JSON RPC out of the consensus specs, but IMO your document should stay where it is given it is part of consensus. <@!543900561460822016> does that make sense to you too? 

As for feedback on it, I've spotted a few typos, but aside from that my only quip is with 0x3: Given that EIP-3074 is not accepted into a HF, I think we should find a separate term/label for it. I'd be fine with "Tentatively Reserved". Thoughts? 

If that SGTY, I think it would make sense to open a PR against the eth1.0-specs repo and add it to the ACD agenda for this Friday so folks are aware of it and have the chance to chime in.

**timbeiko** 15:46
cc: <@!301186049323958275> so you can follow the thread 🙂

**lightclient** 15:50
Yep agree that eth1.0-specs is the right place for the list. In terms of you concerns with the return value of the RPC, the RPC spec would be were to raise those. IMO, we can drop references to EIP-3074 in the tx list until it is scheduled for a hard fork. If something else comes along and takes `0x03`, not hard at all to switch to `0x04`... OTOH, `0x03` and `3074` are kinda nice - so maybe tentatively reserved is in our best interest 🙂

**lightclient** 15:51
i don't see a pr into the specs repo yet, but so far i think my feedback would be to consider changing the naming from "transaction types" to something like "signature prefixes" since things like 191 and 3074 are not txs

**ricmoo** 15:53
Yeah, I can easily add a tentative section. I think the goal of these documents is to be more “live”, so if they change often enough, tentative will help others that also need to reserve a byte and let them choose one that is not already in “the works”. 🙂

**ricmoo** 15:55
I was thinking they are transaction types with just an explanation of why some of the types are “reserved”, which is why it jumps into prefixes.

**timbeiko** 15:55
Yeah, IMO it's easier to just have "tentative" and worst case if, say, 3074 reserved 0x3, didn't make it into a fork, and some other EIP used 0x4 and made it in, we can always use 0x3 in the next fork

**ricmoo** 15:56
Yupp. And it can also have historic context of 3074 failing after being deployed to testnets, for example some problem is discovered and hence 3 was added back to the pool. But might help someone realize there might be a bunch of signed 0x3 payloads out there.

**lightclient** 15:57
😦

**ricmoo** 16:00
I would like more historic documents somewhere too. Sometimes it’s hard to track down why something is the way it is, or send links to legacy issues I vaguely recall. :p

**ricmoo** 16:00
But that’s another thing. 🙂

**ricmoo** 16:03
For this though, I’m mostly interested in have type 0 more formally reserved before exposing it in ethers API. I’ll get the changes made and run it through spell check and get a PR up today. 🙂

**ricmoo** 19:48
https://github.com/ethereum/eth1.0-specs/pull/220


### 2021-08-24

**pscott1337** 07:46
Hi,
What happens if I create a type 2 tx, but add `808080` at the end (like EIP155 tx).
e.g. Initial tx: `02e704808459682f008459682f0e82520894e18035bf8712672935fdb4e5e431b1a0183d2dfc8080c0`
becomes: `02ea04808459682f008459682f0e82520894e18035bf8712672935fdb4e5e431b1a0183d2dfc8080c0808080`

Should the signatures of these two messages be different? Should they be the same? Should I throw an error because it's an unexpected format? Asking in the context of `hw-app-eth` which is Ledger's ethereum js library.

**pscott1337** 07:47
I think `geth` would not throw an error and simply ignore `808080` (see https://github.com/ethereum/go-ethereum/blob/c368f728c19e7fd7a9613513edda68ffcb503af0/core/types/transaction_signing.go#L224-L236)
`ethereumjs-tx` also ignores `808080`.

Wondering if that is the standard (if there is one)?

**sky.cactus** 08:35
That shouldn't deserialize/validate I think?

**sky.cactus** 08:36
Type 2 transactions have a well defined length number of items.  This is different from legacy transactions which can have either 6 items or 9 items depending on whether you are signing over a specific chain ID or not.

**sky.cactus** 08:37
I haven't decoded the two examples you provided, but one of them should not validate and thus hard fail (not sign).

**sky.cactus** 08:38
It would be very wrong to sign an invalid transaction, and one of those two is invalid (likely the second, but again I didn't decode them and I'm not sure what exactly you are doing here).

**sky.cactus** 08:38
It is also worth noting that you shouldn't be just jamming 808080 onto the end of transactions when signing legacy transactions, if that is what you are currently doing.

**sky.cactus** 08:41
You need to update the length prefix to accommodate the EIP-155 list length changes (which it actually looks like you are doing in your example), and it should be `<chain_id>.toBigEndianBytes()` followed by `8080`.  `chain_id` for Ethereum mainnet is `1`, which I believe RLP encodes as `0x01` (double check this), not `0x80`.  If you support signing for other Ethereum networks (like various test networks) then it will be something else, and possibly multiple bytes.

**pscott1337** 08:48
<@!301186049323958275> Thanks for your timely response.
To give you some context, I'm currently investigating Metamask's integration of EIP1559 with Ledger (https://github.com/MetaMask/eth-ledger-bridge-keyring/pull/96).
I indeed think that (2) is invalid, however ethereumjs-tx signs it without an issue. Hence, I think ethereumjs-tx probably has a bug here 🙂

**pscott1337** 08:49
Indeed, when ethereumjs-tx serializes 
```
{
  "gasLimit": "0x5208",
  "nonce": "0x0",
  "to": "0xe18035bf8712672935fdb4e5e431b1a0183d2dfc",
  "value": "0x0",
  "maxFeePerGas": "0x59682f0e",
  "maxPriorityFeePerGas": "0x59682f00",
  "chainId": "0x4",
  "accessList": []
  "type": 2
}
```
it produces a rawTx that appends `808080` at the end, because `r, s, v` are `undefined` (even though it's a type 2 tx...)

**sky.cactus** 08:56
Yeah, that is definitely wrong and you should not sign that.

**pscott1337** 08:56
Exactly what I thought too! 🙂 Thanks 🙂 Hopefully we'll have MM + Ledger sending out EIP-1559 tx soon 🙂

**sky.cactus** 08:56
And for the record, you **should** get a different signature for every byte array provided.

**sky.cactus** 08:56
If you can provide two different byte arrays and get the same signature then there is a bug in your signer.

**pscott1337** 08:57
This is indeed the behaviour with our device. So all is well 🙂

**sky.cactus** 08:58
In that PR, why does `rawTx` have VRS on it if it doesn't have a signature?

**sky.cactus** 08:58
(maybe that question is for someone else, not you)

**sky.cactus** 08:58
An unsigned transaction should *not* have a `v,r,s` on it.

**pscott1337** 08:58
Replied to MM: https://github.com/MetaMask/eth-ledger-bridge-keyring/pull/96#issuecomment-904457569
Attached some screenshots of our conversation: if you disagree <@!301186049323958275> pls let me know, I'll remove them

**pscott1337** 09:00
Not sure I get your question.
For EIP-155 tx, we do need to add `chainID,80,80` at the end of the tx right? (in this case `v` == chainId, `r` == EMPTY, `s` == EMPTY)
For typed transactions, those fields should not be here. Correct?

**sky.cactus** 09:03
Signatures are always over byte arrays.  There are 4 valid transaction types in Ethereum today:
1. Legacy transactions which is a 6 item RLP encoded list.
2. 155 transactions, which is a 9 item RLP encoded list.
3. 2930 transactions, which is a `0x01` byte followed by an 8 item RLP encoded list.
4. 1559 transactions, which is a `0x02` byte followed by a 9 item RLP encoded list.

**sky.cactus** 09:03
None of those RLP encoded lists include a v, r, or s.

**sky.cactus** 09:03
155 transactions are `rlp([signer_nonce, gas_price, gas_limit, destination, amount, payload, chainId, 0, 0])`

**pscott1337** 09:03
Ok well, my bad I guess on using the wrong terminology. I'm calling `v, r, s` the last three fields of (2) (eip-155 tx)

**pscott1337** 09:04
where in my mind I say `r == 0` and `s == 0` 🙂

**sky.cactus** 09:04
Yeah, they aren't v,r,s at all.  🙂

**pscott1337** 09:04
Indeed, v, r, s correspond to the signature :p

**sky.cactus** 09:04
Just 3 more items in an RLP list, `chainId, 0, 0` that goes into the final byte array that gets hashed and signed.

**pscott1337** 09:04
Got it! will be using clearer wording next time 🙂

**sky.cactus** 09:05
It isn't just your fault.  That PR references code that does the same thing.

**sky.cactus** 09:05
Seems a lot of people call those "v,r,s" incorrectly, which I think is part of the reason why there is so much confusion around EIP-155 transactions.

**sky.cactus** 09:06
When I first was exposed to EIP-155 I also was quite confused at least in part because people would refer to those fields as v,r,s.

**pscott1337** 09:07
By the way, I'd be interested in hearing you POV on this particular topic:
Say I'm building a js lib for signing transaction (https://www.npmjs.com/package/@ledgerhq/hw-app-eth?activeTab=readme#signtransaction)

What would you expect to happen if you sign a EIP155 transaction that has the last two fields not set to `0`.
Should the lib:
1. Throw an error (saying "hey we're expecting `0` for the last two fields)
2. Sign the transaction but with  hardset `0`s
3. Sign the tx as it (thus creating... an invalid tx)

**pscott1337** 09:08
I would go with `(1)`, but right now the behaviour is  `(3)`. Trying to see if there's any situation where behaving like `(3)` is something we'd like to do (maybe some weird testnet settings of whatever)

**pscott1337** 09:09
Ledger doesn't want to change the behaviour and introduce breaking changes that we'd have to revert because we were wrong

**sky.cactus** 09:09
(1) or (3) depending on how big of a nanny your library is.

**sky.cactus** 09:10
(3) is saying, "you gave us bytes, we'll sign them for you.  if you gave us bytes you didn't actually want to sign that is on you".
(1) is saying, "you gave us bytes that don't make sense to us, we only will allow you to sign things we understand".

**sky.cactus** 09:11
This same policy should generally apply throughout the library.  Either your library signs arbitrary bytes, or it only signs things it understands.  There is huge value in being consistent on this front.

**_danjm** 16:45
<@!301186049323958275> <@!212146572736200704> I'm the author of that MetaMask PR. Just wanted to say thanks for looking at this and for your discussion above. Very helpful. I will be following up with ethereumjs-tx.


### 2021-08-25

**lightclient** 21:07
anyone have a 2930 or 1559 tx hash with a non-empty access list?

**lightclient** 21:07
mainnet or testnet


### 2021-08-26

**eugeen001** 12:01
0x900aaf292c81909d9bc4d50812f30b36d44c774338b111f174b77d8a1e17e1c1
mainnet

**lightclient** 13:39
ty!!


### 2021-09-07

**joshuaisbuilding** 09:25
Ethereum.org has had a PR in to add Typed Transactions to our transactions developer docs. Could one of the lovely experts here have a look 😬 - https://github.com/ethereum/ethereum-org-website/pull/3836

**joshuaisbuilding** 09:27
The contributor learned about typed transactions in order to make this PR so there may be some inaccuraries 🙂


### 2021-09-17

**protolambda** 13:54
https://github.com/ethereum/consensus-specs/issues/2608
The Merge spec defines a `Union` with transaction types, let's make it fit better with EIP-2718


### 2021-12-08

**energetic_puppy_03474** 18:06
Hello @everyone.
Is there a way to call hashStruct() on a nested Struct?

**pietjepuk** 18:11
https://discord.com/channels/595666850260713488/745072678079168654/745076277265825802


### 2022-02-02

**Deleted User** 07:58
<@&595685821026271242>

**thehacktivist** 08:00
Damn

**thehacktivist** 08:00
So many notifications

**thehacktivist** 08:00
Please ban

**alby80** 08:00
Annoying huh

**unleashtheheesh** 08:01
Please

**daksh7109** 08:01
Ban

**gentlebaldmark0483** 08:01
Very annoying , pls stop

**Deleted User** 08:01
I almost thought my phone has a problem 😡

**unleashtheheesh** 08:01
It's 3 am dude

**thehacktivist** 08:01
I'm working man

**thehacktivist** 08:01
In a meeting and suddenly phone beeps continuously

**tenntoker** 08:02
<@456226577798135808> please stop

**Deleted User** 08:03
Y’all a wide open welcoming group of folks for sure. Get twisted about the guy posting a scam add for boosts. But whatever you wish.

**gentlebaldmark0483** 08:04
<@456226577798135808> WTF bro . Quit that sh*t . Trying to sleep

**Deleted User** 08:05
Notifications > Off

**gentlebaldmark0483** 08:05
Block him off . When we all do , he’ll spam himself


### 2022-05-15

**xinbenlv** 06:54
Hi <#779922457631916064> workgroup. I proposed EIP-5081 to pursue a long waited type of transaction that is , is it a good idea to use this channel as the working group channel now that 2718 has succeeded?

**xinbenlv** 06:54
- EIP: https://eips.ethereum.org/EIPS/eip-5081
- Discussion: https://ethereum-magicians.org/t/eip-5081-expirable-transaction/9208/10

**lightclient** 16:47
<@474796222738202636> yeah, this is a good channel


### 2022-05-16

**xinbenlv** 05:35
awesome. thank you!

**xinbenlv** 05:41
I am digging into the major ETH node implementations and on Go-Ethereum I found this commit which is seems to the maga commit that checked in the 2718, am I right?
https://github.com/ethereum/go-ethereum/commit/bbfb1e4008a359a8b57ec654330c0e674623e52f 

<@543900561460822016> <@211091239112671234> <@194432762315407360> <@388751025789468672> are you the ones on discord the co-authors on the github, I guess ? (through the ids match)

**xinbenlv** 05:41
Love to get your advice on EIP-5081 for expiring transactions~

**lightclient** 13:46
have u implemented in geth? please share pr if/when you do and i will take a look

**lightclient** 13:50
I’m afraid that expiring transactions are not a high priority for core devs. They have some use cases, yes, but there are many other desired features (for accounts and otherwise) that have priority right now. I think the most helpful thing to try and persuade people that expiring transactions should be done is to prove that either i) it’s simple to implement and safe or ii) provides a very important functionality. Both would be ideal

**xinbenlv** 16:10
Thats very valuable advice, let me see if i can cook something quickly <@543900561460822016>


### 2022-05-17

**3xmd1559sporebraytondingo** 07:24
(Context: EIP-5081 and text (<#823588372743323658>) with Micah post-ACD)

**3xmd1559sporebraytondingo** 07:26
The "two account writes" concerns both nonce increase and balance change, for two separate accounts right? [Screenshot source: https://ethereum-magicians.org/t/some-medium-term-dust-cleanup-ideas/6287]
[attachment: 21kg.png]

**3xmd1559sporebraytondingo** 07:34
Given the balance and nonce are tightly coupled here, *could* a lookup (and write) be cheaper than two independent reads?

"after calling account, treat nonce as if it's semi-warm", or are the issues:

[1] balances and nonces are stored elsewhere so looking up one doesn't help you look up the other

[2] discounts-for-warmth are intended to correspond with data being in (hardware) memory, hence should occur only after a read has already occurred

**xinbenlv** 17:34
<@339771292884664320> thanks for providing input. Can you also help me better understand how this affects/will be affected by the expirable transaction. I vaguely understand there is a correlation between nonce+balance affects transaction validability but I do not fully understand your explanation.

**xinbenlv** 17:36
Oh, just saw your response, <@339771292884664320>   https://ethereum-magicians.org/t/eip-5081-expirable-transaction/9208/13

**3xmd1559sporebraytondingo** 23:47
I'm just asking a more generic question: "how much more work is updating balance+nonce compared to just balance"

**3xmd1559sporebraytondingo** 23:50
The EVM isn't aware of transaction typing as far as I'm aware too, so I don't think contracts could have an alternate path of execution for expiring transactions.

**3xmd1559sporebraytondingo** 23:53
EIP-2929 already treats account access and storage access differently (it seems to me), so could we do the same for recently-accessed EOA nonces?


### 2022-05-18

**sky.cactus** 07:20
I think it is the same cost for both because of the may the merkle tree is structured, but I'm not certain.


### 2022-07-13

**the0x** 17:21
hi everyone! I'd like to propose a new EIP for transaction bundles, however it's my first EIP so I'd love some feedback on it!

**lightclient** 17:22
you have a draft?

**the0x** 17:23
I do, https://github.com/Theo-/EIPs/blob/master/EIPS/eip-draft_tx_bundles.md

**lightclient** 17:23
and have you reviewed the previous proposals?

**the0x** 17:23
yes I have

**the0x** 17:23
sidenote: I tried signing up for the ethereum magician forum but never got the confirmation email, do I need to do anything to get approved?

**the0x** 17:24
are you thinking of some proposals in particular I should look at?

**lightclient** 17:24
can you explain the purpose of the `next`? why not just have a list of tx calls?

**lightclient** 17:25
mainly 2711 and 2733 i think

**the0x** 17:25
That's another way to do it, I just chose to keep the transaction object relatively unchanged, with just two new fields, instead of listing all the transactions in one transaction

**the0x** 17:25
but the other reason is that, a bundle can have transaction with different senders

**lightclient** 17:26
what username did u sign up under?

**the0x** 17:26
theos

**the0x** 17:27
I see, 2733 and 2711 implemented a "transaction package", I'm more suggesting a linked list or transactions

**the0x** 17:27
which I believe is easier to implement

**lightclient** 17:27
i resent the activation email

**lightclient** 17:28
easier to implement in what sense? i think it creates a lot of unnecessary complexity

**the0x** 17:28
can you elaborate?

**lightclient** 17:29
you need logic to validate the tx graph

**lightclient** 17:30
a tx in the bundle may not be referenced by any other txs as next

**lightclient** 17:30
so it adds complexity, but i don't see any benefit from it - you can just order the txs to your liking before you send

**lightclient** 17:30
also its unnecessary imo to sign each tx in the bundle - you should just sign over the bundle

**the0x** 17:33
what do you mean? if a tx0 has a index field that is different from 0, then it will be references by another transaction tx1, as long as tx1 is unknown the the node, we can keep the tx0 in pending state

**the0x** 17:34
let's say you submit 3 transaction with exact same gas price hoping they will land in the order that you want, it's not easily done. Nodes have to receive all your transactions in the same order, and mine them in the same block.

**the0x** 17:34
the use cases for tx bundles are clear: token retrieval when a sweeper bot in on you, multi-step protocol interactions and others

**the0x** 17:35
it is necessary because transactions in a bundle don't have to come from the same sender

**lightclient** 17:35
i didn't say bundles aren't useful, i said i don't understand the need for the hash mechanism

**the0x** 17:36
it's just to be able to create a linked list of transactions, the alternative is create a new transaction type with children, but that failed twice already

**lightclient** 17:36
what is functionally different to a linked list of txs vs. a sequential list?

**the0x** 17:37
the difference of senders

**the0x** 17:37
a sequential list contained in one transaction need to have the same msg.sender for all transactions

**lightclient** 17:37
they don't though, you can also include the signature for each bundled tx

**lightclient** 17:38
if you drop the `next` and `index` field, you essentially have this

**the0x** 17:38
if you do that, then what information does the bundle actually keep? would it just be an empty shell

**lightclient** 17:39
not sure i understand your question?

**the0x** 17:39
being able to submit partial bundles might be a good use case too

**the0x** 17:39
how would you build the sequential list?

**lightclient** 17:40
`0x03 | rlp([tx1, tx2, tx3, ..., txN])`  where the inner txs are just eip 1559 bodies (minus prefix)

**lightclient** 17:40
execute them in order left to right

**the0x** 17:41
but then you can "steal" someone else's transaction for your bundle

**lightclient** 17:42
ah because you are relying on atomicity?

**lightclient** 17:42
i think you could just drop `next` then and say "sign these three sequential indexes so you i as your relay can't break it up"

**lightclient** 17:44
actually no, because then the relay can just sub out one of the calls

**the0x** 17:45
the `next `and `index` verify the intent of the sender

**lightclient** 17:45
okay i understand the reason for this mechanism, but i think the linked list is overly complex for this behavior

**the0x** 17:45
yes a bundle is atomic, if a tx reverts, the entire bundle reverts

**lightclient** 17:45
imo single sender batches or sub bundles are simpler

**the0x** 17:46
is it because those fields pollute the tx object?

**the0x** 17:46
why did those previous EIPs fail?

**the0x** 17:46
too complex?

**lightclient** 17:47
tx bundling is not considered to be a big enough win to merit a bespoke solution

**lightclient** 17:47
single sender tx bundling is very simple

**lightclient** 17:47
multi sender tx bundling is a bit harder due to nonce tracking, but i think still pretty doable

**lightclient** 17:48
ethereum also has a preference of moving towards a world where everyone uses smart contract wallets, in which case you can design whatever batching mechanism you fancy

**the0x** 17:48
what about EIP-3074, does this have traction?

**atoulme** 17:49
just say yes lightclient

**lightclient** 17:49
yes

**lightclient** 17:49
but mainly no

**atoulme** 17:49
ok back to work

**lightclient** 17:50
this is mainly the state of 3074 https://ethereum-magicians.org/t/we-should-be-moving-beyond-eoas-not-enshrining-them-even-further-eip-3074-related/6538

**the0x** 17:54
seems like a no then

**the0x** 17:54
currently, there is no leading EIP for adding more complexity to transactions?

**lightclient** 17:54
i think 3074 is the only eip with some traction and potential to do what you want

**lightclient** 17:55
if i were in your position and wanted to make noise and push for something, i would direct it towards 3074 rather than an incremental improvement to transactions

**the0x** 17:56
I need to read it to make sure I agree with it fully

**the0x** 17:56
but it seems in the right direction

**lightclient** 17:56
actually one alternative approach would be to look into eoa migration techniques than fit into the 4337 worldview

**the0x** 17:57
that looks complicated

**lightclient** 17:57
migration or 4337?

**the0x** 17:57
4337

**lightclient** 17:58
<:troll:688452927005786222>

**the0x** 17:59
I'm still going to push for my EIP because I believe it can unlock a ton of use cases until a solution for complex transactions can be figured out

**the0x** 17:59
has there been any EIP around making the `destination, amount, data, access_list, signature_y_parity, signature_r, signature_s` arrays?

**lightclient** 18:00
not that i am aware of

**the0x** 18:00
would it be better to make the internals arrays or make a linked list

**lightclient** 18:04
imo arrays are better

**lightclient** 18:12
i don't mean to be harsh here as i appreciate your interest in this area and wholeheartedly agree with you that the situation is suboptimal, but i want to warn you (as someone who has authored a few eips in this area of the last few years) that your chances of success are extremely low and you could be more impactful in other aspects of improving tx flow. As I said above, core devs have generally decided that tx bundling is not something they are open to doing, so it will be several years before that might be reconsidered

**the0x** 18:28
appreciate the candor, it never hurts to try, worse that can happen is EIP is forgotten

**lightclient** 18:30
gl!


### 2022-12-26

**arxis75** 15:30
Hi. Do we have an example of a 2930 transaction (mainnet or testnet)?

**_shemnon** 16:19
Hi Do we have an example of a 2930


### 2023-01-19

**ralexstokes** 14:40
<@755590043632140352> maybe move that convo here, instead of cluttering up ACD

**potuz** 14:41
<@203220829473996800>  bringing here cause it's less volatile: I mean if we switch keccack for sha256 in the txroot calculation, the final root is only dependent on the roots of the inner txs, I also imply that these inner roots should be consider "the transaction hash"

**ralexstokes** 15:41
my take on what to accomplish here in Dencun:
https://github.com/ethereum/pm/issues/704#issuecomment-1397179990

**potuz** 16:01
When moving to SSZ there's the issue of endianness, I suppose in the engine API we will be sending the SSZ object then, and will have to get rid of all the LE -> BE conversions right?

**potuz** 16:02
This I mean if we follow Alex's list up there, with which I agree


### 2023-01-27

**.vbuterin** 16:56
Copying over notes from our in-person retreat today (this is a more detailed hackmd of what was on the whiteboard):

**.vbuterin** 16:56
https://notes.ethereum.org/@vbuterin/transaction_ssz_refactoring

**.vbuterin** 16:57
<@203220829473996800> <@543900561460822016> <@211091239112671234> <@206016661470314496> let me know if anything here mismatches with your impressions of what we proposed!


### 2023-01-28

**etan_status** 11:41
Thanks for that summary! Captures the discussions well.

– For SSZ there was one more point, that SSZ Container (and SSZ `Onion`) may want to include a maximum capacity that they can grow to (similar to SSZ `List`), to avoid situation where `GeneralizedIndex` breaks on every power of 2. e.g., `ExecutionPayloadHeader` could have 32 or 64 members max (and if we ever need more, could define an `additional_fields` field with yet another tree). Making indices stable across spec forks, essentially.

– For SSZ `Optional` there may be a better serialization than `List[Foo, 1]`, here: https://github.com/ethereum/consensus-specs/issues/1916 — I think, regarding merkleization, the `List[Foo, 1]` approach is alright.

– `Onion` vs single `Transaction` type with `Optional` fields: The current TX could be represented as a single `Transaction` type. Question is, going forward, if we ever run into situation where new functionality cannot just be represented by extending with another `Optional`, should that be part of the same overall tree, or separate? `Onion` allows more flexibility for combining different concepts (and may have easier way for alternate network behaviour, e.g., `BlobTransaction`) / single `Transaction` has shorter SSZ proofs and may be overall easier to prove in popular zk schemes.

– On undecided section, can also include the block / block header structure itself (removing the extra `block_hash` field in CL `ExecutionPayloadHeader`). `parent_hash` would still have 32 byte. block hash would no longer be keccak but instead HTR. 

– On cryptography, can we mix up `keccak256` and `SHA256` into same table? Not sure if they collide with each other, may need cryptoanalysis. Also re analysis if a collision attack is found on one of them.

– The "MPT of txs" is essentially an "MPT of txHashes", having a `GeneralizedIndex` available that exposes the `txHash` could be useful to store extra, to allow proving non-HTR txHashes (future hashing algos?)

– Byte swap precompile


### 2023-01-29

**.vbuterin** 13:45
> – The "MPT of txs" is essentially an "MPT of txHashes", having a GeneralizedIndex available that exposes the txHash could be useful to store extra, to allow proving non-HTR txHashes (future hashing algos?)

The MPT of txs would be a backwards-compatibility thing only, I would argue that it should *only* store legacy, 2930 and 1559 transactions and not even store the newer ones at all (and eventually it should be retired)

**.vbuterin** 14:46
As far as onions go, this was my intent in saying "the precise definition of `Union` is still a topic of discussion"; there's a few different ways of doing it and we should probably discuss more to figure out the best one

**etan_status** 23:42
Early outline for overall SSZ transition EIP (not just tx) I started during interop: https://github.com/etan-status/EIPs/blob/el-ssz/EIPS/eip-draft_ssz.md
Ideally, would combine tx / receipts into it as well (or, combine the withdrawals into a pre-existing tx/receipts EIP)


### 2023-01-30

**etan_status** 17:29
Played a bit with "single `Transaction` type with `Optional` fields.

Two issues:
1. It is very awkward to determine what hashing method to use, especially given that some of the EIPs added fields into the middle. Logic becomes like "if 1st and 3rd optional are set, use hashing type A; if 2nd is also set, use hashing type B", and so on.
2. When adding more fields to the `Transaction`, the overall `hash_tree_root` of existing tx changes, if the new fields insert sub trees of depth != 0.

I withdraw the idea of "single `Transaction` type with`Optional` fields", but also want to explore "single `Transaction` type without `Optional` fields", just to try to kill the complexity of the onion. In any case, to address (2), it would involve legacy conversion helpers, similar to how any design needs to handle the keccak-hashed txes.

**etan_status** 22:08
https://github.com/etan-status/EIPs/blob/el-ssz/EIPS/eip-draft_ssz.md
The "single `Transaction` type without `Optional` fields" actually seems quite clean (given the variety of existing types).
It uses a `get_sighash` helper for all legacy transactions to get historical signed hash.

**roberto.bayardo** 23:03
this is quite nice IMO.

**roberto.bayardo** 23:24
I guess the main disadvantage over Vitalik's proposal is the "typical" post-4844 tx (which has no blobs) will have an extra few bytes to indicate the empty blobVersionedHashes list, but this compresses easily.  

One other detail to clarify is how to network-encode a post-4844 tx with 0 blobs.  I guess it would still need to have a wrapper unless you give it a different tx type byte than one which contains blobs.


### 2023-01-31

**.vbuterin** 06:18
One bug I noticed:

**.vbuterin** 06:18
```
class ECDSASignature(Container):
    y_parity: boolean  # EIP-2930
    r: uint256
    s: uint256
```

**.vbuterin** 06:18
This is actually really subtle: the `v` value is a boolean in more recent signatures, but it's a uint256 in older versions

**.vbuterin** 06:18
v = 27 or 28 for legacy txs, and then 37 + chainid * 2 + bit (or inv(bit), I forget) for eip 155 txs

**etan_status** 08:03
`v` is recomputed in `get_transaction_signer` based on pre/post EIP-155. Added a post-y_parity transition flavor as well. Hope is correct now.

**etan_status** 08:04
in SSZ encoding, all the fixed-length stuff precedes the variable-length stuff. so, the offset at which `len(blobs)` is located in the encoded tx is fixed. Will take another look into the networking part.

**etan_status** 09:02
Networking section: https://eips.ethereum.org/EIPS/eip-4844#networking
I think I now understand the problem you are referring to. Essentially, because network encodes as `TransactionType || TransactionNetworkPayload`, if `TransactionType == 5` for both non-blob and with-blob tx, you don't know if `TransactionNetworkPayload` is `BlobTransactionNetworkWrapper` or `SignedTransaction`.

Wasn't there a design decision to decouple blobs? If yes, then it could just always be a `SignedTransaction` and blobs requested via req/resp while the plain tx gets broadcasted as usually.

Or, if that decoupling only was for blobs / blocks (but not for blobs / tx), then, `blobs_kzgs`/`blobs`/`kzg_aggregated_proof` could be wrapped into an `Optional[TransactionBlobs]`, in the `TransactionNetworkWrapper`, and then simply include it all the time. There is a method to make sure that unused `Optional[Foo]` in SSZ consume 0 bytes on serialization (in contrast to the `List[Foo, 1]` trick)

**etan_status** 09:44
Updated https://github.com/etan-status/EIPs/blob/el-ssz/EIPS/eip-draft_ssz.md with network wrapper. Still works with single `Transaction` type.

**etan_status** 11:25
Also added `Receipt` now, updated block header with matching values, and introduce more compact `Option[T]` ssz type

**etan_status** 12:11
https://github.com/ethereum/EIPs/pull/6404   Trying to submit as EIP, it's my first one so not sure how the process works overall.
Currently, PR is failing because I need to open a post on Ethereum Magicians, but that one typically refers to the EIP number, which I don't have yet.

**sky.cactus** 12:15
Create a post on magicians with the title of the EIP (no number) then once you have a number you can edit the magician post with the number.

**sky.cactus** 12:16
Also, unless things have changed significantly you are going to be told to remove the external links in the Security Considerations section.

**sky.cactus** 12:17
Also the first two lines need to be removed, they are not part of an EIP.  That sort of content makes more sense in the discussion thread, not the EIP.

**sky.cactus** 12:18
EIPs should be written toward their final target, not as an intermediate place to discuss things and collate details.

**sky.cactus** 12:18
Same with the link to Vitalik's notes.  Any relevant notes should be integrated into the EIP itself, not linked externally.

**sky.cactus** 12:18
If the link is valuable for discussion, you can put it into the discussions-to thread.

**etan_status** 12:23
Oh, great. Thanks for the explanation, that helps a lot 🙂

**roberto.bayardo** 14:30
Right, all I was saying is that's an extra 4 bytes that wouldn't need to be stored in the "Vitalik encoding" for a typical tx.

**roberto.bayardo** 14:35
Network tx stuff looks good! If I'm understanding this, in the typical case then the network wrapper adds a 4-byte offset to the tx  indicating the start of the "extension" which is typically empty?  Or is another 4 bytes needed to encode the extension container itself? I believe it's the latter even though single-element container like this could technically be elided?

**etan_status** 15:37
true. `Optional` creates an offset-entry in its enclosing container, so yes, it consumes 4 bytes. I _guess_ that's probably alright.

**etan_status** 15:40
Will add a test to the bottom section to show the serialization of all the tx fields. Better to discuss it when we see it.
The extension container should not affect the size of serialization

**etan_status** 22:29
You were right, the "extension" thing is considered variable-size as well, due to the optional inside, so it adds another 4 bytes. Will remove the extension. merkleization does not need to be optimized on the network level, and in the persisted data as part of the block, the extensions are gone anyway

**etan_status** 23:41
Extended https://github.com/ethereum/EIPs/pull/6404  with sample serialization for `Transaction` network wrapper of various kinds

**etan_status** 23:45
Have also highlighted what byte sections are redundant, when upgrading from legacy tx

**etan_status** 23:45
Overhead of a non-blob tx seems to be 8 bytes

**etan_status** 23:49
Cleaned up the PR, moved the links to https://ethereum-magicians.org/t/transition-to-ssz/12783 
I think it is in a state to be discussable at this ACDE. I put TBD for the pending sections


### 2023-02-01

**sky.cactus** 04:29
Ideally you get it merged as a draft at least before bringing it up in ACDE.  Looks like you have one comment from an editor that just came in now, so hopefully you can get things fixed up enough to get it merged before Thursday.


### 2023-02-02

**etan_status** 11:32
Have updated EIP 6404 for readability: https://ethereum-magicians.org/t/eip-6404-transition-to-ssz/12783/4

**etan_status** 16:56
<@273808422753796097> I think both of our proposals want the same (SSZ), and the only differences are:

(A) Stability of `GeneralizedIndex` for individual fields, e.g., `value` of the transaction with index 42.
(B) Signature/TxId computation

**etan_status** 16:56
Regarding (A), let's assume a simple example with your `LegacyTransaction` and the EIP-4844 `BlobTransaction`.
– `get_generalized_index(SignedLegacyTransaction, "value") == 20`
– `get_generalized_index(SignedBlobTransaction, "value") == 38`

——— SSZ `Union` approach ———
```TransactionsList = List[Union[SignedLegacyTransaction, SignedEIP2930Transaction...], MAX_TRANSACTIONS_PER_PAYLOAD]```
Two round trips are needed:
(1) `get_generalized_index(TransactionsList, 42, "__selector__")`
(2a) `get_generalized_index(TransactionsList, 42, 0, "value")`  -- Legacy case
(2b) `get_generalized_index(TransactionsList, 42, 1, "value")` -- EIP-2930 case
(2c) `get_generalized_index(TransactionsList, 42, 2, "value")` -- EIP-1559 case
(2d) `get_generalized_index(TransactionsList, 42, 3, "value")` -- EIP-4884 case (no blobs)
(2e) `get_generalized_index(TransactionsList, 42, 4, "value")` -- EIP-4884 case (with blobs)
Note that some of `2a, 2b, 2c, 2d, 2e` may conflict with each other, or may be inaccessible / error if accessed when current selector does not support them.

——— SSZ `Onion` approach ———
```TransactionsList = List[Onion[SignedLegacyTransaction, SignedEIP2930Transaction...], MAX_TRANSACTIONS_PER_PAYLOAD]```
One round trip is needed, to request `[1, 2a, 2b, 2c, 2d, 2e]` indices in a single request.
In the `Onion`, it is guaranteed that `2a, 2b, 2c, 2d, 2e` are distinct, and that they always exist.
After that, based on (1), client can assert that all but the correct one are zero hashes of appropriate height, and then select the correct value from the response.

——— EIP-6404 Normalized `Transaction` approach ———
```TransactionsList = List[Transaction], MAX_TRANSACTIONS_PER_PAYLOAD]```
`get_generalized_index(TransactionsList, 42, "value")`
Always works, even if future transaction types are introduced. 
And it automatically gives correct result, e.g., when requesting priority fee field on a pre-1559 tx.
——————————————

**etan_status** 16:56
Regarding (B), you define `sighash = hash_tree_root(tx.message)`.
```
class LegacyTransaction(Container):
    nonce: uint64
    gasprice: uint256
    startgas: uint256 # consider uint64?
    to: Address
    value: uint256
    data: ByteList[2**24]
```
Imagine that someone creates a new type, with an additional `bool` indicating whether they like blobfish.
```
class BlobfishVotingTransaction(Container):
    nonce: uint64
    gasprice: uint256
    startgas: uint256 # consider uint64?
    to: Address
    value: uint256
    data: ByteList[2**24]
    likes_blobfish: bool
```
This leads to this signature collision:
```
hash_tree_root(LegacyTransaction(
    nonce=1,
    gasprice=2,
    startgas=3,
    value=4,
) == hash_tree_root(BlobfishVotingTransaction(
    nonce=1,
    gasprice=2,
    startgas=3,
    value=4,
    likes_blobfish=False,
)
```

**etan_status** 21:18
Bumped EIP-6404 to further reduce scope: https://ethereum-magicians.org/t/eip-6404-ssz-transactions-receipts-and-withdrawals/12783/5

**etan_status** 21:19
Also, there is no devp2p spec for `withdrawals` / `withdrawals_root` exchange.
In case that full `withdrawals` are exchanged, I wonder if they are also versioned (EIP-2718 style), or if they have been botched to be stuck at RLP encoding for the forseeable future.

**etan_status** 21:52
Also, <@273808422753796097>, I'm new to the EIP process, but looking at some of the other EIPs, they mention multiple authors. Should I add you on EIP-6404 as well, given your continued drive to push the SSZ transition and the significant contributions in meetings and writing? If yes, do I just add you in there, or do you need to add yourself there? Or would you prefer to be added after the normalized `Transaction` vs Onion vs Union debate is complete / the EIP is cleaned up some more?


### 2023-02-03

**roberto.bayardo** 00:47
<@881905303011086387> Thinking about a world in which we decide to introduce yet another extension to Transaction, this would likely involve adding some new optional field to your Transaction structure.  Even if the new field is left nil, this would cause the 4844 hash computation to change since the optional field would introduce a new leaf of merkelize(List[T, 1]).  Perhaps you can define TX_HASH_VERSION_EIP4844 to specifically SSZ.encode "4844_view(tx)" instead of "tx" (that is just SSZ-encode the Transaction as if all fields post-4844 don't exist)?

**etan_status** 00:48
Good point. Updating

**etan_status** 00:55
Bumped

**etan_status** 00:58
And yes, it is exactly the spirit. The new normalized `SignedTransaction` / `Transaction` are solely used for the SSZ merkle tree. They are not intended to hit the EL devp2p network, or interfere with any coupling vs uncoupling, or complex logic based on blob / non-blob types.

**etan_status** 01:17
Also removed the "fixed container capacity" discussion from the EIP. It is not necessary to bundle it, especially while the execution block hash is not a hash_tree_root. Once the SSZ transition is fully complete (including block hash), we can start ossifying `GeneralizedIndex` for certain structures

**sky.cactus** 03:07
You can add anyone you want as an author.  It just indicates who has rights to make/approve changes.


### 2023-02-06

**.vbuterin** 07:54
Did we want to have an EIP-6404 call at some point soon as we had been intending?

**etan_status** 10:32
8 Feb 1pm or 2pm UTC would work best for me, but could also do today / tomorrow (UTC+1 based)

**roberto.bayardo** 16:03
<@881905303011086387> is deprecating non-chainID legacy txs in 6404 a reasonable possibility? Would be nice to avoid the tx_subtype wart.

**etan_status** 16:07
Would be nice, indeed. There was an attempt here, that I mentioned in the discussions-to magicians thread: https://eips.ethereum.org/EIPS/eip-3788

**etan_status** 16:09
Also tried several other approaches. See rationale section in EIP

**roberto.bayardo** 16:23
I see there that <@301186049323958275> points out a legitimate use case for replayable txs that I guess still has no alternative (deterministic contract deploys across chains).

**etan_status** 16:54
Note that replayability is fine, per se. It is only for `LegacyTransaction` there is an ambiguity between `chain_id = 0` and `chain_id = nil`. I'm not sure if both or those are used.

**roberto.bayardo** 17:02
This quote in 3788 is confusing: "Per EIP-155 a transaction with a chainId = 0 is considered to be a valid transaction. "   Because when I read EIP-155 it says no such thing.  So yeah I am also confused whether chain_id=0 (for EIP-155 txs) is allowed.

**etan_status** 17:14
Yeah, it should be discussed whether `v` = `{35,36}` (`chain_id = 0`) is allowed in EIP-155. I don't have the tools available to scan Mainnet/Goerli/Sepolia/Gnosis to see whether this value was ever used. `v` = `{27,28}` (`chain_id = nil`) is just the standard legacy transaction without replay protection. If `v` = `{35,36}` can be banned, the `tx_subtype` could be deleted. There is no other use for `tx_subtype`.

**roberto.bayardo** 18:32
looks like sender validation would fail in geth at least for v=35/36 since it checks for matching chain id.

**roberto.bayardo** 19:15
...and if it was ever allowed in the past seems like it's still worth forbidding in the future, since you can just submit legacy / v=26/27 if you need replayability

**roberto.bayardo** 21:09
<@881905303011086387> one more Q: do we really need IndexedTransaction (to store the tx hash) if we have IndexedReceipt?  The latter can be used to prove tx inclusion via tx hash.  So what does having it in the transactions subtree buy us?

**etan_status** 23:54
Is that check only for the v=35/36 transactions (EIP-155 legacy tx), or is `chain_id=0` also filtered out in Geth for post-EIP2930 transactions?
Overall, I would love to delete `tx_subtype` (by banning `v = {35,36}`), but EIP-3788 kinda suggests that `{35,36}` at least has some history, and I'd like to know for sure that this is removable.
Note that post-EIP2930 transactions don 't use `v` value in signature anymore, but instead just use `y_parity`.


### 2023-02-07

**etan_status** 00:38
Depends on who "we" is referring to. For Ethereum itself, the specific SSZ tree structure doesn't matter. For applications built on top of it (wallets, contracts etc) it does.

Regarding `IndexedTransaction`, any proofs for a partial `Transaction` (specific fields, etc.) need to include a commitment for the `transaction_hash` to allow the caller to verify that response pertains to the same `Transaction` as they originally requested. There are two situations where I think placing the `transaction_hash` into the `Transaction` tree is beneficial:

(1) The consensus `ExecutionPayload` contains all the `IndexedTransaction` objects, but does not contain `IndexedReceipt` objects. In a design where the consensus layer wants to provide transaction proofs, it wouldn't be able to serve those proofs if the only copy of `transaction_hash` is inside `IndexedReceipt`.

(2) SSZ merkle proofs consist of all the sibling nodes on the path from the proven index to the root. Placing the `transaction_hash` at that location means that any proof about data within `signed_tx` will automatically include the `transaction_hash` into the merkle proof, at no extra cost, because `transaction_hash` is the sibling of `signed_tx`.

I'm still debating the relevance of these two use cases. For (1) I'd like to explore whether it would restrict MEV-boost designs that include transaction inclusion proofs for censorship resistance. For (2) I'd like to see whether such use cases also usually need to know whether the TX was successful or was reverted (which is part of the receipt, which already has the tx hash).

```
        indexed
         /  \
        /    \
     signed  hash
      /  \
     /    \  
   typed  sig
   /   \   
  .     .  
 / \   / \ 
ty st pl 00
     / \
    /\ /\
   . . . . (tx fields)
```

**roberto.bayardo** 01:15
Yes "we" -> likely applications.  Forgot that consensus layer doesn't have the receipts so (1) sounds like it could be quite relevant. Though I guess the question then is is the txhash really needed in the receipt if you have in in the transaction tree.  Granted you might need an extra proof for some use cases e.g. prove that a tx was included from its hash, and that it was successfully executed (or some other attribute from its receipt structure).

**sky.cactus** 03:12
~~<@881905303011086387> <@898563924440543283> Why are you trying to encode `v` in a new encoding format?~~ Just read the spec, looks like you aren't.  🎉

**sky.cactus** 03:12
The *only* reason why we haven't gotten rid of `v` is because it would result in an incompatible transaction hash.  SSZ encoding will *definitely* result in an incompatible transaction hash, so there is no reason to retain `v`.

**sky.cactus** 03:14
~~In the spec there is `def encode_signed_transaction(signed_tx: SignedTransaction) -> bytes:`.  Just make it so SSZ encoded legacy transactions store `chainId` (optional/nil allowed) and `yParity`.  the `v` necessary for RLP encoding can be calculated from that.~~

**sky.cactus** 03:15
~~Perhaps the issue is that SSZ doesn't support optional/nullable properties?~~ This isn't a problem since you have subtypes for legacy and EIP155 transactions.

**sky.cactus** 03:16
Unrelated: Recommend renaming `TRANSACTION_SUBTYPE_POST_EIP155` to `TRANSACTION_SUBTYPE_EIP155` for consistency with other transaction type naming.

**sky.cactus** 03:18
Another option is to just make 155 transactions type 0 when SSZ encoded and legacy type `6` or something.  No need for a separate subtyping system that way.

**sky.cactus** 03:19
Or perhaps better yet, have them be type `0xc0` and `0xc1`, which is in the range of leading bytes for legacy transactions and therefore functionally "reserved" for legacy transactions as the type byte.

**roberto.bayardo** 03:29
> Is that check only for the v=35/36 transactions (EIP-155 legacy tx), or is chain_id=0 also filtered out in Geth for post-EIP2930 transactions?

Looks like for post-eip2930 transactions as well. They all compare chainid from the tx to the chainid of the signer and it must match.

**sky.cactus** 03:35
There is no `v` in any 2718 transactions.

**sky.cactus** 03:36
ChainID 0 isn't disallowed, but I'm not sure if there are any networks with a chain ID of 0.  Maybe some private testnets?

**roberto.bayardo** 03:39
right, it's technically only disallowed if one assumes chainid is never 0.

**sky.cactus** 03:40
Perhaps you mean, "we could create a specification that disallows Chain ID 0"?

**sky.cactus** 03:41
At the moment it isn't disallowed by any specification nor client implementation that I know of.

**sky.cactus** 03:41
It is just a number, nothing special/magic about 0.

**roberto.bayardo** 03:42
I think confusion is coming from https://eips.ethereum.org/EIPS/eip-3788: "Per EIP-155 a transaction with a chainId = 0 is considered to be a valid transaction. This was a feature to offer developers the ability to sumbit replayable transactions across different chains."

**sky.cactus** 03:42
That EIP is Stagnant.  Not an EIP that anyone should consider for anything.

**sky.cactus** 03:43
It was a *proposal* for a standard that has been abandoned.

**sky.cactus** 03:43
It is not a standard.

**sky.cactus** 03:43
If you want to resurrect it you can, either reach out to the author or create a new copy of it with you as the author.

**roberto.bayardo** 03:43
Yes got that, but nevertheless it implied something about EIP-155 which seems ... false.

**sky.cactus** 03:44
You shouldn't assume that Stagnant/Withdrawn/Draft/Review EIPs have gone through any significant review.

**sky.cactus** 03:44
Often they are just an idea that someone types up without anyone looking deeply into it.

**roberto.bayardo** 03:45
Right, so to confirm, the claim that one can submit a transaction with chainID of 0 and have it "be replayable across different chains" is false.  It would only be replayable across chains with chainid of 0.

**sky.cactus** 03:46
Correct.  I think what they meant was `chainId = nil/missing`.

**roberto.bayardo** 03:55
~~So to summarize: the tx subtype is unnecessary.  Post EIP-155 transactions always have non-nil chain-ids that get checked against the signer chainid (with 0 not being special in any way).~~

**sky.cactus** 03:58
If you are OK with having an `Optional<uint256>` for the `chainId`.

**sky.cactus** 03:59
If you want to avoid the optional, then you need 155 and legacy to have two different types.

**roberto.bayardo** 04:00
Right, still need some differentiator in the ssz encoding don't we.

**sky.cactus** 04:00
I recommend just having type 0xc0 and 0xc1 transaction types for legacy.

**roberto.bayardo** 04:01
Yeah that sounds cleanest.

**sky.cactus** 04:01
We can assert that those type IDs are reserved for legacy transactions already because the first byte of an RLP encoded transaction starts with `[0xc0-0xfe]`.

**sky.cactus** 04:01
(it is worth double checking that, I forget exactly what leading byte is possible with RLP encoded transactions, I think it is 0xc0 as the first one)

**roberto.bayardo** 04:05
I see that Geth checks that the first byte in the encoding is > 0x7f to identify legacy txs so 0xc0/c1 should work.

**sky.cactus** 04:06
Hmm, that is incorrect.

**sky.cactus** 04:06
Someone should fix that bug.  😬

**sky.cactus** 04:06
Not critical today, but could potentially lead to a consensus failure in the future.

**sky.cactus** 04:07
Valid 2718 transaction types are `[0x0, 0x7f]`, but that doesn't mean that `[0x80, 0xff]` are all legacy transactions.

**sky.cactus** 04:07
According to the EIP, `[0xc0, 0xfe]` is the range of possible leading bytes for a legacy transaction.

**sky.cactus** 04:08
(it may be smaller than that in reality since there is a minimum and maximum transaction length possible on the network today)

**roberto.bayardo** 04:08
Hah. it's possible it barfs out later in the decoding.

**sky.cactus** 04:08
Yeah, my guess is that it "works fine and passes tests" but it is one of those things that could easily get overlooked later when someone changes code further down the stack.

**roberto.bayardo** 04:11
line in question: https://github.com/ethereum/go-ethereum/blob/91cb6f863a965481e51d5d9c0e5ccd54796fd967/core/types/transaction.go#L154

**.vbuterin** 09:20
I'd argue we should avoid over-complexifying, especially since this is all backwards-compatibility logic for old-style txs that people will eventually stop using

**.vbuterin** 09:21
So we _could_ convert `v` values into `(yParity, chainid)` pairs, but that adds extra complexity to the conversion and deconversion functions, and it's not like we're making any good long-term gain

**.vbuterin** 09:21
Though perhaps the case is stronger if we adopt this "one transaction type" approach

**.vbuterin** 09:21
----

**.vbuterin** 09:21
That said, I personally am really not convinced that this "one transaction type" style is a good idea

**.vbuterin** 09:22
It has nice properties with generalized indices, but it bleeds complexity in all kinds of other ways

**.vbuterin** 09:22
should have a more detailed discussion specifically on that topic imo

**sky.cactus** 09:22
It gently nudges people away from Legacy transactions, which could be seen as a positive.

**sky.cactus** 09:23
"You can still use legacy transactions, but they are marginally more annoying to work with now because you have to convert `chainId,yParity` to `v` before RLP encoding."

**sky.cactus** 09:23
Or something along those lines.

**etan_status** 10:53
Regarding the two alternatives to `tx_subtype` being discussed (0xc0 / 0xc1, and the `Optional` chain_i):

- For `Transaction` structures, I tried 0x03 / 0x04 (in the way you propose 0xc0 / 0xc1), but that doesn't work for `Receipt` structures which do not contain the `v` value. This means that the receipt type would be less specific than the transaction type. The `tx_subtype` makes this disparity explicit and allows sharing the main `tx_type` across both `Transaction` and `Receipt`.

 - Using an `Optional` for the `chain_id` would allow distinguishing the `0` case from the `None` case, but suggests more weight than necessary. In EIP-6404, `chain_id` is reported as `0` in both cases, and the extra `tx_subtype` indicates whether a `0` or `None` value is used to compute the transaction signature's `v` value.

**etan_status** 11:22
Well, if we zoom out, the complexity exists regardless of approach. The question is whether the complexity is addressed before forming the consensus `ExecutionPayload`, or whether every client application should have to deal with it.

The long-term gain of a normalized transaction type is that any smart contract / IoT device / light wallet only has to support a single tx format. If that is the latest one, great. If it is an older one, it ignores later, optional features from newer tx types. This allows immutable client applications.

On the other hand, I understand that the normalized transaction type restricts future design space for new transaction types to add optional features. However, in the entire history of Ethereum, this restriction was sufficient (`chain_id` --> `access_list` --> `max_priority_fee_per_gas` --> `blob`). Whenever it was not sufficient (EIP-4895 `withdrawals`, EIP-6110 `deposits`), this was never modeled as a transaction type, but instead modeled as an entirely new concept. Seeing whether other Ethereum-based chains (and L2) actually defined custom transaction types that are difficult to normalize would reveal whether the design space restriction is real, or only theoretical.

**etan_status** 11:23
Yes! Where are those typically held? TG group? Scheduled meeting? Just here in a Discord thread?

**sky.cactus** 11:24
Hmm, I don't understand why this doesn't work for receipt structures?

**etan_status** 11:34
```
typed-receipt = tx-type || receipt-data
receipt-data = [
    post-state-or-status: {B_32, {0, 1}},
    cumulative-gas: P,
    bloom: B_256,
    logs: [log₁, log₂, ...]
]
log = [
    contract-address: B_20,
    topics: [topic₁: B, topic₂: B, ...],
    data: B
]
```
https://github.com/ethereum/devp2p/blob/master/caps/eth.md#getreceipts-0x0f

When backfilling receipts, there is no `v` value, so you don't know whether the `TypedReceipt.tx_type` should be 0xc0 or 0xc1. This means, that the transaction must be backfilled before its receipt.
In practice, I think Geth has a parallel sync, and Nethermind syncs tx before receipts. Both are valid approaches, so I'm not sure if enforcing such a strict ordering is a good idea. Same actually goes for the `transaction_hash` inside the `Receipt`, but that one at least has client application benefits (although, admittedly, rather marginal ones).

**sky.cactus** 11:36
Hmm, why do we need to backfill?

**sky.cactus** 11:36
Is the idea to make it so all of history is SSZ served?

**sky.cactus** 11:36
(I haven't been paying close attention)

**etan_status** 11:39
When you snap sync an execution node, it fetches a recent state, but then also downloads the last x months / years of history, and provides it to other nodes via devp2p.
For the purpose of history sync, the execution block headers are downloaded, which contain `txs-root` and `receipts-root`. Then, transactions and receipts are downloaded and compared against that known root. For any post-Cancun block, that would be relative to a SSZ `txs-root/receipts-root`. For any older block, it would be relative to a MPT `txs-root/receipts-root`. The devp2p network format itself does not change.

**sky.cactus** 11:54
Lets say I have no transactions downloaded yet and I am fetching receipts.  Why do I need to care about the transaction signature to process an incoming receipt?

**etan_status** 11:59
To fill `TypedReceipt.tx_type` with the same value as the corresponding `TypedTransaction.tx_type`. 
If you don't have the `TypedTransaction` available, you don't know if the `TypedReceipt.tx_type` needs to be set to 0xc0 or 0xc1.

**sky.cactus** 12:01
Are the receipts gossipped as RLP and then converted to SSZ by the receiving client?

**etan_status** 12:38
Yes, `Transaction`/`Receipt`/`Withdrawal` are mostly RLP encoded on the network. 
The only exception are type `0x05` `Transaction` which are SSZ encoded on the network (but the corresponding receipts are RLP).

For the purpose of computing `transactions_root`/`receipts_root`/`withdrawals_root` in the execution block header, currently an MPT is formed based on their original network encoding. With EIP-6404, all objects would be converted to SSZ and embedded into an SSZ merkle tree, for the purpose of computing those roots.
Those SSZ objects do not hit the devp2p network.

For the purposes of forming the consensus `ExecutionPayload`.
– For `Receipt`, only `receipts_root` is included. In EIP-6404, this changes from the MPT root to the SSZ root.
– For `Withdrawal`, individual SSZ `Withdrawal` objects are included. This is not changed in EIP-6404.
– For `Transaction`, the individual network encoded transactions are represented as SSZ `ByteVector`. With EIP-6404, this `ByteVector` is replaced with the same SSZ structure used to compute `transactions_root`.

**sky.cactus** 12:40
> Yes, Transaction/Receipt/Withdrawal are mostly RLP encoded on the network.
Can we fix this instead of working around it?

**etan_status** 13:01
Updating execution network formats is out of scope for 6404.

`Transaction`
– Old-style tx are still being freshly created, even on smaller testnets such as Sepolia.
– EIP4844 uses custom network logic for type `0x05` transactions. They are not gossiped, but instead need to be actively requested from peers, using a network wrapper type that also bundles the temporary blobs. Likewise, the mempool has custom logic to not re-broadcast them on a reorg. Any new networking scheme needs to take account of those special needs for blob transactions.
– There is no current tx type that encodes as SSZ and supports 0 blobs, so a new tx type may be necessary.

`Receipt`
– Currently, receipts are represented in a similar style as transactions on the network, except for the special snowflake type `0x05`
– There is no signature, so a new SSZ based network encoding of these would be relatively straight-forward to define.

`Withdrawal`
– Currently, there is no spec for exchanging withdrawals via devp2p, but somehow ELs tend to work fine on Shanghai testnets. Maybe I'm missing something here.
– If they practically lack a version prefix, these may be annoying to upgrade on the devp2p network.

Overall, given that any network format changes introduce backwards compatibility questions, and given some trends to replace devp2p with libp2p over time, I'm not sure if it makes sense to introduce SSZ to devp2p networking at this time.

**roberto.bayardo** 15:48
<@881905303011086387> are you on the client devs call?  We could use an update on all this.

**etan_status** 15:51
EIP-4844 call?

**roberto.bayardo** 15:51
yes

**etan_status** 15:51
Joining

**roberto.bayardo** 15:51
thanks!

**roberto.bayardo** 15:51
the topic is coming up in a bit.

**etan_status** 15:53
on it now

**roberto.bayardo** 15:57
re: ssz & 0 blob txs.  The existing type-5 4844 tx type can have 0 blobs, though there has been discussions around forbidding it.  Vitalik's proposal introduces a new tx type that is basically the 1559 tx only fully SSZ.  If we were to add such a type here it would involve just hashing a subset of the fields of the current 4844 tx. 

I'm not sure adding a new type to this proposal adds much value over just allowing 0-blob type-5 transactions for 1559-equivalent txs though.

**etan_status** 16:08
Yeah, supporting 0-blob type-5 transactions would remove the need to convert back and forth between the normalized tx and the type-5 tx, and would also avoid introducing a special tx type for 0-blob transactions.

One special case is that the EL network layer and mempool behave totally different in EIP-4844 than other tx. 
4844 logic would have to distinguish between the 0-blob and >0-blob cases, to decide, for example, whether the tx is propagated through gossip or via req/resp network wrapper structure.

**etan_status** 16:12
e.g., type-5 tx that contain blobs would be rejected on gossip (as they require req/resp). and the type-5 tx without blobs would be allowed.
the if statement would essentially be on `len(tx.payload.blob_versioned_hashes) != 0` instead of on `tx.tx_type == 5`.

But, when a tx is exchanged over the network, and you just see the leading byte (`0x05`), there needs to be something that says whether there is a EIP-4844 `BlobTransactionNetworkWrapper`, or just the plain `SignedTransaction`

**roberto.bayardo** 16:15
Oh right, I forgot about the type-based gossip specialization.   Perhaps a new type is justified then, so that we have a clear path to eliminating the legacy RLP types.

**roberto.bayardo** 16:16
Eth/68 announces the types & sizes, but not explicilty whether it contains blobs.

**etan_status** 16:16
RLP does not matter here. The weird thing is that the type-based gossip specialization is entirely specific to devp2p, and leaks into the consensus

**roberto.bayardo** 16:22
I thought one goal was to have a clear path to deprecating these legacy tx types entirely, hence the 0-blob "pure SSZ" tx in Vitalik's proposal.

**roberto.bayardo** 16:25
Though I think I see what you mean the type here isn't important at the CL layer outside of how we might compute the tx hash.

**etan_status** 16:27
Exactly. The CL doesn't need special tx type specific meanings. If there are transactions with blobs, CL can verify the proofs against the blob sidecar, irrespective of special tx type numbers.

**roberto.bayardo** 16:55
<@301186049323958275> <@273808422753796097> (and anyone else interestedin this topic): At the 4844-implementors call today <@552133098075193354> suggested we have a call Wednesday next week to discuss. I think at 7:00am PST (usual time of the EOF call).

**roberto.bayardo** 16:57
It would perhaps be better if eth/68 explicitly announced whether a tx has blobs (perhaps # of blobs) if that's what's important for a client determining whether to download.  Is eth/68 already set in stone?


### 2023-02-08

**etan_status** 12:49
– https://ethereum-magicians.org/t/eip-4895-beacon-chain-withdrawals-as-system-level-operations/8568/50
– https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430/28
have put the comments here, for 4895 and 4844

**etan_status** 12:58
The eth/68 change would effectively cleanly allow non-blob SSZ transactions

**timbeiko** 15:48
Here's a link to the SSZ breakout tentative agenda: https://github.com/ethereum/pm/issues/721


### 2023-02-09

**etan_status** 15:22
Managed to kill `tx_subtype` to distinguish EIP-155 / Legacy. There is a chain ID value that EIP-155 does not support, so using that one as my out.
– <@322222239850168331> confirmed to me that EIP-3788 meant `chain ID nil` (legacy TX without chain ID).
– <@474796222738202636> 's EIP-2294 and its discussion further suggests that `chain ID 0` may be reservable, if that happens we can use that one as `CHAIN_ID_LEGACY` to make caller code more concise.

**etan_status** 15:24
Also split away the SSZ `Optional` type so that it can be adopted by EIP-4844 regardless of EIP-6404's timeline.
– https://eips.ethereum.org/EIPS/eip-6475 based on <@553610810652622860> 's original idea.

**etan_status** 15:25
Only things left now, re 6404:
– Union vs normalized TX discussion (next wednesday --> https://github.com/ethereum/pm/issues/721)
– SSZ signature / ID hash derivations (avoid malleability, and make compatible with union vs normalized TX --> https://github.com/ethereum/EIPs/pull/6385)
– Adding tests, cleaning it up
– Devp2p can figure out later whether to move to SSZ for history exchange as well. Out of scope for now.

**gregthegreek** 15:29
Can I get context on this please?

**etan_status** 15:36
As part of https://eips.ethereum.org/EIPS/eip-6404, I ran into an ambiguity where a `LegacyTransaction` can either be an EIP-155 transaction, or a legacy transaction that lacks chain ID. 

In EIP-3788 you mentioned that "a transaction with a chainId = 0 [...] was a feature to offer developers the ability to sumbit replayable transactions across different chains". Therefore, I assumed that `chain_id = 0` would generally indicate replayability, across all transaction types.

This then leads to a problem, though, where a `LegacyTransaction` could either have a `v` value of `{35,36}` to denote `chain_id = 0`, or otherwise have a `v` value of `{27,28}` to denote `chain_id = nil`. To distinguish between those two cases of explicit replayability vs implicit replayability, I added an additional field to remember which of the two cases it originally was, to be able to recompute the original TXID and sighash.

However, as it turns out, if I understand our conversation correctly, `chain_id = 0` does in fact, not, indicate replayability — only `chain_id = nil` (`v = {27,28}`) does. Any other transaction types beyond `LegacyTransaction` do not support replayability anymore. Therefore, I updated EIP-6404 to use `chain_id = 2^255 - 4` instead to denote lack of chain ID (which ends up at a `v` value of `{27,28}` when reconstructed), and could remove the extra `tx_subtype` field to track `0` vs `nil` cases.

**gregthegreek** 16:29
right right, yeah that must be a typo on my end, 27,28 are the naughty v values hahaha


### 2023-02-11

**etan_status** 00:33
https://eips.ethereum.org/EIPS/eip-6475 Tests done for SSZ optional, as well as two implementations (Python + Nim).


### 2023-02-13

**etan_status** 21:48
https://ethereum-magicians.org/t/eip-5793-eth-68-add-transaction-type-to-tx-announcement/11364/2
Found the eth/68 spec, and have put a comment here re 0-blobs idea

**etan_status** 21:52
Also drew the SSZ merkle tries for all the transaction types (minus 0-blob special case), with both union/onion format (right side) and normalized tx format (left side).
Switch PDF viewer to "Single page", then is easier to spot the differences by jumping 1 page back / forth.

**etan_status** 22:00
Also, for normalized tx approach, one more note regarding signatures.
I was thinking, to just make the sig an opaque `ByteList`.  I can't see a usecase that is interested in only a single item of the signature, so don't see a point in making this a named list of fields. The interesting portion (`chain_id`) is already extracted in the normalized tx. The `ByteList` would still get merkleized into chunks, so that property would still hold. Making the sig a `ByteList` with reasonable future-proof capacity allows forward compatibility with future signature schemes.
As for transaction data itself, I still see a value in locking `GeneralizedIndex` for shared fields across tx types, and for providing default values for any fields not present in a particular tx type. To be discussed in https://github.com/ethereum/pm/issues/721

**etan_status** 22:00
(The union/onion approach can still go with a named list of fields for signatures, as it essentially defines a new `Signature` type for each tx type)

**etan_status** 22:03
[attachment: SSZTX.pdf]

**etan_status** 22:11
The primary consumer of this tree are applications building on top of Ethereum. The tree format is irrelevant for consensus, and doesn't affect execution networking. devp2p networking could (optionally) be bumped as an optimization to avoid some back and forth conversions, that's the case regardless of the union vs normalized tx debate.

**wemeetagain** 22:24
so normalized is more useful bc it has stable tree structure? vs ssz union sadness? and chain consumers need proofs to do anything so proof stability is paramount?

**wemeetagain** 22:42
maybe not paramount, but it can make verification logic a lot simpler

**etan_status** 22:45
Yeah, imagine zk users (some schemes lack good support for if-statements), or IoT devices (flash size nightmare), or smart contracts (not necessarily written by folks with in-depth knowledge, so best to kill the complexity earlier)

**etan_status** 22:47
Wouldn't say unions are strict sadness, they may offer more flexibility, but historically, whenever that was needed (withdrawals / deposits), new trees were introduced instead of using a new tx type. Vitalik has an interesting post here in favor of unions: https://notes.ethereum.org/@vbuterin/transaction_ssz_refactoring
https://github.com/ethereum/pm/issues/721 There is a discussion on union/onion vs normalized tx on wednesday, feel free to join

**etan_status** 22:47
the drawing essentially compares the normalized tx approach vs the union approach


### 2023-02-15

**etan_status** 13:02
Updated https://eips.ethereum.org/EIPS/eip-6404 (normalized TX approach) to use opaque signatures, and updated comparison document (with union based approach).
[attachment: SSZTX.pdf]


### 2023-02-19

**etan_status** 16:59
Updated https://eips.ethereum.org/EIPS/eip-6404 
- Updated to also include commitments to transaction signer, and to the address of newly deployed contracts, in the SSZ tree, to cover remaining JSON-RPC API use cases.
- Pushed `chain_id` into the first layer of the `transactions_root` tree, as it becomes an `ExecutionPayload` property after transactions have been bundled.
- Optimized SSZ tree to have shorter proofs for common use cases, added illustration
- Optimized SSZ tree to have more compact encoding for non-blob transactions
- Refactored EIP to have clear sections introducing each helper function
- Updated rationale

I'm still working on benchmarks, as discussed in the last SSZ breakout call.


### 2023-02-20

**ryanleeschneider** 00:37
Is the expectation that `eth_sendRawTransaction` will continue to take txs in -2718 format or will that endpoint be switched to SSZ as well?

**etan_status** 07:05
2718

**etan_status** 07:06
2718 is kinda mixed btw, some in rlp, 0x05 type in ssz. if the ssz thing takes off, it may make sense to also have a plain SSZ tx (without blobs)

**etan_status** 07:07
but, for now, the representation that I'm focusing on only affects transactions _after_ they are processed and packed into a block

**ryanleeschneider** 16:20
Makes sense, as I understand it the whole point of 2718 was to allow a mix of potentially totally different encodings based on the first byte. I was mainly curious/concerned that any post -6404 processing of incoming txs (e.g. a relayer) would need significant changes. Sounds like -2718 is still being followed though so glad to hear that. 

If we ever wanted to deprecate raw RLP txs my suggestion would be to keep -2718 and simply deprecate types 0-4.

**etan_status** 23:11
There are three core representations of transactions currently.
– (1) is devp2p Transactions gossip / PooledTransactions response. These are 2718, full tx (4844 with blobs), whatever form
– (2) is devp2p GetBlockBodies response (for backfill). These are also 2718, but may only have partial content, e.g., for 4844 tx it doesn't have blobs anymore
– (3) is consensus ExecutionPayload structure. This is currently same as 2, except the RLP is put into a List of SSZ ByteVectors.

A commitment to (2) is included as `txs-root` in the execution block header. Likewise, a commitment to (3) is included as `transactions_root` in the consensus executionpayloadheader. In JSON-RPC, the `txs-root` is called `transactionsRoot`, adding some more confusion.

In 6404, the primary goal is to align those two commitments to the one used by (3). Namely, to replace the current Merkle-Patricia Trie `txs-root` in the execution block header with the same SSZ `transactions_root` from consensus.

Furthermore, while visiting this area, the secondary goal is to make those opaque SSZ ByteVectors in the consensus ExecutionPayload more accessible to light clients and smart contracts. That's what this "SSZ Union" vs "Normalized `Transaction`" discussions are about.

Regarding devp2p networking, the only thing that will change in a breaking way is the `txs-root` changing from MPT to SSZ. 
The devp2p GetBlockBodies response could be aligned with the new `Transaction` representation as well, but that's just an optimization and non-breaking.
The devp2p Transactions gossip / PoolTransactions response is not affected at all.

Regarding transaction types, yes, what you suggest seems reasonable. Introduce a new SSZ type that can do what the existing RLP types can do, e.g., type 6, and then gradually move tooling away from producing new txes of types 0-4. However, I doubt that types 0-4 can be fully deprecated anytime soon.
BTW, do you know what types 3 and 4 are? I only know 1, 2, 5, and legacy (0 in json-rpc)

**ryanleeschneider** 23:39
I’m actually not sure why 4844 uses type 5. IIRC there were some withdrawal and account abstraction EIPs that were considered that used new tx types but I don’t recall the exact EIPs or which numbers they used, if I had to guess 5 was chosen so as not to conflict with those but I’m not certain on that.


### 2023-02-22

**roberto.bayardo** 03:53
Possibly related: In Erigon before they removed the Starknet support, there was a starknet tx type that had type #4.


### 2023-02-27

**ryanleeschneider** 21:31
<@881905303011086387>: RE: https://discord.com/channels/595666850260713488/745077610685661265/1079815939979227137 

> > That 256bytes seems like a rather significant portion of the overall consensus fields lengths.
> > I wonder if we could consider dropping it from the receipts for the new SSZ tx type for 4844 txs?

Since you're working on this figured I'd ping you over here, but I wonder if the 0x5 SSZ tx type would be a good opportunity to remove the `logsBloom` field from type 0x5 receipts?  I think removing it from _all_ receipts as part of -6404 would probably be a bit too much scope creep for that EIP but since the 0x5 tx type in -4844 hasn't been fully accepted yet maybe that'd be a good middle ground?

Actually come to mention it, EIP-4844 doesn't actually specify the type 0x5 receipt format anywhere and probably should (e.g. -1559 includes `The EIP-2718 ReceiptPayload for this transaction is rlp([status, cumulative_transaction_gas_used, logs_bloom, logs])`).

**ryanleeschneider** 21:39
^ I posted this to https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430/32?u=ryanschneider as well

**ryanleeschneider** 21:49
Hmm I thought maybe the `receipt.LogsBloom` was there to make generating the `header.Bloom` easier but confirmed that at least in geth the code reaches past the `receipt.LogsBloom` and iterates over the `receipt.Logs` instead: https://github.com/ethereum/go-ethereum/blob/master/core/types/bloom9.go#L108


### 2023-02-28

**sky.cactus** 01:51
It would be valuable to figure out why these were added originally.

**sky.cactus** 01:51
Chesterton's is Fence and all that.

**ryanleeschneider** 04:05
FWIW in the yellow paper sections `4.3.1` and `4.3.2 (33)` it's used to as a means to calculate the header's `logsBloom` but of course as the geth code I pointed to above shows it's not really necessary since the bloom could be redefined as "the bloom over all the logs in every receipt" without actually changing the computed value.

**sky.cactus** 05:23
Is there perhaps something one could do with light clients that allows them to utilize this (in theory) to validate some value from an untrusted source?

**sky.cactus** 05:23
I'm not able to think of anything, but 🤷.

**draganrakita** 09:10
This is not reliable, I hope they are not doing this

**draganrakita** 09:12
Dropping bloom from new transaction types seems like a very  straightforward way as it does not "break" anything.

**etan_status** 12:19
Hmm, `logsBloom` could become quite useful, if regular transfers would also emit an entry. They essentially allow easy searching / filtering of transactions affecting a certain wallet. Not for validation, but just to know what transactions likely affect you. As for 4844 / type 5, not sure it's worth there. there are 0-4 type 5 transactions per block, and receipts do not _have_ to persist in that same format in a database if an implementation has a more compact representation. If type 5 transactions are allowed to emit logs, I'd personally prefer the simpicity of keeping it consistent, or at least well thought-out.

**etan_status** 12:22
just to clarify, receipts do not end up in consensus `ExecutionPayload` — only the overall logs-bloom of the entire block does

**sky.cactus** 12:31
You are of the opinion that it is easier to search log blooms in receipts rather than just searching the logs in the receipts?

**sky.cactus** 12:32
I do acknowledge that it is technically faster under the right conditions, but I would be fairly surprised if those conditions were met in reality in any existing client, or if the performance benefits are worth building a client that hits those conditions.

**etan_status** 12:44
Hmm, what I'm saying is just that the EL implementation can pick themselves how they want to the search. The logs bloom doesn't necessarily have to be materialized on disk, it could be computed on-demand when serving JSON-API request. It's not part of `ExecutionPayload`, so the space savings simply are not necessarily as big as assumed here, especially when only targeting type 5 tx.

As for whether one or the other search method is preferrable, my focus so far has been on the transactions, so I don't have a strong opinion yet. It could indeed be that the logs bloom per receipt indeed doesn't make sense, and that those blooms should not be computed anymore for new receipts. If that is the case, I'd rather see them removed for all new blocks, instead of only for a single transaction type. Receipts / logs are not signed, their format could be determined by the spec-fork of the block that holds the corresponding `receipts_root`, and they do not carry state across blocks, so it might be relatively straightforward to say, starting from the fork that changes receipts to SSZ, all receipts simply don't have that field anymore.

In praxis, I think that it should be possible to build a light client on a 2$ embedded system (64 MHz — 512 KB flash — 64 KB RAM). If the logs are guaranteed to never exceed those 64 KB RAM, it's alright to just search them, I guess. Otherwise, the bloom may be more efficient.

Furthermore, I wonder if it is easier to create a proof that a server did not withhold any transactions from you that match your bloom query. Would have to analyze.

**etan_status** 13:08
and, also, as a transition period, it could be made so that the field is simply not present in the SSZ representation of the receipt, but still gets synthesized on JSON-RPC API for a while to have a sane deprecation process

**etan_status** 13:10
Anyhow, have tracked it as part of EIP-6466 (receipts), to not forget: https://ethereum-magicians.org/t/eip-6466-ssz-receipts-root/12884

**etan_status** 13:25
As for tomorrow's SSZ breakout call: https://github.com/ethereum/pm/issues/727

I have updated EIP-6404 with thorough measurements for SSZ Union vs Normalized Transaction representations
– Discussion: https://ethereum-magicians.org/t/eip-6404-ssz-transactions-root/12783/17
– Measurements: https://eips.ethereum.org/EIPS/eip-6404#test-cases
– For EVM and zk circuits, I have included a section about the verifier complexity, lacked the time / experience to accurately measure them. 
– There is .c and .py code underneath the complexity / embedded section of the measurements. The .c code uses as little abstractions as possible.

**ryanleeschneider** 14:38
Ah I wasn’t aware of -6466 that does seem like a cleaner place to make the change if it happens.

**draganrakita** 15:33
When eip-2718/eip2730 was first introduced there was a talk that new transactions will be in ssz format but it was decided iirc that it was easier to continue to use rlp. Now same story is with blooms, i would like if they are removed from all receipts but that would potentially break some compatibility, a alternative is to remove it where we can and with introduction of new tx this seems like a good place to start. It is more question if clients align with notion that we want to remove receipt blooms or how useful it is.

**sky.cactus** 15:37
It is easier to add a bloom field later than it is to remove it later!

**sky.cactus** 15:37
Start with the absolute minimum, and then add later if there is demand for it.

**etan_status** 20:10
Not sure re compatibility. The change will break the `receipts_root` format from MPT to SSZ already, so using this as a chance to also kill the per-receipt bloom would be feasible. It could still be exposed on JSON-RPC for a deprecation period, just couldn't use it in proofs. As of now, there is no JSON-RPC endpoint to obtain a receipts proof, don't see the problem with just killing it, if there is no use case for it


### 2023-03-01

**draganrakita** 12:17
That is very true (for compatibility i was mostly thinking about jsonrpc)

**etan_status** 14:00
https://github.com/ethereum/pm/issues/727
SSZ breakout call in ~1hr

**roberto.bayardo** 16:12
Couldn't make the break out call, traveling to Eth Denver. Will catch up from the notes.

**etan_status** 16:20
https://hackmd.io/y1MCA5Q-R4eMVyOBHiRH7Q
<@543900561460822016> have created the meta document, as discussed in the call


### 2023-03-02

**timbeiko** 23:57
Recording of the call here: https://youtu.be/Nl7iwAcqekY


### 2023-03-07

**timbeiko** 16:28
FYI, we discussed the SSZ proposal on the 4844 call today. It'd be ideal if by the next ACDE (Mar 16), we could make a decision about the best path forward for the transaction formats. Not sure if this requires another SSZ breakout, but at the very least all the EL teams should try and review the docs linked by Etan above so we can have an informed discussion on ACDE 🙂 cc: <@&836981603216654336> <@&652918665943056397> <@&688101493978562687>

**etan_status** 21:08
OK, I will clean up the specs by Thursday, so that everyone has a full week to review.

**timbeiko** 22:58
Thank you!


### 2023-03-09

**etan_status** 12:52
There is a discussion about EIP-6404 happening in <#595701195843174434>

**etan_status** 13:08
– EIP-6404 (transactions): Removed the redundant `chain_id` entry, it is already mixed into tx signatures, so is not needed to make `transactions_root` globally unique
– EIP-6466 (receipts): Flattened the receipt structure to avoid unnecessary nesting. Added `cumulative_data_gas_used`.
– EIP-6465 (withdrawals): Cleanups


### 2023-05-01

**lightclient** 17:04
one idea to avoid going full 6404 but still getting benefit of ssz - the value added to the MPT is `BLOB_TX_TYPE || hash_tree_root(SignedBlobTx)`. That value is keccak’d and put in the trie. It lets L2s prove to specific parts of the tx without needing the entire tx and doesn’t require we come up with ssz format for all other tx types now

**g11tech** 17:11
this could work


### 2023-05-18

**etan_status** 14:56
sorry, just saw this; yes, that was the idea here: https://github.com/ethereum/EIPs/pull/6948
but now with RLP not necessary anymore

**etan_status** 14:56
https://eips.ethereum.org/EIPS/eip-6493#ssz-transaction-schema
> When representing such a transaction as part of the execution block header’s txs-root Merkle-Patricia Trie, this unique transaction identifier is embedded instead of the transaction’s raw network representation.

**etan_status** 14:57
(minus the `BLOB_TX_TYPE` prefix)


### 2023-06-15

**timbeiko** 22:17
Dedaub just shared a final draft for their impact analysis on EIPs-6404 and 6466: https://docs.google.com/document/d/1p-1VvOGwI5GHkwaGMzJYDL7Affofm6rVLa6cvnmoqGI/edit 

cc: <@881905303011086387>

**etan_status** 22:27
Wow, that's awesome and thorough, and most importantly also independent of whatever specific format details we end up going with!
Will still have to go through it in detail, but first impression is 🔥

**etan_status** 22:28
One aspect about impact would also be, how correlated it is to impact of verkle for state trie. I think it could align conceptually to do both the state (to verkle) and other tries (to SSZ) in the same fork


### 2023-06-20

**timbeiko** 14:30
Interesting 🤔 !

**etan_status** 22:09
I had an idea that would allow to reap benefits of _both_ normalized and union TX formats, and could also allow introduction of SSZ transaction types without conversion step.

– Forget how `Optional` and `Union` work in SSZ for now, they are not used in production yet.

– Add new SSZ type, `PartialContainer` (or whatever name).
   1. Serialization: 
       – `BitVector`/`BitList` at start, indicating what fields are defined. e.g., 8 bytes, or 16, or variable.
       – For each 0, simply skip the field, do not emit anything.
       – For each 1, encode the field normally. With the usual varlen vs fixedlen shenanigans.
       – Entire `PartialContainer` is always treated varlen, if embedded in outer structures.
   2. Merkleization: 
       – At the top, mix that `BitVector`/`BitList` in, similar to `List` `__len__`.
       – For each 0, merkleize as a 0. This way, if fields are added in the future, existing hash_tree_roots remain same!!
       – For each 1, merkleize regularly. Note that each field is always merkleized at the exact same location in the tree, regardless of presence/absence of others.
   
– `Transaction` would be a `PartialContainer`, with the `BitVector`/`BitList` indicating what fields are present.
– During consensus/payload validation, enforce that only certain combinations are allowed, and unknown bits are rejected.
– A smart contract can become futureproof! If it only cares about from/to/value, it will magically be compatible with all future tx types.

To avoid conversion on newPayload/getPayload, we would have to add two fields:
– `from` — 20 bytes `ExecutionAddress`. This way, legacy RLP based transactions can be processed by smart contracts / light clients the same way as SSZ based transactions. During newPayload, add a check that `from` matches `ecrecover`. 
– `contract_destination` — 20 bytes `ExecutionAddress` for CREATE transactions. This way, clients do not require `from` + RLP + keccak to compute it.

If this sounds good, will spec it out.

**etan_status** 22:11
Regarding the last point, in SSZ transaction formats, we would essentially include `from` and `contract_destination` and sign over them. While the two fields would be computed for RLP transactions on `engine_getPayload` , and verified on `engine_newPayload`


### 2023-06-21

**lightclient** 16:03
Okay this is a cool idea. I think if you could post a tree diagram of the scheme it would be much simpler to reason about!  One note, a benefit of the union type is that it is very simple and that isn't exactly conferred to this.

> allow introduction of SSZ transaction types without conversion step
i don't understand this, we still need to compute the sig hash which means we need to convert it to rlp yeah?


### 2023-06-22

**etan_status** 20:39
Yeah, I mean, for SSZ transactions, this scheme would allow embedding the signed transaction as is, without converting. 
While the current EIP-6404 approach performs conversions on all transactions, even SSZ ones

**etan_status** 20:40
PartialContainer should be simple as well, if not even simpler, as implementations already know how to serialize containers. Will give it a shot though in remerkleable.

**etan_status** 20:42
The serialization of this scheme is actually equivalent to the union, except it has a bitmask at the start instead of a type number.
For merkleization, the scheme ensures that common fields are colocated regardless of type number. 
Meaning, consuming merkle proofs no longer requires a giant switch statement to cover the various tree shapes, which is good for simple ZK schemes as well


### 2023-08-16

**etan_status** 22:20
_finally_ got to do the diagram 🙂

The `active_fields` is a bitmask that indicates what fields are being used.
– When a field becomes optional later, existing transactions still serialize / merkleize the same.
– When a new field is added, existing transactions still serialize / merkleize the same.

Serialization is similar to the SSZ Union, except with bitmask at start instead of an enum tag.
Merkleization ensures that common fields always end up having the same generalized index.

I have created https://eth-light.xyz (use a laptop, not mobile-friendly) to compare RLP vs `PartialContainer` based SSZ approach.
Can inspect RLP and SSZ serialization, size given on the SSZ button reflects the Snappy framed compression of the SSZ data.
[attachment: image.png]

**etan_status** 22:22
If this looks good, next step will be to update the EIPs. They are a bit out of date and don't include the `PartialContainer` stuff yet


### 2023-08-17

**__flcl** 07:17
How can SSZ be 50% less in size for relatively large transactions?

**etan_status** 07:59
SSZ is typically "Snappy framed" compressed, on the network and in the database. It is a compression that is designed to be fast, and it tends to work quite well with practical use cases. I suspect that the large number of zero bytes in real transactions in `access_list` and `input` fields are the ones pushing this in favor of SSZ.

**etan_status** 23:22
SSZ `PartialContainer` spec: https://github.com/ethereum/EIPs/pull/7495


### 2023-08-21

**etan_status** 14:44
SSZ `SignedTransaction` spec (based on `PartialContainer`): https://github.com/ethereum/EIPs/pull/7509


### 2023-08-22

**potuz** 02:50
Why is this an EIP if the ssz spec is in consensus?

**etan_status** 10:34
Just to have everything in one place. Plus, it's not possible to refer to PRs from EIPs.

**potuz** 10:40
It would be very weird to have specified some parts of SSZ in the CL specs and some others in an EIP, will you move all of the previous ssz spec to the EIP repo then?

**etan_status** 10:46
No, EIPs are allowed to link to CL specs. So, once we agree on an approach for representing transactions/receipts, I will open a matching PR to the SSZ specs in CL repo, and also extend the `remerkleable` implementation and provide tests. Until that agreement is reached, I think it's easier to have all the ideas in one place.

Likewise, EIP-4895 also defines some ideas that affect CL specs. The approach was similar, first to create the EIP with the idea, then materialize a matching spec in CL repo and extend with tests.

**etan_status** 10:46
It's just open PRs that can't be linked (there is a validator during CI that checks all the links)

**etan_status** 10:47
Your concern is only about the 7495, right?

**etan_status** 10:58
Have put this concern here as well, ultimately it is something that affects both consensus and execution, so having the specs of the SSZ extension in both places is probably alright. https://ethereum-magicians.org/t/eip-7495-ssz-partialcontainer/15476/5

**etan_status** 11:01
https://github.com/ethereum/EIPs/pull/7509/files
You can see here, in 6493 I'd like to refer to the `PartialContainer`. It can't be referenced until it exists somewhere (either as a draft EIP, or as a merged consensus-specs PR). For consensus-specs PRs, it seems they only get merged once people are sure that they want them. While for EIPs, it is common for them to describe an idea that is still under discussion. Anyway, if a maintainer has a strong preference, I'm fine moving it wherever they want. Until then, I guess leaving it in the EIPs repo is alright.

**etan_status** 22:16
Added merkleization / serialization remerkleable implementation to https://github.com/ethereum/EIPs/pull/7495/files. 
Also extended https://eth-light.xyz with copy buttons for comparison.
Proper test cases still tbd, but so far both the remerkleable and the Nim implementation produce same serialization and same root hash 🙂

– If we decide to go with the `PartialContainer`, order would be (1) EIP > (2) update remerkleable > (3) update consensus-specs to use latest remerkleable > (4) extend consensus-specs with spec + tests.
– If we don't decide to go with the `PartialContainer` (or until we know what we want), it will remain just a draft EIP.


### 2023-08-28

**etan_status** 13:15
Have the receipts now as well on https://eth-light.xyz, also based on SSZ `PartialContainer`. The Snappy compression works even better there, likely because of the logs Bloom 🙂 Specs still wip

**etan_status** 22:33
Updated https://eips.ethereum.org/EIPS/eip-6493 to use the SSZ `PartialContainer` (https://eips.ethereum.org/EIPS/eip-7495)

This is compatible with the previous version, but further restricts the definitions from generic SSZ containers to ones where common fields are assigned the same SSZ generalized indices, hence having improved merkleization properties (simpler verifiers).

Furthermore, https://eth-light.xyz has a showcase to inspect the proposed SSZ representation for any given transaction.
`"https://eth-light.xyz/tx/" + txHash + "#ssz"`   (use `#receipt/ssz` suffix for receipt / receipt spec not yet updated)


### 2023-08-29

**etan_status** 22:47
Updated https://eips.ethereum.org/EIPS/eip-6493 
– Python implementation to do the RLP --> SSZ conversion (Backwards compatibility section)
– `Receipt` spec


### 2023-08-30

**etan_status** 15:01
Updated https://eips.ethereum.org/EIPS/eip-6493
– Networking section to define how SSZ transactions / receipts are being exchanged on devp2p.
– `PooledTransaction` wrapper to fully allow transitioning blob transactions to SSZ, including the blobs payloads.
– `NewPooledTransactionHashes` backwards-compatible change to allow clients to filter SSZ transactions based on blobs being present.

**etan_status** 21:02
Updated https://eips.ethereum.org/EIPS/eip-6404 and https://eips.ethereum.org/EIPS/eip-6466
– Both are now based on EIP-6493 `SignedTransaction` / `Receipt`

Updated https://eips.ethereum.org/EIPS/eip-6465
– Added typed withdrawal envelope to support exchange of SSZ `Withdrawal`; this is the same mechanism as defined in EIP-6493 / EIP-2718
– Reusing the consensus `Withdrawal` here instead of creating a `PartialContainer` wrapper, as this type doesn't seem to be as much in flux as transactions / receipts. But we could of course also decide to go the `PartialContainer` route here as well.

Updated https://eth-light.xyz
– There is now a list of all the SSZ EIPs on the landing page

That completes the spec work for now (pending polish / tests)! 
– All the EIPs are now updated to the latest `PartialContainer` approach.
– Networking specs have been included; this means, SSZ transactions are supported in the mempool as well, instead of solely being a post-block-inclusion representaiton.
– Live demo is available via https://eth-light.xyz for latest blocks; can also pass txhash via URL to inspect a specific Mainnet transaction
– Reviews welcome ❤️


### 2023-08-31

**etan_status** 08:15
btw, accounts in the state have a storage root that is also an MPT 😉 should we also migrate that one to SSZ with verkle? 🥲

**etan_status** 08:16
so, verkle stem and then the inner part transition to SSZ?

**etan_status** 10:37
https://github.com/ethereum/pm/issues/850#issuecomment-1700785320
will be on ACDE today to answer initial questions and raise some awareness of the SSZ progress


### 2023-09-01

**etan_status** 15:21
Renamed the `PartialContainer` to `StableContainer` to highlight its stable serialization and merkleization across future forks

**etan_status** 19:10
Also simplified the specification / Python implementation of the `StableContainer` so that it no longer requires this extra `@dataclass` layer.

Subsequently, EIP-6493 also got cleaner, as `TransactionPayload`, `TransactionSignature`, `PooledTransaction` and `Receipt` can inherit from `StableContainer` directly 🙂 

None of the serialization / merkleization / semantics have changed, it's just cleaner now and easier to understand.
[attachment: image.png]
[attachment: image.png]
[attachment: image.png]


### 2023-10-02

**etan_status** 09:24
Soo, I found some more time to work on the sugar layer on top of `StableContainer` to address the type safety concerns.

```py
# `StableContainer` determines serialization / merkelization for all variants
class Foo(StableContainer[16]):
    tick: uint64              # Determines version
    a: Optional[uint32]       # No longer used in V2
    b: Optional[uint16]       # Truly optional
    c: ByteList[4]
    d: Optional[ByteList[4]]  # Added with V2

class FooV1(StableVariant[Foo]):
    tick: uint64
    a: uint32  # Required in V1
    b: Optional[uint16]
    c: ByteList[4]

class FooV2(StableVariant[Foo]):
    tick: uint64
    b: Optional[uint16]
    d: ByteList[4]  # Re-ordering in `StableVariant` possible (sugar)
    c: ByteList[4]

class AnyFoo(OneOf[FooV1, FooV2]):
    @classmethod
    def determine_variant(cls, value: Foo, v2_tick: uint64) -> Type[StableVariant]:
        if value.tick >= v2_tick:
            return FooV2
        return FooV1
```

and, usage:

```py
value = FooV1(tick=64, a=32, b=None, c=ByteList[4]([0x42]))
encoded = value.encode_bytes()
assert encoded == bytes.fromhex("0b004000000000000000200000001000000042")

decoded = AnyFoo.decode_bytes(expected_bytes, v2_tick=42)
assert decoded == value

try:
    decoded_2 = AnyFoo.decode_bytes(expected_bytes, v2_tick=1337)
    assert False
except:
    assert True
```

Idea being, that the `StableVariant` all serialize according to the same forward and backward compatible serialization / merkleization scheme of the `StableContainer`.

Use case would be to distinguish `BlobTransaction` from `BasicTransaction`, or in consensus side could be used to share serialization / merkleization across consensus spec forks, e.g., for staking pools, so that their proofs whether a validator got slashed still work even if we add some more totally unrelated fields to `BeaconState` in the future.

**etan_status** 09:31
Because `StableVariant` always serializes/merkleizes as the underlying `StableContainer`, also becomes possible to do re-orderings of fields (within the variant)

**etan_status** 09:35
Will try to build https://notes.ethereum.org/@vbuterin/transaction_ssz_refactoring based on `StableVariant` as well, to see if it feels clunky. 
The typing overhead is the definition of the `StableContainer` that determines the field order and total number of fields available in the future.


### 2023-10-29

**etan_status** 18:08
Bumped EIP-6493 with type safety support using `Variant[S]`:

- https://github.com/ethereum/EIPs/pull/7939/files

See discussion: https://ethereum-magicians.org/t/eip-7495-ssz-stablecontainer/15476/17


### 2023-11-22

**etan_status** 17:37
EIPs updated:
1. https://eips.ethereum.org/EIPS/eip-7495 `StableContainer`
2. https://eips.ethereum.org/EIPS/eip-6493 SSZ `SignedTransaction`/`PooledTransaction`/`Receipt`
3. https://eips.ethereum.org/EIPS/eip-6404 `transactions_root`
4. https://eips.ethereum.org/EIPS/eip-6466 `receipts_root`
5. https://eips.ethereum.org/EIPS/eip-6465 `withdrawals_root`
Demo: https://eth-light.xyz (use Desktop browser, not mobile)

Vitalik's original writeup: https://notes.ethereum.org/@vbuterin/transaction_ssz_refactoring

Notably, the EIPs mainly touch on the "Undecided" parts of the writeup:
– Also move receipts to SSZ: yes
– Temporarily keep an MTP: no https://discord.com/channels/595666850260713488/779922457631916064/1119027814050582629
– Serialization/Merkleization: `StableContainer` - Validating JSON-RPC / ZK clients won't require periodic SW updates for unrelated changes (common fields: stable gindex)
– Eip2930 transaction support: yes
– Ban pre-SSZ transactions: no


### 2024-02-14

**etan_status** 16:25
I have created a document explaining the current state of light clients, and what could be reasonable to include with Electra: https://hackmd.io/@etan-status/electra-lc


### 2024-04-16

**etan_status** 10:06
In EIP-6493, for EL only `StableContainer` is exchanged on the network, while the individual `Variant` are used for type safety within implementations.

For consensus data structures, the fork schedule determines which `Variant` is valid at any given time, e.g., there is only a single `BeaconState` variant valid for any given network topic. That's why I've promoted `Variant` to not be just for internal use, but also be exchangable over the network. 

So, in https://eips.ethereum.org/EIPS/eip-7495, now:
- `StableContainer`: forward-compatible merkleization and serialization
- `Variant`: forward-compatible merkleization (same as `StableContainer`), but compact type dependent serialization (similar to `Container`)

This enables to also use `StableContainer` in consensus without serialization overhead: https://github.com/ethereum/EIPs/pull/8439/files
Transitioning consensus data structures to forward-compatible merkleization is good for applications that consume consensus merkle proofs, e.g., decentralized staking pools

**etan_status** 10:07
https://github.com/protolambda/remerkleable/pull/22
also submitted python impl and tests to remerkleable


### 2024-12-20

**timbeiko** 17:57
<@881905303011086387> should we combine this channel with <#1295427781722898505> ?


### 2025-01-06

**etan_status** 10:08
hey, wondering about the best way. All of SSZ / typed-transactions / light-clients / log-reform are kinda one bucket, and some form of consolidation would probably help.
Right now, I think a cross-layer "purified-web3" would stick best, as all of it sort of relates to the notion of a trust-minimized / decrapified web3 API.
The canonical site right now is https://purified-web3.box with the latest activity on the linked Telegram. It would be great to have a working Telegram <-> Discord bridge for better visibility!
I'm not sure if we need separate <#1295427781722898505> , <#779922457631916064> and <#595701319793377299> at this stage. Maybe <#595701319793377299> could remain its own thing, given its CL focus, but the rest can prob be merged.


### 2025-01-07

**timbeiko** 17:40
Thanks, <@881905303011086387>! I think I'd keep <#1295427781722898505> and <#595701319793377299> for now, and move this one to the graveyard 👍

