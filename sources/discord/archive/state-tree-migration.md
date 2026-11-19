# #state-tree-migration

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2021-03-26

**pipermerriam** 00:16
Here's the proposed scheme for the unified verkle trie: https://ethereum-magicians.org/t/proposed-verkle-tree-scheme-for-ethereum-state/5805

**.vbuterin** 00:16
Hullo all!

**pipermerriam** 19:51
I *think* that with this updated schema we'll be well positioned for upgrading the state network such that:

- State access becomes an O(1) operation
- More efficient storage layout with nodes in the network storing a contiguous "chunk" of the state trie
- **MAYBE** the network might be able to support "sync" as a supported use case.

**jason.carver** 20:24
Hm, not clear whether we should be talking in here or on EM, so I guess I'll repeat myself:
Doing this probably means disabling `selfdestruct` which I'm 👌 with

**.vbuterin** 20:53
*technically* there's a way to keep selfdestruct while doing this, but it's dumb and we should just disable selfdestruct

**.vbuterin** 20:54
The way to keep self-destruct is to have a "number of times selfdestructed" counter as part of the header, and stick that into the hash that computes storage keys

**.vbuterin** 20:55
It's horrible because it means there's no longer a clean map of (address, storage_key) -> tree path


### 2021-03-27

**0xsadcat** 08:25
I may be missing something, but the selfdestruct main performance problem is with deleting unbounded number of storage slots, not code, so selfdestruct would be fine if it leaves storage alone, and only deletes code?
I know people that use create2 contracts as upgradeable wallets because it's cheaper than delegatecall eventually (300-400x calls iirc). removing selfdestruct altogether would potentially brick them, but leaving storage alone would actually make it a more useful pattern

**sky.cactus** 08:47
I think long term (verkle tries) we want storage to be a flat key-value store.

**sky.cactus** 08:47
The short term plan last I heard was to just remove the storage refund.

**vorot93** 12:43
first of all, selfdestruct is rather complex to implement, without *that* much to bring to the table

**.vbuterin** 12:43
> I may be missing something, but the selfdestruct main performance problem is with deleting unbounded number of storage slots, not code, so selfdestruct would be fine if it leaves storage alone, and only deletes code?

**.vbuterin** 12:44
I think doing this would lead to *more* bugs

**.vbuterin** 12:44
Becuase the behavior of a contract is a complex interaction between storage and code

**.vbuterin** 12:44
So better to either remove both or remove neither

**.vbuterin** 12:45
Oh also, another thing: if we remove code, than that takes away the ability to greatly increase code size in the future if we want to do that

**.vbuterin** 12:45
Hence the preference to just neuter the selfdestruct opcode all the way, and make it a "send all ETH" opcode

**0xsadcat** 14:12
just removing the ability - what happens if someone is currently missing for some reason and has a lot of funds that depend on the ability to upgrade code to be accessible? removing that would be a big backwards compatibility break
maybe make it so that selfdestruct replaces the first byte with 0xfe (invalid) and sets a special flag that allows overwriting the existing code?

**0xsadcat** 14:26
doesn't have to be a special flag - should be enough to set all header fields to defaults for an empty account:
https://github.com/ethereum/go-ethereum/blob/44c0bb2b44ca71790ccf8a842eccaa72619a2a02/core/vm/evm.go#L454

**vorot93** 14:36
it's only a big compatibility break for those who (ab)use selfdestruct for contract upgrades

OTOH removing it will *greatly* simplify client implementations when coupled with regenesis

**0xsadcat** 14:42
how is that abuse? it's a valid use pattern and there was no indication it's going to be removed in the future.
https://devpost.com/software/will-o-the-wisp public example

**vorot93** 14:48
I must admit I wasn't there when Ethereum launched, but my impression was that selfdestruct's purpose was to encourage cleaning up state, not provide for overwriting contract code

**0xsadcat** 14:53
the possibility was created with create2, not when selfdestruct was created, so you can blame people that proposed create2 for not blocking this use pattern I guess. unlike calls with static gas costs bricking contracts that use this can't be blamed on poorly written contracts as there was zero indication to think it could ever be taken away.
this doesn't mean selfdestruct has to actually clean storage and code, it's enough to just reset the header

**0xsadcat** 14:56
in fact if I remember correctly the possibility of upgradeable contracts was a big discussion when create2 was proposed and at the end the conclusion was that it's fine

**vorot93** 14:58
we do have special *incarnation* index in TG, but doesn't mean that it's all fine and not complicated

took weeks to months to get it working 100% correctly

one of those gotchas that any new client implementations will have to hop through - again, to very little benefit to the network

**0xsadcat** 15:03
I couldn't disagree more with 'little benefit'. what's the plan if someone appears with stuck funds after the hard fork - tell them it's their fault for not following the technical changes in every hard fork? that would make it very hard to trust ethereum.

**0xsadcat** 15:04
the issue here is not the possibility of upgradeable contracts itself but breaking backwards compatibility in a way that can brick contracts that could reasonably be assumed to keep working forever

**pipermerriam** 15:25
Brainstorming:  What if `SELFDESTRUCT` no longer cleared the state, but instead left the state in place.  We then modify `CREATE2` so that it cannot be performed if the state root for the contract is non-empty.  Then we introduce a mechanism for manually clearing the state from a "dead" contract.  Someone wishing to take advantage of the upgradable contract pattern would then be responsible for paying the gas gosts to clear out the state after a `SELFDESTRUCT` before they can put new code into place...

**pipermerriam** 15:27
(I don't love the complexity, but maybe this is a direction towards a largely backwards compatible way to remove the O(n) complexity of SELFDESTRUCT behavior.)

**vorot93** 15:32
Sometimes, you just have to do what's right, even if it means stepping on others' toes...

Pretty sure that the vast majority of contract developers are aware of the plan to kill selfdestruct

**vorot93** 15:33
We shouldn't sacrifice simplicity for the sake of few contracts imo

**0xsadcat** 15:36
found an article that proposes using upgradeable contracts as a way to store data, requiring to separately clean the state could break it. this one is more likely to be in production imo, although I don't know anyone using it.
setting headers to empty (from the verkle proposal) and nonce to 0 would save this approach too by allowing overwrites
https://medium.com/coinmonks/on-efficient-ethereum-storage-c76869591add

**Deleted User** 15:38
the main reason `CREATE2` was introduced was not for the upgradeable contracts (in fact, upgradability with `create2` does not really work well, because the storage is cleared - so you have to use `DELEGATECALL` proxy in any case), the main reason was the use in state channels (creating ephemeral contracts that can be deployed at any time by any party to the state channel, to perform on-chain adjudication)

**Deleted User** 15:40
that intended use does not depend on `SELFDESTRUCT`

**Deleted User** 15:45
it has been later discovered that `CREATE2` and `SELFDESTRUCT` could be used for a more efficient gasTokens (than `CREATE` and `SELFDESTRUCT`), which are Chi tokens. Also, some people started use the pair for so-called "wisp" pattern, to emulate the functionality where you would have code injected into the transaction, instead of deploying that code first. Wisp pattern can be made obsolete if there was a possibility of running code from tx without deployment.


### 2021-03-28

**sky.cactus** 14:44
3074 will provide an alternative option for the WISP pattern.

**sky.cactus** 14:44
Rich Transactions would as well.

**.vbuterin** 22:23
Also, the wisp pattern is crazy expensive, no? `200 * len(code)` gas for the code (that portion does not get refunded) _and you have to pay for that per transaction_

**.vbuterin** 22:23
Oh also EIP 3403 is making wisp much less viable already


### 2021-03-29

**0xsadcat** 13:04
what do you mean per transaction? that cost is only for updates, it's cheaper than delegatecall after about 300x-400x calls.


### 2021-03-31

**.vbuterin** 19:16
hmm my understanding of the pattern is that it creates the contract and then immediately self-destructs it, no?

**.vbuterin** 19:17
Or is this the other pattern where the contract itself talks to a separate contract for its storage, so you can upgrade its code by selfdestructing and replacing it?

**.vbuterin** 19:17
If so, then sure, that pattern is cheaper for calls, though it's more expensive for storage reads


### 2021-04-01

**jason.carver** 18:48
Shower thought: in order to modify the commitment mechanism (say, from MPT to verkle) we need access to the full underlying state, of course. That's fine because we haven't expired any state yet.

**jason.carver** 18:48
After we expire state, though, it becomes much more difficult. We would have to collect all the expired state (which may be hard, even outside of the protocol).

**jason.carver** 18:49
In fact, it may not be possible, because the underlying state could theoretically get permanently lost.

**.vbuterin** 18:49
I think the idea is that we would just let the older epochs work according to the old commitment mechanism

**.vbuterin** 18:49
If we can find all the older state, then we can do a hard fork to switch it over

**.vbuterin** 18:49
But if we can't, that's not a problem


### 2021-04-02

**0xsadcat** 00:28
no. the idea is to use it as a smart contract wallet, so it doesn't really need local contract storage. ie. it's a dsproxy replacement that's cheaper eventually (assuming code changes are rare)


### 2021-04-27

**.vbuterin** 00:23
I've been trying to write up a spec for the exact gas cost changes that would come for code merklization

**.vbuterin** 00:23
And one thing I discovered is that I think the current spec is a little bit suboptimal

**.vbuterin** 00:23
In that when an account is accessed, you get up to 5 random accesses into the tree as a fixed cost:

* Header
* Code chunk 1 (bytes 0...31*256)
* Code chunk 2 (bytes 31*256...31*512)
* Code chunk 3 (bytes 31*512...31*768)
* Code chunk 4 (bytes 31*768...31*1024)

**.vbuterin** 00:24
And so a call followed by a worst-case execution going into an account can trigger 1000 bytes of witness (5 random accesses) but cost only ~4000 gas (assuming 2600 for the account access + 350 per chunk)

**.vbuterin** 00:24
4 gas per byte is a little suboptimal; it would be ideal to either have 10 gas per byte, or if we are okay with less gas per byte, distribute the benefits more evenly toward average applications and not worst-case dos attacks

**.vbuterin** 00:24
Basically, ideally the header and the code would live "together"

**.vbuterin** 00:25
One idea of course is increasing the verkle width *only at the bottom* from 256 to 1024

**.vbuterin** 00:25
And fitting everything in

**.vbuterin** 00:26
though maybe we can still do some work and afford to make it 1024 everywhere... not sure


### 2021-04-28

**.vbuterin** 00:23
https://notes.ethereum.org/@vbuterin/code_chunk_gas_cost

**.vbuterin** 00:23
EIP draft

**.vbuterin** 23:14
<@!682078300234973185> thanks for the feedback!


### 2021-05-03

**.vbuterin** 17:15
https://notes.ethereum.org/@vbuterin/witness_gas_cost_2

**.vbuterin** 17:15
Here's take 2; it's harder than take 1 but more comprehensive and long-run better imo


### 2021-05-08

**phabc** 15:20
Is a reasonable guess for estimating the gas cost of accessing code just taking the `byte_size_code_accessed_by_tx / 40 * 6.25`?

Using the assumption here that chunks will be roughly 40 bytes in average.

**.vbuterin** 15:42
chunks will be 31 bytes

**.vbuterin** 15:43
The average 40 bytes is because of the fact that sometimes you'll need not just the chunk but also the Kate commitment

**.vbuterin** 15:43
And sometimes code won't cleanly access a full chunk, eg. it could jump to a place near the end of one chunk, then jump somewhere else in the middle of the next chunk, and that's 2 chunks accessed even if it's like 10 bytes between where you jumped in vs jumped out

**g11tech** 17:16
have posted a question /clarification/confusion regarding the  state verkel tree. just bringing to the notice if anyone could help in understanding.
[attachment: unknown.png]

**phabc** 18:30
Makes sense, and what's the relationship between number of chunks touched vs transaction complexity? Trying to come up with a quick heuristic to calculate the increased in cost for contract calls once we move to verkle tries.

**.vbuterin** 18:31
I once checked a uniswap tx manually and it touched something like 16 chunks as I recall

**.vbuterin** 18:31
Current code is waaaay underoptimized for witness sizes, hopefully future code will be better

**.vbuterin** 18:32
You can do it yourself, check the tx on uniswap, look at the geth trace, grab all the PCs, do some awk magic to convert them into a python list, and then do `len(set(x//31 for x in PCs))`

**.vbuterin** 18:32
It's not perfect because it misses pushdata and codecopy but it's close

**phabc** 18:37
Nice, i'll try that this week. Seems like this latest proposal is pretty polished so devs would benefit from understanding how to write witness friendly contracts early on.


### 2021-05-10

**g11tech** 17:20
[quote="vbuterin, post:1, topic:5805"]
Note that storage slots in the same size-65536 range (eg. 0…65536, 131072…196607) are all part of a single commitment;
[/quote]
So account's basic data (header + code) is chunked into 256*32 byte chunks for generating a commitment per chunk and storage chunked into 65536 * 32 bytes 
i.e. basic data's leaf is Commitment of poly that take these 256 evaluations i.e. `Commitment(P| P(w^0)=Hash(0th 32 byte)... P(w^255)=Hash(255th 32 Byes)` i.e. commitment of  some `P= 255 max degree poly in w`and storage data's leaf is  a poly which takes these 65536 valuations i.e.
 `Commitment(P| P(w^0)=Hash(0th 32 byte).... P(w^655355)= Hash (65535th 32 byte)` i.e. commitment of some `P= 65535 max degree poly in w` ?

 and rest of the commitments in the verkel tree corresponding to polys which take 256 max evaluations (hence 256 max degree) of their children.

**g11tech** 17:21
^^^^ is my interpretation of the state verkel trie correct?

**.vbuterin** 20:22
There's only degree-256 polys in this design

**.vbuterin** 20:22
There's depth-2 trees, which have 65536 max elements

**.vbuterin** 20:23
An account's header + code is a depth 2 tree


### 2021-05-11

**g11tech** 04:04
actually that was my impression till i reached the storage part where you wrote: "Note that storage slots in the same size-65536 range (eg. 0…65536, 131072…196607) are all part of a single commitment;". i guess you mean  "single sub-tree root commitment" .

**.vbuterin** 18:41
Right


### 2021-05-26

**Deleted User** 20:11
Hello everyone! I am new to Ethereum's Discord group and this is my first message 🙂 I would like to share a new result on key-value commitments that <@!799700309752152134> and I published in Asiacrypt recently (ia.cr/2020/1161).

Our commitment scheme KVaC (pronounced 'quack') allows one to commit to any number of key-value pairs and prove efficiently that a certain pair(s) is contained in the commitment. In particular, the commitment and the proofs consist of just two and three group elements respectively (in groups of unknown order like RSA/class groups). Verifying and updating proofs involves just a few group exponentiations, and so does additive updates to values.

**Deleted User** 20:12
We believe that KVaC could be a very good commitment scheme for building stateless clients. We found out that Verkle tries with Kate commitments are being considered for this purpose, so here we compare the two.

**KVaC vs KZG (Kate) commitments**

*Similarities*
- Both have very short commitments and proofs.
- Both support short multiproofs too: one can prove that the commitment contains several values with a proof whose size is the same as the one for a single value.

*Pros of KVaC*
- Kate relies on a trusted setup while KVaC doesn't (if class groups are used). In Kate, the size of trusted parameters limits the number of values that could be committed.
- KVaC is a key-value commitment, a more general primitive than vector commitments. So KVaC could enable more use-cases than Kate. 
- In KVaC, inserting new key-value pairs or updating the value of an existing pair is very efficient (just a few group operations in either case). The cost of these operations in Kate is not clear.

*Cons of KVaC*
- KVaC operates in groups of unknown order while Kate is defined in elliptic-curve groups. So group operations will be faster in Kate and the elements will be shorter. (However, verification in Kate involves pairings which tend to be expensive.)
- Commitment and proofs in Kate consist of just one group element whereas they consist of two and three group elements, respectively, in KVaC.

**Merkle Trees and Commitments**

KVaC could be used in a Merkle Tree like fashion just as Kate commitments. In other words, KVaC could be a replacement for Kate in Verkle Tries. In particular, just as proofs for different commitments could be combined in a clever way for Kate, one could also combine proofs from different KVaC commitments to produce a short proof for all the values.

**Deleted User** 20:13
Hope the main benefits of KVaC and the comparison with Kate commitments is clear. <@!799700309752152134> and I will be happy to answer any follow-up questions.


### 2021-05-28

**pipermerriam** 14:12
<@456226577798135808> I would suggest posting this type of thing somewhere like https://ethresear.ch/ with actual details/links to the official documents describing your commitment scheme.

**Deleted User** 16:43
Sure, we will post this with more details on ethresear.ch soon.


### 2021-06-02

**peter.davies** 13:58
Hi everyone, I'm currently investigating whether the possibility of implementing a prototype of verkle tries in a client would make a good <#843176491386667018> project.

From what I've read so far it seems that the overall design of verkle tries is basically agreed upon and the remaining questions are details that can be worked out as we develop a prototype or that would benefit from benchmarking with a real implementation (e.g. 256 vs 1024 degree trees).

Does this seem reasonable? Do you know if anyone is working on anything that might clash with this?

**.vbuterin** 18:59
So there is a real implementation and we're in the process of getting some "real benchmarks" at least for abstract key/value reads/writes

**.vbuterin** 19:01
Making a next step of plugging that into an ethereum client would definitely make sense!

**albusdompeldorius** 19:08
I'm trying to understand the proposal here: https://ethereum-magicians.org/t/proposed-verkle-tree-scheme-for-ethereum-state/5805

It seems that the second line here:
```
def get_basic_data_tree_key(address, i):
    assert 0 <= i < 256
    return address[:3] + hash(address + b'\x00')[:27] + 
i.to_bytes(2, 'big')
```
should really be

```assert 0 <= i < 65536```

or am I misunderstanding something?

**.vbuterin** 19:09
Aaah yes it should be

**.vbuterin** 19:09
You are right

**.vbuterin** 19:09
So one thing that we are thinking right now is whether to do width=8 or width=10. If we do width=10, then we don't need these depth-2 subtrees, as 32 * 1024 is big enough to fit a full header and code and a few subtrees

**.vbuterin** 19:10
Also, even if we do width=8, there's a chance we may want to move to a depth-1 subtree model where the code is still split across a few pieces

**peter.davies** 19:25
I presume you are referring to https://github.com/ethereum/research/tree/master/verkle_trie

**lightclient** 19:33
<@!243183686562873344> there is also https://github.com/gballet/go-verkle and https://github.com/crate-crypto/rust-verkle

**hugo_delacruz** 19:51
sharing this here : https://notes.ethereum.org/@ipsilon/code-chunk-cost-analysis
this is an analysis of the impact  of charging 350/330 gas for accessing individual code chunks, the analysis shows the increase in block level, and also in transaction level for the most gas-consuming contracts. there is also a relevant conversation on the <#706868829900505180> channel


### 2021-06-03

**gballet** 10:05
There is already a full team working on every one of these topics, including the plug into geth. I don't think it's a good target for apprenticeship, but if you want to proceed anyway with another client, we are happy with providing pointers.

**albusdompeldorius** 12:27
I have one question regarding KZG-commitments. If C is a commitment to a vector v, and v' is an updated vector where some of the elements of v are changed, I presume it is possible to compute an updated commitment C' of v', just by knowing C and the old and new values of the updated elements? And this property is necessary for making witness size much smaller for Verkle tries than for Merkle tries, right?

**.vbuterin** 12:47
yes, you can do that

**.vbuterin** 12:47
I don't think that property is necessary for making *witness size smaller*

**.vbuterin** 12:47
But it definitely is very useful for making witness updating time faster

**.vbuterin** 12:48
Ah actually, sorry, the property is necessary for making witness size smaller, if the function of the witness includes proving the new state root after a series of updates

**albusdompeldorius** 12:54
Yeah, verifying the new state root was what I had in mind. I suppose this property follows directly from the linearity of KZG-commitments: to compute C' you just add the commitment of v' - v to C, right?

**peter.davies** 13:13
Yeah, you can add commitments, `[a_0, a_1, ..., a_n]` + `[b_0, b_1, ..., b_n]` = `[a_0 + b_0, a_1 + b_1, ..., a_n + b_n]`.

**.vbuterin** 16:11
Yep!


### 2021-06-04

**trent_vanepps** 14:39
https://twitter.com/gballet/status/1400815481569923075

**trent_vanepps** 14:39
https://www.youtube.com/watch?v=tk89ZcwMgQc

**trent_vanepps** 14:39
from <@!353136597522448385> 🙂


### 2021-06-08

**.vbuterin** 19:16
I adjusted  the Verkle tree spec and my proposed gas cost change EIP:

**.vbuterin** 19:17
https://ethereum-magicians.org/t/proposed-verkle-tree-scheme-for-ethereum-state/5805

**.vbuterin** 19:17
https://notes.ethereum.org/4BPLDyGnQ0WY12kVbOuvxw

**.vbuterin** 19:17
New highlights:

**.vbuterin** 19:18
* Width 8
* Bottom layer is now a single layer of commitments, so the tree structure is a clean tree-of-commitments
* Gas costs per code chunk reduced from 350 to 200 (or 175 if pre-declared)
* Header, 64 storage slots and 128 code chunks are all packed into one subtree, so small contracts get *very* favorable gas treatment


### 2021-06-16

**peter.davies** 11:15
I think there is a DOS attack if you don't implement extension nodes in the trie. Using a cycle finding algorithm, even a not particularly well funded adversary can create two accounts whose hashes (as used in the trie) have a large common prefix (100 bits cost approx $10). Anyone who wants a witness for an account with a collision that bad has to resolve 13 verkle nodes rather than 4.

**kevaundray** 12:00
Do you mean that it is easy to find H1= H(account1) and H2=H(account2) such that H1 and H2 share their first 100 bits, for only $10? 

Where H is Sha256

**peter.davies** 12:06
Yes, using a cycling finding algorithm you can find a n bit prefix collision in 2^(n/2) hashes (this is the birthday bound). It was estimated that for addresses (which require 2^(160/2) = 2^80 hashes) would cost an adversary $10Bil. Based on that I did the division and estimated 2^50 hashes would cost about $10.

**peter.davies** 12:08
The $10 estimate is only accurate to about an order of magnitude. See https://eips.ethereum.org/EIPS/eip-3607.

**kevaundray** 12:18
Oh, I’ll give this a read when I get on my laptop.

Correct me if I’m wrong, but since the accounts are hashed using Sha256, even if you find 80 bits to be the same in both accounts, it would not matter?

**kevaundray** 12:21
So the security of the trie is reduced to finding 100 bits collision in sha or 160 bit collision in the account I think. (I only skimmed the document, so I could be missing something)

**peter.davies** 12:27
The cost of generating a collision is the square root of the cost of finding a preimage. To steal your 160 bit address account requires 2^160 hashes (infeasible), but to generate two accounts with the same address costs 2^80 hashes (feasible, bitcoin has done 2^90 hashes). You can do nasty tricks if you generate a smart contract whose address you also have the private key for (see https://eips.ethereum.org/EIPS/eip-3607).

**peter.davies** 12:28
My attack was that a long common prefix allows an adversary to make trie access expensive (if the trie doesn't have extension nodes).

**kevaundray** 12:50
Right yep, I understood this point.

The part I think where I am misunderstanding is how this applies if everything is hashed using sha256 before entering the trie.

So if you were to find two Ethereum addresses that were the same except for 1 bit, once you hashed it using sha256 for the trie, it wouldn’t matter right? We’d use the hash as the key

**kevaundray** 12:54
Where I would agree, is if the account was being used directly in the trie as a key. So I think your attack would be applicable if you managed to find a full collision of the account, which would allow you to update the key.

Btw I don’t know much about Ethereum, so take what I say with a massive grain of salt 😅


### 2021-06-18

**.vbuterin** 00:24
Yeah, I already took this into account in my gas cost estimates

**.vbuterin** 00:25
I guess if we wanted to get better upper bounds we could always just implement extension nodes

**.vbuterin** 00:26
But it's not strictly necessary


### 2021-06-28

**pipermerriam** 17:41
Does <@&688101493978562687> have anyone working on a verkle trie implementation?  Are you planning to leverage one of the existing implementations that is already underway?  I'm posing this as a potential apprenticeship program project for the <@&652918665943056397> client and I'm curious if erigon is interested in being included in this, but I think it only makes sense if nobody is already working on it and you don't have an established plan already in place.

**mandrigin** 20:24
I don’t think we do, <@456226577798135808> can correct me, but I think we are interested in leveraging existing tools and codebase


### 2021-06-30

**yperbasis** 16:42
Isn't trusted setup required for KZG/Kate commitments a big issue? Wouldn't bulletproof commitments be preferable for the Verkle tree?

**.vbuterin** 19:47
We're increasingly looking at bulletproofs actually

**.vbuterin** 19:47
The main impetus was not so much the trusted setup (a trusted setup of size 256 can easily be scaled to many thousands of participants, so we don't need to worry much about it)

**.vbuterin** 19:47
Rather, it was efficiency

**.vbuterin** 19:48
EC operation efficiency (looks like it can be much faster on non-pairing-friendly curves), and also data efficiency (32 byte commitments instead of 48 byte)


### 2021-07-01

**potuz** 22:10
Could you elaborate on this please? My reading of the last part of that message is that there are curves that satisfy:
1) there's some inconvenient to compute pairings either with their Jacobian or any other.
2) it is much faster to compute the group operation on these curves.
3) the complexity of computing logarithm is still hard (sorry for the lack of terminology, not from this field).
2 and 3 at the same time sound surprising to me.

**.vbuterin** 22:47
BLS-12-381 is 384 bit, non pairing friendly curves can be 256 bit, and also optimize for having fancy endomorphisms

**.vbuterin** 22:47
So non pairing friendly curves can be much faster

**potuz** 23:02
Oh thanks! Alright I believe that smaller field of definition would make computations faster without breaking difficulty in computing logarithms. But what does "non-pairing friendly curves" mean? Wildly guessing  that their Jacobian is complicated and it's computationally hard to compute pairings?

**.vbuterin** 23:04
The lowest `d` such that `(p**d-1) % q = 0` is insanely high, so the F_p elements would have size 2**200 or something like that


### 2021-07-02

**potuz** 15:34
Right, Thank you


### 2021-07-03

**ogenev** 10:55
Is anyone from <@&688090867927482525> working on code verkleization implementation?

**gballet** 11:05
Yes

**ogenev** 11:22
I'm also considering working on this implementation. If we have a simple poc implemented, it will be also useful to benchmark code chunks tracking and analyzing the new gas cost schedule. If I can join somehow on this, please let me know, I would love to try to help.


### 2021-08-06

**pipermerriam** 16:37
trying to do a small write-up on stateless.  one of the things that it appears we get from verkle tries is straight forward gas metering for total witness size.  My understanding is that this side-steps a difficulty that was present if we were to try to do this with the hexary patricia trie.  That difficulty is that it would require some deeper level of trie/database awareness under the hexary patricia trie model since proofs are a bit messier, involving some unknown number of sibling merkle trie nodes for each access, resulting in the gas schedule being harder to predict and reason about.  Does this sound correct?


### 2021-08-09

**.vbuterin** 07:25
The Verkle tree EIP has a gas cost scheme that still charges a fixed cost per branch and per chunk, so it doesn't require literal byte by byte awareness

**.vbuterin** 07:25
But it definitely is much easier to actually implement the scheme

**.vbuterin** 07:26
The fact that we are going down to a single layer tree really helped a lot in making that simpler

**.vbuterin** 07:26
The problem with making gas metering more closely based on witness properties today is that there are so many special cases

**.vbuterin** 07:27
And yes, sibling nodes having variable sizes is definitely one of those special cases


### 2021-08-11

**hugo_delacruz** 00:13
We've just published a document describing a Code Merkleization implementation in geth, including code proof generation and verification (using FastSSZ), and an analysis of proof sizes for different proof implementations on ~1M mainnet blocks. It also has a description of how a similar experiment could be done verkle trees: 

https://notes.ethereum.org/@ipsilon/code-merkleization-implementation-analysis


### 2021-08-13

**.vbuterin** 01:24
Intersting!

**.vbuterin** 01:24
I do think that realistically, if we're going anywhere at all we're going verkle at this point

**.vbuterin** 01:25
The reasoning is that with some recent analyses of concrete impacts of introducing code chunk gas cost, we're already brushing up against a hard wall in terms of the tradeoff between bounding witness size and not overcharging existing applications

**.vbuterin** 01:26
A cost of 200 gas per chunk (~6.25 gas per witness byte) increases *average* gas usage by ~25%

**.vbuterin** 01:27
So anything that has more-than-negligible overhead per code chunk is outright unviable, unfortunately

**axic3354** 10:18
The implementation work by <@!425343240212971521> and <@!259648573401071617> was done Q1, before most of the verkle tree work commenced. The goal was to share the results, even if it may not be used.

I think the actual chunking implementation can be used for verkle too, but not sure if the ssz proofs can be reused in any form.

**.vbuterin** 10:18
Got it, thanks for the context!

**timbeiko** 20:24
x-post from <#688075293562503241>:

> Dedaub just published an analysis of the impact of verkle trie gas metering: https://docs.google.com/document/d/1s3qqzbkQFPcNvhzKPdnxg3MlFbv0YjK1z02SxRtdMs8/edit
> 
> I think it could be good to organize a stateless ethereum call in the next week or two for the team to present the results and answer questions. Sent them an invite for the discord 🙂


### 2021-08-17

**pipermerriam** 15:10
Vitalik, can you link to whatever the latest spec for the storage key layout in the verkle world?  I'm having trouble remembering where to look.

**pipermerriam** 15:14
Nevermind, Ithink I found it here: https://ethereum-magicians.org/t/proposed-verkle-tree-scheme-for-ethereum-state/5805


### 2021-08-23

**.vbuterin** 08:49
https://notes.ethereum.org/@vbuterin/verkle_tree_eip

**.vbuterin** 08:49
^ This is the most updated version


### 2021-08-28

**sky.cactus** 06:17
Who was the person who did the presentation on the 26% difference breakdown in the video call this morning/last night?


### 2021-08-29

**norswap** 03:00
Neville Grech (https://www.dedaub.com/about)

**sky.cactus** 03:00
Ah, they aren't in here?

**norswap** 03:01
at neville_dedaub looks like

**sky.cactus** 03:01
<@829665527491985408> Just wanted to say great work on the research and presentation the other day.  🙂


### 2021-08-30

**neville_dedaub** 07:35
Thanks! Glad you enjoyed it.


### 2021-09-03

**albusdompeldorius** 07:44
I'm reading the Verkle Trie proto-EIP, and wonder why `MAIN_STORAGE_OFFSET` is set to `256**31` and not `256**32`. It seems that even the maximum possible storage key, which is `256**32 - 1` would then give the tree-index `(256**32 - 1 + 256**32) // 256 = 2*256**31 - 1` which still fits, since it is less than `256**32`.


### 2021-09-04

**albusdompeldorius** 13:33
Another question: what is the `version` field in the account header used for? I can't find anything about an account version in the yellow paper. Is it a placeholder for forward compability of something?

**.vbuterin** 13:33
yeah it's a place holder

**.vbuterin** 13:34
I guess it's an arbitrary choice; the only purpose is to cleanly separate header/code from storage, and leave space for other forms of storage if we end up wanting that in the future


### 2021-09-06

**poojaranjan** 14:41
**Verkle tries for Ethereum state **with <@!555483069038198827> 
https://www.youtube.com/watch?v=RGJOQHzg3UQ


### 2021-09-08

**albusdompeldorius** 19:26
I have modified the current Verkle Trie proposal to support `SELFDESTRUCT`, in case we want to keep supporting it: https://github.com/adompeldorius/selfdestruct-analysis/blob/main/verkle_trie_with_selfdestruct_eip.md

**albusdompeldorius** 19:26
This is done by adding an `incarnation_number` to the account header which is first set to 0, and then incremented by one each time the contract selfdestructs. The code and storage indices are then offset by `256**33 * incarnation_number`.

**albusdompeldorius** 19:26
In addition to adding support for `SELFDESTRUCT`, I simplified the specification a bit by performing the splitting of the least significant byte of each sub-tree index with the rest as part of the function get_tree_key, instead of having `// 256` and `% 256` in multiple places.


### 2021-09-09

**norswap** 01:57
I read https://ethresear.ch/t/using-polynomial-commitments-to-replace-state-roots/7095 today but I'm not sure how it fits with verkle trees.
Do verkle trees supercede the ideas in that article? Or are they being considered for other applications?

**pietjepuk** 07:38
Did you check out the PEEPanEIP with Dankrad? He covers vector/polynomial commitments as well, including why KZG is not a great fit for  Verkle Tries. https://www.youtube.com/watch?v=RGJOQHzg3UQ

**yperbasis** 08:34
By the way, that's how <@&688101493978562687> supports resurrected contracts even now – by using incarnation numbers.

**albusdompeldorius** 08:55
Yeah, I remember now reading that in your docs. Thats probably where I got the name from. So when switching to verkle tries, this will also be how we will do it in the state trie, not only in the client db, due to the increased costs of deleting large chunks of state.

**norswap** 10:14
Not yet, but it's on my watchlist! I'm intrigued about KZG not working out

**potuz** 18:23
I don't know if you've seen this open problem by Buterin https://ethresear.ch/t/open-problem-ideal-vector-commitment/7421 which I do not know if it's still open given the claims in that thread


### 2021-09-11

**.vbuterin** 08:01
I would say it's still open; all the solutions I've seen have some kind of tradeoff

**.vbuterin** 08:01
hyperproofs have low concrete efficiency

**.vbuterin** 08:02
As do snarked hash trees, for now

**.vbuterin** 08:02
I expect that eventually, snarked hash trees will win, as arithmetic-friendly hash functions get good enough


### 2021-10-01

**vorot93** 09:07
Question about verkle and merkle tree R&D in general

Has anyone explored making an on-disk storage format and engine based on our merkle tree design?

One of the reasons for Erigon being so fast is abscence of nesting one tree in another. Other implementations (geth, OE, etc) store state as merkle-patricia tree inside LSM tree - which is a performance killer because you have to connect disparate guts of MPT all over storage engine's tree. We just have flat state (sorted map, basically) on top of our storage engine's B+Tree.

What if we all stored state as tree, but with merklization being part of storage engine directly? Like merklize LevelDB's on-disk LSM tree and store its root in block header instead of having MPT inside LSM?

**vorot93** 09:09
This will probably require writing Ethereum-specific storage engine, but the potential benefits could be huge

**pipermerriam** 13:19
I am not aware of anyone trying this. I think I agree that there are likely non trivial performance gains to be had in that direction.

**norswap** 18:08
Hey everyone!
I've implemented the basic Pedersen vector commitment scheme from https://raw.githubusercontent.com/AdamISZ/from0k2bp/master/from0k2bp.pdf
along with the zero-knowledge proof of it (so to be clear, I'm able to verify the equation at the bottom of page 8 to do a zk-proof of a series of vector).

What I'm struggling with is how can I open the vector commitment at a specific position without revealing the whole vector?
We can assume for simplicity's sake there is only one vector (though the scheme is the same as the multi-vector case)

**norswap** 18:10
i.e. if I reveal a value + its position in the vector, what do I have to compute to prove that the commitment (an EC point) matches this opening?

**kevaundray** 18:21
Assuming I understand your question, In the verkle trie, multiple times that for a given index `i` in the vector, the value is `v`, so `vector[i] = v`

**kevaundray** 18:22
We instead can view this as a polynomial which when you evaluate it at the point `i` we get `v` 

So instead of `vector[i] = v` , you can think of it as `f(i) = v`

**kevaundray** 18:25
In verkle-trie, we have a protocol which takes in a bunch of these claims `f(i) = v` and we form an aggregate polynomial `g(x)`

Iff all of the claims `f(i) = v` are correct, then we can prove that `g(z) = y` , where `z` is some random point

**kevaundray** 18:29
With this, we can use that polynomial commitment scheme on g(x) to show that g(z) = y .

The exact scheme can be seen here:

- <https://dankradfeist.de/ethereum/cryptography/2021/06/18/pcs-multiproofs.html>
- <https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/SJeZNp6au>

**norswap** 18:29
I think my question is maybe more fundamental
but let me see if I can precise

**norswap** 18:31
so if you take https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Verkle-tree-definition
the `compute_commitment_root` is responsible for computing a commitment to the children of a verkle tree node (which are themselves either serialized commitments, or the values in the case of the leafs)

this function returns an elliptic curve point, which is the dot product of the pedersen basis (a series of "nothing up my sleeve" curve points) and the vector

**norswap** 18:32
given such a commitment (i.e. an elliptic curve point), which commits to a vector of integer values
I want to prove that the value at position `x` is `y` (`vector[x] == y`)
I can divulge `x` and `y` to the verifier of course
but how does he then verify that `x` and `y` are consistent with the commitment?

**norswap** 18:35
I'll have a look at the scheme you linked, I might be missing part of the story

**kevaundray** 18:54
Oh hmm, so just like KZG, we are using IPA as a polynomial commitment scheme. 

This means that they have an algorithm which is able to verify this claim. Something like `Verify(Commitment, point, output) =? true`

The way that they both do it internally is different, for the verkle trie it does not really matter though, it just requires a homomorphic polynomial commitment scheme.

-----

I think your question is about how it is done internally in IPA/bulletproofs, I can list a way to do it, but it's not the way that is done in verkle trie, because we aggregate all of the openings.

So one way to do it is to take your vector and then interpolate it to a polynomial. This means that we have a function that when we evaluate it as `0` it gives the first element in the vector, and if we evaluate it at `x` it gives `y`. 

If you imagine that the coefficients of the interpolated polynomial are `<f_0, f_1, f_2, f_3, f_4>`, I form another vector `<1, x, x^2, x^3, x^4, x^5>` , the inner product of these two vectors would be the evaluation of the polynomial `f`

**kevaundray** 18:57
So you can use the inner product argument as a polynomial commitment scheme. 

It's not exactly how it is done in verkle tries however, since lagrange interpolation is quite expensive. We also instead aggregate all of the purported openings and open the aggregated polynomial at a random point which outputs true only if the individual openings were true

Hopefully that was somewhat clear

**norswap** 19:24
I get the general direction of the idea, but many of the connections are missing

**norswap** 19:25
perhaps the biggest of which, relatedly with what I asked about is this:
so sure you can create a polynomial and potentially commit to it
but the verifier only has an elliptic curve point commitment
how does he know that the polynomial that you're committing too matches the commitement?

**norswap** 19:27
and from the IP draft, that commitment is a simple pedersen vector commitment, not a polynomial commitement (unless it somehow doubles as one?)

**kevaundray** 19:42
- Oh good question, the verifier can make it such that if the prover commits to a different polynomial, the verification will fail with overwhelming probability, I think it's implicit in the links I posted above, by the way the verifier prepares the claim

- If we imagine a polynomial f(x) = x^2 + 6x + 7 , then if we evaluate the polynomial at a point t, we see that `f(t) = t^2 + 6t + 7` , this is the same as doing the dot product between the two vectors `<7,6,1> , <1, t, t^2>` , the inner product argument commits two vectors and proves that their inner product, so we can use it as a polynomial commitment scheme

**norswap** 19:48
mmh
do you think we could drop all the verkle-tree sophistication sophistication (including inner product, proof aggregation, etc) and focus on the pure pedersen commitment?

like how would you open the pedersen commitement at a given position?
(I feel like if all the other stuff is possible, then this should be possible too, and not that hard! perhaps it's not succint though, that's perfectly fine, I'm trying to grasp the basics)

for pedersen, the commitment is indeed pretty much exactly what you describe (the verifier sends a challenge, which is used to compute a polynomial whose factors are the member of the vector)

but I'm also pretty sure that asking the evaluation of the polynomial at `x = index` doesn't return the value of the vector at that index

**kevaundray** 19:59
Yep sure, so in the IPA you commit to two vectors and proves that their inner product is some value.

ie given <a, b, c> and <d, e, f> , the inner product argument allows the prover to commit to both vectors and prove that a * d + b * e + c * f = some_value.

- Let's say the vector is [x, y, z] . There is a polynomial which has the following evaluations `f(0) = x, f(1) = y, f(2) = z` . You can use an algorithm to figure out this polynomial

- Lets say that the coefficients of this polynomial is `<f_0, f_1, f_2>` , then you can take the two vectors `<f_0, f_1, f_2>` ,  `<2^0, 2^1, 2^2>` and put it into your IPA algorithm and the verification will only pass, if `some_value` is equal to `z`

**kevaundray** 20:01
I guess the main point, is that you can view a polynomial evaluation in coefficient form as the inner product of the coefficients of the polynomial and the evaluation points to increasing powers

**norswap** 20:03
this feels like going in circles 😅

**kevaundray** 20:03
I think maybe the confusing part of the scheme is that the evaluation point is a random point, this is mainly because we use IPA as a sub-protocol

**kevaundray** 20:03
sorry 😄

**norswap** 20:03
you're not relating this to the pedersen commitment, which **is the only thing the verifier has**

**norswap** 20:03
I appreciate the effort!

**kevaundray** 20:04
The verifier should also have the purported output and the input

**norswap** 20:04
so sure you can commit to polynomials etc, but how do you convince the verifier that this polynomial is the one that matches the vector for which it has a commitment?

**norswap** 20:04
right, it has that

**norswap** 20:05
but if you send him, input, output and commitment to polynomial (+ proof that polynomial(input) = output)
that still doesn't tell him that the output is something that lives in the vector that he has a commitement to

**norswap** 20:06
like the pedersen commitment needs to intervene somewhere in the proof, or it's all disconnected

**norswap** 20:06
it's like trying to do a merkle proof without using the merkle root

**norswap** 20:12
do you have a ref/link on the algorithm that turns a vector into a polynomial btw?

**kevaundray** 20:21
It's called lagrange interpolation: <https://en.wikipedia.org/wiki/Lagrange_polynomial>

**kevaundray** 20:32
So the polynomial commitment scheme is a separate component. If you want you can think of it as just this function:

```rust
fn poly_verify(proof, commitment, input, output)-> bool
```

If the commitment is to a polynomial `f` , then that function only returns true when `f(input) = output`

----

A separate part of the verification takes a trusted commitment called the `root` of the tree and from there we create proofs of the nodes in the root, then we take their commitments and prove the nodes within those nodes, etc

**kevaundray** 20:39
Here is another resource which might help: <https://vitalik.ca/general/2021/06/18/verkle.html>

**norswap** 20:47
> A separate part of the verification takes a trusted commitment called the root of the tree and from there we create proofs of the nodes in the root, then we take their commitments and prove the nodes within those nodes, etc
this is what I was always asking about!
(I linked the Verkle EIP draft to clarify that it's what I'm talking about)

**norswap** 20:48
and I've read that, to clarify, I'm asking about:
> A vector commitment scheme is a special type of hash function, hashing a list <some latex> . But vector commitments have the special property that for a commitment  C and a value zi, it's possible to make a short proof that is the commitment to some list where the value at the i'th position is zi
> 
> . In a Verkle proof, this short proof replaces the function of the sister nodes in a Merkle Patricia proof, giving the verifier confidence that a child node really is the child at the given position of its parent node.

**kevaundray** 20:51
Oh glad we finally got to an understanding! To clarify, that part is agnostic to the commitment scheme being used

**norswap** 20:52
I think you mean verkle tree are agnostic to the commitment scheme being used

**norswap** 20:52
but given that the currently prescribed commitment scheme is pedersen
how do I do that? 😂

**kevaundray** 20:54
Yeah that too, and the part where the root is linked is agnostic to the commitment scheme

**kevaundray** 20:54
oh do what?

**norswap** 20:55
> But vector commitments have the special property that for a commitment  C and a value zi, it's possible to make a short proof that is the commitment to some list where the value at the i'th position is zi
make that proof

**norswap** 20:55
without revealing the whole vector

**kevaundray** 20:56
Oh that's what I mentioned above, the simplest way is to interpolate the vector using lagrange interpolation to get a polynomial, then do the inner product thing above

**norswap** 20:57
but you haven't addressed
> but if you send him, input, output and commitment to polynomial (+ proof that polynomial(input) = output)
> that still doesn't tell him that the output is something that lives in the vector that he has a commitement to
> like the pedersen commitment needs to intervene somewhere in the proof, or it's all disconnected
> it's like trying to do a merkle proof without using the merkle root
> do you have a ref/link on the algorithm that turns a vector into a polynomial btw?

**norswap** 20:58
essentially, how do you prove the lagrange interpolation matches the commitment?


### 2021-10-02

**.vbuterin** 06:50
> Has anyone explored making an on-disk storage format and engine based on our merkle tree design?

I think if you make a verkle tree implementation that stores nodes by their position in the tree, and edits them in place, then you can get an implementation where you just need ~4 DB reads (because verkle trees are 256-ary), and then if you assume a few hundred MB of cache, that goes down to ~1 DB read

**.vbuterin** 06:50
So the problem becomes easier through a combination of (i) in-place editing instead of hash-storage and garbage collection, and (ii) the much greater width of the tree

**.vbuterin** 06:55
The prover has:

* The polynomial P
* A coordinate X
* A value Y, with the claim that P(X) = Y

The verifier already has:

* A commitment to P (it's assumed that the verifier knows that the commitment is "legit" because they got it from some other source, eg. because it's hashed into some block that they verified); we'll call this commitment C
* X and Y (eg. because the claimed values are provided in a witness, and the protocol here is just verifying that witness)

The prover provides a proof. The proof proves that P'(x) = y for *some* P' that matches C. There is only one possible P', which equals P

**.vbuterin** 06:55
The proof verification algorithm operates over the proof and over C, so the proof is tied to C

**norswap** 12:03
Thanks! So my issue relates to
"The verifier already has a commitment to P"
I'm basing myself on https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Verkle-tree-definition
and according to there, we only have a commitment to vector values (not to polynomial coefficients such that evaluation of the polynomial returns the value)

But I think I found the answer at the bottom of the page here: https://dankradfeist.de/ethereum/cryptography/2021/07/27/inner-product-arguments.html#creating-an-ipa-for-a-polynomial-in-coefficient-form

Which to summarize says that:

If we have:
* `a` a vector of values known by the prover
* `P(X)` a polynomial returning the vector value at the position `X`
* C, a commitment to `a` trusted by the verifier (e.g.) from a block

Then we can prove `a . b = P(X)`, where `b` is a vector derived from `X` and the
domain ([0-255] in this case) via the barycentric formula, such that the
verifier will indeed be convinced that `P(X)` is the value at index `X` in the vector `a`.

So the thing I was really missing was this barycentric formula to get `b` such
that the verifier would be able to trust that the proof is consistent with its
existing pedersen commitment to the vector.

<@!427491045308235776> problem solved (at least for now)


### 2021-10-03

**.vbuterin** 14:37
right, a vector commitment *is* a polynomial commitment if you treat the values as evalutions at roots of unity and then just interpret it with a base that's an FFT of the original base


### 2021-10-11

**pipermerriam** 02:22
Can someone link me the latest document that defines the planned storage layout/schema for the verkle trie data?  cc <@!689635476826619924>

**80raghavendra** 06:04
Thanks <@!364458974906548225> . All, to be specific I am specifically looking for how contract code chunking is integrated.


### 2021-10-13

**.vbuterin** 22:35
I think it's still https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Tree-embedding


### 2021-10-14

**80raghavendra** 02:04
Thanks


### 2021-10-20

**sky.cactus** 07:51
Are verkle tries the state of the art for proof sizes?  If I need to commit to some global state in a small value (e.g., 32 bytes), what things matter for deciding what construct to use when I care a lot about proof size?

**sky.cactus** 07:51
I'm guessing the tradeoff is total state size?


### 2021-10-24

**.vbuterin** 21:03
Does the state regularly change or not? If it does not change, then Kate commitments are fine. If it changes and you only need single-item proofs, then binary Merkle trees are fine. If it changes and you need many-item proofs, then Verkle trees are state of the art.

**.vbuterin** 21:03
The best competition for Verkle trees is probably SNARK/STARKs over binary Merkle trees using arithmetic-friendly hash functions


### 2021-10-25

**sky.cactus** 06:36
Is the idea that you create a SNARK/STARK proof of state verification so you don't have to do the actual state verification and instead only need to do the proof validation (which could potentially include many state proofs in one STARK proof)?

**sky.cactus** 06:39
I guess whether it is cheaper to do a SNARK/STARK proof than a state proof depends on how much state entries you are proving.  If you are just proving a single entry with a binary tree then I suspect it is cheaper (smaller proof size and cheaper proof validation) to do a direct MPT proof than the stark/snark, but if you are proving a whole bunch of state then the snark/stark is better?


### 2021-10-28

**.vbuterin** 16:24
Yeah basically


### 2021-10-30

**vorot93** 12:13
One thing I don't like about all of this is that gas metering will depend on storage layout. Erigon family of nodes has reveled in the fact that merkle tree layout only matters for state root - and we worked our way around it with intermediate hashes. Tying verkle trees and gas seems rather unwise in the long term.

**pietjepuk** 12:47
I thought it was about tying gas metering to the cost of witnesses? Or are you saying to forget about efficient witnesses/statelessness?

**vorot93** 13:05
Statelessness is a solution in search for a problem. Forget about it if it brings additional complexity to full nodes.

**pietjepuk** 13:09
Your proposed alternative being to just accept the state growing to infinity?

**vorot93** 13:11
State table is very small actually, it can easily fit on modern phones’ internal memory.

**pietjepuk** 13:11
That's not what I said

**vorot93** 13:12
Well, it’s about it. Solve problems when they arise, especially if it involves making tradeoffs

**pietjepuk** 13:13
OK. So if the state size was a problem according to you at some hypothetical size, statelessness would be a solution?

**vorot93** 13:15
Would building shelters help against next extinction event caused by big asteroid?

**vorot93** 13:15
The answer is yes but it completely misses the point

**pietjepuk** 13:17
Imo it does matter. I'm trying to figure out if you have objections to the proposed implementation of statelessness (and the storage incentives around reducing witness sizes), or if you just don't think it's time for statelessness yet (because state is small enough in your opinion).

**pietjepuk** 13:17
From what I can gather, it's more the second than the first.

**vorot93** 13:18
It’s both. State size is a non-issue for the foreseeable future. And even if it were an issue, complexifying gas metering which is _under consensus_ is an absolute no go.

**pietjepuk** 13:22
Fair enough. I would say state size and growth very much _is_ an issue, but my thresholds for what size is acceptable are apparently substantially lower. And I'm fairly certain I'm not the only one that thinks statelessness is overdue (nor are you the only one that thinks it is not the time yet).
Complexifying gas metering something I know little about (as far as it pertains to the implementation details, the incentives make sense to me), and therefore don't have much to say on.

**vorot93** 13:29
Unfortunately every _want_ has to be counterbalanced by _implementation complexity_ that it brings. Gas metering is already very complex as is - the most complex part of execution actually - and therefore any gas changes that are not strictly required to prevent DoS should not become part of protocol at this time.

**vorot93** 13:30
And tying this to storage layout which we at Erigon don’t even have is absolute no go.

**pietjepuk** 13:43
We come back to the point of thresholds. I'd be curious to see if there are core devs who feel the opposite (i.e. apparent implemention complexity well worth it for the gains of statelessness).

**pietjepuk** 13:46
Still not quite sure what you mean. Does Erigon need to overhaul its internal storage layout/scheme for the proposed gas metering changes?

**vorot93** 13:52
It may handcuff all clients to actually storing state as Verkle tree even if it’s suboptimal, and completely break Erigon staged sync

**pipermerriam** 14:02
Am I understanding your problem with stateless/verkle roadmap correctly here?  The gas metering, which requires monitoring which paths into the verkle trie get accessed is expected to enforce a specific database architecture, which you <@!329594653097721856> expect to break Erigon's storage model?

**vorot93** 14:02
Both storage model and staged sync approach

**vorot93** 14:03
We rely very much on merklization being separate from execution

**vorot93** 14:04
Now, if the gas costs were not affected by Verkle EIP, only state root computation, it should be fine I think

**sky.cactus** 14:04
In the call I asked about this (thinking of Erigon) and the claim was that you can calculate the gas costs without actually building/maintaining a verkle tree.

**vorot93** 14:04
If however gas costs become involved, at least AFAIUI, then it becomes bone breaking

**sky.cactus** 14:05
All you need is the key IIUC and you can calculate the gas cost from that key.  Well, from that key plus the key of other storage reads within the same transaction.

**sky.cactus** 14:05
(since gas metering is a function of the distance from previously read keys more or less)

**vorot93** 14:06
_At the very least_ it will mean a lot more complex EVM glue and lower execution performance

**sky.cactus** 14:06
And the reason for this isn't because of assumed storage costs, but rather because it affects proof size which, in a stateless world, is what starts to matter more than disk access.

**gottfriedherold** 14:07
Well, the gas cost dependency on storage takes *only* the last layer into account (in the language of the EIP draft: stem vs. extension)

**sky.cactus** 14:07
Even in a non-stateless world, but a world where lightclients exist, small proof size is valuable and incentivizing contracts to be authored in a way that results in small proof sizes there is value in this type of metering.

**gottfriedherold** 14:07
This is rather orthogonal to the actual internal database layout for the stem.\

**gottfriedherold** 14:08
i.e. the is no need to store a verkle tree for the gas cost change.

**gottfriedherold** 14:09
The only thing is that accesses to the key-value store that share the same last byte should be cheaper. But that may be a good idea anyway in terms of caching...

**pipermerriam** 14:10
Yes, I believe Gotti and Micah are both pointing at the thing I was going towards.  I believe the current plans for gas metering under the new verkle trie layout do not actually have any ties to actually storing anything "like a verkle trie" or even enforce any computation of the verkle trie.  They are all strictly based on the key under which the value is stored in the database.

**pipermerriam** 14:10
does this still break Erigon's architecture?

**gottfriedherold** 14:11
Accesses that share internal nodes farther towards the root are not considered. In fact, the proposal actively tries to make it hard to control what internal nodes a given key end up with (for sync reasons).

**gottfriedherold** 14:12
At any rate: Since subsequent accesses to neighbouring keys (i.e. sharing the same stem) are fairly common, in particular for code, making these cheap for db access is probably a good idea anyway.

**gottfriedherold** 14:13
irresprective of any gas cost.

**pipermerriam** 14:13
<@!329594653097721856> your other reason was stating that statelessness is a solution looking for a problem.  Are you stating that large proof sizes are not something you consider to be a problem and that you don't see value in stateless block execution to allow verification of the state root without having the full state on hand?

**vorot93** 14:21
Correct, I don’t see much value in this. State table in Erigon v1 is rather small for modern hardware (50gb) and Erigon v2 shows potential for compression of that by 2 times or more.

**vorot93** 14:27
From what I gather, stateless is a concept from 2018/2019, right? Before Erigon managed to compress state by a lot. Right now there’s a feeling that the whole direction needs to be rethought in light of these improvements.

**vorot93** 14:29
Like state table _was_ a problem 3 years ago, and stateless was a promising research direction _at that time_

But since then the problem itself has subsided if not evaporated.

**gottfriedherold** 14:31
I think we have different ideas what "small" size is... 50GB is not "evaporated". I would not want to use that on my smartphone.

**pipermerriam** 14:31
compressed state table still doesn't allow for block execution without actually having the full state...  so I wouldn't say that you guys solved this problem

**gottfriedherold** 14:32
Compressed state is still extremely valuable for full clients, tho.

**vorot93** 14:32
iPhones ship with 128GB of internal memory or more

**vorot93** 14:33
And that’s _if_ you want to run a P2P node on your phone, which is a battery killer

**pipermerriam** 14:35
if the only way to execute blocks is to have the full state, then you either have to execute all blocks, or re-download a full copy each time you want to verify a state root.  Statelessness allows for such a device to do block execution without incurring large storage or computation costs either up-front or ongoing.

**pipermerriam** 14:37
stateless block execution changes the equation from what it is now which is that you have to **both** download lots of data *and* do ongoing computation to keep that data up to do.  The new stateless world doesn't require either of these.  Small data download to get the witness.  Small computation cost of individual block execution against the witness.

**pipermerriam** 14:39
I point all of this out to highlight that it isn't just about total state size (though that matters too).  It's about the combination of state size and the requirement that one must continually keep the state up-to-date once it has been acquired

**vorot93** 14:57
iPhones have monster CPUs now and Qualcomm will catch up, so I don’t see block reexecution as a big problem either

**vorot93** 14:58
At least it’s no more of a pain than scanning Monero blockchain for new outputs belonging to wallet key

**cheng_wang** 15:02
agree with this. the pros and cons of stateless node are both huge

**sky.cactus** 15:02
For mobile devices specifically, constantly tracking head when you only occasionally need head is a pretty huge waste of bandwidth.

**vorot93** 15:05
No different than Monero for example

You don’t _constantly_ track head, only when you need to transact

**vorot93** 15:05
That’s where staged sync is so useful by the way

**sky.cactus** 15:05
With Monero, you have to re-sync from where you left off to head (at least, that is what happens to me when I use it).

**vorot93** 15:05
Syncing in bulk is very fast

**vorot93** 15:06
Yes

**sky.cactus** 15:06
It is still a lot of bandiwdith and execution that could be avoided if you had small block witnesses.

**sky.cactus** 15:06
There is a huge difference between a couple MB of witness data and execution of a single block and execution of `n` blocks and downloading of `n` blocks worth of headers and bodies.

**vorot93** 15:06
But it involves complexifying and slowing down full nodes which are the backbone of this network

**vorot93** 15:08
By the way, it’s not like blocks are that big either

https://etherscan.io/chart/blocksize

**vorot93** 15:09
70 kb every 13s seems rather feasible to me

**sky.cactus** 15:09
Plus full execution of every block, on a power constrained device (potentially).

**vorot93** 15:09
Monster CPUs in phones

**sky.cactus** 15:10
It isn't that the phone can't do it.  It is that you don't want your phone's battery to be spent on maintaining sync all day.

**vorot93** 15:10
Devices are power constrained not by what you do when you use them

Devices are constrained by how well they can sleep

**sky.cactus** 15:10
Especially when you just want to interact with a dapp once in the middle of the day.

**vorot93** 15:11
Which is why P2P phone node is rather utopian anyway

**sky.cactus** 15:11
Right.  So either you are constantly waking and syncing in the background so you are ready to go when the user wants it, or you *don't* maintain sync with the phone and you "sync" when you want to use it, which means having to wait a while for your node to sync when you open your app.

**vorot93** 15:11
It’s devp2p that will kill your battery, not block reexecution

**vorot93** 15:12
Witness or not witness

**sky.cactus** 15:12
With stateless clients, you can *not* sync your client at all, and then when you want to interact with the blockchain you can open up the app and it is immediately available and can track head.

**sky.cactus** 15:12
I would not propose for a mobile light client to sync via devp2p.

**vorot93** 15:12
At the cost of slower full nodes

**vorot93** 15:12
Bad bargain if you ask me

**sky.cactus** 15:13
Epsilon slower, yes.  That is a trade I personally think is worth it.

**sky.cactus** 15:14
Where the slowness comes from having to calculate the block witnesses.

**vorot93** 15:14
It’s not epsilon. If you wrote an EVM you’d know it

**sky.cactus** 15:15
You are of the belief that calculating witnesses is going to become a significant cost of running a full node, even when compared to disk access costs, actual EVM execution costs, etc.?

**vorot93** 15:15
Disk access is rather cheap, Erigon is actually bottlenecked by EVM jnterpreter speed

**vorot93** 15:16
So every single gas manipulation can show up on profiler

**sky.cactus** 15:17
I agree that gas accounting is an expensive part of the EVM.  What I contest is that the *change* in gas accounting in this particular set of cases (storage reads/writes) will be significant.

**vorot93** 15:17
Akula is already twice as fast as Erigon on my machine simply because evmodin is written in Rust

**vorot93** 15:20
There are both direct costs and indirect costs.

Direct costs is when you actually have to compute gas to be subtracted on instruction X or Y.

Indirect costs is when complex gas schedule forces you to write the whole execution module in some particular way, and you cannot explore alternative because you can’t calculate gas properly otherwise

**sky.cactus** 15:21
Would you prefer it if we just used a flat amount for gas cost and chose the worst case scenario?

**vorot93** 15:21
One big example of such indirect cost was when I wanted to implement REVERT without hand rolling state journalling like Erigon and geth have

**sky.cactus** 15:21
That is, would you rather most operations cost more than they need to in exchange for having simpler gas accounting?

**vorot93** 15:21
Average case + network of tx pools safeguarding against attacks

**vorot93** 15:22
Bu tin principle, yes

**sky.cactus** 15:22
Average case doesn't work because someone can submit a block that is worst case.

**vorot93** 15:22
Cost more and compensate by simply raising the gas limit

**sky.cactus** 15:22
We have to set the gas limit and gas costs for the worst case scenario, not best case scenario.

**sky.cactus** 15:22
Otherwise we end up with the Shanghai attacks (or similar) all over again.

**vorot93** 15:22
It can be submitted, and other miners have the right to mine on another chain

**vorot93** 15:23
No.

**cheng_wang** 15:23
AFAIK, the stateless trie proof needs to be updated for every block ? This can make many txs fail in block assembly if they are not included in time

**cheng_wang** 15:23
maybe I missed something here

**sky.cactus** 15:24
I assumed that a block would be invalid if it didn't contain a witness in the hypothetical stateless future.

**sky.cactus** 15:25
How would the fork choice rule for this be setup?  Maybe one client is able to process blocks from chain A quickly, and another client executes blocks from chain A slowly, so it prefers chain B.

**cheng_wang** 15:25
Let’s say if I submit a tx with proof based on block 1000. If my tx is not included in block 1001. I need to resubmit my tx, right ?

**sky.cactus** 15:26
Ah, in this particular brand of stateless future it is not transaction submitters that provide the witness, it is block producers.

**sky.cactus** 15:27
This makes it so only block producers need to actually have all state available (so they can calculate the block witness).  Everyone else can, in theory, run stateless (though they are some advantages to running full state).

**vorot93** 15:27
Well, then the chain A is not that slow after all

**vorot93** 15:27
The definition of slowness is subjective

**sky.cactus** 15:27
Agreed!  Which is why we have gas limits and gas costs that tend to cater to the slowest client.

**sky.cactus** 15:28
Otherwise we would end up with subjective processing times causing forks.

**cheng_wang** 15:28
It means block producer needs to maintain and update all of the proofs for every key. This is too much in my opinion

**vorot93** 15:28
> to the shittiest client
FTFY

**vorot93** 15:28
Rewarding the inferiority, how nice

**vorot93** 15:28
Current gas prices reflect that

**sky.cactus** 15:29
Every time a block producer produces a block, they need to compute a full witness for that block, yes.  I don't know what you mean by "proofs for every key" here?

**cheng_wang** 15:30
the trie root changes for every block, so the proof changes for every account even if the account is not touched

**cheng_wang** 15:31
I am assuming the proof system works similar to merkle tree proof. If not, I might be wrong

**sky.cactus** 15:32
Ah, yes.  The verkle tree would replace the merkle tree, and the root would need to be calculated every block (just like today).

**sky.cactus** 15:33
And all full nodes would need to maintain this, just like they do today.

**cheng_wang** 15:34
So if I have some asset with proof P at block 1000, and after block 1001 my proof needs to be updated even if I don’t use my asset in block 1001

**sky.cactus** 15:36
Stateless clients would *validate* proofs, not *generate* proofs.

**sky.cactus** 15:36
Proof generation is solely done by block producers.

**cheng_wang** 15:36
This is what I meant that block producer will need to update all of the proofs for everyone for every block

**sky.cactus** 15:36
Well, and full nodes serving light client data.

**sky.cactus** 15:36
Yes, the verkle tree needs to be maintained just like the merkle tree is maintained today.

**sky.cactus** 15:36
That isn't a new concept or cost, it is just a change from merkle maintenance to verkle maintenance.

**cheng_wang** 15:37
I know the client side is okay. But the work load for block producer will be insane

**sky.cactus** 15:37
Verkle maintenance may be a bit more expensive than merkle maintenance, but it *replaces* it, so the difference is what we care about here.

**sky.cactus** 15:37
The effort to generate a block witness is non zero, but it should be under 1 second on "modern hardware".

**sky.cactus** 15:37
At least, that is the hope/target I think.

**sky.cactus** 15:38
Check out the PeepAnEip presentation by Dankrad, he talks about the witness generation cost estimates.

**cheng_wang** 15:38
thanks, will check later

**cheng_wang** 15:42
the verkle trie migration is for ETH1 or ETH2 ?

**sky.cactus** 15:51
There is no ETH2.  There is only The Merge.  This migration would happen after The Merge.

**cheng_wang** 15:51
got you 😂

**dankrad.eth** 23:12
No the proofs are per block and not per transactions. So any inclusion of transactions does not change the validity of other transactions in the mempools, other than what is already happening (same account same nonce)

**dankrad.eth** 23:13
It is not insane. The proof computation is sub-second in typical cases, and a few seconds in the worst. I think it is very manageable.

Of course they need the actual state but this is no worse than now.

**dankrad.eth** 23:13
Ah Micah already answered these 🙂 Was just scrolling down and answering what I saw ...


### 2021-10-31

**cheng_wang** 00:40
I see the whole design now after a bit more read. I agree with you that the cost is not that insane.

**ajsutton** 00:57
Out of interest how do we see that fitting in with PoS where taking a few seconds to produce a block can be problematic?
Is it rare enough to not likely cause issues or can it be started ahead of time (eg start building a bit before the start of slot)?

**dankrad.eth** 17:27
It's the same as now -- if you want to propose a block at time T and you need X time to generate that block, you have to start generating at T-X

**dankrad.eth** 17:27
so I don't see it as a major problem unless it is quite common to take several seconds to generate

**dankrad.eth** 17:28
And also, you do have control over how long it takes. If for example a transaction accesses a lot of state, you could decide to discard it and use a different one instead that will be faster to produce witnesses for

**potuz** 18:12
This is a problem in slot 0 where you do not know at all beforehand that you need to produce a block.

**dankrad.eth** 20:38
I think that's a mistake that should be fixed 🙂

**ajsutton** 20:45
Most of the time you do actually know ahead of time even for slot 0. As soon as the last block of the previous epoch is received you can perform the epoch transition and calculate duties.  Even when it's an empty slot you could perform epoch transition a couple of seconds before the end of slot on the assumption it won't be received - you'd have to recalculate duties if it does turn up in those couple of seconds but you're still no worse off.

**jgm** 20:55
Wouldn't it be nice if there was an API event to let us know that the epoch transition has been performed 😄

**potuz** 21:01
True, still if we're talking about seconds, this happens after 8 seconds plus aggregators processing plus network transfer plus local processing plus epoch transition.

**ajsutton** 21:01
In Teku (and Lighthouse I think) the `head` event is all you need.  That shows when the last block is imported and you can handle empty slots with system clock itself.  The beacon node should process epoch transition if not already cached when the duties are requested.

**potuz** 21:01
If we're having problems currently with empty slots, I can't believe this won't be an issue at the merge

**ajsutton** 21:02
I think we're getting wildly off topic but aggregates don't matter here. You only need the block.  Teku and Lighthouse already precompute the epoch transition in this way.

**potuz** 21:03
You need the aggregates to include in your own block

**jgm** 21:03
So if I receive a `head` event for a slot where `(n%32==31)` I can immediately request the next epoch's proposer duties and it will be accurate (reorgs notwithstanding)?

**ajsutton** 21:06
But you can precompute epoch transition, duties, execution payload etc etc before you have the aggregates (you probably don't want to do execution payload that early but you could).
That said, it does make me quite nervous to make block production take longer given we already have issues with blocks arriving late. I suspect developing good strategies for managing the proof construction time is going to be essential.

**ajsutton** 21:07
Yes.


### 2021-11-01

**potuz** 00:43
<@308223150725005322> is this the case in prysm? It looks to me that the check is by slot number there

**nishant0** 14:01
You can actually determine proposer assingnments an epoch back with a very high probability. Proposer index computation requires 3 things: 
- Randao mix of the (n-2) epoch
- Active indices
- Effective balances

Active indices have a 2 epoch active/exit delay while effective balances change at the end of each epoch. Effective balances change very rarely in mainnet and usually would only be decreased in the event of a slashing  or continious penalty.  Using these 3 things, you could precompute proposer assignments in advance.


### 2021-12-03

**void.xyz** 08:51
I have a newbie question about collisions in verkle trees. I'm currently reading Vitalik's article on verkle trees (https://vitalik.ca/general/2021/06/18/verkle.html) and wanted to know what happens if you insert `baaaa` when the key `baaa` exists as a leaf node. Would the leaf node at key `baaa` become an inner node with the prefix `ba` and have it point to another set of children?

**void.xyz** 08:53
(not sure if this is the right channel to ask this but this channel was the closest thing related to verkle trees)

**void.xyz** 08:54
Also I see that the proposed width for verkle trees is 256 (maybe even 1024), does this imply base-256 keys?

**bridge-bot** 10:15
<dankrad> yes (re @verkle_bot: <charles>I have a newbie question about verkle trees about collisions. I'm currently reading Vitalik's article on verkle trees (https://vitalik.ca/general/2021/06/18/verkle.html) and wanted to know what happens if you insert `baaaa` when the key `baaa` exists as a leaf node. Would the leaf node at key `baaa` become an inner node with the prefix `ba` and have it point to another set of children?)

**void.xyz** 11:17
Thanks dankrad


### 2021-12-10

**.vbuterin** 12:49
There are different constructions. I think in the one we are considering for the state, we're mandating a fixed length for keys, so that situation is impossible

**.vbuterin** 12:50
In the ethereum patricia tree, base-16 keys get converted into a base-17 form via attaching a G at the end (all digits except the last one can still only be 0...9A...F), so there's no possibility of prefixes

**yperbasis** 13:38
Currently (with the Merkle-Patricia trie) such collisions are impossible even for receipts and transactions roots because the keys there are RLP-serialized integers, which can't be prefixes of each other. In other words, the 17th branch element provisioned by the Yellow Paper never happens in reality for Ethereum.


### 2021-12-14

**rabia7933** 10:39
Hey, Just have query.
I have been reading that for stateless clients, Verkle trees and polynomial commitments(e.g Kate scheme) is a solution proposed, But is there any update on aggregatable proofs with vector commitments?

**bridge-bot** 11:02
<dankrad> Efficient multiproofs are possible: https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html

**bridge-bot** 11:02
<dankrad> proof aggregation is also possible (different schemes)

**bridge-bot** 11:10
<dankrad> But the full verkle trie proofs are still not "aggregatable" in the strict sense because you need to always provide all the intermediate commitments. So the verkle proof scales linearly with the number of keys. However it is still much smaller than a Merkle proof

**rabia7933** 11:42
I was reading this paper Aggregatable Subvector Commitments for Stateless Cryptocurrencies(https://eprint.iacr.org/2020/527.pdf). Is this still aligned with the current roadmap for stateless clients?

**bridge-bot** 11:58
<dankrad> We are not planning to use it. The problem is that the verifier needs to do a linear number of pairings, which are expensive


### 2021-12-15

**Deleted User** 06:30
are there any estimates for how the verkle trie migration will improve initial sync times?

**Deleted User** 06:45
also there is surprising few resulting when searching for "improve sync" on the discord

**bridge-bot** 10:29
<dankrad> Hmm, so if you want to run a stateless node, then there are some really awesome things you can do! For example, you can do an "instant optimistic sync": accept a recent epoch as correct (probably best to confirm with a couple of sources), and then there is no state at all to sync. You just follow to the latest block

**bridge-bot** 10:30
<dankrad> so for stateless nodes, you can probably sync in seconds


### 2022-02-13

**chfast** 17:07
What is the current status of chunked code execution related to verkle tree migration?


### 2022-02-15

**void.xyz** 16:05
[attachment: unknown.png]

**void.xyz** 16:06
Is this a small typo in Vitalik's Verkle Tree post?

**void.xyz** 16:06
Should it be X^2 + X - 6 instead of X^2 + X - 7?

**pietjepuk** 16:13
Don't think so, because then there would be no fractional remainder


### 2022-02-22

**tkstanczak** 07:54
suggesting <@!822845173016166410> <@!869907361085685780> to continue the db redesign discussion here with <@!353136597522448385>

**gballet** 08:21
In this branch of geth: https://github.com/gballet/go-ethereum there is a version that executes code the regular way, but detects any access to a new chunk and charges the witness gas costs for that new chunk. We don't need anything more at this time, so that's the status.


### 2022-03-14

**gballet** 17:52
here's an update to the verkle tree demo, with merged trees, code chunking and a minimal block explorer https://twitter.com/gballet/status/1502321952551280647?cxt=HHwWjoC5geb2qNkpAAAA


### 2022-03-22

**daniellehrner** 09:18
Yesterday we had a call about verkle tries and one topic that came up were archive nodes. It seems that with verkle tries it will be more complex than now to implement them. Does anybody have more insight on this?
I am not yet familiar enough with them to make an assumption how hard it would be to still keep the option of archive nodes.

**kevaundray** 12:39
Could you elaborate on which part of verkle tries gives you the impression that archive nodes will be harder to implement? Maybe it is the part about freezing the existing Patricia trie?

**kevaundray** 12:39
I would also personally be interested in the call logs if you have any


### 2022-03-23

**.vbuterin** 17:31
Archive nodes would definitely need to be designed differently, you can't just naively store every trie node

**.vbuterin** 17:31
But I think the best archive nodes (eg. Erigon) already do that


### 2022-03-25

**daniellehrner** 12:22
Sorry, we don't have any call logs. The call was just an internal one for the Besu team.

**daniellehrner** 12:24
Thank you a lot! I will check out how other clients do it right now to get an idea.


### 2022-04-19

**ansgar.eth** 17:04
very rough sketch of the migration path that was discussed at the Amsterdam workshop today:

**ansgar.eth** 17:05
https://notes.ethereum.org/@XwIwCeCIQMeAl00PUAbEDw/verkle-migration-sketch


### 2022-04-27

**lispczz** 05:59
Hi all~.  Is it ready now for developers to lanuch a verkle tree geth node to join Condrieu testnet?   I cannot find any docs on this.      Both gballet/go-ethereum and parithosh/verkle-testnet dont have a README for this.   Thank you

**lispczz** 06:00
https://condrieu.ethdevops.io/ did not give instruction for building binary or docker.    Just build from source from gballet/go-ethereum?

**lispczz** 06:21
cannot find a peer using the enode link in the above doc. Is that enode still alive?


### 2022-05-12

**gballet** 08:05
yes, the bootnode is still alive, and yes you have to build from the default branch in gballet/go-ethereum, use tag `condrieu` for now.


### 2022-05-17

**gballet** 09:05
A thread explaining how to interpret block proofs on the verkle testnet https://twitter.com/gballet/status/1526488286386069505


### 2022-05-25

**kevaundray** 10:31
For those interested in the cryptography being used in verkle trees; here is a document explaining at a high level the difference between bandersnatch and banderwagon: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/BJ2-L6Nzc


### 2022-05-26

**kevaundray** 14:33
Following the high level document, is this document which outlines how to convert from bandersnatch to banderwagon: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/BJBNcv9fq

**kevaundray** 14:34
Of independent interest is how to halve a point on the bandersnatch curve and the necessary conditions for halving a point: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/B1ZxTAVz5

**kevaundray** 14:43
The TLDR is that:


-  For a point P in the prime order subgroup of size `r`, there are related points P + D0, P + D1, P+ D1 + D0. 

- By the halving argument, we are able to reject P+D1 and P+D1+D0 using a legendre check.

- We are left with points P and P+D0, in total we have `2r` points of this form. 

- We then notice that if P=(x,y), then P+D0 is (-x,-y), since D0 = (0,-1)

- If we can somehow "merge" these two points together by viewing them as equal, we will have a group of size `r`. This group is known as a quotient group, and we are essentially saying that P and P+D0 are in the same equivalence class.
[attachment: Screenshot_2022-05-26_at_15.36.54.png]

**kevaundray** 14:46
We need to change the way we view things as equal, to ensure that P and P+D0 are seen as the same point. 

The way I've written it, we can change the equality method for two points P1 = (x1,y1) and P2 = (x2,y2) to be `x1 * y2 ?= x2 * y1` This would ensure that P1 and P1+D0 are seen as equal

**kevaundray** 14:49
-----

The idea of merging/quotienting is not a new concept, ie when I say my private key is `5`  , its not necessarily true. What I mean is that my private key is `5 mod p` , and every number equivalent to `5 mod p`  is also my private key. But we usually restrict our focus to numbers between 0 and p-1 and say that there are `p` numbers


### 2022-06-06

**.vbuterin** 11:25
These are really great docs, thank you!!

**potuz** 15:06
out of curiosity, what's the 2-torsion of these curves?

**kevaundray** 15:10
The small order subgroup is isomorphic to the klein-4 group or Z2XZ2 . The actual elements in that group are the identity point (0,1), a order 2 point (0,-1) and 2 exceptional points of order 2

**potuz** 15:12
Thanks, from reading your document it seemed you have been assuming that it was Klein's 4 group, didn't know if this was obviously known or not.

**kevaundray** 15:13
Ah right, thats a good point, it could have been Z4. I think there is a proof that shows that this cannot happen if the curve is incomplete

**kevaundray** 15:14
(I'll put this in my notes for refactoring as I don't think I wrote that proof down)


### 2022-06-20

**kevaundray** 11:01
For a high level view of a vector commitment schemes: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/HJOAXULw9

(Unfortunately, it assumes knowledge of how merkle trees work)

**kevaundray** 11:02
The idea is that binary merkle trees can be seen to have an in-efficient vector commitment scheme, which then allows us to realise a better vector commitment scheme which gives rise to verkle trees.

**kevaundray** 11:04
For information on the multipoint scheme being used, one can check here: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/Skgv758D5

**kevaundray** 11:05
If you are unfamiliar with KZG style commitment schemes, the most important part to grasp would be how the factor theorem is used to prove openings for polynomials

**kevaundray** 11:07
See, the below screenshot. Happy to answer anyone with questions regarding this as the multipoint proof and I believe most multipoint proofs I've seen use it
[attachment: Screenshot_2022-06-20_at_12.06.07.png]

**kevaundray** 11:13
A simple optimisation to note: If your polynomials are in coefficient/monomial form, you can compute: 

q(X) = p(X) / (X - k) as this will equal q(X) = p(X) - r / (X - k)

**kevaundray** 11:55
------

Since all polynomials are in lagrange basis and we want to open our polynomials at points on the domain, we get a division by zero scenario. In the previous screenshot, imagine `k` was a point in the domain and all polynomials are in lagrange basis.

To solve this, here I derived formulas that allow you to divide two polynomials f(X)/g(X) where g(X) is a linear factor of the vanishing polynomial, without using interpolation.

https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/B1FWLgtD9

**kevaundray** 12:01
----

If you are working on verkle trees and you are not writing the cryptography. Here is a document which states the five methods that the cryptography layer needs to expose in order for verkle trees to be implemented: https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/H1xXvMatq

Happy to take suggestions on modifying these or making them clearer to read for non-cryptography people 🙂


### 2022-08-07

**controlcthenv** 02:46
I am starting my contributions to the Verkle efforts, just to make sure my work is going to the right place 

I assume I should be directing my commits towards

Go Library for Verkle Trees - https://github.com/gballet/go-verkle
and
Rust Library for Verkle Trees - https://github.com/crate-crypto/rust-verkle

and then does the condrieu testnet still need testing nodes?


### 2022-08-08

**kevaundray** 11:51
Hi, yes this is correct. If you are planning to only work on the trie logic, then those libraries are sufficient. They both rely on their respective cryptographic libraries, if you also plan to make changes to the cryptography.

There is also verkle_trie_eip in ethereum/research. Rust-verkle is interoperable with this proof of concept.

I am not sure if condrieu needs more testing nodes though note, condrieu is ran with only go-verkle nodes at the moment, there is an interoperability issue between rust-verkle and go-verkle, as go-verkle applies an optimisation that changes the proof format. See <https://github.com/crate-crypto/rust-verkle/issues/50>

You may also be able to contribute to what will soon be the reference implementation here: <https://github.com/crate-crypto/verkle-trie-ref> This is much slower and does not apply any unreadable optimisations, I'm currently adding the relevant code for IPA, so its still incomplete


### 2022-08-09

**controlcthenv** 22:58
Is this still planned https://github.com/ethereum/verkle-dev-website ? As I am learning about Verkle I figure it may be good to document as I go, but not sure if this is still planned

**kevaundray** 23:25
This is still planned though things kept changing, so it was put on pause.

Also if you know of any better templates that would also greatly help. I was thinking of switching to docusaurus if it supports latex or katex


### 2022-08-10

**controlcthenv** 00:22
docusaurus 2.0 is out, and it looks like it supports katex https://docusaurus.io/docs/markdown-features/math-equations. Think it would be worth moving it to that?

**kevaundray** 09:53
Yeah, to me docusaurus looked a lot user friendly and welcoming. What do you think?

**controlcthenv** 12:28
Looks easy to use and like it would be cool was well <:shipit:636891691927732224> , I can start looking at what migrating the repo over looks like as I have time

**kevaundray** 12:29
Sounds great!


### 2022-08-12

**controlcthenv** 04:49
I made a PR which adds an initial docusaurus page with all the old mds moved over. As I am reading through your past hackMDs I was also planning on adding them to that repo if you think it'd be helpful?

**kevaundray** 21:41
Hi,

Thanks for the PR. Currently if changes are made to the repo and pushed, it will compile and re-deploy the website, can you modify the CI workflow to do this for docusaurus?

RE the HackMd's, it would be good to have that information there, I'll revisit issue #2 re structure of the website (not 100% satisfied with it) and we can add them in a separate PR. Feel free to opine on what you think would make a good structure for those who have no experience with verkle tries, even broadly. 

We can start off by looking at the ethereum.org docs here : <https://ethereum.org/en/developers/docs/> to see what categories are included and the structure that was chosen (It may or may not be suitable for us)


### 2022-08-16

**controlcthenv** 02:09
Yes I can do this, I am bit busy atm but will get that through when I have time

**controlcthenv** 02:29
Sorry didn't see until now because I have ETH R & D muted except for @'s because there is just so much activity

**sky.cactus** 05:49
I find it useful to mute specific channels and categories.  This allows you to turn off the majority of the noise and still get notifications for topics you are interested in.

**controlcthenv** 12:26
I didn’t know you could mute categories, thanks for the tip!


### 2022-08-17

**controlcthenv** 17:57
CI should now be (hopefully) fixed to redeploy the website to gh pages on new pushes, but would be helpful to have your review on that, the organization name and and project name parts of Docusaurus being the relevant fields


### 2022-08-29

**funnygiulio** 16:26
Hello, is there a geth fork that already uses verkle trees?

**funnygiulio** 16:26
if yes where can I find it?

**kevaundray** 16:54
I think this is the PR to follow <https://github.com/ethereum/go-ethereum/pull/25253>

**funnygiulio** 20:04
Is there an EIP set for verkle trees

**funnygiulio** 20:04
the PR says it includes all the EIPs

**funnygiulio** 20:04
also is Cancun the verkle trie testnet?

**kevaundray** 20:45
I think it would only be referring to: <https://notes.ethereum.org/@vbuterin/verkle_tree_eip>

**kevaundray** 20:46
I think the most recent one is called Condrieu

**funnygiulio** 20:47
oh okay, time to go down in the rabbit hole

**kevaundray** 20:47
are you looking for something in particular?

**funnygiulio** 20:47
just looking on how to implement them as an EL dev

**funnygiulio** 20:47
just started diving

**funnygiulio** 20:48
I want to make Erigon sync to Condrieu as a first start

**kevaundray** 20:48
Which parts are you looking to implement from scratch (If any)?

**funnygiulio** 20:49
not from scratch, I want to port verkle trees on Erigon

**funnygiulio** 20:49
so how to convert hashed state => verkle root

**funnygiulio** 20:49
basically

**funnygiulio** 20:49
I read some articles for an high level overview but without a deep dive

**kevaundray** 20:53
Ah I see, yeah I think you mainly want to look at the section in the EIP named Tree-embedding and beyond, the implementation details before that are hidden behind the verkle libraries, so you will mainly need to acknowledge that the insert interface for verkle is `insert(key : 32bytes, value : 32bytes)`

**funnygiulio** 20:54
ooooh, I assume that key is hashed address, and value is either hashed account or hashed storage value

**funnygiulio** 20:54
well, I would also like a deep dive

**funnygiulio** 20:54
because, why not

**kevaundray** 20:54
It would be good to know exactly what questions you have in mind regarding integrating verkle tries into a client, so they can be collected into a FAQ

**funnygiulio** 20:55
I will think about some of them

**funnygiulio** 21:11
is there a verkle tree C++ library already?

**funnygiulio** 21:12
if there is not, then I will try writting one

**kevaundray** 21:20
Not that I'm aware of

**funnygiulio** 21:25
Mmmmh okay, I think I can start writting one, after I am done deep diving

**funnygiulio** 21:25
the Silkworm Team will need one eventually

**controlcthenv** 21:26
If you do C++  then have bindings for it as IIRC Nethermind is using Rust bindings right now so that would be helpful

**funnygiulio** 21:26
yeah, that is the intention, if you want to use it like that it is okay

**funnygiulio** 21:27
Silkworm is written in C++ so they need some native stuff

**controlcthenv** 21:27
Before you dive into a C++ lib if you want get familiar a CI action or similar is still needed to test parity among the implementations

**controlcthenv** 21:27
So Go/Python/Rust/etc can all be assured to function the same

**funnygiulio** 21:28
I never adopted CI

**funnygiulio** 21:28
I can do that later, now it is time for studying

**funnygiulio** 21:28
why can you not use Rust binding BTW?

**funnygiulio** 21:28
Rust is as efficient as C++ AFAIK

**funnygiulio** 21:29
also Rust is better IMO as a language overall (but you can have a different opinion)

**controlcthenv** 21:29
Oh there is no reason to one over the other, I had just figured I know Nethermind is C# and has people with a background in other C languages so it may be easier for them to use

**controlcthenv** 21:29
Although Rust's safety and similar perf may end up being a better fit

**funnygiulio** 21:29
Okay good to know

**controlcthenv** 21:30
Make sure to check out Kev's Hackmd's above in this channel btw, I found them very helpful

**controlcthenv** 21:30
and ofc Python impl, EIP, libraries etc

**funnygiulio** 21:30
I need one specifically in C++ so I need to that regardless

**funnygiulio** 21:30
Okay, yes sure


### 2022-08-30

**funnygiulio** 16:18
https://github.com/torquem-ch/verklecpp

**funnygiulio** 16:18
here is the repository, give me some time, and I will ping anyone interested once done

**funnygiulio** 16:59
Is there any IPA library for C++ out there?

**funnygiulio** 17:00
I have been searching it for a while and I cannot find it as of now

**kevaundray** 17:15
Not that I'm aware of, I'd be surprised if there were

**funnygiulio** 17:16
okay then writting a verkle library in C++ is unfeasible for now

**funnygiulio** 17:16
I will take it up again perhaps in the future

**funnygiulio** 17:17
I am not a cryptographer, I think i will focus on integrating it in Erigon

**kevaundray** 17:18
You can create FFI bindings if you want from either rust or go. I think thats what nethermind did but for the verkle trie layer

**funnygiulio** 17:18
does not makes much sense for Silkworm, if it has to be a precompile, why not use rust bindings for the entire structure

**funnygiulio** 17:19
it makes sense if it is completely in C++

**funnygiulio** 17:19
but precompiles are nasty, better having one at a higher level than one at a lower one

**kevaundray** 17:19
Ah right, yeah I think that implementing the crypto is a big undertaking, since the curve being used will unlikely be available in C++

**funnygiulio** 17:20
yeah, i underestimated the task, the technology is more novel than merkle trees

**funnygiulio** 17:20
There is much more complexity involved to implement them from scratch

**funnygiulio** 17:22
I may pick it up again in the future, but for now let's make the repository private

**kevaundray** 17:22
Yeah its quite complex, I have a document above that details all of the methods needed by the trie layer from the cryptography layer, for when you do decide to pick it up again

**kevaundray** 17:22
You can for the most part, just mock those methods and implement the trie logic

**funnygiulio** 17:23
in the meantime, I will integrate them in Erigon

**funnygiulio** 17:23
yeah that i saw, but then it would not work

**funnygiulio** 17:23
so let's see what the silkworm team decides

**kevaundray** 17:24
Yeah it would only work for ensuring that the trie logic is correct, you will need to implement the cryptography later on to make sure it is interopable.

Its mostly just a strategy to separate the two layers

**gballet** 17:24
Cancun is the name of the fork that enables verkle trees. It's the one after Shanghai and Paris

**funnygiulio** 21:07
<@353136597522448385> just a clarifications, are the keys and values of KeyValuePair always a 32 bytes hash or the value can sometimes be 0?


### 2022-08-31

**tanishqjasoria** 03:42
the keys and values are always 32 bytes.

**tanishqjasoria** 03:46
in nethermind client, i am currently use FFI bindings for rust-verkle to implement the verkle state. But I am planning to separate the cryptography layer and the trie implementation. Currently I was planning to create the bindings for the rust implementation, and implementing the trie in C#. But if you are planning to write the cryptography layer in C++, we can collaborate on that  <@687974325072035882>

**gballet** 05:36
The keys and values are always. 32 bytes _in the tree_. When it's in the proof, the keys are always 32 bytes but the values are either 32 bytes (if the value is present) or 0 bytes (if the value is absent)

**gballet** 05:46
If I may suggest a first thing that is easier to implement than a sync to condrieu - and very useful to the effort , it'd be to use erigon to do the conversion from MPT to verkle and produce a result that can be used by erigon but also other clients to sync from.

**sky.cactus** 06:59
For a bit of clarity to those following along, "Some people are hoping to get verkle trees into Cancun".  We don't even know what is going into Shanghai yet, so claiming to know what will go into Cancun seems like quite a stretch of reality to me.

**gballet** 07:35
The question was whether Cancun was a testnet, it's not, it's a fork. To clarify the clarification: Verkle trees are currently expected to land in Cancun, and are on track to be ready for that. If we hit a speed bump along the way, it will be pushed back but it is no "strech of reality" to claim they will at this stage.

**sky.cactus** 07:48
I think that is still too optimistic of a statement.  Verkle trees *spec* may be ready by Cancun, but that is often unrelated to whether something actually makes it into a network upgrade.  BLS, for example, has been ready for like 3 years or something, but it keeps getting bumped in favor of other things.

**gballet** 08:38
thank you for sharing your opinion, let's resume that conversation when Shanghai happens. In the meantime and to answer the original question, Cancun will remain the target fork block in the go code.

**funnygiulio** 12:16
Ah no, yes of course, I am not going straight for the sync, I am just playing with it a bit, but I still would first like to get those annoying hindrances (such as RLP fields out) out of the way first

**pietjepuk** 14:24
The factor in _favor_ of including it early, is that it's (at first) not touching consensus. If that's still the plan that is

**sky.cactus** 15:10
I favor getting verkle tries in.  They are an important step toward witnesses, which is an important step toward stateless clients.  I just want to make sure we are being honest to readers about the process of inclusion.  🙂

**funnygiulio** 19:01
Btw does the IPA rust repository already have C bindings?

**funnygiulio** 19:03
Thinking back, I think that writting a C++ repository is actually a good idea

**funnygiulio** 19:04
but it is better to keep it as a side project

**funnygiulio** 20:06
with this, you mean generating the Verkle Root? right?

**funnygiulio** 20:06
if you have already a tool like this, could you share it with me?

**funnygiulio** 20:10
I would rather convert the hashed state to Verkle, I think that may be better due to Erigon archittecture

**funnygiulio** 20:14
also is `Commitment` basically the `VerkleRoot`?

**kevaundray** 22:06
Nope, there are no C bindings exposed right now from the repo but nethermind should have some

**kevaundray** 22:07
Yeah but it’s good to have these as separate concepts because for example, at one point in the past we had the root as being the hash of the commitment.

This was when the commitment was 48 bytes and the hash would have shortened it to 32 bytes


### 2022-09-01

**gballet** 08:52
I mean taking the values in the MPT, and computing the verkle root, but also the internal nodes if possible, so that they could be downloaded by other clients e.g. through snap sync(doesn't have to be snap sync).
For context, given the large amount of data that needs to be converted and, consequently, the resources needed to perform the conversion, we are leaning for an approach where the conversion is performed by only a handful of nodes, and other clients will download the data from those nodes. I have a prototype implementation of this in geth in this branch https://github.com/gballet/go-ethereum/tree/verkle-conversion-goroutine-flush-rebased. This works but is very slow, and it can run out of memory if the machine doesn't have enough RAM.

**gballet** 08:52
That's indeed where Erigon shines and it could use its ETL feature not to run out of memory, as Peter Davies suggested. The second step would be to allow other clients to sync from it, somehow.

**funnygiulio** 14:18
Btw <@353136597522448385> I added a comment on your PR

**funnygiulio** 14:19
If that is actually an issue mind if I make the commit fixing it?

**funnygiulio** 14:25
ah no i see

**funnygiulio** 15:22
Btw is it expected for Pedersen hash function to take long?

**funnygiulio** 15:22
it is really slow but I am unsure if it is my fault or not

**gballet** 15:23
no it's not your fault

**gballet** 15:23
it takes a long time

**gballet** 15:24
well, it depends on how much time it takes, but it is much slower than a regular hash

**gballet** 15:24
which is one of the reasons that we're leaning towards leaving the conversion to a reduced set of nodes

**funnygiulio** 15:26
Would 6 hours to convert plainstate to pedersen sounds okay?

**funnygiulio** 15:27
With that include storage + accounts keys

**gballet** 15:27
yes

**gballet** 15:27
current estimate with my PR is 6 days, if you can do 6 hours it's definitely fine

**funnygiulio** 15:28
Wow

**funnygiulio** 15:28
Well, maybe I am doing something wrong because it is too fast

**funnygiulio** 15:28
Erigon regular hashing is 1 hour

**funnygiulio** 15:28
Thats why I asked

**funnygiulio** 15:28
But I have ETL which should make it faster now thinking about it

**gballet** 15:28
not necessarily, most of the time is spent looking for preimages because geth stores them in a way that is very inefficient for this application

**funnygiulio** 15:29
Ah okay

**funnygiulio** 15:29
Makes sense

**funnygiulio** 15:30
Well, I will see about that, let's see if I can produce a valid VT

**funnygiulio** 15:30
I am not expecting it to be right immediately

**gballet** 15:32
I can help verify at the end of the conversion

**gballet** 15:32
if you can indeed to it in 6 hours, you're welcome to err along the way 🙂

**gballet** 15:33
that would be an awesome result

**funnygiulio** 15:42
I do not know if Go-Ethereum has this optimization but what could be done is having a mapping of `address` => `versionKey` and `address + storage slot` => `storage key`

**funnygiulio** 15:42
so that on chain tip(or while catching up) this problematic may be less noticeable for already existing addresses and storage slots

**funnygiulio** 16:09
also I have a question for this https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Code

**funnygiulio** 16:09
We have got code hashes for account address in tree already

**funnygiulio** 16:10
why repeating addresses and not just use code hash

**funnygiulio** 16:10
would there not be repetion of the same code over and over

**gballet** 17:30
not sure I understand what you mean here, but if you're talking about caching the evaluation of `versionkey` from the address and the evaluation of the first storage group, we do. You have to, really, otherwise performance craters.

**gballet** 17:38
by this, do you mean that if only the code hash was used, instead of the address + code chunk, then there would be a de-duplication of all the contract using the same code? That is correct, however the catch is that you would either need to use the keccak of the code, or pedersen-hash the code. The first approach is not zk-friendly, the second means evaluating a potentially very high-order polynomial, which would be a performance killer.

**funnygiulio** 19:45
should every account have assigned a size code value? and if it does, do we make account with empty code hash set to 32 blank bytes?

**funnygiulio** 19:47
also should the code hash be the empty code hash or a code hash made of 32 void bytes

**funnygiulio** 20:06
also are storage values in little endian?


### 2022-09-02

**gballet** 12:14
the code hash is the Keccack of the code, so _not_ 32x0. Empty accounts have an assigned code size, according to the spec.

**gballet** 12:15
storage value are taken from the EVM and stored as is, so they are big endian because that's what the EVM does. Nonce, balance and code size are little endian.

**funnygiulio** 12:16
Okay thank you

**funnygiulio** 12:16
Is there some specs about value formatting?

**funnygiulio** 12:16
Anyway

**funnygiulio** 13:44
Btw, Pedersen state was generated in 13 hours with 120 GB of Disk footprint

**funnygiulio** 13:45
but I can do better, lots of leading 0s and lots of re-encryption and repetion of keys

**gballet** 15:41
everything is a 32-byte value

**gballet** 15:43
that's pretty good (for the time it took, that is)! iirc, geth was taking roughly 18h if we discounted the preimage problem, so it's the correct order of magnitude

**funnygiulio** 19:36
one last question: If we have a self destructed code, what do we do with it? we insert it in the Tree or we keep it out?

**funnygiulio** 19:36
and what about the storage slots associated with it

**funnygiulio** 21:12
Nevermind, I managed to get the answer to my question


### 2022-09-04

**funnygiulio** 15:44
I am trying to build the tree using `InsertOrdered`

**funnygiulio** 15:44
but I keep getting `err="trying to insert into hashed node"`

**funnygiulio** 15:44
these are the keys that are getting inserted and their order: ```[0 0 0 5 243 176 189 169 114 103 149 26 147 156 30 37 65 226 133 81 153 31 171 26 161 196 169 45 143 216 11 0]
[0 0 0 5 243 176 189 169 114 103 149 26 147 156 30 37 65 226 133 81 153 31 171 26 161 196 169 45 143 216 11 1]
[0 0 0 5 243 176 189 169 114 103 149 26 147 156 30 37 65 226 133 81 153 31 171 26 161 196 169 45 143 216 11 2]
[0 0 0 5 243 176 189 169 114 103 149 26 147 156 30 37 65 226 133 81 153 31 171 26 161 196 169 45 143 216 11 3]
[0 0 0 8 234 140 235 96 74 15 248 134 122 132 69 243 50 58 146 108 190 125 221 131 215 84 130 12 118 88 239 0]
[0 0 0 8 234 140 235 96 74 15 248 134 122 132 69 243 50 58 146 108 190 125 221 131 215 84 130 12 118 88 239 1]
[0 0 0 8 234 140 235 96 74 15 248 134 122 132 69 243 50 58 146 108 190 125 221 131 215 84 130 12 118 88 239 2]
[0 0 0 8 234 140 235 96 74 15 248 134 122 132 69 243 50 58 146 108 190 125 221 131 215 84 130 12 118 88 239 3]
[0 0 0 14 103 93 83 188 16 85 41 31 60 73 197 130 180 214 126 112 241 149 3 58 5 115 176 95 225 231 228 242]
[0 0 0 14 103 93 83 188 16 85 41 31 60 73 197 130 180 214 126 112 241 149 3 58 5 115 176 95 225 231 228 243]
[0 0 0 14 103 93 83 188 16 85 41 31 60 73 197 130 180 214 126 112 241 149 3 58 5 115 176 95 225 231 228 244]
[0 0 0 14 103 93 83 188 16 85 41 31 60 73 197 130 180 214 126 112 241 149 3 58 5 115 176 95 225 231 228 245]
[0 0 0 18 199 119 75 224 226 101 224 140 36 237 71 186 1 176 203 66 148 33 200 109 215 36 172 151 205 255 36 249]
[0 0 0 19 147 55 171 167 121 125 67 228 122 143 177 128 31 251 83 245 152 23 17 145 97 180 18 56 221 157 92 78]
[0 0 0 25 9 193 141 0 79 111 27 225 140 64 207 95 246 139 175 247 236 182 22 219 97 92 135 82 226 101 215 133]
[0 0 0 37 61 220 221 184 118 202 182 167 89 221 142 92 218 66 156 204 131 27 217 71 191 107 178 43 124 229 236 0]```

**funnygiulio** 15:45
any idea why this is happening? <@353136597522448385>

**funnygiulio** 15:47
they are inserted in crescent order and all keys are unique (some have the same 31 bytes prefix as per specs but different Leaf key)

**funnygiulio** 15:55
do not know if it could have some relation to it but for account version I use `[]byte{0}` as the value, like go-ethereum does

**funnygiulio** 20:54
also all the values as well are 32 bytes long except version leafs


### 2022-09-05

**gballet** 11:40
if you get this, then the values are not inserted in increasing lexicographic order, could it be that you are reusing a tree that was previously inserted into ?

**funnygiulio** 11:46
The tree is initialized with verkle.New()

**funnygiulio** 11:46
And above is the keys getting inserted so far

**funnygiulio** 11:47
And the order their order getting inserted

**gballet** 11:47
can you share a golang test reproducing this issue?

**funnygiulio** 11:48
Yes i can make one later

**gballet** 11:49
it should not have any connection, if it does it's a bug

**funnygiulio** 12:53
well, just turned out it was golang slices deallocating itself

**funnygiulio** 12:53
and corrupting the tree in the process

**funnygiulio** 18:56
is 21 hours expected for Verkle Generation, at the pace it is going, I estimate my verklization tool will finish generating the mainnet verkle tree in 21 hours(I use InsertOrdered)


### 2022-09-06

**controlcthenv** 02:26
That sounds about right for mainnet, since I know there is a discussion on how to do "The Verge" in a way that doesn't introduce an unreasonable burden on full-nodes who have to sync + verkelize their merkle db's (which could in turn take months)

**gballet** 11:51
sounds good, that's on par with what I have when I don't use preimages (early estimates tend to overshoot because there's a lot of very big contracts at the start of the account space, so it might be faster than that in the end)

**funnygiulio** 13:41
What is meant by preimage?

**gballet** 15:22
preimages = the addresses / slot numbers, not the hashes of these, that are used as MPT tree keys

**funnygiulio** 15:43
ah right, Geth do not have a plain state

**funnygiulio** 16:23
BTW, I was thinking if we could merge together code size, nonce and balance leaves

**funnygiulio** 16:24
we could represent them as a 32 bytes value made of [8 byte (nonce), 8 byte (code size) and 16 byte balance]

**funnygiulio** 16:24
btw a balance of 16 byte to overflow, must be over 340282366920938487808 ethers

**funnygiulio** 16:25
which is 2835686391007.821x current Ether circulating supply

**funnygiulio** 16:25
I think this may improve the situation?

**funnygiulio** 16:28
max code size would be 16 exabytes(not even sure where that stands)

**funnygiulio** 16:35
also, this might be a stupid consideration, but we already store address key => code hash, why do we need to also store plain contract code

**gballet** 16:36
that would unfortunately not improve the situation, because the medium-term goal is to use zk proofs, and extracting all these from zk proofs would make the circuits more complex.

**funnygiulio** 16:36
Why? What difference would it make if we change the value format

**funnygiulio** 16:36
Still the value we going to get

**gballet** 16:37
I'm not a zk expert, what I understand is they work better for functions that are 32x32 input -> 32 output

**funnygiulio** 16:37
No i understand

**funnygiulio** 16:37
But it is 32 -> 32

**gballet** 16:37
if you cram everything together, you lose that property

**gballet** 16:38
how so?

**gballet** 16:38
what I see is that if you have balance, size and nonce cramed into a single 32-byte, you have 32 -> 32x32x32

**funnygiulio** 16:38
No

**funnygiulio** 16:39
Thats not what i said, what i said is that you concatenate 8 bytes(nonce) + 8bytes(code size) + 16 bytes (balance)

**funnygiulio** 16:39
That amount to 32 bytes

**gballet** 16:39
yes

**gballet** 16:40
and if you want to prove an execution step that only accesses, e.g. balance, you need more circuitry to extract the balance into another 32 byte value

**funnygiulio** 16:41
I mean you would have to decode it and the pre append 16 leading zeroes

**funnygiulio** 16:41
It does not sound bad?

**funnygiulio** 16:42
I think maybe there are some complexities involved

**gballet** 16:42
like I said, I'm not a zk expert. My uderstanding is that, yes it makes the circuit more complex.

**gballet** 16:43
<@555483069038198827> could you please shine some light on this?

**funnygiulio** 16:43
Who wrote the zk circuit maybe he can answer the question, I might be very wrong

**tanishqjasoria** 16:45
as far as I can understand, if we concatenate the values, then we will have to add the decoding part( i.e., for balance taking first 16 byte and appending 16 zeros) to the zk circuit and that would be an issue , I guess.

**funnygiulio** 16:47
An issue in implementing it or would it make things actually way worse in terms of performance?

**gballet** 16:49
and the answer this question: the code is broken into multiple chunks, and only the code that is touched by a transaction is included.  Because this needs to be proven, the code chunks have to belong to the tree to keep the proof shorter. Af for the hash, it's not the has of the chunified code, it's the keccak.

**funnygiulio** 16:49
ah okay that makes sense

**gballet** 16:49
so it's like a marker so that we know if the code is to be stored deduplicated in the db.

**gballet** 16:50
that is my understanding, yes

**funnygiulio** 16:51
On another note, when computing the keys for code chunks, I think we can just use the initial key with the last byte increased by `i` and recomputing each time we overflow that byte, i see go-ethereum do not do that

**tanishqjasoria** 16:51
i think implementation issues, because of breaking 32 byte values into 16 bytes.

**gballet** 16:52
uh? yes it does, you might be looking at an old version

**gballet** 16:53
the PR I sent you definitely does that

**funnygiulio** 16:55
is it done automatically in `GetTreeKeyCodeChunkWithEvaluatedAddress`?

**funnygiulio** 16:55
because i see this `for i := 0; i < totalEvals; i++ {
            chunkEvals[i] = utils.GetTreeKeyCodeChunkWithEvaluatedAddress(contract.AddressPoint(), uint256.NewInt(uint64(i)*256))
        }`

**gballet** 16:56
yeah that's old code

**gballet** 16:56
oh I see, yes indeed it's not in the 'main' branch

**gballet** 16:56
my bad

**gballet** 16:57
I am working on a big update to the code that will bring all of this in the main branch, I need a couple more days to make sure that everything works

**gballet** 16:58
the outstanding change is here https://github.com/gballet/go-ethereum/pull/125/files#diff-c3757dc9e9d868f63bc84a0cc67159c1d5c22cc5d8c9468757098f0492e0658cR545

**funnygiulio** 16:58
okay thank you 🙂

**funnygiulio** 16:59
I will then fork some of your code and optimizations like in the old good days of turbo-geth 😤

**funnygiulio** 17:04
But on a more serious note, if we can get the verkle tree to be compact, it would be really nice, if it is just hard to implement I think it should at least be attempted. current Erigon is taking 1 day to generate verkle trees while Geth 6 days, so a tree more compact would be appreciated.

**gballet** 17:55
agreed, it we can make it more compact it's better. At the same time, even a 6 day generation is nothing if we have a future-proof tree structure that does not have to be updated for years. But smaller is always better.

**funnygiulio** 18:12
In any case, could you also indicate me how we then verify the verkle proof (and how to generate those headers field)

**funnygiulio** 18:12
as far as I understand only the block producers actually need the full tree


### 2022-09-08

**gballet** 07:25
for verkle proof verification, this is where it happens https://github.com/gballet/go-ethereum/blob/verkle-trie-post-merge/trie/verkle.go#L219

**gballet** 07:27
yes, that is the goal


### 2022-09-11

**ja_0001** 19:26
Hi there, I just created this repo as an idea to reunite all (non) basic material,  in order to help any person being able to first understand Verkle Tree and Stateless concepts (including coding). This is just the skeleton, what I need from you, if you are so kind, is to comment anything you feel is missing or any idea to improve it. Thank you so much. 

https://github.com/JEAlfonsoP/Verkle-Tree-and-Stateless-in-Ethereum-101

**controlcthenv** 22:37
Would you mind maybe moving this over to something like https://github.com/ethereum/verkle-dev-website/ ? There is a WIP website there to hold Verkle information for people, the repo needs some help, but if you could contribute some of what you have so far there that could be helpful

**ja_0001** 22:45
Thank you. Count on me. I will take a look on it  !


### 2022-09-12

**bridge-bot** 15:57
<dankrad> > <dankrad>  I think it's mostly ok. The only downside I can see is that you need to know the other values — e.g. you cannot access only one of them if you don't know the others. But that seems a fairly minor concern here (re @verkle_bot: <Guillaume Ballet> @dankrad could you please shine some light on this?)

**bridge-bot** 15:59
<dankrad> > <dankrad>  I guess my question is if this is a large amount of the stored data? I kind of imagine that it's a tiny part when compared to contract storage, but I don't know (re @verkle_bot: <funnygiulio> But on a more serious note, if we can get the verkle tree to be compact, it would be really nice, if it is just hard to implement I think it should at least be attempted. current Erigon is taking 1 day to generate verkle trees while Geth 6 days, so a tree more compact would be appreciated.)

**bridge-bot** 16:01
<dankrad> Thinking about it, I think it does not make any difference. accessing 3 elements in the suffix tree has very minimal overhead over accessing 1. That's what we actually optimized for. So for the witnesses and witness verification it barely matters.

For database size, I guess the only question is if you can simply store these values in a compressed form. Or is there a fundamental reason why you'd keep them as 32 byte values?

**bridge-bot** 16:02
<dankrad> If for some reason it is much easier to implement the database if you compress these values into one, and that is actually a majority of the state data storage, then yes I would agree that this is a worthy consideration


### 2022-09-13

**funnygiulio** 12:45
I can do some research on the matter

**funnygiulio** 12:45
Also from discord I just got the bridge bot


### 2022-09-18

**controlcthenv** 18:35
Made a PR to the Rust repo with some more code cleanup since I had time


### 2022-09-19

**kevaundray** 12:44
Thank you ser, skimmed it and just need to think about the naming convention, I was using capital letters to denote commitments and ignoring clippy. Though maybe it’s better to use lowercase and rely on the user using rust-analyser which shows the types

**controlcthenv** 12:53
I figured it was for mathematical notation to denote specific variables. I fixed it just because I was fixing clippy stuff in a spree, but I don’t have a preference either way, and can swap in back capital letters + clippy ignores on them if you want

**controlcthenv** 12:54
I did mean to ask you about some of the unused code which is blocking clippy CI being added back, is that leftover from previous versions or needed for future additions?

**kevaundray** 12:56
You mean like the fuzzer code?

**controlcthenv** 17:00
Some structs have unread fields, and some variables are unused

**controlcthenv** 17:00
I’m working on adding fuzzer + benchmarks back in so I can add in async

**kevaundray** 23:01
Ah I think some of those are from fields being used in tests only.

One thing I think that we can get rid of is ‘verkle_db’ it was meant to be used so that consumers could provide a key value db and then all of the necessary verkle method would be automatically implemented, but I think that clients will probably need to do this themselves based on their internal infrastructure

**kevaundray** 23:04
<@834543635587924028> saw your PR, I like the structure. Maybe I’m misreading it, are you suggesting to add “Topological Sorting” as a concrete item or was it an example for algorithms?

**controlcthenv** 23:08
Ok, do you mind if I break out tests into `/tests` folder as well, and delete `main.rs` (since rust-verkle is a lib)?

**kevaundray** 23:10
Yeah main.rs can be removed. I’d prefer to keep unit tests in the same module and put integration tests in /tests

**controlcthenv** 23:11
Ok, then this would just be `trie_fuzzer` going into `/tests` then correct?

**kevaundray** 23:12
Yeah exactly

**controlcthenv** 23:12
Ok, I can quickly add these to my PR shortly

**kevaundray** 23:12
Sounds great, thank you ser

**controlcthenv** 23:33
Glad to help, changes are on my PR now. I can do whatever you want on the `C_1` vs `c_1` thing as well btw

**kevaundray** 23:41
LGTM, we can use c_1 as in your PR.


 I think changes to those variable names might need to be first done at a higher level in docs, then propagated to implementations, so out of scope for this PR

**kevaundray** 23:41
Should be merged now ser

**controlcthenv** 23:57
🎉


### 2022-09-20

**controlcthenv** 00:24
To summarize what future changes should be pursued -
1. 10k edit + 10k proof benchmarks
2. Move code to tokio for async functions to help parallelizations efforts begin
3. Change code to use `Result<>` paradigm instead of dangerous unwraps
4. Cleanup code removing db + other unused funcs

Then could something like Verkle-Akula be built?

(then after this begins efforts of ensuring verkle lib parity alongside testnets?)

**ja_0001** 07:20
Hi. I had divided as this:

https://github.com/JEAlfonsoP/Verkle-Tree-and-Stateless-in-Ethereum-101/blob/main/Algorithms/Topological%20Sorting/Algorithms

And finally adding: Uniqueness and Hamiltonian path definition (description)

**ja_0001** 07:20
Thanks for taking a look on it.

**kevaundray** 09:52
1. Yep
2. Would have to discuss further as async and parallelisation are different concepts. It’s not immediately clear to me where you would add this 
3. Some code paths at the moment use unwraps as there should be no way to get into that particular state, I think clients would prefer a Result though, I haven’t checked in any node code to see if there are any rules to this exception.
4. Hesitant yes for the latter part

I haven’t looked at Akula in any meaningful detail, so I cannot comment 

I think Guillaume is working on modifying go-verkle to match rust-verkle

**kevaundray** 09:53
Hmm I guess I’m not sure about their relevance to verkle tries, can you elaborate?

**controlcthenv** 12:28
I phrased that poorly, I meant making some functions async with Tokio, then seeing if threading or anything beyond async could be used

**kevaundray** 13:03
Oh thats interesting, we should discuss this more. It may be help in the context of batch inserts; the current code inserts in two stages:

1. Get the "trace" of the insert; ie we create instructions that tell us all we need in order to insert into the tree
2. Execute the trace; this is the step that does the insertion and modifies the database.

For step 1, it is possible to be sped up with threading. It was what the KZG version of the code was doing.

It was also removing any extra work needed before touching the database. So if a state went from x -> y - > z , it would cut out y and just compute the diff between x and z for example

**ja_0001** 13:21
Sure. I am with this idea that a proof tree might be treated in a simpler way for vector generation (or chunk validated via a specific proof). I may be wrong but I think that based on the data structure for the proofs if uniqueness is presented (which I believe validators during time would take care of it) and a path or simple ordering (vector) could be found. I am still thinking if this is possible or not (due to size and time functionality). I do not have any problem just leaving this into my verkle-tree-101 repo (as it is for personal study) . If you want something more mathematical (algebraical) I can show you a possible model when I finish it (as I said it's just an idea). I hope this makes sense (as a possible explanation of why I was proposing to include some material for Topological Sorting), as usual feel free to point me your ideas anytime. Ty

**kevaundray** 13:26
Oh thanks for elaborating, I think it may be possible to include it in the future, though for now I think we should include the things in the docs which we know are needed. 

We can revisit topological sorting once you've hashed it out and we are certain that it does indeed help readers gain a better understanding of verkle tries. If you want me to take a look from time to time, feel free to create an issue and I can add comments/questions 🙂

**ja_0001** 13:34
Thanks Kev. I will edit the PR and will wait for your approval to proceed. !


### 2022-09-21

**controlcthenv** 02:40
I just added a proof benchmark (10s for 100,000 iterations) and insert benchmark is running now (56s for 100,000 iterations) 

Profiling insert right now, Process instructions is around 48% of total runtime so will have to look there if there is any room for improvement. Is there a good place I could post the reports and flamegraph?

**kevaundray** 14:35
Yeah those ratios make sense; we wouldn't need the reports themselves posted anywhere, just a benchmark section in the readme which shows how to compute them.

If you want to put concrete numbers, then also putting the hardware used to generate them would be good

**controlcthenv** 17:21
Ok, will add a similar section the readMe then


### 2022-09-22

**controlcthenv** 03:48
I made a PR adding over my `proof_benchmark`, I still need help on the edit one. But now moving my efforts to removing those unsafe `unwraps()` and adding a result paradigm (realized safety should come before speed otherwise we might run into more weird issues)

**newman_toonz** 06:50
Have you been attended to by a moderator?

**newman_toonz** 06:50
And how long have you been experiencing the issue?

**kevaundray** 18:07
okay sounds great, I added a comment and assigned you to the unwrap issue in question : https://github.com/crate-crypto/rust-verkle/issues/36


### 2022-10-13

**jsign** 20:44
<@353136597522448385>, <@427491045308235776>  , 👋  i've been accepted in the ethereum fellowship program. i was wondering if there's a chance to help around the verkle trie efforts.
(i'm the guy that some months ago did this pr https://github.com/crate-crypto/go-ipa/pull/18)
thanks!


### 2022-10-14

**kevaundray** 01:55
Hi Ignacio, glad to have you onboard! I think it depends on your skill set/knowledge as to what you can help with

**jsign** 13:14
Totally. I can create a doc to share with both to explain a bit my skills and interests, and maybe we can go from there. :)


### 2022-10-26

**jsign** 21:34
---
I created a document that dives into details and benchmarks around Merkle Patricia Tries and Verkle Tries, mostly around moving from Keccack to Pedersen Commitments.
Tries to cover both the theoretical angle, but also having real numbers about the overhead by benchmarking current Go implementations to be used in geth.
https://hackmd.io/@jsign/verkle-tries-exploration-about-keccak-vs-pedersen-commitments

cc <@353136597522448385> <@555483069038198827> <@427491045308235776> , open to feedback or comments!

**kevaundray** 21:48
Thanks for this! So this aims to assist in answering the question of “How slow should Verkle tries be in relation to Patricia merkle tries”

**jsign** 21:51
Yep, actually it dives into some details about what that question really means apart from "raw" numbers. 
For example, I tried to come up with amortized cost "per value" for Pedersen Commitments to have a fair comparison with Keccak. (Since PC are vector commitments, not single value ones).
So apart from the amortized cost, the remaining questions are about to come up with a reasonable assumption about how many "values" on average land on the same leaf, since the cost is linear to the non-zero values.
But that only is entirely relevant for new leaves. For updating leaves, there's another trick used by the implementation (if I connected correctly reading the code and my theoretical knowledge) that changes things a bit.
(The EIP to map account state values to addresses in the trie is mixed in the scene too)

Anyway, hopefully all this better explained there. But yeah, tried to answer that question <@427491045308235776> ! 😅

**kevaundray** 23:18
Yep makes sense 🙂 

I believe it will be reasonable to assume that the average depth will be 3/4. So that’s 3/4 mandatory scalar multiplications on each insert since modifying an inner node requires a scalar multiplication (a pedersen hash where there is only one non-zero entry)

For, how many values are updated which are close together; in the eip under “header values” values for the same address are “forced” to be neighbours. So I think the question could be rephrased to be about address access patterns


### 2022-10-28

**gballet** 09:08
Here are my comments:
- In order to be 'fair' to pedersen, keccack should also be hashing 256x32 bytes, N of them being non-zero. Factors like caching would otherwise constitute an even bigger advantage to keccak (on a processor with a 4MB cache)
- The case with 128 non-zero entries is missing from the benchmarks, which would be actually quite useful to know as it approximates a typical small contract
- Going through the datasheet of your processor, it looks pretty high-end. It'd be nice to look at it on a more limited/common machine, e.g. a rpi4. I can help with that next week.
- What you are computing in your benchmark is not a pedersen hash, it's the commitment to a leaf that has many children. While the results of this are still very interesting, what you should do is use `GetTreeKey` and not `NewLeafNode.Commit`

These numbers provide a good reference, thank you. What we would like to see as next steps:
- Isolate fp.Mul/fp.Inv numbers and benchmark that against their bst version. We are trying to figure out if there is much left to optimize in the go code, and figuring this out is a priority
- Add other benchmarks to use `GetTreeKey` and compare them against performing `keccak(addr)`, then `keccak(slot)` which represents the equivalent operation in the Ethereum MPT.
- Rename `BenchmarkFullPedersen` to `BenchmarkFullCommit`

**gballet** 09:08
hope this helps, let me know if something isn't clear

**gballet** 09:09
looking at the translated layer, it's more like 4/5 these days (much closer to 4 though)

**kevaundray** 10:01
- Is a 256x32 bytes keccak hash the average case for PMT? 

- Yeah it’s probably good to standardise the machine everyone runs on

- Comitting to a leaf of children / vector of values is the same as a pedersen hash. GetTreeKey shouldn’t give numbers that are much different in isolation, though if we can figure out the average care access pattern for it, that would be great

**jsign** 12:38
Thanks a lot for your feedback!
I'll reply in order:
- Agree. Actually, I think makes sense to also do the same (2^N)x32bytes style as I did in the Pedersen case. I'll update that in my benchmarks.
- I'll add it 👍 
- Yep, this CPU is pretty high end. I've also a Mac Book Pro. Maybe after we stabilize this set of benchmarks, we can commit to some `results` folder where record current results for our available setups (including your rpi4) to have an idea.
- I'll rename that benchmark, and ad another to benchmark the "logical key" -> "trie key" with `GetTreeKey` 👍 .  Just to confirm: with `GetTreeKey` you're refering to this function https://github.com/ethereum/go-ethereum/pull/24906/files#diff-b4012b1250cf4664a9d898d0b1e2f5b45a93ab90c9626220ee5f633fd7c61264R62 ? (that commit is from this PR https://github.com/ethereum/go-ethereum/pull/24906). (Asking to verify if it's from there, or is in `main` somewhere already? I want to make sure to target the correct version/impl)

Reg next steps:
- I'll work on it 
- 👍 
- 👍

**jsign** 12:42
> - Comitting to a leaf of children / vector of values is the same as a pedersen hash. GetTreeKey shouldn’t give numbers that are much different in isolation, though if we can figure out the average care access pattern for it, that would be great
Yes, that was my exact thinking when I created the benchmark. Under the hood they're somewhat the same, but it's true that it's worth separating just to be sure. I think mostly because the "vector preparation" stage is a bit different in both cases, but yes, the underlying EC arith ops are the same. I'll add that `GetTreeKey` bench and see if we discover something extra

**ghost.marshmallow** 20:01
Hi <@427491045308235776> 👋 I’d like to help contribute to and build out the Verkle Tree website. I’ve made this PR fixing the KaTeX rendering issue - https://github.com/ethereum/verkle-dev-website/pull/14

**kevaundray** 20:11
Hey Jefferson 👋 Thanks for the PR! I’ve merged it along with the Lagrange PR.

Feel free to take on the other issues there! There is a docusaurus related issue when you use brackets in the title for example, that may be up your alley?

**ghost.marshmallow** 20:41
Sweet. Sure thing will take a look

**bridge-bot** 21:15
<dankrad> > <dankrad>  Can I clarify whether the keccak benchmark hashes one 32-byte input or 16 32-byte inputs? That's very unclear from the document (re @verkle_bot: <ignacio (jsign)> [reply]: Thanks a lot for your feedback!
I'll reply in order:
- Agree. Actually, I think makes sense to also do the same (2^N)x32bytes style as I did in the Pedersen case. I'll update that in my benchmarks.
- I'll add it 👍 
- Yep, this CPU is pretty high end. I've also a Mac Book Pro. Maybe after we stabilize this set of benchmarks, we can commit to some `results` folder where record current results for our available setups (including your rpi4) to have an idea.
- I'll rename that benchmark, and ad another to benchmark the "logical key" -> "trie key" with `GetTreeKey` 👍 .  Just to confirm: with `GetTreeKey` you're refering to this function https://github.com/ethereum/go-ethereum/pull/24906/files#diff-b4012b1250cf4664a9d898d0b1e2f5b45a93ab90c9626220ee5f633fd7c61264R62 ? (that commit is from this PR https://github.com/ethereum/go-ethereum/pull/24906). (Asking to verify if it's from there, or is in `main` somewhere already? I want to make sure to target the correct version/impl)

Reg next steps:
- I'll work on it 
- 👍 
- 👍)

**jsign** 21:54
<@555483069038198827>, that document is showing Keccak on a single 32 byte value.
I'm working on a more general benchmark to test a single value with different sizes 2^N with N=[1, 10]

Here's my current results (in this machine, we'll try to generate results in multiple setups soon):
```
BenchmarkKeccak/size=1-16                        1234263               980.1 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=2-16                        1339491               971.4 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=4-16                        1239312               983.7 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=8-16                        1224097               967.5 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=16-16                       1257001               956.1 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=32-16                       1254214               913.3 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=64-16                       1343644               898.6 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=128-16                      1382116               836.2 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=256-16                      1000000              1353 ns/op             480 B/op          2 allocs/op
BenchmarkKeccak/size=512-16                       631677              2090 ns/op             480 B/op          2 allocs/op
BenchmarkKeccak/size=1024-16                      397764              3340 ns/op             480 B/op          2 allocs/op
```

There `size=N` means Keccak on a single value of N bytes.

**jsign** 21:55
It's a bit unfortunate that the sha3 library used here (which is the same as Geth, so trying to be realistic here), has to do 2 memory allocations for this. That adds some noise to a potential theoretical expectation.

**jsign** 22:01
Here's another benchmark that hashes 32 independent values of different sizes N:
```
BenchmarkKeccak/32_values_of_size=1-16            176301             31737 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=2-16            185247             31777 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=4-16            188013             33793 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=8-16            156852             36945 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=16-16           177480             36507 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=32-16           155421             36179 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=64-16           169831             33000 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=128-16          186926             32087 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=256-16          124524             47274 ns/op           15840 B/op         66 allocs/op
BenchmarkKeccak/32_values_of_size=512-16           84104             69537 ns/op           15840 B/op         66 allocs/op
```

**bridge-bot** 22:04
<dankrad> > <dankrad>  but MPT always hashes 16*32 bytes so that's not a good metric, right? (re @verkle_bot: <ignacio (jsign)> [reply]: @dankrad, that document is showing Keccak on a single 32 byte value.
I'm working on a more general benchmark to test a single value with different sizes 2^N with N=[1, 10]

Here's my current results (in this machine, we'll try to generate results in multiple setups soon):
```
BenchmarkKeccak/size=1-16                        1234263               980.1 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=2-16                        1339491               971.4 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=4-16                        1239312               983.7 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=8-16                        1224097               967.5 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=16-16                       1257001               956.1 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=32-16                       1254214               913.3 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=64-16                       1343644               898.6 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=128-16                      1382116               836.2 ns/op           480 B/op          2 allocs/op
BenchmarkKeccak/size=256-16                      1000000              1353 ns/op             480 B/op          2 allocs/op
BenchmarkKeccak/size=512-16                       631677              2090 ns/op             480 B/op          2 allocs/op
BenchmarkKeccak/size=1024-16                      397764              3340 ns/op             480 B/op          2 allocs/op
```

There `size=N` means Keccak on a single value of N bytes.)

**bridge-bot** 22:06
<dankrad> > BenchmarkKeccak/size=512-16                       631677              2090 ns/op             480 B/op          2 allocs/op

So this would be the relevant row?

**jsign** 22:06
Yes, that should be the relevant in that case

**bridge-bot** 22:06
<dankrad> > BenchmarkKeccak/32_values_of_size=16-16           177480             36507 ns/op           15840 B/op         66 allocs/op

Don't understand why this is different though?

**bridge-bot** 22:07
<dankrad> shouldn't it be the same?

**jsign** 22:09
Nono, that benchmark is 32 independent 16-byte values. Sorry if that was confusing.

**jsign** 22:11
TL;DR (in this machine) is that 16*32byte (512byte total) single value in Keccak is around 2 microseconds


### 2022-10-29

**jsign** 00:21
Diving into the geth MPT implementation, I realized they use a trick to get a hidden method of the sha3 library implementation that avoids allocations. (https://github.com/ethereum/go-ethereum/blob/master/crypto/crypto.go#L54-L56)
Looks like they don't always use this trick in all places where keccak is used in geth in general (e.g: for general message signing, this trick isn't used which is why I didn't notice before); but in MPT is the case.

I updated the benchmark to use this trick too.
```
BenchmarkKeccak/size=1-16                        2797274               426.5 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=2-16                        2897020               415.4 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=4-16                        2784168               425.6 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=8-16                        2779054               411.2 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=16-16                       2798808               421.6 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=32-16                       2948157               414.1 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=64-16                       3008820               383.8 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=128-16                      3251901               363.3 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=256-16                      1774090               672.0 ns/op             0 B/op          0 allocs/op
BenchmarkKeccak/size=512-16                       907388              1292 ns/op               0 B/op          0 allocs/op
BenchmarkKeccak/size=1024-16                      430816              2538 ns/op               0 B/op          0 allocs/op
```
So ~1.3 microseconds for 512 bytes now.

**jsign** 00:22
In the next days I'll do the rest of benchmark changes, and re-summarize again the results.

**bridge-bot** 08:25
<dankrad> The most interesting thing now would be good average depth estimates for MPT

**bridge-bot** 08:25
<dankrad> that is (1) average accound depth and (2) average depth of storage trees inside accounts

**jsign** 13:38
Sounds useful. I'll take a note on exploring that too. Thanks!

**jsign** 20:40
<@353136597522448385>, I was crafting the benchmark for the pedersen hash for storage slots, and I noticed something that might be a bug.
See here: https://github.com/ethereum/go-ethereum/blob/f0e4ab07b54a9796bc82b99b0bfd950a8d8da5a5/trie/utils/verkle.go#L148-L157
In L156, that looks to me it's getting the most significant byte, not the least significant byte.

To double check, I created this snippet https://go.dev/play/p/L6nCTNz9wzr, you can click "Run".
LMK if makes sense to you.

The funny part is that since `NodeWidth` is `256`, doing that `.Mod(pos, NodeWidth)`  means it's a number between [0, 255] which is 1 byte... so in this particular case you won't see this bug causing a noticeable difference since `Mod` is a single byte. 😄

**jsign** 20:40
As a "bonus", if we can assume `NodeWidth` is 256, we don't actually have to pay the cost of that bigint `Mod` and simply take the LSB of `pos` directly... that might be cheating a bit (it'd work for powers of two) and I think you targeted a generic implementation.
~~After I finish the benchmark, I can take a look if exploiting this assumption makes a significant difference.~~ (edit: done, it can save an allocation, but not much CPU since dominated by `Mod` and `Inv`, sharing results later)

**gballet** 21:48
That's true there's a bug, but not at line 156. It's when I call `Bytes()` above. It should be the uint256, not its bytes.

**jsign** 21:56
Yep. `.And(...)` should also work 👍

**gballet** 21:56
We already know it's mostly inv and mul, the question is: how much does it compare to blst?

**jsign** 21:57
Yeah, I created a benchmark to compare it with the Go bindings of blst.

**gballet** 21:58
Hmmm ok but that will be off because of the go to c boundary. What we'd really like to figure out is if there is still room for optimization in the go code

**jsign** 21:59
yes, the cgo boundary adds ~33ns (i did some test to check that) so not entirely perfect but the difference can hint if the difference is about that overhead or more.

**jsign** 22:01
<@353136597522448385>, have you ever calculated Mul or Inv directly creating a benchmark using blst directly? (I'd guess that's in C or assembly)

**jsign** 22:18
I'll try to do some benchmark directly in C... used C back in university some years ago but sounds fun :)

**gballet** 22:41
No, I was hoping you would 😇 I seem to remember Dankrad saying that he did and that he could share some stuff, do I remember that correctly <@555483069038198827>

**gballet** 22:45
btw something doesn't make sense here, because if there was indeed a bug, I would have found it a long time ago just looking at the testnet witnesses like in this block here https://explorer.condrieu.ethdevops.io/blocks/0x8826ebc98fe111ff86829bb838044b3cbbb61cd75559ed97939ae48ac2847caa I remember that the endianness is swapped somewhere, and that's probably why getting the MSB is actually getting the LSB.  It's quite late here, so I won't dig tonight, but I,m pretty sure things are correct. Now, they are probably inefficient.

**jsign** 22:46
Note what I mentioned here:
> The funny part is that since NodeWidth is 256, doing that .Mod(pos, NodeWidth)  means it's a number between [0, 255] which is 1 byte... so in this particular case you won't see this bug causing a noticeable difference since Mod is a single byte.

**jsign** 22:46
Since NodeWith is 256, LSB and MSB are the same

**jsign** 22:46
that's why you didn't notice probably

**jsign** 22:47
That `.Mod(..)` is a single byte. So LSB=MSB

**gballet** 22:47
yeah ok that makes sense

**jsign** 22:47
Let me give it a shot!


### 2022-10-31

**jsign** 22:24
<@353136597522448385> , <@427491045308235776> ,  some news here. I did a PR in my repo of benchmarks with the following changes:
- For Keccak benchmarks, we use the same hasher as go-ethereum which uses a trick for avoiding allocations. Also, it now gives representative benchmark results.
- Include benchmarks to compare Keccak and Pedersen hash for accounts and storage slots.
- Include benchmarks for finite-field inverses and multiplication, comparing go-ipa and blst (CGO).
- To be safe about comparing Go and BLST, I created some Test* to be sure both libraries have the same results. This is an obvious expectation, but I want to be sure endianess or any other potential difference isn't playing out in benchmark results.
- Create native C benchmark for Inv and Mul using blst.
- Create Makefile to do local runs easily.
- I posted the benchmark results on two different setups in the README.
- General refactors in benchmark code and namings.

The main benchmark results can be seen in the README: https://github.com/jsign/verkle-vs-patricia

I'd recommend seeing my comments in the PR https://github.com/jsign/verkle-vs-patricia/pull/1/files  (no need to review, it's merged already, just see the PR comments)
There I commented about:
- The README benchmark results, with some extra details and my opinion about it. (cc <@555483069038198827>  you might be interested in only looking at this)
- I also commented the code, if you want to double-check the benchmarks (Go or C for blst)

**kevaundray** 22:32
Very cool! (Still reading :D)

**jsign** 22:32
All these results are with the latest version of `blst`, `go-ipa`, and `go-ethereum` (beverly-hills-head version).
Before diving into some analysis of the MPT depth suggested by <@555483069038198827> , I want to check out if I see some other Go implementations of some of these things out there. I've some ideas...

**kevaundray** 22:32
It seems that benchmarking a multiplication with go-blst is a red herring because the multiplication operation is so fast

**jsign** 22:33
Yeah, I mentioned in the PR comment there that the CGO boundary is dominating there. So, only look at the C blst benchmark :)

**kevaundray** 22:34
The field multiplication code in go-ipa needs to pull an update, which should give improvements for arm. I haven't checked if they have been merged upstream yet

**jsign** 22:35
Cool. Both benchmark results are in amd64 machines.  Would be interesting to see how it behaves on ARM

**kevaundray** 22:35
So extrapolating, there is roughly a 300-400ns difference in the inversion between the go-ipa field code and the blst code

**jsign** 22:35
Also, anyone feel free to run these benchmarks locally. You only need the Go and C compiler.
With that only do: `make bench-go` and `make bench-blst`

**kevaundray** 22:40
`make bench-go` gives me:

```
cpu: Intel(R) Core(TM) i9-9980HK CPU @ 2.40GHz
BenchmarkFpInverse/go-ipa-16                      504774              1988 ns/op               0 B/op          0 allocs/op
BenchmarkFpInverse/go-blst-16                     684110              1538 ns/op              32 B/op          1 allocs/op
```

My laptop is usually down bad, so these results are expected

**kevaundray** 22:41
`make bench-blst` doesn't work off immediately:

```
cd blst-bench && ([ -f libblst.a ] || (git clone https://github.com/supranational/blst.git && ./blst/build.sh ; rm -rf blst))
Cloning into 'blst'...
remote: Enumerating objects: 4900, done.
remote: Counting objects: 100% (1234/1234), done.
remote: Compressing objects: 100% (306/306), done.
remote: Total 4900 (delta 1003), reused 1099 (delta 916), pack-reused 3666
Receiving objects: 100% (4900/4900), 1.47 MiB | 9.79 MiB/s, done.
Resolving deltas: 100% (3482/3482), done.
+ cc -O2 -fno-builtin -fPIC -Wall -Wextra -Werror -mno-avx -c ./blst/src/server.c
In file included from ./blst/src/server.c:7:
In file included from ./blst/src/keygen.c:7:
In file included from ./blst/src/consts.h:8:
./blst/src/vect.h:402:11: fatal error: 'stdlib.h' file not found
# include <stdlib.h>
          ^~~~~~~~~~
1 error generated.
cd blst-bench && cc -I . main.c libblst.a -o main && ./main && rm main
clang: error: no such file or directory: 'libblst.a'
make: *** [bench-blst] Error 1
```

**jsign** 22:41
Out of curiosity, which Go version do you have? `go version`

**kevaundray** 22:41
`go version go1.17.2 darwin/amd64`

**jsign** 22:42
yeah, that's somewhat oldish. You can update to go1.19 and probably you'll get some improvements.

**jsign** 22:42
Uhm, looks like it can't find the C standard library.

**kevaundray** 22:43
I think MSV for geth is 1.17

**jsign** 22:47
Uhm, that seems quite conservative, but looks like they say "or later" here https://github.com/ethereum/go-ethereum#building-the-source
The version listed in the `go.mod` is for "language version" (https://github.com/ethereum/go-ethereum/blob/master/go.mod#L3), and not strictly Go compiler verision.

But maybe the policy is to recommend two previous minor versions for security/stability reasons?

**kevaundray** 22:48
Yeah, I'll run it on AWS (these spurious errors usually occur for me)

**jsign** 22:50
I've to say that writing that C program felt like the "wild west" again... felt so unsafe (compared to Go or Rust). 😄

**kevaundray** 22:51
undefined behaviour is your friend 🙂

**kevaundray** 22:52
<@774033563732541451> reading the benchmarks, the go-ipa Mul operation is 10x faster than the blst one?

**jsign** 22:53
Yes, that was suprising... here's my interpretation of that: https://github.com/jsign/verkle-vs-patricia/pull/1/files#r1009912729

**jsign** 22:54
TL;DR the "go-ipa" is a red herring since the underlying impl is actually fully written in assembly hehe

**jsign** 22:55
<@427491045308235776> , actually is ~5x, not 10x

**kevaundray** 22:55
Yeah that would make sense, since the scalar field is not usually optimised. For the inversion, I think blst just has a better algorithm

**kevaundray** 22:56
yes sorry 🙂

**kevaundray** 23:05
The numbers comparing pedersen to keccak are unsuprising to me, so I guess it's now a question of how many times keccak is called vs pedersen for the same access patterns

**jsign** 23:11
I think so, yes. I guess that's where <@555483069038198827>  was trying to get to with the quetsion of average MPT depth for accounts and storage (but I'm guessing).
What we can do is also compare building a dataset of 1 million (key, value), build the MPT and the VKT, and measure the latency of adding a single next entry in both cases. That should theoretically cover that question too.

**jsign** 23:12
For Go, the elephant in the room is trying to avoid allocations as much as possible too. Not only they ask for more memory, but also create "garbage" and you'll have the GC in the background eating up to 25% of your CPU and blowing up your CPU caches.

**jsign** 23:13
I'm pretty sure that can offset many of the subtle microbenchmark differences we're seeing

**kevaundray** 23:14
Yep, though I think the 1M would need to be representative of the average usecase, so maybe you can get these keys and values from blocks instead of using a random distribution for example

**jsign** 23:14
Definitely.

**jsign** 23:15
I've a semi-synced Goerli node. (Since I don't have a big enough disk for a mainnet one :(, I've to buy some disk soon)

**jsign** 23:15
Maybe I can try getting the snapshot from Goerli and use that as a "reasonable" distribution

**kevaundray** 23:17
Yeah I think that will do, let me know if you need to borrow an AWS instance (not synced though)

**jsign** 23:19
Now that I think about it, for the "accounts" MPT I think "random" should have the same distribution?
The trie keys are the addresses, so that should be random (last 20 bytes of keccak)

**jsign** 23:19
For storage slots I agree the real data seems more important, since the distirbution of storage slots probably isn't entirely random.

**jsign** 23:20
(Please anyone correct me if wrong because can be the case!)

**kevaundray** 23:21
I don’t know about the MPT tbh, I was mainly thinking about how GetTreeKey produces the same 31 bytes for the same address in the VT case

**jsign** 23:22
Oh yeah, for VKTs makes sense since the account data is mapped to different trie keys (that should be close).

**jsign** 23:24
<@427491045308235776>, thanks for your feedback about this. I'll meditate a bit more and I'll end up doing these more e2e benchmarks with representative data soon.

**kevaundray** 23:26
Thanks for the benchmarks and the report, it’s been super helpful! 😬


### 2022-11-01

**ghost.marshmallow** 09:53
Made another PR to verkle.dev writing up the Why Verkle Trees section, want to focus on writing content to make the topic more accessible

https://github.com/ethereum/verkle-dev-website/pull/16

**kevaundray** 10:02
LGTM, linking to the server might be less resistance to breakage, if the channel moves or the name changes. Though I’m not sure how discord references channels, so it could be fine.

**bridge-bot** 11:26
<dankrad> > Inv(x) takes 1314 ns/op
Mul(a,b) takes 73 ns/op

This is 381 bit or 255 bit mul/inv?

**jsign** 12:16
the latter

**bridge-bot** 12:17
<dankrad> that's crazy! So our field ops at 27 ns are really fast then?

**bridge-bot** 12:17
<dankrad> their inv seems really good though

**jsign** 12:18
Yes, here's my opinion of why: https://github.com/jsign/verkle-vs-patricia/pull/1/files#r1009912729

**bridge-bot** 12:20
<dankrad> BenchmarkFpMul/go-ipa-16                        78093471                14.87 ns/op            0 B/op          0 allocs/op
BenchmarkFpMul/go-blst-16                       10473631

**bridge-bot** 12:20
<dankrad> sorry what are these and what are the units here?

**jsign** 12:23
The only one that you'd probably want to look at is the `ns/op`, which is the average number of nanoseconds per operation (in this case, calculating the inverse of the scalar).
The first column is the name of the test. The second is how many iterations were done to calculate the average (e.g: 78093471 inverses). Third is ns/op. Forth is how many bytes of memory a single inverse allocates. And the fifth is how many memory allocations were made (usually relevant since asking for memory takes time)

**jsign** 12:25
A clarification that might not be obvious if you don't program in Go: the `go-blst` flavor is calling blst from Go (usually called CGO; calling C from Go has a known overhead). The separate `blst` ones (the C program) is the "pure" one.

**bridge-bot** 12:28
<dankrad> 14.87 ns/op seems very fast

**bridge-bot** 12:28
<dankrad> how is that even possible?

**bridge-bot** 12:28
<dankrad> what exactly does BenchmarkFpMul/go-ipa-16 test?

**jsign** 12:33
Multiplication of random field elements, quite short impl: https://github.com/jsign/verkle-vs-patricia/blob/main/invmul_test.go#L65LL75

**bridge-bot** 12:34
<dankrad> Are you sure it's correct? It seems very fast

**jsign** 12:37
I was doubtful too... that's why I created this extra test that does the multiplication of two random field elements with go-ipa and blst and check that the result matches https://github.com/jsign/verkle-vs-patricia/blob/main/invmul_test.go#L96-L122
I'd love to have someone else see in detail these tests, but I did that test because seemed incredibly fast to me too.

**bridge-bot** 12:37
<dankrad> cool, would someone be able to double check this test maybe?

**frangio_** 15:46
hi, this looks like the right channel for my question but let me know if i'm mistaken

has there ever been a proposal to add a precompile to prove parts of the state given a block hash (or state root)? this can obviously be created as a smart contract today, but not in a forward compatible way that would automatically work with verkle state in the future

is this something we would be interested in? (and is it feasible anyway?) i think there could be some interesting applications

**bridge-bot** 17:09
<dankrad> Yes I am a big fan of introducing this

**bridge-bot** 17:10
<dankrad> basically versioning the state root and a precompile that can verify a state proof for any version

**frangio_** 18:26
if the input to the precompile is the state root, i think there's a remaining problem of verifying that a state root corresponds to a block. i believe this would also need to be done in a versioned way. could the block be versioned instead (or in addition to) the state root?

**frangio_** 19:40
alternatively could pass the block number to the precompile for versioning, so something like `verify_state(block_hash, block_number, ...)`

**jsign** 21:59
<@555483069038198827>, I think I found why `Mul` is so fast (~15ns). My benchmark still looks fine to me, but the explanation lies elsewhere.

The `go-ipa` implementation has the ability to detect if the underlying CPU has Intel ADX, which is support for some special CPU instructions that allow to have native large integer arithmetic support (in modern CPUs).
(More about this: https://en.wikipedia.org/wiki/Intel_ADX)

If I run exactly the same benchmark with a build tag `noadx` to disable this optimization, then I get (note that `-tags noadx` flag):
```
$ go test -tags noadx . -run=none -bench=BenchmarkFp -benchmem 
goos: linux
goarch: amd64
pkg: github.com/jsign/verkle-vs-patricia
cpu: AMD Ryzen 7 3800XT 8-Core Processor            
BenchmarkFpInverse/go-ipa-16              705946              1629 ns/op               0 B/op          0 allocs/op
BenchmarkFpInverse/go-blst-16             714726              1427 ns/op              32 B/op          1 allocs/op
BenchmarkFpMul/go-ipa-16                41319416                24.52 ns/op            0 B/op          0 allocs/op
BenchmarkFpMul/go-blst-16               10759808               110.6 ns/op  
```

**jsign** 21:59
So, disabling leveraging these special CPU instructions, it’s still fast ~24ns but not that fast as with the special CPU instructions. Also, looks like it’s only used for Mul since the rest of the benchmarks have similar numbers as we’ve seen before.

To triple-check, I also included a benchmark using arkworks-rs (https://github.com/arkworks-rs) which is a known Rust library usually used for zkSNARKs that have their own implementation of finite field algebra:
```
$ cargo bench -q
inverse                 time:   [2.1805 µs 2.1830 µs 2.1864 µs]                     
mul                     time:   [16.552 ns 16.559 ns 16.567 ns]                 
```
So getting a similar fast number as we saw before.

This makes me feel more comfortable with what we’ve seen (i.e: ~15ns, in ~modern CPUs). The flag to disallow the special CPU optimization clearly changes the number, plus the Rust benchmark validating that also 15ns is possible.

Despite all these interesting confirmations and explanations, the doors are still open for reviewers!

(I added both (running with noadx, and the Rust benchmark) in the benchmark repo: https://github.com/jsign/verkle-vs-patricia/pull/2/files. You can see again the README where I put these two new set of results for my desktop and laptop)


### 2022-11-02

**bridge-bot** 11:21
<dankrad> Thanks! This is super helpful


### 2022-11-03

**kevaundray** 13:28
<@740537964131647528> Merkle Tree PR looks good! If you are planning on moving onto PMT, I'd suggest to make it brief and avoid the idiosyncrasies of PMT. There's quite a bit of complexity involved with VT 😄

**tanishqjasoria** 13:29
https://github.com/herumi/mcl
<@427491045308235776> can this library be used to implement the cryptography needed for Verkle Trees?

**kevaundray** 13:33
Checked it and it has components like bigint, but it would require a bit of hand-grease to make it work.

in terms of requirements, which parts of the cryptography do you not want to implement?

**tanishqjasoria** 13:35
i cant find any lib in C# that implements the primitives to implement any kind of elliptic curve, I don't want to start from scratch implementing the basic elliptic curve operations.

**kevaundray** 13:35
one strategy is to implement an unoptimised version with the BigInt equivalent in CSharp, I can help with this, then replace it later on with C bindings

**kevaundray** 13:35
Oh scratch that then 😄

**kevaundray** 13:36
I'm guessing that all of the existing nethermind ECC code uses bindings then?

**tanishqjasoria** 13:37
there are libraries for ECC we need right now, and they are in turn bindings

**tanishqjasoria** 13:38
we have UInt256/Int256 implemented for C#

**kevaundray** 13:40
What about binding to the ECC library in rust via C? (arkworks for example has bandersnatch, then you can add the safety layer (banderwagon) in c# or you can bind to banderwagon directly

**kevaundray** 13:41
Yeah this is all you need to implement it from scratch, though I can see why you would not want to do this as its a fair amount of cryptography less the verkle trie cryptography needed

**kevaundray** 13:42
Let me know what your appetite is and I'll be happy to assist

**tanishqjasoria** 13:43
yes, that's why I didn't want to do it. Also I would have to explore a lot to understand how to do the implementation part.

**tanishqjasoria** 13:44
that is what I am working on currently - but i thought if i can find something in c/c++ it would be easier to interop.

**tanishqjasoria** 13:47
if i am up for implementing something from scratch, where should I start?

**kevaundray** 13:49
I guess want you want initially in the bindings is something like:

```
// Point methods
point_add(left : &Point, right : &Point, result : &mut Point)
point_double(x : &Point, result : &mut Point)
multi_scalar_mul(scalars : &[Field], points : &[Point], result : &mut Point)

// Scalar Methods
field_add(left : Scalar, right : &Scalar, result : &mut Scalar)
field_sub(left : Scalar, right : &Scalar, result : &mut Scalar)
field_mul(left : Scalar, right : &Scalar, result : &mut Scalar)
field_inv(x : &Scalar, result : &mut Scalar)
field_neg(x : &Scalar, result : &mut Scalar)
```

Then you would mainly only need to implement the banderwagon and verkle trie cryptography

**kevaundray** 13:49
I wrote an implementation in python from scratch, I'll push local changes and then link it

**tanishqjasoria** 13:50
okay, thanks for the help!

**kevaundray** 14:01
Added a section in the readme to specify the order that you should implement things in: https://github.com/crate-crypto/verkle-trie-ref#cryptography-modules

(All modules contain tests, so you can see exactly where your impl and the deviates from the python impl)

In general optimisations are removed, so it _should_ be easier to read

**tanishqjasoria** 14:02
thats great, thanks! will start on it right away and reach out if I need some help 😄

**ghost.marshmallow** 14:17
thanks! yea I've realised it's a tall ladder from Earth to verkle trees 😅


### 2022-11-07

**ghost.marshmallow** 09:36
Made a PR on the PMT, going to tackle the verkle trie structure next

**kevaundray** 11:54
Thanks! Have left a comment asking for clarification 🙂 

BTW If you're into POAPs, there is a POAP for some of the verkle trie repos : https://www.gitpoap.io/gp/625

**ghost.marshmallow** 15:59
sweet

**jsign** 22:46
<@353136597522448385> , <@555483069038198827> , <@427491045308235776> , I’ve some interesting news. 

I found a more efficient pure Go (no assembly, no special CPU instructions) to calculate the `Inverse(...)`. The impl _should_ be correct since it passes existing `go-ipa` tests which remain untouched.

This leads to the following improvements in our benchmarks:
```markdown
name                  old time/op    new time/op    delta
FpInverse/go-ipa-16     1.66µs ± 5%    1.12µs ± 2%  -32.34%  (p=0.000 n=15+13)
FpInverse/go-blst-16    1.42µs ± 1%    1.42µs ± 2%     ~     (p=0.955 n=13+15)
HashAddress/pedersen_hash-16    6.71µs ± 1%    6.08µs ± 2%  -9.40%  (p=0.000 n=12+15)
HashStorageSlot/pedersen_hash-16    8.45µs ± 3%    7.88µs ± 3%  -6.75%  (p=0.000 n=15+15)
PedersenCommit/non_zero_entries=1-16               39.4µs ± 1%    38.0µs ± 2%   -3.59%  (p=0.000 n=14+15)
PedersenCommit/non_zero_entries=2-16               46.5µs ± 1%    45.2µs ± 1%   -2.73%  (p=0.000 n=15+15)
PedersenCommit/non_zero_entries=4-16               60.9µs ± 2%    59.3µs ± 2%   -2.56%  (p=0.000 n=15+13)
PedersenCommit/non_zero_entries=8-16               89.7µs ± 2%    87.7µs ± 1%   -2.17%  (p=0.000 n=14+12)
PedersenUpdateCommitment/vec_num_entries=1-16      13.9µs ± 2%     8.7µs ± 3%  -37.53%  (p=0.000 n=15+15)
PedersenUpdateCommitment/vec_num_entries=4-16      13.9µs ± 3%     8.7µs ± 3%  -37.60%  (p=0.000 n=15+15)
PedersenUpdateCommitment/vec_num_entries=16-16     14.1µs ± 1%     8.7µs ± 3%  -38.32%  (p=0.000 n=13+15)
PedersenUpdateCommitment/vec_num_entries=64-16     13.9µs ± 0%     8.6µs ± 2%  -37.69%  (p=0.000 n=11+12)
PedersenUpdateCommitment/vec_num_entries=256-16    14.0µs ± 0%     8.8µs ± 2%  -37.57%  (p=0.000 n=12+12)
```

**jsign** 22:49
Which in TL;DR terms means:

- ~1.09x speedup in calculating Pedersen Hashes (i.e: trie keys for addresses and storage slots)
- ~1.60x speedup for updating a Verkle Trie leaf, since updating a single value of a leaf is dominated by transforming a EC point to a Fr (remember https://i.imgur.com/xhFqybs.png).

If you want to see more details you can:
- Check the PR I did in `go-ipa` with the new implementation of `Inverse(...)` and how I found it. (Kudos to Consensys guys): https://github.com/crate-crypto/go-ipa/pull/26 
- Check the PR in the benchmark repo I’ve been working on that shows the improvements by running again the same benchmarks, but using this new PR changes in `go-ipa`: https://github.com/jsign/verkle-vs-patricia/pull/3

Understanding this optimized Inverse implementation is out of my reach! This is beating even the BLST C benchmark. Apparently, is based on this paper https://github.com/pornin/bingcd/blob/main/doc/bingcd.pdf
Probably <@427491045308235776>  can really review that PR if looks convincing 😅

**kevaundray** 23:03
Oh nice! Checking the PR, are all of the changes from the goff tool? If so, the PR can be auto merged. I'll need to re-run it to rebase all of the new changes since last release

Would be nice if there was a way to check for new releases of goff signal a PR like dependabot 😄

**kevaundray** 23:08
<@774033563732541451> I also added a commit to convert multiple EC points to an Fr: <https://github.com/crate-crypto/go-ipa/commit/1e2c01217e049e941709ca0db25a4d12104b27e3>

But I think to benchmark it, you will need to either wait for it to upstreamed to go-verkle. This decreases the reliance on the inverse operation, but gains depend on the average case. The more children that need to be updated per level, the more efficient this is

**jsign** 23:11
For `Inverse(...)` yes, but the new generated code for all the element field operations is different for other methods and even tests. 
So.. I extracted the `Inverse (...)` new logic manually to have the least amount of changes migrated, and avoid some new `const` repetition wtih some variables renaming... but in a nutshell, the logic is the same.
The new generated code also has completely reworked the tests... I avoided updating that because if I also updated the test, it wasn't really convincing to me how to know if the new implementation does the same as the previous one... so kept the original tests.

**jsign** 23:14
> Would be nice if there was a way to check for new releases of goff signal a PR like dependabot 😄
Definitely. We could create a Github Action that runs every week on that repo, and does the whole pipeline:
1) `git clone` the gnark-crypto repo
2) Run the `geoff` tool for our case
3) Try to ~hash the folder result of the generated code, and check it against some `lastgnark.sha3` file.
If that fails, it means that there's some new thing... probably you'd get some email about a Github Action failing or something.
Maybe too automagical...

**jsign** 23:14
(Step 3 is comparing hashes since we don't have a pristine "copy" of the generated code in our repo...  if that would be the case, it might be a bit easier just comparing files. So for comparing hashes, we'd have that `lastgnark.sha3` file with the latest known hash of the current known last implementation. Hopefully isn't that confusing!)

**kevaundray** 23:17
I'll look into this!

**jsign** 23:17
Uhm, interesting. AFAIK, the current go-verkle impl only deals with single value updating, but I've seen some intentions to add "batch updating", so I guess it might be related to using that.
I can craft some benchmark in my repo to compare N-single-updating (like, how it currently works), and compare it to using this single-N-updating.

**jsign** 23:18
Or maybe that's worth doing in go-ipa as a benchmark there

**jsign** 23:18
In any case, I agree at EOD the thing that matters is how many slots in a single leaf will get touched on the average case

**kevaundray** 23:18
Yeah I think this could work. I'm surprised there is no out of the box solution for this though

**jsign** 23:20
The other option is the old friend "watch" repo  for gnark-crypto :P
[attachment: image.png]

**jsign** 23:21
But yeah, that can have some noise. Would be nice to avoid some custom GH Action.

**kevaundray** 23:23
For N updates, you can have a particular node being updated K times, and this method would be more performant the larger the K. Would the benchmark take that into consideration?

**kevaundray** 23:24
Yeah too much noise, I usually ignore github emails and notifications 😅

**kevaundray** 23:24
Oh you can watch for releases, that would work very well

**jsign** 23:26
Makes sense. Yeah, something like, compare both updating the commitment if 1 out of 256 got changed, 4 of 256, etc. I'd expect at some point for some N of 256 that your new impl will be faster than doing N times the current one. We could discover what that N number is.

**kevaundray** 23:27
Depending on the M/I ratio, it could be 2/3

**jsign** 23:28
Cool, I'll take some note to maybe play with this at some point.

**kevaundray** 23:30
Sounds good! Thanks for collecting the updated benchmarks, updating goff and making the PR 😬  

I'll review and merge it in two to five minutes, just need to double check something

**jsign** 23:31
You're welcome. Happy to find these improvements.
No rush to review!

**kevaundray** 23:45
Have merged both PRs, should now be able to merge <https://github.com/jsign/verkle-vs-patricia/pull/3>

**jsign** 23:49
Great, I'll merge that tomorrow since I want to do an extra commit to update the readme with the latest numbers (including my laptop setup).


### 2022-11-08

**gballet** 17:36
that's super cool, let me know if you need help integrating this into go-verkle, I definitely want to try running this on my block-replay benchmark

**gballet** 17:37
I've also ran the benchmarks on my arm machine and created a PR to update the README. I'm going to do the same thing with that second branch.

**jsign** 21:54
For sure. I'll create a `go-verkle` PR to update `go-ipa`. It should be quite easy since the API didn't change. I'll also run the benchmarks that are there to see how this improvement improved stuff.

**jsign** 21:55
BTW, I merged this PR.

**jsign** 22:43
<@353136597522448385>, updating `go-verkle` to this new `go-ipa` and running `go-verkle` benchmarks: https://github.com/gballet/go-verkle/pull/290

To facilitate the results to others (copy-paste from PR description):
Reg the Go benchmarks:
```
name                                        old time/op    new time/op    delta
ProofCalculation-16                            4.65s ± 1%     4.14s ± 1%  -10.88%  (p=0.008 n=5+5)
ProofVerification-16                          26.6ms ± 2%    26.4ms ± 3%     ~     (p=0.548 n=5+5)
CommitLeaves/insert/leaves/1000-16             215ms ± 1%     203ms ± 1%   -5.89%  (p=0.008 n=5+5)
CommitLeaves/insertOrdered/leaves/1000-16      238ms ± 1%     224ms ± 3%   -5.63%  (p=0.008 n=5+5)
CommitLeaves/insert/leaves/10000-16            2.46s ± 1%     2.29s ± 2%   -6.79%  (p=0.008 n=5+5)
CommitLeaves/insertOrdered/leaves/10000-16     2.50s ± 2%     2.37s ± 1%   -5.18%  (p=0.008 n=5+5)
CommitFullNode-16                             32.0ms ± 1%    30.1ms ± 1%   -5.95%  (p=0.008 n=5+5)
ModifyLeaves-16                                9.34s ± 1%     8.23s ± 1%  -11.93%  (p=0.008 n=5+5)
```
So this makes sense if we try extrapolating from my benchmarks.

Running `benchs/main.go` separate benchmaks seem to have also 1.10x speedup (in some scaled down setup). If I test the original setup (1 million pre-inserted leaves, and insert 10k leaves; I got a 5x speedup which... is quite crazy, but my bet is my machine swapping RAM (too good to be true))

Will be interesting to see what you find out running that `block-replay` benchmark. :)

**kevaundray** 23:03
I merged both branches into go-ipa master, if you meant the MultiMapToField branch

**jsign** 23:54
Created this https://github.com/gballet/go-verkle/pull/291
I'm trying to figure out at which N that new `MultiMapToBaseFieldBytes` is cheaper _per value_ than a single usual `MapToBaseFieldBytes`

Pasting here the result:
```
BenchmarkGroupToField/single-16                   793231              1506 ns/op
BenchmarkGroupToField/multiple/1-16               539619              1862 ns/op              1862 ns/value          144 B/op          6 allocs/op
BenchmarkGroupToField/multiple/2-16               520746              2251 ns/op              1125 ns/value          336 B/op          8 allocs/op
BenchmarkGroupToField/multiple/4-16               343665              3501 ns/op               875.2 ns/value        736 B/op         12 allocs/op
BenchmarkGroupToField/multiple/8-16               178898              6015 ns/op               751.8 ns/value       1530 B/op         17 allocs/op
BenchmarkGroupToField/multiple/16-16              116660             10384 ns/op               649.0 ns/value       3124 B/op         25 allocs/op
BenchmarkGroupToField/multiple/32-16               67484             17460 ns/op               545.6 ns/value       6312 B/op         39 allocs/op
BenchmarkGroupToField/multiple/64-16               35632             35094 ns/op               548.4 ns/value      12713 B/op         68 allocs/op
BenchmarkGroupToField/multiple/128-16              18733             65418 ns/op               511.1 ns/value      25435 B/op        114 allocs/op
BenchmarkGroupToField/multiple/256-16               8793            137116 ns/op               535.6 ns/value      50922 B/op        210 allocs/op
```

**jsign** 23:54
<@427491045308235776>, does this make sense from what you were expecting? Looks like starting from 2 values, it starts to get faster per value.

**jsign** 23:56
<@353136597522448385>, I could try using this new feature at least in all places in `go-verkle` that does `toFr(..)` for >=2 values, and in `for` loops (I see some cases) if you want. LMK if that sounds good and I can give it a shot.

**jsign** 23:57
(Sorry that I write so late. I dedicate time to the Fellowship program after my fulltime job 😅 )


### 2022-11-09

**kevaundray** 00:23
Yep this makes sense, seems inverse is still comparatively slow, so benefits start at 2

**kevaundray** 00:25
I’m on mobile, so I can’t parse this at the moment 😅

**kevaundray** 00:29
There is ns/op and ns/value , is the latter something you added? Trying to figure out the performance gain when you use batch trick with 2

**kevaundray** 00:30
No worries, we are nocturnal 😬

**jsign** 00:30
yes, the `ns/value` is a custom metric I added.

**jsign** 00:30
It's basically `ns/op` divided by the sub-test case N batched values

**jsign** 00:32
So for example, when batching for 64 points, it takes 35094 ns, which "per value" is ~548.4ns (35094/64)

**kevaundray** 00:32
So I compare 1506 ns/op to the ns/value for the multiple benchmarks?

**jsign** 00:32
Yes, that's the idea

**kevaundray** 00:32
Okay makes sense 🙏

**kevaundray** 00:34
So for 2 it’s 1125 ns per value versus 1506 ns per value without the batch trick — about 23% diff

**kevaundray** 00:35
Eager to see the overall diff from this 😬

**kevaundray** 00:38
PR looks good to me, changing the api to receive the slice instead of allocating in the function seems like a minor stylistic change, unless the common code path already has a slice allocated. Thank you for pointing that out in the PR though 🙏

**gballet** 05:57
Haven't tried MultiMapToField yet, I am finishing a big refactor before I can roll it in

**gballet** 05:58
sounds too good to be true, I'm going to run it on the block replay a bit later today

**gballet** 06:06
It makes no sense to apply it now, as I have this big refactor in the pipe. I'll ping you when it's ready. A couple days at most. My refactor includes using `MultiMapToField` in one location, but I'm sure that you will be able to squeeze even more.

**gballet** 06:10
You go to bed late and I rise up early... the sun never sets on the verkle empire 🤣

**gballet** 06:46
This is consistent with what Gotti announced, and that's great because there are quite a few use cases in which two `toFr` are called in a row.

**gballet** 18:58
<@427491045308235776> `MultiMapoToBaseFieldBytes` isn't quite what is needed, I think, because it returns a slice of byte arrays, when, to be useful when computing a node's commitment, it needs to calculate the base field proper, not get its bytes. So what I'd like to have is something along the lines of`MultiMapToBaseField(elements []*Element) []*Fr`, which shouldn't be too hard to write looking at the code.

**gballet** 18:59
Incidentally, there's a ~10% speedup using the new inverse method and my refactor

**gballet** 19:00
I want to try a couple more things (including `MultiMapToBaseField`) before I merge it to master.

**kevaundray** 20:17
Oh, why do you need the Field and not the bytes? 

I didn’t expose it because its seemed not necessary and having the base field (Fp) alongside the scalar field (Fr) is sometimes confusing 😅

**kevaundray** 20:17
Will check again to see the code path!

**kevaundray** 20:41
If you had it on hand, how much did the inverse method save?

Would be good to see the relationship between a x% increase in inverse leading to a y% increase in the overall code for example. (If you had it beforehand, no worries if not)


### 2022-11-10

**potuz** 02:14
<@353136597522448385> do you have a branch that you want to test with PoS, can you point me to it? I'll make the changes to prysm to try to run with your branch this weekend

**gballet** 06:51
Well, `toFr` takes the commitment to a child node (a Point) and turns it into a field element, so that it can be used to evaluate the parent node's polynomial. I agree that it returns an Fp value and not an Fr. It feels wasteful to call `Bytes` on one, and then immediately call `SetBytesLe` on the other.

**gballet** 07:07
on my block-replay test, `Inverse` itself takes 42% less time

**gballet** 07:15
that'd be great. I do have this branch: https://github.com/gballet/go-ethereum/pull/136 There's a caveat in your case: it won't perform the verkle transition, so if you have to start in pow mode and then merge, the verkle transition has to happen at genesis time, i.e. before the merge.

**potuz** 08:51
That's fine by me, do you have instructions on how to generate the genesis state? An example genesis.Json would be awesome

**gballet** 09:52
the genesis file is given in the issue : https://github.com/gballet/go-ethereum/pull/136#issuecomment-1304886725

**potuz** 09:59
thanks, I'll let you know if I have issues, I will need to change so that we do not start merged, hopefully that genesis.json does not assume  that

**gballet** 10:15
oh I see, yes it will assume that, but you can simply set the tdd to a higher value and that should do the trick

**potuz** 10:24
ah, yeah, that may work, thanks, will try this weekend. I need to find out the format of the new payload, but will look at the EIP or your code for the marshalling/unmarshalling

**kevaundray** 10:58
I can expose a method named MapToScalarField which merges the two maps together. It wouldn’t change performance but this may be an easier abstraction for clients as they are doing less and have one less endianness code path to worry about, since it’s done inside of the crypto lib

**gballet** 12:44
if it doesn't change the performance, then it's not urgent, but I guess it would be helpful to write cleaner code, yes

**kevaundray** 23:04
This should now be merged into master. You should be able to use `MultiMapToScalarField` which will implicitly call `SetBytesLe` to turn the byte array into a field element in the scalar field

**jsign** 23:25
I updated my original benchmark PR, that's 10% faster: https://github.com/gballet/go-verkle/pull/291#issuecomment-1311036587

**kevaundray** 23:38
Hmm that’s unexpected, have switched to phone so I can’t check what  the difference is or what allocs are being skipped

**jsign** 23:42
It actually makes sense. What was happening before your change is that we have to re-deserialize the slice bytes to Frs again, so that involved making another slice of Frs

**kevaundray** 23:43
Ah the alloc is from making another slice, I thought you were iterating the slice and converting to Fr

**kevaundray** 23:44
We can actually make the code a bit faster, by preallocating the slice elements <@774033563732541451> not sure if you want to do it and re-bench or I can tomorrow

**jsign** 23:45
Yes, I was actually doing that now. hehe

**jsign** 23:45
I allowed ~6% extra if the slice is somewhat biggish (bigger than 128)

**kevaundray** 23:46
Please submit a PR for that!

**jsign** 23:46
But I think we can go further and avoid allocating by switching to the other style of API that receives a `[]*Fr` for the result

**kevaundray** 23:46
Oh maybe we are talking about different things? Because we can allocate the exact amount of elements

**jsign** 23:46
So you don't create slices in `go-ipa`

**jsign** 23:47
<@427491045308235776> , maybe :) 
I'm refering to avoiding this `append` entirely https://github.com/crate-crypto/go-ipa/blob/master/banderwagon/element.go#L157

**kevaundray** 23:47
Oh yep that’s what I meant and also the line above for ys 🙂

**kevaundray** 23:48
We know the exact number of elements, so I don’t think we need to allocate extra space?

**jsign** 23:48
Oh cool, I though you were refering to doing `scalars := make([]Fr, len(elements))`

**kevaundray** 23:48
Yep I was

**jsign** 23:48
Oh, but I mean an extra thing. Not doing that entirely

**jsign** 23:48
Expect that the client send you the `[]*Fr`

**jsign** 23:48
Because usually in `go-verkle` we know where we might want those results already

**jsign** 23:49
(and if we don't, let the client allocate that slice if wants new values)

**kevaundray** 23:49
I think this is what I don’t understand, the 6% extra

**jsign** 23:49
The 6% extra is when doing `scalars := make([]Fr, len(elements))`

**kevaundray** 23:50
Yeah this makes sense, you can do one alloc in the client and re-use the slice

**kevaundray** 23:50
Why would you add 6% extra here?

**jsign** 23:51
Today we do the following in go-ipa:
```
    var scalars []fr.Element

    // Multiply x by yInv
    for i := 0; i < int(len(elements)); i++ {
        var mappedElement fp.Element

        mappedElement.Mul(&elements[i].inner.X, &yInvs[i])
        byts := mappedElement.BytesLE()

        var res fr.Element
        res.SetBytesLE(byts[:])
        scalars = append(scalars, res)
    }
```
What happens here is that `scalars` isn't preallocated. So that `append` will have to grow the slice doubling the size.

**jsign** 23:52
That produces some extra allocs that are unnecessary since we know htat `scalars` should have lenght `len(elements)`.

**jsign** 23:52
If we do that optimization, it runs 6% faster.

**jsign** 23:52
Now... that still makes the `make([]Fr, len(elements)` allocation.

**jsign** 23:52
What I mean is that we can also avoid that if we receive the resulting slice from the client.

**kevaundray** 23:52
Oh, I though you meant to pre-allocate 6% extra elements

**jsign** 23:52
Oh no

**kevaundray** 23:53
AH okay that makes sense now 😄

**jsign** 23:53
I'll do the `go-ipa` PR, and run the benchmark again letting the client decide if needs to allocate or not.

**kevaundray** 23:53
Did you change it for ys also, so L140 ?

**jsign** 23:54
uhm, no, but we should do that too!


### 2022-11-11

**kevaundray** 00:00
ElementsToBytes follows the same pattern here too!

I can’t remember if we benchmarked that already

**jsign** 00:00
<@427491045308235776> , uhm, do we need this endianness conversion from `fp.Element` to `fr.Element`?

**kevaundray** 00:02
You mean instead of doing BytesLE/SetBytesLE do Bytes/SetBytes?

**jsign** 00:06
I mean looking here:
```
    // Multiply x by yInv
    for i := 0; i < int(len(elements)); i++ {
        var mappedElement fp.Element

        mappedElement.Mul(&elements[i].inner.X, &yInvs[i])
        byts := mappedElement.BytesLE()

        var res fr.Element
        res.SetBytesLE(byts[:])
        scalars = append(scalars, res)
    }
```
There `mappedElement` is a `fp.Element`, and it gets `BytesLE()` and then `SetBytesLE(..)` to put that result into a `fr.Element` which underlying type is the same `[4]uint64`.
I'm wondering if this `BytesLE() + SetBytesLE()` is really needed; but I can be probably missing something

**jsign** 00:07
In summary my question is if doing something like: `res = mappedElement` is incorrect

**kevaundray** 00:07
Oh I see what you mean

**kevaundray** 00:07
Yeah that’s a good question

**kevaundray** 00:11
Yep so they are both backed by 4 u64s which can be seen as a 256 bit number. fp.Element will ensure that the number that the 4 u64s represent are less than some prime ‘p’

While fr.Element will ensure that the 4 u64s when interpreted as a number will be less than some prime ‘r’

**jsign** 00:13
Oh I see in the code. `SetBytesLE` makes sure we do the `Mod(..)` of the field

**kevaundray** 00:13
So I guess you can view fp as bigInt but all numbers are modulo p

**kevaundray** 00:13
Yep exactly

**jsign** 00:14
OK, and since `r` is smaller than `p` we have to do that. If we would be doing the inverse conversion, theoretically wouldn't be needed

**kevaundray** 00:15
Yep exactly*

*There can be complications depending on how you represent the number internally

**jsign** 00:16
Interesting. I'll marinate on this pattern to change from fields because maybe there's a way to avoid some things on how this works using the `sync.Pool`. I'll take some notes to take a look and see if there's something we can do about it.

**kevaundray** 00:17
Sounds good! You may be able to upstream that change to the goff tool 🙂

**jsign** 02:24
<@427491045308235776>, this is ready for review: https://github.com/crate-crypto/go-ipa/pull/30

Now I (optimistically) updated the benchs again targeting that PR branch. See here: https://github.com/gballet/go-verkle/pull/291#pullrequestreview-1176700034
I summarized the results all over again since that PR is somewhat confusing.

After all the changes (new master + assuming that go-ipa #30 gets merged), we have in `ns/value` (so, amortized cost per value):
```
name                          old ns/value   new ns/value   delta
GroupToField/multiple/1-16       1.77k ± 2%     1.68k ± 1%   -5.32%  (p=0.008 n=5+5)
GroupToField/multiple/2-16       1.10k ± 1%     0.96k ± 0%  -12.86%  (p=0.008 n=5+5)
GroupToField/multiple/4-16         834 ± 2%       692 ± 3%  -17.00%  (p=0.008 n=5+5)
GroupToField/multiple/8-16         703 ± 3%       538 ± 2%  -23.36%  (p=0.008 n=5+5)
GroupToField/multiple/16-16        592 ± 2%       446 ± 4%  -24.55%  (p=0.008 n=5+5)
GroupToField/multiple/32-16        545 ± 2%       419 ± 3%  -23.12%  (p=0.008 n=5+5)
GroupToField/multiple/64-16        522 ± 3%       411 ± 2%  -21.31%  (p=0.008 n=5+5)
GroupToField/multiple/128-16       514 ± 3%       388 ± 4%  -24.56%  (p=0.008 n=5+5)
GroupToField/multiple/256-16       500 ± 5%       378 ± 2%  -24.47%  (p=0.008 n=5+5)
```
Makes sense that savings are more the bigger it is, because of how slices grow in Go. (They ~double (not exactly, but est.) whenever they hit the capacity. So if you start with a slice with capacity zero up to length 256, it will grow more times than to, e.g, than with length 4).

<@353136597522448385>, apart from that referenced comment in the second link I shared in this message, I added some new _code_ comments in #291 that might be interesting to consider.

**gballet** 13:36
Unfortunately this last change doesn't seem to have any impact on the block replay benchmark, but if it improves the go benchmarks then it is still good to have. At this point,  `toFr` now represents under 2% of the execution time, so I'm happy to merge <@774033563732541451>'s last PR into go-verkle and look at other areas.

**gballet** 13:38
And one of these areas is point copy: it takes a lot of time, and imo it should be as cheap as copying bytes. Currently, to make a copy I have to call `Bytes` and then `SetBytesTrusted`. It could be even faster, I feel, if there was a `Copy` function that performs less checks that (it seems to me) aren't warranted in the case of a copy.

**gballet** 13:39
Also, `fp.Mul` is now the biggest time hog, so that's another area to look at.

**jsign** 13:41
do you have an example in the code about that case? if it's copying a Fp, i'd guess a direct assignement should be fine. if it's a Fp to Fr then... yeah, that's related to this convo: https://discord.com/channels/595666850260713488/824798757618188339/1040417136423743520

**jsign** 13:41
is possible that i could run that block-replay benchmark myself? (not sure if it's a benchmark in some separate branch, or needs some synced state?)

**gballet** 13:42
https://github.com/gballet/go-verkle/blob/master/ipa.go#L40

**gballet** 13:47
yes it needs some synced state but I deliberately won't share it right now because 1) it needs some cleanup that will be done in a couple weeks when I tackle the testing infra with devops 2) I don't want to derail you from what you're doing right now, what you're doing is quite useful

**jsign** 13:48
cool, thanks for your support!

**kevaundray** 13:49
One thing I don't understand from the PR, is the reason to use a slice of pointers to Frs, ie `[]*Fr` ... does the indirect help at all here? Since Fr is just an array of four elements.

<@353136597522448385> this is probably a remnant from go-verkle

**jsign** 13:50
yeah, touched on that here https://github.com/gballet/go-verkle/pull/291#discussion_r1019764609

**kevaundray** 13:52
For Copying, I think you can use this: <https://github.com/crate-crypto/go-ipa/blob/master/banderwagon/element.go#L247>

**gballet** 13:55
oh

**gballet** 13:55
yes

**kevaundray** 13:55
Ah I see, I always thought that those copys would be cheap enough since its just 4 u64's to avoid the indirection 😅  I haven't actually benchmarked that though, so could be super wrong

**gballet** 13:56
but so I feel that if I can reuse points that were previously allocated, it would save a lot of time

**gballet** 13:56
but I'll wait for Ignacio to chime on that

**kevaundray** 13:57
Yeah I think thats fair, I'll tentatively merge with that API so you can remove the replace and merge the go-verkle one!

**jsign** 13:58
Yeah, copying (multiple) 4 uint64 should be quite fast. Honestly, I don't entirely like the `[]*Fr` API since there's an implicit invariant that the slice can't be nil elements. 
Technically speaking, it's less work since you don't have to do copies when getting back on the client side. But I'm not sure that's worth it or entirely relevat to pay it as a somewhat dangerous API really.

**kevaundray** 13:59
<@353136597522448385> For geth, is it the policy that the crypto can panic, <@774033563732541451> related to the go-ipa method where it panics if the slices are not equal

**jsign** 13:59
In the grand scheme of things, I'd doubt that extra copies (if we switch to `[]Fr` ) would be relevant. But hard to know with synthetic tests which can be red herrings compared to e2e benchmarks

**kevaundray** 14:00
Think we will scan the codebases to remove all panics that can be caused by user error, like passing in the wrong slice length, but I'm not entirely certain as to what the policy is for geth

**kevaundray** 14:01
Pasting the relevant code here as a reference:

```go
func MultiMapToScalarField(result []*fr.Element, elements []*Element) {
    if len(result) != len(elements) {
        panic("MultiMapToScalarField expects the result slice to be the same length of elements")
    }
```

**gballet** 14:30
In general, an error should be returned, because having all geth clients panicking is not good. But the effect would be the same if an error was returned, so I guess it doesn't matter here.

**kevaundray** 14:31
Alright, will merge into go-ipa

**gballet** 14:32
Btw, I saw a conversation about it a couple days ago: the minimal go version that is supported by geth is now 1.18


### 2022-11-14

**kevaundray** 18:28
<@774033563732541451> I've refactored the code to use the most latest `fp` code from gnark. When you have time, can you pull the go-ipa branch `kw/gnark-merge-dep` and see if there are significant differences?

I sort of circumvented the need to check for release updates by pulling in gnark as a dep and having a wrapper package, so we just need to update the gnark-crypto dep, assuming they update goff code when they push an update

**jsign** 18:37
for sure, i can take a look today or tomorrow. i've the feeling this might lose some optimizations we did some time ago that wheren upstreamed to gnark-crypto. but we can measure again how things look like. 👍 
the benefit is it's easier to update if they add some improvement. the downside is that if we want to optimize something, we need to go the long path of proposing a change, get that merged, and released on their side to update our dep.

**kevaundray** 18:40
Sounds good!

Yeah if the change is for a method that is used inside of `fp` then we'd need to upstream it. If it's only used in the public API, then those changes are preserved.


### 2022-11-15

**jsign** 22:50
<@427491045308235776>, I summarized here the benchmark against that branch for `go-ipa` and `go-verkle`: https://hackmd.io/@jsign/Syq7DcWIs
The TL;DR is that there're regressions. Most of the regressions seem to be related to allocs (and thus some CPU impact).
The only way to potentially solve this is to look case by case why and see if:
- That relates to some optimization we did before that isn't in the original gnark-crypto
- Maybe new extra allocs in the updated version implementations.

**jsign** 22:58
So I'd guess the ideal thing would be to figure out each case, see if we can save the same allocations as we did before, and try to upstream as much as possible to gnark-crypto. (And eventually see if any impl changed in a way that we can't make it "on par" with what we have today).

**kevaundray** 23:13
Ah those look pretty bad, the delta is not large, but since they are used so often, they have a significant impact on upstream libraries

**kevaundray** 23:14
I don’t remember modifying the finite field code in any meaningful way 🤔

**kevaundray** 23:15
Most of it is auto-generated, the only thing that was changed was the endianness

**kevaundray** 23:16
The code makes use of big.Int in some places which is probably the root cause of the allocs (I’m guessing the newer code is more liberal with its usage of it)

**jsign** 23:24
we did https://github.com/crate-crypto/go-ipa/pull/18 a while ago in even a previous version of the lib. but not sure how much of that really has survived further updates

**kevaundray** 23:26
I think those changes are preserved, I only pulled down the ‘fp’ package from gnark-crypto

**jsign** 23:27
oh true. didn't touch `fp` or `fr`

**jsign** 23:27
uhm, so all this might be actually new unknown regressions

**kevaundray** 23:28
Unless the fp I pulled down is using an old goff version like what you found, though that would be weird as I’d expect them to update everything

**kevaundray** 23:28
I’ll check the release

**jsign** 23:30
oh i think it's old, yes. the Inverse(..) in this new branch https://github.com/crate-crypto/go-ipa/blob/kw/gnark-merge-dep/bandersnatch/fr/element.go#L902 feels to me is the old one that we changed.

**jsign** 23:31
let me double check...

**jsign** 23:36
~~ <@427491045308235776> , there's something weird I think.
- Current master: this is the `fp` implementation https://github.com/crate-crypto/go-ipa/blob/master/bandersnatch/fp/element.go#L908
- Your branch: this is the `fp` implementation https://github.com/crate-crypto/go-ipa/blob/kw/gnark-merge-dep/bandersnatch/fp/fp.go#L35, where `basefield` there refers to `fr`. and that `fr` is https://github.com/crate-crypto/go-ipa/blob/kw/gnark-merge-dep/bandersnatch/fr/element.go#L905 ~~

**jsign** 23:37
scratch ^. 😅

**kevaundray** 23:38
Haha no worries 🙂 yeah that basefield refers to the fr of bls12-381

**kevaundray** 23:38
It seems that the code has not changed in four months for the field generator binary in gnark

**kevaundray** 23:39
So we are using the most updated one I think

**kevaundray** 23:43
There was this PR which shows that there’s precedence to remove code if newer versions of golang make them obsolete: https://github.com/ConsenSys/gnark-crypto/pull/192

**kevaundray** 23:44
I’m guessing you used 1.18 or a fairly new version on the benchmarks?

**jsign** 23:45
Yes, 1.19. But feels to me the new allocations shouldn't be related to that.

**kevaundray** 23:46
pkg:github.com/crate-crypto/go-ipa/bandersnatch/fr

In the hackmd, should this say fp?

**jsign** 23:47
There're no benchmarks in the `bandersnatch/fp`  folder

**kevaundray** 23:48
Oh right because it’s now a type alias, the benchmarks live in the gnark-crypto crate

**kevaundray** 23:48
As fr in bls12-381

**kevaundray** 23:49
The fr benchmarks might be a red herring then as they should not have been modified

**jsign** 23:50
I think what confused me before is that, our `bandersnatch/fr`  isn't the same as the `gnark-crypto/..../fr` 
Is that fine?

**kevaundray** 23:50
Yep, the fr from bls12-381 is being used as the fp for bandersnatch and then bandersnatch defines a different fr

**jsign** 23:51
Cool, I think makes sense. Bandersnatch is a curve "inside" of BLS?

**kevaundray** 23:52
Yep exactly

**kevaundray** 23:53
On mobile right now, but tomorrow I can generate the fp again for bandersnatch using goff, so it looks exactly like it was before and you can run benchmarks locally

**jsign** 23:54
Sounds good. In any case, the benchmarks runs in `go-verkle` probably are the ones that gives the most signal. LMK whenever you have a new version, and I can run again the benchmarks of both repos so we're sure.

**kevaundray** 23:57
Sounds good, thanks for the hackmd and apologise for the confusion (might be an argument to generate fr and fp in go-ipa as it’s also less confusing to read 🤔)

**jsign** 23:57
Not problem at all.. these things are messy :)


### 2022-11-16

**ghost.marshmallow** 05:43
<@427491045308235776> made a PR on the verkle.dev repo with a write-up on verkle trie structure, getting into verkle trie territory so would appreciate a review 🙂

**kevaundray** 05:47
Sounds good, will check this out later today!


### 2022-11-17

**kevaundray** 01:55
Have merged this 🙂 One thing I think we need to explain is why each suffix node is committed to using two pedersen commitments C1 and C2 as you noted and not just 1 pedersen commitment.

I wasn’t sure if that document was the right place to put it, or if there will be a separate document focussed solely on the different types of nodes

**kevaundray** 02:04
Writing reason here incase it’s not available anywhere else: each value is 32 bytes/256 bits, but the structure which will hold the values (field elements) can only store ~253 bits of information, it essentially truncates the top 3 bits away. So we instead split the 32-byte value into its low and high 128 bit components. 

Since we can only commit to 256 things with pedersen, and each suffix node holds 256 32-byte values, when we split it up, we will have 512 values, so we need two commitments to commit to all of the values.

**jsign** 03:42
https://blog.ethereum.org/2021/12/02/verkle-tree-structure
This article was great for me to understand the underlying go-verkle implemention. It explains that with detail.

**kevaundray** 09:00
Ah forgot about that, thanks for the relink

**ghost.marshmallow** 10:59
Sweet. Ahh gotcha yea will include that in a future PR.

Is this limit of being able to commit to only 256 things an implementation detail from the spec, rather than an intrinsic mathematical property of the Pedersen commitment?

**kevaundray** 11:19
Yep it’s an implementation detail, in the past, the node width used to be 1024 instead of 256

**kevaundray** 11:21
1024 allowed for shallower tries due to more children being on a single level, but it was not nice to use since 10 bits crosses over two byte boundaries whereas 8 bits fits perfectly inside of a byte


### 2022-11-20

**controlcthenv** 02:18
Would it be possible to verify a Verkle proof on chain? Ie to just prove a node exists in a Verkle Tree

**jsign** 14:35
There was a related discussion some weeks ago about that: https://discord.com/channels/595666850260713488/824798757618188339/1037050920644653066

TL;DR: There might be a generic precompile to verify state proofs. "Generic" in the sense of possibly prepending the state root with a version number that can tell the precompile which kind of proof it should verify (e.g: MPT, VKT, VKT_v2 (if there's a future breaking change in VKTs) ,etc).
That would have some benefits:
1) You don't have to code the cryptography verifications in solidity (or assembly?) to make it efficient. So.. avoid people reinventing the wheel, or implementation risks since it can have bugs, it'd be easy to use, and the usual benefits of precompiles.
2) You can keep evolving the state trie without breaking existing contracts which aren't upgradable. (e.g: if someone wrote a concrete verifying code in solidity as mentioned in point 1, they might break in the future)
3) You can be a bit more friendly with external bridges that might be relying on proofs for things... but I'd guess they always have the option to "fix things".

Also, I think at some point you could also create an SNARK to do the verifications. I think part of the idea of the underlying cryptographic primitives in the design was making them snark-friendly... so I think in that case it can make them more succinct (less data for verification).
I'm not an expert so take this with a grain of salt, other might correct me.

**controlcthenv** 15:16
Very interesting, I had originally thought of this since I know a lot of Fraud Proofs as I understand rely on Merkle Proofs for intermediate state (which is loosely derived from Ethereum's use of Merkle Proofs IIRC), and since I was wondering both 1) How the Verge will impact Optimism's re-use of Geth and Ethereum Block Format, and 2) What the benefits of Verkle Proofs would be for Fraud Proofs

**jsign** 15:25
Yes. This switch from MPT and VKT could (and probably will) break some existing stuff. 
But as I mentioned before, I'd put each case in two buckets:
1) People that can't do nothing about it (i.e: a non-upgradable smart-contract that assumed that a MPT proof will always be possible for proving internal chain state. Not sure yet how many since you can always directly access your storage slots... but maybe for historical state, or other contract state?)
2) Pepole that can do something about it

I think L2s are in the second bucket. Also, L2s doing fraud proofs or zkProofs mostly rely on their assumptions on which trie they're using. Some of them I'd guess are using the MPT as the L1, but for example zkEVMs are using other tries that aren't MPT.. mostly for the same reasons the VKT design is using snark friendly primitives. (i.e: keccak isn't zk-friendly).
So.. at the end of the day, I think L2 will be fine. Whatever they're doing probably:
1) They've already changed MPTs to something else (e.g: zkEVMs)
2) If they're using MPTs, is up to them to keep using it in their layer... they could still use MPTs even after Ethereum switches to VKTs. Feels to me they might leap frog it directly to snarks eventually, I don't know.

**jsign** 15:28
Agree on your point that last 2) can create a tension on the strategy of having a "geth fork with the least amount of line code changes". I think that's an excellent strategy for a fork, but definitely there's a tension there.

**controlcthenv** 15:37
Yeah I don't think it will be breaking to existing rollups but rather just rely on l2geth staying on a version of Geth which uses Merkle Trees and diverging, but I think that creates an interesting challenge to the entire reason they used Geth to begin with

**controlcthenv** 15:38
Although I've always been biased and of the idea that l2's shouldn't re-use the EVM and should instead move to novel execution environments where possible

**jsign** 19:06
<@353136597522448385> , I was looking at this EIP section (https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Header-values), and it seems our implementation isn’t matching that exactly on some points. 
I want to check if these are bugs or if the EIP isn’t up to date?  (I’ll separate in messages to its easier to reply)

**jsign** 19:08
Potential bug 1: 
The EIP defines the first vector entry to `2 + 256 * len(inp)`, but in our case, in `GetTreeKey()` we do `poly[0].SetZero()` (See here: https://github.com/gballet/go-ethereum/blob/beverly-hills-head/trie/utils/verkle.go#L68).  
In rust-verkle it seems that it’s done as described in the EIP (https://github.com/crate-crypto/rust-verkle/blob/master/verkle-spec/src/util.rs#L88-L89) (thanks <@427491045308235776>  to point me there!).

If this needs to be fixed, we can hardcode that first entry to (2+64) since, as you mention in that method comment, this case of pedersen hashing has an expected number of vector entries. 
(We could even cache as a constant the Fr point corresponding to that; but not sure how aggressive we want to be there to avoid recalculating that length and transforming it to Fr so many times)

**jsign** 19:09
Potential bug 2: 
_I think_ here https://github.com/gballet/go-ethereum/blob/beverly-hills-head/trie/utils/verkle.go#L75-L79, we need to switch from `treeIndex.Bytes()` (L77), to `treeIndex.Bytes32()`. The comment `// 32-byte aligned...` is correct (matching the EIP), but `treeIndex.Bytes()` gives us a truncated byte slice (thus not 32 byte aligned). This makes that loop transform to little-endian to behave incorrectly. If we switch that to `treeIndex.Bytes32()` ,  I think it will do exactly what we want.

**jsign** 19:09
As a potential performance improvement above, it might be good to change L78 to avoid calling `len(treeIndex.Bytes())` in that loop. I’m not sure the compiler is smart enough to figure out that length is constant… so it might be doing an extra allocation in every iteration of the loop. That length can be assumed to be 32 (since with `treeIndex.Bytes()` we have the 32 byte aligned array we wanted).

**jsign** 19:36
I've two questions reg this interesting `2 + 256 * len(inp)`  decision, maybe for <@555483069038198827> since it's EIP related. I just want to validate if they make sense (sorry if are obvious questions!)

Q1: The idea there is to make the hash be different on "empty" entries vs "zeroed entries", right? e.g: if we have the hash of a vector with, say, 20 non-zero entries V be X. If we do `hash(V + [0])` we want the hash to be different.. so we need to pack the `len(..)` in the vector somehow, since the multiscalar multiplication can't really distinguish both cases. 

Q2: In the case of computing the hashes of leaf nodes in VKTs, I see we don't have this strategy of inserting the `len(..)` of the vector there. But I think that's because we're doing the "leaf marker"s? I think that is already solving the "intentional zero", so we don't need to include that length as we do for creating trie keys as in the other case?

**gballet** 19:41
There's no bug here, check line 87

**jsign** 19:42
Oh, I"m sorry 🤦‍♂️

**gballet** 19:43
You're not the first one to mention that, I'm pretty sure it it correct as it is, because of the endianness of underlying Fr. I might be wrong, I'll check tomorrow

**gballet** 19:43
I see. Yup, sounds good.

**gballet** 19:44
But in general, I agree that this loop to reverse byte order is a disgrace and it should be removed if we can

**jsign** 19:49
I think we could, `FromLEBytes(..)` end up calling go-ipa `SetBytesLE(..)` which does an extra big-endian conversion. (So, we get big-endian from `uint256.Bytes()`, then you transform to little endian, and after go-ipa switches to big-endian again).
Maybe we could use go-ipa `SetBytes(..)` which looks like the same as `SetBytesLE()` but assumes big-endian ordering. That could avoid the endianness transformation in go-ethereum.
(See here https://github.com/crate-crypto/go-ipa/blob/master/bandersnatch/fr/element.go#L703-L736)

**jsign** 20:05
<@427491045308235776> , I'm not sure how, but looks like this nice optimization from holiman got lost after the PR merge? https://github.com/crate-crypto/go-ipa/pull/22/files
Here's current `master`: https://github.com/crate-crypto/go-ipa/blob/master/bandersnatch/fr/element.go#L749
What looks weird is that I don't see any May 24 merge commit in `master`... so looks like it was never merged. I wonder if there was some force-push at some point there.

**kevaundray** 20:15
I think guillaume mentioned that breaking something in go-verkle, so it was tentatively rolled back

**kevaundray** 20:16
The behaviour should be exactly the same since Sign() is just comparing against zero

**jsign** 20:24
Interesting. I backported that change locally, and go-verkle tests pass... but maybe was a problem elsewhere. That would be surprising!

**kevaundray** 20:45
Oh I didn't check if the unoptimised code was also in the new goff generated code, as Holiman explained in an issue, we should upstream changes like that to gnark and not modify the go generated files

**jsign** 20:48
Looks like the gnark-crypto owner attempted to include it https://github.com/ConsenSys/gnark-crypto/pull/248, but was closed after.


### 2022-11-21

**gballet** 07:55
sounds about right, I now remember that this endianness-conversion loop was a workaround. I must have forgotten about it when the function with he proper ordering was added. Would you mind creating a PR for it against `gballet/go-ethereum:beverly-hills-head`?

**jsign** 12:04
sure!

**bridge-bot** 18:33
<dankrad> > <dankrad>  Q1, this seems to be a bit of a confusion. The tree key is not used to has data, only to get keys. So there is no such thing as a "zeroed entry". However the length encoding is important to distinguish hashes of say [0]*32 from [0]*64. Technically in our case all of them have the exact same input length so it's not required but wanted to make the spec a bit more future proof (re @verkle_bot: <ignacio (jsign)> I've two questions reg this interesting `2 + 256 * len(inp)`  decision, maybe for @dankrad since it's EIP related. I just want to validate if they make sense (sorry if are obvious questions!)

Q1: The idea there is to make the hash be different on "empty" entries vs "zeroed entries", right? e.g: if we have the hash of a vector with, say, 20 non-zero entries V be X. If we do `hash(V + [0])` we want the hash to be different.. so we need to pack the `len(..)` in the vector somehow, since the multiscalar multiplication can't really distinguish both cases. 

Q2: In the case of computing the hashes of leaf nodes in VKTs, I see we don't have this strategy of inserting the `len(..)` of the vector there. But I think that's because we're doing the "leaf marker"s? I think that is already solving the "intentional zero", so we don't need to include that length as we do for creating trie keys as in the other case?)

**bridge-bot** 18:36
<dankrad> Q2: I don't understand what you mean by "computing the hashes of leaf nodes". Do you mean computing the Pedersen commitment to the leaves?

Since all leaves are defined to be exactly 32 bytes, we do indeed not add the length anywhere

**jsign** 22:38
(The bridge-bot formatting is a bit confusing, but I think I understood your message)
I meant "zeroed entries" for other vector positions for the key generation. If in the future, for some reason the 6-th entry is intentionally 0x000000 the only way the hash can distinguish from a 5-th length vector is with that `len(...)` value.
So I think we're talking about the same!

**jsign** 22:44
Yes, I meant Pedersen Commitment. 
I mean the length of the vector of non-zero entries (not the length of each entry which are 32 bytes, yes).

I'll try to explain better to check if we're talking about the same.
In the leaf nodes, we have 256 entries for 128 values (low, high of each). Technically speaking, there might be entries in that 256 vector that have a value 0x00...000 not because a value was intentionally stored there, but because it's empty.

If we don't have that "leaf marker" the Pedersen Commitment in both cases (intentional 0x00000 and "empty" 0x0000) would lead to the same commitment value for the vector.
I just tried to connect that usefulness of the "leaf marker", to the `len(...)` used for generating keys (yes, different use case) on how each of them try to exclude unintentional zero entries in the vectors so the underlying hash or commitment differs in both cases.

I hope this wasn't a tongue twister and makes some sense!

**jsign** 22:46
<@353136597522448385>, I've this change ready. 
The order for review would be:
1) https://github.com/gballet/go-verkle/pull/300
2) https://github.com/gballet/go-ethereum/pull/140


### 2022-11-22

**jsign** 14:19
Guillaume Ballet7748 I ve this change

**jsign** 22:52
Question:
Reading https://notes.ethereum.org/@vbuterin/verkle_tree_eip#Tree-embedding, in particular `MAIN_STORAGE_OFFSET` being `256**31`.
Is it worth adding to the EIP as a further clarification apart from the existing `Additionally, MAIN_STORAGE_OFFSET must be a power of VERKLE_NODE_WIDTH.`, that `MAIN_STORAGE_OFFSET` should be less than: `256*2^252 - 256^32`? (Or more generally `VERKLE_NODE_WITH * ScalarFieldSize - 256^32`)

I think that `256**31` value is coming from a safe value to avoid `(MAIN_STORAGE_OFFSET + storage_key) // VERKLE_NODE_WIDTH` potentially "wrapping around" the field? (potentially writing header values or other reserved fields, which would be really bad)
Is that the case?


### 2022-11-23

**tanishqjasoria** 04:24
<@427491045308235776> i implemented the required math in native c#. it worked fine with the ref code in python. Then I tried to optimize it using the montgomery form that is used in golang implementation, but after that the polynomial and proof calculations are having some issues, would you be able to help me with that? I just need to know what changes should be made there to adjust for the montgomery form.
https://github.com/NethermindEth/bandersnatch-sharp/tree/main/src/Bandersnatch/Nethermind.Verkle.Polynomial

**kevaundray** 10:38
Hey Tanish, you should be able to test the Montgomery implementation separately from the rest of the code (it’s a way to internally represent a field element, such that modular arithmetic is faster)

**kevaundray** 10:39
I’d probably just skip that for now and implement the higher level parts for now

**kevaundray** 10:39
Since it’s not a blocker

**tanishqjasoria** 10:42
I implemented everything and everything is working fine - its just part required for proofs that started failing after I switched to the montgomery implementation.

**tanishqjasoria** 10:43
there might be some changes that are needed when we use the montgomery form with polynomials. like with the scalar multiplication in ExtendedPoint - after switching I need to covert the scalar back to normal representation before the multiplication.

**kevaundray** 11:13
Oh I see, you only ever need to come out of Montgomery form when you need to operate on the actual value of the field element, so this is the case for scalar multiplication and any toBytes methods where you want to convert the field element to a byte array

**kevaundray** 11:13
Looking at the code; could you show me where the file is for Montgomery tests?

**kevaundray** 11:13
Im on mobile, so I may have missed them

**tanishqjasoria** 14:04
i dont have any tests for that, all the modules are using the montogery implementation now.  so the test for polynomials are here: 
https://github.com/NethermindEth/bandersnatch-sharp/blob/main/src/Bandersnatch/Nethermind.Verkle.Polynomial.Test/MonomialBasisTests.cs
https://github.com/NethermindEth/bandersnatch-sharp/blob/main/src/Bandersnatch/Nethermind.Verkle.Polynomial.Test/LagrangeBasisTests.cs
the test that are commented out are failing - interpolation and vanishing polynomial.

**tanishqjasoria** 14:06
ahh okay, so technically when we use the double and add in scalar multiplication and we check for bits, we are checking on the byte array, so there also we should use the normal form. i changed it in the toBytes func but didnt do it there, that might be the issue, will have a look.
thanks!


### 2022-11-24

**gballet** 13:25
`MAIN_STORAGE_OFFSET` and `offset` are not field elements, they are just an (integer) offset in a linear, "logical" space. The value is aligned on `VERKLE_NODE_WIDTH` because we don't want to mix leaves corresponding to code chunks, with leaves corresponding to storage slots. But the offset is just used as an additional input to a hash function, so there is no risk "wrapping around" or any other type of collision (otherwise, the hash function is not a good one)

**jsign** 13:34
Yes `(MAIN_STORAGE_OFFSET + storage_key) // VERKLE_NODE_WIDTH`  is an integer in a logical space, but while calculating the trie key that is eventually mapped to a field element. I'm not sure yet if it can wrap around at the vector level since we do 16 byte splits... but `(MAIN_STORAGE_OFFSET + storage_key) // VERKLE_NODE_WIDTH` should be a number that should fit into `uint256.Int`.

**jsign** 13:36
If `MAIN_STORAGE_OFFSET` doesn't have an upper bound, the `GetTreeKeyStorageSlot(...) ` calculation could maybe produce a `GetTreeKey(address, 0, ...)` call?

**gballet** 14:10
oh I think that I see what you mean, but even then there's no wrapping. It's true that the pedersen hash will be a field element, but the MSB (the one in which not all the bits are used) is chopped off, to make a 31-byte stem. The last byte is coming from the `(MAIN_STORAGE_OFFSET + storage_key) % VERKLE_NODE_WIDTH` part. So the tree is balanced and there is no wraparound.

**jsign** 14:13
Yep. But now I was thinking again, couldn't this line overflow https://github.com/gballet/go-ethereum/blob/beverly-hills-head/trie/utils/verkle.go#L148 ?
Since we first do the addition and then the ` // VERKLE_NODE_WIDTH`.

**jsign** 14:15
Probably we'd want to use arbitrary precision big.Int for that math to be safe I think, instead of uint256.Int

**gballet** 14:18
true

**jsign** 14:25
Let me know if you want some help with a PR. But since you're in a middle of a refactor, I want to avoid potential conflicts for you.

**gballet** 14:52
thanks, indeed it's better to wait for the refactor. It shouldn't be much longer and I have a couple ideas of PRs for you to do afterwards.


### 2022-11-30

**ghost.marshmallow** 08:29
<@427491045308235776> made a new PR covering Pedersen commitments and underlying concepts - https://github.com/ethereum/verkle-dev-website/pull/21

**kevaundray** 12:38
will review in a few minutes 😄

**kevaundray** 13:35
Left some changes!

Some things to note:

- You may find it hard to swerve from short weierstrass curves to edwards curves
- It might make sense to make a distinction between groups written in additive notation versus group using the addition operation which _should_ be written in additive notation (research papers usually use multiplicative notation)
- It might be more correct to state that we use pedersen hashes and not pedersen commitments

**ghost.marshmallow** 17:01
Thxs for the feedback, will work on it!


### 2022-12-02

**jsign** 21:55
<@555483069038198827>, coming back to something you've hinted to explore some weeks ago, I created a report that analyzes the depth of MPT in mainnet both for the State Trie and Storage Tries. (Took me a while just because I had to buy a 2TiB SSD and sync a node at home; not only for this but for other future things I'm interested too)
You can access it here: https://hackmd.io/@jsign/geth-mpt-analysis

The tool I created to generate this report can be inspected here: https://github.com/jsign/verkle-vs-patricia/pull/5 (no need to look at code, just mentioning it if somebody else is interested).
Anyone with a Geth node can run this tool to reproduce the results (you have to stop it, and provide in `--chaindata` the path of the chaindata folder so the tool can access directly the leveldb database).


### 2022-12-04

**bridge-bot** 03:03
<dankrad> > <dankrad>  Very cool. This is only MPT for now? (re @verkle_bot: <ignacio (jsign)> @dankrad, coming back to something you've hinted to explore some weeks ago, I created a report that analyzes the depth of MPT in mainnet both for the State Trie and Storage Tries. (Took me a while just because I had to buy a 2TiB SSD and sync a node at home; not only for this but for other future things I'm interested too)
You can access it here: https://hackmd.io/@jsign/geth-mpt-analysis

The tool I created to generate this report can be inspected here: https://github.com/jsign/verkle-vs-patricia/pull/5 (no need to look at code, just mentioning it if somebody else is interested).
Anyone with a Geth node can run this tool to reproduce the results (you have to stop it, and provide in `--chaindata` the path of the chaindata folder so the tool can access directly the leveldb database).)

**bridge-bot** 03:04
<dankrad> I think we discussed that ideally we want the averag depth of accesses (rather than the full tree) over a number of blocks?

**jsign** 13:31
<@555483069038198827> , in my notes I had this captured that made me go back to do this:
> <dankrad> The most interesting thing now would be good average depth estimates for MPT
> <dankrad> that is (1) average accound depth and (2) average depth of storage trees inside accounts

**jsign** 13:33
But the avg depth of accesses in a block range sounds quite interesting, since that's trying to include into the equation which contracts are more frequently accessed.
Looking at the trie in general, even if ~60% SC have depth 1, if most of the transactions call SCs in the tail of the curve (e.g: uniswap) then clearly the access depth will be way higher.

**jsign** 13:40
Last Tuesday I'd a call with Guillaume and Kev. I think our next steps is trying to compare both MPT and VKTs more closely.
Guillaume has mentioned some times he has a "replay block" benchmark that I think is pretty close to what you're proposing. I'd love to run that locally, but I think he's trying to wrap it up to be available (and I'd guess it needs to share some state).

In the meantime, I'll be taking a closer look to comparing our MPT and VKT implementations on inserting 10k (or parametrizable) accounts. It's reasonable that we can still find the reasons for the current performance differences.
But ideally, the block replay benchmark is the ideal thing to be looking closely.. any other bench prob introduces some kind of artificial assumption that isn't representative of a real run. That's why I'd like to look at "block replay" benchmark when ready since seems to be the perfect target to look at.

**jsign** 13:54
After reading the above report, <@353136597522448385>  said it would be interesting to see for the branches that have an Extension node, which was the average length of those Extension nodes.
I tuned a bit the tool to answer this and leaved this running at night (not a full trie run, but 163 million leaves). 
Sharing here the results if are also interesting for others:
```
Walked 163065487 (EOA + SC) accounts:
State Trie - Extension Length:
1: 93.30% (3609877)
2: 5.74% (221891)
3: 0.56% (21654)
4: 0.31% (11882)
5: 0.09% (3410)
6: 0.01% (220)
7: 0.00% (16)
```
(I added it as an appendix in the report)


### 2022-12-08

**ghost.marshmallow** 05:52
Have amended the PR with this and the changes

**kevaundray** 13:18
LGTM, just need to re-read the part about converting curves. There should be a documentation somewhere that’s states not all curves can be converted into edwards or Montgomery, they need to have an even cofactor


### 2022-12-10

**ghost.marshmallow** 14:20
Have amended this section re: converting curve forms

**kevaundray** 16:24
Sorry approved it, but forgot to merge

**kevaundray** 16:27
<@740537964131647528> I think you also fixed the katex issue in #10 a while back ... will double check and close it


### 2022-12-11

**ghost.marshmallow** 06:02
No worries. Not sure why but the lastest commit doesn't propagate to the website

**kevaundray** 22:33
Hmm it might be a GitHub actions problem or invalid cache 🤔

**kevaundray** 22:33
I can double check tomorrow and or do a dummy PR merge to see if we can trigger it to publish to the website again


### 2022-12-15

**jsign** 22:51
<@555483069038198827>, I'm soon coming back to the discussion around trying to get some average slot access depth on real blocks execution in mainnet (compared to a ~general view of depths overall, which miss a bit the actual real "usage" distribution of contracts).
After my previous summary of that overall depth, I got hooked into some other implementation related VKTs performance improvements  that are now in review... 
So in the meantime I can jump back on getting some insight about some analysis of depth "on access", which is quite interesting.
I've some plan of using a customized Geth tracer... but I'll be more sure when jumping in in doing it. I'm mentioning it here just to keep you posted that I haven't forgot about that discussion thread, and I might have some news maybe next week, if not the following one.


### 2022-12-16

**bridge-bot** 13:08
<dankrad> awesome! Looking forward to the analysis

**bridge-bot** 13:08
<dankrad> can we get it for MPT and VT in comparison?

**jsign** 21:09
That would be interesting, but doesn't that mean that we'd need a fully migrated mainnet state from MPT to VKT?
That would allow to know the depth of the VKT for the mainnest state... and from there, we'd simply know that for all contracts (since they're all in the same trie) the expected depth in the access is the depth of the tree.
(Thinking out loud here, so correct me if wrong!).

For that full migration, we need to have access to all preimages from an archive node. I think there's some work going on by other people in preparing that, so I think could take a while to be able to do a "fair/precise" comparison.

**jsign** 21:15
<@555483069038198827>, since I only have a full node (snap synced), I can do something a bit more creative to have some angle of comparison.
What I could do is try to compare both MPT and VKTs a bit "on the fly". So while I'm tracing the execution of mainnet blocks (and collecting the MPT depth access for each LOAD/STORE slot), I could generate the corresponding VKT key on the fly (since technically I've the preimage from the VM stack).

Despite that won't tell me the depth of the VKT (since that requires migrating all the state), I could figure out how the "locality optimization" would play out.
So for example, if the txn execution accessed slots 0, 2 and 3... those would be 3 branch accesses in a MPT; but in a VKT I could figure out that those three accesses are part of the seam leaf (since they fall in the same 256 bucket (being a bit informal here)).

So, we can have an idea that transactions would move from 3 tree accesses, to 1 (in that example; in the worst case if the contract is jumping around would be the same).

Maybe a bit wildish but sounds "doable". (Thinking out loud here; so I can be missing something but I think makes sense to me)
What do you think?


### 2022-12-31

**jsign** 18:35
update reg ^, I've done most of it. things look interesting. planned to share work and summary doc next week.


### 2023-01-07

**jsign** 01:57
<@555483069038198827>, I hope it’s an interesting read: https://hackmd.io/@jsign/mpt-depth-vkt-locality-in-block-executions
If anyone is interested in how I collected this data with a native geth tracer, that's also linked in the doc.
(cc <@353136597522448385>, maybe interesting to you)


### 2023-01-13

**fakedev9999** 08:33
Hi, I'm a blockchain researcher with main interests in storage, so I was looking into Verkle Trees recently.
Really read well with your article!
I want to suggest some minor fixes but seems hackmd doesn't support that option. How should I suggest you?

**fakedev9999** 09:15
Plus, I've also read https://hackmd.io/@jsign/geth-mpt-analysis and have a few questions.
1. It says that you've walked 36772203 (EOA + SC) accounts, what are these accounts?
2. Appendix talks about "the average length of extension nodes" what does it mean?
Thanks in advance

**pietjepuk** 12:04
quick google: https://ethereum.org/en/developers/docs/accounts/ and https://ethereum.stackexchange.com/questions/39915/ethereum-merkle-patricia-trie-extension-node

**fakedev9999** 12:42
Oh actually for the first question, I was asking about the criteria how the accounts are chosen

**fakedev9999** 12:47
And for the second question, I was trying to ask what “length” means for an extension node

**fakedev9999** 12:47
I still can’t understand with the links provided 😦

**jsign** 13:20
thanks! the document has enabled comments for "signed-in" users, so I guess that might be the best way to make comments.

**jsign** 13:27
1. I mention this in a particular section (https://hackmd.io/@jsign/geth-mpt-analysis#What%E2%80%99s-the-approach-for-these-results), quoting: "The state tree was walked depth-first search, collecting information when touching leaves. If the leaf was an SC, the underlying Storage Trie was walked DFS.". So TL;DR ~depth-first search; considering the key mapping is done with a collision resistant hash function, could be considered that accounts are walked randomly.
2. In general, a "trie" tries to shorten branches compares to a "tree" if there're chunks of the key that are the same for all children. For example, say the key is 10 bytes, and you have a tree (i.e: not a trie) where each internal node is 1 byte of the key. If in that tree you have a children that doesn't share any part of the key with other children, you'll be storing 10 nodes in the tree ~"for no good reason". The idea of extension nodes in tries is to compact shared chunks of branch keys in a single node (extension node).

**jsign** 13:29
Related to 2., maybe this image will help you get the gist: https://en.wikipedia.org/wiki/Radix_tree#/media/File:Patricia_trie.svg (this isn't related to ethereum, but the idea is the same)

**fakedev9999** 23:45
Thanks a lot for a detailed explanation well understood, but few more questions related to it. 
1. I know there are around 200m accounts. Why not all but only 36m?
2. If I understood correctly, the length of the extension node is the length of the shared nibbles?


### 2023-01-14

**jsign** 14:42
1. This is also mentioned in the doc, quoting: "The results aren’t a full walk of all the trie, but that isn’t necessary. The results converge pretty fast just some minutes after start walking the tree. This happens because the keys in the trie are hashes results, so despite doing DFS, the leaves are a (logical) random sample of the whole trie."
To explain it differently if helps: you can imagine that because the keys are mapped using a hashing function, that will produce a balanced tree (on average). So you don't need to analyze many branches to already converge to the "true result". There's some variance because technically speaking the current tree is a "random sample" of 200m accounts... but it's quite minimal, and even after 1m accounts you already converge to the "true depth". The idea of walking even more accounts its to get more data about variance in extension node lengths and related. The hashing function (keccak) is also a cryptographic hashing function; that's necessary to avoid DoS vectors if somebody want's to artificially create "long branches".
2. Yes. That extension node is part of N accounts, so those N accounts share those nibbles at some point of their key. There's some interesting effects around where those extension node happen in branches, since after X number of accounts, the more and more nibbles (prefix) of keys are "fully explored" leading to branch nodes (e.g: as a extreme case, if you take 200m accounts, it's pretty clear that the first nibble won't be shared, etc)


### 2023-01-15

**fakedev9999** 02:15
Well understood with the first question, thanks. Using the hash values for the tree keys and walking the tree doing DFS will guarantee the truth in a minimal way.
Also, thanks for additional insight with the extension nodes.


### 2023-01-16

**fakedev9999** 04:46
<@774033563732541451> I was wondering, isn't walking state tries and storage tries in DFS way natural?

**fakedev9999** 05:12
Oh, never mind. I was reading your static MPT analysis and thought it was also done from blockN to blockM as the dynamic one.

**fakedev9999** 05:13
I guess DFS way means from the very left of the tree, close to 0x000000..


### 2023-01-25

**cheeky_gorilla** 13:12
Relevant to the Verkle & Stateless breakout: EthStaker has been recommending 2TB SSDs for at least 6 months already (since before the merge). 

"The Ethereum execution and consensus layer are approaching 1TB in size so a 2TB or bigger drive is recommended."

https://reddit.com/r/ethstaker/comments/rizos9/hardware_for_staking_2022_edition/
https://ethstaker.gitbook.io/ethstaker-knowledge-base/hardware/hardware-requirements


### 2023-05-03

**rudolf6** 21:40
Hi all, we will be starting our first reoccurring Verkle Implementer's Call this Friday at 2pm UTC. Please ping me if you'd like to attend  🙏 (or if you'd just like to be added for future calls)


### 2023-05-05

**potuz** 14:45
Better to ask here and apologies in advance for the noob question, I feel is early enough that I don't have any shame in asking. For background, the way currently on the CL side works if I want to know if my ex girlfriend slashed a validator 2 years ago, I could checkpoint sync a node right now (download the current beacon state) at the same time download all blocks and validate them only checking the beacon blockroot and then go back from genesis executing state transition to get to the state in question (I could do fancier things, but this is good enough to describe my question). 

Is the situation similar if I now start a Verkle node (2 years after the transition) and I want to know if my ex-girlfriend paid some ETH two years before the transition? is the mechanism the same? meaning I can download the current state in a similar form to snap sync and then all blocks, validate them all through genesis and then start regenerating the state in a pre-transition version?

**gballet** 15:02
as mentioned during the call, here is the link to the EIP requiring clients to enable preimage recording https://github.com/ethereum/EIPs/pull/6873 But we all seem to agree that spreading preimages over the network is the better solution, so this is just for reference.

**g11tech** 18:02
rollup appreciation week has already started 😆
[attachment: image.png]

**rudolf6** 20:09
Notes and recap from today's call:
https://github.com/ethereum/pm/issues/776


### 2023-05-16

**jochembrouwer** 09:28
I got a Q about Kaustinen, but since this is the channel regarding the verkle trie migration I don't think this is the right place, anyone has a pointer?

**gballet** 09:29
no it's the right place

**jochembrouwer** 09:38
Ah ok 🙂

**jochembrouwer** 09:41
At JS we have this Kaustinen block: https://github.com/ethereumjs/ethereumjs-monorepo/blob/stateManager/stateless-verkle-stateManager/packages/vm/test/api/testdata/verkleKaustinenBlock.json

If we run it, the block fails to run. The reason is that we decode transaction senders wrong. It seems that there is some change to the JSON format. For instance, legacy + access list txs now have `maxPriorityFeePerGas` instead of `gasPrice` and it also seems that `tx.to` if this is `0x`, it is meant that this is to the `null` address (i.e. this transaction is a CREATE transaction).

I fixed this and we now have 2 txs failing.

For instance, this one:

```
{
  blockHash: '0x3606c8bf399c20a09058551eea1f1b4f7df9973f6fc390afbaef80df16bb8a81',
  blockNumber: '0x12306',
  from: '0x9791ded6e5d3d5dafca71bb7bb2a14187d17e32e',
  gasLimit: '0x186a0',
  maxFeePerGas: '0x3b9b1368',
  maxPriorityFeePerGas: '0x3b9b1368',
  hash: '0xd2cdf63bb15eb4bbc655e4cca198c92305f2c6d057ac993ef6f7bacf1c518b2f',
  input: '0x2c377f89e8b86b5ab3f0a42d7de72abf0e36236b0f8b3808413eed75adbd18f704382c60d6527f2e2ae515f197908fe9a752498882a14fbef2c8c1b7cc1067635c466a85958e6360f6527fcba24c994bc47b3b2acda7f774254170e125720a726e10ceda22855f856696b9610116527fce789b987b5942fa40de0809968c8bc7',
  nonce: '0xaa595',
  to: '0x2665c0a20514cdc3fd5e18173d7b6d7ba125e5c0',
  transactionIndex: '0x2',
  value: '0x0',
  type: '0x2',
  accessList: [],
  chainId: '0x10f2c',
  v: '0x0',
  r: '0x2e6e55a09bbc97e0bb6f80d54c5e63a4604dcaa5bffadb991669792553e075b4',
  s: '0x601a59743e1704bced353df169c1bd1af188ddd6738a7032b4a6f7f9c52c3143'
}
```

If I dump the JSON of how we have decoded this specific tx, all values look fine, but the sender address itself is still wrong. Is there anything special about this transaction which I am missing? 🤔

**jochembrouwer** 09:42
It would be helpful if I could get a raw RLP of this tx, then I can compare whatever gets decoded wrong 🙂

**gballet** 09:50
we no longer use RLP, we pass the proof data in the `ExecutionPayload` as specified here: https://github.com/ethereum/consensus-specs/pull/3230 I would check with <@436244295544995840> because you should have more recent code. I don't think it makes sense to debug old code.

In any case, to answer your question: no, the tx format should be exactly the same. It is possble that, somehow, there was a bug in the version of kaustinen that generated this block, or in the json transcription.

**jochembrouwer** 09:51
Ok, great, thanks 🙂


### 2023-06-06

**rudolf6** 13:44
Verkle Implementers Call in ~15 mins. 

Agenda: https://github.com/ethereum/pm/issues/802

Link: https://meet.google.com/odf-tghm-ttu

If anyone has anything they'd like to add to the agenda please let me know

**poojaranjan** 20:43
Recording: https://youtu.be/YR474cUV74Y


### 2023-06-12

**build4c** 06:21
Hi, does verkle tree will change to kzg-based in future?

**bridge-bot** 08:38
<dankrad> no, there is no plan to change it to KZG

**build4c** 14:47
got it, thank you~

**potuz** 22:40
Is this so? There's a bunch of "ethereum.org" subpages that explicitly mention polynomial commitments whenever "verkle" is mentioned. The V is for vector (commitment) afaik.

**bridge-bot** 22:44
<ralexstokes> both concepts are pointing at the same thing here

**bridge-bot** 22:44
<ralexstokes> a vector comm is a more general idea than a poly comm

**bridge-bot** 22:44
<ralexstokes> but we are using IPAs for Verkle tries (which are vector comms but you can just write your poly's coeffs as vector elements and get a poly comm)

**potuz** 22:52
Ah fine, I interpreted <@555483069038198827>'s reply in a different way

**bridge-bot** 23:04
<dankrad> The two are very closely related: Every polynomial commitment is (trivially) a vector commitment. Every vector commitment that is also additively linear (i.e. two commitments can be added together and form a new commitment for the elementwise sum) can be turned into a polynomial commitment using IPAs (Inner Product Arguments)

We started out by trying to use KZG as our vector commitment, but it turned out simpler Pedersen commitments are a lot faster and more suitable to our usecase

**potuz** 23:06
Yeah yeah I took your answer as saying that we would implement a minimal verkle tree with Merkle proofs still for a while


### 2023-06-13

**ngweihan_eth** 03:02
hey guys! is there any wishlist for verkle tree toolings? would like to contribute to this space 🙂

**rudolf6** 06:43
Hey <@606464909907197983>, actually working on putting together an updated list. In the meantime, <@353136597522448385> and <@774033563732541451> or others here might have a few areas to explore. I’d also recommend joining the monthly Verkle Implementers Call to learn more.

**ngweihan_eth** 06:58
sure! may I know when is the next meeting being scheduled?

**rudolf6** 07:09
Yep! Currently it's scheduled for July 4. And can sign up here to be notified of all future calls: https://forms.gle/b43eWGsJX8do4B967

**ngweihan_eth** 07:14
just received it, thank you 😄

**jsign** 14:08
Not sure if you refer to internal tooling for  clients (e.g: debugging, observability, etc) or dapp  developer tooling. 
Reg the latter, something that I think can be useful for contract developers is having better understanding on the new gas accounting 
e.g: code bytecode chunks touched in common txn execution use-cases (maybe compilers can optimize for this with hints?), or understanding how your data access if affecting gas costs (e.g: see if you can pack more things into the same stem)
also, something like https://evm.storage/ but for VKT would be nice (i.e: some state explorer)

**ngweihan_eth** 14:19
thanks for the pointers, will look into it 🙂

**gballet** 18:38
Good point by <@774033563732541451> : we don't really have a state/block explorer for displaying the verkle proofs & the state. I made https://github.com/gballet/verkle-block-explorer last year but it's very bare bones, and ideally we would like to tweak a real block explorer, i.e. adapt one of the existing ones. Nonetheless, this codebase has some really useful features, like the part that takes the proof, reconstructs the tree from it, and generates an image from it.


### 2023-06-14

**rudolf6** 19:53
A recent talk by <@353136597522448385> on Verkle + Stateless, for those interested in a more high-level, introductory overview: 
https://www.youtube.com/watch?v=GFiQXNZQcRw


### 2023-06-16

**dragan2836472** 12:53
looking at the article: https://blog.ethereum.org/2021/12/02/verkle-tree-structure sentence:
"That marker is set at the 129th bit, i.e. v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = v⁽ˡᵒʷᵉʳ⁾ᵢ + 2¹²⁸ if vᵢ has been accessed before, and v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = 0 if vᵢ has never been accessed."

I guess "v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = 0" should actually be "v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = v⁽ˡᵒʷᵉʳ⁾ᵢ" ?

Also a small type here:
"The reason we need to commitments is that values have 32 bytes, but we can only store 252 bits per field element." should be "two" instead of "to"?

**jsign** 13:26
> "That marker is set at the 129th bit, i.e. v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = v⁽ˡᵒʷᵉʳ⁾ᵢ + 2¹²⁸ if vᵢ has been accessed before, and v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = 0 if vᵢ has never been accessed."
> 
> I guess "v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = 0" should actually be "v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = v⁽ˡᵒʷᵉʳ⁾ᵢ" ?
Uhm, no. "v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = 0" looks correct to me. If you do "v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = v⁽ˡᵒʷᵉʳ⁾ᵢ" then you can't not distinguish between a second (or further) write of the 0 value and the "never touched" case.
(LMK if I'm misinterpreting your point)

> Also a small type here:
> "The reason we need to commitments is that values have 32 bytes, but we can only store 252 bits per field element." should be "two" instead of "to"?
Yep, looks that's the case.

**dragan2836472** 13:37
This is my understanding: if the marker is set at the 129th bit and the value never gets deleted from a verkle tree how could the whole v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ be set to 0, that means we delete it?

For example:

never been accessed:
v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = "0b010101...(128 bits)...0" -> last zero is 129th bit (and the rest of bits from 130..256 are also zeros)-> the marker

accessed:
v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ = "0b010101...(128 bits)...1" -> last 1 is 129th bit (and the rest of bits from 130..256 zeros)-> the marker

**jsign** 13:40
> how could the whole v⁽ˡᵒʷᵉʳ ᵐᵒᵈⁱᶠⁱᵉᵈ⁾ᵢ be set to 0
It's because the default value is zero. You don't actually "set" that case, it's the default value (i.e: never touched).
The first time you touch that value, you set the marker bit forever... so no matter what future values you set there (i.e: even zero) you can always detect that this value was touched.

(Small note reg your example: the bits should be counted from the least significant bit to the most significant bit)

**dragan2836472** 13:42
aham, got it, thanks (in order to put anything in the leaf you need to access it, of course), regarding the bits, yes the representation is incorrect should be the other way 0b000....010101" (and max bits up to 252 not 256)


### 2023-06-19

**build4c** 13:19
Hi, here are some questions about verkle tree proof, I read `gballet/go-verkle` code.

my question is: why proof return so many fileds?  what they means? only proof useful?
`proof, cis, zis, yis, _ := MakeVerkleMultiProof(root, [][]byte{ffx32KeyTest})`

I also found a `SerializeProof(proof *Proof) (*VerkleProof, StateDiff, error)`, what they means?  the stateDiff used to recover state?

see code here: https://github.com/gballet/go-verkle/blob/master/proof_test.go#L44

https://github.com/gballet/go-verkle/blob/master/proof_ipa.go#L151

**gballet** 13:24
For the first question, these are the elements needed to construct the proof, as described in this document: https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html

For the second question, state diff tracks the difference in the state before and after the execution of the block. It is described here: https://github.com/ethereum/consensus-specs/blob/509fbb2c5ca74d93e9d0c3b3532be4c7214e1cd5/specs/_features/verge/beacon-chain.md

**build4c** 13:31
Thank you, one more question:
here is a sparse verkle tree, max level is 7, I found the deeper level has larger proof size? I only count serialized proof size. The proof will change in diff level? may 32 byte every level?
[attachment: image.png]

**gballet** 15:09
yes, the proofs get larger as the tree gets deeper as adding one level means adding a new C, yi and zi for each level.

**build4c** 15:31
Thanks your patient reply~ <@353136597522448385>


### 2023-06-20

**ngweihan_eth** 01:46
hi team, I'm trying to run a local node and sync with the beverly-hills testnet , but had the following issue:

Command:
```
./geth --datadir=$PWD/execution \
    --http --http.api="net,eth,debug,engine,web3"  \
    --ws --ws.api="net,eth,debug,engine,web3" \
    --http.corsdomain="*" --networkid=90210 \
    --syncmode=full --authrpc.addr=0.0.0.0 \
    --authrpc.vhosts="*" --authrpc.jwtsecret=/tmp/jwtsecret \
    --bootnodes="enode://80485311e1f22ab86630db23d5d77b7c67d535c7c2aa6df99f10b63250602b230093143b49b40640b227b97eb226c01eaed5a4eb5d66349d78371515b243f4cb@134.122.74.110:30303"
```

Output:
```
panic: node 61af776ae2f43651ea11ff0c0cf2e97e074366970cc5a90f32ae878cece06bda: decode error: rlp: expected List
```

I followed this guide: https://notes.ethereum.org/@gballet/S1GyaQGYi

May I know if there are any known fixes?

**parithosh** 08:42
https://kaustinen.ethpandaops.io/ is the canonical devnet for now, so please try out that one

**gballet** 08:46
there are two problems: the first one is that you are indeed trying to run beverly hills, that has been decommissioned. As Pari said: Kaustinen is the one to go. The other one is that you most likely didn't do the `geth init` part of the checklist.

**ngweihan_eth** 08:54
Oh, my bad, thanks!


### 2023-06-25

**build4c** 03:17
Hi, is there some data about verkle tree vs merkle tree in eth mainnet dataset comparison? about storage size? state root calculation? proof size?  etc.

**jsign** 18:59
We've been using more and more recent network state to run some benchmarks, but I don't think (guillaume may correct me) we have come to any full or overlay migration close to the tip yet.
Even if that's the case, I don't we have final-ish numbers to be sure about storage size since there's currently some effort in trying to see how VKT play with path-base state storage in Geth... the Geth team has some ideas around how to optimize internal tree node serialization exploiting some benefits of PBSS, which could could definitely compress total storage size compared with "hash based" node storage. This is work in progress but we might know more concrete numbers soon. Of course, depending on how clients are storing state, the answer to this question may differ.

Reg "state root calculation" I'm not sure what do you mean. The state root in VKT is an elliptic curve point of the Bandersnatch elliptic curve, which serialized can be thought as a 32 byte chunk. If you mean "how it's calculated", it is a similar idea to the Merkle Patricia Trie but using vector commitments of a much wider/shallower tree instead of hashing. I'd recommend taking a look at https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html  "Connection to verkle tries" section to get a good general idea.

Reg "proof size" that would depend on each block. The proof size isn't constant and depends on how many values are "opened" in the block execution. The proof is basically a list of (commitments, eval point, value) and a single Inner Product Argument proof. (The "Introduction" section of https://dankradfeist.de/ethereum/2021/07/27/inner-product-arguments.html can give you more details). I guess we could get an estimation by doing historic analysis on how many openings were needed in the last X blocks in mainnet and get a rough number.


### 2023-06-26

**build4c** 07:01
Thank you <@774033563732541451> ,  I will investigate them more.


### 2023-07-03

**ngweihan_eth** 01:00
Hi team, I was curious about the effect of adding Verkle proofs in the block, particularly on how the proof size affects the block size.

Referring to the picture below (taken from https://www.youtube.com/watch?v=RGJOQHzg3UQ), the Verkle proof size is estimated to be around 1.5MB.

Comparing to the current Ethereum block size, it's about 0.12MB (https://ycharts.com/indicators/ethereum_average_block_size).

How would the 10x increase in block size affect the network?
[attachment: image.png]

**bridge-bot** 09:52
<dankrad> This is a maximum, not an average!


### 2023-07-04

**ngweihan_eth** 00:53
Got it. What's the estimated average block size?

**ngweihan_eth** 03:03
Hi team, would like to ask, is it theoretically possible to verify a commitment of a node using the full compressed proof?

For example, in the picture below, I have generated a proof for 1 key-value pair, and would like to use the proof to verify against the commitment of the highlighted node.

The naive method I used to test in the go-verkle codebase is by slicing cis, zis and yis which corresponds to the targetted node. Something like:

```
proof, cis, zis, yis, _ := MakeVerkleMultiProof(root, [][]byte{zeroKeyTest})

partialCis := cis[0]
partialZis := zis[0]
partialYis := yis[0]

VerifyVerkleProof(proof, partialCis, partialZis, partialYis, cfg)
```
But the verification returns false. 

Im still new to the cryptography behind VT, hope to get some pointers on this. Thank you! 😄
[attachment: image.png]

**jsign** 12:02
Yes, that check failing is expected.

So the reason for “why” that’s the case can go as deep as you might want to dig. :)

The ELI5 answer is that the `MakeVerkleMultiProof(...)` call you did generate a proof of the tree keys `{zeroKeyTest}` (i.e: a single key in your example). That creates proof that involves proving openings of many nodes in the tree. Verifying this proof could be considered somewhat “atomic” (I’m inventing this term). You can only verify that same original claim and not some part of it.

The underlying reason is that the proof aggregates inner product argument proofs, where all opening are “compressed” to a new (single) polynomial. The verifier needs the original openings (claims) to “reconstruct” what it needs to know which that “compressed” polynomial is so that it can verify the proof.  (Deeper insight: the prover and verifier not agreeing on the inputs will make them differ on their view of the proof transcript, which will make the proof verification fail).

Now, you are trying to do fine conceptually, but you can’t “reslice” parts of the proof information in this library since it’s only focusing on the use case it needs (proofs for key values in blocks, so it starts from the root). You could theoretically create the proof “sitting” from that node (and avoid reslicing), something like `root = root.(*InternalNode).children[0]`, and do the proof without reslicing using this new `root`. But that shouldn’t work either since, in this library, internal nodes internally have a `depth` attribute that is used to assist in generating proofs (so it’s expected the `root` to be at `depth`  0). [Also, doing `.(*InternalNode)` is cheating and nobody should be doing that; just mentioned as a hack]*

**jsign** 12:02
In any case, you’re somewhat fighting with an API meant to work for a specific use case. There’s nothing stopping you from actually achieving what you want; but the verifier should know about this since if it tries to reconstruct a partial view of the tree from the proof, if you created the proof from a non-root node it will probably break many things. :)

The underlying multipoint-IPA proving system can be fed with whatever you want since it doesn’t care if this is coming from a VKT context or other thing, but the problem is mostly the prover and verifier of these higher-abstraction layers to agree on what is this proof and how to interpret it.

**ngweihan_eth** 12:24
<@774033563732541451> thanks a lot for the super detailed explanation!!! will dig deeper and share if I have any new findings 🙂


### 2023-07-11

**rudolf6** 12:51
🗓️ Reminder: Verkle Implementers Call starting in ~40 min (13:30 UTC)

Agenda: https://github.com/ethereum/pm/issues/829

Meet: https://meet.google.com/odf-tghm-ttu

Please drop a message on GH if you’d like to add anything to the agenda 🙏

**rudolf6** 13:30
Starting now

**ogenev** 16:54
~~By any chance, are these calls recorded? Is this a monthly call?~~ Never mind, I saw the call notes.


### 2023-07-12

**ngweihan_eth** 11:46
hey guys! thanks for the call yesterday. I recall that Nethermind is developing a stateless client on Verkle Tree. Are there any available resources on this topic (e.g. code, articles, docs)?

would love to study more about it. thanks!

**poojaranjan** 12:07
Recording: https://youtu.be/IUJQbCLEZDM


### 2023-07-19

**devaviral** 11:14
I had the same question

**devaviral** 11:15
Also I am new to verkle trie concepts, can someone suggest some resources to get started

**ngweihan_eth** 12:38
I've gathered all materials that I could find, you may refer here:
https://github.com/weiihann/awesome-verkle

**devaviral** 12:40
Thanks! Is this in order of complexity?

**jsign** 13:11
<@606464909907197983> , <@936500607316004875> , reg your question about stateless client:
The idea is somewhat simple: if you have a block and want to execute it, at some point the EVM will ask you for state-related information. If you have all the pre-state needed for _that_ block execution, every time the EVM ask you for required state to execute _that_ block you will/must find it in the block pre-state.

Technically, that idea isn't new really... the crux lies on how cheap/small is to prove that whoever gives you the state, really matches with the state root of the chain at that point. With MPT you could do that but the proof is too big. With VKT, that proof is much smaller making it more viable to build a stateless client.

How to architect that in a client depends. For regular state (e.g: account info, storage-slots) you could technically put the information in the database and in theory the EVM should only query for that and find what it needs. Where it can get a bit more hairy (again, depends on the client!) is on how the EVM manages smart-contract code, since today there's some reasonable assumption that you can pull the complete code from the db and take what you want... but technically that isn't the case for VKT. (This is more like an implementation detail)

**jsign** 13:23
btw, cross posting something i shared in the EFP chan. 
latest talk from Guillaume last monday in EthCC:
https://www.youtube.com/watch?v=F1Ne19Vew6w

**ngweihan_eth** 14:57
unfortunately no 😦

but I would recommend starting with this video:

https://www.youtube.com/watch?v=Q7rStTKwuYs

personally, I really liked the pirate analogy and it makes so much sense when comparing MPT vs VKT


### 2023-07-20

**gbolahan** 03:38
Is it possible to know how many fellows are working on this project

**ngweihan_eth** 04:40
doubt so, unless we go through each fellow's update

**namngrg** 06:18
I think quite a lot, I remember atleast 10 peeps mentioning it yesterday

**wdowling** 08:31
Not sure if you have seen the updates that <@774033563732541451> did here https://hackmd.io/@jsign/cohort-three-update-1  - it goes up to https://hackmd.io/@jsign/cohort-three-update-15. I enjoyed following it to get an overall understanding of the space (thanks <@774033563732541451> !)

**jsign** 10:59
maybe obvious warn: have in mind that we kept making progress :) so some things can be outdated or some problems already tackled.

**ngweihan_eth** 12:13
I think it's still very valuable 🙂 will add it to the list

**wdowling** 13:11
understood. it was interesting to see your thought process digging into a dense subject 🙂


### 2023-07-21

**rudolf6** 08:17
Still a WIP, but you can find the stateless implementation here: https://github.com/NethermindEth/nethermind/tree/vt/sync


### 2023-07-24

**dragan2836472** 22:02
Hey there, I've been reading about the verkle tries for some time and have done some small projects around verkle, and my understanding so far is that the main reason the transition is happening from merkle to verkle is because it will help ethereum reach weak statelessness and help onboard more validators, but also because it is much cheaper and easier to prove verkle trie than merkle trie in circuit for zk rollups, which means it should be easier to have type 1 zk-evm (because of the removal of keccak and having eliptic curve operations (pedersen commitment + IPA)).

I have a few questions:
- Is there any project working on Verkle tries zk circuit implementation (in the pse zkevm, Halo2 lib or something else(rollups), etc.)?
- Is keccak only used for merkle tries inside ethereum, or are there more parts of the protocol that use keccak? Are there more parts of the protocol that make having zk-evm type 1 expensive/slow to prove?
- In general, how important are verkle tries for scaling ethereum and zk rollups? Priority is statelessness, but there are some mentions of scaling, and the curve chosen (bandersnatch/banderwagon) is snark-friendly, so that's why I'm asking.
- Is the decision to have Verkle tries storage data structure in Ethereum final?

Maybe I'm overthinking the next question and my understanding is wrong, but still:
- Does achieving zk-evm type 1 with reasonable proof (and/or execution?) time (12 sec) mean that the ethereum full-nodes around the network could be(in some future) prover machines where submitting a transaction would mean only 1 full-node could execute and make the state transition proof, and other nodes should only verify the proof and make changes to state? I guess there are still many problems with this architecture (fullnode-prover software requirements, consensus layer, mempool, etc.), but still wanted to ask if that even makes sense - it would be a non-rollup ecosystem with many changes to current architecture


### 2023-07-25

**jsign** 16:15
my take in order:
- not that i'm aware
- maybe someone from a zk-rollup team might have a more detailed answer, but i think the biggest painpoint is keccak related to the state mutation which is included in the snark.
- Yes, the main goal of VKT is statelessness; but any solution included in the L1 should be also aligned with everything else. in particular, if SNARKs will be the long term solution for scaling, then the statelessness solution can't get in the way. thus, that's why bandersnatch being a curve embedded in bls13-381 is very useful... since you don't have to emulate fields in circuits.  can have also other usual SNARK benefits, but mainly i think is not creating another problem to be solved in the future.
- unless we find some blocking problem, seems to be the case.

reg your last one:
- yes. i guess zk-rollups will already have to deal with that risk, which is a liveness risk (i.e: relying on big machines out there), so we could learn from there. i guess you can also have censorship risk but i guess depends on other changes that probably will get included. so probably, as expected, zkrollups will keep pushing for better proving systems and hardware advancements... so ideally the network always have a safe fallback option that can be easily be activated if something goes wrong with powerful actors.

**dragan2836472** 18:27
very cool, thanks!

**rudolf6** 22:16
Sharing our new Verkle overview site: http://verkle.info 

Goal is to have all the latest Verkle info in one place, for anyone looking to get involved, or just see the latest updates. You can find answers to everything from "what is Verkle" to latest updates on implementation work. Feel free to ping me with any questions/feedback. 

h/t <@774033563732541451> + <@353136597522448385> 🙏


### 2023-07-26

**g11tech** 07:50
current `kaustinen` is based off on bellatrix r.n?

**g11tech** 07:51
is this the canoniiical PR for it? https://github.com/ethereum/consensus-specs/pull/3230 ?  lodestar verkle branch types seem to be divergent off this , whiich is why we can't seem to read `kaustinen` geness

**g11tech** 07:52
also can we have a spec document for the testnets like we have for 4844 devnets, its really helpful cc <@412614104222531604> <@199561711278227457>

**parithosh** 07:54
Yeah its based of bellatrix right now. Sure we can have a spec doc, we need to overhaul the entire verkle testing stack to what we have for 4844, we're waiting for the relaunch to do this 😄


### 2023-07-30

**lispczz** 14:24
Is there any project working on Verkle tries zk circuit implementation (in the pse zkevm, Halo2 lib or something else(rollups), etc.)?  :     I think not.   I can introduce more about storage trie inside pse-zkevm and scroll-zkevm.    Pse-zkevm is trying to implement the current MPT of eth in halo2  https://github.com/privacy-scaling-explorations/zkevm-circuits/pull/398 while Scroll implements a poseidon trie.  https://github.com/scroll-tech/mpt-circuit/blob/v0.4/spec/mpt-proof.md .   Verkle trie circuit will be much more efficient compared to current MPT, it is almost just some IPA multi open verification (even though there is some wrong field computation).     Btw, if anybody is interested in implement verkle trie circuit (any constrain system), you can contract me, Scroll can set up a grant for that.   (I am the zkevm circuit lead of Scroll).

**dragan2836472** 23:20
nice, thank you! I'm interested in learning more/working on this. Will DM. Btw, do you have any idea how performant would zkevm type1 with verkle tries be compared to MPT one? Is keccak the only bottleneck, or there are more?


### 2023-07-31

**lispczz** 03:31
From running time perspective, Keccak is the bottleneck. (Btw the complexity of mpt itself can be seen as "development bottleneck", it means it costs many person-month to replicate mpt inside circuit.  We know there are several node types of mpt, leaf node extension node, rlp encoding/dynamic length etc. Mean while, implementing verkle trie will be simpler). From our previous estimation, compared to verkle trie circuit, mpt circuit will be at least dozen times of expensiveness. PSE team is working on that ( a type 1 light client: https://github.com/privacy-scaling-explorations/zkevm-circuits/issues/1543).   Let me find whether PSE team has a discord or telegram group so you can join and ask them for more details.


### 2023-08-04

**g11tech** 09:48
hey guys, i was trying to sync kaustinen network with lodestar, but hitting up issues while decoding blocks synced from lighthouse

**g11tech** 09:48
so i decided to get beacon jsons and trying to decode and figure out the issue locally

**g11tech** 09:49
but suddently the casing of keys change from expected `snake` case to `camel` case for verkle fields

**g11tech** 09:50
this for e.g. is the key casing for execution payload inside beacon block json fetched from getblockv2 endpoint from lighthouse
[attachment: image.png]

**g11tech** 09:50
so far so good

**g11tech** 09:51
but the fields inside execution witness for e.g. have `camel` casing which is messing up with lodestar ssz json reading routines
[attachment: image.png]

**gballet** 09:52
by suddenly you mean "at a given block height" or "at some level of nesting" ?

**g11tech** 09:53
i think this is happening for any/all blocks

**g11tech** 09:53
so i took a json from getBlockV2 api endpoint for lets say head block

**g11tech** 09:53
so in my case slot: `957221`

**gballet** 09:54
it should, I think it's due to the way that go encodes blocks

**g11tech** 09:54
in this json, the keys casing for verkle structures is wrong imo

**gballet** 09:54
so what you see if the border between lighthouse and geth

**gballet** 09:54
it's not wrong, it's completely normal

**g11tech** 09:55
it has nothing to do with geth but the json building by lighthouse

**gballet** 09:55
but yeah I get the point

**gballet** 09:55
well lighthouse gets this json from geth

**g11tech** 09:55
yes like the other fields in the execution payload

**g11tech** 09:55
their casing is correct

**g11tech** 09:55
not the casing of these verkle fields

**g11tech** 09:56
for e.g. `execution_witness` is correct casing for execution witness field in the execution payload json of beacon block json

**g11tech** 09:57
but the fields inside `execution_witness` don't follow this casing structure

**gballet** 09:57
that doesn't make it incorrect, that makes it different

**gballet** 09:57
but yeah, I get the point

**g11tech** 09:58
it makes it non standard... so incorrect imo 😆

**g11tech** 09:58
w.r.t. beacon apis expectations of how data should be formateed

**gballet** 09:59
anyhow, what you see is the language interface, I assume that lighthouse gets what geth gives it verbatim and places it. So we need to fix it at geth level

**g11tech** 09:59
no no, fix has to be at lighthouse level

**g11tech** 09:59
i am not sure

**g11tech** 09:59
how lighthouse structures data reads

**gballet** 09:59
I'm pretty sure it's geth-level, I know exactly why this happens

**g11tech** 09:59
ok i trust you 🙂

**gballet** 10:00
and the reason I think lighthouse doesn't "fix" it is because it doesn't want the receiving geths to be confused

**gballet** 10:00
anyway, thanks for pointing this out. We will fix this before the relaunch.

**gballet** 10:01
Right now it's too late to change that in the live testnet

**g11tech** 10:01
yea pls, anyway i can manually fix in my json to continue my debugging

**g11tech** 10:01
but i will have problems trying to sync lodestar nodes which i wanted to sync at least few slots before new network launch

**g11tech** 10:03
mostly on engine api communication with geth

**g11tech** 10:03
will see how i can find a wayout...

**g11tech** 10:04
but it would be good to have a beacon json dump of a dummy block to inspect before network relaunch

**gballet** 10:07
I don't understand what you mean by this? You already have one since you showed us screenshots of it, so what kind of JSON dump do you need? Do you mean that before the relaunch, we would produce some test blocks for you to test?

**g11tech** 10:08
yes before launch

**gballet** 10:08
yeah, sure we'll definitely do that

**g11tech** 10:08
on the "fixed" geth

**g11tech** 13:04
ok on further drill down on the beacon block json to figure out why lodestar can't read it `depthExtensionPresent` is defined as a list while in json its just hex, did i miss anything in specs which changed from the consensus spec PR linked in verkle docs?
[attachment: image.png]

**g11tech** 13:08
also for the new testnet relaunch i suggest the spec is implemented as its own fork and not patched in bellatrix fork (or capella for that matter but obviously can still be scheduled at genesis) , i had to figure that out by myself as my fork version was not matching, and config.yaml seemed lacking to me without any VERGE/VERKLE fork epoch/version
[attachment: image.png]


### 2023-08-06

**chrishobcroft** 07:32
Is there such a thing right now as a "Verklenet-in-a-box"? Where I can launch a local isolated devnet of the latest Verkle Trie implementation. Does such a thing exist, or instructions for it?


### 2023-08-07

**g11tech** 07:51
<@353136597522448385> any insights into this issue?

**gballet** 08:32
sorry I missed that first message. Yeah it's another go issue, a list of bytes will be serialized as a hex number, got to fix that as well

**gballet** 08:36
iirc (that was over 6 months ago) we did that because lighthouse wasn't able to handle a fork out-of-sequence. Might be wrong though. We would have to see with <@818245058541125662> if this can be done now that the next relaunch is post-capella.

**gballet** 08:37
yes but we are going to relaunch an updated version of the testnet and will not provide support for that before the relaunch: https://github.com/ethpandaops/verkle-testnet/tree/master/kaustinen-testnet

**g11tech** 09:02
it will be an issue for lodestar atleast to listen on the gossip topics even if i can make syncing through req/resp work

**g11tech** 09:02
so would be nice to push for this ...

**g11tech** 09:04
ahh so i can probably pre-process to list of bytes, or we can change the spec encoding of the field?

**gballet** 09:05
if you can, that would work yes

**mac_l** 11:04
We can definitely implement this in it's own fork so it's Bellatrix -> Capella -> Verge.
I'm currently in the middle of rebasing my Lighthouse branch onto Capella so I'll add a fork implementation as well 👍

**rudolf6** 15:44
Reminder: Verkle Implementers Call tomorrow, Aug 8th, at [13:30 UTC](https://savvytime.com/converter/utc-to-germany-berlin-united-kingdom-london-ny-new-york-city-ca-san-francisco-china-shanghai-japan-tokyo-australia-sydney/aug-8-2023/1-30pm)

[Get added to the calendar invite](https://docs.google.com/forms/d/1yTN_Gf4oPGg6z4xenaYK2QCSyP2keLrhfqyeZXs851k)

[Agenda in GH](https://github.com/ethereum/pm/issues/843)

**jsign** 18:51
Hey everyone, as you might noticed in the agenda, we're still early discussing "Preimages generation and distribution".
I wrote the following document: https://hackmd.io/@jsign/vkt-preimage-generation-and-distribution
Hopefully, this document can help more people to join the following calls (e.g: tomorrow) where we'll continue to explore the problem and possible solutions.


### 2023-08-08

**rudolf6** 13:16
Verkle Implementers Call in 15 mins

Call: https://meet.google.com/odf-tghm-ttu

Agenda: https://github.com/ethereum/pm/issues/843

**g11tech** 14:42
great call , very informative 🙏

**g11tech** 14:43
<@822845173016166410> verkle snap sync is super intriguing , would love a KT session on the same

**gballet** 14:43
Here's <@807285075736789062> <@555483069038198827> <@415548822983278593>  here is the first version of the overlay method proposal, before it was using verkle: https://eips.ethereum.org/EIPS/eip-2584 it includes MPT deletion.

**g11tech** 14:45
have been involved in implementing snap sync on the current merkle for ethereumjs so would be very useful to get into the details of verkle snap sync and the challenges involved vs the current snap sync

**tanishqjasoria** 14:59
Yes, we can schedule a call for the same.
I am also writing a doc for the same,  will share here when it's done.

**rudolf6** 15:59
Awesome. I think myself and a couple others would love to listen in if thats ok! Do you want to try to have the call immediately before ACDC on this Thursday? At 13:00 UTC 

<@792822129019584562>  <@353136597522448385> <@774033563732541451>

**tanishqjasoria** 16:36
i have a meeting on Thursday at that time. Friday I am not available. We can plan something for next week?

**g11tech** 17:28
Monday next week same time works for me

**rudolf6** 17:32
Sounds good! Can we say Monday at either 13:00 or 14:00 UTC? 

<@792822129019584562> <@353136597522448385> <@774033563732541451> 

Give me a 👍 if either works 🙏

**bridge-bot** 20:04
<dankrad> > <dankrad>  Yes but this is not what @jamielokier suggests? The new thing in his method is that you never need to fall back — you always can see from the key that you're accessing whether it is in the MPT or VT (re @verkle_bot: <gballet> Here's @jamielokier @dankrad.eth @ansgar.eth  here is the first version of the overlay method proposal, before it was using verkle: https://eips.ethereum.org/EIPS/eip-2584 it includes MPT deletion.)


### 2023-08-10

**rudolf6** 17:34
Threw together a quick doc to summarize the migration strategy that was suggested by <@807285075736789062> on the last Verkle Implementers Call.

Would love any thoughts/feedback/corrections. Goal is to keep moving the discussion along, and hopefully reach stronger alignment on the best path forward 🙏

Thanks to <@353136597522448385> and <@774033563732541451> for helping put this together quickly. 

https://notes.ethereum.org/@rudolf/migration

**rudolf6** 17:38
cc <@555483069038198827> <@415548822983278593> ^


### 2023-08-14

**g11tech** 13:08
I see via calendar that <@822845173016166410> wants to postpone  this to Wednesday, sounds fine to me

**gballet** 13:11
~~are you sure? I don't see any message from Tanishq to this effect.~~ nvm, calendar

**gballet** 13:11
wednesday is fine as well

**gballet** 13:11
same time though

**jsign** 13:13
i've to take a flight on wednesday, one hour after the new proposed start. i can join under some limited availability promise :)

**gballet** 13:24
my bad, indeed it was not mentioned in the text of that EIP, although it was certainly already considered at the time. It is for sure being mentioned here: https://notes.ethereum.org/@parithosh/verkle-transition#%E2%80%9COverlay%E2%80%9D-live-conversion-method 

> Then block execution proceeds as normal, with the following tweaks to the tree update algorithm:
> 
>  1. Reads from a location right of the conversion boundary: These reads are performed from the overlay tree.
>  2. Reads from a location left of the conversion boundary:
>      * Look for the key in the overlay tree. If a value is found, return it;
>      * Otherwise, check if the key is left of the conversion boundary. If so, return a missing value.
>      * Else, look for the key in the MPT. If a value is found, convert the key and insert it in the overlay tree, then return the value.

The difference with what is written in this doc, is that indeed the MPT would be updated for writes. Which suffers from the same flaw as what is described in the EIP: now two sync need to work in parallel.

**gballet** 13:28
we can also have it before/earlier, I don't mind

**jsign** 13:34
maybe 1hr earlier if possible? i'll let others say if that sounds good.


### 2023-08-15

**devaviral** 04:02
Hey <@722377121594474548> , I agree with this. I am interested to work on this and would like to know more details, dming you 🙂.  <@722377121594474548>


### 2023-08-16

**devaviral** 09:03
<@722377121594474548> I have dmed please check. Maybe you missed the message


### 2023-08-19

**zkhardware** 00:42
Hi all. I'm interested in any benchmarks you may have on the cost of conversion and also prover performance after the verkle migration.

**jsign** 12:56
In the Overlay Tree migration strategy, the cost ~is: (Overhead of walking "key-order" X key-values in the MPT) + (cost of pulling the preimages of those X keys) + (cost of rehashing into VKT keys) + (Insert and update the X key-values in the VKT)

You can benchmark that independently for a rough idea, but we've been doing some "e2e" benchmarking while importing some historic chain into a geth impl candidate. The tentative conclusion is that X=5k seems to be a reasonable config for a Rock5B, which is currently some assumption of the lowest setup to support. 

All these are tentative conclusions since:
- The Overlay Tree migration strategy has yet to be confirmed to be final since other options are still being evaluated.
- The cost of each term described before has a different impact on every client (e.g: cryptography libs perf, database design can impact MPT walking or preimages pulling (for good or bad), etc.)
- We still need to account for 4844 overhead, which _might_ leave a smaller "performance slack" in clients than today. (e.g: for block proposers)

Reg "proving benchmarks", you might be interested in looking:
- Go lib bench: https://github.com/jsign/vkt-proof-bench
- Rust lib bench: https://github.com/crate-crypto/ipa_multipoint/pull/11
Both are only benchmarking the "cryptography layer". Generating the block proofs also involves collecting all the commitments from the tree (which requires extra disk lookups in clients), and serialization costs. We plan to enable proving in our "e2e" benchmark (soon) for a more realistic idea of the "total cost".


### 2023-08-21

**yperbasis** 06:49
At the next EL ACD call on 31 Aug I'm suggesting to discuss our strategic vision around Verkle and state expiry. To my mind https://notes.ethereum.org/@vbuterin/verkle_and_state_expiry_proposal  makes a lot of sense. If we follow it, we don't need to translate a chunk of the Merkle–Patricia trie into Verkle with every block, which is IMO in-elegant and complicated. I'm a fan of both Verkle and state expiry and Vitalik's proposal offers a nice path to reach both.

**bridge-bot** 08:02
<dankrad> I think we have decided that state expiry can at the very least postponed by several years if we implement verkle, if it is required at all. So we intentionally now restructured most of the work to not be based on state expiry anymore and make verkle viable even if state expiry is never implemented

**draganrakita** 08:48
How is it being postponed by verkle? There are other good reasons to, but just wondering what is this connection

**yperbasis** 10:59
A bigger state is a constant toll you pay on each state access operation. Fundamentally, it's some kind of trees all the way down (either in memory or on disk), so roughly speaking the cost of each access operation is `O(log n)`, where `n` is the size of the state. Even if `n` is not big enough to present a problem for the sync time or the disk space, a bigger `n` is always a drag on the performance.

**bridge-bot** 15:31
<dankrad> Verkle massively reduces the number of nodes that need to keep the state locally, in particular, you will not need the state (and keep updating it) if what you need to know is just which block is the current head


### 2023-08-22

**draganrakita** 10:28
Do you want to say that usable light clients that verkle enables is lowering a need for the state clear?


### 2023-08-24

**dragan2836472** 00:35
is there any work still around in-circuit performance(zkSNARK friendlieness) of post-quantum additively homomorphic PCS?

I'm trying not just to throw random words, but I guess some of the people understand what I mean by that: verkle tries add more non-post-quantum cryptography to ethereum and I'm researching about which other PCS could be used here, and stumbled across this paper https://eprint.iacr.org/2022/1368.pdf which describes "functional commitments" and they seem to be a vector commitments, additively homomorphic, and post-quantum safe too(but require "transparent" setup). But I've asked the guy who did more research around this ( https://github.com/Lev-Stambler/CP22-function-commitment ) and his comment on the possible performance in-zk-circuit of this VCS is this:

"The problem with this paper is that it forces one to use boolean fields rather than larger arithmetic ones. This comes at a substantial blow up to the overall circuit, not to mention there is a constant blowup (something like each boolean is represented by ~1_000 bits)."

But would like to learn if anyone is still researching about this or the decision to go with pedersen+IPA is already made since geth and nethermind already have it and maybe this just adds more complexity to already complex topic of migrating MPT->VKT and general development of crypto libraries

**dragan2836472** 01:05
my understanding is that verkle enables separation of "stateless" clients and full node clients where stateless clients could pariticipate in the network by validating blocks via small proof that VKT enables without storing state, which means having lower software requirements for people running stateless clients. In future hopefully on mobile devices for example. So stateless clients would only store current state of all accounts and their storages, transation trie, receipets trie etc. in 1 verkle trie. Stateless clients wouldn't be able to propose new blocks which need historical on-chain data. But i think they could propose blocks with the on-chain data that is non-historical.

Maybe I answered something wrong, I'm not the biggest expert here, but hope it helps

**draganrakita** 13:31
Mostly yes but "stateless" clients is what the light client are, as name says it they dont have state but can verify proof of the state, the verkle trie helps that the proofs be reasonable in size. So if it have full state it is more aligned to the current full node, more info here if you like: https://rakita.github.io/blog/blog/zombie-nodes/ 
With the question i was more interested to pick the Dankrad brain on the topic/insights and reasoning behind his thinking.

**draganrakita** 15:50
hm it seems i messed this up, light clients and stateless clients are a different things

**jsign** 16:29
I'd say that the cryptography part of VKTs is mostly a final decision, so pretty sure we won't be changing that. Going post-quantum is mostly about allowing the protocol to be upgradable. There even more basic things today, like signatures, that aren't post-quantum so I'd guess the general approach needs more thought in general. This apart from performance or security aspects or introducing new assumptions (like trusted setups you mention).

**jsign** 16:31
> Stateless clients wouldn't be able to propose new blocks which need historical on-chain data
Might worth noticing the difference between "proposing" and "building". For "building" you need the whole state, but in a world with enshrined PBS maybe stateless clients can also propose blocks.

**jsign** 16:33
The most obvious/simpler use-case is stateless clients only generating attestations. I think there's some research going on to understand the incentives/implications of this.

**ethdreamer** 16:59
Since we brought up PBS I had some thoughts. Certain constraints around enshrined PBS are motivating us to completely disallow local block building and force all builders to be registered in the protocol (& potentially staked heavily).

This is a worse situation than today. Even though the vast majority of blocks are built by a small number of builders, if they were to all go simultaneously, the protocol would immediately revert to local building and continue.. if we disallow local building that won't be the case.

But in a stateless world are we in the exact same place anyway?

**jsign** 17:13
Thanks for mentioning that consideration... I guess that's the case. Still sounds like an interesting research topic to understand the tradeoffs. My first reaction is that local building is always a good fallback to have. 
Maybe stateless clients could still register, and be a fallback option if there's some fast/cheap way to reconstruct full state (being full sync or download from other sources). Just thinking out loud; I'm not that into PBS.

**sleepingshell** 20:47
Hi all, hope this is the right section. I'm working on my own rust verkle tree implementation and I'm wondering if anyone has links to 1) The cryptography on aggregated proofs for the underlying commitment scheme (IPA), specifically in evaluation form, and 2) How these aggregation techniques are utilized in the verkle trie itself?

And regarding evaluation form, although the width of the tree isn't the large, I'm implementing it in that form for performance reasons as opposed to in coefficient form

**jsign** 20:50
Probably the best way to have an idea of both 1) and 2) is reading Dankrad's article: https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html
There's also a Rust library implementing all this: https://github.com/crate-crypto/ipa_multipoint [mentioning only for reference, if helps]
Also a Go lib: https://github.com/crate-crypto/go-ipa

**sleepingshell** 20:51
Thanks, I had read that article a little bit ago but you're right this probably has the info I need 🙂

**jsign** 20:53
Actually, this is the spec-ref in python, maybe it's better to look there for understanding to avoid being confused by some further optimizations: https://github.com/crate-crypto/verkle-trie-ref

**sleepingshell** 20:56
Oh yeah this is super helpful, thanks


### 2023-08-30

**gballet** 14:20
not just that: the verkle tree takes less space because there are less nodes, and also allow for a smaller node encoding, too


### 2023-09-04

**rudolf6** 21:13
Cross-posting this from the Nimbus Discord (#verkle-trees) to share an update on their early Verkle progress:

> We're in early stages, but progress should be quick thanks to the help we're getting. We're parallelizing work on Banderwagon, IPA, Perdersen commitments, the trie, and tests.

**rudolf6** 21:15
Join Verkle Implementers Call tomorrow (Sept 5) at 13:30 UTC for more updates 

Link to be shared here in channel


### 2023-09-05

**jlokier** 13:03
With regard to https://notes.ethereum.org/@rudolf/migration about Verkle migration.  The note talks of point 1 below (I/O cost) but not points 2 (disk space saving), 3 (implementation freedom) and 4 (sync time) below.  I hadn't appreciated 2 myself until a few days ago, when thinking where state expiry may fit in.

Motivation, _pros_ for proposal #2 "writable MPT"  (these are _cons_ for proposal #1 "read-only MPT [a snapshot in time]"):

1.  No abrupt increase (double-ish?) in **_random access I/O load_** for account/storage reads. This is a significant contributor to performance & factored into gas cost model.  An abrupt increase in I/O might push some currently ok ELs over the edge.
2. No potentially very **_large increase in disk storage required_**, as an entire _stale_ MPT snapshot is kept around for a long time during the Verkle transition.  Very hand-waving, if the transition takes a long time then keeping the entire MPT representing a point in time as well as all new state added to the VT might roughly _double_ the disk space required for account and account-storage states.  That's a lot and of course might push some currently ok ELs over the edge.  And personally, I think continuing to reduce storage requirements for ELs that hold full _current_ state is more elegant than suddenly requiring potentially a lot more space, mandated by the protocol so implementors wouldn't be able to optimise it away.
3. EL implementors choose whether to keep the static part of the MPT around on disk, or **_free the MPT space while the VT grows_**, ideally at the same rate it is then consumed by VT storage.  In other words, keeping the whole MPT is not a requirement set by the protocol, it's made into an a implementation choice instead.
4. Correspondingly **_lower sync time_** for the MPT during the transition, because only the dynamic part of the MPT is subject to Snap Sync, and that part shrinks as the VT grows (independent of whether an implementation frees disk space).

**jlokier** 13:17
I finally had a chance to think about how to implement proposal #2 efficiently, as in how to transfer the account and account-storage states from the MPT to the VT locally (no network data transfer at all), incrementally with a deterministic partition.

- Someone brought this up in the last call (Aug 9th).  Some accounts have very large storage, gigabytes even.  This causes a huge "lumpiness" in the transition if the MPT/VT partition point is swept from low to high in a simple deterministic way in the accounts trie.  I think I have a nice solution to this which leverages the existing Snap Sync code.
- Also how to give implementors the choice to delete parts of the MPT efficiently to release disk space (which the VT will gradually consume), or not if it's simpler not to.  But allowed in the protocol.
- Also how to avoid unnecessary MPT interior node updates for the unused part of the MPT.
- Also how to sync efficiently, with a small modification to the Snap Sync protocol.

**rudolf6** 13:27
For those joining Verkle Implementers Call in 5 min: https://meet.google.com/odf-tghm-ttu

**jlokier** 13:27
Algorithm summary:

a. The partition point is a 256-bit integer representing trie-paths in the MPT account trie (i.e. using the account hash for the MPT), concatenated with another 256-bit integer trie-path in the MPT account-storage trie.
b. Periodically during the Verkle transition, probably every block, the partition value is incremented by a deterministic amount all ELs agree on.  This is part of the protocol, and must be deterministic as this is how the random access I/O of account/storage reads is kept down.
c. The "lumpiness" of some accounts having much larger account-storage than others is dealt with as follows: The deterministic partition increment is done by using almost the same DB query as already used for Snap Sync in Geth et al. (probably the same code).  A query is made to the DB to read "the next N storages or accounts, starting from the current partition".  This determines the change to the 512-bit partition value, and is a deterministic function of the state of the MPT at that time.  The query data is also useful: It is exactly the account leaves and storage slot leaves which are inserted into the VT to transfer the data.
d. The DB query and data transfer can only be done efficiently if the partition function uses the path-hash used by the MPT, not the path-hash used by the VT.  Conveniently this matches what Snap Sync already does.  This means the transfer reads will be contiguous and efficient, and the writes will be random-access writes into the VT.

**jlokier** 13:28
e. Implementations are given the option to delete all leaves in the MPT which are no longer required.  It's good for saving disk space and avoiding double-storage, however they don't _have_ to do this, or they can implement it later as an optimisation.  We define the MPT as _logically_ permanently fixed on the static side, so the hash values remain as if the data is still present. But because there will be no queries to the static side of the partition again (when reorg window has passed), the actual leaf nodes, as well as many interior trie nodes are no longer required.
f. In accordance with the above, the Snap Sync which keeps the active side of the MPT going is modified as follows: The Snap range is only from the partition up to the maximum path value.  Leaves below the partition are simply not requested or transferred, while the side above the partition are Snap Synced as usual, with normal healing etc.  I expect this is a simple change to all Snap Sync implementations.  (The boundary proofs work without modification, despite potentially deleted data on the static side, due to the "as if" rule in point e).
g. Above allows nodes which delete the unused part of the MPT to satisfy Snap Sync during the Verkle transition, and of course it makes sync faster, by not transferring unnecessary account states that nobody needs over the network either.


### 2023-09-07

**0xraino** 02:17
Can I get a tl;dr of the discussion around temporary gas cost increases during the transition? The thorniness of more complicated sync with the writable MPT is much more salient to me but it could be because there's something about the downsides of the gas cost increase I'm not appreciating.

**namngrg** 07:09
Hey <@774033563732541451> , I was reading this https://hackmd.io/@jsign/mpt-depth-vkt-locality-in-block-executions#Results , amazing work I must say. What do you think about going one step further and generating files containing the access operations done to the verkle trie, so we can replay it at ease without needing a full client with the full blockchain evaluating transactions?

Context - I was working to solve this issue https://github.com/status-im/nim-eth-verkle/issues/7 , I think its similar to what you have done only difference is generating files. 

Any other suggestions are also appreciated

**jsign** 12:02
Glad that you found that useful/interesting. :)  
What is mentioned in that issue looks useful. Not only to gain some insights as discussed there, but can also be a good quick-"e2e" test to check the correcteness of your impl while doing changes/optimizations. (i.e: the final state root should be the same).

For geth tests and optimizations, we've been replaying some chain history which clearly is heavier... but we re interested in testing the whole thing: a) The state migration using the overlay tree method  (thus having dual tree access + extra load migrating state), 2) After the transition finishes, keep going with the VKT with the full state (which I think is what you're trying to focus).

Of course as you imagine the setup for that is not light enough to be pushed to your gh repo... so I think that middle point is good. it might mask some bottlenecks since it's simplifying some things (e.g: if your state is artificially smaller, then the depth of the VKT won't match the true depth... but maybe you can also inject fake data that that you know in your setup won't be ever accessed or doesn't interfere, just an idea (how to "truthfully" inject data needs some assumptions so  requires some thought)).

**jsign** 12:13
The TL;DR is just that whatever inefficiency/extra-overhead of the state-transition strategy might have, has to surface to an increase of gas costs _during_ the transition phase.
In the case of the Overlay Tree method, what has been discussed up to now is that some state access could require double reads since you can't predict if the next storage access is on the VKT or MPT.
The downside is "just" the fact of increasing gas costs for some time. "some time" current estimations is less than a month (with caveats since 4844 overhead isn't accounted yet). (also, could be faster for a "normal" machine, but you'd push too hard on setups like rock5b)

But... there could be still be ideas to avoid this gas cost increase with the overlay tree method, so the gas increase during the trasition might not be a "fact" yet. just explaining a bit where this comes from.

**0xraino** 16:00
thanks. makes sense. and the transition is entirely observable from within the protocol so if we went the route of temporary gas cost increases, they could return back to their previous levels automatically, correct?

**jsign** 16:14
Yes, exactly. Actually, "return back to their previous levels" should actually be "return back to the designed new gas accounting changes" (i.e: https://eips.ethereum.org/EIPS/eip-4762).
So yes, the gas overhead we're talking about here reg the transition should disappear as soon as the migration finishes... that's why it's important to:
- Keep pushing for perf improvements. Can allow to migrate more key-values per block in the current strategy. [As always, while not trying to push validators too much to lag behind]
- The sooner we do the migration, the smaller the state to be migrated thus the transition duration is (so less time with this _potential_ gas overhead or performance hit in all validators in general).

**0xraino** 16:20
do you have any data on how much new state is added per unit time these days?

**namngrg** 19:28
Thanks for this!


### 2023-09-08

**namngrg** 04:33
Hey all, I am working on making the tree structure and tests for trees in nim for Nimbus, by taking references from https://github.com/gballet/go-verkle/blob/master/tree_test.go and https://github.com/gballet/go-verkle/blob/master/tree.go. Can someone suggest some resources to better understand these or any suggestions about how to go about writing tests from the start?

**jsign** 12:53
not sure it qualifies as "these days", but as far as I remember from some presentation mid last year from Peter (geth), I think he said was around 20GiB/y of only useful data (i.e: only leaves)
if you account the trie structure too, it was more ~double of that.
[maybe obvious clarif: ignoring blocks, receipts, etc since that's irrelevant for the migration]

**jsign** 12:55
highly recommended: https://blog.ethereum.org/2021/12/02/verkle-tree-structure


### 2023-09-09

**0xraino** 22:30
<@353136597522448385> is this the right place to look for the latest work on the transition? Also, it looks like this transition isn't doing the N per block thing. Is that right?

**0xraino** 22:30
https://github.com/ethereum/go-ethereum/compare/master...gballet:go-ethereum:beverly-hills-head

**jsign** 22:40
<@213672586264051717> , https://github.com/gballet/go-ethereum/blob/beverly-hills-just-before-pbss/core/overlay_transition.go#L95

**0xraino** 22:49
ah, missed that


### 2023-09-11

**0xraino** 02:16
Byw, I submitted a form to be added to the verkle implementers call

**0xraino** 02:16
Thinking about helping out and wanted to get more context

**namngrg** 12:20
Thanks for this! This was very helpful

https://github.com/gballet/go-verkle/blob/dbd9bfcff2b0b5a108cf8f7ecbc0b51080bfeacf/tree_test.go#L261 here why is it **other** Cn ? Shouldnt it be same as the suffix is the only difference, like key1p? Or am I misunderstanding something 😅

**jsign** 12:27
Remember that in LeafNodes you have C1 and C2, since the 256 values are split in two groups. The elements from [0, 127] live in C1 and [128, 255] live in C2. The `80` suffix (remember is hex) is 129, so it leaves in C2 and not in C1 like the other two mentioend values. 
I think you were thinking if they live in the same "leaf commitment", which the answer is yes. But that code is referencing the C1 and C2 at the leaf node level.
lmk if makes sense now

**namngrg** 12:28
oh got it, thanks!!

**namngrg** 14:44
Another small question - In this diagram, we inserted v192, due to which v127 came down to C(2,0). So if we now delete v192 will v127 go back to its original place or stay there itself? 

Also, in the left diagram why is the arrow shown from C(0,4), shouldnt it be from C(0,0) . Also written below the diagram "The initial node is untouched, and C²₀ has the same value as C⁰₀ before the insertion."
[attachment: Screenshot_2023-09-11_at_8.06.26_PM.png]

**jsign** 14:54
> So if we now delete v192 will v127 go back to its original place or stay there itself? 
In theory, yes. But remember that no values get deleted from the VKT. There's a part in the article that mentions that in bold IIRC; so you shouldn't be thinking much about that.

>  in the left diagram why is the arrow shown from C(0,4), shouldnt it be from C(0,0)
Yes.. I remember now this was something that I also thought was a mistake when I first read the article. I don't remember if was planned to be fixed...
In any case, I agree that that arrow origin should be C(0, 0).

**namngrg** 15:24
Got it! Actually I saw the **Delete** function and some tests on it in the Go implementation and since I am working on the Nim implementation I thought to add it too. Any suggestions?
Thanks!

**jsign** 15:26
I checked with Guillaume. The reason that is there is comes from some old-ish "bulk method" migration strategy code need. It isn't longer needed.

**namngrg** 15:28
ok got it! thanks for the help

**jsign** 15:28
np, feel free to ask!


### 2023-09-12

**rudolf6** 17:51
Added! Here is the form for anyone else who would like to be added to the Verkle Implementers Call. 

https://forms.gle/wsANEVWdnd619kyy8

Calls are currently once/month, but we are discussing bumping that up soon to 2x/month. 

Next call: Oct 3rd @ 13:30 UTC


### 2023-09-13

**draganrakita** 15:22
posting this question here for visibility https://discord.com/channels/595666850260713488/1092849304160440320/1150752063148544080. Do people know what is the reason to write that?


### 2023-09-18

**0xraino** 14:56
<@427491045308235776> <@353136597522448385> , how comparable are the functionalities of this https://github.com/crate-crypto/rust-verkle to go-verkle? Is the former in a place where it should be built on and used for migration implementations or does there need to be a rewrite because some key assumptions have changed in the meantime?

**gballet** 15:00
They should be the same except for the proof part, rust-verkle doesn't use the Json format

**rudolf6** 18:09
Couple of reminders for Verkle Implementers Call

Add anything to the agenda here: https://github.com/ethereum/pm/issues/866

Get added to the calendar invite here: https://forms.gle/ZhqPice5SPuZLARA8 

Next call: October 3rd at 13:30 UTC (call link will be shared in channel)


### 2023-09-21

**milos88** 19:44
I'm starting to contribute to Portal Network and working with <@425615769280315392> . 

We are wondering about the state of the https://github.com/crate-crypto/rust-verkle. It says it's not ready to be used for non-research purpose and it seams like there isn't any development happening (last commit 8 months ago).

Can I work on it and make it production ready (or closer to that)? Who would be the best contact person?

**pietjepuk** 20:26
<@427491045308235776> I guess


### 2023-09-22

**jason.carver** 02:51
Are you looking at integrating rust-verkle into reth?

**rudolf6** 05:52
Yep <@427491045308235776> is probably the best person to ask 🙏 

<@261161007982968833> what are you hoping to integrate rust-verkle with?

**milos88** 06:08
Still some uncertainty,, but probably with reth/revm.

I'm just starting so I can't say I have good overview on everything, but end goal should be for Portal Network (specifically Trin client at the moment) to switch and utilize verkle the best way it can


### 2023-09-26

**rudolf6** 18:49
Reminder: next Verkle Implementers Call is Oct. 3rd at 13:30 UTC. 
Add topics to the agenda here: https://github.com/ethereum/pm/issues/866

**jason.carver** 23:27
Josh asked me about whether Portal could help serve preimages. (I found this writeup, so my understanding is based on that: https://hackmd.io/@jsign/vkt-preimage-generation-and-distribution )
It seems plausible that Portal might help here in distribution (but not obviously of help in generation). I think most of the risk is timeline risk: when could we implement it and make it available to execution clients, vs when Verkle would go live. The simplest solution might be the best: a by-hash lookup for every hashed address, where the returned value is the preimage. Of course that means that the data would have to be requested on-demand, you need to know the hashed addresses to get the pre-images (rather than just getting a complete lookup table locally). But that's kind of the point of Portal. If that on-demand strategy isn't a good fit, then Portal probably isn't either. 🙂 Also, I don't love that there's no obvious way to limit the preimages to actual keys on the network. That means anyone could dump fake data in (as long as it's a hash of *something* and that hash and preimage are supplied), and maybe squeeze out the real data. It could be possible to counteract that, but only after getting our State network launched, which could be a while...

**jason.carver** 23:27
Anyway, I'll try to make it to the next call, and see if it makes sense to try to work together on that


### 2023-09-27

**rudolf6** 17:14
Sounds good, thanks Jason! Will make sure we have preimage distribution on the agenda for next week’s call 👌

**rudolf6** 17:16
One more item for the agenda: https://notes.ethereum.org/uv0TGXqISFCedrUtkYglWQ

^ <@353136597522448385> put together some notes on a potentially more elegant solution to deal with gas costs during the transition (while we migrate state from merkle to verkle)

Would be great if folks could give it a read beforehand, and perhaps can even kick off some async discussion/questions here in channel prior to the call 🙏 🙏


### 2023-09-28

**kevaundray** 23:41
Hey Milos, 

I'll add you as a friend and perhaps we can jump on a call to figure out requirements for portal network?

rust-verkle currently does more than it needs to like a database abstraction and implementations for example


### 2023-09-29

**milos88** 05:51
Hey, that would be great. I will dm you

**rudolf6** 15:08
Hey all, I was recently chatting with <@429719902363058177> from the reth team, and figured it would be helpful to share here as it is relevant to some of the above discussions.. I mentioned to Dragan there has been some interest in rust implementations / getting rust-verkle into reth (https://github.com/crate-crypto/rust-verkle) 

See below for quick summary. TLDR: reth verkle implementation still somewhat tbd. Dragan will discuss with the team, and then circle back 🙏 

For anyone interested in exploring or learning more, please let us know here in channel. Would be great to make sure to confirm things with Reth team before starting, to avoid stepping on toes etc

Reth current status: 
Haven't actively started working on verkle. There is probably a need to add functionality to rust-verkle so it would behave the same as in merkle tree.

**milos88** 15:37
Thanks for the update. I would be interested in learning more.
I already added this topic for Tuesday meeting. Should we discuss it there or should I chat directly with <@429719902363058177> and reth team?

**rudolf6** 15:48
Great thanks! I think on Tuesday’s call is great! And in the meantime we can keep the convo going here. Feel free to share any thoughts/questions here any time 🙂

**milos88** 16:02
Last few days I have been looking into `rust-verkle` and `reth` repos and I was under impressions that it would have to been adopted (or reimplemented), so your update confirms that.
I guess the next steps would be to understand if/when reth team would be able to work on that and if I can help to speed up the process (and how to organize that).

We would also like to discuss the option of integrating reth into trin (portal client), and that's not strictly related to verkle but it's connected.

**draganrakita** 16:36
Hello <@261161007982968833>, we still didn't start actively working on it. Integrating it inside `reth` is maybe main thing as that would probably require modification to the tree. So maybe first steps would be to check how merkle tree works inside `reth` so it is easier to see functionality that we have. Would recommend checking out Merkle stage it is one of stages in pipeline that calcualted Merkle Tree (First call full state calculation and incremental one): https://github.com/paradigmxyz/reth/blob/main/crates/stages/src/stages/merkle.rs#L281

**draganrakita** 16:43
Just to say this is sensitive part of code for exnaple we spend a lot of time on merkle to make it usable for us, so we dont want to rush verkle (and we have different priorities rn), but help on rasearch on integration or adding needed functionality can be useful.

**milos88** 16:58
Hey <@429719902363058177> , thanks for the pointers. I will check it out before Tuesday's meeting and we can discuss in details there

**draganrakita** 17:01
Didn't plan to join, maybe best to do it async.


### 2023-10-03

**rudolf6** 13:21
Verkle Implementers Call in 10 minutes
https://meet.google.com/odf-tghm-ttu

**dragan2836472** 15:43
regarding the discussion on the docs and the EIP: https://notes.ethereum.org/@vbuterin/verkle_tree_eip 

1. it's referring to bandersnatch, shouldn't it be banderwagon?:
```
        o = bandersnatch.add(o, bandersnatch.mul(generator, child))
```
It's a simple thing, but people get confused with the details.

2. There are no mentions of IPA, multiproof, etc, this is more on Dankrad's blog and Kev's hackmd.

3. There are comments from Gottfried like:
```
As defined, extension_and_suffix_tree return a Point, not an int, so type-hinting is wrong or a group_to_field is missing.
```
these are just some examples
So this also makes things confusing for developers implementing verkle tries. I've been in contact with 4-5 people involved in this as newcomers, so that's my conclusion. Not saying there are no clear specs(in 15 different places), but this confusion makes us take more time understanding what's actually needed


So just wrote the first few things that came to my mind, probably there are more ways to improve docs. cc <@1010280066028142662>

**rudolf6** 15:48
Thanks! Fair points. That EIP may be a bit outdated. Probably best to refer to: https://github.com/ethereum/EIPs/pull/6800

**jsign** 16:48
<@973535409013411850>, I can take a look at the current eips, and we can try improving or clarifying things. We can work together to check if things look better after and/or answer things you and other found confusing.


### 2023-10-04

**matt.nelson** 18:26
hey <@1010280066028142662> <@353136597522448385> - can you point me to verkle snap work? We are working on besu snap sync server and maybe a proposed "snap-2" and want to see what we can make forward compatible

**matt.nelson** 18:31
Seeing these two links:
https://notes.ethereum.org/@parithosh/verkle-transition
https://notes.ethereum.org/@rudolf/migration

and this discussion: https://discord.com/channels/595666850260713488/824798757618188339/1148610473273602059

I recall a nethermind verkle snap impl - cant seem to find it either

**rudolf6** 18:38
Hey sure, <@822845173016166410> likely has the most up-to-date info, but I believe can find it here: 
https://github.com/NethermindEth/nethermind/tree/verkle/history

Though prob should wait to confirm with Tanishq

**tanishqjasoria** 21:07
https://hackmd.io/y3rNmxHmRQKHK7QK71NFzA
You can refer to this doc regarding verkle sync.
Fell free to comment if there is something that is unclear.


### 2023-10-05

**g11tech** 06:16
hi Guys, as discussed in the call if you want to spin up a local lodestar<>geth node you can clone this repo : https://github.com/blockblaz/spindevnets/tree/atgenesis  , branch `atgenesis` which configures the `electra/prague` (verkle) to run at genesis and run following scenarios:

1. Run lodestar<>geth single node - `NETWORK_DIR=kaustinen $REPO_PATH/./spin-node.sh`
     (it also plays 2 simple eth transfer transactions)

2. you can also up a pure syncing peer again with lodestar<>geth combination by running in a new terminal: `NETWORK_DIR=kaustinen MULTIPEER=syncpeer $REPO_PATH/./spin-node.sh`

The script pull the target images from docker and spins it up so that you get you going in the fastest manner possible.

-------------------------------------------------------
a) Important things to note: `genesis.json` is in the kaustinen dir
b) lodestar generates and writes its `dev` genesis in the folder where you are running from so that the other CLs can pick genesis from there while trying to sync against this single node network
c) its possible to also plug in your dev and testing by specifying full path than docker images in `kaustinen/env.vars`
d) right now it supports `geth` and `lodestar` but i will add `nethermind` and `lighthouse` to it as well.
e) you can also run the system in two node configuration : `lodestar<>geth` as peer1 which gets half the validators (`NETWORK_DIR=kaustinen MULTIPEER=peer1 $REPO_PATH/./spin-node.sh`) and another node with rest half (`NETWORK_DIR=kaustinen MULTIPEER=peer2 $REPO_PATH/./spin-node.sh`) - this can allow you to test proposals against the `lodestar<>geth` (and you can always run the sync peer as well)
f)potentially all clients can be supported, so let me know who wants to use this utility and I can get it going (with your help)

**g11tech** 06:22
(Transitions can also be tested via the `main` branch but kaustinen 2 is targetiing `verkle` genesis on top of `shapella`)


### 2023-10-06

**namngrg** 12:50
<@774033563732541451>  can you please direct me to any tests and docs related to bulk conversion method

**jsign** 13:01
I'm not sure there're docs and tests related to that conversion method. The TL;DR of that migration style is basically walking the state tree and re-inserting all key-values in a fresh VKT.
So, "long" time ago when this migration method was considered, Guillaume did a Geth tool that does that. It does use the snapshot feature of geth which is convenient reg how the walk order matches the snapshot ordering.
https://github.com/gballet/go-ethereum/blob/verkle/convert-through-files-rewrite/cmd/geth/verkle.go#L56
So if you run it with: `geth verkle to-verkle` (without args means latest known root), _it should_ do the right thing. _I think_ this should still work, but be aware this is ~deprecated now.
[btw, you'll need the preimages which can be painful]

**jsign** 13:05
<@898791107566112818>, the new Kaustinen testnet is close to be up again. After that is stable, Guillaume had the idea of trying to export the initial state plus some blocks and start building a kind of test-vector based on the testnet.
That's pretty useful to have some self-contained test data that you (and others) can use to test some stuff maybe.  I don't know if you want to wait for that (lots of things happening so don't know _when_ so it can take some time, but just mentioning depending on your urgency).

**jsign** 13:06
Or maybe you can even help doing that if you can join Kaustinen with a geth node. just thinking what can be a good strategy.

**jsign** 13:09
Like, join kaustinen, at some point dump all the VKT state in a format that is friendly for others to import, and maybe export some extra blocks so you can replay and see if state root match etc.
(Or can be more granular if you only want to test parts of stuff: pedersen hashing for trie-key, or maybe some fact about your vkt data structure impl, etc without fully integrating into kaustinen)

**jsign** 13:15
[BTW, yesterday I generated some test-vectors reg pedersen hashes and commitments for <@973535409013411850>  who is working on Besu.. if anyone is interested, lmk. Quite honestly, these things should be generated from a spec implementation and not geth, but at least to unblock him a bit and have some signal. at some point more formal test-vectors should be generated from a spec impl]

**dragan2836472** 13:22
if anyone is interested, here are the test cases from <@774033563732541451> (thanks for the support as always 🙂 ):


-- Pedersen hashing: https://pastebin.com/0RrL3Ryc
The format is:
- addr: bytes in hex
- treeIndex: The big int number in decimal notation (base 10). It's a "string" because I can put such a big integer in a JSON.
- treeKey: the result of the perdersen hash bytes

-- Vec comm: https://pastebin.com/dJyzwXnB
The format is:
- frs: a slice of 256  integers (the Frs)
- commitment: The resulting big int. [Remember that Pedersen Commitment gives you a point, then you have to do MapToScalar which gives you a Fr. This Fr is here as a big integer]


### 2023-10-10

**g11tech** 09:49
https://twitter.com/Gajpower/status/1711674400603247066

**g11tech** 09:50
tl-dr: just run `./setup.sh --dataDir k2data --network kaustinen --elClient geth` to sync verkle kaustinen 2 and do your dev/experiments


### 2023-10-13

**namngrg** 18:10
Hey <@774033563732541451> , 
Some time ago I talked you regarding this [Real world test](https://github.com/status-im/nim-eth-verkle/issues/7) - basically the motive is to battle test the implementation before the integration. 
Now we are close to the completion and its time to solve this! 
BTW to me this seemed like the bulk converstion method i.e. taking the key-values and inserting into the VKT and analyse it.
And since you also mentioned that Gballet is trying to make a test vector from Kaustinen that will help us verify. (I will also try to come up with the test vector).

Didnt have any question just wanted to share and if you have any views 🙂

**jsign** 18:16
sounds good. to be clear, i mentioned guillaume had the idea of generating test vectors from kaustinen; he's currently focusing on other things on kaustinen.
i'll be using kaustinen for other kind of analysis and double-checking of many things; so i can also at some point help with this.


### 2023-10-19

**namngrg** 12:30
Hi <@774033563732541451> , 
- The Kaustinen testnet is running right? The homepage of testnet is down. Anywhere I can see the stats of testnet?
- Afaik only lodester has implemented consensus changes for verkle right? Which is done in [this](https://github.com/ChainSafe/lodestar/pull/5805) branch

**milos88** 12:34
Is there some documentation on how kaustinen works? Like how is it setup and what information is currently sent around?
For example:
- Is it a fork from the mainnet and at what block, or is it brand new blockchain?
- If it is a fork, how does it do the transition? I read few documents on this, but I'm not sure what was decided approach.
- When new block is built and propagated, do other nodes need to have entire state or can they verify new block just with the data in it (meaning, is data required for execution and proof sent with the new block)?

**jsign** 12:37
- "Yes" but we're doing some tests and checking stuff still; we've founds some bugs already. So there're still some checks to be done before we can announce it's ready.
- Yes. I use the setup that <@792822129019584562>  mentioned above.

**jsign** 12:38
- New blockchain
- N/A :)
- This testnet will include the pre-state (as previous Kaustinen) and also post-values. So yes, other nodes could verify the blocks without having the full state.

**milos88** 12:57
Ah, so we have post-values as well. That's great! Is plan for that to stay once verkle is on the mainnet as well?

**jsign** 13:13
This is the first time we include it in a testnet, so I'd call it an experiment for now. If that will remain in mainnet, is hard to know today.

**milos88** 13:35
Thanks a lot for the clarifications


### 2023-10-23

**milos88** 09:08
Is https://eips.ethereum.org/EIPS/eip-6800 the best documentation (should be used as a reference) regarding Verkle Trie and how it works?
Is there such documentation regarding generating proofs and verification?
I can't find single location where that is cleanly described. It feels like information is scattered across multiple posts/websites and it's unclear if they are still relevant (some were written quite some time ago). And let's say I don't care about correctness or fully understanding math and why it works, just how to implement everything from the start.
Or is recommendation to look at code of some existing implementations and try to understand how that works?

**jsign** 13:02
To understand the Verkle Tree datastructure, I'd recommend: https://blog.ethereum.org/2021/12/02/verkle-tree-structure (and 6800, yes)
For a "spec" python impl, I'd recommend:  https://github.com/crate-crypto/verkle-trie-ref (I'd _definitely_ not recommend "porting" other clients implementations)

**milos88** 13:15
But to understand how exactly proof generation and verification works, I would have to read and understand the code in details, right? (the link and 6800 focus on tree itself, not the proof). 
The best explanation that I found (and was studying carefully last few days) is this: https://dankradfeist.de/ethereum/2021/07/27/inner-product-arguments.html . I understand it on high level only, but I feel like I'm missing some key details.

**jsign** 13:16
well I was based on your expectation of:
> And let's say I don't care about correctness or fully understanding math and why it works, just how to implement everything from the start.

**jsign** 13:17
There're definitely things that could be better documented.

**milos88** 13:20
I do need to understand some details in order to implement it :). I don't need to understand why somebody can't fake the proof, or why this specific curve was selected or how to optimize all calculations, etc.

**jsign** 13:21
I've been thinking for a while to write some doc that explains some parts of proof generation that today are \ undocumented. 
The proof generation has two parts: the "tree part" (which I conisder undocumented), and the "cryptography part" which I think is documented (but maybe scattered).

**milos88** 13:22
I did spend last couple of weeks learning about many aspects that are here that I didn't know previously, and I do understand most of it. It's that I'm missing some details, and they are mostly related to proof generation.

**milos88** 13:23
and I can't find some really good explanation of that part (e.g. compared to how Verkle tree itself), at least how exactly to use it in the Verkle Tree context

**milos88** 13:24
yes, that would be very helpful 🙏


### 2023-10-26

**mratsim** 14:27
My notes are here, do note that there was a change from KZG to IPA: https://github.com/mratsim/constantine/issues/182

**milos88** 15:03
Thanks, I will take a look


### 2023-10-30

**uink45** 05:42
Hi, is there a networking specification available for Verkle trees? I have been able to find documentation about the 'wit' protocol in DevP2P, however, i am not sure if it is being actively used in any of the Verkle testnets.

**dragan2836472** 14:17
Question:

Imagine we have 2 storage slots that we want to save to the trie. For that we need to derive the trie-keys for them. Example:

pedersen_hash(address1,trieIndex1 / 256) -> 0x0c8ca4aa6d74880db2c2bf3adfae2ac9cf01ebeb590403293d9c70aa07c3090a

and

pedersen_hash(address2,trieIndex2 / 256) ->
0x0c8ca4aa6d74880db2c2bf3adfae2ac9cf01ebeb590403293d9c70aa07c3090b

These 2 only differ in last byte - i guess this is possible. Since we are chopping of last byte for the subIndex(trieIndex % 256) that means the value would be overwritten in the trie. Or it could be they differ in first byte (it could be that we reverse bytes here, but the issue is the same)

So:
Is having same 31bytes(first 248bits) for different input in pedersen(MSM which produces a banderwagon element serialized to base field (x coordinate), so its 253 bits (which is still larger than 248bits)) considered negligable?

I know <@774033563732541451> did some testing regarding this here: https://gist.github.com/jsign/cb633d1439050b81906a53ea3f083405

But I'm not sure how to interpret those (I guess the case I described above is considered negligable, but want to confirm?)

**jsign** 14:25
That case that you describe should be negligible (if I understand your question correctly). This fact is not specific to Verkle Trees but any other kind of hashing function, since your output domain is bounded in size.
The same applies to sha256 or any other hashing function... there will be collisions for sure, just that they're designed to be hard to be intentionally found.

**dragan2836472** 14:26
aham thanks. so even if we chop off last byte

**jsign** 14:27
Yes. I mean, chopping bits of course increase the probability by  2^bits but if you still consider all the remaining ones is quite a lot. (assuming all output bits are uncorrelated/uniform)

**dragan2836472** 14:29
what i meant is here we are not using Hash() directly, but chopping of last byte and puting something "fixed"

**dragan2836472** 14:31
makes sense

**rudolf6** 17:24
Agenda for tomorrow's VIC below. Feel free to add any items to the agenda 🙏

https://github.com/ethereum/pm/issues/882

**gballet** 19:14
no wit isn't used in any of the verkle testnets. In its current specification, it seems only useful to beam sync and verkle proofs make it unnecessary to query individual nodes out of band.

**uink45** 20:52
Thanks <@353136597522448385>! Are nodes free to query only specific portions of state (for the purpose of getting to know their account balance or starting a full sync) from other stateful nodes via the snap protocol? And do nodes get down scored in terms of peer scoring if it is unable to fulfill requests from other if it doesn't have the state? I am assuming this is not currently present in the testnets.


### 2023-10-31

**rudolf6** 13:25
Verkle Implementers Call starting in 5 mins: 
https://meet.google.com/odf-tghm-ttu


### 2023-11-06

**matkt0** 14:27
Hi <@353136597522448385> I'm trying to generate all the keys (balance key, nonce, chunck of the code etc) and values to insert in the verkle trie for an account and storages
Do you have some tests I can use to verify my implementation (keys and values generation)


### 2023-11-09

**gballet** 09:28
hey so Ignacio is currently working on it, but if you want a quick test, the kaustinen block explorer now has a "Stateless" tab when you look at a slot. If there isn't too much traffic (e.g. right now) you can send a transaction and check what the output is in the "stem" column.
[attachment: image.png]

**gballet** 09:29
dora.kaustinen-testnet.ethpandaops.io

**gballet** 09:36
you are correct, snap sync is not currently present in the testnet. When they arrive, they will indeed have some state query mechanism similar so snap sync.


### 2023-11-10

**matkt0** 13:43
thanks it's working fine

**gfukushima** 15:16
I was wondering if there are any specs (or drafts) with the EL changes required at the engine API. I managed to find a fork with some consensus spec (here:https://github.com/ethereum/consensus-specs/blob/db74090c1e8dc1fb2c052bae268e22dc63061e32/specs/verge/beacon-chain.md) but haven't found anything on the EL side. Would somebody be able to point me in the right direction? Thanks!

**matkt0** 16:32
key tests


### 2023-11-13

**agnxsh** 08:23
Hey verkle team, <@706747269424218124> and I from the Nimbus team are around the conf room assigned for Verkle, if anyone is around, would love to catch up 
cc <@353136597522448385> <@774033563732541451>

**milos88** 09:31
I tried now to go to the meeting room, but at the entrance I was told that it was only from 1pm-3pm (basically just the online part). Can anybody from the team confirm what is happening?


### 2023-11-16

**rudolf6** 08:49
Recording from a recent discussion led by <@353136597522448385> and <@774033563732541451> at Devconnect. They cover a bit of an introductory overview for those less familiar with verkle, before diving into some more specific topics like verkle sync. Apologies for the not-so-great video quality. 

Thank you to everyone that attended! 

https://drive.google.com/file/d/1COFcDX_OXWIcIuiZFWWem4rS0SFKu_UZ

**milos88** 11:38
<@353136597522448385> and the rest of the verkle core team, are you still at Devconnect and do you have time today or tomorrow to chat a bit more about Verkle and Portal Network integration? And to finish discussion on whether it's possible to generate the proof for affected values post block (assuming statelessness or keeping small state only)

**gballet** 11:43
Would love that but we need to find Götti

**gballet** 11:45
Can you come to programmable crypto ?

**milos88** 11:57
I have a ticket for Solidity Summit, and I believe that's in the same area, so I'm coming there

**milos88** 12:03
Actually, it's not in the same area and I don't have a ticket. Let me see if I can still get it

**bridge-bot** 12:05
<asqyzeron> Are you outside?

**bridge-bot** 12:05
<asqyzeron> Because we can come out

**milos88** 12:09
It's not a rush. If you have time later today or tomorrow, we can meet in the coworking area
Otherwise I can come outside (I'm in the coworking area at the moment)

**bridge-bot** 12:12
<asqyzeron> Now would be a good time because reuniting us might not happen again

**milos88** 12:26
Ok, I'm on my way


### 2023-11-18

**dragan2836472** 09:55
hey there, during the fellowship there were multiple people invloved with verkle trie, here are our presentations (cohort is ending this month):
https://app.streameth.org/devconnect/epf_day/session/verkle_in_nim

https://app.streameth.org/devconnect/epf_day/session/postverkle_state_expiry

https://app.streameth.org/devconnect/epf_day/session/verkle_tries_in_circuit

Would be cool to hear feedback from more senior people (or anyone) in the space (at least i would like to hear feedback)


### 2023-11-22

**mratsim** 19:11
cc <@415548822983278593> The verkle in circuit is related to the discussion we had at progcrypto regarding EIP-2537 need (BLS precompiles)


### 2023-11-27

**holgerd77** 09:24
Just wondering since I was questioned about this on Discord and we already stumbled upon this opcode a couple of times when doing stuff in a more stateless way: what is the future of the `BLOCKHASH` opcode in a stateless (verkle) world? 🤔

Has this been already discussed or written down somewhere (happy to pointers, no need to rewrite all the stuff here)?

So the opocode provides a number -> hash mapping for the last 256 blocks, correct me if I am wrong.

Has it been discussed (e.g. in a verkle context, but generally if things go "more stateless") to deprecate this opcode at some point? Or will requested number -> hash block mappings be included in the witness for a block?

**sky.cactus** 09:39
The two plans I have seen are to include the needed mappings in the witness, or move the mapping into the state trie (so `BLOCKHASH` opcode is basically just an `SLOAD` of sorts).

**holgerd77** 09:43
Interesting. Thanks!

**sky.cactus** 09:43
I highly doubt removing `BLOCKHASH` opcode would be accepted as that would break a number of contracts.

**bridge-bot** 09:53
<asqyzeron> > <asqyzeron>  right, we do not have any support for blockhash in kaustinen. I am adding it as a topic to the next VIC (re @verkle_bot: <holgerd77> Just wondering since I was questioned about this on Discord and we already stumbled upon this opcode a couple of times when doing stuff in a more stateless way: what is the future of the `BLOCKHASH` opcode in a stateless (verkle) world? 🤔

Has this been already discussed or written down somewhere (happy to pointers, no need to rewrite all the stuff here)?

So the opocode provides a number -> hash mapping for the last 256 blocks, correct me if I am wrong.

Has it been discussed (e.g. in a verkle context, but generally if things go "more stateless") to deprecate this opcode at some point? Or will requested number -> hash block mappings be included in the witness for a block?)

**bridge-bot** 09:54
<asqyzeron> but for applications that are currently available, as long as you statelessly execute all blocks, you can save the block hash of each block

**holgerd77** 10:06
I see. For a stateless execution of blocks that would mean though that a client would always need to wait for 256 blocks to pass until a safe all-contract execution becomes possible. Which is likely not the final state of what we want.

Thanks for putting it on the call agenda!

**holgerd77** 10:43
Other topic: Was trying to find some basic information about the new verkle testnet https://verkle-gen-devnet-2.ethpandaops.io/ (what has changed? When did it start? Something like that, so: from a only-half-following perspective).

The linked "Network Spec" https://notes.ethereum.org/@ethpandaops/verkle-gen-devnet-2 though returns a 404.

Would be good if we can move to add some base testnet info like this (if not already there somewhere) so that it get's a bit easier to follow up. Good place might also be a short README addition here (?) https://github.com/ethpandaops/verkle-devnets/tree/master/network-configs/gen-devnet-2 .

//cc <@412614104222531604>

**barnabasbusa** 10:45
we launched it last friday, and didn't have time to catch up on all the different bits and pieces yet.

**barnabasbusa** 10:46
Will be working on a similar spec sheet as what we did for dencun .

**holgerd77** 10:55
Thanks a lot, sorry, not meant as an impatient note, great that it will be added! 🙏 🙂

**barnabasbusa** 11:05
shouldn't return a 404 now, and it should give you a good indication about the spec changes (which was none, compared to the previous testnet.) 

We decided to do a rename, to be able to keep track of the number of different devnets, and make it easier to follow in case there is a relaunch. 

Let me know if you got anymore questions.

**rudolf6** 16:16
Reminder: Verkle Implementers Call tomorrow (Nov 28th) at 14:00 UTC

Add agenda items: https://github.com/ethereum/pm/issues/902 

Call link will be shared here in channel


### 2023-11-28

**proxima424** 11:43
I was just reading this paper on Verkle Trees that sending proof sizes in the network for larger trees increases `bandwidth consumption.`
What is this bandwidth consumption we're talking about?
( gas usage maybe? )

**bridge-bot** 11:58
<asqyzeron> that's network bandwidth

**rudolf6** 13:23
Comment added from Holger on the topic of BLOCKHASH: 
https://github.com/ethereum/pm/issues/902#issuecomment-1829699020 

https://ethresear.ch/t/the-curious-case-of-blockhash-and-stateless-ethereum/7304/4

**rudolf6** 13:49
VIC starting in 10 min: 
https://meet.google.com/odf-tghm-ttu

Agenda:
https://github.com/ethereum/pm/issues/902

**g11tech** 15:01
yea BLOBHASH accesses within the same block (within the current executing tx) so that shouldn't be an issue

**jsign** 15:17
The sublte point is that then a stateless EL is actually trusting the CL (stateful) to provide that data (blob hash).

**jsign** 15:21
To extend a bit more on my point: if you have an EL client and want to statelessly verify a block that uses this opcode -- then how you can resolve that opcode result if you don't have a CL? (i.e: mostly thinking about the block witness giving you (in theory) a self-contained execution unit, which isn't the case if these opcodes are used?)

**jsign** 15:22
This situation appears on any opcode that relies on history or "state" that isn't part of the tree (which its validity gets resolved with the witness verif)

**g11tech** 16:40
versioned hashes are part of the txs in the block and hence can be extracted from there, CL hashes are for verifying the commitments in the CL block match with those in the transactions

**g11tech** 16:42
the dependance on the CL is already there for stateless client because the witnesses are not part of the blockhash right now and totally fed by the CL to the stateless client, so that is a more concerning problem imo

**g11tech** 16:43
i think we should include witness root in the blockheader and also provision to sync witnesses through peers via may be a extended get body api or via a totally new endpoint in case we want to keep it optional for ELs to serve it

**jsign** 16:49
I see the CL role there as a medium to get the witness -- but from where the stateless EL gets the witness is somewhat irrelevant, as far as the witness is valid.

**g11tech** 16:50
right, how do we know witnesses are correct?

**jsign** 16:50
By verifying the proof against the previous block state root

**g11tech** 16:51
ahh .. that module is not currently ingesting the witness in the current format and hence is being skipped... (so yea not a design problem ... just impl problem)

**jsign** 16:52
So technically you don't depend on a trusted CL, since the EL can verify that witness proof.
Now the point I wanted to stress, is that if the stateless EL needs to ask some external party to provide some result for an opcode execution -- then that's quite unfortunate.

**jsign** 16:52
You mean that for blobhash that isn't the case?

**g11tech** 16:53
yup blobhashes are in the  block txs itself so thats not the case for this opcode

**jsign** 16:53
But the witness doesn't prove data in the block in general, only in the state tree.

**jsign** 16:53
Who gave you those txns? the CL, right?

**g11tech** 16:54
yes, but these txs are part of block hash

**jsign** 16:54
The hash of the block you're currently trying to verify

**g11tech** 16:54
yes

**g11tech** 16:55
anyway EL depends on CL for feeding it the correct block of the canonical chain, so that depedance is still there

**jsign** 16:56
As a CL I can fake the blob hashes, giving you a state root for this block that will match wahtever the stateless client will calculate.

**jsign** 16:56
So the stateless client will consider this block valid

**jsign** 16:56
When the blob hashes are completely forged. Or am I missing something?

**g11tech** 16:56
that is true for any block... i don't understand

**g11tech** 16:57
EL can feed it any "VALID" block ... so CL is anyway trusted in that sense for the canonicality of the block

**jsign** 17:03
Yes, the CL can actually invent a block with whatever transactions. My point is mostly around that for these cases in which you need to trust the CL to give you "EVM data" to execute the block, that's simply another door to manipulate the resulting calculated state root. If the EVM only depends on state tree data, then that's not an open door

**jsign** 17:03
I guess you can bite the bullet and not be concerned... just a bit "annoying"

**jsign** 17:04
As in, the "witness" isn't self-contained with all the data needed to execute the block -- so some data escapes the proof validation.

**jsign** 17:09
In your argument of "CL is trusted anyways" doesn't lead to the conclusion of: then why have witness proofs? (i.e: if the witness was provided by the CL)

**g11tech** 17:11
witness proofs are important because witness is not part of block hash so no where to know if they belong to this particular block

**jsign** 17:13
A proof is a claim about some data being part of a defined state root -- it's not tied to any kind of block-hash claim.

**jsign** 17:14
You mean if we add the witness as part of the block hash, taht solves the same problem?

**g11tech** 17:14
it solves tampering problem, not correct state transition problem

**g11tech** 17:15
to verify state transition is correct, one need proofs linking them to pre state

**g11tech** 17:16
but blobhashes comes in block txs so i don't understand what issue is there w.r.t. trusting CL to provide you a valid block

**jsign** 17:20
You need the proof, and trust the CL for this extra data if you use this opcodes that read data outside of the tree.

**g11tech** 17:20
in that way txs are this extra data used for block execution

**g11tech** 17:23
and i agree you need proof to verify correct state transition to verify against pre state that you already trust (recursively)

**g11tech** 17:24
but the blobhashes are extracted from actual serialized block txs so , blobhashes trust === block txs trust

**jsign** 17:25
The thing you're trusting the CL for is that you're following the "right chain". At least that is true if the EVM execution only depends on tree state.

**jsign** 17:25
If you also turst the CL to give you _data_ to do the EVM execution, then you're also trusting it for something else.

**jsign** 17:25
So your EVM required data is 99% proved by the witness, but 1% not

**g11tech** 17:25
txs are the EVM data

**g11tech** 17:26
right chain == txs === blobhashes

**jsign** 17:26
To follow the right chain -- not to calculate the correct state root for those txns (if you only depend on the state tree)

**g11tech** 17:27
txs is what determine the state root no?

**jsign** 17:27
txns + all the data you need for EVM exec

**jsign** 17:28
Let's say you don't care about following the right chain.

**jsign** 17:28
If the EVM only depends on state tree data, then with witness proofs you know the state transition is correct.

**jsign** 17:28
If you need CL data to execute some EVM opcode, then you're not

**jsign** 17:28
Maybe this discussion is purely semantic

**g11tech** 17:28
blob txs directly give blobhashes

**jsign** 17:29
yes that's fine

**jsign** 17:31
You can interpret this as "advisory data"

**g11tech** 17:31
yea the entire block as a unit is CL data, one just needs to verify that the data is not tempered with which is what the blockhash is there for, so if a CL wants to alter data and put in a new stateroot and also replace the blockhash there isn't anything EL can do to detect it (blobhashes or not)

**g11tech** 17:33
so the entire block verification is with reference to this particular blockhash and you can't do anything much than to trust it and validate everything against it

**jsign** 17:34
Yeah, that's fine... which block is the correct one is a consensus prob

**g11tech** 17:34
yup excatly, so if you trust blockhash canonicality then you can trust blob hashes


### 2023-11-29

**spencer_tb** 13:21
What does a witness proof look like exactly, does it contain all the proofs to verify every transaction within a block? Or is it more of an aggregated single proof for the entire block? 😄

**jsign** 13:23
Note that the witness isn't proving execution of transactions, it's proving the provided data needed to execute the block. So it's a _state proof_ not an _execution proof_.
The witness contains:
- All the key-values needed to execute the block (i.e: pre-state)
- A proof that all these provided data is indeed contained in a partial view of the tree with root equal to the state root fo the previous block. (i.e: this data isn't invented, manipulated, etc -- similar-ish to a merkle proof)

**jsign** 13:27
BTW, I'm currently writing an article that tries to dive deep into this _witness_: what it is, how is built, how is verified, etc. So hopefully soon-ish it can help many people understand all this without (necessarily) reading code.
(Still feel free to ask -- just mentioning)

**spencer_tb** 13:39
Ahh okay perfect, that makes sense thanks for clarifying!

**spencer_tb** 13:39
The reason I am asking is for test generation within `execution-spec-tests`, as I think we should update how we generate tests within the framework. We essentially have an input alloc (pre-state) and output alloc for every block that is processed using an external client t8n tool. For each block it looks like we should retrieve the witness from a client (either from the t8n tool or another command), and verify that the key-values within the returned witness match the pre-state (input alloc) we pass into the client t8n tool

**spencer_tb** 13:39
Also would it make sense for us to generate a proof for each block and verify it matched the proof within the witness returned from a client (t8n tool or another)? That way when we generate tests, at each block we verify the entire witness matches instead of the only the key-values

**spencer_tb** 13:39
This sounds great! 😄

**jsign** 13:41
<@755913785620824175>, nice, yes I like how that sounds -- I think all those points are good ideas.

**jsign** 13:42
I believe most clients will leave the witness generation to the end. Like, after coding the new verkle tree datastructure, doing the gas accounting changes, and the state migration code.
So there's definitely time before these witness tests will be used -- but I think is a good idea to think about them for sure.

**jsign** 13:43
Witnesses are mostly relevant to enable stateless clients (so not entirely urgent), and (apparently for now) probably used in syncing. (If we can make witness generation fast enough after seeing how much resources hosts are left after 4844...)

**spencer_tb** 13:43
If we had this, we could use this within hive! The verified witness in our generated fixtures could be checked against the witness returned from an rpc call (not sure if eth_getProof will be used or another, i.e eth_getWitness) before clients execute a block

**spencer_tb** 13:44
Ahh great to know! Thanks 😄


### 2023-11-30

**philogy** 10:31
Hey is EIP-6800 still the goto spec if I want to understand what a future Verkle-Ethereum is very like going to look like?

Developing a smart contract and am looking to have it be optimized for Verkle trees already

**jsign** 10:34
I think for the case you're mentioning, you'd be more interested in understanding https://eips.ethereum.org/EIPS/eip-4762
Since the gas cost changes is probably what you'll try to optimize for.

**philogy** 11:52
Where's the best place to ask questions and make comments on the upcominng Verkle changes? Mainly questions like:
- couldn't the code size limit be lifted or largely increased now if accessing code is metered?
- addresses are annotated as `bytes32`, however the EIPs (EIP-6800, EIP-4762) don't seem to specify whether `CREATE` & `CREATE2` will create contracts and return with addresses actually being 32-bytes long
- why are things like contract nonce, version and code size packed into 1 leaf to minimize the common leaf accesses (maybe balance could be packed in too if restricted to 2^128)

**philogy** 12:03
Furthermore the new metering for the `*CALL` and `SSTORE,SLOAD` opcodes is not entirely clear, is the base cost for these opcodes no always `100` with the only additional gas according to the state access/write event schedule? What about when the immutable pre-verkle state tree is accessed with one of the opcodes? Or is the entire tree transferred over upon first access free of charge?

**philogy** 12:04
EIP-4762 just says:
> Remove the following gas costs:
> - Increased gas cost of `CALL` if it is nonzero-value-sending
> - EIP-2200 `SSTORE` gas costs except for the `SLOAD_GAS`
> - 200 per byte contract code cost
> 
> Reduce gas cost:
> 
> - `CREATE` to 1000

**gballet** 12:09
> couldn't the code size limit be lifted or largely increased now if accessing code is metered?
it could, but it's not the purpose of this EIP

> addresses are annotated as bytes32, however the EIPs (EIP-6800, EIP-4762) don't seem to specify whether CREATE & CREATE2 will create contracts and return with addresses actually being 32-bytes long
you are mixing up tree address with eoa/contract addresses, eoa/contract addresses are unchanged at 20 bytes and tree addresses are also unchanged at 32 bytes

> why are things like contract nonce, version and code size packed into 1 leaf to minimize the common leaf accesses (maybe balance could be packed in too if restricted to 2^128)
because we want to make it stateless, on the one hand, so only pay for what is accessed, and zk friendly, on the other hand, so have every item use a fixed format instead of the highly zk-unfriendly rlp

**gballet** 12:13
>  is the base cost for these opcodes no always 100 
not always, it's only paid on first access, the cost dpeends on whether you already opened locations around it, and when it's been read/written once it's the same cost as reading a "hot" memory location

> ﻿What about when the immutable pre-verkle state tree is accessed with one of the opcodes?
there is a client-side optimization that makes it possible to read both the pre and post state at the same time, and so reading the former state is somewhat "free".

**philogy** 12:20
Ah I see that makes sense, yeah so the `*CALL` opcodes,  `SSTORE` and `SLOAD` all cost `100` **+ tree write/access costs**.

When it comes to packing I don't mean doing RLP, I just mean putting the values at fixed byte offsets e.g. first 16-bytes is balance, next 8-bytes nonce, next 4-bytes the version and last 4-bytes the code size. This should be quite zk friendly, no? 

Also to double check the base cost (not including tree write/access) of both `create` and `create2` is to be changed to 1000?

**philogy** 12:23
Another question I had is for the storage slot tree key derivation why not have storage keys after the header start at the `MAIN_STORAGE_OFFSET` rather than `MAIN_STORAGE_OFFSET + HEADER_STORAGE_OFFSET` i.e. changing the `get_storage_slot_tree_keys` function to:

```python
def get_storage_slot_tree_keys(storage_key: int) -> [int, int]:
    main_offset: int = HEADER_STORAGE_OFFSET + storage_key
    if main_offset < CODE_OFFSET:
        pos = main_offset
    else:
        pos = MAIN_STORAGE_OFFSET + main_offset - CODE_OFFSET
    return (
        pos // 256,
        pos % 256
    )
```

This would allow 256 keys (`[64; 320)`) to be stored together in the same sub-tree instead of only having the next 192 storage keys in the first main storage sub-tree

**jsign** 13:21
> When it comes to packing I don't mean doing RLP, I just mean putting the values at fixed byte offsets e.g. first 16-bytes is balance, next 8-bytes nonce, next 4-bytes the version and last 4-bytes the code size. This should be quite zk friendly, no? 
zkEVMs circuits deal with variables as scalar field elements of the underlying EC. any kind of arbitrary byte-offset/"bit crafting" format adds friction to the circuit design.

> Another question I had is for the storage slot tree key derivation why not...
That's a good point. I'm not sure about the original rationale in this decision, but it might be that it was preferred to have storage slots be more natural alignment of 256 at the cost of that second "group" not being (completely) filled.

**philogy** 14:01
On the packing topic, yes it would require extra constraints but I think the trade-off would be worth it considering no packing would lead:
1. To some state bloat (3-4 extra leaves / account)
2. 600-800 gas extra per call
3. 20.1k-26.8k extra gas per create

As far as I understand, for zk circuits, doing such an unpacking (`(x // S) % M`) is not too expensive, assuming no custom gates (just `a * b + c`) it's 2-3 field multiplications and additions and 2 range-constraints?

Not sure how verkle proofs work in zk but I assume that while cheap it's also not completely free to verify a witness with a few additional leaves?


### 2023-12-01

**ngweihan_eth** 06:19
Wrote a guide on how to join the latest verkle testnet, may refer to it if anyone is interested in running a node on it:
https://hackmd.io/gZP7Yti0Tna3lgZEgammhQ?view

**jsign** 11:09
To summarize your proposal: for accounts, pack balance+nonce+codesize in a single 32-byte value (i.e: offset 0) — having to do bit-(un)packing to access/write those. 

Let’s assume that for circuits this adds some overhead that we’re willing to accept to help out of circuit impls (i.e: short/medium term). 

Sharing extra thoughts (might be others):
- This can reduce witness size and number of openings to prove/verify. [Which is related to the gas cost reduction you mention]
- For reading the tree: we don’t save “work” in the tree-accessing part, since calculating the tree is per stem, so that was already one MSM. (Edit: Regarding disk lookups, I dont' think it makes a diff. If the client uses flatdb is already O(1). If uses a tree, all values are saved as "unit" probably))
- For updating the tree: in some cases it save some work, reducing the number of scalar muls to update C1.
- I don’t think state bloat is a problem, since clients can optimize their leaf node serialization in any way possible. e.g: for EOA leafs (which they can identify), they can pack values in the most efficient way for their db. (Actually, it will be recommended they do that for other cases in storage slot ranges probably)
- This design optimization “leaks” into the external world. For example, if you’re looking at post-state values in the witness, as a lib you have to be aware that nonce+balance+codesize need this byte-unpacking work. (Not sure it’s a big deal, but just mentioning — today each value has a clean interpretation)

Every time I said “some cases”, mostly means cases in which both the nonce+balance gets mutated (for tree writes). Or nonce+balance(+codesize) gets read (for the witness). 

I don’t know if this idea was ever considered — maybe <@353136597522448385>  or <@555483069038198827>  know.

**philogy** 11:12
Very good summary of my proposal 👍

**holgerd77** 12:17
Just jumping in here: trying to trace a transaction/block (block 13) on the current Kaustinen iteration from https://verkle-gen-devnet-2.ethpandaops.io/.

I trie both `eth_traceBlockByNumber` and `eth_traceTransaction`, also both with both tracer options (`callTracer`/`prestateTracer`).

Here is an example call:

```shell
curl -X POST -H "Content-Type: application/json" --data '{"jsonrpc":"2.0","method":"debug_traceBlockByNumber","params":["0xd", {"tracer": "prestateTracer"}],"id":1}' https://rpc.verkle-gen-devnet-2.ethpandaops.io/|jq
```

All variants give me the following:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32000,
    "message": "tracing failed: nonce too low: address 0x687704DB07e902e9A8B3754031D168D46E3D586e, tx: 0 state: 13094"
  }
}
``` 

For now I assume this is known and tracing is just not yet implemented into verkle-geth version. If this assumption is false and/or this could be easily fixed, please ping me. Guess this would ease debugging on our side a lot if tracing in some form would be available.


### 2023-12-03

**philogy** 15:13
I received a transfer (with value) on the Verkle testnet to an empty account at a gas cost of `34,300` and I'm trying to understand how it's arriving at that cost based on EIP-4762 but I don't fully get get how it arrives at 13.3k + intrinsic cost (21k).

```
According to EIP-4762 a transaction has:
10x access events (version, balance, nonce, code size, code hash for origin and target)
 3x write events (origin.nonce, origin.balance, target.balance)

For the origin (since non-empty):
1x WITNESS_BRANCH_COST + 5x WITNESS_CHUNK_COST + 1x SUBTREE_EDIT_COST + 2x CHUNK_EDIT_COST = 6,900

For the target (since empty):
1x WITNESS_BRANCH_COST + 5x WITNESS_CHUNK_COST + 1x SUBTREE_EDIT_COST + 1x CHUNK_EDIT_COST + 1x CHUNK_FILL_COST = 12,600
```

For a total of `19,500` above intrinsic, together it should've cost 40,500? Reading EIP-4762 it's also unclear what it means by "If `leaf_key` is not `None` [...]" in different places as `leaf_key` is part of the tree key and an integer? Maybe it means the tree key but excluding access/write events for empty keys as it says also seems to yield an incorrect result. Any help understanding the metering is appreciated!

**philogy** 15:18
The combination I found that seems to add up is without the `CHUNK_FILL_COST`, but that seems to violate the spec?

**philogy** 15:20
Or are balance tree keys assumed to be set to zero already?


### 2023-12-06

**jsign** 15:25
Hey, sharing some (hopefully) useful info for VKT crypto libraries maintainers.

I’ve finished writing all planned test vectors here: https://hackmd.io/@jsign/verkle-test-vectors#Cryptography-test-vectors [that doc also lists some non-crypto related tests vectors, but those will probably come next month -- which can be more relevant for client core-devs]

These crypto test vectors try to cover many angles of things that can go wrong in implementations, so I wanted to at least help all libraries consider them to include in their test.
You can see the test vectors here: https://github.com/jsign/verkle-test-vectors/tree/main/crypto

It also includes a “test runner” that tests all this in `go-ipa`, so you can also look there if you have further questions about particular tests and how they’re run. [Not sure `go-ipa` runner will live in that repo instead of moving it to the repo itself, but thought can help other libraries for a while to find it in the same repo].
Of course, if you find something odd, it can be that you simply have a mistake, the test vectors are incorrect or ambiguous, or a bug in `go-ipa`. If there’s something odd, send me a DM.

As next steps probably we’ll include these tests in the Rust (me/<@427491045308235776> ) impl, but also suggest other libraries like ones written in Nim (cc <@570268431522201601> , FYI!), Zig (me?) to consider them.
(PD: for now these are ad-hoc test vectors out of the usual testing infra — in the future we can include them in more official repos and/or spec if their format and scope make sense)

**mratsim** 16:41
cc <@706747269424218124> <@785811170387951616> <@898791107566112818>

**advaitasaha** 16:44
Okk I will go through the test vectors, and will add what's missing in Constantine
cc <@785811170387951616>

**agnxsh** 16:44
Yes <@774033563732541451>  I’ve been following up on them, currently using a few test vectors from there to make update_commitment work for besu. Will use them in Nim very soon as well.

**agnxsh** 16:50
Specifically this one https://github.com/jsign/verkle-test-vectors/commit/234a3b2e7589eb8757e6a2cebbb306ddf23d9ba1

**jsign** 16:51
Cool, glad these are being useful 👍


### 2023-12-15

**milos88** 22:41
Linking post from another channel https://discord.com/channels/595666850260713488/672059911034634243/1185341147254620241


### 2023-12-18

**rudolf6** 07:00
Reminder: Verkle Implementers Call (VIC) #9 starts in ~7 hours 

Agenda: https://github.com/ethereum/pm/issues/917

Link: https://meet.google.com/odf-tghm-ttu

**milos88** 12:06
I have one topic I would like to discuss, but maybe I can get an answer here instead. I will add it to the agenda anyway.
It's regarding storing and storage size of the Verkle nodes. More specifically:
- is there some recommended encoding for storing and transfering over network for Verkle nodes? I assume that in many cases (especially for leaves), many values will be 0 and there might be some optimization that can be done (e.g. bitmap, sparse vector)
- did anybody do analysis on how full archive node would grow in size in Verkle world, comparing to Merkle? I have a feeling grow would be quicker in Verkle case (I can elaborate more on this if needed)

**bridge-bot** 13:16
<asqyzeron> There is no recommended storage method, since this will depend on the database format that people use. I can speak for geth, we are indeed not storing non-nil values using a bitmap and are planning to use some special cases e.g. for accounts to save even more space, although this isn't a priority so we haven't done it yet.

Since we haven't implemented these space savings, we didn't make any analysis of the space saved, but a quick and basic back-of-the-envelope calculation gives a rough saving (without all sparse vectors optimizations) of 9%.

**bridge-bot** 13:17
<asqyzeron> we are close to shadow-forking holesky, it will be easier to give you more accurate estimates then.

**rudolf6** 13:51
VIC starting in 10 min

**milos88** 15:01
Continuation from the call.
<@353136597522448385> Regarding sending 8K nodes over network, you are right. You don't need to send entire node, you can send the commitment for the next node done the path and proof for it.
But to do that, you have to store entire node yourself, and for that you have to receive entire node in the first place.

**gballet** 15:02
yeah that makes sense

**gballet** 15:02
but you can also update your local copy as you go I guess, one commitment at a time, so even the first time you could start with a partial view of these 8kb, right?

**milos88** 15:09
well, depends on what you want to store.
Intuitive idea is to store only nodes whos commitment is close to your NodeId (e.g. using xor as distance), in which case you can't do what you are suggesting.
Other idea that we were exploring recently in context of Merkle trie was some path-aware distance, but it has _hot-spot_ issues and we decided not to use it (and I believe would apply for Verkle as well). The issue is that some frequently updated values are updated in almost every block and clients close to that spot will have significantly more data to process and store.

**milos88** 21:28
Coming back to something from today's meeting
- Did I understand correctly that geth with Verkle stores only commitment to inner nodes, and not children commitments?
- Does it only store the latest value or historical as well?
- Is it able to answer any historical queries, like "what is balance of wallet A, 10 blocks ago" and how?

**jsign** 21:34
- This was mentioned by Guillaume in the context of geth, which implements path base state storage. In that context (which might not apply to other clients), you can do an optimization to avoid storing twice some commitments. In this assumption, every node in the tree has a determined place to look at it in the db so you don't need to use commitments as "hash references". That allows you to avoid saving the child commitments. 
- Nodes usually store some historical nodes just for reorg reasons, so they can reorganize the state if some blocks are reverted. The way this is implemented I guess depends on clients, but you can think about them as diff layers.
- I guess full nodes _might_ be able to do that, if you're in that "reorg threshold". If you want all the history, you might need to ask an archive node.
(Note: all this isn't part of the Verkle Tree EIP requirements/expectation, but might depend on each client impl)

**milos88** 21:40
That's all what I understood as well. Did any client implement archive node for verkle case? The one that can answer questions for blocks outside "reorg threshold"?

**gballet** 21:40
no archive node yet, maybe when erigon has joined the testnet

**milos88** 21:44
Thanks! I'm wondering if archive nodes can avoid storing children's commitment and how would that work. Do you know if anybody started working on Erigon implementation?

**gballet** 21:45
yes Somnath but he's just started

**gballet** 21:48
and is it possible to avoid storing the commitment for the children? yes, by keeping an index of updates for each path, which is what erigon does

**gballet** 21:49
geth discontinued archive mode for now, we will re-enable it in the future.

**gballet** 21:49
I'm talking about `master` geth, not even the verkle version

**milos88** 21:57
is this something like, for each node (identified by path) and each children, every change that happened (sorted by block)
and if you need node's value at some point in time, you would binary search changes for each children and combine them together
or is it something more sophisticated?

**milos88** 22:31
Just realized that "each node and each child" actually means historical commitments for each node (since they are already indexed by path) 🙄


### 2023-12-19

**tanishqjasoria** 11:09
we(nethermind) are also working on fixing the archive storage to work with verkle tree
it might be released in a month or two

**milos88** 11:14
good to know. are you taking the same approach that I described or something else?

**tanishqjasoria** 11:24
kind of, for archive state we will only store the leaf nodes and no internal nodes

**milos88** 11:25
but in that case you won't be able to create the proof for it, correct? which is fine, just wanted to be sure

**tanishqjasoria** 11:34
yes, no proofs for historical state


### 2023-12-31

**philogy** 07:13
Hey could someone at least point me to where the gas metering logic for the new state tree is in kaustinen geth?

Thanks!


### 2024-01-02

**tanishqjasoria** 10:22
The current testnet does not account for `CHUNK_FILL_COST`


### 2024-01-04

**philogy** 06:28
Is this just a todo or are changes planned for the EIP?

**tanishqjasoria** 07:21
it is a todo for now.


### 2024-01-12

**gfukushima** 08:22
just clarifying the question above, is kaustinen running with all of gas reforms specified in the EIP 6800?

**bridge-bot** 10:29
<asqyzeron> yes

**mempirate** 13:42
Also interested in this. Have you figured it out?


### 2024-01-15

**rudolf6** 13:17
We are still working on updated numbers here. <@774033563732541451> is working on a "Kaustinen analyzer" which should be able to answer this 🙏

**rudolf6** 13:22
**Reminder: Verkle Implementers Call in ~40 minutes. **

Agenda: 
https://github.com/ethereum/pm/issues/930

Link: 
https://meet.google.com/odf-tghm-ttu

**rudolf6** 14:23
Also just to clarify: we don't expect "block size" changing meaningfully compared to Merkle, ignoring the potential inclusion of the "execution witness" in the block. 

And for the "execution witness", it's possible/likely it will be propagated via a separate subnet (rather than in the block itself)

**mempirate** 14:28
Ah yes I was referring to the size of the witness! And wrt propagating it through a different subnet, what are the benefits here besides networking? Isn't the block+witness a single logical unit?

**rudolf6** 16:01
Benefits are mostly around flexibility/upgradeability of the proof/witness in the future (e.g. changing the format without a hard fork, easier pruning of proofs/witnesses past a certain finalization point, not forcing all validators to have to "understand" proofs, etc).. the block+witness doesnt necessarily need to be a single logical unit. 


<@774033563732541451> or <@353136597522448385> may have more context to add if im forgetting anything

**bridge-bot** 16:10
<asqyzeron> yeah that's it

**rudolf6** 22:49
Recording from today's call: 
https://youtu.be/r7CA6L6yOWI (should be done processing in a few mins)

**gakonst** 23:01
BTW just read Oliver's notes, I wonder how yu guys think about Verkle priorities? From our POV it's felt like figuring out a rock solid migration path seems the top prio, or is that off?

**rudolf6** 23:14
Yeah, I think most agree it's still a top priority in terms of how critical and hairy it is. 

It hasn't received as much attention on the most recent calls, as there had previously (further back) been a good bit of discussion and solid progress made on that front (by Guillaume/Ignacio and several others). Though ofc still more work to do. The next big milestone is the shadowfork and some add'l testing. 

Will let <@353136597522448385> / <@774033563732541451> share any thoughts, but probably will soon get resurfaced on an upcoming call for us to dive into the latest, gain more confidence that we are still on the right track & everyone is on the same page when it comes to the transition strategy 🙏

**jsign** 23:40
<@486477492434239488> , yeah, we've dedicated several calls before to the migration to describe the current plan "detailed enough" to have a POC (which we've in for geth) and looks performant enough for the data set we've used (whihc is a reduced dataset compared to mainnet).
So the current plan on that front is that Guillaume is working on a shadow fork so we can test the current implementation with a bigger database to do a more data-driven decision making on the current plan (if it's good enough, new bottlenecks, etc).
Also, it would be useful when more clients do the impl and see the performance on their side since there might be more custom bottlenecks (or not) depending on the client architecture.

At some point when the plan looks solid, we should definitely put the state migration mechanics as part of the spec... but for that we'd like to get first more data (from clients, from the shadow fork, etc) to solidify more the plan.

**jsign** 23:41
In the meantime we're touching in VIC calls other parts of the spec that need some definition (e.g: today we touched mostly on the BLOCKHASH situation for VKT, which is still an undecided and is also important to have a plan on that to not leave holes in the spec). So we're kind of trying to progress in as many directions as possible.


### 2024-01-16

**ralexstokes** 01:06
curious for the context, has anyone thought about reworking BLOCKHASH?

it could be fused into the state (currently is not) or we could just deprecate in lieu of 4788

also feel free to point me to a call if it was discussed there

**jsign** 01:09
Yeah, today I did some presentation to refloat this topic. You can see the presentation here https://docs.google.com/presentation/d/1Vcotuj6FpjcV6JYlvu6nk97svcsr-xahydhnoC_zPkg/edit?usp=sharing

Prob the call recording will be available soon

**jsign** 01:10
Also mentioned in ethmagicians today some related concern about 4788

**rudolf6** 02:18
Starts here at 35:15

https://youtu.be/r7CA6L6yOWI?si=R0oDe7P2BIU73cgi

**gballet** 07:15
We discussed using 2935, which is going to be implemented for the next Kaustinen relaunch, and see how well it works for us.


### 2024-01-19

**jsign** 11:31
Hey everyone. Wanted to share a deep dive into Verkle proofs and other stuff.
I hope you’ll find it helpful: https://x.com/ignaciohagopian/status/1748306175483863477?s=20

**bridge-bot** 16:26
<dankrad> > <dankrad>  Amazing work :) (re @verkle_bot: <ignacio (jsign)> Hey everyone. Wanted to share a deep dive into Verkle proofs and other stuff.
I hope you’ll find it helpful: https://x.com/ignaciohagopian/status/1748306175483863477?s=20)


### 2024-01-29

**rudolf6** 02:32
Reminder: Verkle Implementers Call in ~12 hours (at 14:00 UTC) 

Agenda: https://github.com/ethereum/pm/issues/941

Link: https://meet.google.com/odf-tghm-ttu

**rudolf6** 13:59
Call starting now


### 2024-01-31

**matkt0** 13:10
<@353136597522448385>   you mentioned that in the current testnet, there are likely bugs that have been fixed and that there could be sync issues with it. Could you remind me when we will start another testnet so that we can attempt to sync without having to worry about whether it's a fixed bug or something we need to investigate on our side?


### 2024-02-01

**abcoathup** 05:45
<@1010280066028142662> was there a recording (couldn't see it on YouTube) and/or notes (couldn't see any on your Twitter)?

**rudolf6** 05:59
hey yeah here's the YouTube: https://youtu.be/YTwUc38GiUI

Notes coming shortly via Twitter 

Sorry lil bit delayed this week

**gballet** 06:07
yeah testnet relaunch is imminent, fixing some merge issues in the branch. When this is done, we are good to go.


### 2024-02-02

**rudolf6** 19:51
https://vxtwitter.com/gballet/status/1753390094567047643?s=46&t=Wvdt5z9cJIQ0FpcP8DswUg


### 2024-02-05

**matkt0** 14:48
When I run lodestar quickstart I see `--networkid 69421`  `--override.prague=1706865900`  in the logs but If I check the genesis file https://config.verkle-gen-devnet-3.ethpandaops.io/el/genesis.json it's `"pragueTime": 1706866200`  I have some peering issues with my Besu node and it could be the reason. what is the value I need to use ?


### 2024-02-06

**matkt0** 08:58
lodestar quickstart


### 2024-02-08

**rudolf6** 15:53
Initial agenda for next week's VIC. Feel free to suggest any additions in the comments
https://github.com/ethereum/pm/issues/950


### 2024-02-12

**rudolf6** 13:55
Verkle Implementers Call starting in 5 min

https://meet.google.com/odf-tghm-ttu

**rudolf6** 14:00
starting now


### 2024-02-13

**abcoathup** 02:05
Can you upload the recording to YouTube and ideally share notes publicly (e.g. Twitter/Farcaster).  🙏

**ngweihan_eth** 13:06
https://twitter.com/rudolf6_/status/1757358635636969930


### 2024-02-14

**rudolf6** 04:33
Thanks <@606464909907197983> ! 

<@365300888354422794> here’s the recording: https://youtu.be/rwpNQ8VBDwg


### 2024-02-19

**tim_clancy.eth** 01:12
Hi everyone, just wandered in here via verkle.info being shared today via a Vitalik tweet. That site says that the overlay method is the leading candidate for the tree migration which leads me to looking at https://notes.ethereum.org/@parithosh/verkle-transition mentioning a conversion duration of ~one month. Is this still roughly the current thinking of everyone involved?


### 2024-02-20

**abcoathup** 03:52
From the Verkle overview & current status presented at ACDE early Feb: 

~2 weeks to build Verkle tree prior to upgrade
https://docs.google.com/presentation/d/1R_UkS0WyGN1FK3qYxSBK5zZxBbN8Cx2mFHQj6rQ0jRA/edit

**rudolf6** 07:49
Yep thats right. Though we will have an even better idea after the completion of the upcoming shadow fork. Should be able to share more info soon <@256265780843249664>


### 2024-02-23

**rudolf6** 15:25
Current agenda for next week's VIC: 
https://github.com/ethereum/pm/issues/958

As always, feel free to suggest any items for the agenda


### 2024-02-26

**rudolf6** 13:55
Verkle Implementers Call #13 starting in 5 mins: 

https://meet.google.com/odf-tghm-ttu

**chfast** 15:47
I had to leave before the end, but about system contracts:

I'm not very aligned with the vision that every feature has to be enshrined in the client's code. In VT world any code is a problem so let's put everything in "precompiles". I'm still waiting for ERC-20 precompile proposal...

**chfast** 15:50
But to the system contract itself: I think specifying logic as EVM bytecode is very good idea. The client only need to have a pre-defined list of addresses. You can use the same list and exclude their code from witness. Done.


### 2024-02-27

**_shemnon** 01:05
For cases where the precompile can be fully expressed in EVM, yes.  But in cases such as L2 bridging and other actions that cross layers a magical system contract is often the only way to express it.

**chfast** 17:46
This is about BLOCKHASH system contract

**dragan2836472** 18:32
does anyone have an idea why in the bandersnatch paper curve equation for short weistrass form is: y^3=x^2 - 3763200000x − 78675968000000. Link: https://eprint.iacr.org/2021/1152.pdf

and arkworks has different parameters:
https://github.com/arkworks-rs/algebra/blob/master/curves/ed_on_bls12_381_bandersnatch/src/curves/mod.rs#L43 cc <@427491045308235776>

**dragan2836472** 20:02
answer is here: https://github.com/arkworks-rs/curves/pull/158#discussion_r1323172895 note: this shouldn't impact any implementation since verkle uses twisted edwards form iiuc


### 2024-02-28

**gakonst** 02:11
How do people feel about the witness pricing based on intermediate trie node accesses? Is that UX acceptable? Worried about a "verkle made erc20s more expensive in gas terms" risk a little

**.vbuterin** 03:29
making the interfact to the trie anything but a black box key-value store feels like a really big long-term tech debt risk imo

**.vbuterin** 03:30
why would verkle make erc20s in particular more expensive?


### 2024-02-29

**_shemnon** 06:22
A gas cost that scales with the impact on the trie I think is a win long term. Better than directly fiddling with the gas schedule every 5 years to up the cold load costs. The ratios of the gas schedule for storage to non-storage costs could require some tuning.  We may want to consider an explicit gas limit adjustment to ensure there is no drop in TPS.


### 2024-03-01

**abcoathup** 02:17
Any notes from VIC #13?
Recording: https://www.youtube.com/watch?v=ekxELDRsv4Y&t=3s

**rudolf6** 02:50
Coming shortly! Sorry bit delayed with travel

**gakonst** 03:21
making the interfact to the trie


### 2024-03-03

**agnxsh** 20:22
So does Constantine


### 2024-03-11

**rudolf6** 06:16
Hey all! Reminder: Verkle Implementers Call in ~8 hours (14:00 UTC) 

Agenda: 
https://github.com/ethereum/pm/issues/972

**rudolf6** 13:50
VIC #14 starting in 10 mins:
https://meet.google.com/odf-tghm-ttu

**notnotstorm** 21:44
is anyone aware of a working verkle implementation deployed on mainnet? e.g. for airdrops


### 2024-03-13

**ngweihan_eth** 10:53
u mean VKT in a smart contract?

**notnotstorm** 17:14
yes


### 2024-03-24

**tr1.xxy** 19:30
<@761645159095599144> <@570268431522201601>  I have been trying to implement the bandersnatch curve in sage in the short weierstrass form with negative a and b. Sage automatically changes them to the positive modulo of the prime which is okay until I try to define the generator of bandersnatch as a point on the curve. Then it shows an error saying that the point I am trying to define doesn't lie on the curve. This shouldn't be happening right? Any ways to fix this?


### 2024-03-25

**mratsim** 01:17
I'm in vacation atm, but can you link to code in case the fix is deceptively easy.

**rsscno1** 02:07
Hello everyone. I am a prospective PhD student and currently doing research on ETH storage reformation for gas saving. Now I am struggling to find the “most official” or “highest potential to be applied in further upgrades” implementation of Verkle Tree scheme. According to eip-6800, it seems to be a single-layer tree eventually? Whereas the codes inside eip-6800 describe a milti-layer Verkle Tree with branch width 256. I am confused which one is the preferred option? (or in fact eip-6800 is already discarded?)

**dragan2836472** 02:48
it could be due to this change: https://github.com/arkworks-rs/curves/pull/158#discussion_r1323172895

**dragan2836472** 02:57
I have one question regarding how L2s (to be specific zkEVM type1) will work with verkle trie data structure:

- To my knowledge their goal is to recreate the same trie struct and "prove" that "edit" of the trie is done correctly, so having `state_root_1` and applying many (sparse) pedersen MSMs in the trie and proving that `state_root_2` is calculated correctly. Does this leave some space for additional optimization/aggregation of proving multiple same/similar MSMs? For example IPA multiproof proves and aggregates proofs for similar thing for verkle on L1 (membership proof) but here it's a bit different?

**tr1.xxy** 06:50
https://github.com/rupam-04/error

**tr1.xxy** 06:51
sorry but I couldn't really understand this

**gottfriedherold** 10:43
Hi <@810942641516707861> : You are using the point  G = ban(0x29C132CC2C0B34C5743711777BBE42F32B79C022AD998465E1E71866A252AE18,0x2A6C669EDA123E0F157D8B50BADCD586358CAD81EEE464605E3167B6CC974166) as a generator. These coordinates are only valid in *twisted Edwards* coordinates.

**gottfriedherold** 10:44
But you are using short Weierstrass form, so you need to also provide the generator in the appropriate coordinates for the *short Weierstrass* model.

**gottfriedherold** 10:46
The coordinate for the subgroup generator in Weierstrass coordinates are given by x = 0xa76451786f95a802c0982bbd0abd68e41b92adc86c8859b4f44679b21658710, y = 0x44d150c8b4bd14f79720d021a839e7b7eb4ee43844b30243126a72ac2375490a according to the Bandersnatch paper.

**tr1.xxy** 13:21
Okay this worked, thank you sm

**rudolf6** 13:50
Verkle Implementers Call in 10 min: 

Agenda: https://github.com/ethereum/pm/issues/977

Meet: https://meet.google.com/odf-tghm-ttu


### 2024-03-29

**abcoathup** 00:46
Josh's recap of Verkle Implementers Call #15: 
https://twitter.com/rudolf6_/status/1773494895233335759


### 2024-04-02

**mpn9737** 10:05
Just throwing this question out there (not sure if it has been already discussed):

Is it really a good idea to transition to EC-based Verkle Tries right now given that Quantum Computing is progressing and may be used to attack the state in the future? Shouldn't we primarily look for purely hash-based alternatives? (or at least quantum-safe)

**.naddison** 11:29
Noob question, does the verkle implementation change the merkleization of the consensus layer? Or is it isolated to the execution layer?
I ask as I'm looking at constructing proofs of validator balances from the consensus layer to the execution layer using the Beacon block root hashes that are now available in the EVM from EIP-4788. There's no point in doing this work now if its going to change with the verkle implementation.
Thanks

**bridge-bot** 11:36
<asqyzeron> > <asqyzeron>  the consensus layer will keep using the merkelization for the forseeable future, only the execution layer will use verkle proofs (re @verkle_bot: <.naddison> Noob question, does the verkle implementation change the merkleization of the consensus layer? Or is it isolated to the execution layer?
I ask as I'm looking at constructing proofs of validator balances from the consensus layer to the execution layer using the Beacon block root hashes that are now available in the EVM from EIP-4788. There's no point in doing this work now if its going to change with the verkle implementation.
Thanks)

**bridge-bot** 11:38
<asqyzeron> > <asqyzeron>  yes, it's really a good idea: quantum computing is still years down the road - if it ever becomes practical at all - and hash-based trees create proofs that are too large to realistically be propagated along with the block in a timely manner (re @verkle_bot: <mpn9737> Just throwing this question out there (not sure if it has been already discussed):

Is it really a good idea to transition to EC-based Verkle Tries right now given that Quantum Computing is progressing and may be used to attack the state in the future? Shouldn't we primarily look for purely hash-based alternatives? (or at least quantum-safe))

**milos88** 14:55
Did anybody do analysis on what impact would Verkle tree have on the storage if it would be applied on the current state?
For example, average number of updated trie nodes (either just leaves or total or both)?

**milos88** 14:56
I assume the exact storage would depend on the implementation, so that's why I'm looking at more common metric, i.e. number of updated nodes

**jsign** 15:00
<@261161007982968833>, we were in the path of doing that with some shadow fork attempts but some big rebase got in our way (and other vkt tasks of course). we also have a verkle style chain importing for geth but we have run it with some oldish (smaller) data -- we're planning to run it with newer state to gather those interesting metrics, and probably have better estimations on others (e.g: witness size, etc).

**jsign** 15:01
also getting a sense on how 4844 extra overhead plays with vkts and have a better intuition how low hardware setups would perform (now there's real mainnet load history).

**milos88** 15:06
thank you for the quick response. do you have some estimate on when those interesting metrics would be available?

**jsign** 15:08
no estimate, but hopefully we can work that in the next months.

**rsscno1** 20:09
I am willing to do such an analysis as it marks an essential step in my current research project on Eth storage data structure optimization. The major deficiency is that, as <@774033563732541451> mentioned, there is yet an official implementation of vkt applied in Eth next upgrade. Even when it's limited to the theoretical protocol, there is neither evidence that the final vkt is like single-layer or multiple layers, nor the details of how a subtree's polynomial commitment is maintained or upgraded.

**rsscno1** 20:11
I would like to ask for an official document of the protocol actually used to build the mkt for the next upgrade.


### 2024-04-03

**.vbuterin** 09:57
> Is it really a good idea to transition to EC-based Verkle Tries right now given that Quantum Computing is progressing and may be used to attack the state in the future? Shouldn't we primarily look for purely hash-based alternatives? (or at least quantum-safe)

I think my answer to this is, stateless-to-stateless transition is significantly easier than stateful-to-stateless, and the verkle transition includes some key one-time changes (esp around gas costs), and those two facts together mean that, with the verkle tree transition done, the total complexity of a transition to ideal STARK-friendly binary merkle trees drops by ~4x

**.vbuterin** 09:57
So it's actually a perfect stepping stone

**.vbuterin** 09:57
btw I *have* seriously brought up the idea of dumping verkle trees last-minute and going straight to binary hash trees

**.vbuterin** 09:58
The argument against basically is: we would have to choose between either stark-friendly hashes, which are not cryptographically mature enough, or sha256, for which proving is too slow


### 2024-04-04

**mpn9737** 07:40
thanks for laying that out again 🙏


### 2024-04-06

**alexf5200** 09:36
Hello everyone 👋
Me and <@703292811969036399> are trying to run some benchmarks on the cost of ERC-4337 after Verkle. I was looking for a way to apply post-verkle gas costs in `go-ethereum` but so far I wasn't able to use it.
Is there currently a way to do it? If so, could anyone please help us with some instructions on how to bring up such a node locally?

I didn't see any documentation on the topic, but what I have tried is setting `VerkleTime` and/or `OverrideVerkle` parameters in config/genesis file. I tried the `master` branch and a few others, but got crashes every time.

Thank you!

**rudolf6** 11:07
In addition to what Vitalik helpfully explained here, for those curious on the quantum topic I'd also recommend checking out:  

1) Ignacio's explainer on the tradeoffs of using EC-based Verkle (wrt quantum), and other areas elliptic curves currently used (1:09:21): https://www.youtube.com/live/H_M9bjwtMhU?si=L5c0YsIu0LeN7cSg&t=4161

2) Vitalik's recent ethresearch post on how to hard-fork in a quantum emergency: https://ethresear.ch/t/how-to-hard-fork-to-save-most-users-funds-in-a-quantum-emergency/18901 

(my own 2c is there are solid reasons to debate verkle vs potential other solutions, and quantum-readiness is a variable but shouldn't be a driving factor at this current point in time)

**rudolf6** 11:09
cc <@353136597522448385> who may be able to provide guidance (sidenote: <@703301497194152108> may also be helpful to attend the next Verkle Implementers Call if you are able 🙏  April 8 @ 14:00 UTC and agenda here: https://github.com/ethereum/pm/issues/1005)


### 2024-04-08

**milos88** 08:32
Is MPT -> Verkle migration path decided? If not, what options are considered as most likely?
I know that there were multiple ideas and approaches and I'm wondering what is the current status

**milos88** 08:35
And another not related question, is it possible and how to get a verkle proof for a block from the testnet, if I'm not running a node myself?
Or even a step further, can I and how run a testnet **stateless** client?

**rudolf6** 13:30
Verkle Implementers Call in 30 minutes

Agenda: https://github.com/ethereum/pm/issues/1005

Meet: https://meet.google.com/odf-tghm-ttu

**rudolf6** 13:59
Starting now

**rudolf6** 16:09
(discussed these questions on the VIC today. Re-sharing here for those not on the call) 

1. Migration path is ~90% decided. Current idea is to use the "overlay method". Guillaume/Ignacio have a working poc. And other teams are starting on their own implementations. See this doc for a summary of the potential methods: https://notes.ethereum.org/@parithosh/verkle-transition

2. How to get Verkle proofs: other than just syncing, Guillaume mentioned we could potentially tweak the explorer to save and provide the proofs. And maybe allow downloading the witness bytes, or anything else that's interesting. (note: Dora is currently down, so cant check atm. but normally see https://dora.verkle-gen-devnet-5.ethpandaops.io ) 

3. Run stateless client: Milos to reach out to Gajinder. Will see if we can get some notes shared for others interested 🙂

**milos88** 17:02
<@792822129019584562> It seems that I can't dm you. Can you accept my friend request or write me directly?


### 2024-04-11

**mpn9737** 11:12
Had some time to take a look at vitalik's post.
It doesn't cover the impact if verkle tries based on ec-crypto are included in the picture.
I think it would be interesting and worthwhile to have that perspective written down there (or alternatively somewhere else) as well.

**mpn9737** 11:14
Maybe, one of the core questions I have on my mind:
Do EC-based Verkle tries significantly change the impact of Quantum-based attacks on Ethereum and/or the proposed migration procedure?


### 2024-04-13

**milos88** 06:31
I have a question regarding one function from EIP-6800:
```
def pedersen_hash(inp: bytes) -> bytes32:
    assert len(inp) <= 255 * 16
    # Interpret input as list of 128 bit (16 byte) integers
    ext_input = inp + b"\0" * (255 * 16 - len(inp))
    ints = [2 + 256 * len(inp)] + \
           [int.from_bytes(ext_input[16 * i:16 * (i + 1)], 'little') for i in range(255)]
    return compute_commitment_root(ints).hash_point_to_bytes()
```
Is it ever used for an input that is not exactly 64 bytes long? More specifically: `address + tree_index.to_bytes(32, 'little')` .

**milos88** 06:34
If not, can we change it to something like this:
```
def get_tree_stem(address: Address32, tree_index: int) -> bytes31:
    tree_index_bytes = tree_index.to_bytes(32, 'little')
    
    ints = [2 + 256 * 64, # maybe hardcode or change this to something else
            int.from_bytes(address[:16], 'little'),
            int.from_bytes(address[16:], 'little'),
            int.from_bytes(tree_index_bytes[:16], 'little'),
            int.from_bytes(tree_index_bytes[16:], 'little')] +
           [0] * 251
    return compute_commitment_root(ints).hash_point_to_bytes()[:31]
```
I think this would make it and it's purpose much clearer


### 2024-04-16

**chfast** 07:47
Is this the main verkle tree discussion channel?

**parithosh** 08:36
mostly on matrix, DM me your username and i can add you there

**gumb00** 11:03
<@353136597522448385> <@774033563732541451>  Here's the description of EOF header size bounds as promised https://notes.ethereum.org/@ipsilon/eof_header_access_in_verkle

**jsign** 11:11
thank you!


### 2024-04-19

**milos88** 12:52
As some of you know, I'm researching the Portal Network and Verkle Trie integration. I just wrote a high level article or my progress so far:
https://ethresear.ch/t/portal-network-verkle/19339

If possible, I would like to discuss it briefly at the upcoming call on Monday. Basically to answer questions, and receive feedback and suggestions

**rudolf6** 13:44
Sounds great! Will add to agenda

**brendan0099** 19:42
I think that blake2s would be a good candidate hash function here - we anticipate ~20k hashes/s performance for the plonky3 proving system. It also has the advantage that it doesn't impose a performance penalty on zk-proving L1 blocks on certain performant proving systems, unlike Verkle trees, which are tied to a particular finite field.


### 2024-04-22

**rudolf6** 13:35
Verkle Implementers Call in 25 mins

Agenda: https://github.com/ethereum/pm/issues/1024

Meet: https://meet.google.com/odf-tghm-ttu

**rudolf6** 14:01
Starting now


### 2024-04-25

**abcoathup** 05:07
<@1010280066028142662> will there be a recording and/or notes/recap?

**rudolf6** 10:59
hey hey! yep just updated the links here: https://github.com/ethereum/pm/issues/1024

thanks for checking!

**m0_ox** 22:39
As with the c-kzg-4844 repo (https://github.com/ethereum/c-kzg-4844), are there any plans for IPA / verkle crypto implementations in C or Rust with bindings for other languages? Do any strong candidates exist already that don't currently have bindings?


### 2024-04-26

**bridge-bot** 12:15
<asqyzeron> yes, rust-verkle is currently used by ethereumjs for example https://github.com/crate-crypto/rust-verkle

**m0_ox** 14:03
Yep, this is a good starting point. Thanks 👍🏽


### 2024-04-29

**draganrakita** 08:56
Aren't verkle going to break a lot of contracts that depend on setting `gas_limit` on any `CALL`s as gas accounting is very different for bytecode execution? Is analysis on this done by anyone?

**bridge-bot** 10:10
<asqyzeron> if they use the old gas model, they will break for sure, but it's no different than any other previous change to the gas schedule.

**bridge-bot** 10:10
<asqyzeron> it's up to the tx sender to check that they have enough gas for their tx to complete

**bridge-bot** 10:13
<asqyzeron> as for the analysis, we are currently working on that, it will take a few more weeks to share the results. This being said, replaying old transactions can only take you so far: it will just tell you by how much the gas costs will increase, not how many contracts fail - obviously, historical txs that were sent, were sent to be compatible with the gas schedule at the time

**bridge-bot** 10:23
<asqyzeron> ah ok you mean the call cost, yeah, if they hardcode it, they will have to redeploy for sure

**_shemnon** 15:01
This is why "remove gas introspection" is on the EOF feature list.  EOF calls can't do that so the answer to gas issues can be "send more gas"

**bridge-bot** 15:44
<asqyzeron> that doesn't matter, unfortunately, as long as there will be legacy contracts

**_shemnon** 15:52
May need to consider a mechanism like 2930, or extend it to cover that case.


### 2024-04-30

**agnxsh** 13:24
https://github.com/mratsim/constantine/tree/master/constantine/eth_verkle_ipa we have one written in Nim (Nimbus team), if you're interested, and yes C/Rust bindings can be generated from this, however, they haven't yet been as there hasn't been any interest. most primitives for verkle here are one of the most performant.


### 2024-05-05

**rudolf6** 17:51
Heads up: we are skipping this week's Verkle Implementers Call. Back in 2 weeks: May 20th 🙏 

https://github.com/ethereum/pm/issues/1027


### 2024-05-07

**prajwolrg** 10:44
Thanks <@774033563732541451>  for your amazing article on the Anatomy of a Verkle Proof.
I learned a lot of new things.

One thing that I'd like to learn more is on how do we get new state_root from the partial view of the tree?

My understanding is that the commitment is <f, G> where f is the coefficients of polynomial obtained by interpolating values v=(v_0, v_1, ... v_255).
If we were to update any value v_i, we would have to recompute all the coefficients. 

But to recompute all the coefficients, we would need the entire f right? or the entire v..

**jsign** 11:38
Glad you found the article useful. :)
Reg your question, the vector commitment that we use is additively homomorphic. That means that if you have `C = ... + v_i * G_i + ...`, if you change `v_i` to `v'_i` then you can get the new `C'` by doing `C'=C+(v'_i-v_i)*G_i`, thus not requiring all the rest of entries.

**prajwolrg** 12:14
So the commitment is not of the coefficients of the polynomial, but the values itself? i.e. vector **a** is the vector of the values.
In that case what would vector **b** be?

**jsign** 12:23
The commitment is a commitment to a vector of field elements, which I guess is what you're calling `a`. Now, that vector of field elements can be interpreted as a polynomial in evaluation form in a paritcular domain. Thus, to evaluate that polynomial (without switching to coefficient form) you can use the barycentric formula to come up with another vector `b` of field elements, such that multiplying `a` and `b` gives you the evaluation at another point. 
But note that all this world lives in one layer "below" in the cryptography layer... for your original question most of this is not relevant. Your commitments are simply MSMs, and due to the additively homomorphic nature you can see how you can update the commtiment only with a partial view of the vector entries.

**prajwolrg** 12:32
Yup makes sense. Barycentric formula seems to be the missing piece in my understanding.


### 2024-05-08

**milos88** 17:27
I discovered a vulnerability regarding my Portal Network & Verkle research that I presented during last call (no need to panic, vulnerability is affecting only Portal Network). I will start a thread to explain the issue and the solution that I came up with, but I would like somebody else to take a look at it as in involves cryptography that I'm not fully comfortable with (ipa, multiproof) and give me feedback.


### 2024-05-13

**liquan.eth** 02:14
This is a diagram I drew based on the implementation of rust-verkle. My understand that the stem node is designed to reduce the height of the tree. But if Leaf nodes 2 and 4, or 3 and 4 appear at the same time, it will not play a role in reducing the depth, and it is a possible attack surface. And you don’t need to have the private key of the relevant address to attack. For example, I directly transfer a very small amount of ether as a balance to the account represented by Leaf nodes 2 and 4, which can deepen the depth of the Verkle Tree.
[attachment: r1feentzA.png]

**milos88** 07:49
The path in the trie is derived from the address, not the address itself. And for a given path in the trie, you can't find the address that maps to it.
So I believe that you can't perform such attack.

**liquan.eth** 13:11
I'm not sure if the [eip](https://eips.ethereum.org/EIPS/eip-6800) information is up to date:
> Note that addresses are always passed around as an Address32. To convert existing addresses to Address32, prepend with 12 zero bytes:
```
def old_style_address_to_address32(address: Address) -> Address32:
    return b'\x00' * 12 + address
```

**milos88** 13:15
EIP is up to date, but you have to read further. The `Address32` is passed to `get_tree_key` and that's where it's mapped to the tree path


### 2024-05-16

**milos88** 08:17
I'm trying to create verkle tree for the block 0 of devnet6, using [genesis](https://github.com/ethpandaops/verkle-devnets/blob/master/network-configs/gen-devnet-6/genesis.json).
I'm trying to figure out what I'm not doing correctly, and it's a bit hard because all I know is that my root doesn't match. Can somebody answer following questions:

- Which of the `VERSION`, `BALANCE`, `NONCE`, `CODE_KECCAK` and `CODE_SIZE` are always set for EOA and which one for Smart Contracts (assuming they are default values)?
- Is there a way to export all key/value pairs that are set during genesis creation from geth or some other implementation?

**jsign** 16:53
<@261161007982968833>  , i did a `geth init genesis.json` with some extra "tree dump" code to get all leaves
[attachment: genesisdump.txt]

**milos88** 17:49
Oh, that's perfect. Thanks!

**milos88** 18:25
Thanks to <@774033563732541451>'s tree dump, I was able to figure out the difference and it works now.

I was reading the contract storage key/value as U256 big endian, but it seems that key is big endian while value is small endian.

**milos88** 18:28
There is still one thing that I'm confused about.
Wasn't there a recent change to use *commitment_hash* (scalar value) for trie root (same as other inner nodes) instead of *commitment* (elliptic curve point)? Or is that a plan for the next testnet? Because it seems that trie root is still EC point.

**jsign** 18:30
There was some discussion around that some time ago, but that kind of change wouldn't work since to verify the verkle proof the block header state root is your source of truth, and you need the point (not a hash).

**jsign** 18:31
you could put the hash in the block root, but then you'd need to also provide the compressed point in the witness adding some extra bytes (and do the verification) that i'm nto sure we gain much from that

**milos88** 18:33
Ok, makes sense. Just wanted to be sure what is the status about that.


### 2024-05-19

**rudolf6** 06:59
Verkle Implementers Call #18 moved to June 3rd due to many folks traveling. 

Will collect and share async updates here. Lots of good stuff happening 🤝
https://notes.ethereum.org/@rudolf/verkle-may-updates

(everyone has edit access, feel free to add any updates from any team)  🙏


### 2024-05-23

**hiasr** 09:23
Hi, I am currently doing research regarding which involves estimating the additional bandwidth usage for stateless nodes. I saw on verkle.info that this is still a domain that requires further investigation, would these results be something you are interested in?

**hiasr** 09:31
Regarding this estimation, I tried finding an approximation for the proof size with respect to the amount of entries in the trie. For proving 1 value, the result is pretty clear. But for proving multiple values, an interesting pattern emerges. Is this a known effect? The samples are taken fully random and the proof size is determined as the serialized size of the proof produced by rust-verkle.

**hiasr** 09:31
[attachment: image.png]

**hiasr** 09:32
[attachment: image.png]

**hiasr** 09:34
Let me know if there is a more appropriate place to discuss this!


### 2024-05-24

**gakonst** 01:48
Super interesting would love to hear more

**rudolf6** 05:01
<@184616430996684800> thanks for sharing! Happy to take a look if you have further analysis anywhere! As you may already know, it's really all about the witness size: https://ihagopian.com/posts/anatomy-of-a-verkle-proof

Discussed a bit around this topic with <@774033563732541451> recently. It's possible i'm misunderstanding what you are presenting, but one thing to keep in mind is that close-together values are in the same leaf, so they actually share all the branch which should help keep witness size down. Taking *random* key values otoh is actually more measuring the worst-case scenario.

The best way to form a more clear picture of witness size will be to track in a mainnet shadowfork, to get the correct access patterns. This is something we will be running in the coming weeks (replaying of more recent block history) 🤞

**_shemnon** 13:23
> Taking random key values otoh is actually more measuring the worst-case scenario.

If there is anything the shanghai attacks proved, it is that someone will do it just to troll us.  Putting a "lid" on worst case scenarios is helpful.  Is it feasable to run this analysis out to 10^9 and 10*12?  Or are we comfortable extrapolating those out to cira 9k and 12k for a 100 value spread?

**jsign** 13:34
Probably this "worst-case" mentioning was a bit confusing. The point I tried to tell Josh was mostly around accessed-keys cost depend on the access pattern due to the grouping.
Instead of thinking about # of accessed keys which have this "pattern dependency", I'd think more about gas limit. The biggest witness size comes from any access pattern you are allowed to do withing the gas limit, and probably built it from there.

**hiasr** 16:17
To give some context to what I am doing, I am analyzing the possibility of a network where the state storage is distributed over all the nodes. It can best be described as a combination of the portal network and stateless clients. Currently, I only discuss the case of Merkle proofs, but I am expanding to Verkle Trees due to the gains regarding the proof size. I attached an excerpt of the relevant pieces, mainly the results of the Merkle experiments might be interesting (page 36, Figure 5.6 and 5.7). The case where a node has no storage or cache, is the same as a stateless client. That's why it could also be interesting for this purpose.

I took the access patterns into account by requesting the prestate of blocks over a window of ~2 weeks. This made it possible to take both the access patterns of accounts and slots into consideration.

The switch to a unified tree  makes it more difficult to do a direct mapping from the current Merkle analysis to Verkle. My  plan is to work in two steps. First, create a larger tree (I hope to get at least to 10^9) to see if the relation between proof size and amount of entries hold and create a regression for this relation. Second, analyze the effects of locality in accounts, create a few accounts in this large tree organized as per the EIP with varying amount of used slots. 

The combination of these two should be able to provide a decent approximation. Taking out the locality factor will be an indication of worst-case performance.
Let me know if you have suggestions to improve the accuracy!
[attachment: verkle_excerpt_organized.pdf]

**pipermerriam** 20:44
My teams will likely be performing live experiments for clients of this type in our state network which is going live over the next few months.  We're developing verkle support in parallel but it's unclear when we'll a live version of that to play with.


### 2024-06-01

**hiasr** 12:34
The first version of the witness estimation has been finished! 

Currently, it does not take the selective passing of code chunks into account. 
If the code of a contract gets accessed, it is assumed to need all the code.
I thought about using the callTracer in order to get a better estimation for the usage, however this has not been done yet.
If anyone has another idea to efficiently determine the amount of code chunks accessed or other remarks regarding the approach used, please let me know!
[attachment: witness_estimation.pdf]

**hiasr** 12:35
For the people who just want the results:
[attachment: image.png]


### 2024-06-03

**rudolf6** 13:32
Reminder: Verkle Implementers Call at 3pm UTC (in ~90 minutes)

**rudolf6** 15:00
Starting in 1 min

https://meet.google.com/odf-tghm-ttu


### 2024-06-07

**mratsim** 17:29
<@427491045308235776> It seems to me that for the PrecomputedWeights in the ref impl https://github.com/crate-crypto/verkle-trie-ref/blob/master/polynomial/precomputed_weights.py#L9
we can pick anything for the domain right?

In the tests it's [0, 255] that is used (https://github.com/crate-crypto/verkle-trie-ref/blob/2332ab82a77c17024861eb47fd140301c27de980/multiproof/multiproof_test.py#L32-L33)
but we could use the roots of unity so we can reuse the same code as EIP4844 KZG right?

i.e. replace https://github.com/crate-crypto/verkle-trie-ref/blob/master/multiproof/quotient.py#L6-L35
with quotient polynomial eval
https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/polynomial-commitments.md#compute_quotient_eval_within_domain
and the same outside the domain.

**mratsim** 17:29
cc <@785811170387951616> ^

**kevaundray** 21:08
> It seems to me that for the PrecomputedWeights in the ref impl https://github.com/crate-crypto/verkle-trie-ref/blob/master/polynomial/precomputed_weights.py#L9
> we can pick anything for the domain right?

Yep the equations are generic over the domain being used, so you can use any domain

> In the tests it's [0, 255] that is used (https://github.com/crate-crypto/verkle-trie-ref/blob/2332ab82a77c17024861eb47fd140301c27de980/multiproof/multiproof_test.py#L32-L33)
> but we could use the roots of unity so we can reuse the same code as EIP4844 KZG right?

We would not be able to re-use that because the order of the multiplicative subgroup of the scalar field of bandersnatch does not factor into a large enough power of 2, ie it does not have a high enough 2-adicity

**kevaundray** 21:14
sage gives:

> factor(13108968793781547619861935127046491459309155893440570251786403306729687672800) = 2^5 * 3 * 5^2 * 48407612962807291 * 2038476065687664805409 * 55352597255927763854484663053009063

So best you can get is a subgroup of size 2^5 for 2n'th roots of unity -- 48407612962807291 does form another group but its way too large and even if it was not I'd stick with 2n'th roots of unity given that the domain in question is linked to the width/branhing factor of the verkle trie


### 2024-06-08

**mratsim** 11:32
yeah did the test :/

```python
p = Integer('0x73eda753299d7d483339d80809a1d80553bda402fffe5bfeffffffff00000001')
r = Integer('0x1cfb69d4ca675f520cce760202687600ff8f87007419047174fd06b52876e7e1')
primitive_root = GF(r).multiplicative_generator()
roots = [primitive_root^((r-1)//(1 << i)) for i in range(9)]

print(f'p-1 factors: {factor(r-1)}')
print(f'primitive root of unity: {primitive_root}')
for degree, root in enumerate(roots):
    print(f'degree: {2**degree}, root: {hex(root)}')
    print(f'  check root^{2**degree} (mod r) = {hex(pow(root, 2**degree, r))}')
```
[attachment: image.png]

**jungerian** 13:53
Hey. Is there any introductional blog&paper about verkle?

**adityagupta1010** 14:05
this site contains all the info ig:
https://verkle.info/

**jungerian** 14:07
Thanks!


### 2024-06-14

**rudolf6** 14:56
agenda for this upcoming Monday's Verkle Implementers Call
https://github.com/ethereum/pm/issues/1064

and just wanted to flag one of the agenda topics: "preimage distribution" 

can read a great in-depth writeup on this topic from <@774033563732541451> which contains more background info here: 
https://hackmd.io/@jsign/vkt-preimage-generation-and-distribution

and a more recent idea for a (partial) solution to the problem from <@436244295544995840> here: 
https://notes.ethereum.org/QUOsJN2mTQOqEtUQMsBUlw

**abcoathup** 22:31
Added to Eth Magicians
https://ethereum-magicians.org/t/verkle-implementers-call-19/20305


### 2024-06-17

**rudolf6** 14:41
Reminder: Verkle Implementers Call starting in 20 mins

link: https://meet.google.com/odf-tghm-ttu


### 2024-06-21

**Deleted User** 10:56
Hi, I'm new here and interesting in verkle trie but just need to know that is Faucet doesnt work?


### 2024-06-26

**milos88** 10:49
I think I found an error in the execution witness of the block 1 of the devnet 6.

The [execution witness](https://beacon.verkle-gen-devnet-6.ethpandaops.io/eth/v2/beacon/blocks/1) says that this is the only state diff:
```json
"state_diff": [
  {
    "stem": "0x5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad7",
    "suffix_diffs": [
      {
        "suffix": 64,
        "current_value": null,
        "new_value": "0x3fe165c03e7a77d1e3759362ebeeb16fd964cb411ce11fbe35c7032fab5b9a8a"
      }
    ]
  }
],
```

Thanks to <@774033563732541451> 's state dumps, the actual state diff is:
```
5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad700: 0000000000000000000000000000000000000000000000000000000000000000
5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad701: 0000000000000000000000000000000000000000000000000000000000000000
5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad702: 0000000000000000000000000000000000000000000000000000000000000000
5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad703: c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470
5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad740: 3fe165c03e7a77d1e3759362ebeeb16fd964cb411ce11fbe35c7032fab5b9a8a
```

**milos88** 10:50
The stem `5b5fdfedd6a0e932da408ac7d772a36513d1eee9b9926e52620c43a433aad7` corresponds to the account `0xfffffffffffffffffffffffffffffffffffffffe`, which is related to the [EIP-2935: Serve historical block hashes from state](https://eips.ethereum.org/EIPS/eip-2935). (The `0x3fe165c03e7a77d1e3759362ebeeb16fd964cb411ce11fbe35c7032fab5b9a8a` is the hash of block 0, so this also matches).

I believe that the `VERSION`, `BALANCE`, `NONCE` and `CODE_HASH` were updated/initialized, but they weren't added to the witness. Alternative is that they were initialized in the state by mistake (e.g. side-effect of calculating the trie key for the hash of block 0).

If I'm not mistaken, there were some changes to the EIP-2935 since the last devnet. So this is something to look into/keep in mind for the devnet-7.


### 2024-07-01

**rudolf6** 14:50
Reminder: Verkle Implementers Call in 10 mins

link: https://meet.google.com/odf-tghm-ttu

**rudolf6** 14:56
<@456226577798135808> sorry for slow reply.. faucet should be working. Were you having a specific issue when trying to use it? https://faucet.verkle-gen-devnet-6.ethpandaops.io/

**adityagupta1010** 16:03
<@122421399213047814> dm'ed you something

**adityagupta1010** 16:04
was it recorded?, if yes then can you upload it please

**spencer_tb** 16:10
Our first release of the verkle test fixtures: https://github.com/ethereum/execution-spec-tests/releases/tag/eip6800%40v0.0.1
These will be our most basic transition tests. Filled with 0 stride set and using a small pre init mpt (based entirely on the start state of existing tests). Ideally all EL clients should pass these before we add more complex transition tests, i.e with stride enabled.

> 0 stride here means that we are keeping the MPT frozen. So the MPT is not being converted to the VKT within these tests.
> This is to keep the tests as simple as possible so we don't overcomplicate things before adding stride (when the MPT starts being converted on each block to VKT).
> So currently in these tests only blocks that are officially in the Verkle will update the VKT. Note an empty Verkle block will also write to the VKT (and change the state) due to the 2935 system contract.

If there are any issues running the test fixtures please send a message! 😄 
We plan to release genesis tests (starting at Prague/Verkle, no transition) next including tests for verkle specific EIPs.

**spencer_tb** 16:17
On a separate note, we were wondering if a method should exist to go from VKT stem -> MPT account info in a post verkle world. Specifically in relation to debugging future devnets & mainnet issues. Or whether full VKT seems suitable for most? cc-ing <@892053833121923094>


### 2024-07-10

**adityagupta1010** 10:04
<@774033563732541451> wanted to dm you


### 2024-07-15

**rudolf6** 14:53
Reminder: Verkle Implementers Call in 7 min 🫡

link: 
https://meet.google.com/odf-tghm-ttu

agenda: 
https://github.com/ethereum/pm/issues/1092


### 2024-07-23

**jcolonel** 09:10
Hello guys, I am currently working on a seminar paper for a uni course. Since I could not find a paper on this, I want to 
* give an introduction to statelessness in ETH and Verkle trees
* present implications and opportunities of the change
* address current issues/challenges and point towards future research
* contribute benchmarks/implementations if there is time at the end

Do you see value in this work or have propositions for improval? Would love to get some feedback on this 🙂

**mratsim** 09:24
statelessness is quite related to lightclient and Portal network, you have some presentations by Ethan (Nimbus) and Dapplion (Lodestar) at Devconnect Amseter in 2022 and Devcon 6 in Bogota.
Verkle Trees, you need to look at the Hackmds by Kev, see https://github.com/mratsim/constantine/issues/182 for an overview

**mratsim** 09:25
- https://our.status.im/nimbus-fluffly/
- https://github.com/ethereum/portal-network-specs

**mratsim** 09:25
Also the discussions around the Altair hardfork introducing sync committee iirc does mention statelessness


### 2024-07-24

**jsign** 13:23
Hey all. I created a new EIP which formally describes the currently expected state conversion strategy/algorithm for MPT->VKT: https://github.com/ethereum/EIPs/pull/8752/files 
(Rendered: https://github.com/ethereum/EIPs/blob/95be5e4b16cb14e3c192b1e7619f42936234cefd/EIPS/eip-7748.md)


### 2024-07-29

**rudolf6** 14:45
Verkle Implementers Call in 15 mins 📝

Call link: 
https://meet.google.com/odf-tghm-ttu

Agenda: 
https://github.com/ethereum/pm/issues/1119


### 2024-08-03

**adityagupta1010** 10:24
<@822845173016166410> dm'ed you some query regarding nethermind implementation


### 2024-08-04

**adityagupta1010** 11:54
I needed some help in understanding execution spec tests and hive tests for Kaustinen devnet, can someone give a general overview of it, where to look for them, what specs they cover till now, and what are still remaining

**jsign** 13:04
In https://github.com/ethereum/execution-spec-tests there's a dedicated branch for `verkle/main`. Today it has generic state conversion test. Then in https://github.com/ethereum/execution-spec-tests/pull/659 I'm working on 6800, 4762 and 7709.
Today we haven't shared any fixtures to run since we're currently working with <@755913785620824175> on this since Verkle requires many changes both in the testing framework and also in t8n-env for filling. Quite soon we'll finish with some remaining tasks and we'll share a first set of fixtures ready to be used by clients. Our goal is to have as many fixtures as possible ready before the next devnet launch.


### 2024-08-05

**adityagupta1010** 07:08
Thanksss!!, will got through it now


### 2024-08-06

**adityagupta1010** 12:23
hey <@774033563732541451> <@755913785620824175> might be a vague question, but wanted to ask, like is there any summary regarding all the upgrades and tests that have been planned to be included in devnet-7?

**jsign** 12:37
Reg the changes for devnet-7:
- The "big" change is implementing the gas changes discussed in Kenia. i.e: packing many account fields in a "BASIC_DATA" leaf. https://github.com/ethereum/EIPs/pull/8550/files
- Adding the parent state root in the witness (https://github.com/ethereum/consensus-specs/pull/3785)
- https://github.com/ethereum/EIPs/pull/8753/files#diff-a7ef47379aef6f6303eb68f28f81141850cf251c93d57e93dc4f5ed6f9b4b94bR165
- (Note: FILL_COSTs where left out for devnet7 and prob happen in a further devnet)
Other useful living doc reg vic calls: https://notes.ethereum.org/@rudolf/vic-notes

Reg tests: The intention decided in the last VIC is to actually solve many of the open problems in the testing framework and `evm` to fill as many tests I prepared some months ago, so there isn't a decided "list". We're literally working on that now—these last days we're making very good progress. I'll share how far we went in the next VIC and which fixtures will be ready to be run so we can catch bugs much faster before launching devnet7.

**adityagupta1010** 12:48
great precise explanation, thanks!! : )


### 2024-08-09

**rudolf6** 21:26
heads up: there's no Verkle Implementers Call next Monday. Next one in ~2 weeks. Thanks!


### 2024-08-10

**abcoathup** 01:11
Can you update https://github.com/ethereum/pm/issues/1121


### 2024-08-26

**rudolf6** 14:50
Call in 10 mins: 
https://meet.google.com/odf-tghm-ttu

Agenda:
https://github.com/ethereum/pm/issues/1121

**spencer_tb** 15:08
Latest devnet-7 test fixture release 🐘

Please read the release notes!
Ping me if there are any issues or you need a bootstrap on consuming the tests 😄
https://github.com/ethereum/execution-spec-tests/releases/tag/verkle%40v0.0.3

**jsign** 16:04
Slides of the presentation I did today in VIC reg "Verkle spec tests": https://hackmd.io/@jsign/verkle-testing


### 2024-08-29

**lu_pinto** 12:26
Hi, I searched the history here and couldn't find the answer to a question I have about verkle gas costs. I'm new to the space so bear with me 😄
I'm looking particularly at this part:
```
Remove EIP-2200 SSTORE gas costs except for the SLOAD_GAS
```

Though while checking EIP-2200 there's a part that talks about refunds whereby:
```
If original value equals new value (this storage slot is reset)

    If original value is 0, add SSTORE_SET_GAS - SLOAD_GAS to refund counter.
    Otherwise, add SSTORE_RESET_GAS - SLOAD_GAS gas to refund counter.
```

Should we consider these refunds for verkle gas costs too? If yes that means keeping these SSTORE_*_GAS constants. My guess is that there are no refunds in verkle, is that correct?

**bridge-bot** 13:06
<asqyzeron> that is correct, because the state is never cleared


### 2024-08-31

**adityagupta1010** 10:05
posted a thread today, related to verkle-zk bottlenecks, it's just a detailed summary of dlubarov's research article, could be a fun read:
https://x.com/darex_1010/status/1829810989271040352


### 2024-09-02

**dragan2836472** 12:54
I'll copy-paste my thoughts from another channel in case anyone wants to add something:

---
Nice work! This gives a nice overview, but I'm still confused with the term "verifying verkle trie" in the context of "zkevm" or L2s. **I don't think zkEVM(L2s) need a (verkle)verifier algorithm.** Still, they only need to prove that "edit" of the trie is done correctly, meaning they need to compute a new state root in the "zk", so the only bottleneck is how many Pedersen hashes you need to do in the block to get new state root. Regarding verifying verkle proof (or verifying execution witnesses are part of the "old" state root), that can be done without "zk" but natively verify that execution witnesses are canonical to the (old)state root. Then use these witnesses for the execution, and prove (in "zk") that the execution is done properly, and the new state root is computed properly (meaning, editing of the trie is done properly).

Maybe I'm wrong on this, but that's my understanding


### 2024-09-03

**adityagupta1010** 16:50
from the perspective of ZkEVMs ig you're correct maybe, but the main goal was to identify Zk-friendliness of verkle trie, since merkle uses hashing, and verkle replaces this with polynomial commitments, I think the question of Zk-friendliness of verkle might be answered if in the long run, we're able to find the answer to this question:
is ("most-optimized")SNARK-friendly hash functions(for example GKR operations for reducing the cost of hash verification) is more efficient/cheap/fast than ("most-optimized")elliptic-curve-based SNARK(that address the problem of large field size, non-native arithmetic and curve operation costs for prover-verifier composition in verkle over banderwagon) ?, or simply existing SNARKified merkle vs SNARKified verkle

**adityagupta1010** 16:53
for stateless clients, verkle might be one of the best choice, since potentially, in future SNARKifying verkle can reduce witness size to almost negligibly small


### 2024-09-09

**rudolf6** 15:00
Verkle Implementers Call starting now 

https://meet.google.com/odf-tghm-ttu

https://github.com/ethereum/pm/issues/1149


### 2024-09-12

**sophia_24798** 16:30
What do we know about verkle performance vs mpt for computing new state roots and general database io? The only bench I can find is in go-verkle and I think meant to simulate migration

**bridge-bot** 16:35
<asqyzeron> go-verkle is only concerned with the tree, so whatever benches you find are related to state root computation. They don't paint the right picture, though, because MPT and verkle recompute their state roots in a very different way.

We had some internal benchmarks that put verkle at ~30% slower than MPT, but that is before the rebase on top of the latest database improvements in geth, that would make verkle really shine. This is a slow process, so benchmarks for this are still a few months away.

**sophia_24798** 16:38
I assume it would be different for erigon and reth as well

**sophia_24798** 16:42
I’m curious because if we’re exploring using a binary trie instead, it shouldn’t be difficult to get a considerable speed up there

**bridge-bot** 16:45
<asqyzeron> no, there's no such guarantee: a lot of the performance hit is writing the DB, and binary tries would write more data to the DB.

**bridge-bot** 16:46
<asqyzeron> it is also possible to increase the speed of verkle trees by using a standard hash function like sha256

**sophia_24798** 16:49
I think most teams exploring binary tries for performance use addressable ones based on jellyfish. I’m not sure whether that would work with geth at the moment though

**bridge-bot** 16:50
<asqyzeron> what team would that be? I'm not aware of any team exploring binary tries

**bridge-bot** 16:50
<asqyzeron> except for geth, precisely

**sophia_24798** 16:51
Ah. So I’m most familiar with Sovereign SDK, but I think also Avalanche and Cosmos are exploring it

**bridge-bot** 16:51
<asqyzeron> also, not sure how Jellyfish would solve the amount of nodes issue that I described?

**sophia_24798** 16:53
I think it just allows you to better cache both reads and writes

**sophia_24798** 16:54
Rob and I worked together at parity so I was following this: https://www.rob.tech/blog/introducing-nomt/

**bridge-bot** 17:01
<asqyzeron> the scale of benchmark is a bit small compared to today's Ethereum, but that'll be a good reference point when we output our benchmarks. Thanks for the link.

**sophia_24798** 17:03
Actually now that I’m looking into it, seems the new avalanche trie is still hexary: https://github.com/ava-labs/avalanchego/tree/master/x/merkledb

**sophia_24798** 17:04
Btw, what are the geth db improvements? Switching to a path-based scheme or something else?

**bridge-bot** 17:05
<asqyzeron> yes the path-based scheme and some API stuff

**bridge-bot** 17:06
<asqyzeron> verkle plays very nicely with them


### 2024-09-13

**rudolf6** 08:04
https://twitter.com/rudolf6_/status/1834498542507098309?s=46&t=Wvdt5z9cJIQ0FpcP8DswUg


### 2024-09-23

**rudolf6** 14:31
Stateless Implementers Call in 30 minutes 

Meet: https://meet.google.com/odf-tghm-ttu

Agenda: https://github.com/ethereum/pm/issues/1159

**rudolf6** 15:02
starting now 🙂


### 2024-10-02

**matkt0** 13:04
Hi <@&688101493978562687> I need to have a pre image of the accounts and storages for my flat db benchmark . it seems we can use your client for that https://hackmd.io/@somnergy/rkeJgDO7A?utm_source=preview-mode&utm_medium=rec but not sure what are the steps to follow in order to generate it


### 2024-10-03

**somnergy** 14:12
I will write a detailed guide to how to run this. But you would need an archive node synced with Erigon 2  (v2.60.x). Do you want to do this exercise or do you just need the files?

**matkt0** 14:20
I just need the files but it will be nice to have a way to generate new file up to date regularly with the last blocks. How long it take to have an archive node ?


### 2024-10-04

**somnergy** 09:22
Depending on the hardware, 7-10 days of syncing. This will be greatly improve later this year, with Erigon 3. I will send you over the files on DM, soon-ish (sorry bogged down by Pectra)

**matkt0** 14:06
thanks will be happy also to have the guide like thatt I will be able to it on my side

**rudolf6** 20:11
🪧 hey all, heads up that there's no Stateless Implementers Call this upcoming Monday (Oct 7th) . Few folks are unavailable, so will try to keep things async this week. If anyone has anything to share, or topics for discussion, plz drop them here 🙏

**jsign** 20:13
Sharing some async updates here:
- A new version of `execution-spec-tests` for Verkle tests has been tagged: https://github.com/ethereum/execution-spec-tests/releases/tag/verkle%40v0.0.4 These were filled with a geth version that will be used for devnet7. (h/t to <@755913785620824175>  helping on the testing library front)
- While doing ^, we discovered (and fixed) some bugs in Geth and Nethermind (h/t <@822845173016166410>  for double checking filled tests before the tag, which is how we found bugs in both clients).
- AFAIK, at least two other EL clients are working on running those tests as a reparation for devnet7-readiness.
- I created EIP-7709 tests, some extra system contract tests, and I’m close to finish ~30 tests vectors reg insufficient gas border cases that are much more interesting... all which will be part of a v0.0.5 release (maybe in next week).
- There were fixes in CL clients during preparations for devnet7 launch.


### 2024-10-21

**rudolf6** 14:00
Stateless Implementers Call in 1 hour 

https://meet.google.com/odf-tghm-ttu

agenda: 
https://github.com/ethereum/pm/issues/1186

**rudolf6** 15:00
Starting now 🙌


### 2024-11-04

**rudolf6** 14:42
✨ Stateless Implementers Call in 18 minutes 

Video call link: https://meet.google.com/odf-tghm-ttu
Agenda: https://github.com/ethereum/pm/issues/1196

**rudolf6** 15:00
starting now

**rudolf6** 15:39
Following up from today's call: 

📝 coming to Bangkok and have any specific stateless/verkle-related topics youd like to discuss in person? 

plz add here: 
https://docs.google.com/document/d/1uzOP_S5eaWslyAWZw8TstyIrBPgCj7EUpiAFE0mq-UM/edit?usp=sharing


### 2024-11-05

**paulmillr** 20:53
Created a pure JS Verkle implementation which conforms to all test vectors:

https://github.com/paulmillr/micro-eth-signer/blob/main/src/verkle.ts

**bridge-bot** 20:58
<asqyzeron> bonus points for doing it all in 666 lines


### 2024-11-18

**rudolf6** 09:52
Reminder: no Stateless Implementers Call this week bc Devcon 🫡


### 2024-11-30

**hooniez** 10:04
Hi all, I would like to implement the verkle trie data structure with mock data in the same format as the one used in the testnet that uses the verkle trie. Could you please point me to the right resources?


### 2024-12-02

**ngweihan_eth** 12:29
https://verkle.info/
https://github.com/weiihann/awesome-verkle
https://github.com/ethereum/go-verkle

these should be sufficient

**pipermerriam** 15:38
One of the hard parts of dealing with the ethereum state (somewhat in a Portal context) is that it's always shifting/changing....  every new block... the proofs change somewhat significantly with new state roots.  I've been toying with a different mental model which I'm curious whether it could even be viable.

- Only calculate state roots every N blocks (N=256? 1024? unclear) call these "epochs"
- In between epochs, we simply accumulate diffs in some kind of double batched accumulator.
- The "state commitment" is then the combination of the most recent state root + the current set of state diffs.

If this scheme could work, I think it unlocks some nice features.  The main one that I'm looking at is for archival nodes.  The diffs being commmitted to in-protocol makes it easier to do densely packed distributed storage of archival state data.  Maybe there are some other benefits to this as well, such as not having to do "expensive" trie calculations at every block and being able to batch a bunch of updates together at epoch boundaries.

Anyone know if there's prior work on this topic somewhere?

**hooniez** 20:33
Thanks for that! also, is there any way to see the structure of the verkle tree in one of the testnets that uses the verkle tree? I want to see whether it is a perfect tree or not.


### 2024-12-03

**jsign** 00:42
Thanks for that! also, is there any way

**sky.cactus** 03:00
Some applications on chain may be expecting state roots to be available every block so they can validate proofs.  Changing this would break those apps.

**sky.cactus** 03:03
If you are asking in the abstract about a hypothetical blockchain not burdened by what is, I think a good way to suss out an answer is to ask what happens if you set `N` to infinity (only commit to state diffs, not state roots)?  Git is diffs all the way down and seems to work reasonably well, but it can result in failing to notice a consensus error until long after the split occurred.


### 2024-12-11

**.fjl** 13:09
We could have both though

**.fjl** 13:10
i.e. track state diff hashes in addition to the root


### 2025-01-13

**rudolf6** 14:45
Stateless Implementers Call in 15 min:

https://meet.google.com/odf-tghm-ttu

https://github.com/ethereum/pm/issues/1247


### 2025-01-25

**sophia_24798** 20:46
Does EIP-7736 make more sense to do in the same fork as the migration to a new state tree or in a subsequent fork? I’m assuming it could be refactored to work with the new binary tree proposal

**jsign** 21:09
imo, it oculd be done after. but it would be ideal to have a defined plan on how state expiry will work (e.g: if this leaf level expiry sounds convincing or not). 

>  I’m assuming it could be refactored to work with the new binary tree proposal
The the eip has a small section hinting potential ways to adapt it: https://eips.ethereum.org/EIPS/eip-7864#state-expiry
so it would be quite important to decide if that extra field or subtree will be used, so becomes an official part of the spec... even if we don't activate state expiry in the same fork.

**sophia_24798** 21:13
To be clear, you think the timing doesn’t matter from the standpoint of the migration as long as the new tree is designed with it in mind?

**jsign** 21:16
I just say it's not mandatory to be activated in the same fork, but important to know to be sure the tree can support it in the future. It could matter if we decide to do state expiry in the same fork, yes. If we do that, the state conversion is an opportunity to maybe not migrate state that's too old already (i.e. prune at that point). Or maybe keep the MPT frozen, only do writes to the new tree, and after some time whatever is in the MPT would automatically expire or similar (and at that point we drop the mpt), which has a similar effect (but has other tradeoffs -- can be complicated, inefficient, or complicate too long creating proofs)

**sophia_24798** 21:20
Okay. I assumed something along those lines: that we could benefit from coupling them in the same fork depending on how it’s done

**jsign** 21:20
_ultra mega fork coming..._ :P

**sophia_24798** 21:21
Well, maybe it makes the migration time shorter

**jsign** 21:22
Definitely sounds like a good opportunity to consider it. But of course requires a big discussion of pros and cons for sure.

**sophia_24798** 21:25
I think state expiry seems less compelling in the near term if the only argument is disk requirements since we should have rolling history expiry before then. But I would guess the window of one year in 7736 was chosen arbitrarily. I am going to coordinate some analysis to see what makes sense in terms of either time or state items. It’s possible with recent database designs like the one from Layer Zero this could allow for clients to implement in-memory merklization

**gballet** 22:17
disk size isn't the only issue that state expiry solves. It also solves the database slowdown as the state grows

**gballet** 22:17
you can't do the transition and the expiry at the same time, but you could enable expiry as soon as the transition completes

**gballet** 22:19
hmmm yeah but if you expire an unconverted mpt, how do you resurect? that's the problem with MPT state expiry : we never could figure out anything that would work. 7736 is a simple approach, but it doesn't work for the current MPT

**jsign** 22:22
The resurrection would have to be an mpt root if it's coming from that era, but could be quite big and have added complexity of having to handle two kinds of revivals (potentially forever)

**gballet** 22:24
yup, and "legacy" revival was a huge problem a lot of people tried to crack and never could. One proposal from Vitalik, back in the day, was to actually try to revive a verkle-converted frozen state (or binary if that makes sense) but I seem to remember that implied some form of addres space extension

**jsign** 22:24
<@353136597522448385>, what if if we actually migrate it to the new tree but immediately expire it in the new tree during the conversion (i mean for data tha already satisfies the expiration policy). so internal nodes are actually created and you revive leaves only in the new tree (i.e 7736 style).

**sophia_24798** 22:24
I was curious about this. It seems weird at the least

**gballet** 22:31
yeah we could do that, although I don't really see the benefit: you will still need to compute all the commitments, so no savings on the computation, and then you need to store all the stem nodes anyway. IO will be lighter, but only because the written nodes will be smaller. The amount of writes will be the same.

There are also a big challenges in doing this:  1) you need to make sure that if a value is expired in the overlay tree, the legacy one isn't being read in the previous tree and 2) because the hash order can be changed, two leaves that are "close" in the new tree (i.e. in the same 256 group) are not close at all in keccack order. So during the conversion, we find the need to "reopen" groups. If something is expired, you can't do that. So that's a complication for sure.

**gballet** 22:33
Honestly I think it's simpler to separate the two things, the state expiry can be a small fork after the big fork. We can figure out how to do both at the same time (and we might by the time EOF ships) but as a single fork it would make things even more complex, and they really don't need to be.

**jsign** 22:37
The main benefit is mostly already remove state that is expired (reg your 2) point, i don't think we need to reopen groups, since we can calculate upfront which stems (new tree) satisfy the expiration policy (all 256 values are expired)).
So yeah, despite it's doable/solvable, if frontrunning the pruning (disk size wise) isn't worth it, I agree it's better to not deal with that in the conversion and let time start running after it with the expected mechanism.

**gballet** 22:39
the reason why we need to reopen the group, is to compute the final commitment. I don't think you can go around storing all data until you know the account has been converted, especially in a binary tree context.

**jsign** 22:39
Something else about state expiry is that state revivals will also increase bandwidth usage, so depending on how blobs scaling is making progress there's a timing decision on resource usage.

**gballet** 22:39
right


### 2025-01-26

**jsign** 19:21
📣  Notice: Tomorrow's SIC call will be skipped, and we're moving the agenda to the next one!


### 2025-02-04

**timbeiko** 15:16
At <@353136597522448385>'s request, this channel is now <#824798757618188339> 🙂


### 2025-02-10

**rudolf6** 14:45
📞  Stateless Implementers Call in 15 mins 

Agenda: https://github.com/ethereum/pm/issues/1263

Meet: https://meet.google.com/odf-tghm-ttu

**rudolf6** 14:59
starting now.. come hear Ignacio present his latest binary trie proposal 🔥


### 2025-02-11

**jsign** 15:48
📄  Summary of SIC #30 call: https://hackmd.io/@stateless-consensus/sic-call-30


### 2025-02-14

**0xalizk** 04:35
Is there an implementation of UBT (binary tree) per [EIP7864](https://eips.ethereum.org/EIPS/eip-7864) in an EL client ?

**bridge-bot** 11:31
<asqyzeron> there are a few in progress but none ready that I'm aware of


### 2025-02-16

**jochembrouwer** 00:47
EthJS has an open PR for it: https://github.com/ethereumjs/ethereumjs-monorepo/pull/3857 🙂


### 2025-02-17

**zemse** 10:25
An article about UBT (binary tree) <https://dev.to/zemse/understanding-eip-7864s-unified-binary-tree-36m4>


### 2025-02-24

**jsign** 14:49
📞  Stateless Implementers Call in ~10 mins 
Agenda: https://github.com/ethereum/pm/issues/1322
Meet: https://meet.google.com/odf-tghm-ttu


### 2025-02-25

**jsign** 14:56
📄 Summary of SIC #31 call: https://stateless.fyi/development/sic-calls/history.html#call-31-febuary-24-2025


### 2025-03-07

**jsign** 12:53
📣  Notice: Monday's SIC call will be skipped. The next SIC call will happen March 24.


### 2025-03-24

**jsign** 14:49
📞  Stateless Implementers Call in ~10 mins 
Agenda: https://github.com/ethereum/pm/issues/1369
Meet: https://meet.google.com/odf-tghm-ttu


### 2025-03-25

**_shemnon** 15:39
Does anyone in stateless have a from-genesis witness/stateless dataset?  It can be an outdated form.  It would be useful to have when we have questions like "what is the maximum amount of memory any executed transaction has consumed"

**jsign** 15:46
not that i'm aware. i agree that would be quite useful -- but i think ultimately what would even more useful is having some historical debug_trace(Tx|Block)  (with stack, mem, etc). that's a massive dataset, but with partitioned parquet files would be very useful.
I actually want something similar for some stateless analysis i'm baking.

**jsign** 20:10
📄 Summary of SIC #32 call: https://stateless.fyi/development/sic-calls/history.html#call-32-march-24-2025


### 2025-04-07

**jsign** 14:43
📞  Stateless Implementers Call in ~15 mins 
Agenda: https://github.com/ethereum/pm/issues/1418
Meet: https://meet.google.com/odf-tghm-ttu


### 2025-04-21

**jsign** 14:45
📞  Stateless Implementers Call in ~15 mins 
Agenda: https://github.com/ethereum/pm/issues/1452
Meet: https://meet.google.com/odf-tghm-ttu


### 2025-05-19

**jochembrouwer** 14:55
Hey all, my google calendar note has: "See #verkle-trie-migration in the R&D Discord" in it, could this be changed? 🙂 

Will listen in in 5 mins. I just saw <@353136597522448385> PR https://github.com/ethereum/EIPs/pull/9780, did not review it yet would otherwise have done before this call

**gballet** 14:57
<@1010280066028142662> you are the one with the access rights ☝️

**rudolf6** 14:59
Actually <@774033563732541451> is the owner now 🫡

**jochembrouwer** 15:00
Can I share the google meet here?

**jsign** 15:00
Starting now https://meet.google.com/odf-tghm-ttu

**jsign** 15:00
I'll change it. Thx!


### 2025-06-02

**jsign** 14:39
📞  Stateless Implementers Call in ~20 mins 
Agenda: https://github.com/ethereum/pm/issues/1555
Meet: https://meet.google.com/odf-tghm-ttu


### 2025-06-16

**cperezz.eth** 08:25
Hey everyone.

Today's SIC call is cancelled. The calendar appointment will be soon too such that no one get's caught by surprise!

Thanks 🙂


### 2025-06-24

**jsign** 14:05
📣  psa: given that next call (SIC #38) overlaps with EthCC, we decided to move the call to July 14.

**maciejkalka_91260** 19:04
Hello everyone, is that a good channel to post about Verkle Trees? Came here from verkle.info webpage and was looking for `#verkle-trie-migration channel`


### 2025-06-25

**jsign** 11:34
hey! yep this should be the right place to chat about any state tree change efforts. you might also want to check out https://stateless.fyi/

**maciejkalka_91260** 11:42
great, thank you! for some context: i'm leading research at vlayer labs, but also I'm coordinating educational yt channel zkMarek (https://www.youtube.com/@zkmarek). we are about to release a long episode about verkle trees, very comprehensive and as always with great 3b1b style animations (we're using manim library). 

as the topic is broad and fairly complex I would love to hear some feedback from people invested in state tree change efforts. can I DM you a beta version of the video later today and request for comments before we go live with it? 

I'd prefer not to share it on public channel though, so please leave a reaction to this message if you're okay with me sending you a link later today


### 2025-07-11

**gballet** 13:33
<@436244295544995840>


### 2025-07-14

**gabrocheleau** 14:43
Statless Implementers Call in (#38) ~20mins:
Agenda: https://github.com/ethereum/pm/issues/1566
Meet: https://meet.google.com/odf-tghm-ttu


### 2025-07-15

**gballet** 15:22
https://x.com/StatelessEth/status/1945075605365555542


### 2025-07-28

**gabrocheleau** 14:14
Since the current Stateless Implementers Call collides with the EF Protocol Glamsterdam discussion and the key updates have been done async, we would call the stateless implementers's call off today. If there are objections (i.e. if you want a meeting), please shout, otherwise we'll cancel it.


### 2025-08-11

**gabrocheleau** 14:22
Stateless implementers (#40) in ~40mins:
Agenda: https://github.com/ethereum/pm/issues/1672
Meet: : https://meet.google.com/jxs-fypr-tsz


### 2025-08-25

**ngweihan_eth** 14:37
📹 Stateless Implementers Call (#41) happening in ~25mins:
Agenda: https://github.com/ethereum/pm/issues/1684
Meet: https://meet.google.com/jxs-fypr-tsz


### 2025-09-08

**gabrocheleau** 13:45
Due to some some unavailabilities (sickness, etc.) and WIP in the teams, we are postponing SIC (#42) to September 22nd.


### 2025-10-06

**gabrocheleau** 14:02
Stateless implementers call (#43) in ~1hr:
Agenda: https://github.com/ethereum/pm/issues/1747
Meet: https://meet.google.com/jxs-fypr-tsz


### 2025-10-20

**gabrocheleau** 14:00
Stateless Implemeter's Call (#44) in 1hr:
Agenda: https://github.com/ethereum/pm/issues/1770
Meet: https://meet.google.com/jxs-fypr-tsz


### 2025-11-17

**ngweihan_eth** 06:39
FYI today's Stateless Implementers Call is cancelled due to Devconnect. Enjoy the events!


### 2025-12-01

**gabrocheleau** 14:02
Stateless implementer's call (#45) in 1hr:
Agenda: https://github.com/ethereum/pm/issues/1823
Meet: https://meet.google.com/jxs-fypr-tsz


### 2025-12-15

**ngweihan_eth** 06:23
https://github.com/ethereum/pm/issues/1833
FYI today's SIC call was cancelled due to unavailability + no imminent discussion topics.


### 2025-12-21

**ktl_xv** 16:45
Hello, I've seen recently that State Expiry work is picking up again and I would like to help.

I had been contributing to Glados (Portal Network Monitoring) for about six months until the Portal project ended earlier this year.

I care deeply about having a censorship resistant path for expired state resurrection and would like to continue contributing.

I'll join the next SIC, but if there is something I can help out with meanwhile, please let me know


### 2025-12-29

**gabrocheleau** 14:03
No SIC meeting today b/c of Christmas break, next call on January 12th.


### 2026-01-12

**gabrocheleau** 14:35
SIC meeting in 25mins:
Link: https://meet.google.com/jxs-fypr-tsz
Agenda: https://github.com/ethereum/pm/issues/1853


### 2026-01-14

**milos88** 14:34
Since we are currently focussed on scalling and repricing things (as part of Glamsterdam), is it considered risky/problematic to migrate fixed amount of items during transition from MPT to binary trie (my understanding is that this is the current plan)?

Can we do it dynamically, something like this:
`itemsToMigrate = (gasLimit - gasUser)/GAS_PER_MIGRATION_ITEM`

I think this would work well with the proposal from Monday's call to use system contract to keep track of trie migration progress.
On the other hand, it might not work so nicely with some strategies that were considered for distribution of preimages (since we don't know upfront how many items will be migrated per block).


### 2026-01-26

**ngweihan_eth** 14:12
FYI this week's SIC meeting was rescheduled to tomorrow 🤝


### 2026-01-27

**ngweihan_eth** 14:53
SIC meeting in 7 mins:
Link: https://meet.google.com/jxs-fypr-tsz
Agenda: https://github.com/ethereum/pm/issues/1873


### 2026-02-07

**taulepton_** 09:37
Hey all, I'm currently working on EIP-8025 (optional proofs), but I'm keen to dive deeper into the stateless work being done here. For context, I previously implemented a binary trie in Scroll's reth fork (since deprecated as we migrated to native Ethereum MPT). Would appreciate pointers to current specs, research docs, and any client implementations to look at. Thanks!

reference: https://github.com/scroll-tech/reth/tree/scroll/crates/scroll/trie

**jsign** 21:16
EIP: https://eips.ethereum.org/EIPS/eip-7864
EthMagician post with some extra clarifs/nuances: https://ethereum-magicians.org/t/eip-7864-ethereum-state-using-a-unified-binary-tree/22611
Python spec: https://github.com/jsign/binary-tree-spec. i wrote this right after writing the eip, but i'd recommend pinging  <@353136597522448385>  (+stateless team) to know about latest updates.

**jsign** 21:33
I think Guillaume is moving the spec to eels in this pr https://github.com/ethereum/execution-specs/pull/2043/changes so prob better to take that as a ref.


### 2026-02-09

**gabrocheleau** 14:06
SIC meeting in ~1hr:
Video call link: https://meet.google.com/jxs-fypr-tsz
Agenda: https://github.com/ethereum/pm/issues/1915


### 2026-02-23

**ngweihan_eth** 01:43
Hi all, today’s SIC call is postponed to two weeks from now

**bridge-bot** 01:54
<asqyzeron> Two weeks from now,  you mean


### 2026-03-09

**gabrocheleau** 14:00
SIC meeting in ~1hr:
Video call link: meet.google.com/jxs-fypr-tsz
Agenda: https://github.com/ethereum/pm/issues/1919


### 2026-03-18

**lu_pinto** 10:37
<@353136597522448385> friendly reminder - please share the list of EIPs to be discussed in advance of the stateless event in ethcc


### 2026-03-19

**gballet** 21:19
wrote you on matrix but putting it here just in case https://notes.ethereum.org/VUFLsnE3T_mA5ry56pURpw


### 2026-03-23

**gballet** 11:11
Today's Stateless Implementers' Call is cancelled due to many people being sick or on holiday. The next SIC will take place at on April 6.


### 2026-05-04

**gabrocheleau** 12:57
SIC call in a few mins:
Call: https://meet.google.com/jke-svfv-zta
Agenda: https://github.com/ethereum/pm/issues/2030


### 2026-05-15

**matkt0** 07:30
<@703742742135570499> 

this is the binary branch https://github.com/matkt/besu/tree/stateless/binary-trie we tested simple transfert with geth and we ave consensus 

you should start besu with `--data-storage-format=BINTRIE` it will be by default with a stem flat db mode (read directly the leaf of the trie), there is another flat db mode `--Xbintrie-flat-db-mode=FULL` (duplicate account and slot in another column) more similar to what we have today with bonsai but the target is more the stem flat db mode

I didn't checked the compatibility with BAL,  I need to merge main before

The genesis should have 'binTrieTime'


### 2026-05-18

**cperezz.eth** 09:12
Thanks a lot! Will get right into this as soon as I have the rest of MPT DBs fully working with customized specs (my current work)


### 2026-06-08

**ngweihan_eth** 04:23
<@628018527470616606> here's the data on storage footprint reduction for EIP-8188:
https://ethresear.ch/t/hot-cold-storage-separation-in-practice/25119

TLDR is -21.6% total disk footprint reduction and -64.7% trie size reduction


### 2026-06-30

