# #block-access-lists

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-04-21

**timbeiko** 22:10
👋


### 2025-04-22

**nero_eth** 10:00
This is the EIP for Block Access Lists (BAL): https://github.com/ethereum/EIPs/pull/9580/files (EIP-7928)

 I've been summarizing the design space here:
https://hackmd.io/3_Xv39sFSTmrV6POktj0HQ

The main 3 variants that are considered:
* BALs with `(address, storage key)`
* BALs with `(address, storage key, post-tx values)` (+ state diff)
* BALs with `(address, storage key, pre-tx-values, post-tx values)`  (+ state diff)

> Ethresearch post on transaction dependencies: https://ethresear.ch/t/execution-dependencies/22150


### 2025-04-24

**jochembrouwer** 00:21
Amazing work 😄


### 2025-05-12

**jochembrouwer** 18:53
Have we considered using EIPs which alter logs (https://eips.ethereum.org/EIPS/eip-7708 ETH transfers emit a log) or (https://eips.ethereum.org/EIPS/eip-6466 SSZ receipt -> Migration of RLP receipts to SSZ)  to be used in combation with BALs? It seems like some of the LOGged data (either in receipts or in the logs themselves for ETH transfers) is relevant data for the BAL also. So it seems that such data could be read from the receipts/logs (and thus does not have to be "duplicated" in the BAL)

Also the system logs EIP https://eips.ethereum.org/EIPS/eip-7799 has the idea to pay priority fees to coinbase after all txs have executed. This would remove the priority fee transfers from the BAL 🤔


### 2025-05-21

**nero_eth** 06:36
I've been collecting feedback, and while many are bullish on BALs, their size and networking impact is a recurring concern.

Following <@520034910149410861> 's suggestion, we could drop storage locations for reads and instead include only post-tx state diffs for writes. This would still enable parallel execution, but each core would need to fetch data just-in-time (or use the post-tx value from a prior tx if applicable).

This change could significantly reduce the avg BAL size.

**Question for EL client teams:**
How much value does batch IO bring you? Would it justify increasing BAL size from ~10 KiB to ~40 KiB (pending empirical analysis) for better parallel IO?
<@508125616940515329> <@905058765022310460> <@764128349488152606> <@774033563732541451> <@687974325072035882> <@519796549279023105> <@194432762315407360> <@316280621783580673>

**ben_a_adams** 06:40
For us main serial time is in SLOAD and load part of SSTORE (for pricing); which you currently can't discover without running tx. Also cannot parallelize inside a tx

**jochembrouwer** 06:40
EthJS is currently a single-core client so I can't really suggest on this.

The nice "bonus" the reads give if they are added in the BAL is that a dependency graph can be made. However if we indeed post the written values in the BAL, if we read a storage slot we should thus check if any prior tx has written to that storage (and then use that value) or read it from disk. I think that the network load could be problematic though so smaller BALs would currently have my preference (gut feeling)

**ben_a_adams** 06:41
Yeah can't build a tx dependency graph without the reads; so then can't parallelize the txs reliably either

**jochembrouwer** 06:44
Why? Load the previous storage writes in the memory cache of the tx which you run. If it's not in cache, read from disk

**ben_a_adams** 06:44
What order can you run txs in?

**jochembrouwer** 06:45
Doesn't matter. You can read the writes of previous txs from the BAL

**nero_eth** 06:45
Right yeah, you'd see if an ealier transaction has a storage slot in the BAL (write) and if a later tx reads from the same slot, you'd know that you need to take that post-tx value from the bal instead of the one on disk.
Regarding the depandency graph, that's right yeah, but is there something you'd gain from that? Instead of being able to load in parallel, you'd load just-in-time. Execution parallelization stays the same and is "embarrassingly parallel".

**jochembrouwer** 06:45
So the order is arbitrary you could even start at the final tx of the block

**ben_a_adams** 06:47
Just in-time loads are very slow; which is why everyone is adding a prewarm where they run all txs in parallel to build a cache and seeing good results

However that has bad worst cases

**jochembrouwer** 06:48
Ok, but with the BAL without reads you can thus run all txs in parallel. If it's not in cache then read it from disk (although this is cold). Would this not be beneficial? Since the txs now do not have to be ran serially (they can all run parallel)

**ben_a_adams** 06:48
If know what they all are in advance, can just massively load them, and then actual execution will hide latencies

**ben_a_adams** 06:50
It would still be helpful; but tx would experience full latency on every SLOAD/SSTORE where not in cache

**jochembrouwer** 06:51
Yup true. It would maybe be nice to have some concrete numbers here (if they are not somewhere yet):

The average/worst case size of BALs with reads (and BALs without reads, so only writes)
The average/worst execution size of these blocks (utilizing the parallelization)

**ben_a_adams** 06:52
Also if had full data set could do wild things like load it all to RAM move to GPU and use homestaker's CPU integrated GPU run all txs in parallel on GPU to get one up on enterprise CPUs 😉

(Can't just in time load data for GPU; need all upfront, also can't run serially on GPU as is slower than CPU for single thread)

**nero_eth** 06:53
yeah this is on my plate. Will provide those numbers asap

**jochembrouwer** 06:57
Hmm ok those are some hardware limitations I would not directly think about, this is good to know 🙂

**ben_a_adams** 06:58
WebGPU for EthJS? 🤔

**ben_a_adams** 07:01
Moving memory to GPU has a high overhead; so you really want to do it in complete chunks rather than lots of small bits, and synchronizing between CPU and GPU to service requests (now load this) will destroy any benefits

**ben_a_adams** 07:01
Is just a speculative possibility though 🙂

**ahamlat** 07:17
That should work even better for besu. Currently, we do optimistic parallel execution, where the transactions are executed in parallel alongside the main thread executing in sequential. It is a race between parallel and sequential execution. So having state diffs on writes will be sufficient to bring parallel execution to 100%.

**jochembrouwer** 07:19
I'm a complete noob regarding GPUs, AFAIK those are mostly useful for mountains of linear equations and matrix calculations. Can EVM run on GPU?

**ben_a_adams** 07:22
Yeah are a bunch of GPU EVMs on github; mostly used for smart contract fuzzing as you need all the state already on the GPU https://x.com/shoucccc/status/1783545402337423586

**nero_eth** 07:28
right but this is also part of the current design which has storage locations, post-tx values and the minimal state diff (post-tx values + minimal state diff = full state diff).
It's more about, would it hurt efficiency if we'd remove the storage location. Then, you''d not know which slots will be read but you'd still have all info needed for perfect parallelization.

**jochembrouwer** 07:35
Right, I think the EIP currently achieves two things: (1) parallel fetching of the data needed (the reads) and (2) setting up the data "cache" (state diffs) for parallel execution (also mentioned in the abstract). 

So I think the point made before is if we remove the locations, we cannot parallel fetch the reads and we have to read this from the cold DB, which will impact execution. Now the question is if we still optimize this (by parallel running all txs) what the "decrease" in performance is when compared to including the storage locations (both worst case and average)

**nero_eth** 07:37
Did some initial empirical analysis on removing storage locs and looks like...

*** Current BAL design (storage locations + post-tx state diff): 
43 KiB
* Only the post-tx state diff:
27 KiB.
So, we'd almost halve the avg size of the object.**

**nero_eth** 07:39
Exactly. Right now the flow is like:

parallel IO --> distribute tx over cores -> execute and get values from cache

If we remove the storage locs it'd look like:
distribute tx over cores -> execute and get values from disk

**ahamlat** 07:39
Having the list of storage keys should help by prewarming all the keys in parallel and not do it on runtime. I guess we need to find the right balance here, between the extra block size and the execution speedup by batch parallel IO. Without testing both cases, it would be hard to asses which approach is best in terms of balance :  size overhead vs execution speedup

**matkt0** 07:46
We’re already executing transactions in parallel on Besu and directly applying the execution results in the block. So it’s not just prewarming , we already have a large part of the logic for BAL. I think on the Besu side, we can create a POC to verify the performance differences between the two solutions. However, Besu will need the BALs so a node capable of generating them during the block building on mainnet.

**nero_eth** 07:50
A POC would be great. Essentially, the question is, "does batch IO" give us enough to justify an additional 20 KiB in the block. If so, we can keep the EIP as-is. If not clear, then I'd split it up in two and we can discuss them separately.

**matkt0** 07:52
I still see BAL as something indirectly related to stateless. What I mean is that BAL will need to be adapted in the future to work with stateless. And for stateless, reads are required — so I would say, why try to avoid including them now only to add them later?

**matkt0** 07:54
I think it's important to also keep stateless in mind in order to avoid doing the work twice and to ensure that BAL can be easily adapted in the future to work with stateless.

**fradamt** 07:56
One possible way of doing statelessness is “just” to have proofs. For that, we wouldn’t need reads, and we would only need state diffs in order to allow nodes to be stateful or partially stateful while still consuming proofs rather than doing execution.

**matkt0** 07:58
I think a stateless node must be part of the block validation process meaning it should take the prestate and execute the EVM to ensure everything is correct.

**fradamt** 07:58
Verifying proofs fulfills the “ensure everything is correct” bit

**nero_eth** 07:59
100% agree on paving the way for statelessnes. Right now, it's just the size of BALs that seemed like a serious constrain for some people and I tend to agree that 10 KiB (on avg) is a lot if bandwidth is the most limiting constrain in the network right now. There's no other reason to take storage locs out expect bandwidth.

**fradamt** 07:59
I am not saying this is necessarily what’s going to happen, but pretty clearly at this point there is at least a chance that we end jumping straight to zkEVM, so it’s not guaranteed that we’d eventually need reads anyway

**fradamt** 08:01
<@792404665068158998> did you by any chance also see how big a block level diff is on average? Curious how big the difference is with tx level ones

**fradamt** 08:02
(And yes, agreed that bandwidth is the one thing we’re weighing against all of these other benefits)

**nero_eth** 08:02
Also, adding reads (shipping the split-out EIP) could still be done later on. For an initial version, removing storage locs would just make the object smaller and if this is worth more than batch IO, we should go for it.

**nero_eth** 08:08
Not yet but I'll check. Notably, this would remove the parallel execution feature, so, not sure if it's worth to consider.

**fradamt** 08:11
By itself probably not, but there’s the option of splitting the block into explicit threads. The tx level diffs is one extreme and the block level diffs is another extreme of the spectrum

**nero_eth** 08:13
Right, but to me it feels like everything in between is just more complex (to standardize, reason about and use). Post-tx value are super flexible, no matter how many cores you have. If you have as many cores as there are transactions, your exec time becomes the time of the heaviest tx.

**nero_eth** 08:17
23 KiB on avg, instad of 27 KiB. This is the SSZ object I used for that:

```python
class SlotValue_postBlock(Serializable):
    fields = [
        ('slot', StorageKey),
        ('value', StorageValue),
    ]

class AccountStorage_postBlock(Serializable):
    fields = [
        ('address', Address),
        ('slots', SSZList(SlotValue_postBlock, MAX_STORAGE_KEYS)),
    ]

PostBlockStorage = SSZList(AccountStorage_postBlock, MAX_ACCOUNTS)
```

**nero_eth** 08:18
This makes sense because most transaction aren't dependent on another one in the same block (see https://dependency.pics/). Also, since the tx are pointed to by their index and not using their hash, the overhead from that is rather low.

**fradamt** 08:26
Nice ok, then that there seems to be very little reason to consider anything in between. It’s neither better on average nor worst case, just in the exceptional “the whole block is swaps to the same pool” case or something like that

**jochembrouwer** 08:50
I think we need to take this also into account assuming it ships with Fusaka https://eips.ethereum.org/EIPS/eip-7934 (assuming BALs are part of block, but that is the case, right? Since BAL is part of consensus, it has to be verified in order to validate a block)

Also note that the size of the BAL linearly scales with the gas limit of the block

**jochembrouwer** 08:53
This does not include balance/nonce/code

**jochembrouwer** 08:54
I'm also worried about the post-state code if we dump that, if we start including codes in the post-state then that could thus lead to entries of 24kb 🤔

**nero_eth** 09:01
right but balance and nonce diffs are on avg super small because, for nonces, we only need them for CREATE and CREATE2 and for balances, the worst case is sending 1 wei to as many non-empty accounts as possible, which costs 9300 gas, giving you a worst case size of 12 KiB (note, then the other parts of the BAL would be almost entirely empty).

**nero_eth** 09:01
> Also note that the size of the BAL linearly scales with the gas limit of the block

**nero_eth** 09:02
Not necessarily. if gas limit increases and more users start using the same contracts, it scales slower than the gas limit

**jochembrouwer** 09:03
Yes ok you are right in practice it will be sublinear. How come if more users start using the same contract it scales down the growth though? I guess you can then pack things together under the same address. But if it is a token contract then likely the storage slots are still well distributed (unless senders start sending each other token)

**jochembrouwer** 09:04
You are right about the balance and nonce btw, I recall we had this discussion before 😅

**nero_eth** 09:04
for token contracts with balances, true. But often times calls just check the balance of different pools (weth, usdc, usdt)

**nero_eth** 09:17
Regarding contracts:
Deploying a max size contract costs 4,968,200 (21k + 32k + 4,915,200), thus you can deploy 7.25 contracts of that max size. This results in 7 * 24 = 168 kib in the worst-case, which is fine because it's below the worst-case from reads/writes

**jochembrouwer** 09:27
It's actually less because you need to pay for the memory expansion in the CREATE frame of the contract to be created. But the 4915200 so approx 5M is a good upper bound for the amount of these contracts which can be created

**jochembrouwer** 09:28
Where are the worst cases from read/writes again? Can't find them in the EIP only a small section in the "block size considerations"

**nero_eth** 09:30
Right now, in the current EIP (storage loc + post-tx state diff), we're at 0.91 MiB in the worst case. As long as we stay below the calldata max (as BAL and much calldata are exclusive), we're fine (assuming we're fine with the calldata max)

**fradamt** 09:33
That's assuming this EIP https://eips.ethereum.org/EIPS/eip-7778 or some other way of avoiding a block filled with storage slots set back to 0 (e.g. remove the refund altogether)

**nero_eth** 09:33
Right yeah 👍

**nero_eth** 09:34
Imo, this eip is overdue

**gballet** 09:35
Even if there is a chance for a straight jump to zkvms (and castles in the sky), this is missing a point: witnesses would be used by more than just the attesters: The bandwidth costs are a hefty price to pay when we know that just bulk-loading everything at the start of the block execution is already providing a boost that is good enough (not worst case, but that's fine).

The advantages of in-block witnesses is that you can find the data, which is otherwise really hard to figure out. If some location is read, this is a signal to wallets/dapps that they need to pay attention and update their internal dbs.

**gballet** 09:39
The other issue I have with only the writes, is (as everyone can guess) that this is a departure from the way verkle/stateless proofs work, which means we would need to make yet another modification to the format, maintain more code, etc... I think we can adapt the verkle/stateless code to work with BALs, but if we have to handle yet another historical format, then it would be yet another proof that BALs are instant technical debt. I only speak for myself, but my understanding is that the geth team's opinion is that BALs are great as long as they prepare statelessness. I am not convinced that removing reads would be an efficient way of achieving that.

**fradamt** 09:47
> If some location is read, this is a signal to wallets/dapps that they need to pay attention and update their internal dbs.

Wouldn't this be the case for writes, not reads?

**fradamt** 09:51
About the format, going from writes to reads + writes should be a matter of adding more entries to the list, not changing the format

**fradamt** 09:53
Fwiw, I don't have a strong opinion on writes vs reads + writes, but the bandwidth cost is a very real tradeoff of any of these features and we should at least consider it all carefully.

**nero_eth** 09:53
This is correct yeah, The SSZ structure of the BAL would stay the same, no matter if we have reads + writes or only writes.

**fradamt** 09:55
> The bandwidth costs are a hefty price to pay when we know that just bulk-loading everything at the start of the block execution is already providing a boost that is good enough (not worst case, but that's fine).

Is it fine? I find it hard to imagine anyone saying "optimistic solutions give us a 3x boost in the normal case, so let's increase the gas limit 3x" or anything along these lines

**nero_eth** 10:16
Wouldn't the witnesses be in the MBs , ike 4MB for MPTs and ~400 KiB for verkle on avg? This is 10x the avg BAL size. 

To add to <@520034910149410861> , it's also not only parallelization in worst cases. You also get pre state -> post state transition without requiring execution (something that might be needed for FOCIL), as well as parallel state root computation.

**ben_a_adams** 10:35
What's `SlotValue_postBlock` size in this? Is it 32 bytes or smaller?

**ben_a_adams** 10:37
as an example would `Rlp(SlotValue_postTx - SlotValue_preTx)` be a smaller size? (maybe issue with sign, 1 bit more)

**nero_eth** 10:54
it's 32 bytes yeah

**funnygiulio** 10:54
regarding bandwidth of BAL.

SSTORE costs 21k gas and SLOAD 2.1k gas for each new entry.

so in the case of BAL, the worst case additional bandwidth for a GasLimit of say 300Mn is 9.4 MB for reads + writes and 900Kb for only writes

**ben_a_adams** 10:54
So smaller if just delta;minus leading zeros

**funnygiulio** 10:54
if we assume each touch is 64 bytes (key+value)

**funnygiulio** 10:55
900kb distributed in 2-3s of slot time is pretty neglible imo. the read+write case is more ominous tho

**nero_eth** 10:56
depends, if you put a few bytes into the 32 bytes StorageValues, it can be very well compressed using snappy. In the current design we might need ssz because it's more efficient for lists (correct me if I'm wrong) and there are many for mapping to tx indices.

**funnygiulio** 10:57
worst case is still full 32 bytes with/without diff

**nero_eth** 10:58
for reads it's 32+20 bytes max and for writes you'd add another 32 bytes.
how did you get to 9.4 MiB?

**funnygiulio** 10:58
ha sorry i was doing 32+32. but anyway, you are in that high range still. i think write-only case, it is neglible. write+reads less so

**nero_eth** 10:58
this is interesting, maybe there is some efficiency gains for avg cases here.

**ben_a_adams** 11:00
Full LP balance vs change in LP balance; might be significant difference (and snappy compress better if don't remove the zeros)

**ben_a_adams** 11:01
For reads if you want a different 20 byte address will either need to include call cost or tx cost? Otherwise same address

**funnygiulio** 11:02
oh i was accounting for key+val+addr

**funnygiulio** 11:02
if we keep out val then the math is different ofc

**ben_a_adams** 11:02
addr(key0,key1,key2,..) ?

**funnygiulio** 11:03
when you write, you write at an addr a (key, value) pair

**ben_a_adams** 11:03
when in contract all addresses are same; only keys are different

**funnygiulio** 11:04
yes that's right, but not keys and values

**funnygiulio** 11:04
if you keep out values, that is also "fine" (still some benefit) i guess but it makes everything more limited

**funnygiulio** 11:05
key and value is 64 bytes (32 byte key mapping to 32byte value)

**funnygiulio** 11:10
if you redo the math it is not 9.4 mb but half that

**funnygiulio** 11:10
which still packs a punch

**funnygiulio** 11:11
300mn/2.1k * 32 = 4.5MB

**funnygiulio** 11:12
i do 10x gas limit just to see what the effect is in exaggerated condition

**funnygiulio** 11:13
also snappy won't help you either because you can just read hashed keys

**funnygiulio** 11:14
actually the avg case is the worst case because a solidity map is a keccak
you cannot literally compress reads in the current evm layout

**jochembrouwer** 12:14
I just realized something unrelated to the discussion above. The keys which we are distributing in the BAL are the preimages right? Not the actual hashed keys how they end up in the DB. That would be helpful for the tree transition also (can just query past blocks to get preimages in the protocol)

**nero_eth** 12:15
for 300m gas I get 142,847 cold ready, 285,694 addresses and storage slots:
`(gas_limit-21_000)/2_100 * 54 = 7.08 MiB`.
This is still way below what you could get with calldata (`7.15 MIB` without even trying hard to maximize, just using non-zero bytes)

**nero_eth** 12:15
The value in the BAL would be the actual keys, not the hashed keys

**matkt0** 12:17
For me it is pre image, I also hope it will be like that. 100% needed for the transition

**funnygiulio** 12:19
But the keys are hashed even in plain format

**funnygiulio** 12:19
Like a token balance's key is an hash

**nero_eth** 12:19
right but you can just hash them after getting them

**funnygiulio** 12:20
Yeah this is how solidity work

**funnygiulio** 12:20
it is not really related to clients

**funnygiulio** 12:20
A mapping is solidity is a keccak of the key mapped to the value

**matkt0** 12:20
having also the preimage can help to reduce the size if the slot key is only 0x01 we don't have to share 32 bytes

**funnygiulio** 12:21
i am saying most contract will SSTORE hashes

**funnygiulio** 12:21
The plain key is an hash

**funnygiulio** 12:27
[attachment: Screenshot_20250521_142700_ChatGPT.jpg]

**matkt0** 12:30
yes but this hash it's still the preimage regarding EL client. When you have a SLOAD of this hashed key, you need to do another keccak to have the path in the trie.

**funnygiulio** 12:31
Yes, all I am saying is that BAL's avg case is the worst case because no matter how you put it, you deal with hashes

**funnygiulio** 12:32
Compression wont work on BAL

**matkt0** 12:33
ah but we still have the size of the address

**funnygiulio** 12:33
what?

**funnygiulio** 12:33
99% of the size is key and values tho

**matkt0** 12:33
if we share the address it will be 20 bytes instead of 32.

**funnygiulio** 12:34
uhm, if you store only writes you need to store the address once and then many keys and values

**matkt0** 12:34
I wouldn't say 99%, that seems too much ^^, but I would say that everything we win is always positive.

**funnygiulio** 12:35
Well it really does not matter how much it is because addresses are also random

**funnygiulio** 12:35
still cannot compress them

**funnygiulio** 12:36
and to be precise, I am talking about compression here since it was brought up

**fradamt** 12:37
This is also compression. In the worst case each access has a different address and you are stuck with 20 + 32 + 32 for writes

**fradamt** 12:38
About the worst case sizes, also worth noting how this interacts with the block size limit. Like we were discussing yesterday with <@415548822983278593>,  it should be fine as long as we have a tx gas limit that's small enough that a single tx cannot overshoot the block size limit by itself, or even better small enough that a single tx can only consume a fraction of the block size limit. E.g. with a block size limit of 10 MBs, a gas limit of 500 Mgas but no tx gas limit, we could have a single tx that forces a > 10 MBs access list and can never be included though its appears to be valid before executing it. On the other hand, with a 10 Mgas tx gas limit each tx could at most contribute ~250 KBs to the access list

**funnygiulio** 12:40
ok so sure, you could say that by repeating stuff 10 times, you can argue you are compressing because you are not storing addresses in the worst possible ways. However, under BAL's proposed model, snappy wont save you that is all (plain vs mpt makes no difference)

**nero_eth** 12:43
I'm not sure if I get your point why snappy wouldn't help if we put the actual storage slots in there (e.g. 0x1) instead of its hash?

**nero_eth** 12:43
I know how keys are stored at the db, but this doesn't force BALs to also hash storage keys.

**ben_a_adams** 12:45
for some data structures e.g. `map()`and `array` solidity keccaks the key/index to get a slot; so the slotId is a random value

**funnygiulio** 12:45
Most of the stprage is a random value

**funnygiulio** 12:46
right now I am hiking but once I have my PC I can zstd compress plain storage history files and show you that the ratio is 0.97

**funnygiulio** 12:47
actually wait I have ssh on my phone. Gimme a sec

**funnygiulio** 12:52
fullmain/snapshots/history/v1.0-storage.1828-1830.v : 91.65%   ( fullmain/snapshots/history/v1.0-storage.1828-1830.v.zst)

**funnygiulio** 12:52
There you go 0.91 of compression ratio

**funnygiulio** 12:52
You shave off 9% with zstd (probably values)

**gballet** 12:55
sort of but not entirely, e.g. if you want to use this for sync (a big plus for this kind of approaches): to follow the chain, you need the reads as well. Dapps have similar problems, they need to figure out what interacts with them. This is a real usability problem in eth, and one that would be elegantly fixed.

**gballet** 12:56
that still constitutes a format change in my book

**gballet** 12:57
that doesn't sound correct, unless you would reserve the space for it but keep it empty?

**funnygiulio** 12:57
I still think BAL is valid btw and probably it is fine as a tradeoff as a replacement for statelessness bur we need to be clear what that looks like and what can you not do with partial statelessness

**gballet** 12:59
yeah but that's the point: it's more data but it's data that is useful for many things, not just one.

**nero_eth** 13:08
If with reserving we mean making sure that the max entries in ssz lists are big enough for both worst-case reads and writes for a certain gas limit, then yes. Currently, in the EIP, they use the same structure but reads would just come with an empty SlotAccess list:
https://github.com/ethereum/EIPs/blob/master/EIPS%2Feip-7928.md

**gballet** 13:09
I'm not in the "let's blindly increase the gas limit" camp, so I can't answer that question directly. There are many considerations with increasing the gas limit, beyond just executing txs these in parallel. See the perfnet and bloatnet effort, that are ongoing.

However, I can point out that  the bandwidth usage for a feature that can be replaced by one that isn't as efficient in the worst case but still equivalent most of the time - without the bandwidth cost.

As for what happens when the block is pathologically unparallelizable, it has to be compared to what happens when the block is pathologically unparallelizable AND each tx writes to the same location, which blows up the witness size.

The point I'm making is that I would like to see some measurements in terms of trade-offs between performance, disk usage (if you're going to include the gas limit increate) and bandwidth. Until we get this, there's no way to make a good decision.

**matkt0** 13:09
Reads can also be useful for re-executing a block even if you no longer have the state of this block in the database. You validated the block, so you trust the BAL. And then, if you want to replay a block far in the past, it's possible.

**gballet** 13:13
you mean that in the transition you would also add the values for the iterator sweep? that's going to make for massive blocks don't you think? If there are 10k leaves, and assuming each value is address + slot + value, that's 10k * (20 + 32 + 32) ~ 820k for a block!

**funnygiulio** 13:16
i think gas limit is offtopic but an extra 900KB (write only case) is just not a lot assuming 10x gas limit

**funnygiulio** 13:16
idk, we can argue this but i think it is offtopic

**matkt0** 13:16
No I want to say, for example, we can generate preimage dataset before the transition fork, and what’s missing will be coming from the access list. That way, we can trigger the transition directly at the time of the fork.

**gballet** 13:30
Don't want to derail the conversion here, but would that not be equivalent to enabling preimage recording before the fork? The problem I see with passing a file before the tree is frozen, is that you will have a hard time figuring out if a file you've been given is correct or not. We can take this offline.

**jsign** 13:37
Sorry if this was considered before and I missed, but for the sake of bandwidth efficiency could be optimize BAL construction only for worst-case scenarios? (some arbitrary rule we can define)

If most clients are already doing optimistic parallel execution for loading storage, then in a theoretical block where all tx are parallelizable sounds like the complete BAL has a lot of wasted resources.
So maybe only put data in BALs to help in long chain of dependencies? 
The more parallelizable the block is, the smaller the BAL is. The less parallelizable, the BAL will be bigger.

This would make BAL less usable for these other non-block-validation use-cases etc and probably requires some extra complexity in BAL construction/validation rules (and maybe worst-case RAM size from expected optimistic exec). But maybe is worth it for the extra bandwidth efficiency?

**jsign** 13:42
I'm not sure long term storage of BAL is a good idea storage-wise?

**jsign** 13:43
Also, any external observer of BALs (these wallet/dapp mentioned cases) should be careful of taking BALs values for non-reversible-reality decision/actions. BALs don't provide proofs, so until the block is finalized you have to be quite careful about assuming whatever is there is correct. I guess the impact might depend on each dapp case.

**funnygiulio** 13:46
so after SSF you can just trust it?

**jsign** 13:47
It is still having an honest majority assumption but that's probably fine for many more apps. Better assumption is a cryptographic proof of course.

**funnygiulio** 13:49
do we think cryptographic proofs are even needed at that point? seems enough if you want an RPC node on localized state

**jsign** 13:50
Nono, my point about this was to say that BALs assisting dapps should might be a low-prio solution for dapps since the provided value could be debatable.

**funnygiulio** 13:51
ok yeah I was just wondering if cryptographic proofs are going to be overkill at that point because, yes, they are better but also true statelessness is probably not very necessary anymore (regarding the little additional benefits it would provide)

**jsign** 13:53
What I said is just another angle that I think was discussed on how BAL can assist syncing, no? You could optimistically use BALs for healing phase, but you still have to do a final state root check at the end for the same reasons.

**funnygiulio** 13:54
Ok i think we were talking about different things

**ben_a_adams** 14:29
If BALs are included in block hash and block isn't marked as invalid then the BALs are correct though? (reorgs aside)

**jsign** 14:40
If as a wallet/dapp I see a proposed block and react in reality assuming the BAL post-tx values are "correct", that is a risky take. Maybe you can wait for some attestations or similar, but my point is that you can't blindly react on BALs as dapps and you should understand which are the trust assumptions. Maybe not a big deal for avg cases, but just to know.

**ben_a_adams** 14:42
Similar to receipt in block though?

**ben_a_adams** 14:44
You'd want the block to be somewhat confirmed before reacting to it as "truth" (depending how happy you are to reverse it out)

**jsign** 14:46
Yep

**matkt0** 14:46
if the BAL is in the block hash it will be difficult to not keep it imo

**ben_a_adams** 14:47
and if its not in block hash then it will be difficult to trust it (would just be free floating data that could be modified by peers in hops)

**jsign** 14:50
It should be part of the block yes. My point was about this comment:
> And then, if you want to replay a block far in the past, it's possible
Long storage of  BALs state diffs will take more space than saving snapshots and having other more efficient state-diffs agregations maybe.

**matkt0** 14:54
Yes, in Besu we use trielogs internally, which are just the pre- and post-values for each write of the block.

After that, I think it’s up to the client to decide what to do once they have that data. With just the pre and post write values of block , it’s still smaller than having all the intermediate nodes of the state. with also the read  (and intermediate write for each transaction) I don't know

**fradamt** 15:12
> The more parallelizable the block is, the smaller the BAL is. The less parallelizable, the BAL will be bigger.

Imo there's good reasons to at the minimum want to have a block level diff even if it costs  some bandwidth. Any statelessness design, whether zkEVM or Verkle, should have it to be able to run a stateful node without execution, so I am not sure if there is any future where we don't eventually have it. Moreover it helps with sync. 

If we take a block level diff as the baseline, adding post-tx values already has the behavior that the *additional* data is smaller if the block is more parallelizable, e.g. if all txs write to different slots then the block level diff is exactly the same, if all txs write to the same slot the block level diff would have been much smaller. Of course the argument very much depends on agreeing that a block level diff is a baseline we want.

**nero_eth** 15:20
This is how I thought about it too:
We may want block state diff for zkEVMs and FOCIL.
Going from block state diffs to tx state diff slightly(!) increases their avg size by a few KiB, keeps the worst-case size the same but allows you to build a dependency graph, thus enables parallelization.
Adding storage values almost doubles the object's size for getting batch IO (maybe fine for current gas limit but potentially too big considering higher gas limits).
Even without storage locations, we get perfect parallelism and the syncing feature (if it's eventually needed and sync ia a bottleneck).

**nero_eth** 15:23
The stongest arguments for keeping storage locations I've heard so far is the it's closer to statelessness designs + batch IO.
The counter argument is size.

**ben_a_adams** 16:02
I assume if we can't do BLAs due to size, then that would imply would also be a problem with statelessness?

**s1na** 16:16
Reading the result here https://hackmd.io/X4Z4h-EQRPSiQF38rpN9aQ?view: the "near-zero IO" is mostly meant for light clients, right? as a full node I would have to double-check the BAL against my db?

**nero_eth** 16:53
The current BAL design  as in the EIP does not have pre-tx values. If we want them, the size of the object gets quite significantly bigger because then reads would come with 84 (+32 for post values) bytes instead of 52, but yeah, you'd need to validate them against your db (which can be done async though)


### 2025-05-22

**s1na** 12:49
Nit: the comment, variable name and the variable comment are at odds with one another, and none match the explanation below 😅  I am taking the explanation below as source of truth.

```
# Post-transaction nonce structures
class AccountNonce(Container):
    address: Address  # account address
    nonce_before: Nonce  # nonce value after block execution
```

**nero_eth** 13:10
Ah yeah, I wanted to fix that! Thanks for pointing that out!
It's the nonce_before that is correct

**nero_eth** 13:11
So the comments are wrong


### 2025-05-26

**nero_eth** 14:08
I put the BAL for Glamsterdam proposal up on ethmag:
https://ethereum-magicians.org/t/eip-7928-block-level-access-lists-the-case-for-glamsterdam/24343

**terencechain** 18:51
For BAL, how big are the fields? What do the fields look like? 
i'm asking because i'm curious whether this changes mev-boost work flow. 
would the access lists be passed as root for proposer to sign? or the full one


### 2025-05-28

**funnygiulio** 15:42
It will be part of the execution block afais

**funnygiulio** 15:43
so it is already signed with the block proposer signature

**terencechain** 15:44
yep, I figured it out. header will have these 3 fields:
```
    bal_root: Root  # Root hash of the block access list
    balance_diffs_root: Root  # Root hash of the balance diffs
    nonce_diffs_root: Root  # Root hash of the nonce diffs
```

**_shemnon** 16:50
If I'm reading this right, we may be able to skip the "heal" step in snap sync if we have all of the block access lists.  All of the changes from the heal step should be captured in the BAL "value after" fields.

* Download all leaves with he pivot as currently specified
* Download new blocks as the EL tells us
* When an epoch is finalized, from the BAL we can calculate the "net writes" of the epoch
  * We can aggregate epochs into larger write sets
* After inital trie leaf download we write all of the "net writes" to the trie
  * We don't compare the "before" as the leaves will have a variable times they were read
  * What we really get from the "sweep" is unwritten leaves
* we repeat these inserts until all finalized epochs are inserted
* re-play or "net write" the non-finalized blocks as appropriate
* sanity check the root, and perhaps "heal" if there were bugs in the client that missed data.


### 2025-05-30

**nero_eth** 15:27
I created some charts on mainnet blocks, everything around BAL size:
https://hackmd.io/@Nerolation/ByALtmDMee

Interestingly, it seems that getting rid of storage locations for size reasons might not actually bring the decreases in size I thought of. My guess is that the SSZ structure (which comes with an empty `SlotAccess.accesses` is very efficient for reads + many read accounts are also written to --> see hackmd for charts).
[attachment: hist_total_size_with_reads.png]


### 2025-06-07

**jwasinger** 07:38
We have to consider 7702 auths as code changes in block access lists.  As a result, it's pretty trivial to create blocks with gigantic access lists because 7702 auths only cost 12500 gas.

**jwasinger** 07:44
I guess we could only denote code changes with the code hash, and then only include bytecode if it stems from a contract creation.

**jochembrouwer** 08:10
Would this lead to worse blocks than without 7702? I thought about this but I think it is not worse. We also have to realize that the 7702 authorizations yield 23 bytes of code. A storage slot writes 32 bytes. For new slots, this costs 20k, for existing slots, this costs 2900 gas. So for 2900 gas we write 32 bytes (value only, serialization not taken into account) vs 12500 gas to write 23 bytes of code and to update the account nonce (fits in 8 bytes). So I don't think 7702 makes the worst case BALs worse.

We could however optimize this, since to write 7702 delegations we only have to check the nonce. So if we don't want a net output of all state changes (which I think we should do, we should aggressively prune the BAL and only keep items we really need) then code delegations from 7702 should not be added to the BAL at all, since they are implicit: we only have to check the nonce of the target account (and this nonce we read this either from the BAL or from disk)

**jochembrouwer** 08:32
These also gives theoretical upper bounds to the BAL size for, for instance, storage slots. If 2900 is indeed the lowest gas (I don't think this takes into account if it's warm/cold yet) to change a storage slot then `block.gasLimit // 2900` is thus the upper bound for the size of the storage slots. However we also have to be aware of "tricks" like gas smuggling which adds at most 1/5 to it. So if we want to make reasoning easier we should also ship https://eips.ethereum.org/EIPS/eip-3298 or https://eips.ethereum.org/EIPS/eip-7778 🙂

**jochembrouwer** 08:33
7778 is likely a good idea to do in general because the effective gas limit of a block is thus 20% higher than what it advertises

**jwasinger** 08:41
So I thought about it more and it's not necessary to include the code of the authority.  I was thinking that it would be necessary for parallelization.  but the authority code is either a) already deployed at the start of the block or b) deployed by a create transaction, in which case it's already in the access list.

**jochembrouwer** 08:43
Yes I agree 🙂 If we however want all changes of the block in the BAL, we should add it, but I think we should only put in the BAL wat is really necessary (and yes, really necessary for the parallelization)

**jochembrouwer** 08:43
So for 7702 only need to check nonce of target account (and this nonce map is there)

**jochembrouwer** 08:44
(for your point (b) it is thus not a create tx, but a 7702 tx with these delegations in the authority list)

**jwasinger** 08:44
for b, i meant the code the account being delegated to was deployed in the same block by another transaction

**jwasinger** 08:45
sorry, the phrasing was a bit unclear there

**jochembrouwer** 08:47
Oh right. You mean the code the delegated account now points to? Authority list / 7702 only writes the delegation code (23 bytes) and it does not care what the target is. We do not include code reads in the BAL because these can be fetched from disk (only if code is indeed deployed during that block). Which is limited by cost 200 gas/byte (to deploy code via create tx or via CREATE(2) opcode)

**jwasinger** 08:48
> You mean the code the delegated account now points to?

Yeah, this

**jochembrouwer** 08:52
Ah ok right yes re-reading your sentence you are correct, (a) read from disk (b) it got deployed this block (before current tx) and is thus in the BAL

**jochembrouwer** 08:55
Read it in wrong context first 😅

**draganrakita** 21:58
BAL should probably contain hash (root) over access list in header, so data is fixed. Couldn't find this in EIP.


### 2025-06-08

**jwasinger** 09:30
yeah, i feel like this was stated somewhere, at some point.  it should definitely be added to the spec.


### 2025-06-10

**nero_eth** 09:21
Added this to the EIP:
https://github.com/ethereum/EIPs/pull/9885


### 2025-06-17

**nero_eth** 08:12
Added a Test Cases section to the EIP:
https://github.com/ethereum/EIPs/compare/master...nerolation:EIPs:add-tests-7928

Furthermore <@968526635735326741> an me have been using this repo for analysis and testing:
https://github.com/nerolation/eth-bal-analysis

**jwasinger** 20:40
I've got BAL generation and persistence implemented in Geth.  Using my changes, Geth can be ran with a flag which will generate BALs when blocks are fully executed during import.  They are persisted in Geth's database and can be retrieved as json objects via an RPC call.

It's working properly with the testing I have performed so far, and I am now testing it on Sepolia.


### 2025-06-18

**jwasinger** 11:14
If you can generate some SSZ-encoded access lists from your test vectors, that would be helpful for cross-validating with the geth implementation

**jwasinger** 11:17
the geth impl seems to work reliably on sepolia, and the generated access lists look correct based on the ones I've manually examined.

**nero_eth** 11:18
great to hear and yeah, will create some BALs and add them

**nero_eth** 13:08
Put some BALs into the repo:
https://github.com/nerolation/eth-bal-analysis


### 2025-06-23

**nero_eth** 17:04
I will move the EIP over to use RLP over SSZ. This avoids complexity around having SSZ on the EL. The downside is that we cannot easily proof things against the state diffs we encode in BALs anymore. Better to wait until the whole EL transitions to SSZ.
I created this report about RLP vs. SSZ sizes and the tldr is that RLP reduced the size of the object by a few %, nothing really significant, both, for variants with and without reads:
https://github.com/nerolation/eth-bal-analysis/blob/main/reports/RLP_vs_SSZ_BAL_Comparison_Report.md

**nero_eth** 17:09
Also updated the raw bals in the repo, as well as modified the original bal builder to encode using RLP:
https://github.com/nerolation/eth-bal-analysis/tree/main

**sky.cactus** 17:22
I feel like being able to prove against BALs is pretty critical.

**sky.cactus** 17:23
I don't have anything specific in mind at the moment, but it feels like it probably is necessary for flat DB partial state clients.

**nero_eth** 17:34
Yeah I agree. Would you say it's worth doing this independently of the rest of the EL moving to SSZ, risking it may add complexity since it'd be the first SSZ object on the CL? 
I see why it'd be nice but I'm not sure about the additional complexity.
In terms of size, the differences are negligible.

**sky.cactus** 17:39
I have always argued that *something* needs to be the "first place in the EL that uses SSZ".  I think if we try to wait to migrate everything to SSZ at once it'll never happen.

**sky.cactus** 17:39
Even way back in EIP-2718 and EIP-2780, I originally argued that they should use SSZ.  I backed off after much resistance (like it sounds like you are here), but the same situation has occurred over and over again over the years.

**nero_eth** 17:44
Yeah, this would be a little dirty though. In the json for the engine api, we'd have the ssz serialized bal inside the rlp stream.
So far, people I've talked to prefered RLP for simplicity. <@199561711278227457> <@892053833121923094>

**marioevz** 17:55
Just to clarify, I think BAL in the engine api new payload should be plain json IMO, because this EL-CL comm is normally not bandwidth constrained, and the ssz switch should be for the entire payload if we decide to switch at some point, instead of just a specific field IMO.


### 2025-06-26

**mirgee** 07:56
Introducing SSZ into RLP stream is dirty, increases complexity and slows down implementation. But if there are important use-cases for proving against BALs, then IMO satisfying those should take precedence, and if there are not, then there is no debate. So, I think this question needs to be answered first.

Implementing RLP encoding should be relatively trivial for any client, so we could implement that first and then try moving to SSZ as a separate effort. Then we either finish on time or run into issues and either way, we will learn empirically whether the implementation is too complex or not.

**nero_eth** 09:34
My main concern with this approach is that clients may then not have the bandwidth to move over to ssz and we're again back at where we are today - practically not able to prove against the object. I've heard from multiple people that this would be a missed opportunity and the trade-off might be worth a bit more dirtiness.
Since the BAL is a state diff, one could have quite lightweight merkle proofs proving things like balance changes (for eth and tokens), execution in general, etc.
Curious what <@402853454126776320> thinks here.

In terms of size, the objects are very similar (25 KiB for state diff, 40 KiB for state diff + locations; snappy compressed), so it doesn't really matter. All clients have ssz libraries. If it end up adding significant complexity for devs, happy to remove it but we should take that decision soon.

**nero_eth** 09:54
I've updated the SSZ structure and think this is the most efficient structure for minimizing the snappy compressed object size. Find the updated EIP here:
https://github.com/nerolation/EIPs/blob/more-compact-structure/EIPS/eip-7928.md
Still waiting for it being reviewed before merging.

There [bal builder reference](https://github.com/nerolation/eth-bal-analysis) can still do both build BALs with only state diffs or do state diffs + state+storage locations. To decide, we'd need numbers on "how much would clients gain from having all storage+state locations available to do something like parallel IO of everything needed in the block?" The size difference is 27 kib vs 40 kib (incl state+storage locations)


### 2025-06-28

**nero_eth** 12:48
Put this BAL avg. size analysis into the assets folder of the EIP:
https://github.com/nerolation/EIPs/blob/4323a0ef70b322d1dde1fb69ed5fed6026dc3e1f/assets/eip-7928/bal_size_analysis.md


### 2025-06-30

**nero_eth** 15:03
<@520034910149410861> proposed to ignore ETH transfers from being included in the BAL for those transactions that have a gaslimit and usage of 21k. Since around 30% txs are simple eth transfers, we may often be able to skip sender + recipient in the balance diff. I ran the numbers and this reduces their size by and avg. of 1.8KiB (total of 38 KiB on avg), so quite worth it. 
Essentially, we would take all addresses with balance diffs that were caused by simple eth transfers where that address was either the sender or the recipient (or the feeRecipient) out of the BAL in case there is no other non-statically-inferable balance change.
https://github.com/nerolation/EIPs/blob/281f88facd65c9d31a0ff534be2c2bbb0b55208f/EIPS/eip-7928.md#:~:text=Simple%20ETH%20transfers%20with%20a%20gas%20limit%20and%20usage%20of%2021%2C000%20MUST%20NOT%20contribute%20to%20a%20balance%20change%20of%20the%20sender%20and%20recipient.%20For%20them%2C%20all%20information%20required%20is%20statically%20available%20through%20the%20block.


### 2025-07-01

**sky.cactus** 05:00
How do you reliably identify "Simple ETH Transfers" in a forward compatible way?

**sky.cactus** 05:01
21,000 is the current cost of a simple transfer, but it can change in the future.  We can also imagine future transaction types that have different costs but have similar guarantees.  I worry that this optimization is fragile and easy to break in the future on accident.

**sky.cactus** 05:02
Also, it complicates implementations as they now need to locally aggregate two sources of data when processing the diffs, and every light client that is processing the access lists will need to re-implement this logic.

**jwasinger** 05:07
I think it should be relaxed to "any transfer from an EOA which doesn't result in code execution at the target"

**sky.cactus** 05:07
How will a light client processing state updates know which transactions meet this requirement?

**nero_eth** 05:07
I don't see future compatibility issues since we can just change the logic and update it in case the 21k base cost update.
I do see the points around complexity.
Regarding the additional work. This is what they aleady needed to do for nonces too. I don't see why using the full block incl the BAL + txs, is worse than just the BAL, except complexity.

**jwasinger** 05:08
that's a fair point

**sky.cactus** 05:08
I agree that this is not an unsolvable problem.  My concern is the complexity and brittleness addition vs a 5% bandwidth reduction.  Especially since every light client will need to implement and maintain this code, not just full client.

**nero_eth** 05:09
For actual balance changes we'd include it. If it's not included but there's a tx with a certain value + gasprice, I have everything needed to compute the post balance for the recipient and the coinbase.

**jwasinger** 05:10
it's by far the dirtiest part of the changes that need to be made to Geth in order to construct BALs

**sky.cactus** 05:10
I think nonces at least update automatically for *every* transaction?  No need to have logic that filters the transactions down to a subset?

**jwasinger** 05:11
that's not to say that it will be super complicated in the end.  Just as I implement it right now, it's a bit of a hack.

**sky.cactus** 05:11
In this reply I was referring specifically to the modification jwasinger suggested, not to your proposal.

**sky.cactus** 05:11
This is on the construction side, or the recipient processing side (or both)?

**jwasinger** 05:12
probably both.  We haven't started implementing execution against BALs quite yet

**nero_eth** 05:12
Nonces for type 4 tx must increase at the address_to and for deployed contracts it must incease by one too.

**sky.cactus** 05:14
Hmm, why are 7702 delegations excluded?  I guess the idea is that if the transaction signatures are valid, then there is no state read that could make the transaction fail for any reason?

**sky.cactus** 05:16
Reading over the list of exclusions, I'm not a fan of them.  While I agree that they are all statically inferable, it feels very brittle and unnecessarily complex.  We should be striving for protocol simplicity when we can, rather than trying to eek out the last few percent of performance.

**sky.cactus** 05:17
Reducing protocol complexity makes the system more robust (less likely for consensus failure), and makes it easier for people to build and maintain new clients.

**sky.cactus** 05:18
At the least, the Rationale of that EIP should include a detailed analysis of how much is saved by adding this complexity.

**sky.cactus** 05:19
I would also like to see an analysis over a larger block range than just 100 blocks (ideally over the last several years of blocks, which should be trivial once the test suite is setup).

**sky.cactus** 05:23
If we want to optimize, I feel like the first thing to drop is storage reads.  It appears that accounts for ~30% of the size and removing store read recording would *decrease* complexity rather than increase it.

**jwasinger** 05:24
the exclusion list in the EIP is really explicit.  But it's not actually complex on the implementation side for geth at least.

**jwasinger** 05:28
I misread the original message and thought that the gains from omitting simple transfers were a lot larger than 5%.  I will add it to my implementation, but I'm feeling a bit lukewarm about it now

**jwasinger** 05:29
I'm creating a setup that should allow us to get data on the last ~2 million blocks.  just waiting for my node to full sync so that I can save the snapshot at the starting range of my data collection window.

**nero_eth** 05:29
I agree with minimizing protocol complexity, though, this is a form of complexity that can be well tested and is not something complex on the logical side. We're at a trade-off between bandwidth and simplicity. I will check if those exclusions from statically available info actually brings us much. As we might end up having the sender addresses in the BAL anyway, we might just add the nonces back in.

**nero_eth** 05:30
Re the "ignore simple ETH transfers", the decision one would have to take is quite simple, when reconstructing the state diff from the BAL:
[attachment: flow.png]

**nero_eth** 05:40
Yeah same, not yet fully convinced but can see why the complexity <> bandwidth trade off might be worth it. No strong opinion.

**nero_eth** 06:25
Created this report about the "simplify by removing exceptions" approach:
http://github.com/nerolation/eth-bal-analysis/blob/main/reports/BAL_Compression_Comparison_Report.md

The size increase is 1.74 KiB, on avg. This is 4.5% (of BALs with storage locations) and 6.6% (of BAL without storage locations).

**sky.cactus** 06:30
Great work!  This data makes me feel like optimizing the size isn't worth it, but I'm sure others will disagree.  With this data at least we can have a concrete discussion about the tradeoffs (at least on one side of the trade; "complexity" is hard to measure).

**sky.cactus** 06:32
I like Simplified Without Reads personally.  This is mostly because I care about the ability to create trustless small-disk clients, and they only need the writes to maintain synchronization, not the reads.

**jwasinger** 09:02
I also hope we can remove reads.  They become less useful the more we can parallelize tx workload as prefetching them from the BAL doesn't have as much time to run. 

It's something we need to analyze when BAL execution is implemented

**jwasinger** 09:16
one other thing that we need adjacent to the main BAL EIP is a separate EIP to cap the max balance an account can have so that it's representable in 12 bytes.

**jwasinger** 09:18
it will never happen on mainnet, but might be common in private devnets

**nero_eth** 10:36
yeah agree, this is something that should be done in actual client implementations. If we get to a point where storage reads don't give us that much, we can remove them

**nero_eth** 10:40
The tx delta was changed to a post-tx balance at some point and is now represented using 16 bytes

**nero_eth** 10:41
The total eth supply can be represented in 11 bytes and this was the next supported SSZ type.

**fradamt** 13:58
re: reads, what is the "state of discourse" around them? Are they currently still in the EIP mostly due to inertia, or are there people that really want them in? If so, why?

**nero_eth** 14:07
Yeah, I'm waiting for some first production-code tests to be carried out. From a BAL size perspective it'd be great to remove them. I'm unsure if clients how urgent clients would need the state+storage locations (for things like SLOAD, BALANCE, EXTCODESIZE, etc) + post-tx state diff vs only having the post-tx state diff.
cc <@427903869226582018> <@465903001156976682> <@402853454126776320> <@976542403269910539>

**mirgee** 14:28
I doubt that the benefits of prefetching outweigh the bandwidth costs, but I think we should measure the impact before deciding to remove them.


### 2025-07-15

**nero_eth** 07:27
**Quick update on EIP-7928:**
Right now, the proposal comes with state locations + post-tx state diffs. Based on some initial analyses which we don't yet have there will be a decision about removing the state locations or not.
The EIP is still using SSZ format and some people prefer SSZ because of the possibility to create compact proofs. On the other hand RLP would be the easier choice as everything uses RLP on the EL already.

This is a repo used for building BALs and experimenting with different encodings, variants and optimizations:
https://github.com/nerolation/eth-bal-analysis/tree/main

There're also EELS specs with many tests:
https://github.com/ethereum/execution-specs/compare/forks/osaka...nerolation:execution-specs:bals

 <@968526635735326741>  did a thorough analysis on the worst-case BAL size:
https://notes.ethereum.org/@misilva/r1CyZf_Vlx

Geth, Besu and Erigon are actively working on it and will have a prototype soon
Reth and  Nethermind are waiting for headliner selection


### 2025-07-17

**nero_eth** 13:30
An idea that came up in discussions with <@415548822983278593>: how much could parallelization benefit if builders attached a gas_used value to each transaction?

The naive way to distribute transactions across cores is to use a greedy algorithm based on each transaction's **gas limit**.
A better approach is to use the **BAL size**, since it tends to correlate more closely with the actual computational work of a transaction.
The best case would be if builders could directly attach the gas_used value for each transaction.

Interestingly, clients might be able to **infer gas_used from the balance diffs of accounts**. This isn’t always accurate, for example, an account might spend 0.001 eth and get back 0.0005 ETH in the same transaction, which could make it appear that only 0.0005 gas was used instead of 0.001 but such cases should be relatively rare.

**_shemnon** 20:52
How much real value would it provide?
(a) other TXes don't need to know the gas consumed before they executed, they only see the block max and their current remaining.
(b) gas burnt is an imperfect signal for effort. For example: deploying a contract has a code deposit cost that is mostly indended to pay for long-term code storage (it's not enough). So it can be hit and miss for work distribution


### 2025-07-18

**nero_eth** 07:13
Yeah true, it would more be about enabling better parallelization strategies by ensuring you don't end up with all big tx on one core and small ones that just claimed to be big (high tx gas limit) on a different one. However, I do thing that BAL size, tx gas limit + balance diff of sender + fee recipient are more than good enough proxies for that.

**_shemnon** 15:23
There are still ways to break parallization even with that, for example one giant TX chain (like a popular NFT mint might trigger) either by account or slot dependency.


### 2025-07-19

**nero_eth** 16:43
Yeah big tx are not parallelizable but we go to 16,77m gas in fusaka. Then, at 100m gas, if the cap doesn't increase, we're already at min. 6 txs.


### 2025-07-20

**_shemnon** 03:50
That's independent of a forced linear TX chain.  All txes could increment the same slot, and incorporate that into observed outputs such as logs or args passed to other contracts, so there will always be a way to linearize a block. We would need to add explicit TX groupings into the block definition (and check for violations) to properly inceintivize it.  Way past what BAL proposes.

**_shemnon** 03:51
The speedup I see is not parallel block execution, but aggregated data fetching from the DB. That is the bigger stopper, and until we get to some stateless form (if that comes before zk) DB will always be what dominates execution.

**nero_eth** 04:43
Even if all txs modify the same slot you can perfectly parallelize them with BAL. Assuming the tx gas limit cap is gas_limit/cores, then your total execution time will be the execution time of the heaviest tx - all txs run in parallel. The info in BALs is enough to get to an efficient grouping. With infinte cores, you can fully parallelize the block.

**_shemnon** 14:06
Didn't slot sate pre-tx get cut from the spec?  That is what would be needed in this case, but is mostly not needed in the typical case.

**_shemnon** 14:08
If we had delta writes to slots all we would need to prove is that the slot value can handle the range and parallel execution wouldn't need to worry about pre-execution values, just what the delta is. It also has privacy preserving aspects like the tx execution not needing to know the senders or receivers token balance.


### 2025-07-21

**nero_eth** 05:31
Pre-values were considered but not chosen. Instead doing IO + having the post-values gives you full parallelization.


### 2025-07-30

**nero_eth** 08:59
Based on discussions with <@427903869226582018> , we figured that we may need some post-state updates that are not attached to transactions (=system contract calls).
First, we may want the parent hash and the beacon block root in the BAL. Then we need the post states of the consolidation and withdrawal contracts after dequeing. Withdrawals from the CL come with balance diffs. We don't need to care about deposits since al state changes are attached to transactions. For those system calls, we propose useing `transaction_count + 1` as the transaction index.
Commit here:
https://github.com/ethereum/EIPs/compare/master...nerolation:EIPs:add-system-contract-logic

**jwasinger** 11:07
mostly looks good to me!  although for the sake of simplifying the client implementation, I'd suggest that we separate out system contract executions that happen pre vs post tx execution (use a tx index of 0 for pre-tx system contracts and `len(transactions)+1` for post-tx ones).

**jwasinger** 11:11
we could imagine some future system contract that is executed pre and post tx execution, and this format wouldn't work with that hypothetical contract.

**nero_eth** 11:11
Is that really simpler than having them all eith the index of last tx + 1?
The BAL doesn't need to know that the beacon root is written there pre-execution.
I'm not a fan of shifting the tx indices by one such that tx at index 0 in the block becomes index 1 in the BAL.

**nero_eth** 11:12
For a system contract that changes state twice, I'd just add len(txs) +2 but keep.the consistency of tx indices

**jwasinger** 11:13
this works as well.  With what I'm suggesting, the indices reflect the order of the state changes in the block.

**jwasinger** 11:13
so it's a tradeoff either way

**.fjl** 16:57
But what if a pre-block call affects txs within the block?

**.fjl** 16:58
Ahh, right, I guess we would run the system calls sequentially and then exec transactions in parallel based on that state

**jwasinger** 17:09
the latest proposed change that we are talking about is to include the pre/post tx execution state accesses/modifications (system calls + eip-4895 withdrawals) in the BAL.  So it would not be required to execute them before txs or state root computation.

**.fjl** 17:26
Yeah but what about pre-txs calls?

**jwasinger** 17:53
reading back, I think I misread <@1126229231572094976> 's proposal here.

what I'm proposing is that the BAL indexes state changes in the order that they occur in the block.  an index of `0` means pre-tx, `1-len(block.transactions)` correspond to the changes in each transaction and `len(block.transactions)+1` corresponds to the state changes that occur post-tx execution.

I don't think that having pre-post tx execution changes referenced by the same index is simpler than separating them out:

1. the geth implementation builds a list of ordered state diffs from the BAL in order which they would be sequentially applied to perform block execution.  If the index reflects the order that they need to be applied, this makes the logic for constructing these diffs simpler (then they exist in the encoding format in the order which they would be applied)

2. if pre/post execution state changes are crammed into the same index, then the implementation of the diff construction has to separate out those changes into pre-post diffs based on knowledge of when each system contract is applied in the block (and also be aware of which system contracts are activated based on the current fork).  on the other hand, if they are ordered like I'm suggesting, there is no such logic:  

I simply compute a state diff from all the BAL-reported changes at index 0, and validate that executing the pre-tx system contracts against the prestate+header produced exactly these changes.  And likewise with computing and verifying the post-tx-execution state diff against the BAL.


### 2025-07-31

**nero_eth** 06:02
Just for context, with pre  and post we're talking about system contract calls that happen before transaction execution vs those that happen after tx execution.

Pre execution, we have the parent hashes and the beacon roots. 
Post execution, we have the withdrawal + consolidation contracts that change the state through dequeuing. Additionally we have balance changes through withdrawals.

My suggestion would be to put all system contract related state changes into the bal and link them to the tx index len(transactions) +1 = pretending system contract happen as the last transaction.
* This keeps the tx index in block -> tx index in bal mapping intact. Tx at index 0 in the block has tx index 0 in the BAL.
* By looking at how many transactions the block contains, and checking the entries in the bal that have tx index = len(transactions) + 1, one gets the system contract changes and knows that those that happen pre execution need to be directly applied to the cache while the withdrawals + post execution states are important for post-state root calculation and sync.

**robocopsgonemad** 20:04
Can someone try to sell me on the value of sticking an SSZ structure in the middle of an RLP block body? I find "possibility to create compact proofs" kinda vague and unconvincing when weighed against needing to partially adopt SSZ on the EL.

**nero_eth** 20:08
Yeah, this is a good point where more input is needed. <@301186049323958275> had some thoughts around it, and I can see why compact proofs against the BAL might be a nice feature in the future. 
As stated above, I don't have a strong opinion here.

**robocopsgonemad** 20:14
i think the utility may hinge on if reads are included or not - aren't those important to a zk state proof?

**sky.cactus** 20:29
A proper light client would store current state in a flat DB, like Besu has a mode for now, and they would be able to process verify their state changes against a state change present in the header.

**sky.cactus** 20:29
It would be cool if we could *also* get a flat DB state hash to compare to, but I think that may be impossible (which is why MPTs are generally used).

**sky.cactus** 20:31
Regarding SSZ though, we have had many opportunities to start the transition of ELs over to SSZ, and every time everyone seems to agree that SSZ is better than RLP and we should move to it, but every time the argument against it is, "not this time, next time though" (more or less).

**sky.cactus** 20:31
At some point we have to bite the bullet and just start the process.

**robocopsgonemad** 20:37
j'accuse!

**robocopsgonemad** 20:38
ok yeah i thought this was a "can we get it in" attempt. we should talk about it more

**robocopsgonemad** 20:38
not against it out of hand, but not sure i want to do it here.

**robocopsgonemad** 20:39
re the EIP, it doesn't seem to specify where in the block the new ssz structure goes. The bal_hash is spec'd to go at the end of the header, but the bal structure only gets:

`The block body includes a BlockAccessList containing all account accesses and state changes.`

**sky.cactus** 20:42
This is exactly what someone has said about every prior attempt at including SSZ in the EL.  😖

**sky.cactus** 20:42
This does seem underspecified.  I would guess at the end of the current block ~~header~~ body, but certainly not clear from that quote at least.

**robocopsgonemad** 20:47
i am rekindling the ssz on the el discussion in <#1295427781722898505>

**robocopsgonemad** 20:49
spec actually says block BODY, not header


### 2025-08-01

**nero_eth** 06:58
This is how it looks in the engine api:
https://github.com/ethereum/consensus-specs/compare/master...nerolation:toni-consensus-specs:eip7928-block-access-lists

The `block_access_list` comes from the CL alongside the `transactions` and others.

**draganrakita** 12:26
Does ssz allows transmuting vector to native slice? ssz is little endian and fixed size items in vector are just appended

**nero_eth** 16:05
Only fixed‐length Vectors can be cast to slices, dynamic Lists, as used inside BALs, are inside Containers and carry length/offset metadata, so you must parse them normally rather than transmute.
I'm not an SSZ expert though, so would wait for someone to confirm.


### 2025-08-02

**jwasinger** 09:34
One argument against SSZ is backwards compatibility:  If we introduce an SSZ BAL with a fixed 16 byte balance, we immediately deprecate support for any existing private testing chains and forks which have any accounts with a larger balance.  If we use RLP, we can retain support for large balances because the encoded balance size is dynamic.

**jwasinger** 09:41
Also worth noting that based on analysis of 50 mainnet blocks, SSZ adds a ~10% size overhead vs RLP.


### 2025-08-03

**nero_eth** 10:29
Yes RLP is smaller.
At today's gas limit the avg BAL size (without read locations; snappy compressed) is around 40 KiB using RLP, and 43 KiB using SSZ. So the 10% overhead for non-compressed sized(?) sounds reasonable.
Reads add significant size too: on avg. another 50%. Thus, we should discuss on ACD if we need the state locations (in addition to the state diffs) or not and thereby save some bandwidth.
Right now it feels like most are for removing reads so I might update the EIP regarding that, but would love to hear from client devs if having all state location that will be involved (no matter if just read from, e.g. BALANCE opcode) or do we just care about the state diff. The argument for the state locations is that it might enable to do parallel IO before starting execution.

**_shemnon** 19:47
What if instead of sending the reads, a hash over what the reads would be is included for on-protocol proving.  That way a sidecar with the reads can be sent/created for stateless re-execution.  What stays in-protocol is the details needed to pre-read and parallelize.

**_shemnon** 19:47
(and constructing and validating the reads hash is part of block proving)


### 2025-08-04

**sky.cactus** 02:52
Anything that is optional has a good chance of being unavailable.

**sky.cactus** 02:53
If it is unavailable (ever) then we can't have stateless or partial state trustless clients.

**sky.cactus** 02:54
Geth had or maybe still has a lightclient server that people need to run for a certain flavor of lightclients to exist.  No one ranthe server.  😢

**_shemnon** 03:20
But this is data that can be reconstructed and the hash provides an in protocol verification.  Perhaps not much different from eth_proof but it is a middle step to stateless.

**nero_eth** 09:39
Regarding system contracts, in particular 7002 and 7251, I was thinking that we can put the first 4 storage slots + post_values into the BAL. This should be everything needed to have a complete state diff (since the state changes in those system contracts at slots 3+ are all attached to transactions). Put differently, the system contract call can change the first 4 slots.

**nero_eth** 12:45
Another argument for keeping storage locations is that it provides the protocol a complete overview over _ALL_ storage operation that occur in the block. I can see that this could be helpful in the future for block-level warming: by being able to statically infer storage accesses from the block, we can fairly distribute warming costs across transactions and and charge for the warming during execution (not relying on first executing all transaction to know how often a storage slot is touched).

**sky.cactus** 15:54
The reads can only be reconstructed if you have all of the state.
The writes can be reconstructed only if you execute the whole block.
The idea with a light RPC client is that you may not have all of the state (because you are disk constrained), and you may not execute every block (because you are CPU constrained).

**sky.cactus** 15:55
Importantly, you may be disk constrained but not CPU constrained, and vice versa.  A light RPC client may not have pre-state, but may want to verify EVM execution (perhaps they are doing deep tracing to look for transactions involving a certain account).  Another light client may have a big disk for archiving purposes, but they are running on a resource constrained device like a cell phone that cannot afford to execute every block.

**_shemnon** 15:56
But the light client doesn't care who constructs it.  It may come from the  network chatter, or it could be from someone with all the data re-creating it and sharing it somehow (interally, via a portal network mechanism, via paid service from a block explorer).  The utility here isn't just the traditional light client but analytics and offline evaluation would find it useful.  I don't think it is helpful to only consider this via the lens of traditional light client utility.

**sky.cactus** 15:57
That is why there are many of us, so I can ignore everything but light RPC clients and other people can lobby for features that help other node types.  😄

**sky.cactus** 15:59
My claim is that two different classes of light RPC clients benefit from either not needing to execute blocks (they need post-state) or from not having to store all state (they need pre-state).


### 2025-08-05

**nero_eth** 12:46
Just to clarify, read values (=the pre-tx values; what you would find on disk before executing the transaction) is out of discusion as it led to too big blocks. With state locations, or storage locations, or sometimes referred to as "the read locations", is just address, storage key pairs that indicate the location of a to-be-toched storage slot, but not what it contains. For that, even with having the BAL, you'd still need to do I/O.

**sky.cactus** 12:47
> Just to clarify, read values (=the pre-tx values; what you would find on disk before executing the transaction) is out of discusion as it led to too big blocks.
When/where did this discussion occur?  It seems I missed it.  That is very sad to hear as this was supposed to be a way to build trustless RPC light clients.  Arguably, the only reason I ever backed/supported BAL.

**sky.cactus** 12:49
Or are you suggesting that it was never part of the discussion in the first place and I misunderstood the proposal?

**nero_eth** 12:54
I had [this post](https://ethresear.ch/t/block-level-access-lists-bals/22331) that described the different variants, and based on what clients wanted to do with them, we went for the variant with state locations (tbd) + state diffs. Pre-tx values would have led to block that are bigger than wors-case calldata blocks, and those are already problematic, imo. In the end it's supposed to do primarily one thing - enabling parallelism. 

At some point it was discussed but the question is, what would you want to do with it? Since it's not real statelessness where you get witnesses attached and could engage as a validator, you could not trust the head of the chain (and attest). You could run an RPC but for that you might also want to be at least partial stateless such that you use the BAL to keep your state in sync with the chain.
Using BALs, you can do an executionless RPC provider.

**sky.cactus** 13:04
You cannot do low-state validating RPC providers though, which is where the big win is since the number one problem with RPC servers right now is state size.

**sky.cactus** 13:05
Even Besu's flat DB is still ~80GB (last I heard), which is substantially more than what the vast majority of people need (probably less than 10GB for most users).

**sky.cactus** 13:09
Thanks for the link, I'm not sure how I missed this conversation.  😖


### 2025-08-11

**nero_eth** 05:22
I put the proposal on the agenda for thursday's ACD. I hope we can find agreement on the remaining two open topics: 
* state reads in the bal (y/n)
* ssz vs rlp
https://github.com/ethereum/pm/issues/1652#issuecomment-3173280101


### 2025-08-13

**jwasinger** 07:41
I've added a comment about the format of system contract (+eip-4895 withdrawal) state changes in the BAL:  https://github.com/ethereum/pm/issues/1652#issuecomment-3182555773

From an implementation perspective, I believe that the current spec for this adds a lot of complexity and that we should consider adopting a simpler approach (which I lay out in my comment, and have also laid out above in this channel).

**nero_eth** 09:07
Ah, saw your message too late otherwise I'd just responded here but in short. I don't think it's an actual problem and if we ever have system contracts that have changes of the same storage slots / or balance pre- and post-execution, we cann still patch BALs by allowing tx_index `len(transactions) +1` to be used.
What I want to avoid is having different `tx_index` in the BAL than the `tx_index` in the block. Those must match.:

https://github.com/ethereum/pm/issues/1652#issuecomment-3182863203

**jwasinger** 09:15
> Those must match

Why though?  There's no reason that they must match other than it feels a bit nicer to have them be 0-indexed like the transactions.  There is still a one-to-one correspondence between the index of the changes in the BAL and the transaction that they occur in the block, it's just shifted by one in the BAL with what I'm proposing (there is always a pre-tx system contract state change because those are the parent block and beacon root contracts)

**jwasinger** 09:16
> In this case, you’d simply see a positive balance for the system contract address with tx_index = len(transactions). That alone tells you enough to know it's a withdrawal [...]

I think that adding specific logic where decoding the BAL into a state diff has to be aware of what the underlying system contracts (+withdrawals) do is kind of dirty.  would rather avoid it

**jwasinger** 09:19
If the only point of contention here is that bal indices don't correspond to block transaction indices, we could denote pre/post at `len(block.transactions)`, `len(block.transactions)+1` (i'd still prefer having pre be index 0, but that's not a hill I'd die on here).  IMO it's just really nice to have the be separated:  it reduces the added protocol surface of BALs and makes it easier to add new system contracts in the future without thinking how they will interact with the BAL format

**nero_eth** 10:38
yeah, I can see the argument but think it's confusing and prune to bugs to have block_tx_indices !=  bal_tx_indices. with doing the compromise, len(txs) and len(txs) +1 with the latter used for post-state values, clients would need to treat the len(txs) entries as tx_index = -1.

**nero_eth** 10:39
clients can still shift the indices by one byte and temp. replace len(txs) with 0 under the hood when it comes to processing them

**jwasinger** 13:01
I don't think it's prone to bugs.  A basic test with multiple transactions and a pre/post state diff can catch any off-by-one errors in the implementation, so it's already effectively covered under the existing (non-BAL) spec tests if the test runner is modified to build and verify BALs.


### 2025-08-14

**nero_eth** 04:58
There will be a discussion around block-level access lists on today's ACD. 
Here's the agenda: https://github.com/ethereum/pm/issues/1652

Evereyone, make sure to be there in case you have an opinion.

**nero_eth** 09:25
I prepared 4 quick slides to help today's dicussion
[attachment: BAL_Open_Questions.pdf]


### 2025-08-15

**abcoathup** 03:53
<@792404665068158998> can you share your slides on Eth Magicians: https://ethereum-magicians.org/t/all-core-devs-execution-acde-218-august-14-2025/24979/2?u=abcoathup

**jwasinger** 07:54
One other reason that reads may not be that useful for speeding up execution:  if the state root calculation overhead dominates the block execution, it doesn't matter if we squeeze some extra performance out of the EVM execution.

In Geth, the initial performance numbers support this.  However, we are still optimizing things (especially state root calculation) so I can't say with 100% certainty just yet.

**jwasinger** 08:21
There could ofc exist pathological cases where including reads would yield a large speedup: e.g. if a block is full of transactions that perform lots of reads but don't change much of the state.


### 2025-08-18

**nero_eth** 13:53
The EIP is now up-to-date and contains the latest changes:

* SSZ --> RLP
* Change in system contract indexing.

https://github.com/ethereum/EIPs/commit/1e2741c16890472e1d6d6f7b5f11c7c196609b99

**nero_eth** 14:54
I also propose we do the first breakout call around 7928 on Wednesday next week:
https://github.com/ethereum/pm/issues/1691


### 2025-08-19

**parithosh** 09:57
Can one of you attending the BALs breakout rooms please make sure to be at ACDT the week after and give us a testing update so we know how things are going?

**nero_eth** 13:51
yeah sure, I'm usually at every ACDT anyway. Can give an update.

**nero_eth** 13:59
Specs are in sync with the EIP, including the latest changes:
https://github.com/ethereum/execution-specs/pull/1338

**jwasinger** 14:56
I have some initial performance numbers from Geth for an import of 10,000 recent blocks. 

**TLDR**:  with the current BAL changes there is a 34% reduction in average block processing time, 80% reduction in transaction execution time.

 Benchmark machine has a xeon 6548N processor with 16 cores, 32gb of ram, mounted SSD capped at 9000 iops.

**jwasinger** 14:56
1.  Block processing time

**jwasinger** 14:57
* Geth master branch
[attachment: image.png]

**jwasinger** 14:58
* BAL branch
[attachment: image.png]

**jwasinger** 15:00
2. breakdown of the individual components of block processing

**jwasinger** 15:01
* Geth master branch.

tx execution time is `execution`+`storage read`+`account read`.  total trie hashing time is `account update + storage update` (this doesn't include the time to fetch trie nodes from disk which is performed concurrently with tx execution)
[attachment: image.png]

**jwasinger** 15:03
* BAL branch.  `block execution` is total time for parallel transaction execution.  `state-root calculation` is the time needed to fetch trie nodes and perform hashing.
[attachment: image.png]

**jwasinger** 15:06
I am working on an optimization to the BAL branch which will likely remove most of the overhead from the category named "block preprocessing" in the above image.

**m0_ox** 16:27
Is this branch synced up with a testing branch on the EEST side?

**nero_eth** 16:29
Not yet. cc <@762919002196410400>

**m0_ox** 16:30
Happy to help sync on this and starting to add test cases 👀

**jwasinger** 16:33
can you update the existing spec tests to include BALs 🙂 ?

**m0_ox** 16:35
I believe this is what <@762919002196410400> has been working on. Will sync up there and see what else we need to get it working well. Good to know the EELS PR is updated.

**m0_ox** 18:26
<@792404665068158998> I rebased the EEST PR against `main` and I've started to talk to your branch and noticed some discrepancies. Left a comment on there as the `change_tracker` seems to be expecting certain methods that are standalone in `state.py`, for example.

**m0_ox** 18:27
working on a local branch moreso just to be able to review both sides and try to understand where gaps are

**nero_eth** 18:31
Great, I'll check it out! And thanks <@762919002196410400> for managing first tests!

**m0_ox** 18:33
Let me know if I can help on either side. Just trying to get the PRs synced up for now so we can start reviewing the current testing state.


### 2025-08-20

**nero_eth** 08:08
Updated the specs:
* moved from bal to block_access_list variabes (i remember this was suggested earler by <@892053833121923094> )
* move from using methods to a more C like function/structure

There's still the custom rlp encoding for the final block_access_list. Curious how to best handle it (if not as done in the specs right now).

**jwasinger** 15:12
I've done some more optimizations today, and the BAL branch of Geth is now 2.3x faster than master. (edit: 2.7x now)

**marioevz** 15:46
Hey thanks! Where can we find the PR for these changes? cc <@796570016966770688>

**nero_eth** 15:48
The most recent ones here ☝🏻


### 2025-08-21

**m0_ox** 20:02
<@792404665068158998> <@762919002196410400>, I have been working on reconciling your efforts to talk to each other and I have them working under WIP PRs to EELS ([here](https://github.com/ethereum/execution-specs/pull/1381)) and EEST ([here](https://github.com/ethereum/execution-spec-tests/pull/2067)). Still working on CI issues, linting, cleanup, and removing any AI slop in comments, refactoring some things, etc... but happy to report I at least have the BAL tests working 🙂

**m0_ox** 20:03
Some of the more recent effort there was actually creating Amsterdam forks in each of the repos so hopefully we can clean these up and establish the new fork to start developing tests (and specs) on top of.

**m0_ox** 20:04
cc: <@427903869226582018>

**m0_ox** 20:38
We will be iterating on the EEST side on a better organization as for now I just translated the BAL dict into pydantic objects that could be pulled in from the json and rlp serialized but <@892053833121923094> has some good suggestions we will iterate on.

I'm also going to separate the Amsterdam fork addition into its own PR on EEST side (edit: done [here](https://github.com/ethereum/execution-spec-tests/pull/2069)) in case we want to add other EIPs to Amsterdam while we iterate on the BAL branches.


### 2025-08-22

**raxhvl** 01:29
Mario has a comment about genesis BAL https://github.com/ethereum/execution-spec-tests/pull/2067#discussion_r2291993975

**nero_eth** 07:23
Awesome, thanks for the update <@796570016966770688> !


### 2025-08-25

**nero_eth** 08:59
Opened a PR for the engine api changes of 7928 here:
https://github.com/ethereum/consensus-specs/pull/4526/files
cc <@592004585506340885> <@425572898787426305>

**nero_eth** 14:42
Is any client already at the point where we can put a client on kurtosis and get the tooling ready? <@427903869226582018> <@465903001156976682> <@976542403269910539> <@1094167057190371380>

**somnergy** 14:43
Not Erigon yet cc <@845538039169286164>

**jwasinger** 14:54
I still need to update the engine API in geth according to the spec and enable BAL generation in the miner.  Neither of these should take too long.  geth should be ready soon

**icree23** 14:57
Reth is not ready yet cc <@806184091690598420>

**.mholt** 14:58
Hi I'll join the call on Wednesday.  We are only just starting BAL development.  My guess is that we're likely about a month away from having something to test.

**mirgee** 15:06
Besu isn't ready yet <@680337202521440470>


### 2025-08-26

**draganrakita** 16:15
Edge cases on loading account/storage for BAL 🧵


### 2025-08-27

**jwasinger** 03:17
looking at this and have a couple of questions:
* should we introduce new `ExecutionPayloadV*` type and `NewPayloadV*` api method which incorporate BALs?  Seems to me like the answer would be yes.
* in the engine API, should we specify the BAL as being RLP-encoded?  IMO yes as it's more efficient in both size and decoding speed than json.

**nero_eth** 07:04
Yeah, we'd bump the request version and re RLP, the BAL is treated just like the transactions object now:
From the engine api specs:
```python
| Name              | SSZ equivalent                        | Description                   |
| ----------------- | ------------------------------------- | ----------------------------- |
| `BlockAccessList` | `ByteList[MAX_BYTES_PER_TRANSACTION]` | RLP encoded block access list |
```

**nero_eth** 07:40
Created an execution-apis draft here:
https://github.com/ethereum/execution-apis/compare/main...nerolation:execution-apis:eip-7928
<@427903869226582018>

**jwasinger** 08:13
cool.  I've made the changes to the miner and the engine API in Geth.  So theoretically, Geth should be ready to go for an initial devnet.

**nero_eth** 14:01
Breakout Call happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1


### 2025-08-28

**somnergy** 12:02
Account (nonce and balance) reads -> transaction_index map should be added to the BAL


### 2025-09-01

**nero_eth** 05:49
I put this one on the agenda for the **2nd breakout call happening next week on Wednesday, Sept. 10 2025**.

**nero_eth** 05:51
Here's the link to the 2nd breakout next week:
https://github.com/ethereum/pm/issues/1708


### 2025-09-02

**raxhvl** 09:54
🧪 CLIENTS: Drop in your BAL dev branch names for integration testing. 🧪


### 2025-09-04

**m0_ox** 21:42
We have an initial EEST pre-release for BAL tests [here](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.0.0). This only includes the initial Block-Level Access list tests and it's only available for the `Amsterdam` fork.

cc: <@427903869226582018>


### 2025-09-06

**icree23** 11:26
Has anyone run the tests? The consume-rlp valid storage write one is failing for us (reth) and the json seems a bit off
cc <@796570016966770688>

**m0_ox** 18:40
What's the BAL branch for reth? I can help take a look 👀


### 2025-09-07

**icree23** 05:50
Gm it was problem from our end, the expected type for StorageValue is B256 but we were using U256

**icree23** 05:52
https://github.com/Rimeeeeee/reth/tree/test-ci
This is the branch where we are running the tests,will update soon...not super clean but have access to the changes..u can look at it 🙂 ty!

**jwasinger** 13:19
from attempting to run `block_access_lists/bal_storage_reads.json` against geth:
```
bal idx 0. computed state changes:
{
    "Mutations": {
        "0x0000f90827f1c53a10cb7a02335b175320002935": {
            "StorageWrites": {
                "0x0000000000000000000000000000000000000000000000000000000000000000": "0xb2e80837bcc3329fcf3e9bd62e983187cfafc36126cd81e092a95899e87ab958"
            }
        },
        "0x000f3df6d732807ef1319fb7b8bb8522d0beac02": {
            "StorageWrites": {
                "0x000000000000000000000000000000000000000000000000000000000000000c": "0x000000000000000000000000000000000000000000000000000000000000000c"
            }
        }
    }
}

bal changes:
{}
```

Changes from the pre-tx system contracts appear to be missing in the tests.

**m0_ox** 15:21
Hmm I'll take a look here. Thanks for the ping.

**m0_ox** 16:40
from attempting to run `block_access_


### 2025-09-08

**nero_eth** 06:24
**The next breakout will be on Wednesday, Sept. 10. 2pm UTC. **

We'll discuss adding bal_indices for reads and client updates/blockers/progress.


### 2025-09-10

**nero_eth** 11:29
One thing we need to discuss today is adding bal_indices for everything that is not modified (storage reads or account access through CALL, BALANCE, etc.).
The question is, when it comes to parallelizing, do clients pass the BAL with the relevant entries + ALL read entries to each process or would it make things simpler/more efficient if the read entries would come with indices too such that clients would only need to pass the relevant write and read entries to each process.
Read indices don't give us any other advantage, afaict.

**nero_eth** 11:35
I did some analysis and it would increase the compressed BAL size by ~2%.
I've also put it into the EELS to have the code ready in case:
https://github.com/fselmo/execution-specs/compare/feat/amsterdam-fork-and-block-access-lists...nerolation:execution-specs:add-read_indices?expand=1

**marchhill** 14:02
Hey does anyone have a meeting link?

**nero_eth** 14:02
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**nero_eth** 14:02
BAL Breakout happening now

**m0_ox** 20:38
🧪 ⚽  We have a patch release [bal@v1.0.1](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.0.1) which includes the updates to the specifications revealed from testing against `v1.0.0`. This also includes necessary updates on the testing side for _invalid_ cases. Client devs, please give these initial test vectors a sanity check against your implementations when you can and send your updates here.


### 2025-09-11

**nero_eth** 06:43
BALs with efficient MPT proofs

**nero_eth** 10:41
Hey <@363800010518822915> , the question came up if there's already a CL client ready for the BALs?
cc <@680337202521440470>

**terencechain** 14:06
im not aware of any cl client ready for bal

**matkt0** 14:40
how we want to run the devnet,  are geth compatible with another consensus algorithm ? QBFT ?

**terencechain** 17:26
https://github.com/ethereum/consensus-specs/pull/4582 i realized beacon state was not updated

**lightclient** 17:39
no


### 2025-09-12

**nero_eth** 08:31
<@363800010518822915> might be ready with a prysm implementation by the time we need it 🙂


### 2025-09-15

**m0_ox** 22:42
As far as `engine_newPayload` version is concerned, I know that there is a `V5` planned for FOCIL... but for BAL, there was an update to the `ExecutionPayload`. Is this expected to be included in `V4` new payload? Just sanity checking 👀


### 2025-09-16

**nero_eth** 06:49
Yeah right, there is a new `ExecutionPayload` version `V5`, included in `engine_newPayloadV4`:
https://github.com/ethereum/execution-apis/pull/691/files

**m0_ox** 14:32
Perfect, that's how we set this up. Thanks.


### 2025-09-17

**m0_ox** 15:23
Ah nm, I read your message and not the changes. It looks like we do introduce it in `engine_newPayloadV5`?

**nero_eth** 15:25
Oh yeah, right, confused things

**m0_ox** 15:25
No worries. The link with the changes is quite clear, thank you!


### 2025-09-18

**potuz** 00:21
Hello, it seems that BALs without ePBS are a problem because we need to change the beacon state and this is the reason why <@363800010518822915> had to cook an entirely separate branch to be able to test  BALs in isolation. 

The reason why it requires a beacon state change is what is in my opinion the tech debt that whenever the payload header changes we need to change the state because the beacon state caches the header. ePBS removes this header entirely from the state (at least in the current iteration of the spec). So what I am asking is if BALs aren't expecting any other change from the CL structures besides this one. If all the changes that are expected are going to be in the engine API, then we can start actually merging our structure PRs to our develop branches, we could test BALs with ePBS enabled and it would make our lives easier when we get to have ePBS implemented

**mariusvanderwijden** 06:05
I think it would be great if we could have a throwaway branch for at least one of the CLs for BAL only, so we can start setting up networks and testing it, without having to wait for epbs to be finalized

**nero_eth** 06:09
Yeah we discussed that just yesterday and <@845691100072509460> and <@363800010518822915>  are working on a branch with no epbs and only the engine api changes (with the state changes), such that we can start with first BAL devnets right away.
I agree yeah, for the first devnet we should test them together, and then, removing the EL header from the beacon state makes a lot of sense.

**jih2nn** 06:39
FYI, this is the <@363800010518822915>'s branch with engine APIs but without ePBS: https://github.com/OffchainLabs/prysm/pull/15712

**parithosh** 07:17
if the activation is on glaos/glamsterdamtime, then you should be already able to put those images into kurtosis and make it work

**jih2nn** 08:06
Let me make the devnet 0 work. I'm based on the following branches and with a Kurtosis config that has Fulu at epoch 0 and Gloas at epoch 1. It gives me some errors but Terence gave us a great first step. I think we also need to modify Dora as it modifies beacon state but I'll focus on client prototypes first.

Prysm: https://github.com/OffchainLabs/prysm/pull/15712
Geth: https://github.com/ethereum/go-ethereum/pull/32263

**potuz** 10:56
I just want confirmation that there's no expectations at all to change the beacon state or related structures for Gloas, so that I can start merging on our main branch as soon as the next spec release

**nero_eth** 11:16
Yeah all good! Initially, since the EL header was in the state, BALs would have changes the state but with your changes this is no longer the case.

**nero_eth** 11:18
Great!
I have a PR for Dora ready. Since we only read specific variables from the beacon state it didn't need any changes but we can check then.

**jwasinger** 11:26
Just want to say that there's a bug  in Geth with the RLP encoding of BAL-containing-blocks that may or may not show up if you try to spin up a devnet.

I'm still trying to figure out the root cause.

I've only seen it manifest when trying to bulk-import a large set of blocks, so it may not apply in the devnet scenario.

**jih2nn** 11:28
Can I see the PR or have an access to the Dora image?

**nero_eth** 11:36
https://github.com/nerolation/dora/tree/add-eip7928

**nflaig** 17:32
is there already an EL image to test with on kurtosis (and config if anyone did already), since it's pretty simple for us to add BAL required changes I went ahead and quickly did it but would like to test it https://github.com/ChainSafe/lodestar/pull/8426 (maybe having more than 1 CL can be useful too)


### 2025-09-19

**jih2nn** 05:15
I've made a Kurtosis config with Lodestar and Geth: https://github.com/jihoonsong/local-devnet-bals/blob/main/kurtosis.config.registry.yaml

**jih2nn** 05:15
It seems Geth doesn't support the latest engine APIs change? Lodestar wants to use `engine_getPayloadV6` but Geth doesn't have it yet. cc <@427903869226582018>

**jwasinger** 06:31
whoops.  I've pushed it to the branch now

**jwasinger** 06:40
<@845691100072509460> where is the branch located that I would be able to use to build the lodestar image?  or can you build it and push it to a registry?

**jih2nn** 06:45
Thanks! At slot 32 (the first slot of Gloas), Lodestar produces an error as follow:

```
[cl-1-lodestar-geth] Sep-19 06:42:44.134[api]              warn: Engine failed to produce the block slot=32, parentSlot=31, parentBlockRoot=0x2d3945c73f4a543c3dec777fc8ee9ed622e9edf14c716015779cb4121a35792f, fork=gloas, builderSelection=executiononly, isBuilderEnabled=false, isEngineEnabled=true, strictFeeRecipientCheck=false, builderBoostFactor=0, durationMs=19 - blockAccessList missing for gloas >= gloas executionPayload number=32 hash=0xbccbc92ec7368b08588ccc0873d98db8cba3e3ab5aa9bab2fb541d67f773946e
[cl-1-lodestar-geth] Error: blockAccessList missing for gloas >= gloas executionPayload number=32 hash=0xbccbc92ec7368b08588ccc0873d98db8cba3e3ab5aa9bab2fb541d67f773946e
[cl-1-lodestar-geth]     at parseExecutionPayload (file:///usr/app/packages/beacon-node/src/execution/engine/types.ts:394:13)
[cl-1-lodestar-geth]     at ExecutionEngineHttp.getPayload (file:///usr/app/packages/beacon-node/src/execution/engine/http.ts:466:12)
```

**jwasinger** 06:46
oh it's right above

**jih2nn** 06:46
You can build the Lodestar image based on this [branch](https://github.com/ChainSafe/lodestar/pull/8426) or can use this one "jihoonsg/lodestar-eip7928:941c102"

**jih2nn** 06:48
<@427903869226582018> I saw that you want to use Amsterdam time, which ethereum-package doesn't support at the moment. Let me make it work for you :)

**jwasinger** 06:48
sgtm!

**jwasinger** 07:47
I just fixed the issue with RLP decoding of BALs and pushed it to my Geth branch.  I'd suggest to rebuild the image based on the changes.

Like I said earlier, probably this issue/fix has no relevance to the devnet use-case, but might as well test against the fix just to be safe.

**jih2nn** 08:03
Nice! But it looks like Geth still returns empty BALs. Maybe `BlockToExecutableData()` needs to set `BlockAccessList` field?

**jwasinger** 08:07
appears so

**jwasinger** 08:07
do you have a patch for kurtosis?

**jih2nn** 08:09
~~I've opened a [PR](https://github.com/ethpandaops/ethereum-package/pull/1187) but in the meantime, you could use "github.com/jihoonsong/ethereum-package@eip7928". For instance, this Kurtosis command is good:

`kurtosis run github.com/jihoonsong/ethereum-package@eip7928 --enclave eip7928 --args-file ./eip7928.yaml`~~  (This is not needed at all. I was confused with the Lodestar's timestamp issue below. Feel free to ignore this.)

**jih2nn** 08:13
~~Wait, please don't rely on it yet. I'm testing it and it seems it's not done.~~ It turned out the issue was something else. It's good to use

**parithosh** 08:38
If there’s no kurtosis package changes, please feel free to add it to the tests folder under .github with .norun at the file ending. We collect all examples there!

**jih2nn** 08:41
Sounds great! Could you give me a pointer where to put it? It seems there is no .yaml.norun example under .github folder

**parithosh** 08:49
Eg: https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/mainnet-split.yaml.norun

**jih2nn** 08:56
I've opened a PR to your branch that uses Amsterdam time and PayloadV4. Please have a look when you have some time: https://github.com/jwasinger/go-ethereum/pull/16

**jih2nn** 08:58
When calling `forkchoiceUpdatedV3`, does Lodestar set `params.timestamp` to parent block's time? i.e., at the first slot of Gloas, `params.timestamp` equals to the timestamp of the last slot of Fulu (when there is no missed slot). This makes Geth think it's still in Osaka when it just entered Gloas.

**jih2nn** 08:59
Thanks! Let me add some config once we have a working combination.

**nero_eth** 09:56
I'm also getting the same as Jihoon describes. Geth needs to be updated to support engine_getPayloadV6 for the EIP-7928/Gloas fork, correct?

**jwasinger** 10:00
`engine_getPayloadV6` should be supported now.  did you try it recently?

**jwasinger** 10:04
also, are you using prysm?  what does your testing workflow look like?

**jih2nn** 10:07
FYI, Prysm doesn't work at the moment. Let me share a Kurtosis config with Prysm soon.

**nero_eth** 10:11
should this be checking for V6:

```
  func (api *ConsensusAPI) GetPayloadV6(payloadID engine.PayloadID) (*engine.ExecutionPayloadEnvelope, error) {
      if !payloadID.Is(engine.PayloadV4) {
          return nil, engine.UnsupportedFork
      }
      return api.getPayload(payloadID, false)
  }
```

**nero_eth** 10:11
using lodestar

**nflaig** 10:13
we use the state slot  and since we call `forkchoiceUpdatedV3` with payload attributes in previous slot it will be fulu timestamp since technically it's still fulu

**jih2nn** 10:13
Do you mean `if !payloadID.Is(engine.PayloadV4)`? If so, that's for `ExecutionPayloadV4` so I believe it's correct.

**jih2nn** 10:17
Right, so the first Gloas block (when there is no missed slot) won't have BALs, which would be fine. I think we can update Geth to return BALs and see if there is any remaining issue. In the meantime, I'll be working on making Prysm interop happen.

**nflaig** 10:41
the problem with this at least right now is that we call `engine_getPayloadV6` for gloas slot 0 and if there is no `blockAccessList` we reject the payload

**jwasinger** 10:42
(btw, I 'm running a BAL import benchmark on my dev machine but I plan to test out the lodestar/geth local devnet setup once the benchmark finishes)

**jih2nn** 11:53
Very nice, it seems we're all on the same page

**nflaig** 11:56
btw regarding this, there was similar case with deneb since we added `blobGasUsed` and `excessBlobGas` to execution payload RPC response, so might be worth checking how that was handled by EL

**jih2nn** 11:59
Thanks for sharing! Let me study it tomorrow 👍

**raxhvl** 13:48
When a transaction aborts due to an`INVALID` or `REVERT`  operation, will BAL be empty?

**jwasinger** 13:54
what is an `INVALID`?

**raxhvl** 13:55
https://www.evm.codes/?fork=cancun#fe `0xfe` opcode

**jwasinger** 13:56
if the transaction is valid for inclusion in the block at its index, regardless of how it terminates its execution the referenced state should be in the BAL

**jwasinger** 13:57
actually wait... the state is reverted upon failure

**jwasinger** 13:58
Any storage/account reads would still be in the BAL and the tx sender fee payment to coinbase.  That's all.

**raxhvl** 14:00
We should make this explicit in the specs <@792404665068158998>

**raxhvl** 14:04
Agree for coinbase (state change) . What is the rationale behind adding reads / touched accounts in BAL?

**nero_eth** 14:15
what do you mean exactly, could you elaborate?

**nero_eth** 14:16
there is a point on exceptional halts in the eip

**nero_eth** 14:18
Or something like "if a call reverts, record the addresses and storage keys as if they were read"

**raxhvl** 14:21
Alice calls a `Contract` which does an `SLOAD(0x01)`, checks `BALANCE` for another account say Bob,  does `SSTORE(0x02,0x03)` and aborts via `REVERT` / `INVALID`. 

Will BAL include
1. `Contract`  in `account_changes`?
  1. If so will it contain the storage read / write?
2. `Bob`  in `account_changes`?

**nero_eth** 14:22
1) yes
1.1) will contain 2 reads ( 0x01, 0x02)
2) yes

**nero_eth** 14:23
Great scenario! We should definitely have that covered in the test

**nero_eth** 14:24
One could argue we have it in the EIP already:
```
Accessed but unchanged: Include the address with empty changes (e.g., targets of EXTCODEHASH, EXTCODESIZE, BALANCE, STATICCALL, etc.).
```

**nero_eth** 14:24
But will make it more explicit!

**terencechain** 23:42
👋  if you can share the config, i can quickly debug and make it work on my end, shouldn't take too long


### 2025-09-20

**jih2nn** 05:56
👋  if you can share the config, i can


### 2025-09-22

**jwasinger** 05:44
So I have some bad news about the Geth benchmarks 🫠 :

Geth has this component called a "state prefetcher" whose role was, on import of block N in a range of blocks, to speculatively execute N+1 with the parent state of N, concurrently to *actually* executing N.  The point is to try to  warm as much relevant state as possible so that when we go to to actually execute N+1, serial EVM execution won't get totally bottlenecked on state reading.

So clearly, to measure the client performance executing blocks at the tip of the chain, this optimization was irrelevant, because we cannot know the head+1 block at the time we are importing head.

My benchmarks have all been based on bulk-importing a range of blocks and explicitly disabling the state prefetcher, so that the performance reflects the execution of blocks at the tip of the chain.

**however**...  somewhat recently the state prefetcher was changed.  Instead of speculatively executing one block ahead, it now speculatively executes the current block's transactions *in parallel* to the actual serial consensus transaction execution.

So the state prefetcher is now used for speeding up execution of blocks at the tip of the chain.

Unfortunately for BALs, the speedup of my BAL branch vs a baseline geth with the state prefetcher enabled is about 15% right now 🙃 

Still, it's probable that Geth can realize substantial performance improvements with BALs, but we need to figure out how to improve the state root update time.

**nero_eth** 05:58
have you double-checked with the simulations of @popopopanda (Po from Ethstorage/Quarkchain)? 
Also note, you're talking about average cases here. For worst cases, the BALs will give every client that implements parallel execution an 8x improvements in execution time (assuming 8 transactions consuming all gas available).

**nero_eth** 05:59
Are the percentage only for execution? What about IO and state root calculation?

**jwasinger** 06:00
By performance, I meant total block processing speed

**jwasinger** 06:02
Yeah, we are in contact.  I will need to try and reproduce their results locally, because they've reported better perf than I am seeing now

**nero_eth** 06:07
Which optimizations does our branch support right now? Do you do state root calc in parallel to execution?

**jwasinger** 06:07
yes

**jwasinger** 08:01
I've been trying to run a local devnet, the lodestar validator clients don't seem to be doing anything.  Just get a lot of this in the logs:

`warn: Node is syncing slot=40165, headSlot=0, syncDistance=40165`

**jwasinger** 08:02
and this, one time (with a stack-trace, which I've omitted):
```
Sep-22 07:47:32.481[]                error: Failed to receive head event - Internal Server Error                                                                                                                    
Error: Internal Server Error
```

**parithosh** 11:08
I dont think Lodestar is meant to work with BALs yet. <@845691100072509460> is getting a config ready with prysm that you can use with your own geth image. Also the slot being down there seems wrong, local devnet won't be at slot 40k usually.

**nero_eth** 11:10
<@586161934425128960> also implemented it

**nero_eth** 11:10
cc <@199561711278227457>

**nero_eth** 11:12
There're two CL clients now that we can use for testing.

**barnabasbusa** 11:12
<@199561711278227457> can we move this and epbs channel into the `testing`  section?

**pk910** 11:12
I've saw your branch 🙂 looks really great 🔥 
Quick question: Do you already have a branch of go-eth2-client with the bals type changes?

**barnabasbusa** 11:12
<@427903869226582018> what config are you using?

**nero_eth** 11:13
Cool!
An no, I haven't.

**pk910** 11:13
I'll gonna start one then 🙂

**nero_eth** 11:16
Thanks!

**jwasinger** 11:22
the one here: https://github.com/jihoonsong/local-devnet-bals

Although my local branch wasn't pulled after the prysm addition

**jih2nn** 12:21
Not sure what caused it but this is a config with the latest images: https://github.com/jihoonsong/local-devnet-bals/blob/main/kurtosis.config.registry.yaml

When running it, at the first Gloas slot, it will produce this error:
```
[cl-1-lodestar-geth] Sep-22 11:39:08.070[api]              warn: Engine failed to produce the block slot=32, parentSlot=31, parentBlockRoot=0xadfd545630bee9f776e33de61752fa6213f3b8d014cb3682d7e6b230fdbf2541, fork=gloas, builderSelection=executiononly, isBuilderEnabled=false, isEngineEnabled=true, strictFeeRecipientCheck=false, builderBoostFactor=0, durationMs=9 - JSON RPC error: Unsupported fork, engine_getPayloadV6
[cl-1-lodestar-geth] Error: JSON RPC error: Unsupported fork, engine_getPayloadV6
[cl-1-lodestar-geth]     at parseRpcResponse (file:///usr/app/packages/beacon-node/src/eth1/provider/jsonRpcHttpClient.ts:317:11)
[cl-1-lodestar-geth]     at file:///usr/app/packages/beacon-node/src/eth1/provider/jsonRpcHttpClient.ts:173:14
```
This is because Lodestar sends `params.Timestamp` in Osaka at the last slot of Osaka, making Geth returns payload ID made of PayloadVersion 3, and then Lodestar uses `getPayloadV6` at the first slot of Gloas while Geth's `getPayloadV6` requires Payload ID built based on PayloadVersion 4. Not sure what would be an elegant solution for this.

**jih2nn** 12:21
FYI, Terence will be working on Prysm today or tomorrow. You can check the latest update [here](https://discord.com/channels/595666850260713488/1418744006166319104). But if other stuff struck him, I can help make it ready.

**jwasinger** 12:50
gotcha, okay!  I'm actually fairly busy for the time being with trying to speed up the Geth impl and investigate the performance of the EthStorage team's Geth BAL PoC.

**jih2nn** 13:00
No worries! Then let me think about this one in the meantime. Always happy to help :)

**pk910** 14:00
It looks like the BAL devnets are using "gloas" as fork identifier, is that right?

**jih2nn** 14:00
Yes

**pk910** 14:01
but the changeset to the types is eip7928 only, right?  so without other gloas changes
https://github.com/ethereum/consensus-specs/blob/master/specs/_features/eip7928/beacon-chain.md

**jih2nn** 14:05
Yes it's basically no-op but fork transition. No ePBS, just fork transition

**jih2nn** 14:05
Do you prefer to use eip7928 custom fork?

**pk910** 14:06
all good 🙂  just preparing go-eth2-client & picking up the dora branch 🙂
https://github.com/attestantio/go-eth2-client/pull/268

**parithosh** 14:06
^ yeah lets keep it as gloas, its just more work to support custom forks and then spend time rebasing it later on when we already know these features are gonna be shipped together. esp when they are so nicely separated between EL and CL.

**jih2nn** 14:08
Sounds great, thank you guys!

**pk910** 15:03
a BAL compatible dora image should be available at `ethpandaops/dora:eip7928-support` now
but haven't been able to test it yet as the geth-lodestar pair linked in the example config gets stuck at fork transition 😄

**terencechain** 22:22
using <@845691100072509460> 's kurtosis config, prysm calling geth at the first slot of Gloas `getPayloadV6`, I got: 
```
[el-1-geth-prysm] WARN [09-22|22:16:07.073] Served engine_getPayloadV6               conn=172.16.168.13:48060 reqid=136 duration="26.958µs" err="Unsupported fork"
```
has anyone ran into this? perhaps we need to update the genesis file?


### 2025-09-23

**jih2nn** 01:38
That's probably where we are at. Could you update the Prysm branch? Let me try interop between Prysm and Lodestar

**terencechain** 03:12
tip of `bal-devnet-0`

**parithosh** 07:02
If there’s working kurtosis configs, can someone share it here so we pin it and create a bal-devnet-0 spec file?

**jih2nn** 08:14
We don't have working clients ready yet. Do you mean some Kurtosis config that people can iterate?

**parithosh** 08:15
ah got it, yeah once some combo is working it'd be nice to pin the kurtosis config so people can work on expanding that list

**nero_eth** 08:33
## EIP-7928 Breakout Call happening tomorrow, Wednesday 14:00 UTC:
https://github.com/ethereum/pm/issues/1738

Agenda includes:
* Recent spec updates
* BAL hash vs. BAL root
* Client updates and updates on the local devnet

**matkt0** 12:53
<@845691100072509460> wanted to try to run kurtosis but I have

 --- at /home/circleci/project/container-engine-lib/lib/backend_impls/docker/docker_manager/docker_manager.go:2448 (pullImage) ---
Caused by: Error response from daemon: manifest for jihoonsg/lodestar-eip7928:latest not found: manifest unknown: manifest unknown

**jih2nn** 13:00
You need to build Lodestar image yourself or you could use this one: https://github.com/jihoonsong/local-devnet-bals/blob/main/kurtosis.config.registry.yaml

**barnabasbusa** 13:00
we can add it to the autobuilder

**matkt0** 13:01
ah Ok I think I was not using the right one

**jih2nn** 13:03
That sounds great, could you add these three?

Prysm: https://github.com/OffchainLabs/prysm/tree/bal-devnet-0
Lodestar: https://github.com/ChainSafe/lodestar/tree/bal-devnet-0
Geth: https://github.com/jwasinger/go-ethereum/tree/bal-execution

**barnabasbusa** 13:04
<@577788234810130432> is on it

**nflaig** 13:06
you can replace the image with `ethpandaops/lodestar:bal-devnet-0-c16d7c5`, I triggered that build last week manually

**jih2nn** 13:08
Done! Perhaps we could use just one tag per client after having the autobuilder ready

**barnabasbusa** 13:20
https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/17946904783/job/51035570479#step:4:3003

**barnabasbusa** 13:20
prysm image not building

**jih2nn** 13:26
Oh right, `testnet_hoodi_config.go` is missing one import. Actually I was working on it along with other bug fixes. I'll open a PR later today. In the meantime, could you just target the autobuilder to the branch?

**barnabasbusa** 13:27
its building the branch

**barnabasbusa** 13:27
https://github.com/OffchainLabs/prysm/tree/bal-devnet-0

**barnabasbusa** 13:27
this one

**jih2nn** 13:28
Nice! It will be fixed soon

**nero_eth** 14:38
I had an issue with a placeholder variable in dora. Fixing it right now.

**nero_eth** 15:06
Fixed here:
https://github.com/ethpandaops/dora/pull/486
cc <@808969530608451584>

**pk910** 15:11
why do we need to fetch the block access list from the EL? it should be included in the beacon block, right?

**nero_eth** 15:25
You're right, happy to go with that. For me, that was the easiest thing to make it work locally but happy to revert.
Did it work earlier for you?

**nero_eth** 16:14
I fixed some smaller things in the specs these days, bugs that were correct in the EIP but not in the execution-specs. 
Still, there's one thing that was not specified enough in the EIP, self-destructs within the same transaction.

Those deleted accounts are included in the BAL with nonce = 0 and balance = 0. This is the signal for a in-transaction self destruct. 
PR here:
https://github.com/ethereum/EIPs/pull/10383

**jwasinger** 19:06
why does the in-transaction selfdestruct need to be recorded in the BAL at all?  it's not needed for parallel execution

**nero_eth** 19:10
We need a way to signal that an account should be deleted


### 2025-09-24

**jwasinger** 04:41
isn't this the case where it was created in the same transaction?

**jwasinger** 04:45
if so, its existence is only relevant within the transaction that created/destroyed it.  The other txs don't care because the state of the account is the same before/after the tx:  it might as well have never have existed from their perspective.

**nero_eth** 06:44
right yeah, this only concerns same-transaction self-destructs. We would need the address that is self destructed in the BAL anyway (the minimum would be to include it without any `changes`. But it makes sense to also have nonce=0 in the BAL as this is what actually happens in the state

**jwasinger** 06:44
but the nonce isn't changed

**jwasinger** 06:45
I can see that having it present like this is a signal that the account has been self-destructed, but I'm trying to understand why signalling that is useful

**nero_eth** 06:45
but you wouldn't know if it's a selfdestructed contract or one with empty bytecode

**nero_eth** 06:45
for that the nonce helps

**jwasinger** 06:46
you're talking about distinguishing between an account that is non-existent (but read) vs one that is created and self-destructed right?  that's why the nonce is there?

**nero_eth** 06:47
contract where the byte code is 0x (empty) vs one that is self-destructed in the same transaction

**nero_eth** 06:48
if you deploy a contract with empty bytecode, you get nonce=1 at the deployed account. If you see the same but with nonce=0, you know it's a self-destruct

**jwasinger** 06:50
why does the fact that it's a self-destruct need to be explicitly signalled?

**jwasinger** 06:50
we don't care the reason why there was no state change in the target account.

**jwasinger** 06:51
and it's also inconsistent.  entries for the account fields reported in the BAL correspond to state changes (other than where they are explicitly for storage reads)

**jwasinger** 06:53
I mean this for the purpose of block execution

**nero_eth** 06:54
Yeah I see that argument too. I don't have a strong opinion on it. I'm also fine with having those accounts (and the self-destruct targets) on the BAL with no changes recorded

**nero_eth** 06:56
We won't be able to tell which transactions were in-transaction self destructs but we may not need that info to begin with.

**jwasinger** 07:02
Yeah, I lean towards not explicitly signalling the in-tx-selfdestructs in this case.

btw, unrelated but <@402853454126776320> brought up a good point the other day:  if we commit to the post-state storage root for accounts in the BAL, we can completely parallelize the account trie and storage trie hashing.  Whereas now, we need to wait for all the storage tries to be hashed before proceeding to the account trie hashing.

We can ofc parallelize the fetching of the intermediate nodes that will be needed as input for the hashing.  But the actual hashing computation would have to be somewhat sequential.

I don't have any numbers for how much of a speedup this would possibly give, but just throwing it out there as something we can keep under consideration.

**nero_eth** 07:03
Iiuc, this would require a single 32 byte root per account in the BAL?

**jwasinger** 07:03
yes.  but only if the storage was modified

**nero_eth** 07:05
Re the self destruct:
Let's discuss this on todays breakout call, which will have many interesting topics it seems:
* bal hash vs bal root
* self-destruct
* adding account storage roots as a potential speed-up(?)

**nero_eth** 07:07
## EIP-7928 Breakout call happening today <t:1758722400:F>
https://github.com/ethereum/pm/issues/1738

**garyrong** 07:40
Let's try to optimize it at the engineering level first, parallelizing the storage trie hashing and account trie hashing as much as possible.

I guess it should be sufficient for us

**raxhvl** 09:01
Q: Are calls to precompiles tracked by BAL? Specs doesn't address this

**jwasinger** 09:34
no because precompiles aren't contracts and don't have persistent state.

**jwasinger** 09:34
but e.g. if you send value to a precompile via `SENDALL`, then it would be tracked.  calls to the precompiles will revert if not static-called iirc

**jwasinger** 09:36
I think it's worth speccing tho, and also stating that the target of a call to a precompiled contract isn't considered an account read in the BAL

**matkt0** 11:23
I agree with Jared for the moment I don't understand why we need to have the selfdestruct contract in the BAL . I feel this field will be never used

**matkt0** 11:28
+1 for the storate root of the modified contract in BAL. If we can optimize the state root computation thanks to that I think we should add it. for the moment this is the biggest part of the block processing

**nero_eth** 12:27
Will specify precompiles in the EIP - good poing 🙂

**nero_eth** 14:01
BAL Breakout happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**m0_ox** 17:00
For client teams, I'd like to get the updates to same-transaction self-destruct in the next EEST `bal` test release so we will cut a new release when the changes discussed on the call today are in and updated on the test side. Likely possible by tomorrow.


### 2025-09-25

**jih2nn** 05:18
I've been working on interops and happy to share what I've found so far.

**jih2nn** 05:18
I've opened a PR to Prysm that makes it interop with Geth. With a version of Geth that doesn't check payload version, now Prysm and Lodestar are on the same page. (They both complain BALs are not returned, which would be addressed soon.)

Here is the PR: https://github.com/OffchainLabs/prysm/pull/15747

**jih2nn** 05:20
For testing purpose, I've created an ad-hoc version of Geth that returns empty BALs and don't use BALs during block processing. Here is the code and Docker image: 

- Code: https://github.com/jihoonsong/go-ethereum/commit/c026a8cf877888c4b0633f93f5a2725cbe06667e
- Image: `jihoonsg/geth-eip7928:bals-off`

Running Lodestar with this Geth version, it seems chain makes progress but Dora showed some problem:

```
[dora] time="2025-09-24T21:10:12Z" level=error msg="failed processing head 32 (0xc9816ed66f7c3d0692c84093b7c54ae328cd4ffda9d81efb5d8bd2a18334619d): unhandled block version gloas" client=1-geth-lodestar service=cl-indexer
[dora] time="2025-09-24T21:10:12Z" level=error msg="failed processing block 32 (0xc9816ed66f7c3d0692c84093b7c54ae328cd4ffda9d81efb5d8bd2a18334619d): unhandled block version gloas" client=1-geth-lodestar service=cl-indexer
[dora] time="2025-09-24T21:10:25Z" level=warning msg="error while building db blocks: block body not found: 32" service=cl-indexer
```

To reproduce, please use this config: https://github.com/jihoonsong/local-devnet-bals/blob/main/kurtosis.config.lodestar.yaml  cc <@792404665068158998> <@808969530608451584>

**jih2nn** 05:20
FYI, Prysm doesn't work well with this Geth version yet. It's related to some Gloas boilerplate issue. This config is good for reproduction: https://github.com/jihoonsong/local-devnet-bals/blob/main/kurtosis.config.prysm.yaml

**jih2nn** 05:21
By the way, how can I run the auto builder?

**jih2nn** 05:22
Hope this useful!  I'll be working on the payload versioning issue around fork boundary. Maybe I could update Geth to return BALs afterward, if <@427903869226582018> doesn't mind and is busy with the performance benchmark

**jwasinger** 05:23
is the payload versioning issue only present in lodestar?

**jwasinger** 05:23
What does "update geth to return BALs" mean here?

**jih2nn** 05:25
Nope it's for all CLs becase of the reason I shared the other day

**jih2nn** 05:25
It doesn't return BALs. Kindly reminder https://discord.com/channels/595666850260713488/1364000387195076608/1418507686302978241

**jwasinger** 05:32
so I've pushed a change to `bal-execution` branch embed the BALs in the payload executable data.  Pls ping when there is a working CL image and I will try it out.

**jih2nn** 05:34
Lodestar image is good: ethpandaops/lodestar:bal-devnet-0-c16d7c5

**jwasinger** 05:39
hmmm that's one that I've been seeing an issue with the payload version mismatch though

**jwasinger** 05:40
ah okay, so it should work for the first 32 blocks iiuc

**jwasinger** 05:40
the fulu fork is active first epoch (so is amsterdam?) and then gloas activates and something breaks

**jwasinger** 05:41
and that is expected at this point because you are looking into the issue currently

**jih2nn** 05:42
Exactly. If you want to test out other parts in the meantime, you could just comment out the version checking code. Something like this: https://github.com/jihoonsong/go-ethereum/commit/c026a8cf877888c4b0633f93f5a2725cbe06667e#diff-96840e4882901b94cef9f51a992a44e64df659335ff13dd011be8c1ffa097135R494-R496

**barnabasbusa** 05:55
It gets scheduled every hour as a cron

**barnabasbusa** 05:55
if you need to trigger an additional build, you can do with https://discord.com/channels/595666850260713488/892088344438255616/1359822239087722598

**nero_eth** 05:58
As discussed on yesterday's breakout call (#3), here's the PR updating the EIP to describe the self-destruct logic we agreed on:
https://github.com/ethereum/EIPs/pull/10393

And here's the EL specs implementation:
https://github.com/fselmo/execution-specs/pull/10

**jwasinger** 07:44
actually, amsterdam is apparently delayed at the start. I guess this is what `genesis_delay: 20` refers to in the conf

**jih2nn** 09:14
umm... could you elaborate? I believe `genesis_delay` is to ensure all clients are initialized and ready before starting a chain

**nero_eth** 09:17
As discussed on yesterday's breakout call (#3), here's the PR updating the EIP to include info on precompiles:
https://github.com/ethereum/EIPs/pull/10399

**parithosh** 10:09
<@845691100072509460> can you post a full config here so we can pin it along with the specs sheet? cc <@577788234810130432> for updating the specs sheet

**jwasinger** 10:10
The amsterdam fork timestamp in the EL genesis is delayed.  it is not activated on the first block

**jwasinger** 10:10
at least this is what my logging output from the miner would indicate

**jwasinger** 10:11
actually, it's corroborated by the genesis config

**jwasinger** 10:11
anyhow, I guess Geth is not mining blocks with access lists even if amsterdam has passed...  Trying to get this fixed

**jih2nn** 10:12
Which config are you referring to? Pinning configs sounds good but can people update it easily? I think it will be changed quite often as we're in active development phase

**jwasinger** 10:12
The EL genesis that is (presumably) generated by kurtosis

**parithosh** 10:12
should we just pin the spec sheet then? so it can be constantly updated?

**jwasinger** 10:12
I'm using your repo

**jih2nn** 10:12
What's the spec sheet..?

**jwasinger** 10:13
oh, you're not replying to me. nvm 😄

**jih2nn** 10:13
Well, it starts with Fulu. So it's expected behavior that it starts with Fulu timestamp?

**parithosh** 10:14
https://notes.ethereum.org/@ethpandaops/bal-devnet-0

**jwasinger** 10:16
Yeah, right.  Okay, I get it now

**jih2nn** 10:17
Oh this is nice. Can I have a permission to edit? I can help make them stay up-to-date

**parithosh** 10:25
any signed in user to notes.ethereum.org can edit it 🙂
check with devops to get the account working

**jih2nn** 10:27
bal-devnet-0 spec - HackMD

**jwasinger** 17:51
I fixed an issue where Geth was producing empty BALs in mined payloads.  It should work now without having to specify the `--experimentalbal` flag.


### 2025-09-26

**nero_eth** 06:59
Quick update on the self-destruct tracking in the specs:

It was quite a headache to get to a clean implementation. There are multiple scenarios that we should have test cases to:

* Account has pre-balance of 0, deployment -> selfdestruct = no post-balance in BAL
* Account has pre-balance of 0, deployment -> fund account ->selfdestruct = no post-balance in BAL
* Account has a pre-balance of > 0, deployment -> self-destruct = post-balance of 0 in BAL

This is the latest now:
https://github.com/fselmo/execution-specs/pull/10

**jwasinger** 07:00
> Account has a pre-balance of > 0, deployment -> self-destruct = post-balance of 0 in BAL

~~Why?  there is no balance change~~ edit: I misread it.  I agree with the cases you've laid out

**raxhvl** 10:06
Think there will some interesting edge case wrt how clients handle account reads internally for BAL since they are implementation dependent even if it doesn't impact the end state of tx.

In effect, BAL will force to clients sync on reads now too, not just writes like before.

 Dumping some scenarios for feedback here.

**raxhvl** 10:08
🔍 BAL MUST NOT include target of a 7702 delegation (since the account need not be loaded for the delegation to be created.

Toni just clarified this here: https://github.com/ethereum/EIPs/pull/10434

**raxhvl** 10:10
🔍  Do you forsee accounts from the preloader leaking into BAL read somehow? <@402853454126776320> ? Not sure if they share the same logging/tracking mechanism

**raxhvl** 10:19
🔍 BAL MUST include Authority as an account read for an invalid 7702 Authoriztion  even if the authorization is invalid (because of nonce read)? TBD

**nero_eth** 11:03
Thanks for the summary! 100% agree, clients will have to carefully handle edge cases, and some might require additional logic in some clients while others are fine.
Having tests about every scenario possible becomes super important.
In theory, we should have tests (not bal specific) around all the scenarios possible, so, such bugs will become obvious early on, when failing interop, but even better to iron them our with BAL tests!

**jwasinger** 11:05
we don't "preload accounts" so no it won't

**jwasinger** 11:06
but yeah, I think  overall that it's a huge amount of scary edge-cases that are opened up by reads

**jwasinger** 11:06
or at least, seems like it could turn out that way as we further explore undefined edge-cases in the spec

**nero_eth** 11:09
I think we're quite far when it comes to edge cases and have now dealt with all the endbosses: self destructs in same transaction, system contracts, precompiles, excetional halts, account deletion, etc. I'm confident that with comprehensive tests, we'll make it work. 
But yeah, you're totally right that reads add additional complexity

**nero_eth** 11:10
Just as a heads-up, Jason published the Preconf <> BALs piece on ethresearch:
https://ethresear.ch/t/bals-for-proposer-commitments/23095

**nero_eth** 11:29
In the specs we do access the state trie for validation:
```
get_account(state, authority)
    -> get_account_optional(state, address)
      -> trie_get(state._main_trie, address)  # Line 198
```

**jwasinger** 11:30
that's for the authority.  the existence of the target is not checked.

**nero_eth** 11:32
Right yeah, the target is not included, only if it is then actually accesses

**nero_eth** 11:32
This is quite clear now in the eip

**draganrakita** 14:05
My guideline about what needs to be inside BAL is if BAL will have all info (or at least all slot keys) for me to execute this tx.

**garyrong** 14:36
BAL construction should be made through the chain processing, rather than the pre-fetcher. I don't think it matters whether the prefetcher is enabled or not, it's just for accelerating.

**nero_eth** 17:24
What would you say about an invalid 7702 delegation. Do you first load nonce and code of that account or first validate signature. This might affect if the authority lands on the BAL or not. In the specs, we load nonce and code first, for example.

**draganrakita** 17:45
You need to recover signature to get to the address of the account.

**draganrakita** 17:45
how do you do it in diferent order?

**raxhvl** 17:45
Aah right since address is derived from ecrecover

**nero_eth** 17:49
True yeah, this one is clear.

**draganrakita** 19:59
For eip7702 edge case, chain id check is done before loading as we can do it before.

**jih2nn** 20:09
We're getting closer to the first interop. Terence and I made Prysm work yesterday. And today, I've opened a PR that makes communication between Prysm, Lodestar and Geth work. Please have a look into this PR: https://github.com/jwasinger/go-ethereum/pull/17

After having the code change, the following error will occur. It looks like some BALs logic subsequent to `NewPayloadV5` requires careful examination. Here is the log. cc <@427903869226582018> 

```
[el-1-geth-prysm] ########## BAD BLOCK #########
[el-1-geth-prysm] Block: 32 (0xfba1159335316efde30f6a0ee5b3cddb6d924bfba8a403812daac83efdf198de)
[el-1-geth-prysm] Error: BAL contained account e8427f8325f7e8a7124a9b12ae1b85a569de27e4 which wasn't present in computed state diff
[el-1-geth-prysm] Platform: geth v1.16.2-0.20250925164202-a1918f0ef3b0+dirty go1.24.7 arm64 linux
[el-1-geth-prysm] VCS: a1918f0e-20250925
[el-1-geth-prysm] Chain config: &params.ChainConfig{ChainID:3151908, HomesteadBlock:0, DAOForkBlock:<nil>, DAOForkSupport:false, EIP150Block:0, EIP155Block:0, EIP158Block:0, ByzantiumBlock:0, ConstantinopleBlock:0, PetersburgBlock:0, IstanbulBlock:0, MuirGlacierBlock:<nil>, BerlinBlock:0, LondonBlock:0, ArrowGlacierBlock:<nil>, GrayGlacierBlock:<nil>, MergeNetsplitBlock:0, ShanghaiTime:(*uint64)(0x40004a75e0), CancunTime:(*uint64)(0x40004a75e8), PragueTime:(*uint64)(0x40004a75f0), OsakaTime:(*uint64)(0x40004a75f8), AmsterdamTime:(*uint64)(0x40004a7600), VerkleTime:(*uint64)(nil), BPO1Time:(*uint64)(nil), BPO2Time:(*uint64)(nil), BPO3Time:(*uint64)(nil), BPO4Time:(*uint64)(nil), BPO5Time:(*uint64)(nil), TerminalTotalDifficulty:0, DepositContractAddress:0x00000000219ab540356cBB839Cbe05303d7705Fa, EnableVerkleAtGenesis:false, Ethash:(*params.EthashConfig)(nil), Clique:(*params.CliqueConfig)(nil), BlobScheduleConfig:(*params.BlobScheduleConfig)(0x4000df3ea0)}
[el-1-geth-prysm] Receipts: 
[el-1-geth-prysm] ##############################
```

**jih2nn** 20:10
After the PR is merged and the autobuilder does it work, this config will be all we need.

```
participants:
  - el_type: geth
    el_image: ethpandaops/geth:jwasinger-bal-execution
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:bal-devnet-0-b7cdde2
  - el_type: geth
    el_image: ethpandaops/geth:jwasinger-bal-execution
    cl_type: prysm
    cl_image: ethpandaops/prysm-beacon-chain:bal-devnet-0
    vc_type: prysm
    vc_image: ethpandaops/prysm-validator:bal-devnet-0
    count: 2
network_params:
  genesis_delay: 20
  fulu_fork_epoch: 0
  gloas_fork_epoch: 1
  perfect_peerdas_enabled: true
  seconds_per_slot: 6
  num_validator_keys_per_node: 32
snooper_enabled: true
dora_params:
  image: ethpandaops/dora:eip7928-support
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
```
I've opened a PR that adds this .norun config to ethereum-package: https://github.com/ethpandaops/ethereum-package/pull/1197 Please have a look when you have some time cc <@199561711278227457>

**jih2nn** 20:13
By the way, this [PR](https://github.com/jwasinger/go-ethereum/pull/17) fixes the payload version issue. It was nothing to do with Lodestar, I was mistaken. cc <@586161934425128960> 

At the last slot of Fulu, when calling ForkchoiceUpdated to build a block for slot N, both Prysm and Lodestar set `params.timestamp` to the start time of slot N, i.e., it's within Gloas. So Geth returns `PayloadV4`, which `GetPayloadV6` accepts, and it just works. It was the same when we transitioned into Deneb.

**nflaig** 20:52
right, it should be timestamp of slot N (the slot we prepare), since we calculate it based on slot of pre state

**jih2nn** 20:56
Yes, in the code, it sets `prepareSlot = clockSlot + 1`, which I believe clockSlot represents current slot

**nflaig** 21:24
I merged in some fulu related fixes and build another image `ethpandaops/lodestar:bal-devnet-0-b7cdde2`, non critical but might be better to use latest image


### 2025-09-27

**raxhvl** 05:31
Added https://github.com/ethereum/execution-spec-tests/pull/2212/commits/13eaf467154d000241119b30003d438abe62ba3e


### 2025-09-29

**raxhvl** 09:32
❓ If a contract reads / write to storage before `SELFDESTRUCT`  would `storage_changes` and `storage_reads` be still be empty? 

Example:

```py
[00]    PUSH1    01
[02]    SLOAD    
[03]    PUSH1    42
[05]    PUSH1    02
[07]    SSTORE    
[08]    PUSH20    8a0a19589531694250d570040a0c4b74576919b8
[1d]    SELFDESTRUCT    
```

**nero_eth** 09:47
From the EIP:
```
SELFDESTRUCT (in-transaction): Accounts destroyed within a transaction MUST be included in AccountChanges without balance, nonce or code changes. Storage keys within the self-destructed contracts that were modified or read **MUST** be included as a `storage_read`.
```

**nero_eth** 09:49
If a contract is self-destructed, then the storage/state changes (expect balance) within THIS contract are deleted from the BAL.
If the state of a different accoutn was modified then it's included as usual

**nero_eth** 09:50
I will further clarify the case on balance changes though. Thans for bringing this up!

**raxhvl** 09:56
> SELFDESTRUCT (in-transaction): Accounts destroyed within a transaction MUST be included in AccountChanges without balance, nonce or code changes.

What if the target of in-tx `SELFDESTRUCT`  before the self-destruct tx?  happens to have balance. Say the target of `CREATE2` , then it should have `balance_changes pre -> 0` right?

**nero_eth** 09:58
yeah this was addressed in this PR

**qu0b** 10:59
The shared config above is not working for me. I'm getting:

```
[cl-2-prysm-geth] [2025-09-29 10:50:55.05] ERROR rpc/validator: Finished building block error=rpc error: code = Internal desc = Could not get local payload: could not get cached payload from execution client: Unsupported fork sinceSlotStartTime=59.733983ms slot=34 validator=57
```

None of the nodes are successfully propsing blocks

**jih2nn** 11:05
We need this PR in to reproduce what I described above: https://github.com/jwasinger/go-ethereum/pull/17

In the meantime, you can build a Geth image based on that PR, if you will

**jwasinger** 11:12
I merged the PR

**jwasinger** 11:13
I'm not a fan of the json representation for BAL being a hex string by default (I like to print my BALs as json objs for debugging), so I had previously reverted that change.  But if it's a blocker on the devnet, it can be fixed later on.

**qu0b** 12:36
The image is now updated and i'm also getting the bad block errors. Should we hold off on merging the ethereum-package PR until this is resolved or is that a blocker for you?

**jih2nn** 12:52
Getting the bad block error is where we're at: https://discord.com/channels/595666850260713488/1364000387195076608/1421227088756867326 The ethereum-package PR is not a blocker here.

**jih2nn** 12:53
FYI, I opened the ethereum-package PR because Geth image reference will stay the same even after we fix it.

**jwasinger** 12:58
Yeah, I have seen the message about the issue with the bad block error.  I am going to look into it after I make more progress on getting some of the BAL changes merged in Geth.

**matkt0** 14:50
<@199561711278227457> I think we will be able to share a besu image for Besu for devnet0 this week. <@465903001156976682> had a branch that we tested in a local testnet with Geth for the moment it's ok. Will do more tests and share it soon

**raxhvl** 17:54
🧪  Testing BAL

**m0_ox** 21:57
🧪 ⚽  We have a new EEST release for the latest EIP-7928 test vectors: [bal@v1.1.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.1.0). This includes a few edge cases with self-destruct, some call / delegated call tests, account access tests, and beneficiary fee tracking.

Please give these a run and post any friction points or related questions in here.


### 2025-09-30

**qu0b** 07:59
<https://notes.ethereum.org/@ethpandaops/bal-devnet-0> updated 🙂

**raxhvl** 17:22
Geth is now passing 10/12 tests 🎉
[attachment: image.png]

**m0_ox** 18:01
To dive into the parametrized cases more, there are `31` tests total and Geth is passing all but `3` tests for `consume rlp`, which is the more straightforward implementation check.

- Failing `test_bal_block_rewards` test (beneficiary fee tracking)
- Failing 2/4 `test_bal_self_destruct` tests (both test cases where `same_tx` is `True` -- very edge case and was only just spec'd last week)

`consume engine` really only fails the 3 above as well but also all invalid tests because the exception mapper isn't set up to match appropriately yet. This is just the wrong exception mapping, not an implementation issue (more of a chore once implementation is closer to being stable).


### 2025-10-01

**lukaszrozmej** 08:13
How much effort would be to switch from Hash->Root? If not much I would say do it now.

**jwasinger** 09:52
computing the root alone feels like it would be an easy change.  We already do it with the receipts.

I guess it's mostly a question of the key format/ordering.  Would be nice if we could keep the same access list encoding format as we do currently and the key ordering of the trie would reflect the way data is ordered right now.

**jwasinger** 12:14
test-case idea(s).  variations of the following:  set some state value and then modify it again to the same value as it had before the current transaction.  Test this with various account fields and storage slots.

Have another variant of this test where by the end of the transaction, the entire account becomes unmutated.  The account should be included in the BAL as a read (?)

**matkt0** 12:17
maybe also generate BAL for all existing tests when possible and check BAL instead of just creating new tests

**jwasinger** 12:17
the case I'm talking about  (probably) isn't covered in the existing spec tests even if they were to be converted

**jwasinger** 12:18
but yes, I've also requested the existing tests to be converted to BAL format.  I've been doing that locally already to test changes to Geth

**jwasinger** 12:18
tbf, it's not a trivial undertaking to do this and ensure the resulting tests are correct.

**jwasinger** 12:19
also a lot of the  legacy tests are extremely hard to understand and have no documentation

**matkt0** 12:21
I just remembered this one. 😅  https://github.com/ethereum/execution-spec-tests/blob/4215632e8f9bb8bb97839e6d39d7877ce9213b9f/tests/static/state_tests/stSystemOperationsTest/extcodecopyFiller.json#L4

**jwasinger** 12:25
yeah,  https://github.com/ethereum/tests has plenty of that

**raxhvl** 12:39
We have covered that for balance and storage.

Nonce and code cannot have the same pre and post value. Does this cover what you have in mind?
[attachment: image.png]
[attachment: image.png]

**jwasinger** 12:40
nice!  would be cool to expand that to have a case where the entire account is a no-op mutation, and recorded as a read

**raxhvl** 12:43
There is also a no-op adjacent case using evm revert / invalid that we previously descussed 

We are currently reviewing the PR https://github.com/ethereum/execution-spec-tests/pull/2178
[attachment: image.png]

**raxhvl** 13:05
Added it now: https://github.com/ethereum/execution-spec-tests/pull/2178/commits/97e7edcf6f0b1ac8effd0fa344cb27ecac71cc4b, think that covers it?
[attachment: image.png]


### 2025-10-03

**icree23** 18:11
`test_bal_block_rewards` fails in reth with:
`Error: block base fee mismatch: got 2, expected 7`
Does it pass in any client?

**m0_ox** 20:04
Yes this was brought up here as well: https://discord.com/channels/595666850260713488/1422280358258540584/1423307517932343316

**m0_ox** 20:05
We will make an appropriate fix here.

**m0_ox** 20:36
Fix incoming [here](https://github.com/ethereum/execution-spec-tests/pull/2262/files)

---
edit: merged now, not yet released!

**m0_ox** 20:46
Also what branch of reth is the bals branch? 👀

**m0_ox** 21:44
EIP-7702 question...

EIP-7928 states "Authority addresses that set delegations **MUST** be included with their code changes."

If anything is set wrong during the auth validation, we never get to updating the code or incrementing the nonce... is the address then present in the BAL with no account changes (since we mark the address warm to start the auth validation process)?


### 2025-10-04

**raxhvl** 01:48
If auth fails we obviously dont include code and nonce change.

If nonce is incorrect, authority is still read and hence included.

If chain id is incorrect, the authority is NOT included.

**m0_ox** 02:28
Yes I also think this but at the moment this not explicit. I think it should be explicitly stated as an added sentence in the 7702 section.

**m0_ox** 02:32
I was looking over the 7702 tests you added that were failing and I was looking for the expectation in the EIP. I did not notice the updates to the specs, which do help answer it, and I will review those next. But for implementation clarity I think the EIP should include this.

**raxhvl** 03:01
cc: <@792404665068158998>

**icree23** 04:19
BAL Branch in reth:
https://github.com/Rimeeeeee/reth/tree/bal

**soubhiksmp77** 04:24
Would you please add this to the tracker <@796570016966770688> <@762919002196410400>

**m0_ox** 04:26
We will. Thanks for the update and for flagging the base fee test case 👌🏽

**nero_eth** 07:12
There's this point in the EIP as well as how to handle the delegation indicators:
```
EIP-7702 Delegations: Authority addresses that set delegations MUST be included with their code changes. The delegated-to contract address MUST only be included when actually accessed (e.g., during CALL/DELEGATECALL execution), not when the delegation is initially set. For reset delegations, the authority's code change to empty is recorded.
```

**nero_eth** 07:13
Which scenario would you like to have covered more precisely?

**nero_eth** 07:15
Ah didn't see your message above. So, it's about clarifying the other sentence from slightly above.. I agree. Will fix it

**nero_eth** 07:27
what about this version:

```
- **EIP-7702 Delegations:** Authority addresses that **successfully** set delegations **MUST** be included with their code changes. The delegated-to contract address **MUST** only be included when actually accessed (e.g., during CALL/DELEGATECALL execution), not when the delegation is initially set. For reset delegations, the authority's code change to empty is recorded. **Authority addresses MUST be included with successful `ecrecovery`, even if the delegation fails (e.g. invalid nonce).**
```

**raxhvl** 08:24
The authority address MUST be included with the nonce and code changes after any successful delegation set, reset, or update, and MUST also be included with an empty change set if authorization fails due to an invalid nonce. 

The delegation target MUST NOT be included during delegation creation and MUST be included when loaded as a call target under authority execution.

**nero_eth** 09:04
done here:
https://github.com/ethereum/EIPs/pull/10471

**icree23** 10:33
thanks for the quick fix 🙂
this now works on reth
https://github.com/paradigmxyz/reth/actions/runs/18242939644/job/51947722859?pr=18432

**raxhvl** 16:21
Welcome, Reth 🤝
[attachment: image.png]

**soubhiksmp77** 16:30
tysm for adding reth , that was fast


### 2025-10-06

**qu0b** 07:35
will work continue on this branch then i'll add it to the ethpandaops builds - alternatively which reth branch can we target for the devnet?

**icree23** 08:12
Will work on this branch for now.. you can add it

**nero_eth** 13:30
The execution-api changes for 7928 are now merged:
https://discord.com/channels/595666850260713488/804019759934078987/1424739272245641226
Thanks <@425572898787426305> for reviewing!

**qu0b** 14:32
From the ACDT call: could we have a branch on all the client main repos called `bal-devnet-0` in preparation for devnet-0. This standardisation would make testing significantly easier to automate image building and tooling.

**jwasinger** 14:34
done for Geth

**raxhvl** 17:31
Nethermind has entered the chat!  👀  h/t <@348512261955911691> <@796570016966770688>.  We now have **3 EL clients!** and are ready for `devnet-0`  🎉
[attachment: image.png]

**m0_ox** 17:34
All clients are currently failing the tests for:

```
test_bal_aborted_storage_access[invalid]
test_bal_aborted_storage_access[revert]
```

I believe the tests are correct here since we have an `SLOAD` before the `SSTORE` and subsequent abort opcodes (`REVERT` or `INVALID`) - test ref [here](https://github.com/ethereum/execution-spec-tests/blob/main/tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists.py#L1032). However, let's say this was only an `SSTORE` (no `SLOAD`) with exceptional halt, `SSTORE` still reads the slot for gas calculation. In this case, I would assume that the read slots are still recorded but perhaps we can make this explicit in the EIP. Thoughts <@792404665068158998>?

**parithosh** 17:37
its  local devnet time first 😄

**m0_ox** 18:27
Actually the clarification is necessary for this test as well because `SLOAD` is done on slot `1` but `SSTORE` is for slot `2`, which should read it for gas calculation even though no storage write is done due to exceptional halt. The test expects both slots, `1` and `2`, in the reads. I believe most clients are including only slot `1` from the `SLOAD` (at least this is the case for reth, other client logs are not descriptive enough). I think the test is correct and indeed the slot was read just not written to as per the EIP description here:

> Exceptional halts: Record the final nonce and balance of the sender, and the final balance of the fee recipient after each transaction. State changes from the reverted call are discarded, but all accessed addresses MUST be included. If no changes remain, addresses are included with empty lists; **if storage was read, the corresponding keys MUST appear in storage_reads.**

Perhaps it could still benefit from some more explicit statement but I do think this is clear in the bold sentence here.


### 2025-10-07

**raxhvl** 07:22
<@348512261955911691> <@1094167057190371380> could you guys do this too?

**icree23** 07:25
we just got that https://github.com/paradigmxyz/reth/tree/bal-devnet-0
thanks to <@880461889509941258>

**matkt0** 08:25
https://hub.docker.com/r/matkt/besu/tags?name=24.9.0-54d5e079d
New Besu Image for BAL, passing last tests and syncing with Geth in a local devnet
> - el_type: besu
>     el_image: matkt/besu:24.9.0-54d5e079d-Linux
>     el_extra_params: ["--bonsai-parallel-tx-processing-enabled=false"]

**qu0b** 09:17
could we get this on a `bal-devent-0` branch on the main repo?

**qu0b** 11:10
can't run this is built for arm 🙁

**nero_eth** 11:24
### **EIP-7928 Breakout #4** call is tomorrow — [Oct 8, 2025, 14:00 UTC](https://github.com/ethereum/EIPs/issues/1755)
Countdown: <t:1759922400:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* BAL hash vs BAL root in EL header
* Testing and Specs updates
* Client updates
* Road to first devnet

**matkt0** 14:10
you have two version 
24.9.0-54d5e079d-x86_64
24.9.0-54d5e079d-aarch64

We will share a branch soon


### 2025-10-08

**matkt0** 07:45
<@577788234810130432> this is the BESU branch https://github.com/hyperledger/besu/tree/bal-devnet-0

**qu0b** 07:45
thanks!

**qu0b** 07:45
do you need a blobschedule value for amsterdam in your genesis?

**matkt0** 07:48
yes we need it . The same genesis as we have with kurtosis 
>  "amsterdamTime": 1759904931

**matkt0** 07:48
for the moment you also need to disable transaction parallelization 
> --bonsai-parallel-tx-processing-enabled=false

**marchhill** 12:17
hey could I add to the agenda discussing precompile handling, and this balance change edge case https://github.com/ethereum/EIPs/pull/10493/files

**nero_eth** 12:20
Precompile handling was already discussed in earlier breakouts. Can you specify what you'd like to discuss? <@348512261955911691>

**nero_eth** 12:20
I requested some small changes to your PR, but looks good.

**nero_eth** 12:43
Added some more clarification:
https://github.com/ethereum/EIPs/pull/10493/files#r2413732291

**raxhvl** 12:55
I'm running `besu/v25.10-develop-b03bd66/linux-x86_64/openjdk-java-21` and I get the following error: 

```sh
E   pytest_plugins.consume.simulators.simulator_logic.test_via_engine.LoggedError: unexpected status on forkchoice updated to genesis: payload_status=PayloadStatus(status=<PayloadStatusEnum.SYNCING: 'SYNCING'>, latest_valid_hash=None, validation_error=None) payload_id=None
```

I have disabled parallel tx, is there anything else to be done on the hive side?

**marchhill** 13:13
just wanted to make the argument that we should exclude precompiles that are the target of CALL, EXTCODESIZE and EXTCODECOPY. looking at the code these don't actually touch the state so would be cleaner to not include them imo

**nero_eth** 13:59
### EIP-7928 Breakout Call happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**poojaranjan** 14:04
Stream: https://youtube.com/live/dtPBP_tejNw?feature=share

**sibkatya** 14:20
BALs metrics specs issue:
https://github.com/ethereum/execution-metrics/issues/5

Would be great to collaborate with the clients to build an initial list and check the metrics on the dashboard. Feel free to comment and tag me on this.

**raxhvl** 14:57
I have added the test for net-zero balance transfer that was discussed in the breakout call today: https://github.com/ethereum/execution-spec-tests/pull/2280

**qu0b** 17:45
Working on testing different client combination for a denvet and noticed that in a `prysm-geth` and `lodeestar-geth` only network geth still throws the following error:

```
[el-1-geth-prysm] ########## BAD BLOCK #########
[el-1-geth-prysm] Block: 32 (0x1292cd1824ef40426ca455d2212de36076637d396c5a048b991fcc85addf6161)
[el-1-geth-prysm] Error: BAL contained account f8005b5668dab7247d54df6c43fd77c78e2cdf56 which wasn't present in computed state diff
[el-1-geth-prysm] Platform: geth v1.16.3-0.20250929125311-fe61a7a58138+dirty go1.24.7 amd64 linux
[el-1-geth-prysm] VCS: fe61a7a5-20250929
[el-1-geth-prysm] Chain config: &params.ChainConfig{ChainID:3151908, HomesteadBlock:0, DAOForkBlock:<nil>, DAOForkSupport:false, EIP150Block:0, EIP155Block:0, EIP158Block:0, ByzantiumBlock:0, ConstantinopleBlock:0, PetersburgBlock:0, IstanbulBlock:0, MuirGlacierBlock:<nil>, BerlinBlock:0, LondonBlock:0, ArrowGlacierBlock:<nil>, GrayGlacierBlock:<nil>, MergeNetsplitBlock:0, ShanghaiTime:(*uint64)(0xc000626208), CancunTime:(*uint64)(0xc000626210), PragueTime:(*uint64)(0xc000626218), OsakaTime:(*uint64)(0xc000626220), BPO1Time:(*uint64)(nil), BPO2Time:(*uint64)(nil), BPO3Time:(*uint64)(nil), BPO4Time:(*uint64)(nil), BPO5Time:(*uint64)(nil), AmsterdamTime:(*uint64)(0xc000626228), VerkleTime:(*uint64)(nil), TerminalTotalDifficulty:0, DepositContractAddress:0x00000000219ab540356cBB839Cbe05303d7705Fa, EnableVerkleAtGenesis:false, Ethash:(*params.EthashConfig)(nil), Clique:(*params.CliqueConfig)(nil), BlobScheduleConfig:(*params.BlobScheduleConfig)(0xc0003c4280)}
[el-1-geth-prysm] Receipts:
[el-1-geth-prysm] ##############################
[el-1-geth-prysm]
```

**qu0b** 18:04
Interoperability between lodestar and prysm as cls does not seem to work. Below is the error that lodestar is not accepting the block signatures from prysm nodes.

```
[cl-4-lodestar-reth] Oct-08 18:01:12.302[rest]            error: Req req-h1 publishBlockV2 error code=BLOCK_ERROR_INVALID_SIGNATURE, slot=32
[cl-4-lodestar-reth] Error: BLOCK_ERROR_INVALID_SIGNATURE
[cl-4-lodestar-reth]     at verifyBlocksSignatures (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlocksSignatures.ts:56:11)
[cl-4-lodestar-reth]     at async Promise.all (index 3)
[cl-4-lodestar-reth]     at BeaconChain.verifyBlocksInEpoch (file:///usr/app/packages/beacon-node/src/chain/blocks/verifyBlock.ts:101:9)
[cl-4-lodestar-reth]     at BeaconChain.processBlocks (file:///usr/app/packages/beacon-node/src/chain/blocks/index.ts:75:7)
[cl-4-lodestar-reth]     at JobItemQueue.runJob (file:///usr/app/packages/beacon-node/src/util/queue/itemQueue.ts:102:22)
```

**qu0b** 18:15
besu and reth do not accept each others blocks in a besu & reth network with lodestar als cl:

```
[el-1-reth-lodestar] 2025-10-08T18:13:21.198673Z  WARN Invalid block error on new payload invalid_hash=0xf02d0af0d02ac8003478a1699d62ed6c0844ecce1191d8013b24c0b3121aa847 invalid_number=32 validation_err=Block's access list is invalid.
[el-1-reth-lodestar] 2025-10-08T18:13:21.198819Z  WARN Encountered invalid block number=32 hash=0xf02d0af0d02ac8003478a1699d62ed6c0844ecce1191d8013b24c0b3121aa847
```

```
[el-5-besu-lodestar] 2025-10-08 18:13:39.290+0000 | vert.x-worker-thread-0 | ERROR | AbstractBlockProcessor | Block access list hash mismatch, calculated: 0x10daf8d54e9bde56bc4e73e7bd22b416858a22ed8f3e4b6ee2fbc5aed54c83b7 header: 0xe62585b567499ccba90ac3364231563fd8f84b291927afb78f96d08f40acc8c8
```


### 2025-10-09

**jih2nn** 08:53
FYI, here is [a template config for devnet 0](https://github.com/ethpandaops/ethereum-package/blob/main/.github/tests/bal-devnet-0.yaml_norun). We can add more clients as they're ready.

**jwasinger** 09:02
<@845691100072509460>  I've been using your local devnet kurtosis setup.  I've suddenly started running into an issue that I'm not familiar with:
```
make run-registry
kurtosis run github.com/ethpandaops/ethereum-package --enclave bals --args-file ./kurtosis.config.registry.yaml --image-download always
There was an error interpreting Starlark code 
Evaluation error: fail: perfect_peerdas_enabled is true (this is a unique test if you don't know what it does, consider removing it) but the number of participants (2) is less than 16. Please set the number of participants to at least 16.
        at [github.com/ethpandaops/ethereum-package/main.star:79:57]: run
        at [github.com/ethpandaops/ethereum-package/src/package_io/input_parser.star:320:21]: input_parser
        at [0:0]: fail

Error encountered running Starlark code.
```

**jwasinger** 09:03
any idea how to get around this?

**jwasinger** 09:04
seems like it might be impossible to get it working without having 16 nodes in the local setup....  because apparently we need to do that to enable fulu.

**jih2nn** 09:06
I've just updated configs, could you try it again?

**qu0b** 09:07
perfect_peerdas should not be enabled its a special test case

**parithosh** 09:10
Yeah instead set `supernode: true` for all participants, otherwise in smaller networks you wont have enough custody columns (but i think eth-pkg does this automatically for smaller networks now)

**jwasinger** 09:21
works with the fix from jihoon

**nflaig** 10:37
this is a different issue, updated the image with a fix `ethpandaops/lodestar:bal-devnet-0-77fda95`

**jwasinger** 10:51
so geth *should* be ready for a devnet now.  It's at least stable in a local geth-only devnet configuration.  I've updated the `bal-devnet-0` branch on the geth repo.

**qu0b** 10:56
can you remove the amsterdam requirement in the blobschedule? <https://discord.com/channels/595666850260713488/688075293562503241/1425748011438575719>

**matkt0** 13:28
Did you tried in a network also with Besu / Geth / Reth to see where is the issue ?

It's a block created by Reth or Besu ?

**qu0b** 13:31
geth didn't work yesterday in a geth only network so i only tried besu and reth in the same network as both besu and reth managed to get past gloas fork in their own homogeneous network

**qu0b** 13:31
reth does not accept the bal hash from besu and same other way round

**matkt0** 13:33
I think when Geth is working again having a network with the 3 clients at the same time will help to find where is the difference . block 32 seems to be easy to trigger a mismatch 
Is Reth passing last version of BAL tests ?

**qu0b** 13:41
I can't test a nethermind only network with kurtosis getting the following error (using the following config FULU FORK is set to epoch 0):

```
    "eip7928TransitionTimestamp": "0x68e7b6f7",
    "blobSchedule": [
      {
        "timestamp": "0x0",
        "target": 6,
        "max": 9,
        "baseFeeUpdateFraction": "0x4c6964"
      }
    ]
```

**qu0b** 13:41
[attachment: message.txt]

**qu0b** 13:42
could someone from nethermind have a look

**marchhill** 14:35
Hey <@577788234810130432> please could you check which commit you are running on? there was an issue like this that seemed to be fixed. should be latest from this branch https://github.com/NethermindEth/nethermind/pull/9425

**qu0b** 14:36
I was using the bal-devnet-0 tag / branch

**qu0b** 14:36
`ethpandaops/nethermind                          bal-devnet-0              sha256:43811fdb2991def0c3751ed490de4f99ab36e530531763b04d050f32c4d4dd86   a4109357f5c2   2 hours ago         422MB`

**qu0b** 14:38
Config I tried:
```
participants:
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:bal-devnet-0
    supernode: true
    el_type: nethermind
    el_image: ethpandaops/nethermind:bal-devnet-0
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:bal-devnet-0
    supernode: true
    el_type: nethermind
    el_image: ethpandaops/nethermind:bal-devnet-0
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:bal-devnet-0
    supernode: true
    el_type: nethermind
    el_image: ethpandaops/nethermind:bal-devnet-0
  - cl_type: lodestar
    cl_image: ethpandaops/lodestar:bal-devnet-0
    supernode: true
    el_type: nethermind
    el_image: ethpandaops/nethermind:bal-devnet-0
network_params:
  genesis_delay: 20
  fulu_fork_epoch: 0
  gloas_fork_epoch: 1
  seconds_per_slot: 6
  num_validator_keys_per_node: 32
snooper_enabled: true
dora_params:
  image: ethpandaops/dora:eip7928-support
additional_services:
  - dora
  - tx_fuzz
  - spamoor
port_publisher:
  additional_services:
    enabled: true
    public_port_start: 63000
spamoor_params:
  spammers:
    - scenario: eoatx
      config:
        throughput: 100
    - scenario: uniswap-swaps
      config:
        throughput: 100
```

**marchhill** 14:39
hmm I'll have a look into it thanks

**qu0b** 14:39
hmm maybe I didn't use the latest image

**marchhill** 14:40
could you double check the release is 16638b0

**qu0b** 14:40
`bal-devnet-0-16638b0`

**qu0b** 14:45
So I am using the right release 🙂

**marchhill** 14:46
yep I think I might see the problem, trying out a fix


### 2025-10-10

**jwasinger** 03:18
> Addresses accessed without state changes, including:
> 
> ...
> 
> * Coinbase address when receiving transaction fees

Can someone remind me what the rationale for this is?  if no fees are paid to the coinbase, it shouldn't be accessed at all.

**jwasinger** 03:26
I guess that it's done this way to avoid creating an additional special case behavior for the situation I described above

**jwasinger** 04:28
we should have a test case with an empty block (no txs) that includes coinbase

**icree23** 05:20
I am using kurtosis cli version 2.1.0 and running this [setup](https://github.com/jihoonsong/local-devnet-bals/blob/main/Makefile)

i tend to have this error  
make run-registry
```
kurtosis run github.com/ethpandaops/ethereum-package --enclave bals --args-file ./kurtosis.config.registry.yaml --image-download always
There was an error interpreting Starlark code
Evaluation error: module has no .get_cluster_type field or method
        at [github.com/ethpandaops/ethereum-package/main.star:105:28]: run

Error encountered running Starlark code.
```
Can someone help with this?

**barnabasbusa** 05:38
2.1.0 is a borked release. Please reinstall kurtosis. should be version 1.x.y

**raxhvl** 05:58
I think in this case coinbase should not be included.

> Coinbase address when receiving transaction fees

From the spec, the _when_ clause is not met

cc: <@792404665068158998> <@796570016966770688>

**m0_ox** 06:05
There is a `0` transfer to the coinbase though, no? Shouldn't the address be in the BAL with empty account changes?

**jwasinger** 06:06
The EIP contradicts itself here

**jwasinger** 06:06
> Addresses accessed without state changes, including:
and
> Coinbase address when receiving transaction fees

**jwasinger** 06:07
actually, it doesn't

**jwasinger** 06:08
but it's a bit confusing

**m0_ox** 06:08
Yeah I guess this should also count `0` transfers because it does receive the fee but I think the wording should be more clear.

**raxhvl** 06:09
Yeah. If we go by zero value transfer of balance for account it should be included.

https://pokebal.raxhvl.com/?test=test_bal_zero_value_transfer

**m0_ox** 06:09
For example, there's a weird edge case with coinbase and EIP-161 where if it's touched and received `0` but was empty to begin with, it's marked for account clearing.

**m0_ox** 06:09
So imo it should definitely be included with zero account changes

**raxhvl** 06:11
Right, so coinbase is always unconditionally included?

**jwasinger** 06:12
including state accesses is turning the complexity of this EIP into a nightmare 😅

**m0_ox** 06:12
Yes but the EIP should be more clear. I think the "when receiving transaction fees" is vague.

**raxhvl** 06:13
If so then isnt that redundant info we can get from block anyway?

**jwasinger** 06:14
I would be fine with not including the coinbase in this case, as it's not actually accessed if it doesn't receive fees

**m0_ox** 06:17
It is. We can certainly _choose_ to exclude it. But if the account receives `0` (this isn't clear implementation-wise) then the address should be included according to the current EIP state. I think we can define it one way or the other because it feels like meaningless data but in either case the EIP should be very explicit.

**m0_ox** 06:20
We record an address that receives `0` so this would be a deviation from that behavior specific to coinbase.

**jwasinger** 06:24
> this is how it's marked for deletion according to EIP-161

Could it actually be touched though?  if it was not accessed elsewhere in the block, and a zero-fee-transfer touch would mark it for deletion, then it must have been non-existent at the start of the block.

**jwasinger** 06:26
actually, it could have had a balance at the start of the block, have been the target of a create2  (which transfered all the value to another account either via SENDALL or CALL).  However, the execution of the initcode would have touched the address

**m0_ox** 06:31
Yeah I can't remember the exact test case, but ~~there was a case with a state root mismatch issue in `py-evm` and the fix is that we _only_ called `delta_balance` if the fee was non-zero but changing this to touching the account always, even for `0`, is what fixed this~~ [more context below, these tests were thankfully changed later]. If we have this line `Addresses with no state changes MUST still be present with empty change lists` in the EIP then it seems to me that it should be included.

**m0_ox** 06:33
The fee was always non-zero pre-merge so this was a weird case which is why I remember it. Anyway, I'm not in one camp or another.

**raxhvl** 06:34
So the options are

1. Coinbase is included unconditionally, for consistency but this adds 20 byte redundancy

2. Coinbase excluded unconditionally but this adds a new exception to the rule

**jwasinger** 06:34
I prefer option 2 for this case

**m0_ox** 06:38
Yeah whichever way it goes, I think we just need a very clear clarification.

**m0_ox** 07:26
I actually somehow found the context and those tests were actually fixed [here](https://github.com/ethereum/tests/pull/1335) to remove empty accounts from the pre-state, thankfully 😅. I don't believe we have any empty accounts left in the state trie on mainnet and this would essentially be a non-existent acct. I think I also lean option 2.

**raxhvl** 11:13
Besu is here! h/t <@680337202521440470> <@465903001156976682> 🔥
[attachment: image.png]

**mariusvanderwijden** 11:26
lets goooo 🚀

**jwasinger** 13:30
test case(s) idea:  coverage around transactions that hit an execution error and consume all gas, making sure that the state reads get included properly.

**raxhvl** 16:14
Something like this: https://pokebal.raxhvl.com/?test=test_bal_aborted_storage_access

**m0_ox** 16:23
🧪 ⚽ New bal tests minor release [bal@v1.2.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.2.0) out. Includes no-op, 7702, 2930, net-zero balance cases as well as a fix for `test_bal_block_rewards`. This is up-to-date with our `main` branch so includes all the currently implemented tests.

**raxhvl** 21:10
Latest test results for release v1.2.0:
1. 🏆 **Besu**: 80/90 (89%) 
2. **Reth**: 67/90 (74%)
3. **Geth**: 64/90 (71%) 
4. **Nethermind**: 63/90 (70%)

**m0_ox** 22:16
Just a note on the invalid **engine** tests, these will have to have the correct expected exception mapped in each exception mapper for each client. The majority of these fails, if not all, are actually correctly not accepting the block but there's a mismatch in the expected exception.


### 2025-10-11

**soubhiksmp77** 12:32
Hey while running the call_with_oog in reth, we saw that both the tests (success and oog) have the same amount of entries in the json fixture...shouldn't the oog one have 1 less? It seemed like that so just confirming
cc <@1094167057190371380>

**soubhiksmp77** 12:32
<@796570016966770688> <@762919002196410400>

**raxhvl** 13:58
You are right. OOG should have one less. Thanks for reporting. We will fix that.

**nero_eth** 18:43
Let's discuss the coinbase handling in the next breakout. I guess most are open to change that 👍🏼


### 2025-10-12

**nero_eth** 12:17
It's not unconditionally for 1 and 2.
We need the coinbase to be included with a balance change in case the balance changes. This is for every transaction that changes the coinbase's balance, we'd see a balance change.
If the balance does not change in a tx, the coinbase would be included as a read (no changes), and overwritten (later when building the BAL) by the write/balance change entry of another tx.

**nero_eth** 12:22
The result would be that the coinbase address is always included in the BAL, at minimum with all empty changes.

**raxhvl** 14:05
You are right, we took the example too far. Coinbase is like any other account that a transaction touches.

**raxhvl** 14:08
Discussion originated from this case, coinbase for an empty block with no tx. What would happen here?

We only capture system operations in bal right? Coinbase will not be included, coz there are no tx to tag?

**nero_eth** 19:38
Right yeah. Blocks with no txs won't have the coinbase in the BAL as it's never receiving any fees. So, only the 4 system contracts (at max. 4 addresses) and the withdrawal recipients are included.
Would it make sense to have a test that does the opposite what <@427903869226582018> proposed: check that a block with  no txs doesn't include the coinbase. And maybe add another one where the coinbase receives ETH through a 4895 withdrawal (in which case must be included, even though the block has 0 txs. Just in case one wrongly assumes that no txs means no coinbase in the BAL?)


### 2025-10-13

**m0_ox** 02:05
Thanks for flagging this 🙏🏽! We have some updates for this. We'll put out a patch release for the tests early this week when these are reviewed and merged. For now, the affected tests are `CALL` and `DELEGATECALL` oog cases I believe.

**jwasinger** 05:38
I don't think [this](https://github.com/ethereum/execution-spec-tests/blob/main/tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists_opcodes.py#L47-L50) test is correct.  The sstore in the test has enough gas to load the value of the slot: it has 5653 gas left before the SSTORE which is greater than stipend of 2300 gas required to load the slot (according to EIP-2200).  However, it goes OOG afterwards because of the cold storage load cost that it incurs.

For this scenario where a storage read would cause the execution to go OOG:
* if the gas left is greater than the 2300 stipend, the read should be included in the BAL
* if it is less, than it should be omitted (the client should never perform the read per EIP 2200)

We should have test coverage for both of these situations

**raxhvl** 06:23
Please review if this looks okay <@792404665068158998> <@796570016966770688> <@427903869226582018>
[attachment: image.png]

**jwasinger** 06:35
lgtm

**raxhvl** 07:23
You have linked to `test_bal_sload_and_oog`  (`SLOAD`)  do you mean the `SSTORE` variant instead `test_bal_sstore_and_oog`?

**qu0b** 07:27
<@427903869226582018> are you removing the blobschedule need for amsteram, since this was decided in the ACDE and we are not updating the genesis generator (we will not add blobschedule amsteredam since its not required now)

**jwasinger** 07:52
oops.  yeah it's the `bal_sstore_and_oog` with the `oog_at_sstore` case that I'm talking about.  updated the link in my original message

**jwasinger** 07:56
Yeah, I will look into it.

**raxhvl** 08:38
If I understand correctly for cold storage,

- For case: `gas >= 22100`   ➡️ BAL records an `SSTORE` i.e `storage_changes` 
- For case `gas in [2300,22099]`   ➡️ BAL records an `SLOAD` instead of `SSTORE` i.e `storage_reads`
- For case `gas <2300`   ➡️  No storage related changes recorded in BAL.

And a similar case for hot storage

- For case: `gas >= 20000`   ➡️ BAL records an `SSTORE` i.e `storage_changes` 
- For case `gas in [2300,19999]`   ➡️ BAL records an `SLOAD` instead of `SSTORE` i.e `storage_reads`
- For case `gas <2300`   ➡️  No storage related changes recorded in BAL.

**jwasinger** 10:59
Yeah sgtm

**nero_eth** 11:36
yeah looks good. very clearly formulated!

**nero_eth** 11:38
I just merged the PR by <@348512261955911691> and <@796570016966770688> , further clarifying unaltered balances:
https://github.com/ethereum/EIPs/pull/10527

**raxhvl** 11:42
<@792404665068158998> We need to work this into  EIP. The TLDR; the outcome for OOG for SSTORE is not binary. The suggestion is that over a gas certain threshold (2300) we record an `SLOAD`  operation.  `SSTORE` does an implicit `SLOAD` for computing gas cost dynamically and we need to record if this `SLOAD` has executed.

**nero_eth** 11:46
Isn't this covered in the section on reverts:
```
 State changes from the reverted call are discarded, but all accessed addresses MUST be included. If no changes remain, addresses are included with empty lists; if storage was read, the corresponding keys MUST appear in storage_reads.
```

**raxhvl** 11:49
> if storage was read, the corresponding keys MUST appear in storage_reads

I think this covers it. Id prefer we stick to broad guidelines than listing out every single edge case, wdyt <@427903869226582018> ? We'll ensure we have this covered in the test.

**nero_eth** 11:50
yeah agree, having things included based on their gas cost is not really an option

**jwasinger** 12:01
I think it's fine to omit something like this from the EIP as long as it has test coverage

**m0_ox** 19:16
Thanks for the updates here. We needed an update to the specs to track the read (added [here](https://github.com/fselmo/execution-specs/pull/18)) and I updated the test cases [here](https://github.com/ethereum/execution-spec-tests/pull/2297) which all fill with this specs update.

<@792404665068158998> spec change is a simple one-liner but if you could sanity check, I can merge and update the resolver for the test side so we can get that merged too.

**m0_ox** 19:33
also <@762919002196410400>, if you could review the test cases here when you get a chance


### 2025-10-14

**draganrakita** 09:13
Do we have test that tests that all values are used (both account and storage) in bal?

**draganrakita** 09:23
Do we have test with invalid bytecode format (aka EIP-7702 bytecode with invalid length. Additional bytes, missing address bytes, wrong prefix 0xef0100)

**raxhvl** 11:37
Could you elaborate what you mean by all values used?

**raxhvl** 11:38
This is more of a 7702 tests no? Not specific to BAL?

**nero_eth** 12:48
Yeah those look good! Thanks!

**m0_ox** 17:09
`bal@v1.3.0` tests released [here](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.3.0). This release expands the `test_bal_sstore_and_oog` test cases to test boundary conditions around the EIP-2200 stipend check, discussed [here](https://discord.com/channels/595666850260713488/1364000387195076608/1427168501088653363), as well as updates to opcode test issues discussed [here](https://discord.com/channels/595666850260713488/1364000387195076608/1427114928598155354) and in preceding context above it.

**m0_ox** 17:13
As before, please run these and flag any friction points and direct any questions here 🙂


### 2025-10-15

**jwasinger** 06:50
found a bug while reviewing my own code, which revealed an untested edge-case:
* contract A mutates storage slot X
* contract A recursively calls itself, which reads the value of X.
* X should show up as a storage mutation in the BAL.  In my case, it was erroneously also included in the read set.

**raxhvl** 06:53
i.e writes takes precedence over reads, no matter the number/order of operations?

**jwasinger** 06:54
yep

**jwasinger** 06:54
the bug in geth is due to the call in this case though.  if the write-then-read happened in the same call-frame, geth's behavior would have been correct.

**raxhvl** 06:54
Test coming soon ™️

**raxhvl** 06:56
We'll have two versions both for same and cross frame just to be safe.

**icree23** 18:38
<@796570016966770688> <@762919002196410400> found that not all the proposed post blocks concerning 7702 has the coinbase entry..the present set of tests donot include coinbase if there is no balance change ? Just re confirming . cc <@1278674630747492406>

**m0_ox** 20:58
Not at my computer right now but I will check this on the specs side in a bit. Thanks for the ping.

**m0_ox** 21:56
What is the concern here? Are there any of the current tests in particular you were looking at?

**m0_ox** 23:15
Nevermind I found this. The specs currently only track if there is a fee transfer (confirming your observation, EELS implementation is currently wrong here). This is actually [up for discussion in the next breakout](https://discord.com/channels/595666850260713488/1364000387195076608/1426641397582270514) and was assumed the case in the EIP up until it changed this week [here](https://github.com/ethereum/EIPs/pull/10527/files#diff-b4ae44357044a8606fc10a6d8433e1ee2135b1111042c88876bd58d6f11c1d6dR172).

It seems most are open to change it to what is currently in the test vectors (no coinbase at all if `0` transfer), but according to the current state of the EIP, the coinbase _should_ be included in the BAL with empty changes in these cases (as a read).

**m0_ox** 23:22
It's a shame because this invalidates what are supposed to be 7702 tests. The interim fix is probably to provide a tip in all of the current tests and release a patch `v1.3.1` with these updated vectors. Although this is not ideal. I think the real fix is to fix the specs to include the coinbase with no changes on `0` transfers and re-fill the tests as this would bring it up-to-date with the EIP.


### 2025-10-16

**raxhvl** 00:45
From the perspective of coinbase, how is it different from any other test? Whats special about 7702 tests?

**m0_ox** 00:50
It doesn't have to do with 7702 exactly. It has more to do with the fact that within the test framework, 7702 txs default to the max fee being equal to the base fee leaving no room for a tip.

**raxhvl** 01:07
Right, but its a valid evm transaction right? And so the bal + tests is also correct?

Only that that those dont have block rewards?

**m0_ox** 01:11
Yeah. The current EELS spec is broken in this regard as it's not including the coinbase with empty changes, it is omitting it completely on `0` block reward transfer.

**m0_ox** 01:45
I have an update to the spec [here](https://github.com/fselmo/execution-specs/pull/20) which brings it up-to-date with the EIP in this case. When we merge this, I'll update the resolver, refill the tests, and issue a patch release so we can have them aligned with the EIP for now until the next breakout.

**icree23** 02:31
tysm <@796570016966770688> <@762919002196410400>  🙂

**nero_eth** 11:20
we can remove the last point here  (from the EIP) or explicitly state that coinbase addresses are not included for zero-reward blocks. Im happy with either:

```
For unaltered account balances:
...
The sender and recipient address (including the coinbase) MUST be included in AccountChanges.

This includes the following special cases where addresses MUST be included with empty changes if no other state changes occur:

Zero-value transfer recipients
Calling a same-transaction SELFDESTRUCT on an address that had a zero pre-transaction balance
Zero-value block reward recipients
```

**nero_eth** 11:23
this means, we'd treat reward payments differently from calls, which would make sense as reward payments cannot trigger code.

**nero_eth** 11:28
I agree, we should change this.
Updated section would look like:
```
For unaltered account balances:
...
The sender and recipient address (including the coinbase) MUST be included in AccountChanges.

This includes the following special cases where addresses MUST be included with empty changes if no other state changes occur:

Zero-value transfer recipients
Calling a same-transaction SELFDESTRUCT on an address that had a zero pre-transaction balance

Zero-value block reward recipients MUST NOT be included without changes. Zero-value block reward recipients MUST be included for blocks where rewards > 0. 
```

**marchhill** 13:41
I agree, excluding zero-valie block reward recipients should be explicit

**marchhill** 13:44
I'm a bit confused by this in the spec `MAX_CODE_CHANGES = 1`, should the code changes for an account never be more than 1 or is that per-tx? In one of the tests we have 2 code changes in an account cc <@796570016966770688> <@762919002196410400> <@792404665068158998>

**m0_ox** 14:03
Yeah this is also confusing to me. I'm not sure but this would seem like it is per bal index (per tx).

**m0_ox** 14:05
I'm curious. Is it valuable to refill the tests with the current spec so that coinbase with `0` block reward is included or should we wait until the breakout? In other words, are the current test vectors OK? We did just get that spec change merged that will include it with no changes in the BAL. All I need to do is update the commit on the test side and refill, just wondering how useful this is to do in the meantime.

**nero_eth** 14:06
that's per-tx as those changes are linked to block_access_index. The only change we can have in a single tx is a deployment

**nero_eth** 14:08
I'll update the EIP and I think we should update the test too. We had it like this since the beginning and only changed this in the EIP with the latest PR of <@348512261955911691> and it kinda slipped through. We simply forget to think about COINBASE in the latest PR.

I'll update the EIP now.

**nero_eth** 14:08
We will still discuss in on the breakout next week.

**m0_ox** 14:08
Ok so that would mean the current test vectors are actually correct then. It doesn't include the coinbase for zero transfers. Just want to make sure?

**m0_ox** 14:09
Which means no new patch release and we revert the commit you approved this morning <@792404665068158998>

**nero_eth** 14:09
yeah right! Only the EIP is wrong on that

**m0_ox** 14:09
(morning for me 😄 )

**m0_ox** 14:09
perfect... I'll revert that

**marchhill** 14:09
makes sense, I think this could be a little clearer by removing this constant and explaining this, or adding _PER_TX

**m0_ox** 14:14
Done. afaik then the last test release is still up to spec 👍🏽

**nero_eth** 14:16
Those constants were needed for SSZ but for RLP, as we're using it now, we can remove those upper bounds entirely, right?

**nero_eth** 14:23
PR is ready here:
https://github.com/ethereum/EIPs/pull/10549

**marchhill** 14:29
I think it’s still good to enforce upper bounds on size for RLP

**nero_eth** 14:32
Curious what others think on that. Happy to move them into the eip again and define them properly as max.
We'd have to keep them   high enough compared to what the gas limit allows, so it'd be more an arbitrary size limit?

**marchhill** 14:35
it seems better to me for decoding, as you know the max size of the buffer you need to allocate

**marchhill** 14:40
this would cover balance changes, nonce changes, and code changes also as they must be less than or equal to MAX_TXS

**nero_eth** 14:42
Are you doing the same for other rlp structures?
For SSZ, defining upper bounds was needed but now with RLP, I'd prefer to avoid needing to bump the number in the future.

**marchhill** 14:43
yeah we just merged a PR to add limits like these to our RLP implementation

**marchhill** 14:46
we could bump the constants higher to avoid changing

**marchhill** 14:46
otherwise we would use some arbitrary limit that isn’t standardised between clients

**raxhvl** 14:52
I think this is an artificact of the ssz serialization, not relevant anymore

**raxhvl** 14:55
Do you mean you validate the bal to be within these limits, before encoding?. RLP per say does not enforce length of a list, no?

**marchhill** 14:58
yes it's not enforced by RLP but it's helpful to have a limit, before decoding it's useful to know the max size the array could be

**raxhvl** 15:02
Got it. I think this an implementation specific detail, feel free to use an arbitrary number as a function of opcode and tx / block gas limit. But we shouldn't have these limits in the EIP.

**m0_ox** 15:03
I wonder what edge cases with EIP-7934 (block rlp limit) could arise here depending on the rlp space transactions take up, code changes in the BAL for large bytecode, etc

**raxhvl** 15:05
We should definitely simulate to find out.

**qu0b** 15:18
> Zero-value block reward recipients **MUST NOT** be included without changes. Zero-value block reward recipients **MUST** be included for blocks where rewards > 0. 

What does the "without changes" mean here? Is it referring to state changes? why not just `Zero-value block reward recipients **MUST NOT** be included.`?

**nero_eth** 15:18
We're definitely fine as long as calldata is cheaper than data in the access list, which is the case. So, if max-size calldata still fits the rlp limit, 7928 won't change anything.

**nero_eth** 15:19
They are includable if there are changes (e.g. balance changes), but they are never included as a state read (=without changes).


### 2025-10-17

**jwasinger** 06:04
we should have a test that sending a 0-value tx/call to a non-existent address results in that address being present as a state read.

**raxhvl** 09:18
We should also expand on this, maybe by calling `BALANCE` opcode on a non existent account.

**raxhvl** 09:28
Created two flavors of the test 1️⃣  for zero value to non existent 2️⃣ Reading a non-existent account
[attachment: image.png]

**qu0b** 15:22
<@762919002196410400> 
Do we have a test that checks the tx index for balance changes is correct?

**raxhvl** 15:28
There are several tests that check balance. Those tests also ensures that the changes are recorded against the correct tx index.

https://pokebal.raxhvl.com/?test=test_bal_balance_changes

https://pokebal.raxhvl.com/?test=test_bal_call_with_value_transfer

https://pokebal.raxhvl.com/?test=test_bal_self_destruct

Are you looking for anything in particular?

**qu0b** 15:32
currently finding some bad blocks with just txIndex 0 for balance and nonce changes

**qu0b** 15:34
the block has many more transactions than just two

**raxhvl** 16:03
How can I help debug this? Could you help me reproduce?


### 2025-10-18

**nero_eth** 12:19
<@&595685821026271242>

**qu0b** 16:10
Seems this is already fixed now I used an older image by accident

**qu0b** 16:10
Will run some more test and report back


### 2025-10-20

**nero_eth** 14:03
### **EIP-7928 Breakout #5** call — [Oct 22, 2025, 14:00 UTC](https://github.com/ethereum/pm/issues/1771)
Countdown: <t:1761141600:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Coinbase handling in BALs
* Testing and Specs updates
* Client updates

**pk910** 14:58
Heya,
I've been testing the latest BAL images and noticed some empty entries in the access list. The EIP does mention a few edge cases that could lead to these, but those edge cases actually raise some bigger questions.
Following the access list edge cases, we seem to allow untracked reads of balance or code via the `BALANCE` or `EXTCODE*` opcodes.
But opcodes like these clearly have side effects. It matters if a transaction that reads the balance of addr X is executed before or after a tx that modifies the balance as the result of the opcode will be different.
so, when allowing such "untracked reads" from any tx, how can we parallelize any tx later on?
it feels like this should be threated like a storage read in a separate section (balanceRead / codeRead), as it otherwise breaks the parallelization intend that BALs should provide?

**m0_ox** 15:07
If the balance is modified, then it wouldn't have an empty account access list. It would have an index pointing to which transaction modified the balance. In that case it wouldn't have only been read throughout the whole of the block execution. Am I missing some part of the scenario you are describing?

**pk910** 15:12
right,  but you still don't know which transaction read the balance before or after the balance was updated.
so you still have to execute all transactions in order to not cause any diffs in transactions that read balances?
Wasn't the intend of BALs to allow parallel execution by separating the txs into "access groups" that don't interfere with each other?

**pk910** 15:17
why do we track storage reads,  but no balance reads?  that's basically the same, no?

**raxhvl** 15:21
Could you elaborate what you mean by:
> we seem to allow untracked reads of balance or code via the BALANCE or EXTCODE* opcodes.

**pk910** 15:22
any transaction could read the balance or code of arbitrary addresses via the BALANCE or EXTCODECOPY opcodes.
that's currently not recorded in the access list as we do for storage reads,   that what I mean by "untracked reads"

**raxhvl** 15:25
Address target of opcodes are included in BAL. Does this test case cover what you mean? https://pokebal.raxhvl.com/?test=test_bal_account_access_target

**raxhvl** 15:26
Here `TargetContract` is included in bal.

**pk910** 15:28
no.  these addresses are included in the BAL with empty changes.
so they do not link to any transaction. from the BAL we only know that something accessed these addresses,  but not which tx.
this breaks the parallelization idea, because we cannot ensure reads are done in correct order without tracking the txs?

**pk910** 15:35
let's do an example:
we have 10 transactions,   tx index 5 updates the balance of addr x.   some of the other txs read the balance of addr x via the BALANCE opcode.
We get a BAL with addr x and a single balance update now.

for parallelization we now want to group all transactions, so the accessed state does not interfere,   but we can only see that tx 5 updated the balance of addr x,   we don't know about any balance reads.    so  we still need to execute all txs in order to be sure all balance reads are fine?

**raxhvl** 15:41
The builder executes tx in cannonical order to generate BAL. In this case [Say tx(5) updates balance of x from 3->5.] All tx before 5 will read balance as 3 and after 5 will read balance as 5. The value of the balance of x for a transaction is determined by the tx_index, and the transaction itself can be executed in any arbitrary order.

**m0_ox** 15:43
<@808969530608451584> was trying to find a previous conversation about this. It's all in how the client parallelizes because the transactions should still be ordered as per the block ordering. I think this is a relevant conversation on this here: https://discord.com/channels/595666850260713488/1364000387195076608/1374639197998026833 and conversation before it.

**raxhvl** 15:47
The assumption for parallelization is that *regardless* of order of execution, the state required for executing a transaction can be derived from BAL+Disk. Do you see this being not true?

**pk910** 15:49
yea, I think I got the concept now.  I wasn't thinking about using the BAL as data source for actual opcodes.
order doesn't matter when always using the pre-state + BAL values on top


### 2025-10-21

**marchhill** 10:42
hey <@762919002196410400> <@796570016966770688> could we add a test for a storage slot that returns to the same value within a transaction? for example we shouldn't have a slot change like this:
```
{
  "slot": "0x000000000000000000000000000000000000000000000000000000000000000c",
  "changes": [
    {
      "txIndex": 1,
      "newValue": "0x0000000000000000000000000000000000000000000000000000000000000001"
    },
    {
      "txIndex": 3,
      "newValue": "0x0000000000000000000000000000000000000000000000000000000000000001"
    }
  ]
}
```

**benjeyyy** 10:47
<@&595685821026271242> spam ^

**raxhvl** 10:49
This is possible, since tx_index is different? Do you mean tx_index to be same for both?

**marchhill** 10:51
I don't think it should be possible as for the second storage change pre-value = post-value

**marchhill** 10:51
this could happen if within a transaction a storage slot changes, then changes back to what it was pre-tx

**marchhill** 10:53
in this case if the storage value before the block was 0x1, there should just be a storage read recorded

**draganrakita** 10:55
**EIP-7928 Breakout #5** call — [Oct 22

**raxhvl** 11:16
You are right! The post_value for all bal fields should be unique across all tx to avoid redundant information (we only use the first write). Thoughts <@792404665068158998> <@796570016966770688> ?

**nero_eth** 11:20
We should already have that. Post value is linked to the bal index. 2 txs modifying the same slot end up with two independent entries. If it's only 1 tx modifying but the modifying back to the original, then we must record the slot read.

**raxhvl** 11:23
Right - this is covered in the [no-op write test case](http://localhost:3000/?test=test_bal_noop_storage_write) already the write becomes a read.

**raxhvl** 11:29
code and nonce cannot have the same pre and post value. That leaves balance, which is covered in [net zero-balance change](https://pokebal.raxhvl.com/?test=test_bal_net_zero_balance_transfer) and [zero-value transfer](https://pokebal.raxhvl.com/?test=test_bal_zero_value_transfer) . Think that covers everything?

**raxhvl** 11:32
We could also write a test with duplicates to ensure clients rejects such kind of BALs just to be sure.

**marchhill** 11:35
I don't think it's covered as Nethermind had this bug but passed all of the tests

**draganrakita** 13:31
I think we should include coinbase even if it is not rewarded. State clear assumes that this account is going to be touched. I found one test from suite that has this behaviour. (Will add this comment to github PR)

**draganrakita** 13:34
<@762919002196410400> how to trigger the tests in https://pokebal.raxhvl.com/ ?

**raxhvl** 15:10
Its updated once everyday. Please ping me if you need a refresh otherwise.


### 2025-10-22

**raxhvl** 08:23
This captures our last discussion on coinbase https://discord.com/channels/595666850260713488/1364000387195076608/1427179860924567643

**draganrakita** 08:39
Not exactly, I am talking about block with one transaction that has zaro reward (similar to zero transfer). In this case coinbase is expected to get touched (by state clear EIP).

If it is block without tx, than the coinbase is **not** touched at all, so not including it makes sense.

**raxhvl** 08:42
Yes, this case is adjacent to zero-value eth transfer and should be included, lets agree on the call today.

**raxhvl** 08:45
In Revm, does a balance change to coinbase follow a different code path compared to other accounts?

**draganrakita** 08:56
I think everyone has a slightly different path how they add reward fee to coinbase (as rewars is unique), but mostly it is same path as any other account.

**draganrakita** 13:52
For ref test in bal that does have coinbase accont are (They would fail if coinbase is loaded for zero fee reward):
* block_access_lists_eip7702/bal_7702_delegation_clear.json
* block_access_lists_eip7702/bal_7702_invalid_nonce_authorization.json
* block_access_lists_eip7702/bal_7702_invalid_chain_id_authorization.json
* block_access_lists_eip7702/bal_7702_delegation_update.json
* block_access_lists_eip7702/bal_7702_delegation_create.json

**nero_eth** 13:59
## EIP-7928 Breakout call happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**draganrakita** 14:21
For ref test in bal that does have

**raxhvl** 14:43
Coinbase TLDR: Coinbase behaves like any other account

Coinbase will only be excluded if the block is entirely empty. Otherwise, it will be included, even when the tip is zero. As with any other account, the coinbase will also be included if it is the recipient of a 4895 withdrawal.


### 2025-10-23

**spencer_tb** 11:23
Besu takes 🥇 who's gonna get 🥈...

**barnabasbusa** 11:26
https://tenor.com/view/mr-bean-mrbean-bean-mr-bean-holiday-mr-bean-holiday-movie-gif-3228235746377647455

**raxhvl** 11:42
So you're saying there's a leaderboard now 📈

**draganrakita** 12:29
Reth is passing all tests, pending hive msg mapping

**draganrakita** 12:30
Geth looks like in similar position, except this one rlp test: https://hive.ethpandaops.io/#/test/bal/1761154440-ae3c6d60efa617d735fc01c57f966b54

**draganrakita** 12:31
btw to be precise msg mapping should be a warning not a fail as it correctly invalidates the block

**raxhvl** 12:48
The mapping ensures the block is invalidated for the right reason. A warning might suggest it's non critical, but we can’t be sure it’s not a false positive. To be safe, it’s better to fail the test.

**draganrakita** 12:57
I am not saying to ignore it just to show it differently, invalid block is still, as it should, refused in the end. More like ux think, so that we dont have 10tests are failing but in fact they are correct. It is nice to have thing, nothing more

**nero_eth** 13:01
Updated the specs to reflect what we discussed on yesterday's breakout call:
http://github.com/fselmo/execution-specs/pull/21

cc <@796570016966770688>

**raxhvl** 13:02
yeah its not a nice ux, mapping got delayed by [the weld](https://steel.ethereum.foundation/blog/blog_posts/2025-09-11_weld-announcement/). Next time, we’ll make it snappy 🙂

**draganrakita** 13:58
Should we have BAL version somewhere in BAL? cc <@792404665068158998>

**raxhvl** 14:02
It was discussed but later dropped because updates to BAL would need a fork and you could get the BAL version from the block number, see: https://github.com/raxhvl/pokebal/blob/main/analysis/compact-bal-encoding/summary.md#recommendation-version-and-compression-bytes

Do you see a performance boost from the version being in the BAL payload than deriving it from block number?

**draganrakita** 14:07
It feels more natural for version to be with BAL, but i see block number/fork point this can work.

**raxhvl** 14:10
Its just one additional byte so if folks feel strongly we can discuss in the next breakout. Also, we're better off having a version not knowing how to use it at this moment than not having a version and then having to get around that in the future.

**draganrakita** 14:11
I dont have exact preference, but have similar reasoning as you.

**jwasinger** 14:30
I'm against version because the BAL is tied to the block so it is implicitly "versioned" via the fork schedule.  But I'm not staunchly opposed to it, if someone can demonstrate that adding the version to the BAL has any use.

**spencer_tb** 14:32
Yeah not opposed. Although I'd rather it was a fail until it was checked. We've found live consensus issues in the past by checking the error messages.

**draganrakita** 21:10
One more edgecase test for selfdestruct on cold target that oog with insufficient gas for cold load.

**m0_ox** 23:38
We're in the process of finalizing merging EEST and EELS repos into one. I think I should be able to resolve all the issues by tomorrow, then review this, rebase our BALs PR with the updated amsterdam branch, and we should be in a good place to re-generate the tests. Just want to update that it may take another day or so but I did not forget about this PR 🙂


### 2025-10-24

**draganrakita** 11:20
It looks like nethermine cached up.

**draganrakita** 11:21
<@412614104222531604> we now have three clients that are passing bal tests, we should look up spining up devnet-0

**barnabasbusa** 11:22
I only see besu passing all tests

**marchhill** 12:07
I think the errors are just from slightly different exception formats

**qu0b** 12:10
can clients please let me know when they've implemented this

**barnabasbusa** 12:17
so it should be easy enough to fix them 😄

**draganrakita** 13:04
Those are false negative tests, we correctly pass them but mapping for error string is not done in hive

**nero_eth** 14:19
Two topics that I'd like to hear opinions on:
1. How many BALs (for how many blocks) will clients keep (e.g. treated similarly as receipts - using txlookuplimit or enforce a minimum)?
2. What are clients' thoughts on the optimizations:
There are 3 optimizations (besides sync): parallel loading from disk, parallel execution and parallel post-state root computation. As we've heard in the last breakout call, geth ( <@427903869226582018> ) and nethermind ( <@348512261955911691> ) have started to implement parallel state root computation. Iirc Erigon mentioned to start looking into / implementing parallel execution. I'm interested in, which ones are priorities to you and how complex is each optimization?

**icree23** 14:46
<@796570016966770688> <@762919002196410400> should we raise a pr to eest concerning error mapping for reth ?

**nero_eth** 15:13
What's the error you observe?

**icree23** 15:16
Not an actual error, we need mapping for reth specific error to eest for passing the invalid cases.Wht <@429719902363058177> referred previously

**raxhvl** 16:02
Reth's error messages for eest framework.

**raxhvl** 16:04
Would be awesome! Here is how besu did it: https://github.com/ethereum/execution-spec-tests/pull/2312

<@796570016966770688> will confirm what repo you should use, eest repo is being merged.

**nero_eth** 16:19
Ah sorry, I read EELS!

**m0_ox** 16:42
Well the EEST framework is _in_ EELS now! 😅 It's a much nicer experience when you get used to it but yes, it would be good to get all the mapping updated. `ethereum/execution-specs` now has eest as a package inside of `packages/*` directory. This is the place where we should add these. We've been working on finalizing this merge between the repos this week.

**m0_ox** 17:34
I think we have one more large refactoring PR for package [renaming] that hasn't come in. So as long as you don't mind rebasing you can work on this whenever but it may need a rebase depending on when it gets in.

**m0_ox** 17:37
We should be up and running again just like before by early next week if not Monday.

**m0_ox** 17:42
Hmm would removing granularity help here? i.e., https://github.com/ethereum/execution-specs/pull/1661

**m0_ox** 17:43
This is another option just to get everyone that is invalidating not have to map to specific reasons just yet and pass these tests


### 2025-10-27

**matkt0** 05:26
Besu is currently working on the state root in parallel. We already have transaction parallelization without BAL so it shouldn't be too difficult to adapt it for BAL

We have configurable history. We usually keep the last 512 states in cache so maybe something similar. Just a thought.

**jwasinger** 05:49
> How many BALs (for how many blocks) will clients keep (e.g. treated similarly as receipts - using txlookuplimit or enforce a minimum)?

For now, we keep any that we also have the block for.  That may change in the future.

> 2.

Parallel loading from disk is not something we really think about, as the db/OS handles that for us.

Parallel tx execution was pretty straightforward to implement in Geth: we just naively attempt to schedule each tx simultaneously.  And the Go runtime seems to do a decent job, because the performance is vastly improved compared to serial execution.

Right now, the parallel state root calculation is the most complex piece and also the performance bottleneck.  And the slowdown here has to do with the fact that we can no longer warm modified trie nodes from disk in the background while we do serial tx execution.  So with BAL, the state root calculation takes a much larger IO hit.  I'm working on some optimizations here, but they're not complete yet.

**marchhill** 12:46
Hey <@762919002196410400> <@796570016966770688> I think there are a few potential SELFDESTRUCT edge cases not covered here for OOG and static calls. Had to make quite a few changes to match the spec https://github.com/NethermindEth/nethermind/pull/9425/commits/dc8e5d6a4ecc09ee64e5d54a2b03dcc3cad1402e

**m0_ox** 18:17
As of this morning, we "functionally" completed The Weld™ (merging EEST and EELS into `execution-specs`) related to BALs development. I recreated `forks/amsterdam` to include the updated changes and have rebased the BALs feature branch on top of this so we should be good to start adding new test cases and making updates to the spec. And this is now all done in the same repo! 🙂

There's a bit of a hiccup for our feature releases flow for tests that we are working to iron out (BALs is a feature release for us)... but we are working to iron this out ASAP and we'll be able to have a new BALs release very soon. As of this morning, PRs for test cases are very welcome to `execution-specs`! cc: <@762919002196410400>


### 2025-10-28

**christine_dkim** 15:10
did the bals devnet go live?

**qu0b** 15:11
Still debugging and improving the devnet stack. Will share here when the config is running smooth asap


### 2025-10-29

**matkt0** 06:22
Do we want to have the coinbase modification  https://github.com/fselmo/execution-specs/pull/21 in the next devnet ?  Because I don't think we have tests for that and the PR is not merged yet

**qu0b** 06:31
If I remember it correctly we agreed to include it in the devnet in the last call, or <@792404665068158998>?

**nero_eth** 06:31
Yeah, let's include them 🙂

**qu0b** 06:34
Can we have tests for it / are there tests for it?  <@796570016966770688>

**matkt0** 06:47
Yes if we can have tests before it will be nice

**draganrakita** 09:15
<@680337202521440470> <@577788234810130432> there are already few test with zero reward that would fail, have linked them somewhere above

**matkt0** 09:35
I think it is this one https://discord.com/channels/595666850260713488/1364000387195076608/1430554338182561843

**matkt0** 09:35
because we didn't merged yet the coinbase modification but we are passing the tests .

**qu0b** 09:38
Can we get a thumbs up on this message once you are ready and have merged the change to your `bal-devnet-0` branch <@429719902363058177> <@680337202521440470> <@427903869226582018> <@348512261955911691>

**matkt0** 09:39
<@465903001156976682> want to verify that we are passing coinbase tests before merging the PR on the branch

**qu0b** 09:39
sounds great 👍

**nero_eth** 10:08
Specs also had an issue with coinbase tracking in the case when there are transactions but the prio fee is zero.
<@762919002196410400> raised that here:
https://github.com/fselmo/execution-specs/issues/24

I fixed it here:
https://github.com/fselmo/execution-specs/pull/25

**nero_eth** 10:14
I would like to hear opinions on this PR to the EIP:
https://github.com/ethereum/EIPs/pull/10634#issuecomment-3458463929

It proposes to:
addresses: bytes -> bytes20
storage keys: bytes -> uint256
storage values: bytes -> uint256

The first is more a clarification. In the specs, we already use bytes20, iirc.
For storage keys and values, we'd only have it uint256 in the bal, not like internally.

Also, just to double-check, clients use uint256 for balances, and not uint128?

<@427903869226582018> <@680337202521440470> <@429719902363058177> <@465903001156976682> <@348512261955911691>

**draganrakita** 10:21
because we didn't merged yet the

**jwasinger** 11:35
My understanding with this change is that it just introduces a maximum size for these values, and otherwise should not change the implementation.  for geth, we were effectively already using the types suggested here (I'm guessing it's the same with the other clients)

**matkt0** 12:14
yes we are also using uint256 for balance

**draganrakita** 12:25
Having more balance than u128 is not possible on mainnet (Whole circulation is not enought to overflow it), so bal with balance more than u128 is invalid.

**draganrakita** 12:28
Only comment i have is about storage key/value, should it be bytes32 (In EIP-2930 it is marked as bytes32) (Have left a comment in PR)

**matkt0** 12:56
I think it's ok to have uint256 in the bal specification for balance if the client are using that in the EVM . It's maybe better to match the same type in BAL

**draganrakita** 12:59
Sure, dont have a strong view on this, i think u128 was used to take less space (with ssz) but with rlp this does not matter.

**b.hartnett** 13:04
Yes it should be uint256 to be consistent with how balance is defined in other places.

**nero_eth** 13:05
Perfect, I'll then go ahead an merge it.

**m0_ox** 13:21
Yes I will make sure we refill the tests with the correct spec changes

**draganrakita** 18:14
Just pushed the change to bal-devnet-0

**draganrakita** 18:17
It look like we are in final stretch before devnet-0


### 2025-10-30

**m0_ox** 22:46
Just to update here, waiting on final word to merge these new test cases here: https://github.com/fselmo/execution-specs/pull/23. Next step is to move the entire feature branch to `ethereum/execution-specs` under branch `eips/amsterdam/eip-7928` rather than it being on a fork so we can make the next release from EELS. Refilled tests with the updated specs and these additional cases should be out very soon.

The specs also need to have some eyes with regards to when accounts are added to BAL with regard to certain contexts like call (see relevant conversation in thread [here](https://discord.com/channels/595666850260713488/1432349632616337520/1433558775393947719)). It would be good to try to iron this out as well in the specs before the next release.


### 2025-10-31

**m0_ox** 02:56
PR created against `ethereum/execution-specs` with appropriate feature branch [here](https://github.com/ethereum/execution-specs/pull/1719). Just need to iron out the remaining questions around the specs and we can re-fill and make a new release soon. We're all caught up with the recent updates there and should use this as the development for both specs and tests now.

**nero_eth** 11:02
I've opened this topic a while ago but it might make sense to revive the discussion.

Essentially, should we add a list with gas_used values for transations into the BAL.
This would allow clients to prioritize big transactions during parallel execution avoiding that they are scheduled late in the process.

Curious to hear client teams' thought on this topic.

**jwasinger** 11:21
it feels like it would be useful:  if we had this information, we would prioritize the heavy txs for scheduling.

**jwasinger** 11:22
but it's also something where it would be nice to have supporting pathological benchmarks to quantify the speedup in worst case blocks

**jwasinger** 11:24
right now in Geth, I just blindly schedule every tx at the same time and let the Go runtime decide how they are actually executed.  For the general case, that's "ok" (the state root calculation is the bottleneck I am trying to address atm)

**nero_eth** 11:33
imagine a gas limit of 30M, you have 8 cores for execution and there's a block with 466 30k gas transaction + one 16M transaction.
What you would want to avoid is using all 8 cores to execute the 1450 light-weight transactions to only then start executing the heavy transaction.
Essentially, instead of getting an execution time of `max([16M, 66x30k, 66x30k, ...])` you would get `max([58x30k + 16M, 58x30k, 58x30k, ...])`.
Here, because the big transaction was scheduled last, it's executed on core 1 that already executed 58 light weight-transactions.

What you want to do is applying a greedy mechanism to tx sequencing starting from a list of transaction ordered by size desc.

**nero_eth** 11:38
you can play around with it:

```python
gas_used = [30_000]*466 + [16_000_000]  # example block
M = 8  # number of cores

# Sort txs by gas_used descending
txs = sorted(gas_used, reverse=True)
loads = [0]*M  # total gas per core

for g in txs:
    # assign tx to the currently least-loaded core
    i = loads.index(min(loads))
    loads[i] += g

print("Per-core gas:", loads)
print("Estimated execution time:", max(loads))
```

**qu0b** 11:41
Would it be a possibility to encode this information positionally in the BAL instead of adding a integer with the gas amount?

**nero_eth** 11:50
not really. You could track gas_used but since we map from address -> change -> (tx_id, post_value), we cannot just sort addresses by the time they are needed in a tx. This would work if we did tx_id -> address -> (change, post_value), for example.

**draganrakita** 11:52
It is interesting, but this becomes less relevant with 100M blocks (or more) and limit on 16M per transaction. The worst case (If my thinking is okay) in this setup of 8 threads is if exec core does two big 16M txs

**nero_eth** 11:54
I would assume a greedy distribution over cores based on their gas used would always be helpful no matter of the gas limit. You could always end up with transactions being well parallelized but suddenly a single big transaction blocking a core at the end while other cores finished already.

**draganrakita** 11:59
If there is stealing task scheduler, worst case would be if last task that can be executed is a big one (takes most to execute) but as limit per task is 16M, granularity of task is small enough so that delay on this task can be 16% on 100M gas block ( 25% for 60M block)

**draganrakita** 12:01
Imagine having a quee where core pops the task and execute it, the problem is only if last task is the big one as it will not be schedules in nice way.

**nero_eth** 12:03
Right, but with having the gas_used, we could do better:
Imagine a block with 8x 10M transactions and 1x 16M:
Worst-case you end up with 10 + 16 load on one core, best case would be 10 + 10.

**draganrakita** 12:06
Lets go thought this example.
Depending on how much cores you have:
4 cores, worst case (biggest core has 36M gas):
* 3 cores 2 x 10M
* 1 core 2x 10M + 16M
4 cores, best case (biggest core has 30M gas):
* 2 core 2x 10M
* 1 core  3x 10M
* 1 core 10M + 16M
So diff on worst/best case cores is 17%
(Edited with correct numbers)

**garyrong** 12:08
We can use the Gas-limit field in the tx for the heuristic? It's not accurate, but should be valuable

**nero_eth** 12:08
we could but this can then be tricked and wouldn't help us in the worst-case

**nero_eth** 12:09
it becomes more effective with more cores, yeah.

**garyrong** 12:10
well, it's hard to trick this field. We apply the block gas limit on the sum of tx.Gaslimit. If someone crafts the tx with huge gas limit but 0 gas used, it won't hurt us too much

**garyrong** 12:10
The block is lightweight as well

**qu0b** 12:12
doesn't work stealing in most implementations or lightweight go co-routines keep the effectiveness consistent no matter the core count?

**qu0b** 12:13
or can we not leverage that effectively because transactions need to be executed sequentially (within one tx)?

**nero_eth** 12:17
but in the above example you could specify 16m gas limit (and consume 10M) while another transaction specifies 15M and consumes that. Your 15M transaction would be scheduled after the 10M one. 
I mentioned the gas limit as a heursitic in the post I replied to above. Furthermore you can use the BAL size for that tx (convert bal to tx -> bal entries mapping and check the size), which gives you better results than the gas limit (I checked that once).
Even better but complex, you use the balance diff in the BAL to approximate the gas used for each transaction.

Eventually we need a mechanism that also works in the worst-case and my feeling is that using the gas_limit might just leave efficiency on the table or we get to weird edge cases where tricking execution with too-high gas limits becomes a worst-case block.
The simpler solution would be just adding the gas used values, even though this adds additional data to the BAL.

**draganrakita** 12:22
btw gas pricing on storage with bal becomes a lot different so 10M does not mean N amount of ms to execute

**draganrakita** 12:23
Would agree that gas limit is not great heuristics as a hint as it can give you false info

**garyrong** 12:23
> but in the above example you could specify 16m gas limit (and consume 10M) while another transaction specifies 15M and consumes that. Your 15M transaction would be scheduled after the 10M one. 
> 
I don't think it matters. Given that we can utilize multiple cores and these two transactions are all "heavy" ones. They will be scheduled with basically same priority. 

If the transaction allocates a significant amount of gas limit, it should be scheduled with high priority. It doesn't really matter how much it eventually consumes. 

The worst case is: if the tx claims x gas and uses all of them, then the block execution time is long. But for the case the tx claims x gas and only use 1/10x, it's an additional bonus to execute block faster than your expectation

**garyrong** 12:24
We try to limit the block execution time with block.GasLimit, and the worst case is block.GasUsed == block.GasLimit. The worst case matters at the protocol level.

If block.GasUsed < block.GasLimit, then it's a bonus for the block execution

**garyrong** 12:25
I feel adding an extra field "gasUsed" to BAL is a bit redundant and not that worthwhile

**nero_eth** 12:26
I can see that argument, but you're not actually faster than your expectation in executing if the 9/10 of the gas are consumed by another txs.

**nero_eth** 12:27
I do see the argument it being not worth the data footprint it would add compared to gas_limit doing good enough(?)

**garyrong** 12:28
How? If the gas limit is already claimed by tx_a, then we have deducted it from the global block gas limit.

**nero_eth** 12:28
It's free'd for consecutive transactions again

**nero_eth** 12:29
I assume 1/10 is actually consumed, then, after executing the tx, we have 9/10 gas available again for the rest

**garyrong** 12:29
No? When a block is constructed, if the sum_of_gasLimit of txs exceeds the block.GasLimit, then no more txs can be added, regardless of how much gas is actually used

**nero_eth** 12:30
Tx must fit into blocks counted against the cumulative gas used up to that point but not against the sum of tx gas limits.
Many blocks have `sum([tx.gasLimit for tx in txs]) > block_gas_limit`

**garyrong** 12:33
oh shit, you are right.

**garyrong** 12:34
Okay, then ignore my comments

**nero_eth** 12:37
Does this change your opinion on the gas_used in the BAL?
My feeling is that adding gas_limit allows us, for every block, to get to the same (most-efficient) distribution over cores across clients by using a greedy distribution mechanism.

**garyrong** 12:49
Yeah, gasUsed is probably the most accurate way to identify the heavy txs. It introduces 8bytes for each txs I guess the overhead should be acceptable. It just feels a little bit redundant with the ones in the receipts

**nero_eth** 12:57
This would be the EIP change if we would go with gas_used values in the BAL:
https://github.com/ethereum/EIPs/commit/6c56dd3944ad9c75d40f02d4b19544f44fe14b97

And here're the spec changes:
https://github.com/fselmo/execution-specs/pull/32/files

I will put this PR on the agenda of [next week's breakout call](https://github.com/ethereum/pm/issues/1787). 

cc <@796570016966770688> <@762919002196410400>

**m0_ox** 17:08
Will take a look. I left a note on there, can you PR this to `ethereum/execution-specs` branch with the same name? We moved over there, instead of my fork of EELS, so we can make releases when we are ready to now.


### 2025-11-03

**m0_ox** 19:21
[bal@v1.4.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.4.0) release was just cut. This release fills all tests from previous forks for Amsterdam with block-level access lists. There's a very good chance this will reveal edge cases / discrepancies in specs and implementations across clients but this should hopefuly help us all align and sniff out where these discrepancies remain.

It also includes updates to the BAL-targeted test cases we have been working on _for_ EIP-7928 including updates to the coinbase logic we discussed in the breakout, tests for withdrawals, and some more account access, precompile, and storage tests.

As always, update here with any questions on issues you run into.

**draganrakita** 20:14
[bal@v1.4.0](https://github.com/ethereum

**m0_ox** 23:39
There already some spec changes for these so expect a patch release very soon.


### 2025-11-04

**garyrong** 05:23
Hi everyone,

I recently ran a benchmark to evaluate the potential speedup achieved by including read locations in the BAL. The results show that these read locations can provide a significant performance improvement.

Please review the report and run the same benchmark on your implementation. Since different clients may use different database engines, the results could vary.

https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/S1Y-mjBkWe

**raxhvl** 06:59
What factors contribute to saturation around 32 threads?

**nero_eth** 07:24
Let me try to interpret that:
You used 1m storage keys (1m*2100 ~= 2b gas limit), but this would scale quite linarly if using less (or more) storage keys, e.g. for a more realistic gas limit of 250m.
The **gains are a 8x** for such worst-case read-heavy blocks doing a bunch of SLOAD from random storage slots within one account.
**E.g. at 250m gas we would get from 5.64s to 0.35s.** Still using 4 threads as the baseline. If we set the baseline to 16 threads, then we get from 2.5s to 0.35s.
The worst-case BAL (containing 120k random storage slots) is 3.6 MiB. With 50Mbits upload, it'd take roughly 0.58s to upload.

**garyrong** 07:32
I think it's limited by the physical structure of SSD

**garyrong** 07:33
> You used 1m storage keys (1m*2100 ~= 2b gas limit), but this would scale quite linarly if using less (or more) storage keys, e.g. for a more realistic gas limit of 250m.
yes

**garyrong** 07:36
yes, i think it's correct. We still need the performance numbers from other clients, ensuring we are aligned with each other

**lukaszrozmej** 08:49
Might be CPU too, 14700k has 8 p-cores running 16 threads and 12 e-cores for additional 12 threads, giving total 28 threads to work with. Not sure if I/O used was sync or async.

**arnetheduck** 11:39
what are the prospects for dropping BAL data from historical archives? is it feasible in the current design?

**garyrong** 11:41
Yes, but i guess mostly due to the NAND channels in the SSD. CPU probably also plays a role here.

**jwasinger** 11:55
Yeah, they can totally be dropped for archive nodes.

**matkt0** 13:02
I think it will nice to test it with XEN contract transaction . they have a lot of SLOAD

**garyrong** 13:14
XEN contract transaction also has a lot of SStore. I think the worst case is the read-heavy transaction, it's what i have simulated (all ssloads) in my benchmark

**matkt0** 13:20
I don't know if it's only SLOAD. From what I heard it depends on the client (some clients the issue was more related to SSTORE)

Have you tried organizing read requests in parallel based on their keys? For example, to optimize the block cache trying to read all the storage from the same contract at the same time. I'm not sure if Pebble works the same way as RocksDB, but I'm wondering if prioritizing reads based on their keys could help optimize the blockcache usage during read operations.

**jochembrouwer** 13:39
XEN contract is the largest contract by storage trie size. In the transactions which perform slow on some nodes, we see that a lot of SSTOREs are utilized. In particular, there is also a write to a non-existing slot writing the zero value. For the gas schedule we have to lookup the original value (value of the slot at the start of the transaction). For some clients, reading non-existent storage slots is a slow operation, and this SSTORE causes a lookup to a non-existent slot.

**garyrong** 13:40
In theory, attacker can deploy multiple contracts and access the storage slots from them. We always need to tackle the worst case. The cache locality is something we need to avoid in the benchmark

**garyrong** 13:42
Yeah, but Sstore is much more expensive than the ssload right? My gut feeling is for the mainnet now, a block will all ssload will be even slower

**matkt0** 13:45
yes I agree with you, it was just to have an idea of the performance we can have in a worst case with much more locality . for example I saw that XEN is doing everytime 4 SLOAD that are clause to each other . But maybe not important to test it. just curious

**jochembrouwer** 13:46
The SSTORE case for doing a no-op is actually the same cost as SLOAD https://eips.ethereum.org/EIPS/eip-2200

**jochembrouwer** 13:47
But yes, for clients where reading non-existent keys is slow a SLOAD block might be problematic. However for the XEN txs we also have to take into account that it writes a lot of storage and therefore has to pull a lot of intermediate trie nodes from disk

**matkt0** 13:50
with the state root in background we can also batch the intermediate trie nodes read (several paths in //)

**samwilsn** 19:41
Where do we put the state tracker in EELS?

**draganrakita** 19:46
By "read location" do you mean current structure of BAL (storage reads and empty accounts)?

**nero_eth** 19:53
I'd assume so because the simulation was being done reading 1m random storage slots from the same account (which has no empty accounts in this case), and the unmodified state locations have often casually been referred to as "the reads".

**draganrakita** 19:55
Wanted to double check, would assume the same, but it is slighlty confusing. Results does make sense. Thanks


### 2025-11-05

**garyrong** 00:06
Yes

**garyrong** 00:07
But I would appreciate if you guys can also make the similar simulation, as we use different types of database and the results may be slightly different

**matkt0** 07:59
it's something we want test but maybe not in the coming weeks

**lukaszrozmej** 08:23
Have we looked into how BAL's compress? Would they compress better if sorted by Address?

**nero_eth** 09:20
Compression efficiency with Snappy is at around ~65% but having many addresses (e.g. stablecoins, defi pools, etc) being accesses in multiple transaction allows for nice deduplication. 
Also, it may be handy in the future for partial stateless nodes that only follow the state diffs of specific accounts.

**fradamt** 09:26
> Besides, the concurrent read performance saturates around 32 threads, showing no significant gains with higher concurrency. This indicates that the BAL with read locations can provide noticeable benefits before the network's block gas limit increases to 512 Mgas.

Is it worth adding storage reads if we think they won't be useful as the min number of txs per block increases to >= 32?

**nero_eth** 09:36
### **EIP-7928 Breakout #6** call — [Nov 5, 2025, 14:00 UTC](https://github.com/ethereum/pm/issues/1787)
Countdown: <t:1762351200:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Clarify CREATE and CREATE2 handling (since last breakout)
* Spec changes & proposed changes:
* Client and devnet updates
* Optimization possibilities
* In-person session during Devconnect

**garyrong** 09:41
it's an interesting topic. I think we need to re-evaluate the read performance at that time. 

With the 512 Mgas block, we can achieve that we at least have 32 txs. However, as we gradually raise the gas limit, the eventual state size remains uncertain.

**garyrong** 09:44
However, in general, the benefits gained from bal-reads will decrease as the gas limit increases.

**nero_eth** 11:44
Another potentially interesting experiment would be re-running Gary's benchmarks on a state of 2x (or more) the size of today (288 GiB -> 576 GiB).
cc <@353136597522448385> <@703742742135570499>

**nero_eth** 14:00
## EIP-7928 Breakout happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**raxhvl** 14:28
Erigon hive integration

**matkt0** 15:06
just thinking that if we have a transaction with a lot of SLOAD. It’s different than having a transaction with a lot of SSTORE. Because if you have a lot of SSTORE you will have more intermediate nodes to read in the state root computation step+the read of the gast cost . So if we do state root background computation at the same time as we do batch reading it will increase the amount of IO. One SLOAD is only one read with a flat db but one write can be more as you need to climb the trie. So what is the wort case a block full of SLOAD or full of SSTORE ?

**garyrong** 15:14
but sload is 10 times cheaper than sstore

**qu0b** 15:15
Following up on the call I've added a debug endpoints section <https://notes.ethereum.org/@ethpandaops/bal-devnet-0#Debug-Endpoints>

It would be great if all clients could provide a debug endpoint with at least their generated BAL.

**garyrong** 15:15
with all sstore, we can indeed prefetch the intermediate nodes at the background, in this case read-list is not useful;

but with all sload, we still have to tackle this heavy block

**garyrong** 15:16
we need to make sure bal can be beneficial for all scenarios

**matkt0** 15:20
So, in a situation where we have one transaction with a lot of SLOAD operations, while other transactions are not doing much SLOAD, the read operation can still be useful. For this scenario, we should keep it.  

The gas_used could also be helpful here. If we detect only one or two transactions using too much gas, we could start batch reading, because there’s a higher chance we are in this kind of scenario. However, if the gas_used is more evenly distributed across transactions, maybe we don’t need to start batch reading. I’m just thinking out loud

**garyrong** 15:23
For clarification, I think the ultimate goal of BAL is to push the network gas limit safely. It’s why I say BAL should be beneficial across different scenarios, otherwise the worst case can be exploited

**matkt0** 15:24
Yes I agree what I'm saying is we should maybe use the info we have in bal in a different way regarding the kind of block we have. So I'm saying having the read in BAL but no use them everytime

**m0_ox** 15:30
Relatedly, and also from the breakout, for quicker `hive` fail checks if clients could debug log their full BAL on failures (to compare with the test vector BAL) this would be very useful 🙂


### 2025-11-06

**cperezz.eth** 09:06
Hey! Happy to run that in bloatnet (2x mainnet state size atm). 

Do you have any set of tests/benchmarks we can run via `execution-specs` or similar? What exactly do you want to get out of this? Metrics like performance? Or IO/bandwidth etc.. ?

**cperezz.eth** 09:06
<@402853454126776320> <@680337202521440470> for SSTORE/SLOAD we already have some results in bloatnet. See: https://grafana.observability.ethpandaops.io/d/fezrrtv924cu8e/opcodes-benchmarking-stateful?orgId=1&from=2025-10-23T07:59:21.152Z&to=2025-10-23T10:51:04.491Z&timezone=browser&var-posgreSQL=benuragv7iuwwb&var-ClientName=$__all&var-TestTitle=$__all&refresh=auto


Soon to have a lot more data and test cases!

**nero_eth** 09:11
Great!
Gary has a reference to his code in his post. Best we'd just re-run it with bloatnet attached. It's not EELS tests but more low level tests on parallelizing ssd access on Ethereum data

**nero_eth** 09:12
^ thats the post

**nero_eth** 09:18
Continuing the discussion during yesterday's breakout on adding `gas_used` values into the BAL, I tried modelling it here:
https://hackmd.io/@Nerolation/HJe-yyc1Zl

It's true that the overhead (best case compared to worst-case) will never be worse than 16.67M gas but I think there's still potential in going from ordered list scheduling to greedy scheduling.

**cperezz.eth** 09:50
Will forward with Gary via DM then and get back here with results

**draganrakita** 13:06
I dont think it is worth exploring this any more, we are talking about worst case (drop of 25% is parallel exec is nothing if we have 3x reduced the time) of not usual case (one big tx at the end of block). And optimizing this not usual case is not worth imo.

**nero_eth** 13:22
It's true that everyday blocks look different but we have to consider the worst-cases here. This means that in the future, to measure worst-case blocks execution times, we need to think in the realms of "ordered list scheduling" vs "greedy scheduling" with the latter being simpler to reason about.
Where are the 25% from? 
In my model it's 39% at 8 cores and a gas limit of 300M.

**draganrakita** 13:24
25% for 60M block and 16M tx.

**draganrakita** 13:31
Optimal number of gas on 300M block on 8 cores is 37.5M, this is 8x the speed up
worst case if one core is 53.5 (37.5+16) this is still 5.6x speedup.

**draganrakita** 13:33
Optional number of gas on 300M block on 4 cores, is 75M, this is 4x the speed up
worst ase if on one core is 91M (75+16) this is 3.2x

**nero_eth** 13:43
I see! Wouldn't you say going from 8x to 5.6x is a quite significant drop that limits further scaling as we focus on worst-cases?

**draganrakita** 13:52
It is big, maybe it will be good to consider, but speeding up verification by 8x does not help with building of block, and this factor is not going to be exact with all that is happening on one machine, having leeway is maybe good.

**nero_eth** 14:02
true but for local builders nothing would get worse at least and those that have the resources to build that big blocks would probably be happy if we let them. Agree, we need leeway but this feels like we're leaving potential on the table.

**nero_eth** 14:22
I tend to agree with you <@429719902363058177> . Especially since the worst-cases under "greedy + reordering" is not significantly better, it might just nbe worth it.

**nero_eth** 15:07
I still need to think about it more, but here’s how it looks so far:
If we assume homogeneous node hardware (same number of cores; which might be overly unrealistic already) and validators gradually raise the gas limit to fully exploit greedy scheduling with reordering, we can achieve around 87.5% efficiency gains. If we can actually leverage that, not sure.
In contrast, with ordered-list scheduling, the worst-case execution time scales linearly with the block gas limit - which might be nice, even though it might leave some efficiency potential on the table.

**draganrakita** 15:27
When calculating how much smaller it is, it made me thinking, it is still the edge case, would assume there is not a lot of 16M transactions out there. It made me  change my stance and wouldn't be this strong agains it, maybe it is just adding it in one of follow up forks, just so people have time to explore how much is it needed.


### 2025-11-07

**nero_eth** 07:54
Thanks for the feedback <@429719902363058177> !
Curious what others think. We can discuss this during devconnect - please check out my post upfront.

**draganrakita** 10:56
Testing case request. This got triggered as a consensus bug in latest revm release.
Can we have a case with not enough gas for storage cold load on storage item that is part of access list?

**raxhvl** 10:58
You got it, we'll have it our next release.

**draganrakita** 11:00
Thanks!

**qu0b** 11:45
I would generally recommend, if possible, that clients add their block level access list calculation to the `debug_getBadBlock` endpoint. That way we can easily compare block level access list from the bad block `block.accessList` to the access list that the client generated `generatedBlockAccessList` to quickly identify the diff and see what went wrong. This is especially useful for tooling and debugging on devnets.  

Please let me know what you think

```go
type BadBlock struct {
    // The hash of the block
    Hash string `json:"hash"`
    // Block is the actual bad block
    Block json.RawMessage `json:"block"`
    // RLP is the RLP encoded block
    RLP string `json:"rlp"`
    // GeneratedBlockAccessList is the access list generated by the client importing and executing the block. Diff: Block.accessList <> GeneratedBLockAccessList
    GeneratedBlockAccessList json.RawMessage `json:"generatedBlockAccessList,omitempty"`
}
```

I added step 4.

```python
def validate_block(block):
    # 1. Verify provided BAL matches header hash
    import rlp
    provided_bal_hash = keccak256(rlp.encode(block.block_access_list))
    assert provided_bal_hash == block.header.block_access_list_hash
    
    # 2. Execute block and collect actual accesses
    actual_bal = execute_and_collect_accesses(block)
    
    # 3. Verify actual execution matches provided BAL
    actual_bal_hash = keccak256(rlp.encode(actual_bal))
    assert actual_bal_hash == block.header.block_access_list_hash

    # 4. Persist bad block
    if debug and actual_bal_hash != block.header.block_access_list_hash
      storeBadBlock(block, actual_bal)
```

**jwasinger** 11:48
Geth doesn't actually reproduce the entire BAL when verifying.  We just check that the state changes for each idx match between reported/computed and that the aggregate reads of the block match between reported/computed.  i.e. we don't reassemble all of the computed diff layers into the full BAL.

**jwasinger** 11:51
also, if doing parallel execution it's not guaranteed that the trigger-point for a bad block is consistent:  it depends on the order which txs were executed and the state root calculation completed, and what the first "bad block" error that happened to surface was.

**jwasinger** 11:58
actually, it should be possible to implement this endpoint for Geth in the case of the bad block (just re-execute the bad block with a flag to build the entire BAL from the parallel execution).


### 2025-11-10


### 2025-11-11

**marchhill** 11:18
hey <@796570016966770688> <@762919002196410400> <@792404665068158998>  I think I found a bug in one of the new tests, might be causing the test failures. the test is `tests/osaka/eip7939_count_leading_zeros/test_count_leading_zeros.py::test_clz_call_operation[fork_Amsterdam-blockchain_test_from_state_test-callcode]`

**draganrakita** 14:36
What is status on bal tests, last i remember there were few bugs in eels/eest tests so probably we need new test fixture (maybe 1.4.1?) (Previous [list](https://discord.com/channels/595666850260713488/1434985857823146059/1435007236563931166) of failed tests )

**raxhvl** 14:54
Thats correct, we're ironing out some issues on top of osaka. We're working on a patch release


### 2025-11-12

**m0_ox** 00:39
I just published a new patch @ [bal v1.4.1](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.4.1). I did some manual checking here on some of the reported cases from the last release and this looked stable enough for me to put it out there as the new baseline. As always, if you see any anomalies please reach out and hopefully we can iterate more quickly on specifics. I'm quite happy to iterate on new patches if we need them!

**raxhvl** 07:12
#  **v1.4.1 Test Suite**

ℹ️  With this patch **v1.4.1** release, you should be able to test:

## 1. Tests for Storage Read-Write Precedence h/t <@427903869226582018> 
- **test_bal_storage_write_read_same_frame**: Write precedence same frame
- **test_bal_storage_write_read_cross_frame**: Write precedence across frames

## 2. Tests for the Coinbase
- **test_bal_empty_block_no_coinbase**: Empty block and coinbase
- **test_bal_coinbase_zero_tip**: Zero tip to coinbase

## 3. Tests for Withdrawal

### 3.1 Basic Withdrawal Tests
- **test_bal_withdrawal_empty_block**: Withdrawal in empty block
- **test_bal_withdrawal_and_transaction**: Withdrawal with separate tx
- **test_bal_withdrawal_to_nonexistent_account**: Withdrawal creating new account

### 3.2 Withdrawal Behavior Tests
- **test_bal_withdrawal_no_evm_execution**: Confirms no code execution
- **test_bal_withdrawal_and_state_access_same_account**: Contract accessed + withdrawal
- **test_bal_withdrawal_and_value_transfer_same_address**: Value transfer + withdrawal to same address

### 3.3 Edge Cases
- **test_bal_multiple_withdrawals_same_address**: Multiple withdrawals accumulate
- **test_bal_withdrawal_and_selfdestruct**: Withdrawal to self-destructed address
- **test_bal_withdrawal_and_new_contract**: Withdrawal to just-created contract
- **test_bal_zero_withdrawal**: Zero-amount withdrawal
- **test_bal_withdrawal_to_precompiles**: Withdrawal to all precompiles
- **test_bal_withdrawal_large_amount**: Maximum u64 value
- **test_bal_withdrawal_to_coinbase**: Withdrawal to coinbase with tx
- **test_bal_withdrawal_to_coinbase_empty_block**: Withdrawal to coinbase in empty block

## 4. Tests for Transactions to Non Existent Accounts
- **test_bal_nonexistent_zero_value_transfer**: Zero value transfer
- **test_bal_nonexistent_account_access**: Reading non-existent accounts

## 5. Tests for Precompiles
- **test_bal_precompile_funded**: Precompile value transfer
- **test_bal_precompile_call**: Precompile contract calls

**draganrakita** 08:47
Nice, just tested it with revm and it is passing all new amsterdam tests, but still have additional 40 non amsterdam test failings

**draganrakita** 09:10
Nice, just tested it with revm and it is

**draganrakita** 09:11
One of those is, sstore of storage in staticcall should not be part of read set.

**mirgee** 11:44
**v1.4.1 Test Suite**

**m0_ox** 22:45
Fixed, thanks!


### 2025-11-13

**m0_ox** 22:33
[bal v1.5.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.5.0) is out with fixes and targeted BAL tests from issues reported by revm and besu (thanks <@429719902363058177> and <@465903001156976682>) and a few more. As always, give it a run and report any glaring issues here. The python specs have been changing a bit in design but these targeted tests should help us make sure we don't see the same issues pop back up again as the design changes.

**draganrakita** 23:16
[bal v1.5.0](https://github.com/ethereum


### 2025-11-14


### 2025-11-17

**nero_eth** 12:03
### **EIP-7928 Breakout #7** call — [Nov 19, 2025, 14:00 UTC](https://github.com/ethereum/pm/issues/1810)
Countdown: <t:1763560800:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Update on gas used values in BALs (rejected)
* Syncing and BALs (pruning?)
* Client and devnet updates

**draganrakita** 13:02
Another topic that I would like to talk about is bal over p2p aka persisting of BALs. Not sure if this was discussed previously. Have talked with the team and most logical things for us is to not serve it over eth p2p, to not store it at all.

**jwasinger** 13:15
if it's not served over devp2p, then BALs cannot be used for the removal of snap sync healing phase.

**jwasinger** 13:17
IMO it makes sense to keep and serve them for recent N blocks, so that we can greatly simplify snap sync

**draganrakita** 13:17
Should they be part of snap sync?

**draganrakita** 13:18
This is hard to enforce last N blocks, maybe having it optional could work?

**qu0b** 13:19
The BAL is part of the block right? So wouldn’t it be persisted and propagated the same way a block is?

**jwasinger** 13:20
I think just having a message to query them by block hash from a node would be nice

**qu0b** 13:21
You want just the BAL without the block?

**draganrakita** 13:21
Adding it to db will increase db footprint so we need to treat it differently, to drop it

**qu0b** 13:22
You want to compute them on demand?

**draganrakita** 13:22
Look at them like a blobs, they are used to sync then dropped.

**qu0b** 13:24
What is the storage impact we are talking about here?

**qu0b** 13:24
Will a super node or archive node treat this differently?

**jwasinger** 13:25
roughly 2x the current block size

**jwasinger** 13:25
it's significant

**qu0b** 13:26
Even with compression?

**jwasinger** 13:27
I'm not factoring compression here

**qu0b** 13:28
Seems a bit early to be optimizing for this imo lets first get some numbers on just storing the block with BALs?

**qu0b** 13:29
Maybe worth adding to the call agenda

**draganrakita** 13:30
> Seems a bit early to be optimizing for this imo lets first get some numbers on just storing the block with BALs?
We talked about this in Berlin, consensus was to drop them from db, so this is nothing new and it looks logical. Discussion that i wanted to have is about p2p

**nero_eth** 13:44
Will put that on the agenda!

**qu0b** 13:52
Have we looked into the compression ratio?

**qu0b** 13:52
Just curious now

**qu0b** 14:05
The reason I said early is because imo we should focus on getting a stable devnet release from all clients where they can generate valid BALs and this seems like something we can focus on for a later devnet

**draganrakita** 14:31
I will need to ask, for us it could be a more effort to save it to db than to just drop it.

**qu0b** 14:35
I see, interesting

**pk910** 18:38
It sounds strange, how can reth drop the BAL?
It is part of the block body and we don't have optional fields, so when dropping the bal at some time you'd need to recalculate it on the fly to serve api or p2p block requests?
Recalculating it seems also really expensive, as you need the prestate to distinguish between storage reads & updates?

**m0_ox** 20:44
[bal v1.6.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.6.0) was just released with many updates and reenforcing tests for the specs. As always please flag anything that may come up.

**m0_ox** 20:47
I am going to focus on making sure hive can run these now as it seems to be having some issues. It will be good to get this working so we can see some real numbers in the dashboard.

**m0_ox** 21:20
Hive changes are looking good 👌🏽


### 2025-11-18

**m0_ox** 01:09
This is an old run I believe 🤔. The manual run after updates is still running.

**jwasinger** 06:22
I've tried to implement this in Geth, but it makes the parallel-execution+stateroot codepath so convoluted that I don't think it's worth it unless it can somehow be done cleanly :/

**jwasinger** 06:46
the reason it makes it convoluted is because we have to continue tx execution and state root computation even after we hit a mismatch that would render the block invalid.

**jwasinger** 06:47
it's not entirely infeasible.  I think it just makes the code harder to reason about, and it's already pretty nontrivial

**draganrakita** 13:16
[bal v1.6.0](https://github.com/ethereum


### 2025-11-19

**nero_eth** 14:00
### EIP-7928 Breakout happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**qu0b** 14:06
<https://github.com/ethereum/pm/issues/1810>


### 2025-11-20


### 2025-11-21

**b.hartnett** 02:38
It turns out that defining the BAL StorageKey and StorageValue as UInt256 is more space efficient than Bytes32 for small value storage keys. For example the rlp encoding of slot 1 when encoded as UInt256 takes only a single byte where as rlp encoding the same value as bytes32 takes 33 bytes. If I am not mistaken, the BAL sizes will be lower if we use UInt256 instead.

**b.hartnett** 08:21
The difference is due to encoding the leading zeros into the bytes32 value. The leading zeros are omitted when encoding the data as a number.

**jwasinger** 08:29
<@902806914252021830> my understanding is that RLP doesn't have types outside of strings and lists.  It doesn't matter if it's specified as a bytes32 or a uint256, it's just an opaque byte-string from rlp's pov

**b.hartnett** 08:34
True but I found that in the bal EEST tests we appear to be encoding 32 bytes of data for these small slots when we shouldn't be encoding the leading zeros which don't provide any meaningful infomation.

**jwasinger** 08:35
hmm yeah that's weird.  maybe there's a bug in EEST

**b.hartnett** 08:35
https://ethereum.org/developers/docs/data-structures-and-encoding/rlp#definition

**b.hartnett** 08:35
The RLP encoding function takes in an item. An item is defined as follows：
a string (i.e., byte array) is an item
a list of items is an item
a positive integer is an item

**b.hartnett** 08:36
I think a string of 32 bytes is different from a number which may or may not use 32 bytes depending on its value.

**jwasinger** 08:40
For storage keys (which i assume would be spec'd as 32 byte strings), the protocol already strips the leading zeroes before encoding them.  So I think the same rule would apply here.

**jwasinger** 08:42
we just need to be explicit I guess

**jwasinger** 08:42
I don't think it's proper to say that storage values are numbers in the spec.  They aren't

**b.hartnett** 08:42
I looked this up previously and seems like the yellowpaper defines storage slots as uint256 (numbers).

**jwasinger** 08:42
ahh

**jwasinger** 08:43
well then we should go with whatever the existing precedent is for this situation

**b.hartnett** 08:43
I think its bytes32 in the python execution specs. Either way the leading zeros shouldn't be included.

**b.hartnett** 08:45
The problem I found is that in nim the rlp encoding of a bytes32 value is always 33 bytes while the rlp encoding of a uint256 type can be a single byte for small values.

**b.hartnett** 08:47
Anyway here is my suggested update to the EIP <@792404665068158998>(second try but for different reasons this time): https://github.com/ethereum/EIPs/pull/10817

**nero_eth** 14:03
Thanks! Will look into it asap 🙂


### 2025-11-22

**m0_ox** 01:44
I released a new [bal@v1.7.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.7.0) with a fix to track the address in a contract init collision case. As always, make sure to flag anything here that looks off with the spec and we will keep updating.

**m0_ox** 16:41
^ Looks like <@&836981603216654336> has just 2 fails in hive 🔥


### 2025-11-24


### 2025-11-25

**m0_ox** 19:40
We need to align on blob parameter values for the tests. Since named forks are getting removed from the `blobSchedule`, how do we feel about using only the scheduled BPOs for now and updating this as new BPOs are scheduled? For now BPOs 1 and 2 are scheduled, so both filling the tests with, and configuring hive for, BPO2 params.

**m0_ox** 20:33
Actually we're reworking this in the test infrastructure, I'm just going to just turn off BPOs for now in hive for these simulators and we'll use Osaka's values for now.

**m0_ox** 22:51
Released [bal@v1.8.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.8.0) with one small update revealed from Besu tests on checking all static gas checks upfront before any state access in call opcodes (thanks <@465903001156976682>).

**m0_ox** 22:52
This also gave us a tag to point to that fixes setting of the hive env vars to not use BPOs (as we weren't when filling the tests, we shouldn't set them in hive just yet) and to remove the gas schedule for named forks. I tested this against Nethermind locally and it seems to fix the issue with blob tests. This is a configuration and not part of the test vectors so if this needs any more updating, we can configure this without a new release.


### 2025-11-26

**matkt0** 06:05
I see that the last run is from 24 <@796570016966770688> we didn't had a run yesterday ?

**m0_ox** 06:12
We're working to resolve some issues with the runners. Tests are running fine locally. Hope to get this back up by tomorrow. As soon as it's fixed I'll run a manual run and link the results here.

**marchhill** 11:37
hey <@796570016966770688> <@762919002196410400> <@792404665068158998> I think I've found an issue with the test `tests/cancun/eip6780_selfdestruct/test_selfdestruct_revert.py::test_selfdestruct_created_in_same_tx_with_revert[fork_Amsterdam-blockchain_test_from_state_test-outer_selfdestruct_before_inner_call-same_tx]`. It seems like there is a missing balance change for `0x03a972337966b66ef5e1f3158a8e698236895dac` that should be included
[attachment: selfDestructDiff.json]

**m0_ox** 16:13
The address `0x03a972337966b66ef5e1f3158a8e698236895dac` doesn't exist in the `post` state for that test. It shouldn't have a resulting balance in this parametrized case, no? This was a quick check but in this case it looks like the account is destroyed.

**m0_ox** 16:27
Yes I think this case has the address receiving `1` and then selfdestructing, sending the `1` away (outer call). Then it receives another `1`, also self destructs, but then reverts (inner call). The initial "outer call" remains which leaves it as self destructing. This is no net change at `bal_index=1` (balance starts at `0` and ends at `0`). The `selfdestruct_recipient_address` does have the balance recorded.

**nero_eth** 16:57
As agreed in the last BAL breakout call, clients may implement a flag turing "using state locations (= the reads) on and off". 
As soon as we have a client ready, we can start benchmarking the efficiency gains from having the reads in the BAL vs not having them, against a shadow fork of mainnet and bloat net. Ofc, this requires that the same client has already implemented the two optimizations: 
1) Batch IO using the BAL
2) Parallel execution

**nero_eth** 18:44
Is there a client that has already implemented the Batch IO optimization?

**jwasinger** 18:51
geth has

**jwasinger** 18:54
oh, you're talking about async loading the state reads.  I don't have that yet.

I'm still building out the debug_getBadBlock functionality for bal-diffs and fixing some interop issues that crop up when running a local devnet against the other clients.  But can add the reads afterwards

**nero_eth** 19:12
That'd be great!
Eventually, to benchmark reads, we'd need a client that is done with both, parellel execution + batch/parallel IO.

**m0_ox** 21:39
Last run is looking good https://hive.ethpandaops.io/#/group/bal?sort=coverage ! First 100% pass rate reached by besu 🔥 with others not far behind. Great work everyone.


### 2025-11-27

**matkt0** 06:08
not have yet the batch io optimization but we will work on it

**nero_eth** 15:51
### **EIP-7928 Breakout #8** call — [Dec 3, 2025, 14:00 UTC](https://github.com/ethereum/pm/issues/1822)
Countdown: <t:1764770400:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Storing BALs in block body vs. not storing them + define retention period ( <@628018527470616606> 's [comment](https://github.com/ethereum/pm/issues/1822#issuecomment-3586152796) for context)
* Opimizations needed for benchmarking usefulness of "reads" (=state locations) in the BAL
* Updates from specs-side, testing 
* Client updates


### 2025-11-28


### 2025-12-01

**jwasinger** 22:09
I'm looking at a consensus split that occurs between geth/besu when running a local devnet.  It appears in my case that calling `0x00..000` within a transaction creation context does not result in a read of that account for besu while it does for geth.

**jwasinger** 22:09
at least... I'm fairly sure this is what's happening based on a stack trace.  unfortunately the opcode-level tracing is not yet working in geth's BAL implementation

**jwasinger** 22:13
this is my kurtosis config: https://gist.github.com/jwasinger/4d5a5a1c45254e3034a9e3cb0bf4e1e9 . run `make run-registry` to spin up the devnet.

**jwasinger** 22:20
I can also send the block history directly if desired.  it's only around 330 blocks, so not too large.


### 2025-12-02

**jwasinger** 19:53
<@796570016966770688> I'm looking into the test failures in Geth.  I think there is an error in eest and other clients:  in the case where a create targets an account that already exists, the account is not being included as a read in the BAL.  Example of this is `paris/eip7610_create_collision/initcollision/init_collision_create_tx.json` where the account `0bd9880ecaea49ad90b4f001d4fe4c1930d18d67` is the target of a creation, which fails because there is already a contract at that address.

**m0_ox** 19:55
hmm which test release are you testing against? Is this the latest?

**jwasinger** 19:56
bal1.4.0

**m0_ox** 19:56
Yes this has been fixed

**m0_ox** 19:57
we're up to [1.8.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v1.8.0)

**jwasinger** 19:57
oh.. I'm a few release behind

**jwasinger** 20:13
Geth Test Failures

**jwasinger** 23:50
Based on my investigation of the test failures in Geth, it's also possible that this is a bug in Geth (call didn't have enough gas to actually read the target account, and Geth erroneously does anyway).


### 2025-12-03

**b.hartnett** 02:13
Will the BAL EEST tests get updated to reflect the changes here? https://github.com/ethereum/EIPs/pull/10817

**b.hartnett** 02:14
Basically the leading zeros should be removed from slots in the tests.

**nero_eth** 13:54
### EIP-7928 Breakout happening in 5 min:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**marchhill** 14:42
related to this EXTCODECOPY issue https://github.com/ethereum/execution-specs/pull/1825,  do we want to record the destination address in the BAL if the size is zero? It seems like we shouldn't but currently do cc <@792404665068158998> <@796570016966770688> <@762919002196410400>

**jwasinger** 14:49
yeah we do want to include it because the state read occurs even if the size of the code is zero

**marchhill** 14:53
hmm it doesn't seem to in nethermind codebase unless I'm missing it, might be an optimisation

**jwasinger** 15:54
how would you know that the code size is zero without reading the account from the db?

**marchhill** 16:19
I don't mean the code size, I mean the length which is passed as the last argument to the opcode. If that's 0 we don't need to read the destination address

**draganrakita** 16:33
Good edge case, as account gets warmed in any case, it should be put inside BAL.

**marchhill** 16:45
In that case maybe we should still include it if we get OOG on memory expansion (the issue I linked)? The account is warmed before we check for OOG

**qu0b** 16:53
So you're saying that if `EXTCODECOPY` is called with a size of 0 basically nothing happens and we don't need to read the address?

**qu0b** 16:59
I think thats a pretty nice optimization we could include if it doesn't have any edge cases

**draganrakita** 18:02
> In that case maybe we should still include it if we get OOG on memory expansion (the issue I linked)? The account is warmed before we check for OOG
Memory expansion happens before loading of account, not sure if this logic is correct

**draganrakita** 18:03
> So you're saying that if EXTCODECOPY is called with a size of 0 basically nothing happens and we don't need to read the address?
It is not nothing, that is my point, you need to warm this account in any case regardless if len is zero or not

**draganrakita** 18:03
warming means loading from db

**qu0b** 18:03
could you explain why we would need to load the address even if we don't copy anything `size` 0?

**draganrakita** 18:04
It would be consensus bug if you dont do it.

**draganrakita** 18:04
Rule as itself does not matter, but following the rule is what is important.

**qu0b** 18:05
so you're saying its because this is defined in a EIP, not because of technical reasons?

**draganrakita** 18:07
This way of loading of account was done from inception of EVM, it would be consensus bug if we change it. This is what i think that it should be included in BAL

**draganrakita** 18:07
This is code part: https://github.com/bluealloy/revm/blob/88298dbb9da6a523aa997fa1723b20bfc9b57acc/crates/interpreter/src/instructions/host.rs#L149-L182

**qu0b** 18:17
<https://github.com/bluealloy/revm/blob/77abd37dbd1280a131626cea00b40056a9d39cc1/crates/interpreter/src/interpreter/shared_memory.rs#L530-L533>

You load the account for gas accounting but otherwise you don't do anything

**draganrakita** 18:24
It does not update the memory, but loading of account does happen and it is read from db and put to inner evm journal state, in case of revm. It is considerd warm loaded after that.

**draganrakita** 18:25
Dont want to make a exception and edge case out of this

**qu0b** 18:25
Yeah, I get were you're coming from, just trying to wrap my head around it

**draganrakita** 18:27
Yeah, it would be a lot of work and break a lot of assumptions for revm. Would be best if we can just skip loading if len == 0 but this is consensus change to the instruction behavior.

**qu0b** 18:28
We do have to think about these types of edge cases, because with BAL we are enshrining them even deeper into the protocol

**qu0b** 18:29
So if we are enshrining a "unoptimized" version then its at least good to know about it

**potuz** 18:39
cc <@792404665068158998> <@628018527470616606> I'm told you guys want to move BALs out of the payload. If it's just to not store it and not have it part of the hash, the cleanest solution is to put it on the payload envelope in ePBS

**potuz** 18:40
```
class ExecutionPayloadEnvelope(Container):
    payload: ExecutionPayload
    execution_requests: ExecutionRequests
    builder_index: ValidatorIndex
    beacon_block_root: Root
    slot: Slot
    blob_kzg_commitments: List[KZGCommitment, MAX_BLOB_COMMITMENTS_PER_BLOCK]
    block_access_list <------------------------------------------------------------------- here
    state_root: Root
```

**qu0b** 18:41
So its stored on the CL?

**potuz** 18:41
no it won't be

**potuz** 18:42
if the idea is not to store it it does not make sense to store them either way. If we need to store them temporarily we can do this, but I would prefer if the EL does it cause it's a black box to us

**potuz** 18:42
we can send the list and the payload on the call to `notify_newPayload`

**pk910** 18:43
ELs still need to store it as the CL requests it to serve the ExecutionPayloadEnvelope later? 
It's not like the Envelope is a ephemeral comtainer?

**potuz** 18:45
cc <@363800010518822915> we're storing a blinded payload envelope correct? if we just add BALs there and not change our code we will be storing BALs forever right?

**potuz** 18:46
<@808969530608451584> my understanding is that now we are storing the CL requests

**potuz** 18:46
we store everything from the above except the payload

**lightclient** 18:46
For historical blocks, I think there needs to be a way for CL to backfill without downloading the BAL. Should only ever download BAL for blocks within the WSC?

**qu0b** 18:47
System Blobs incoming

**potuz** 18:48
if BALs are are added to this structure I would also remove them from the thing we commit to db. So there are only two options: 
1. We send the BALS to the EL to store and do whatever they want. And we need to add a method to recover them when serving full envelopes. 
2. We keep the BALS and store them separately like we do blobs or similar.

**potuz** 18:48
jinx

**qu0b** 18:50
system blobs without peerdas and size limits

**potuz** 18:50
<@543900561460822016> I don't think we need BALs are all to sync consensus. The question is to serve blocks, how long do we need to keep envelopes and serve them

**potuz** 18:51
we do need the CL requests to advance our state. So those are important. BALs we can drop

**lightclient** 18:51
well you need them to send newpayload to EL from WSC until head?

**potuz** 18:52
For someone forward syncing yes. For checkpoint sync not at all 🙂

**lightclient** 18:52
checkpoint sync _should_ start from WSC

**potuz** 18:52
but yes, for a payloadByRange call we will need to have BALS somewhere

**lightclient** 18:52
not saying that is what people do

**potuz** 18:53
I'm not sure that's true, but let's not get into that one :), we need to cover that range call so definitely BALS need to be available from WSC

**potuz** 18:54
The other problem is that we will need to at least store the root if we want to verify the signature on the CL when processing blocks

**nero_eth** 18:56
Yeah there's the root of the BAL (`block_access_list_root`) in the EL payload header:
https://github.com/ethereum/consensus-specs/pull/4526/files

**potuz** 18:58
I think there's two things we need to be aligned first and foremost:

1. Do we want to remove BALS from the payload?  (this is up to you guys)
2. If the answer is yes, where do we save them? CL or EL?


I propose we scope the discussion to quickly agree on those two and then we can discuss the minutiae. At a high level is more or less clear the tradeoff: if we keep them on the EL we need methods to recover payload and BALs by range, etc. If we keep them on the CL we can just send them on new Payload but now we need to be caring about their timeline.

**draganrakita** 18:59
So if we are enshrining a "unoptimized"

**potuz** 19:00
What is an EL payload header? 😉

**potuz** 19:00
Gloas kinda removes them

**potuz** 19:01
The root needs to be in the envelope

**pk910** 19:04
when storing the BAL within the `ExecutionPayloadEnvelope`, but dropping them any time later we can't really verify the Envelope signature anymore without "hacking" in the root.
So I think we need some kind of Union field here..  The previous `CompatibleUnion` type had a way to do this,  as something like `CompatibleUnion[1:BlockAccessList,2:BlockAccessListRoot]` would hash to the same root regardless of the variant used.

**potuz** 19:07
no, we store the blind object like what we do already, we replace the payload by its root

**potuz** 19:08
Anyway, I think that <@543900561460822016> is pointing correctly in the topic that if this can be store outside of the body but still in the payload like receipts then this should be handled completely within the EL

**pk910** 19:09
yea, that'S working out because you can restore the ExecutionPayload from the el when you need the unblinded ExecutionPayloadEnvelope.
but when dropping the BAL completely at some point, we need to separate it from the ExecutionPayloadEnvelope, otherwise apis break

**lightclient** 19:16
To me, the complexity is that receipts are _never_ provided to the STF whereas with BAL we do want to provide to STF. So this is where we need to figure out how the CL propagates it to the EL.

It works trivially as it is currently spec'd because every beacon block stores the entire BAL as part of the ExecutionPayload, but that is wasteful since you only need the BAL at head (and potentially recent past, up to WSC)

**lightclient** 19:16
so the question is: how do you gossip the BAL via normal CL block distribution, but in a way that doesn't download the BAL during back filling?

**lightclient** 19:17
SSZ doesn't really have a way to on-the-fly if you're going to have the full item or if you're just going to serialize the root of a specific item and full value for other things (AFAIK)

**pk910** 19:22
`CompatibleUnion` had a way to do this, as it didn't hash in the variant in it's first version. But yea, the latest version hashes in the variant too.

**nero_eth** 19:42
To add to today's breakout call, now at 60m gas limit, the BAL size (snappy compressed) increased to a median of 84 KiB.
Compared to 30m or 36m, this is a sublinear increase as expected (cannot be superlinear).
cc <@628018527470616606> 

The reads / state location contribute around ~30% of the BAL size.

**potuz** 20:07
Back filling doesn't need the payload envelope so it doesn't matter where you put it

**lightclient** 20:07
ah okay i see!

**potuz** 20:08
To me it's really a matter of deciding this first

**nero_eth** 21:15
To me it feels like the main argument for removing them from the payload is reducing disk footprint, but would this actually the case?
I assume the EL would store enough to have BALs within the WSP and can drop older ones.

**lightclient** 21:20
if CL deletes the execution payload, does it matter if the BAL is in it?

**potuz** 21:20
I think we agreeed on the footprint will be BALS up to the WSP, the question is who holds it

**potuz** 21:21
if BAL is in the payload the EL will need to keep it. If BAL is out of the payload, and in the envelope, then we have an option, could be CL or EL, not clear which one is better

**lightclient** 21:22
because we need to serve the payload by range queries?

**potuz** 21:23
yes, payload by range will need to fully recover the payload

**potuz** 21:23
meaning the envelope

**lightclient** 21:23
but what is the period that we need to serve this? i thought it was just for weak subjectivity period

**potuz** 21:23
yes correct

**potuz** 21:23
that's why I say that the footprint is already set

**lightclient** 21:23
okay then it seems fine for EL to keep it for that period

**potuz** 21:24
In that case you guys just need to decide if it's in the payload (outside the body for example) or in the envelope and we will send it to you with the payload

**potuz** 21:25
that means that we will store a blinded payload envelope as we do today, but will blind not only the payload but also the bal

**nero_eth** 21:27
This sounds like keeping it in the payload is the simpler approach? It's also what we have spec'ed today


### 2025-12-04

**potuz** 00:34
The payload is by far the simplest way for the CL

**barnabasbusa** 18:41
do we wanna move bals discussions to <#892088344438255616> ?

**nero_eth** 20:39
you mean because of the "where to put the BAL" topic?

**nero_eth** 20:39
Or what is the right time to move to <#892088344438255616> ? Are there some best practices?

**nero_eth** 20:41
There are still open points to discuss and what I would want to avoid is commingling discussions with ePBS as keeping them separate for now makes following discussions on each easier


### 2025-12-05

**b.hartnett** 03:59
Should clients implement a `debug_getBlockAccessList` rpc endpoint for the devnet and if so should it return the BAL in rlp or json format?

**matkt0** 11:18
Besu have it and for the moment we are returning  BAL using the json format

**qu0b** 11:19
could you also update the debug_getBadBlock endpoint to add a field `generatedBlockAccessList` to the root of the bad block object such that we can easily debug issues when there is a block access list mismatch

**qu0b** 11:19
for example <https://notes.ethereum.org/@ethpandaops/bal-devnet-0#Besu-debug-endpoint>

**b.hartnett** 11:39
Ok great, Nimbus EL also returns it as json (implemented today).

**b.hartnett** 11:39
Sure, will do this as well.


### 2025-12-08

**mirgee** 06:37
[This](https://github.com/ethereum/execution-specs/pull/1846) test helped us uncover a class of potential BAL-related bugs in Besu across multiple opcodes, so we probably need more tests of the same style for other opcodes.

The test is parameterized over the gas forwarded to SELFDESTRUCT via the inner CALL:
* static_gas_cost - 1, and
* static_gas_cost.

This exercises the access patterns around the gas boundary and verifies that no unnecessary state accesses are made before the static gas-cost check.

[This exposed the fact that in Besu we often compute the static and dynamic parts of the gas cost together](https://github.com/hyperledger/besu/pull/9548), which can cause unnecessary state accesses even when there isn’t enough gas to pay the minimum statically determinable cost of the operation. Presumably, in such cases, the operation should fail with OOG before any state access.

Besides SELFDESTRUCT, the same pattern affects at least SLOAD, SSTORE, PAY and the CALL opcodes.

**matkt0** 06:43
it could impact more opcodes. we are just listing where it could be an issue in besu. For exampe ExtCodeHash, we have the right behavior but could be an issue for another client

**raxhvl** 06:47
We have bunch of such test cases already. <@796570016966770688> is working on adding more!
[attachment: image.png]

**raxhvl** 06:49
Please let us know if you have some specific edge casee in mind.

**matkt0** 06:51
Are this tests already running ? because for the moment we don't have failing tests so maybe we are not checking the edge case we found

**raxhvl** 06:52
These tests are part of the latest release.

**matkt0** 06:54
ah ok we need to check because we have the blob gas issue so it's hiding the real failing tests. We merged the fix to don't have the blobGas issue

**matkt0** 06:55
I just checked in the last run and it's passing in besu https://hive.ethpandaops.io/#/test/bal/1765132164-2c816ca90a0b15ffedff927114b1ab54?page=1

So maybe we are not testing the edgecase. or maybe it's not using the last release

**raxhvl** 06:57
Oh do you mean the self_destruct_oog test? I dont think those have been released yet.

**matkt0** 06:57
no talking about test_bal_sstore_and_oog

**raxhvl** 07:00
The *_oog test shown above was released long time ago. I recall besu passing those.

**matkt0** 07:04
Yes, that's what I'm saying: Besu passes these tests, which seems strange, since if we look at the code, there is an edge case where we actually have one extra read in a certain situation. So I think these tests are not checking everything, and maybe we should add something more. 

We need to have a test similar to the selfdestruct test that fails for SSTORE, and I don't think that's currently the case in test_bal_sstore_and_oog. 

The correct order of operations should be: first check if the base gas cost plus the cold gas cost are available; then, if there is sufficient gas, read the address from the database; and finally, carry out a complete gas check to verify total gas availability. 

In Besu, we are first reading the account from the database, and then performing the complete gas check to verify total gas availability.

**raxhvl** 07:05
We'll double check the coverage.

**mirgee** 08:03
> In Besu, we are first reading the account from the database, and then performing the complete gas check to verify total gas availability.
I am not sure the issue can manifest with SSTORE because by the time it executes, the account whose storage is being written to (the recipient account) has necessarily already been accessed when the execution context was created?


### 2025-12-09

**nero_eth** 16:55
Relaying this comment from Gary regarding the "where to put BALs" and "how to guarantee snap sync benefits" topics:
https://github.com/ethereum/pm/issues/1822#issuecomment-3631030492

cc <@543900561460822016> <@755590043632140352> <@628018527470616606> <@680337202521440470> <@427903869226582018> <@808969530608451584>

**potuz** 16:57
It seems to me that all this points to keeping BALs in the payload?

**nero_eth** 16:58
We could also take it out of the payload and pass it separately with the payload over the engine api. This would allow clients to treat body and BAL separately but I'd need confirmation on that.

cc <@402853454126776320>


### 2025-12-10

**b.hartnett** 04:30
I have a question about what validation should be applied to BALs. In the EIP under the state transition function section here https://eips.ethereum.org/EIPS/eip-7928#state-transition-function it suggests that we need to generate the BAL and check that it matches the balHash in addition to validating the supplied BAL in the block body. Is this rule only for non-finalized blocks? Or is this only for when validating via newPayload? Asking because it's possible to receive non-finalized blocks when syncing for example.

If a block header is considered finalized then I assume we don't need to generate the BAL, all we need to do is check the provided BAL in the block matches the balHash? 

Also if a block header is not finalized do we always need to apply the full validation (BAL generation included)? If so then clients can't simply apply the BAL state diff without executing the block in this case. This might effect the performance of snap sync near the head. Also if there is a period of non-finalization then there is an even larger range of blocks where this applies.

**garyrong** 12:13
My stance is that we should keep BALs visible at the EL, but there is no need to integrate them into the block body. They can be passed alongside the payload through the engine API, similar to how requests work. BALs are not essential for block execution, instead they serve as an acceleration structure.

Separating BALs from the block body provides several advantages:

1. Decoupling BALs from block bodies

Message `BlockBodies (0x06)` no longer needs to include BAL data, which is non-trivial in response size.

2. Independent retrieval over devp2p

We can introduce `GetBlockLevelAccessList (0x12)` and `BlockLevelAccessList (0x13)` to the ETH protocol, allowing BALs to be fetched directly from the local database without touching block bodies at all. To be fair, this remains possible even if BALs were embedded in the body.

3. Independent retention policy

BALs can adopt a different retention strategy from bodies and receipts. A node that only cares about maintaining a live Ethereum state may keep just the last 128 bodies/receipts for handling mini reorgs and throw all others away. However, BALs are different from this perspective. Keeping roughly the last two weeks of BALs can benefit the robustness of snap sync. As I mentioned here https://github.com/ethereum/pm/issues/1822#issuecomment-3631844801

4. Optional for full-history nodes

Nodes that retain the entire historical chain (all headers and all block bodies back to genesis) do not strictly require receipts or BALs. These nodes are crucial for supporting users who need to perform a full sync from genesis or from any historical point for purposes such as (a) fully trustless chain verification, or (b) reconstructing historical state for archive nodes and so on.

Such full-history nodes can continue to be operated by the EF or other advanced users even after dynamic chain pruning is introduced. By omitting BALs, these nodes can significantly reduce their overall storage footprint.

**gurukamath** 13:01
Should the BALs also record the contract address of a contract creation transaction? Not sure if I missed this bit but the EIP does explicitly mention `Target addresses of CREATE/CREATE2 (even when creation fails)`. Does this apply to contract creation tx as well?

**potuz** 13:28
My reading of this channel makes me worried about a general possible incompatibility with ePBS. I keep listening to words like payload body and the "rest" as if it goes in the engine API. Would an EL dev have time to jump with me on a quick call to explain me these concepts?

**nero_eth** 15:50
Yeah it should and does based on the specs and client implementations.  
Do you see that it should be treated differently or more that this should be added to complete the eip?
Something along the lines that calls with the initcode-on-empty-address path are treated the same?

**potuz** 15:57
ahh thank you, dming you my seed sir. <@&595685821026271242>

**nero_eth** 20:51
Small update to the EIP:
https://github.com/ethereum/EIPs/pull/10895

It's clarifying that the system contract caller, `SYSTEM_ADDRESS` (`0xfffffffffffffffffffffffffffffffffffffffe`, MUST NOT be included in the BAL unless it experiences a state access itself.

Clients should all fine and are handling this correctly already.

**nero_eth** 23:49
I thought of it as builders commit to the access list via block_access_list_root in their bids, the delivered payload's access list must match the committed root and the bal itself is included in the `ExecutionPayloadEnvelope`?


### 2025-12-11

**potuz** 00:06
I'm just not understanding more basic stuff. I'll bug people in dm tomorrow. Today fried tired

**nero_eth** 14:52
Clarified here:
https://github.com/ethereum/EIPs/pull/10902

**m0_ox** 14:58
wrong link? 🤔

**nero_eth** 15:12
Thanks, replace it with the right one in the original message

**jwasinger** 19:37
<@&836981603216654336> I am looking into a consensus issue between geth/reth and besu on a local devnet.  The root cause appears to be that a call is made to `0x000...000` which doesn't have enough gas to cover the portion of the cost that doesn't depend on looking up the target account (memory gas cost + transfer cost + EIP 2929 cold access cost).

Reth/Geth go out of gas before reading the target account, but Besu does not.

I've posted the chain in the following google drive link.  The directory contains `genesis.json`, the block range where the clients stayed in sync (`blocks1-915.rlp`) and the block that broke consensus (`block916.rlp`).

https://drive.google.com/drive/folders/1LVHHkXvEVKbSvSkPfXT252fJ8Zt04TZi?usp=sharing

**jwasinger** 19:39
Geth *has* implemented the new call gas accounting.  However, to be sure that this consensus fault isn't somehow an issue with the BAL-friendly call gas accounting in geth/reth, I ran the transaction through the call gas accounting logic in the master branch and verified that the provided gas isn't sufficient to cover the portion that is required before proceeding and doing state lookups.

**m0_ox** 20:00
Yes I have some new tests coming for this and both Besu and Nethermind still have this issue for CALL afaict.

**m0_ox** 20:01
Working on a refactor there but hope to get them approved and merged soon so we can make a new test release with these gas boundaries.

**m0_ox** 20:02
<@427903869226582018> are geth's updates in `bal-devnet-0` branch? It seems like the daily hive job still isn't picking the changes up?

**jwasinger** 20:03
I just pushed the updates now

**m0_ox** 20:03
awesome, ty!

**m0_ox** 23:16
It looks like they weren't pushed. I ran another manual run to get Erigon added to the latest run and same number of fails for geth. Checked the commits and last commit was [yesterday](https://github.com/ethereum/go-ethereum/tree/bal-devnet-0).


### 2025-12-12

**jwasinger** 00:17
yeah, that's the correct commit.

**jwasinger** 00:17
it was sitting on my fork while I was testing it, until today

**m0_ox** 00:22
I see. I think we have a similar amount of fails still. Will have to check but last run had similar numbers.

**jwasinger** 00:31
yeah only the suite fully passing right now (other than a single test) is the bal-specific suite

**jwasinger** 00:32
there's some config issue with geth that's causing the rest of the failures

**qu0b** 09:19
<@427903869226582018> <https://hive.ethpandaops.io/#/test/bal/1765492152-e83813b43a9ef2065fa4e94cea0358fd?page=1&testnumber=2178>

**qu0b** 09:20
geth also still seems to be failing a lot of the tests from previous forks

**jwasinger** 09:26
Yeah.  I mentioned both of these points above

**jwasinger** 09:28
I'm working on the remaining failures... and also we cannot proceed with the devnet until other clients have fixed the CALL gas accounting issue with state lookups, as well

**qu0b** 09:29
Yeah, i'm also excited for the next spec release 🙂

**jwasinger** 10:08
The EIP's been updated for 10 days

**qu0b** 10:09
new execution spec tests

**matkt0** 12:37
Ok thanks I think it's related to what we found in Besu/ we found an issue regarding how we read account in CALL operation when we have OOG. Feel free to tell us when you have the new tests

**m0_ox** 19:29
Yes, that's what I'm saying: Besu passes

**m0_ox** 19:37
⚠️  Heads up that the next test release will encode storage slots and values as `uint256`, based on the changes to the EIP here: https://github.com/ethereum/EIPs/pull/10817. In the meantime, the hive job will start to fail all tests for all clients that don't have this implemented in `bal-devnet-0` branch.

**m0_ox** 22:41
Following up with the new breaking release which includes the uint256 change for storage keys and slots in BAL [bal@v2.0.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v2.0.0). Clients will need to update their implementations to reflect this in `bal-devnet-1` branches (fixed from comment below)

**qu0b** 23:17
please update branches to `bal-devnet-1` for this por favor


### 2025-12-13

**nero_eth** 19:22
I prepared a PR updating the specs, removing the BAL from the block body:
https://github.com/ethereum/execution-specs/pull/1917
cc <@796570016966770688> 

~~This is the execution-apis change:
https://github.com/ethereum/execution-apis/pull/720~~
cc <@425572898787426305>

Edit: chatting with <@425572898787426305> the engine api change might not be needed. To be further discussed.


### 2025-12-15

**matkt0** 06:32
do we need to update bal-devnet-1 or bal-devnet-0 ? I see that BAL tests are still running on bal-devnet-1

**matkt0** 07:43
we are trying to run bal 2.0.0 but it seems something is wrong in this test.

if you check the BAL "0xf902daf89f9400000961ef480eb55e80d19ad83579a64c007002c0f884a00000000000000000000000000000000000000000000000000000000000000000a00000000000000000000000000000000000000000000000000000000000000001a00000000000000000000000000000000000000000000000000000000000000002a00000000000000000000000000000000000000000000000000000000000000003c0c0c0f89f940000bbddc7ce488642fb579f8b00f3a590007251c0f884a00000000000000000000000000000000000000000000000000000000000000000a00000000000000000000000000000000000000000000000000000000000000001a00000000000000000000000000000000000000000000000000000000000000002a00000000000000000000000000000000000000000000000000000000000000003c0c0c0f862940000f90827f1c53a10cb7a02335b175320002935f847f845a00000000000000000000000000000000000000000000000000000000000000000e3e280a02326fe639072d08533652fccdcbab233d5abc2e83d04e68103f1b4cccef01bf1c0c0c0c0f88394000f3df6d732807ef1319fb7b8bb8522d0beac02f847f845a0000000000000000000000000000000000000000000000000000000000000000ce3e280a0000000000000000000000000000000000000000000000000000000000000000ce1a0000000000000000000000000000000000000000000000000000000000000200bc0c0c0e9940cc3e75918bf790b1a23a2d210a81db54e305930c0c0cccb01893635c9adc5de9c0824c3c20101c0e0942adc25665018aa1fe0e6bc666dac8fc2697ff9bac0c0c6c501830130c2c0c0f86294f480127a5d253e382993030c0afdc0751b0eb2fcf847f845a00000000000000000000000000000000000000000000000000000000000000001e3e201a00000000000000000000000000000000000000000000000000000000000000042c0c0c0c0"

you still see some storage values with leading zeros
[attachment: message.txt]

**qu0b** 08:08
The tests are still running on bal-devnet-0 but we will switch this over to bal-devnet-1 once client teams have forked from bal-devnet-0 to bal-devnet-1

**qu0b** 09:19
<@796570016966770688> pushed an [update](https://github.com/ethereum/execution-specs/pull/1912) for this maybe we missed some occurances

**qu0b** 09:21
do you by chance have a list of all tests where you saw this happen was it just `test_bal_storage_writes`?

**draganrakita** 09:29
v2.0.0 version has U256 in json bal (didn't check rlp). Fine with this move.

**draganrakita** 09:30
Have one failing test on selfdestruct with oog 🧵

**matkt0** 10:05
We have some failing tests with CALL, but it's expected. for the moment didn't found another issue not related to that

**b.hartnett** 12:16
Nimbus EL has been updated to support the latest changes on our bal-devnet-1 branch and it looks like we have only one failing testcase which is the self destruct oog test.

**qu0b** 12:45
Hope this fixes it <https://github.com/ethereum/execution-specs/pull/1921>

**matkt0** 13:44
maybe also this one tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists.py::test_bal_storage_reads

**m0_ox** 14:12
I'm a bit confused by this. These tests don't exist in `v2.0.0`

**nero_eth** 14:19
Discussing with <@425572898787426305>, the following might be the best solution re "where do BALs live":
CL only stores the BAL root but not the full BAL and when serving historical blocks, CL fetches BAL from local EL via a new engine_getBALsBy{Hashes,Range} method.
We would define a retention period that is long enough to enable snap-sync optimizations.
BAL is removed from the block body, as done in [this PR](https://github.com/ethereum/execution-specs/pull/1917) such that ELs can store them independently from the bodies.

cc <@543900561460822016> <@755590043632140352> <@628018527470616606> <@654267572107083777> <@122421399213047814> <@429719902363058177>

**matkt0** 14:21
will try clean and restart

**matkt0** 14:24
true it's not here anymore after a clear 👻

**m0_ox** 14:25
Sounds good. Flag anything else you find in here 🙂

**m0_ox** 14:25
I don't think this is needed. We have the types all aligned. Do you see any issues that this fixes <@577788234810130432> ?

**qu0b** 14:32
I see a lot of tests also failing in the CI/CD this does not seem like the right approach, closed my PR

**qu0b** 14:33
should have spent more time on the PR than the picture 😄

**potuz** 14:44
so the BAL will be in the envelope and not in the payload? this sounds like the worst decision to me since the CL has zero need for this and it forces to blind out another field of the envelope for storage. Can we schedule a call to discuss this? I'm meeting tomorrow with Justin so that he explains me what the hell the execution payload header really is. I believe you guys may be designing BAL as if that object will continue existing in the CL.

**nero_eth** 14:58
Yeah let's do that. There's also the BAL (EIP-7928) breakout call scheduled on wednesday where we would discuss that topic. Do you think you can make it, otherwise I would schedule a call for tomorrow?

**nero_eth** 15:02
> ... may be designing BAL as if that object will continue existing in the CL.
Not really. We'd more treat them like transactions on the CL (on the CL, store root but not the transactions).
I guess it would make sense for more people from the CL side to join the breakout call to align BALs and ePBS with each other.

**potuz** 16:39
Apologies, I can't make it on Wednesday I'm meeting a student that has a very hard time to come meet me, so can' t really change that meeting

**nero_eth** 16:42
no worry, I'll dm you to schedule another call

**potuz** 16:43
> on the CL, store root but not the transactions
Yes, but this is for the whole payload now. The CL will store the payload envelope and will store the root of the full `ExecutionPayload(Container)`  class. So the best for us would be to keep the BALs as a field in the ` ExecutionPayload`  class, can be at the same hierarchical level as the `transactions`  object or the `blob_gas_used`  or whatever

**tersec** 16:43
what is the motivation here?

**potuz** 16:44
I feel the clean design is to have an `ExecutionPayloadEnvelope()`  that contains all the things the EL needs from the payload to process it, and inside it we have an `ExecutionPayload()` that contains crap we don't care about so we just hash that and keep the root. BALs is something we don' t care about. If we can avoid therefore having the BALs in the part that we care about, that would be good

**nero_eth** 16:57
Yeah, that's what I meant. And CLs would then store only the BAL root and not the full BAL, while the EL stores the full BAL?

**potuz** 17:01
yes, but the point is that what we do not need is inside already of the `ExecutionPayload`

**potuz** 17:01
and it seems you want to move it outside of it

**potuz** 17:01
into the `ExecutionPayloadEnvelope`

**nero_eth** 17:02
Right now, we've been building on top of osaka. Doing so, the BAL is passed from the CL to the EL via the `ExecutionPayload` over the engine api. Now the question was, what is the "best" thing to do, having different possibilities of "where to put the BAL" and "where to store it".

**nero_eth** 17:04
yeah agree, we can keep the BAL inside the `ExecutionPayload` without impacting where the EL eventually puts it (throwing it into the EL STF vs keeping it outside). I initially got that wrong in my engine api specs above. So yeah, let's keep it in the ExecutionPayload while not including it in the EL block body.

**potuz** 17:20
exactly! thanks, this was my understanding that this was the best option

**potuz** 17:20
This way the CL only blinds the full `ExecutionPayload` and in the same engine API call the EL gets it


### 2025-12-16

**nero_eth** 18:22
Created this PR with the following (major) changes in the EIP:
* BALs are not in the EL block body anymore and are stored separately.
* Added explicit BAL retrieval RPCs and a minimum retention rule (until last finalized checkpoint).
https://github.com/ethereum/EIPs/pull/10937

**nero_eth** 18:26
We can further dicuss it in tomorrow's breakout call.

**potuz** 19:20
I thought it was clear that the CL needs them until the WSP

**nero_eth** 19:26
Yeah, you're right, forgot to update! Will change it from finalzed checkpoint to WSP.
Importantly, this means el clients will likely have to write them to disk as  it's 7 gib of data, while keeping those until finalized in memory.

**nero_eth** 19:37
Will update it to
```
The EL MUST retain BALs for at least the duration the weak subjectivity period (`=3533 epochs`) to support synchronization with re-execution after being offline for less than the WSP.
```

**nero_eth** 19:37
Lmk what you think

**tersec** 23:29
it's not a constant, no? It's defined by https://github.com/ethereum/consensus-specs/blob/v1.6.1/specs/phase0/weak-subjectivity.md#compute_weak_subjectivity_period

**nero_eth** 23:54
In theory yes, the wsp scales inversely with churn and churn linearly with the validator set size. The wsp plateaus at 3533. 
Also the EL doesn't know about the validator set size. Since modifying the validator churn would be something we do intentional (e.g. eip-8061, thus ELs could adapt that window size) my feeling is the most easiest is to have a constant and maybe add some (small) buffer.


### 2025-12-17

**nero_eth** 09:06
### **EIP-7928 Breakout #9** call — [Dec 17, 2025, 14:00 UTC](https://github.com/ethereum/pm/issues/1841)
Countdown: <t:1765980000:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
Discussion: 
* Specs update/clarification
  * https://github.com/ethereum/EIPs/pull/10895
  * https://github.com/ethereum/execution-specs/pull/1917
  * https://github.com/ethereum/EIPs/pull/10940#event-21604723354
    * How EL stores the BAL (CL vs EL) and for how long?
* Testing updates
* Client updates on optimizations

**nero_eth** 14:02
BAL breakout happening how:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**nero_eth** 15:08
Quick summary:
* The mentioned PRs were merged:
  * BAL taken out from the EL block
    * stored separately
    * new engine API methods
    * testing changes to keep BAL diff logs for debugging (cc <@796570016966770688> <@508125616940515329> <@762919002196410400> )
  * Retention period set to WSP (~5-10 GiB) to enable re-execution within the WSP

First devnet will be launched before the holidays without those latest changes included. cc <@577788234810130432>


### 2025-12-18

**parithosh** 14:04
is there value in still having this channel or can we move discussions to interop as BALs and Glamsterdam is now the next fork?

**parithosh** 14:05
we can keep it if you feel like theres a lot of isolated discussions needed

**qu0b** 14:09
We can keep it around until after the holidays and then switch?

**tersec** 14:10
there have already been a couple of cases where the interesting parts were the ePBS/BAL interactions, and I guess that might continue

**matkt0** 14:38
👏 great news for the devnet . hope we will not have consensus issue during vacation


### 2025-12-19

**b.hartnett** 05:23
Considering that BALs are no longer going to be stored in block bodies, will BALs still need to be shared over devp2p for blocks within the BAL retention period (WSP)?

**matkt0** 06:08
I think it would be a good idea to make sure we have what we need during the snapsync healing

**garyrong** 07:50
```
Addresses accessed without state changes, including:

    - Targets of BALANCE, EXTCODESIZE, EXTCODECOPY, EXTCODEHASH opcodes
    - Targets of CALL, CALLCODE, DELEGATECALL, STATICCALL (even if they revert)
        Note: For call operations (CALL, CALLCODE, DELEGATECALL, STATICCALL), the target address is only included in the BAL if gas checks (memory expansion, access cost, transfer cost) pass; if gas shortage causes the operation to fail before state access, the target address MUST NOT be included.
    - Target addresses of CREATE/CREATE2 (even when creation fails)
    - Deployed contract addresses from calls with initcode to empty addresses (e.g., calling 0x0 with initcode)
    - Transaction sender and recipient addresses (even for zero-value transfers)
    - COINBASE address when receiving transaction fees
    - Beneficiary addresses for SELFDESTRUCT
    - System contract addresses accessed during pre/post-execution; the system caller address, SYSTEM_ADDRESS (0xfffffffffffffffffffffffffffffffffffffffe), MUST NOT be included unless it experiences state access itself
    - Withdrawal recipient addresses
    - Precompiled contracts when called or accessed
```

**garyrong** 07:50
Hey guys, I am reading the latest BALs spec again and it confuses me a bit.

It said for call operations (CALL, CALLCODE, DELEGATECALL, STATICCALL), the target shouldn't be recorded as the accessed accounts if the corresponding gas measurement fails.

Unfortunately, the gas measurement of these opcodes are dependent on the state data. Specifically, for opCall, we charge account creation if the destination was not empty. It's possible that the state retrieval has been performed and gas shortage occurs afterward (e.g., insufficient gas for memory expansion). According to the spec, the target won't be included in the BALs while it may be read already.


Similarily, for SELFDESTRUCT we charge additional CreateBySelfdestructGas if the beneficiary is empty and balance transfer occurs. Gas shortage may occur after the state retrieval and in this particular case, the beneficiary should be tracked in the BALs accordingly. 

It feels these two scenarios are not aligned with each other or maybe I miss something?

**draganrakita** 08:41
Hey guys, I am reading the latest BALs


### 2025-12-20

**nero_eth** 12:47
I've created a PR to define two RPC methods for BALs:
- `eth_getBlockAccessListByHash` — returns the BAL for a block by hash  
- `eth_getBlockAccessListByNumber` — returns the BAL for a block by number or tag  
https://github.com/ethereum/execution-apis/pull/726

cc <@543900561460822016> <@425572898787426305>


### 2025-12-22

**m.kalinin** 04:33
A general question. Why `eth` namespace rather than `engine`? Are these methods supposed to be used by users and not CL clients?

**nero_eth** 06:17
This one is different from the prev one we had (engine, getBalByRange) and are supposed to be used by users.


### 2025-12-23


### 2025-12-24


### 2025-12-25

**nero_eth** 10:15
### No EIP-7928 breakout call next week, 31. Dez.


### 2025-12-26


### 2025-12-29

**nero_eth** 15:50
I have clarified one small thing in the EIP:
https://github.com/ethereum/EIPs/pull/10990

As <@261161007982968833> told me, geth (cc <@427903869226582018> ) is checking if the BAL is correct in two stages: (1) check write state diffs from BAL directly with the transaction validation (by comparing the generated state diff during txs execution with the given entries in the BAL) and (2) check state-locations/ reads at the end after they have been accumulating over all transactions.

This fine, and likely more efficient but different from the specs where we generate another BAL during block validation and compare hashes.
To make this optimization secure, clients must check that every BAL_index (tx_id +1) is below `len(transactions) + 2` to avoid suprious BAL entries not being caught during validation (e.g. a suprious entry at `bal_index = len(transactions) +2`).
This was already spec'ed in the EIP but using the `bal_index < len(transactions) +2` rule, clients are safe.

**nero_eth** 16:06
A test for this is on the way (h/t <@762919002196410400> ). PR here:
https://github.com/ethereum/execution-specs/pull/1953


### 2025-12-30


### 2025-12-31


### 2026-01-01


### 2026-01-02

**nero_eth** 09:11
### **EIP-7928 Breakout #10** call — [Jan 14, 2026, 14:00 UTC](https://github.com/ethereum/pm/issues/1857)
Countdown: <t:1768399200:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Devnet 1 Updates
* Devnet 2 Planning (should we include other EIPs to the BAL devnet, context [here](https://discord.com/channels/595666850260713488/745077610685661265/1460290791695188292))
  * Client updates on optimizations
* Specs update/clarification
  * https://github.com/ethereum/execution-apis/pull/726
  * https://github.com/ethereum/EIPs/pull/10990
  * https://github.com/ethereum/EIPs/pull/11066
* Testing updates
  * https://github.com/ethereum/execution-specs/pull/1953
* BALs and RPC providers
  * https://github.com/ethereum/pm/issues/1857#issuecomment-3746373188

Feel free to propose additional agenda items.

**qu0b** 09:12
devnet 1*

**nero_eth** 09:13
Thanks, fixed 🙂

**wolovim** 17:39
BAL breakout #10


### 2026-01-05

**jwasinger** 00:42
We have an unspec'd edge-case around state reads and calls:

if a call is made which doesn't have enough gas to cover non-state-dependent costs (memory expansion, value transfer, EIP-2929 access costs), we won't record a read for the account in the access list.  However, if the target account has delegated to another and we have enough gas to cover all the call-related costs with the exception of the EIP-2929 access costs for resolving the delegated account code, what do we do?

I would say in this case, for the sake of consistency we should record the state access for the authority account but not the delegated account.

**m0_ox** 04:16
We have tests for this. There must be enough gas for all static checks and access cost and then there must be enough for the delegation warm / cold cost in order to actually have the delegation in the access list. Otherwise, only the authority is touched.

**m0_ox** 04:20
I believe [this PR](https://github.com/ethereum/execution-specs/pull/1882) covers all of the CALL gas edge cases and was included in the last release.

**m0_ox** 04:21
^ please flag if you see a missing case

**jwasinger** 04:24
I can omit the check in Geth that we have enough gas before proceeding to the code resolution of the delegated account, and all the tests pass

**jwasinger** 04:24
not clear why this is the case.  I will dig into it a bit

**jwasinger** 04:26
(i'm using release 2.0.0)

**m0_ox** 04:27
Hmm yeah that seems odd. I will check tomorrow as well.

**jwasinger** 05:26
Oh whoops.  Resolving the code of the delegation target isn't part of the call gas calculation.  can disregard what I've written.  Seems the tests are correct and so is Geth.

**matkt0** 05:48
I was checking forkmon, https://forkmon.bal-devnet-1.ethpandaops.io/ it' seems we have some fork and some clients without progress . not sure what is the status of the devnet

**nero_eth** 07:29
the nethermind bug occurred already 1-2 weeks ago, geth ran into issues more recently. What was the problem, <@427903869226582018> ?

**jwasinger** 07:32
The error that was reported is sort of nonsensical:  geth didn't find the BAL in the block body of a besu-created block, and so rejects it.

I'm waiting to receive the information I need to sync devnet 1 (bootnodes and genesis config).  Then I can nail down what the issue is

**matkt0** 07:42
I think you have the conf here https://ethpandaops.io/networks/bal-devnet-1/. do you have the block number ? an empty block ?

**matkt0** 07:43
https://config.bal-devnet-1.ethpandaops.io/el/genesis.json
https://config.bal-devnet-1.ethpandaops.io/el/enodes.txt

**jwasinger** 07:43
it's 1024

**jwasinger** 07:43
which is the fork block

**jwasinger** 07:45
cool.  I will look into this now and hopefully get it fixed quickly

**matkt0** 07:46
Okay, I'll wait for your investigation.

**jwasinger** 07:50
if you have a node already running, could you provide me the block rlp for block 1024: `0x563c928639184c564542c587294f2565dd3f0bc4ce77c434000e7a205c5c9566` ?

**matkt0** 07:52
I don't have a node running, I was trying to find if there is an open RPC api for the devnet but I think it's link to Geth

**matkt0** 07:53
I will try to start one

**qu0b** 09:59
I'm figuring out some issues regarding syncing on both the CL and EL end, i'm currently keeping the network alive on life support.

**qu0b** 10:01
I made some flag change to `lodestar-geth` for example to add a flag and went down a syncing rabbit hole, because sometimes CL and sometimes EL refused to sync after the restart

**qu0b** 10:15
you should be able to use <https://rpc.bal-devnet-1.ethpandaops.io/>

**qu0b** 10:15
see services <https://ethpandaops.io/networks/bal-devnet-1/>

**nero_eth** 12:52
I figured we never discussed the two new RPC methods proposed in the quoted msg. Will put it onto next week's agenda for the breakout call.
Is there any client that has those methods implemented already, or working on it?

**barnabasbusa** 12:56
<@792404665068158998> we have consolidated the epbs call into the acdt calls, you might wanna do that also going forward. Not sure if there is still a high demand for bal specific breakout calls going forward.

**nero_eth** 13:05
We discussed this in [this](https://discord.com/channels/595666850260713488/1456575697463021711/1456709510591676558) thread a few days ago but my feeling is that it might still make sense to keep the breakout until we're done with the final simulations that are still to be done.
At the same time, this doesn't prevent having a larger slot for BAL updates in the testing call. So, I'd still keep the breakout (no strong opinion) until the final design is locked in and only move over entirely after that. 
For that, we need a client (or better multiple) that has the batch IO optimizations implemented, which is on its way.

**barnabasbusa** 13:12
ok up to you 😄


### 2026-01-06


### 2026-01-07


### 2026-01-08


### 2026-01-09

**matkt0** 06:14
hello, what is the scope of bal-devnet 2 , like that we can focus on the right change

**nero_eth** 07:00
One prio has been implementing the batch IO feature. While this isn't spec-related - it would be great to have as it allows us to measure how much we eventually get from batch IO + parallel exec vs only parallel exec.
The latest spec changes included moving the BAL out from the EL block and the retention period for storing it. Additionally we should already have the [json rpc methods](https://github.com/ethereum/execution-apis/pull/726) ready for devnet 2.

**nero_eth** 08:33
Re the json rpc methods mentioned above, would be great to get them reviewed and merged. I saw <@425572898787426305> and <@372731338031366165> have already checked them out. Thanks!

**boma_naps** 12:46
On pr 726 please am trying to find out the test that was used to generate the .io, I can’t fnd any test point to it in rpctestgen repo?

**nero_eth** 13:04
doesn't exist yet, those come from reusing/modifying existing cases. Would be awesome if you could help us on that 🙂

**boma_naps** 13:05
Alright, I will put out a draft pr and and send the link for review


### 2026-01-10

**boma_naps** 05:07
I looked into generating the .io files using rpctestgen against the bal-devnet-1 branch, but found a mismatch PR #726 defines eth_getBlockAccessListByHash and eth_getBlockAccessListByNumber in the eth namespace but go-ethereum bal-devnet-1 implements debug_getBlockAccessList in the debug namespace (single method taking BlockNumberOrHash)
Should PR 726 be updated to match what’s currently implemented in Geth?

**boma_naps** 05:08
This is the branch am referring to https://github.com/ethereum/go-ethereum/tree/bal-devnet-1

**nero_eth** 05:14
I think vice-verca. Through the BAL hash, the BAL is consensus relevant + dapps have interest in using the BAL. It should be in the eth_ namespace imo.
I saw <@902806914252021830> 's comment regarding renaming them to make the input more clear. I can see that making sense, no strong opinion.

**boma_naps** 05:24
Okay once this is finalized and updated in Geth I will write the test

**nero_eth** 05:29
We haven't had this defined yet, only recently. What do you think, <@427903869226582018> ?

**nero_eth** 06:18
Updated the naming of the methods [here](https://github.com/ethereum/execution-apis/pull/726/commits/359d74be5f112b748e4abe81ac10b23dd3bedf38).


### 2026-01-12

**jwasinger** 05:37
sounds good to me!

**m0_ox** 15:16
`bal-devnet-2` update from ACDT is to implement these 4 EIPs on top of block-level access lists: https://discord.com/channels/595666850260713488/745077610685661265/1460290791695188292. Putting it here for greater visibility.

**lightclient** 17:25
qq: in the spec it says that "Addresses accessed without state changes" must be included in the BAL, but does this mean they should be included even if they fail to warm the address in question? E.g. suppose you call `BALANCE 0xAA` with 100 gas (enough for warm case) and it fails OOG because you don't have enough for cold call - is `0xAA` added to BAL?

**soubhiksmp77** 17:37
Can anyone please tell me how to view full logs of a client in the bal-devnet-1?

**qu0b** 17:38
If they fail to warm up the address it should generally not be included afaik

**qu0b** 17:39
Are you part of a client team?

**m0_ox** 17:40
It is not added to BAL in this case

**lightclient** 17:41
makes sense to me. should probably be made clearer in the spec though, because it right now it only explicitly says that this is the behavior for call operations

**soubhiksmp77** 17:42
Not really..just wanted to look at reth logs

**m0_ox** 17:44
Agreed. I think this could even be a section in the EIP that explicitly states, for each affected instruction, what the gas boundary is for access.

**lightclient** 17:45
Also the order matters, one client could check memory expansion first and another could try to warm the account first and both fail but one may include the address in the BAL and the other won't. It seems like it is called out in the spec, but IMO it isn't very clear because then it finishes "if gas shortage causes the operation to fail before state access, the target address MUST NOT be included.". 

What if the client does the state access immediately upon warming the account? It would then conflict with the "only include if gas checks pass" and "if gas shortage causes op to fail"

**qu0b** 17:45
you can setup your own node and join the network <https://ethpandaops.io/networks/bal-devnet-1/>, but reth is currently debugging some syncing issues

**m0_ox** 17:48
This is good for you to point out because we've all agreed on the implementation details here in the last month or so, but having someone with fresh eyes on the EIP that does not see this being clear in the spec reveals there is definitely room for refinement in the spec.

**lightclient** 17:48
i figured it had been discussed and decided 🙂

**m0_ox** 17:49
Yeah we've iterated across the gas boundaries for these cases, created tests, and aligned on implementation

**m0_ox** 17:50
I think the spec could use some organization now, with the clearer instructions


### 2026-01-13

**b.hartnett** 01:29
Will bal-devnet-2 include the changes to move the BAL out of the block body? And if so will we have a new EEST test release for this?

**b.hartnett** 01:33
After moving the BAL out of the block body, how will syncing over devp2p work? Will we need to define new message types in the eth protocol to support transfering BAL since they will no longer be included in the block body?

**jwasinger** 01:44
I believe devnet 2 does include this change.

**jwasinger** 01:46
we only really need a new access-list request/send set of p2p messages so that it can be used for snap sync.  AFAIK the CL will provide the BALs at/near the chain tip via FCU and clients that want to check the validity of past segments of the chain can recompute the BALs locally and check that the computed hash matches what's reported in the block.

**tersec** 01:48
from the CL side: I haven't seen the engine API changes yet which would enable this

**tersec** 01:48
link?

**nero_eth** 06:38
you're referring to devp2p implementations? If so, they aren't done yet but I created a [PR](https://github.com/ethereum/devp2p/pull/264) (cc <@194432762315407360> ).
Engine api specs are here: https://github.com/ethereum/execution-apis/blob/main/src/engine/amsterdam.md

**nero_eth** 06:53
Regarding the EEST release, I assume yes - there will be a new release, but tagging <@796570016966770688> here.

**m0_ox** 08:02
Yes, these changes were in. Release [v3.0.0](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v3.0.0) was just released. This includes a ton more test cases as the `ethereum/tests` were filled with Amsterdam and had BALs generated. We also extended the targeted selfdestruct and system contract cases. More details in the release notes. Tests are running smoothly on hive locally. As always, flag any q's or concerns here.

**nero_eth** 10:08
Clarified it here:
https://github.com/ethereum/EIPs/pull/11066

Waiting for more reviews before merging.
Will also put it on tomorrow's breakout call agenda.

**m0_ox** 16:38
Working on a patch to the latest release to fix an issue in the test framework related to this actually. Should be out soon!

**m0_ox** 22:32
🧪 BAL tests [v3.0.1](https://github.com/ethereum/execution-spec-tests/releases/tag/bal%40v3.0.1)  was just released with a patch to fix some issues with the BAL still being present in the block RLP on the testing side.

**m0_ox** 22:34
If there are any client branches that have already moved the BAL outside of the block body, please ping so we can start testing against this test suite. We now have the full `execution-specs` test suite coverage, including the old `ethereum/tests`, generated with BALs - on top of all the BAL-specific tests we've been adding the last few months.

**m0_ox** 22:36
It would be good to get `bal-devnet-2` branches ready, even if it's just with this change for now, and we can point the automated hive job to these branches to get a baseline before other EIPs come in. We don't have to start the devnet yet, but we can get a pulse on EIP-7928 implementation as it doesn't look like we're even at 100% with the old test suite.

wdyt <@577788234810130432>? 👀


### 2026-01-14

**b.hartnett** 08:08
Nimbus EL has a bal-devnet-2 branch ready with the changes which move the BAL out of the block body. It looks like we are passing all the BAL test cases (including any new ones) when I run the engine tests locally. We fail most of the blockchain tests because the BAL is no longer provided in the tests but for Amsterdam we expect that a BAL will always be provided for non-finalized blocks. Perhaps these tests could provide the BAL in another field in the json data (outside the block body)?

**qu0b** 08:25
Sounds good I think it would be great if we could get the `bal-devnet-2` branches ready and continue development there. Before launching the devnet we can use it as a test target 🙂

**nero_eth** 14:01
BAL breakout happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**boma_naps** 14:19
Should I open an issue in Geth to use the eth name space instead of the debug which is in already?

**m0_ox** 14:26
blockchain-rlp test interface changes

**qu0b** 15:10
To summarize from the breakout call I would prefer if clients implemented the changes to BAL and the new EIPs in `bal-devnet-2` and used `bal-devnet-1` to implement their optimizations such as batch io and parallel execution.

This way `devnet-2` is not blocked by optimization work and benchmarking is easier for the testing team as the BAL is still part of the block body in `devnet-1`

**m0_ox** 17:13
Putting this conversation about dropping EIP-7843 on the radar here: https://discord.com/channels/595666850260713488/745077610685661265/1461001030727631084

**m0_ox** 17:14
Seems like it is worth dropping this EIP from the devnet due to it needing some updates

**abcoathup** 23:40
Join our Cloud HD Video Meeting


### 2026-01-15

**jwasinger** 04:38
it's not necessary.  the name change for the methods and moving them to the eth namespace will be included in the `bal-devnet-2` branch soon

**jwasinger** 04:50
PR'd a couple of EIP changes:
* coinbase inclusion rule was outdated in the EIP.  I've updated it based on what we agreed upon a couple of calls ago
* small clarification that withdrawals of zero value trigger a read of the target account.

https://github.com/ethereum/EIPs/pull/11086

**jwasinger** 05:10
something I want to get clarification on:  I am assuming with the decoupling of BAL from block body, we cannot assume that `NewPayload` will always contain the BAL.

Is this the case?

If so, we can recompute the BAL locally to verify the block.  But that has the downside of not allowing to use BALs to speed up the sync if a client is a few blocks behind the chain.

In the future I'm guessing we will want to retrieve the bal over devp2p in this case.  However, those methods aren't currently in scope for devnet 2.  And it's also a pretty substantial change to implement.

**b.hartnett** 05:38
My understanding is that newPayload will/should always contain the BAL (after Amsterdam). The BAL is removed from the block body but not from the execution payload. BALs will also be available to speed up sync but only within the BAL retention period which should align with the WSP. There is a new devp2p eth protocol version (eth/70) which includes new message types/flows to request and receive a list of BALs by hashes separate from the block body.

**jwasinger** 06:07
that was my understanding until the call yesterday, where iirc it was claimed that the CLs aren't obligated to persist the BAL for blocks beyond the head and also that we will need to add engine api methods to retrieve BALs from the EL.  And now my mental model of it is a bit confused.

<@792404665068158998> maybe you could clarify here?

**sky.cactus** 06:30
It does seem that any data needs to be retained at least for a while in order for it to be relied on and useful.  Something that exists on the network for 12 seconds or less is not meaningful.  At best, something that exists for 12 seconds could be thought of as an optimization for the narrow case of people who are on reliable high bandwidth connections following head.

**nero_eth** 07:47
The CL does store the execution payload it replaces the BAL with the BAL root to deduplicate data. The same is done for transactions. Thus, if the CL wants to provide the execution payload to another peer, it must first fetch the BAL from the EL, replace BAL root with the actual BAL and only then send the block.

**jwasinger** 07:47
I pushed a `bal-devnet-2` branch for geth.  We're failing a lot of blockchain tests, some of them eip-4844 related that I am looking into (seemingly not a blob config issue).

We also fail some of the converted legacy tests due to a mismatch between the BAL hash geth computes and what's reported in the test fixture.  However, as bhartnett mentioned, these tests don't contain a BAL so it's kind of impossible to debug those failures atm.

**jwasinger** 07:54
okay that makes sense.  Instead of adding new engine api methods for retrieving BALs, we probably can just expand on the existing `GetPayloadBodies*` methods?

**nero_eth** 08:04
We could but since BALs are now stored separately, it might make sense to have a separate engine api method for them?

**jwasinger** 08:10
are you thinking that because the retention period for BALs ~~may~~ will be less than the other parts of the block body?

**nero_eth** 09:06
yeah this, and keeping it separated, thus more flexible, but I don't have a strong opinion on this.

**m0_ox** 15:13
The latest release has BPO2 blob params (what is active on mainnet). Can this be causing the issue?

**m0_ox** 15:15
> We also fail some of the converted legacy tests due to a mismatch between the BAL hash geth computes and what's reported in the test fixture.  However, as bhartnett mentioned, these tests don't contain a BAL so it's kind of impossible to debug those failures atm. 

`consume-engine` should be unaffected. If you have a list of failing tests I can try to help debug. But perhaps looking at the the test names and descriptions can help.

**jwasinger** 15:55
posted a response and deleted because I misread your comment

**jwasinger** 15:56
would still be nice to not omit the block access lists from the blockchain tests but it's not a big deal as long as they are available in at least one of the suites

**m0_ox** 15:56
Yeah we need to figure out how to debug this from here on out anyhow. This is how consume rlp will work from now on so we should figure out the best approach here for testing moving forward.

**jwasinger** 15:57
I'm not sure.  I'm getting merkle root mismatches on some 4844 tests.  The bpo config seems correct as most of them pass

**m0_ox** 22:15
I think the hive vars need to be updated in the simulator actually. I'm looking into this. I'll lyk what I find.


### 2026-01-16

**b.hartnett** 05:46
Is there a problem with running hive? I'm wondering because when try to run the hive tests locally no tests are run. In the logs I see this error: 'Exit: Error connecting to hive simulator at http://:8081.' I'm using this command to run: `./hive --sim ethereum/eels/consume-engine  --client nimbus-el  --results-root results  --client-file=client-config.yaml  --client.checktimelimit=300s  --docker.buildoutput  --sim.parallelism=6  --sim.buildarg fixtures=https://github.com/ethereum/execution-spec-tests/releases/download/bal%40v3.0.1/fixtures_bal.tar.gz  --sim.buildarg branch=tests-bal@v3.0.1  --sim.loglevel=3`. This command was previously working so not sure if something has changed.

**m0_ox** 06:54
fwiw I don't think anything has changed since late December in hive

**m0_ox** 06:55
I ran the latest tests against nimbus without issues a few hrs ago

**b.hartnett** 06:57
It's probably a local issue for me. Updated docker this week so that is likely the cause.

**b.hartnett** 06:58
Ok good to know. Did you happen to run the consume RLP and engine tests? Just curious if we are passing all yet with the latest changes?

**m0_ox** 07:00
I didn't run all but it looked good. Sorry I'm on a different timezone. I can try to run them again tomorrow. I had run all tests against nimbus before though with 100% pass rate, ~39K tests or so

**b.hartnett** 07:01
No worries, I'll fix my docker and run them locally as well.

**m0_ox** 07:04
They were filled with BPO2 (mainnet) values so you'll either need to run `uv run consume engine` from the current EELS eip-7928 branch or use this PR which sets the correct defaults when you run the hive sim: https://github.com/ethereum/hive/pull/1380

**m0_ox** 07:06
They're quite outdated

**b.hartnett** 07:06
Thanks, I'll try that.

**b.hartnett** 07:09
<@792404665068158998> Are the eth_getBlockAccessListBy* RPC endpoints meant to return the BAL in RLP or JSON format?

**nero_eth** 07:49
JSON, similar to eth_getBlockByHash

**b.hartnett** 08:03
The examples in this PR appear to be in RLP format: https://github.com/ethereum/execution-apis/pull/726/files

**nero_eth** 08:07
Ah, will fix it 👍🏼

**qu0b** 10:38
bal-devnet-1 has expierenced an untimely death. A change that was ment for bal-devnet-2 was auto deployed creating an inconsistency between CL and EL. The lack of client diversity on the CL side for this network also ment that there was no available backup.


### 2026-01-18

**jwasinger** 12:58
RE 7708 inclusion in bal devnet 2:  the EIP appears incomplete with some open questions and also not fully spec'd.  should we consider dropping it from this devnet?

**mariusvanderwijden** 14:39
I would also prefer a stable devnet over rushing in an unstable eip and potentially breaking the network


### 2026-01-19

**jwasinger** 05:47
for devnet 2, there is an interaction between 7928 and 7843 because they both change the block header format.  atm, for geth I've chosen to put the bal hash before the slot number.

**matkt0** 06:37
I checked the 7843 PR in Besu and it's the same balhash is before slot number

**matkt0** 07:31
just to share . we also have eip 4844 and 7918 failing tests on our side (all blob related)

**jwasinger** 07:58
<@796570016966770688> I looked into a test that fails for geth `static/state_tests/stStaticFlagEnabled/CallWithNOTZeroValueToPrecompileFromCalledContract.json/tests/static/state_tests/stStaticFlagEnabled/CallWithNOTZeroValueToPrecompileFromCalledContractFiller.yml::CallWithNOTZeroValueToPrecompileFromCalledContract[fork_Amsterdam-blockchain_test_from_state_test-d7]`.  It appears that this test makes a call to a precompile which isn't recorded as a read in the BAL included with the test case, based on what I have seen examining the RLP included under `blockchain_tests_engine`.

**matkt0** 09:45
what is the missing read ? it's passing on my side the test

**jwasinger** 09:47
a call to `0x08` (bn256 pairing) didn't record that account as a read in the BAL.

**jwasinger** 09:58
the weird thing is that we have specific tests for this

**matkt0** 10:00
Yes from what I see in the besu code it seems we are not adding the precompile address if we transfert zero

**matkt0** 10:01
but as you said strange that we didn't found that before

**jwasinger** 10:06
transfer without value to precompile should be covered here: https://github.com/ethereum/execution-specs/blob/tests-bal@v3.0.1/tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists.py#L1397-L1398

**matkt0** 10:47
I tried to debug the tests CallWithNOTZeroValueToPrecompileFromCalledContract and I don't see any call to 0x08

**qu0b** 10:48
<@&595685821026271242> ^

**jwasinger** 11:19
Ah, it's an error in Geth.  I see the cause now

**gurukamath** 11:29
From what I can see in the specs, there is an attempted call to the `0x08` pre-compile with some value. But the call does not go through since the context is static

**m0_ox** 13:26
Yep. I thought these tests were very good to have and I put up a PR to port them to Python so we can extend the coverage to all precompiles https://github.com/ethereum/execution-specs/pull/1960


### 2026-01-20

**qu0b** 11:58
moved the panda pulse for bal devnets to #interop

**matkt0** 14:56
Hi <@796570016966770688> any news regarding this failing tests ?

**m0_ox** 15:13
Ah sorry to miss this comment. Do you have any examples? These tests were filled with BPO2 blob params. You have to make sure that you are running with this turned on. This is something I'd love to get clients agreeing on too. I think at some point we agreed that named forks would not be on the blob schedule but I still see some instances where a client is looking for an `amsterdam: {...}` blob schedule.

**m0_ox** 15:14
Without more context, the one thing that comes to mind is that these failures are related to BPO2 params. I will do a quick check locally to see if I can reproduce some.

**m0_ox** 15:51
Can I ask how you're running them locally? When I run a few of the 4844 tests from the current `forks/amsterdam` branch of `execution-specs` against Besu running in hive with `bal-devnet-2` branch I don't see failures. But perhaps I ran only a small subset. If you can give me any test names that would help.


### 2026-01-21

**jwasinger** 05:32
<@402853454126776320>  had an idea for simplifying the gas handling for CALL that we think is worth adopting.

Currently the logic is:

* charge costs that aren't dependent on state lookup:
  - access list costs for the target account
  - memory expansion cost
  - value transfer cost
* check that we have enough gas to proceed
* charge costs that depend on state lookup:
  - new account creation cost
  - eip 2929 access list costs if the target is a delegated contract
  - calculation of gas available to sub-call per 63/64 rule.

We want to restructure the logic to:

1. charge access list costs for the target account
2. check that we have enough gas to proceed
3. charge access list costs if the target is a delegated contract
4. value transfer cost
4. memory expansion cost
6. new account creation cost
7. calculation of gas available to sub-call per 63/64 rule.

The advantage here is that steps 4-7 are the "legacy" gas handling logic from before 2929/7702.  It allows us to reuse existing a lot of existing code, reducing the diff significantly.

Whereas, as it's currently specified in 7928, the gas charging logic requires to break the legacy rules into the stateless and stateful components, interleaving the legacy logic with 2929/7702 logic.  This requires a larger change in a consensus-critical and complicated part of the code.

**matkt0** 07:10
Besu tests

**draganrakita** 10:14
This looks very impl specific, this order does not mean it is done in all clients in that way.

**marchhill** 14:47
hey <@577788234810130432> <@796570016966770688> <@762919002196410400> I found a bug from running the latest test release which didn't come up in fuzzing - maybe we can extend the fuzzer to try to cover similar situations

`tests/static/state_tests/stTimeConsuming/sstore_combinations_initial10_2_ParisFiller.json::sstore_combinations_initial10_2_Paris[fork_Amsterdam-blockchain_test_engine_from_state_test-d134]`
this was one of the tests that was failing. It seems like the error is caused when:
- there is some storage slot with value `a`
- in one transaction there is a storage change `a`->`b`, then `b`->`a`. so overall no storage change is recorded, but a read is added
- we revert back to when the value was `b`
- the storage read is not removed, so there is both a storage change and read for the same slot

**raxhvl** 14:56
Say slot is 0.  

Operation is slot 0: a -> b and then REVERT

Expected: read [0], and write []

Actual: read[0] write [0]?

**marchhill** 15:08
no I'm talking about the case where the expected is read [] and write[0], but instead we get read [0] and write[0] because the storage change is restored but the read is not removed

**raxhvl** 15:21
Reverted writes are recorded as reads. 

From the EIP
> State changes from the reverted call are discarded, but all accessed addresses MUST be included. If no changes remain, addresses are included with empty lists; if storage was read, the corresponding keys MUST appear in storage_reads.

**marchhill** 15:24
yep that's true, but see the case I posted above. because we go from `a`->`b` then back to `a` in the same tx then it deletes the storage change (and adds a read) as we are back to the original value. If we then revert to when the value was `b` we need to add back in a storage change (`a`->`b`),  and the storage read needs to be removed

**raxhvl** 15:30
I see you mean, that there is a stale read from the no-op storage operation that is not cleared

**garyrong** 15:55
The issue is that the read location in BAL may vary depending on the order.

1. charge access list costs for the target account
2. check that we have enough gas to proceed
3. charge access list costs if the target is a delegated contract
4. value transfer cost
5. memory expansion cost
6. new account creation cost
7. calculation of gas available to sub-call per 63/64 rule.

For example, if gas is used up after step (3), then the target account will be included in the BAL read list;

If we reorder it a bit by doing 4,5 first and then 3,  gas is used up after 5, the target account of step3 won't be included in the BAL

We need to specify the expected behavior upon these cases

**draganrakita** 16:01
My comment was mostly about that order before BAL that is impl specific, so comment `The advantage here is that steps 4-7 are the "legacy" gas handling logic from before 2929/7702.  It allows us to reuse existing a lot of existing code, reducing the diff significantly.` does not work for all clients.

**draganrakita** 16:02
But you are correct that order when we have BAL matter.

**m0_ox** 16:41
It is being clarified [here](https://github.com/ethereum/EIPs/pull/11066/changes). This is something we had agreed on during implementation but had not updated in the EIP. Feedback welcome there.

**nero_eth** 18:50
As clarified with <@491624610215886849> and <@586161934425128960>, CLs prefer to have the bal included in the response to `engine_getPayloadBodiesBy` instead of having a separate method for it.
This is the PR to the execution-apis repo with that change: moving from the separte BAL engine api methods to having the BAL in `ExecutionPayloadBodyV2`.

**nero_eth** 18:51
https://github.com/ethereum/execution-apis/pull/727

**nero_eth** 18:53
This also means, ELs won't need the two new engine api methods and instead add the BAL to the response of the existing method.


### 2026-01-22

**jwasinger** 03:16
Personally, I think that we should just make it so that any call has to include the target account as a read regardless of if there is enough gas to cover the cost.  It's the least complex option.

**jwasinger** 03:17
There's no advantage of adding extra complexity here


### 2026-01-23

**m0_ox** 23:25
`bal-devnet-2` spec implementation and tests are out https://discord.com/channels/595666850260713488/753271902520213625/1464400671993233554


### 2026-01-26

**nero_eth** 07:45
### **EIP-7928 Breakout #11** call — [Jan 28, 2026, 14:00 UTC](https://github.com/ethereum/pm/issues/1897)
Countdown: <t:1769608800:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Devnet 1 and 2 Updates
  * Client updates on optimizations
  * Discuss how clients fail invalid blocks in a timely manner
* Specs update/clarification
  * https://github.com/ethereum/execution-apis/pull/727
  * https://github.com/ethereum/EIPs/pull/11066
  * https://github.com/ethereum/execution-apis/pull/726
* Testing updates
  * TBD

Feel free to propose additional agenda items.

**qu0b** 07:48
can we move these spec update/clarifications to the ACDT?

**nero_eth** 08:01
Yeah, sounds good!

**m0_ox** 23:57
cross-post for attn, new test release with up-to-date `bal-devnet-2` specs is out! https://discord.com/channels/595666850260713488/753271902520213625/1465495562559291533


### 2026-01-27

**nero_eth** 05:53
Can clients provide input for this table, with respect to devnet 2 and which optimizations are going to be available:

```
+------------+-----------+---------+------------+
| EL Client  | Exec Par. | Batch IO| State Par. |
+------------+-----------+---------+------------+
| Geth       | [x]       | [?]     | [?]        |
| Nethermind | [x]       | [?]     | [?]        |
| Erigon     | [x]       | [?]     | [?]        |
| Besu       | [x]       | [?]     | [?]        |
| Reth       | [x]       | [?]     | [?]        |
+------------+-----------+---------+------------+

```

**jochembrouwer** 06:52
I believe there is and I think this should be added to the spec. The gas rules have to be ordered in the manner such that the system keeps working as pre-BAL, but for rules check (which determines "when" (at what step) an account/slot is added to BAL) it should be in such way that all rules which could be checked **without reading anything** should be done first.

The alternative, adding stuff to BAL even if there is not enough gas to cover, can lead to a grief attack in BAL, where once we hit the "CALL" opcode we have 1 gas left (so definitely not enough to perform any operation, not even a no-op) but we send value to some address. This would add this address to BAL for 1 gas (there is obv. also loop costs here, which at least involves a CALL to invoke a new call frame, so 100 gas at least). 
If we would however spec that we first deduct the X gas (9000 I think?) if value > 0 then this would immediately bump this type of BAL read to 9000+ gas

**jochembrouwer** 07:04
Thinking a bit about this, I think clients all have "optimized" these rules in such way that you only read the account if it is striclty necessary. For instance if the gas cost has enough to cover the base costs and the warmup costs, but not enough for the value transfer cost, then we dont have to read the account (which is expensive) and we can exit / OOG early
Instead of writing these rules explicitly for each of the affected opcodes (all of CALL family and maybe also EXTCODECOPY for 7702 accounts?) would a rule "only read the account if it is strictly necessary by gas accounting rules" (or something similar) also do the trick?

So for your order of rules, we would first deduct all static costs (4,5,6) and then do rule 1,2,3,7 in order to minimize both the disk reads but thus also "minimizing" (not adding unnecessary entries) the BAL

**nero_eth** 07:22
Yeah this pop'ed up as an issue a few weeks ago and we figured that clients had done those checks differently (geth different to others iirc). 
Since then <@796570016966770688> and <@762919002196410400> have created tests for all those case and we have further specified it here:
https://github.com/ethereum/EIPs/pull/11066
^waiting to be merged by an eip editor btw 😉

**jochembrouwer** 07:27
Weird I had that PR open just now and thought it was not relevant, lemme check it.
Not sure why its not being merged, text changes to EIP, should auto merge I think?
Could you try re-requesting review from eth bot?

**jochembrouwer** 07:27
Or lemme first read over it

**matkt0** 07:30
```
+------------+-----------+---------+------------+
| EL Client  | Exec Par. | Batch IO| State Par. |
+------------+-----------+---------+------------+
| Geth       | [x]       | [?]     | [?]        |
| Nethermind | [x]       | [?]     | [?]        |
| Erigon     | [x]       | [?]     | [?]        |
| Besu       | [x]       | [x]     | [x]        |
| Reth       | [x]       | [?]     | [?]        |
+------------+-----------+---------+------------+
```

Updated for Besu

**nero_eth** 07:31
Awesome! Will there be flags for all 3 optimizations?

**matkt0** 07:31
Yes we added flags 🙂

**nero_eth** 07:41
We should then start benchmarking besu (and any other client with batch IO ready) against a shadow fork + bloatnet  ( <@703742742135570499> ) to find out how much batch IO gives us for worst-case blocks. There are tests.. almost ready..: https://github.com/ethereum/execution-specs/pull/2033 which we can use to do the benchmarking.
<@577788234810130432> <@680337202521440470> <@508125616940515329>

**matkt0** 07:53
I think we need at the minimum 2 clients, to be sure . The result may depend a lot on the implementation and the database we use.

**jwasinger** 08:03
very good point

**cperezz.eth** 08:32
We can take a round of snapshots such that you can start the new devnet on top of them. We are sitting at 1TB of state approx.

You can also reuse some of the spamoor scenarios we have to stress the network and obvserve behaviour.

On top of that, the PRs for better and standarized metrics I've been working on are starting to get reviews/be merged. See: https://ethresear.ch/t/a-small-step-towards-data-driven-protocol-decisions-unified-slowblock-metrics-across-clients/23907

Wnat me to coordinate with the pandas to start this up?

**jochembrouwer** 08:38
Cool post, I'll give it a more detailed look later. Standardized metrics would be incredibly helpful for streamlining general research (for more fine-grained need to add extra fields), because then you can be sure that output of client A and of a different client B actually measure the same thing 😄

**jochembrouwer** 08:47
https://github.com/ethereum/EIPs/pull/11066 got merged I think because my comment retriggered the bot. Left some comments 🙂

**qu0b** 13:58
does this support the otel standard?

**nero_eth** 18:39
One item I put on tomorrow's breakout call agenda is how clients handle blocks with invalid bals, in particular, how to fail blocks with invalid BALs as early as possible in the block validation process to avoid executing a full block (with invalid state locations declared) - without the help of batch I/O (which would not help with an maliciously crafted BAL) - and thereby falling back to a worst-case block that is the same as if we had no state locations in the BAL to begin with.

**jwasinger** 19:29
what are the flags?

**nero_eth** 19:29
To enable/disable parallelism

**jwasinger** 19:29
I mean, what are the specific flags

**jwasinger** 19:39
geth can support three configurations:
* batch io disabled, parallel tx + state root enabled
* batch io enabled, parallel tx + state root enabled
* all disabled

**nero_eth** 19:51
this is great! Do you have a kurtosis config to share, or maybe <@577788234810130432> ?

**jwasinger** 19:52
I'm still fixing broken tests, so not right now

**jwasinger** 19:52
but also, what are the specific CLI flags that I need to implement?


### 2026-01-28

**nero_eth** 05:25
I don't think we standardized those flags but you could use the same as <@680337202521440470> .

**matkt0** 06:13
on your side maybe some flags will not be needed but this are the flag we have in besu for the tests

the most important are

--Xbal-prefetch-reading-enabled
--Xbal-trust-state-root 
--Xbal-perfect-parallelization-enabled

**matkt0** 06:13
[attachment: message.txt]

**nero_eth** 12:30
### BAL Breakout Call happening in 1.5h:
https://discord.com/channels/595666850260713488/1364000387195076608/1465251338542780615


### 2026-01-29

**nero_eth** 13:54
Updating this table since yesterday's breakout call:

```
+------------+-----------+---------+------------+
| EL Client  | Exec Par. | Batch IO| State Par. |
+------------+-----------+---------+------------+
| Geth       | [x]       | [x]     | [x]        |
| Nethermind | [x]       | [x]     | [x]        |
| Erigon     | [x]       | [?]     | [?]        |
| Besu       | [x]       | [x]     | [x]        |
| Reth       | [x]       | [?]     | [?]        |
+------------+-----------+---------+------------+
```


### 2026-02-02

**nero_eth** 09:56
I summarized the discussion from the last breakout call and it looks like there are two changes upcoming (both irrelevant for devnet-2):
* Apply item cap on BAL (consensus rule), [PR](https://github.com/ethereum/EIPs/pull/11234).
* Apply gas budget feasibility checks (outside consensus; to protect against invalid block DoS), [PR](https://github.com/ethereum/EIPs/pull/11223).

This is the post:
https://ethresear.ch/t/early-rejection-of-adversarial-bals/23995

**marchhill** 15:36
hey <@792404665068158998> just wanted to clarify, we are implementing the methods `engine_getPayloadBodiesBy...V2` instead of `eth_getBlockAccessListBy...` right? So I think this PR can be closed https://github.com/ethereum/execution-apis/pull/726

**nero_eth** 15:38
both are needed I'd say. The engine getPayloadBodies is used by the CL whereas the RPC method is used by users

**marchhill** 15:39
ah I see, thanks


### 2026-02-03

**matkt0** 16:42
can someone review and approve this PR https://github.com/ethereum/execution-specs/pull/2126, it will fix the remaining failing tests on hive

**jwasinger** 20:13
one reason we should have the block access lists present in the blockchain tests: it triggers the parallel execution path.  It would be nice to test this without having to run the consume tests through hive locally

**jwasinger** 20:14
although, it's also good to test the execution path that doesn't parallelize

**jwasinger** 20:15
and the blockchain test runner can be modified to execute the tests twice, the second time importing blocks containing BALs that were just built


### 2026-02-04

**matkt0** 09:48
Is the launch still planned for today/tomorrow ? I think it will better to have the test before <@412614104222531604>  to be sure we dont have more issue

**qu0b** 09:50
Which test exactly do whe need for this I just see a bad block error but no indication of what went wrong exactly

**qu0b** 09:52
I had food poisioning yesterday and am still not 100% so I will get everything ready today and do some more testing will update regarding launch EOD

**matkt0** 09:57
The error that was found by Barnabas . You can see it on Besu Steel I remember correctly. I think it was a devnet with Besu and Nethermind

**barnabasbusa** 09:57
yes

**barnabasbusa** 09:57
were you able to repro?

**matkt0** 09:58
Didn't tried I was waiting for a testcase

**matkt0** 09:59
Ok thanks

**qu0b** 16:11
So current status:

besu and nethermind are doing well against evm-fuzz and eoa tx testing

geth is still having some EIP-7778 gas accounting issues
nimbus-el still activates EIP-8024 too early fulu
reth is missing blocks for both eoa and evm-fuzz tests

It would be great to have one more stable client under eoa and evm-fuzzing tests before launching devnet-2. <@427903869226582018>  <@902806914252021830>  <@880461889509941258>

**jwasinger** 22:26
I've pushed a fix for 7778 and Geth now interops with Besu before and after the fork when I've tested it locally with Kurtosis

**jwasinger** 22:27
I am still working on integrating "batch io" (parallelizing loading of read storage slots and accounts with tx execution and state root calculation)

**m0_ox** 22:35
This is for devnet 3 scope, right?

**jwasinger** 22:35
I thought we agreed to include it on devnet 2

**jwasinger** 22:36
unfortunately there's a chainsplit between geth and besu 🙃

**m0_ox** 22:49
I thought devnet 3 was strictly BAL optimizations (with flags)

**m0_ox** 22:49
and devnet 2 was BALs + the 4 new EIPs

**jwasinger** 23:07
the bal devnet2 markdown doc from pandaops has a section on the performance feature flags: https://notes.ethereum.org/@ethpandaops/bal-devnet-2#Client-BAL-features


### 2026-02-05

**qu0b** 07:19
Devnet-2

**nero_eth** 07:54
yeah devnet-2, although the benchmarking for repricing will need to be done on a shadowfork of mainnet + bloatnet state. So, we don't necessarily need the batch IO optimization for devnet-2 (since there won't be realistic state), but still need them for the repricing benchmarks

**nero_eth** 07:56
As soon as we have at least 2 clients with the batch IO implemented, I'd suggest spinning up a shadowfork soon, wdyt, <@412614104222531604> , <@577788234810130432> ?
Besu is ready, geth is close, I think nethermind too ( <@348512261955911691> ). Would be curious what ppl think wrt timelines here?

**barnabasbusa** 07:58
order should be, hive tests passed, devnet 2 launched, happy case and edge cases covered, sf

**barnabasbusa** 07:59
we are still struggling to pass all hive tests for most clients

**nero_eth** 08:04
Right, I haven't thought that we have the 4 new EIPs then also on the shadowfork and not just the BAL implementation. Agree, then let's get the tests pass first before thinking of shadowforking mainnet.

**qu0b** 08:07
lets not change the goal posts for the optimizations, lets use devnet-2 as the test bed for the optimizations and the shadow fork will then be used to actually measure their impact.

**nero_eth** 08:52
Yeah agree, and we can have some worst-case transactions (esp. for execution related things) already be tested and benchmarked directly on devnet 2, having the exec parallelization in place.

**nero_eth** 08:53
What was the latest re the gas limit for devnet-2? Is 150m still the latest?

**matkt0** 13:46
I just need to merge the batch io branch into devnet2 branch. I'll do it today.

**qu0b** 13:50
We're nearly good to go for devnet-2, we have 3 clients ready now besu, nimbus and nethermind

**qu0b** 13:50
geth is nearly ready

**qu0b** 13:50
and reth as well

**barnabasbusa** 14:48
nimbusel doesn't work

**holgerd77** 14:49
Hey hey,
EthereumJS BAL implementation is more or less ready 🤩 , a few more tests to fix but otherwise complete (if someone is interested, see https://github.com/ethereumjs/ethereumjs-monorepo/pull/4233.

After fighting through all of the implementation details during the last days I asked Cursor (on Sonnet 4.5) to use the experiences made and see where the spec can be improved to ease implementation complexity and/or clarify.

Don't want to "spam" here with AI bloat, but I skimmed through the answers and while some might be a bit too implementation-focused, others might be worth to consider, so decided it's worth to share:
https://gist.github.com/holgerd77/27a75084876fb7466ee5372e23b0bfdb

cc <@792404665068158998> <@508125616940515329>
[attachment: grafik.png]

**qu0b** 16:05
Geth is also ready now 🚀


### 2026-02-06

**m0_ox** 08:08
What made this `bal-devnet-2` and not `glamsterdam-devnet-0`, with 4 more EIPs getting thrown in the mix?

**barnabasbusa** 09:36
glamsterdam will be if we include epbs

**daniellehrner** 10:06
what about amsterdam-devnet-0? As it is not only BAL, but other EIPs on the EL side as well.

**barnabasbusa** 16:40
i guess we could have called it that yes

**barnabasbusa** 16:41
bal shorter than amsterdam 🫣


### 2026-02-09

**nero_eth** 12:35
### **EIP-7928 Breakout #12** call — [Feb 11, 2026, 14:00 UTC](https://github.com/ethereum/pm/issues/1917)
Countdown: <t:1770818400:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Client updates on optimizations
* Specs update/clarification
  * Discuss how clients fail invalid blocks in a timely manner
    * Max item check ([specs](https://github.com/ethereum/execution-specs/pull/2109#issuecomment-3823978077), [EIP](https://github.com/ethereum/EIPs/pull/11234))
    * Remaining gas vs untouched item check ([EIP](https://github.com/ethereum/EIPs/pull/11223/changes))
  * JSON RPC update ([PR](https://github.com/ethereum/execution-apis/pull/726))
* Testing updates

Feel free to propose additional agenda items.

**jwasinger** 17:31
would be nice to have test coverage for blocks containing reverting transactions


### 2026-02-11

**matkt0** 13:19
Hi <@792404665068158998> wanted to be sure to understand that before the meeting https://github.com/ethereum/EIPs/pull/11223/changes#diff-b4ae44357044a8606fc10a6d8433e1ee2135b1111042c88876bd58d6f11c1d6dR562

> This check SHOULD be performed periodically (e.g., every 8 transactions) to enable early rejection without impacting parallel execution.
do you mean when we consolidate the result of the parallel execution, every 8 transactions consolidated we check and if there is an issue we stop the others background process that are still running transactions in parallel

**nero_eth** 13:59
## BAL breakout happening now:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**nero_eth** 15:27
Sorry, saw that just right now, but good we clarified this. What I meant was more like clients being free to chose to handle that however it makes the most sense for them. Assuming this check is cheap, there's nothing against doing it with every transaction

**jochembrouwer** 15:43
🤯 I just had an awesome realization regarding the sync process optimization with BALs on devp2p (sorry maybe late to party).

This is the optimization on how to quickly sync to chain MUCH FASTER in case of a reorg (we have to use devp2p here).

Step 1: CL fcuS to head S, we realize we are reorging so we respond SYNCING
Step 2: Query GetBlockHeaders(request_id, [S, 1, 0, 1]) (request this header)
If parentHash of the response is part of known blocks we are done (fetch transactions and BAL and either re-execute or apply BAL)
If this is not the case (deep reorg):
Fetch the chain headers in reverse mode using skeleton sync. Do so once we have reached a known block. We now have the complete list of BAL hashes B. This is the top priority:
Step 3: Fetch all BAL hashes B in order (lowest number -> highest number). Verify BAL has expected BAL hash and if this is the case, then immediately apply state diff to canonical block (and verify if state root matches). Also fetch the block bodies, transactions and receipts.

Note that here there is also a tradeoff: there could be very small block bodies but very large BALs. So downloading the block body could be much faster than downloading the BAL, but maybe executing them will take longer (maybe a defensive sync strategy would be to not prioritize anything but either exec the transactions if those are gotten first, or apply the BAL if it has gotten first).

This raises the question if we want to change something in the devp2p, some options:

- `GetBlockAccessLists` requires the block hash. Another option is to request the BAL hash, however this means we first have to query the block header and can then query the block hash, while via current we don't have to get the header in order to get the BAL of that blockhash.
- Could also do a structure like `[request-id: P, [startblock: {P, B_32}, limit: P, skip: P, reverse: {0, 1}]]` of `GetBlockHeaders`, however this will hit the devp2p limit very fast.

CC <@792404665068158998>

**jochembrouwer** 15:44
I'm thinking here if we can make the reorg fix time even faster by thus requesting the BALs in reverse. If you know exactly which blocks you need (so how much blocks you are apart from the blocks you have in DB) then if you can fetch the BALs in parallel and directly sequentially apply them while also getting block headers + block bodies would definitely help here I think

**jochembrouwer** 15:47
Ah right also just saw this https://github.com/ethereum/devp2p/pull/264#issuecomment-3879142653, I think BALs for devp2p currently makes most sense to update chain state in case of reorg, so if we can compress the data this would be handy for faster state sync with less network overhead

**jochembrouwer** 16:48
Question RE: engine API. `blockAccessList` is now part of `newPayload`. Are there situations where "very old" newPayloads are sent from CL? Are there situations where CL might have everything for the payload except the BAL (because it is old), therefore unable to send the `newPayload`?
(I am thinking this from the EL perspective, all fields in the payload make sense but at some point BAL could be pruned and thus not necessarily available. And likely thinking about this from wrong perspective)

**wolovim** 17:32
BAL 12


### 2026-02-12

**tersec** 01:02
well, old enough and it's not going to use the Amsterdam `newPayload`, and it's not a problem

**jochembrouwer** 01:13
Why won't it use Amsterdam newPayload? This is about the Amsterdam fork. Why is it not a problem?

**tersec** 01:26
if it's not in Amsterdam fork

**tersec** 01:26
i.e. "old enough"

**tersec** 01:26
often, CLs use the newPayload from the fork of the block

**nero_eth** 06:40
The CL doesn't even store the full payload (e.g. CLs may blind transactions + BAL), so it's ok for the CL to not have the BAL readily available. If unavailable at the CL but within the WSP, then the CL can use the existing engine api method to request it from the EL - just like CLs to with ExecutionBodies today.

**jochembrouwer** 07:04
Hmm ok but that assumes that the EL has it available. And if the EL does not have it available, then the CL cannot call newPayload because it will not have the BAL or it the BAL sent does not match the BAL root. (This is in a scenario where this happens on an "old" block (but in Amsterdam fork) Not sure in which situation this would happen or if it is even possible 🤔 )

**jochembrouwer** 07:08
Ah right this doesn't make a lot of sense since those situations should not happen. And otherwise we can request it over devp2p

**nero_eth** 07:42
To recap yesterday's breakout call:
* BAL item cap:
  * modified the cap based on input from <@348512261955911691> : The new cap also consideres items in the BAL that are from system contract calls (which should not count against the item limit). PR [here](https://github.com/ethereum/EIPs/pull/11234).
* JSON RPC
  * [PR](https://github.com/ethereum/devp2p/pull/264): latest changes involve returning the BAL object instead of the RLP.
* devp2p
  * [PR](https://github.com/ethereum/devp2p/pull/264) spec'ing eth/71
  * [EIP](https://github.com/ethereum/EIPs/pull/11307) for eth/71

**matkt0** 12:28
I think there is an invalid link for the JSON RPC part

**nero_eth** 12:42
Oh yeah, thanks, fixed it in the original message


### 2026-02-16

**nero_eth** 11:23
As discussed in the last breakout call, I incorporated <@348512261955911691> 's feedback regarding the max-item cap into the respective PR and will merge it:
https://github.com/ethereum/EIPs/pull/11234

**holgerd77** 11:52
Today I did a complementary AI-supported (Opus 4.6) spec analysis after EthereumJS implementation, complementing the first one from above. While the first one was how to ease implementation, this one is **about the spec design itself**, with a focus on **simplification** by detecting common patterns or unnecessary exceptions:
https://gist.github.com/holgerd77/8230bd00182ebb33fdf7669c9146ab3a

I again think it's worth posting and so have put this into another gist.

To not fully leave you alone with thinking about AI stuff I will give some first-round estimates, these might be limited though, not fully sure if I have internalized all parts of the spec well enough (but who knows 😁):

**1a. Unified Change Detection Rule **: Can't fully judge.
**1b. Merge storage_reads and storage_changes Into a Single Ordered List**: This seems highly beneficial to me regarding unification, not seeing any downsides atm.
**1c. Always Record COINBASE balance_change**: Smaller, can't fully judge but likely worth to consider.

**2a. Drop All Net-Zero / No-Op Filtering**: Can't fully judge.
**2b. Record Only the Final Value Per Storage Slot Per Block**: Also can't fully judge.
**2c. Decouple Access Tracking From State Diffs**: Larger structural change, but if "this holds", this would be a large win for the spec.

//cc <@792404665068158998> <@508125616940515329>
[attachment: grafik.png]

**jochembrouwer** 12:02
I'll give the gist an in-depth look later today, for section 2 the Radical ideas: just want to mention we try to keep the BAL a good balance between effectiveness and size. Dropping certain filtering (like remove no-changes) will increase the BAL size (not sure by how much, but likely can now add items for the cold sload cost of 2100). For 2b. this reduces the size of the BAL, but it removes the possibility to be able to run txs in parallel (one can calculate the pre-state of any tx in the block if you have the access list and access to the storage trie of the block this block refers to), which is one of the main goals/unlocks of the EIP 😄

**holgerd77** 12:10
Yes, I get that, the proposals are not all about filter drops though.

1b is a structural clean-up (with a very small size increase) which I think might be worth to consider.

2c is a more radical suggestion to rethink the overall data structure, if this holds hough (and not throwing out cases I am overlooking right now) it would a) reduce BAL size and b) preserve parallelization capabilities and c) significantly ease implementation.

But for sure needs some time to think this through and judge. 🙂 Maybe also worth doing some experiments if first analysis holds.

**nero_eth** 13:05
Regarding 1b, it's not yet 100% clear that the state locations that aren't changes will remain in the BAL (or if we kick them out) - this depends on the benchmarks that are in the making. One thing that you could think of is that for example in sync, you only need the state diff and don't care about the state locations. 
So, instead of doing `header.bal_hash = keccak(bal)` , we could do (1) `state_diff_hash = keccak(rlp(state_diff))` and (2) `header.bal_hash = keccak(state_diff_hash || rlp(reads))`
Then, you could request the BAL with `only_diff=True` over devp2p and you'd get the full state diff + the 32 bytes `reads_hash` and can verify both:
`keccak(received_diff) == state_diff_hash` and
`keccak(state_diff_hash || reads_hash) == header.block_access_list_hash`.
My current feeling is that this is not worth the complexity for saving a few KiB over the wire, but def something worth considering.

2a is already done right. Net-zero chanes are included as "reads" instead of "change". 2b would cost us parallelization as we need the post-transaction state diff for parallelizing transaction that are dependend on a earlier transaction.

**nero_eth** 13:06
Re 2c, one nice thing with keeping state locations and state diff in one object is the deduplication we get. Any state location that is also changed must not be in the BAL as a read but only as a change.

**holgerd77** 14:15
Thanks for diving in and directly engage 🙏!

Some remarks:
1b. This is more about the simplification of the data structure though. So the reads would still have their place (in the form of `[StorageKey, []]`) but the implementation gets significantly easier since this "is it a read or a write" duality goes away.

2a. Just to note that this is a more radical proposal then you might have perceived. So this not about classification ("read or write?") but to just not *compare at all* (and so to not track pre-tx values) but record all modifications. This would increase BAL size (3-5% due to AI) and in turn eliminate a somewhat larger part of the implementation complexity.

2c. This is structurally deeper than you might have realized (just have a glimpse at the proposed structure from the link above), and also comes with significant size-gains counter balancing the losses.

The following are the core arguments on the benefits from the AI:

- The access map would be append-only during execution — no checkpoints, no reverts, no migration between lists
- The state diff would be computed post-transaction from actual state — no in-flight tracking
- The entire checkpoint/revert complexity for BAL disappears
- The edge cases around exceptional halts, net-zero, reverted writes all become non-issues

**nero_eth** 16:09
**Regarding the max item cap discussed on today's ACDT**: here's the PR simplifying the check by removing the CL constants that we used earlier:
https://github.com/ethereum/EIPs/pull/11323

Importantly, this check, `bal_items <= block_gas_limit // 2000` is only needed to make sure that **invalid** blocks with BALs that contain too many items (=impossible given a certain block gas limit) are **invalidated** early on, without having clients waste resources in pre-fetching all addresses and storage keys to only then find out the block is invalid. We could lower it to 1900 to keep some buffer for system contract changes in the BAL but this won't be needed in glamsterdam as EIP-7981 (cfi'd) increases the cost for EIP-2930 ALs such that one pays at least 2100 gas for an item in the BAL (=simple SLOAD). We can adopt that number in case storage pricing changes with glamsterdam but for now this seems like the simplest change that achieves the goal.


### 2026-02-17

**matkt0** 06:49
Regarding the testing call, I wanted to be sure I understand the plan

Do we want to start benchmarking on devnet3 instead of devnet 2 ?
Also are we planing to implement this https://github.com/ethereum/EIPs/pull/11323 before the benchmark ? So without knowing if we want to keep read or not inside the BALs ?

**nero_eth** 09:12
We can do the execution-related benchmarking directly on devnet-2. For state-related benchmarks we may want to use devnet-2-ready clients but do so on a shadowfork of mainnet and on bloatnet as we don't have enough state on a devnet to get reasonable numbers there.

Re the cap (PR 11323): we may need it even if we get rid of the state locations that aren't changed in the BAL as clients could still intitiate a batch IO process for the remaining items (those that are changed).
For the benchmarks the PR isn't needed though - it's only a defense measure against DoS from invalid blocks and we need it for testnets at the latest. My feeling is we should do it for devnet 3 and if we then find out that we want to remove the "reads", the formula would just change from using `bal_items = storage_keys + addresses` to `bal_items = addresses`

**matkt0** 10:33
ok nice , thanks for the clarification


### 2026-02-19

**nero_eth** 09:14
For the benchmarking, it'd be great to get status updates on how far clients are wrt the individual BAL optimizations.
The screenshot show the latest we have in <@577788234810130432> 's doc:
https://notes.ethereum.org/@ethpandaops/bal-devnet-2

Would be great if clients could let us know if something changed (new optimization implemented) + the flags to turn them on and off.
So far we have Besu (cc <@680337202521440470> ) ready (having all optimizations + provided the flags). Geth (cc <@427903869226582018> ) also has all the optimizations ready but would be great to add the flags to the doc.

cc <@348512261955911691> <@429719902363058177> <@583892532644151312>
[attachment: Screenshot_from_2026-02-19_10-10-46.png]

**matkt0** 10:59
If we can update the Besu flags part

## BAL Configuration Flags

**`--Xbal-optimization-enabled`** (default: `true`)
Enable/disable BAL-based optimizations.

**`--Xbal-perfect-parallelization-enabled`** (default: `true`)
Enable/disable BAL-based perfect parallelization when BALs are present.

**`--Xbal-lenient-on-state-root-mismatch`** (default: `true`)
Log an error instead of throwing when the BAL-computed state root doesn't match the sync-computed root.

**`--Xbal-trust-state-root`** (default: `false`)
Trust the BAL-computed state root without verification.

**`--Xbal-log-bals-on-mismatch`** (default: `false`)
Log the constructed and block's BAL when they differ.

**`--Xbal-api-enabled`** (default: `false`)
Enable `eth_getBlockAccessList` method and Block Access Lists in simulation results.

**`--Xbal-state-root-timeout`** (default: `1000ms`)
Timeout in milliseconds when waiting for the BAL-computed state root.

**`--Xbal-processing-timeout`** (default: `1000ms`)
Timeout in milliseconds when waiting for BAL transaction processing results.

**`--Xbal-prefetch-reading-enabled`** (default: `false`)
Enable prefetching of state data based on BAL read operations.

**`--Xbal-prefetch-sorting-enabled`** (default: `true`)
Enable sorting optimization during BAL prefetch operations.

**`--Xbal-prefetch-batch-size`** (default: `100`)
Custom batch size for BAL prefetch operations.

**nero_eth** 11:14
As a heads-up, the [max-item check](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7928.md#block-access-list-size-constraint) is now simplified to

`bal_items <= block_gas_limit // ITEM_COST`

Where:
```
bal_items = storage_keys + addresses
ITEM_COST = 2000
```

**nero_eth** 11:18
Not sure if we have tests already for this but might be worth adding (cc <@762919002196410400> <@796570016966770688> )

As a reminder, this check is only used to ensure **invalid** blocks/BALs can be **invalidated** early on (based on the number of items in the BAL being unrealistic compared to the gas limit).

Note that using 2000 gas might need to be updated depending on the final numbers of EIP-2780 (which makes accessing account significantly cheaper), which we get when the benchmarking for the repricing is done. The final number should be below the cheapest possible cost to get an item onto the BAL + leave some buffer for items in the BAL that get there for free (=system contract calls). Find the rational in [this](https://github.com/ethereum/EIPs/pull/11323) PR.

**parithosh** 13:55
<@&1460290804898861117> for visibility 😄

**b.hartnett** 15:10
Does storage_keys here include the keys of storage reads and writes or just storage reads?

**nero_eth** 15:15
Both, taking unique (address, key) combos across reads + changes

**holgerd77** 15:26
<@792404665068158998> I couldn't resist and I will give a try and vibe-code a working version of the 2c proposal together, I am just too curious how this plays out on BAL size + (roughly judged) implementation complexity. As a starter I have created some mainnet block test scenario where we can locally replay mainnet blocks with EthereumJS VM and I created BALs for blocks 24476000 up to 24476009 to have some comparison data regarding BAL size (screenshot, we have some gas mismatches there, should not distort the outcome in a significant way though).
https://github.com/ethereumjs/ethereumjs-monorepo/pull/4247

Not sure how far I come here 🙂, I'll report back. In doubt it will be just me getting better in protocol vibe-coding! 😆
[attachment: 552095192-750fec30-d429-45af-85b7-8fd0bf11db12.png]

**nero_eth** 15:43
Yeah let me know how it goes 🫡
We did test a bunch of different designs at the beginning and eventually settled at the current one because of a good size <> simplicity trade-off but curious what you get out of 2c.

**jwasinger** 15:46
The flag to determine how BALs are executed in Geth is ` --bal.executionmode`.  It has several options:
`sequential`: no performance acceleration
 `full` (default): parallel transaction execution, state root calculation, async warming of access list reads
`nobatchio`: same as 'full', but without async warming of access list reads

**holgerd77** 16:30
<@792404665068158998> Hmm. Hard and a bit over my head to interpret. Eventually the size gains might be achievable, but not to be safely claimed. Implementation here:
https://github.com/ethereumjs/ethereumjs-monorepo/pull/4247

But interesting to see how far to (or not to) take this.
[attachment: grafik.png]

**holgerd77** 16:42
<@792404665068158998> Ok, to complete on the analysis from today, used all the implementation/comparison context for some targeted BAL size reduction/optimization suggestions:

https://gist.github.com/holgerd77/fb4a5487a41f115b61c0d50356b63f2f


### 2026-02-20

**b.hartnett** 03:15
Is there anything in the spec to prevent a BAL being created with duplicate addresses and/or storageReads, storageChanges, etc? Looks like it might be possible to build a valid block containing a valid BAL according to the rules but having unnecessary duplicated data. The EIP doesn't specify that BALs must not contain duplicates and the data structure is a list so it could in theory contain duplicates as long as they are lexicographicly ordered within the other values.

**jwasinger** 03:28
there are test cases to ensure that BALs with duplicate storage reads, duplicate accounts, duplicate storage writes, etc. are invalid

**jwasinger** 03:38
actually, I'm only seeing that test coverage covers duplicate account entries (cc <@796570016966770688> )

**b.hartnett** 03:46
Nimbus EL passes all the tests and we don't yet verify that there are no duplicates in a BAL during block validation. It looks like there are no test cases covering this specific scenario. Regardless the EIP should be updated in my opinion so that all clients implement the correct validations. Tests covering this would be nice as well.

**m0_ox** 04:15
Yeah not just nice to have imo. We should have more invalid tests in general. I'll look to add these tomorrow. Thanks for flagging.

**b.hartnett** 06:26
Assuming duplicate addresses and storage keys cause the BAL to fail validation then the max item check doesn't need to care about uniqueness. It should just count the number of addresses in the list (regardless of any duplicates) and for each address count the number of storage keys (reads and writes regardless of duplicates). This will be faster than trying to filter out duplicates.

**nero_eth** 08:01
Yeah good points.
In the specs, we do guarantee that no duplicated entries (thus BALs with duplicates would run into a hash mismatch:
For addresses, we use `Dict[Address, AccountData]`, for storage changes `Dict[U256, List[...]]` and for reads we have `Set[U256]`. Additionally, slots that are changed are excluded from reads:
```
storage_reads = []
for slot in changes.storage_reads:
    if slot not in changes.storage_changes:
        storage_reads.append(slot)
```

**nero_eth** 08:02
So, duplicated entries constitute another invalidity condition.

**nero_eth** 08:02
I checked the EIP and agree, this is missing. Will update it now and post the PR as soon as I got it. 
Great catch <@902806914252021830> !

**nero_eth** 08:13
PR is up here:
https://github.com/ethereum/EIPs/pull/11338

**m0_ox** 21:13
Iterated through some cases [here](https://github.com/ethereum/execution-specs/pull/2261)


### 2026-02-22

**nero_eth** 10:36
Just got to reviewing this PR and it looks great!
One thing that could still be added is the case where the same transaction index appears twice with conflicting post-state values. We test duplicated indices only by having the exact same change-list entry but not with different entries having the same index. 
My thinking was that a client that only checks full-entry equality (rather than index-only uniqueness) could theoretically pass these new tests but still be wrong.


### 2026-02-23

**nero_eth** 14:22
### **EIP-7928 Breakout #13** call — [Feb 25, 2026, 14:00 UTC](https://github.com/ethereum/pm/issues/1944)
Countdown: <t:1772028000:R>
Location: Zoom (livestreamed on YouTube)

Agenda:
* Client updates on optimizations
* Specs update/clarification
  * Clarification on BAL + STF: https://github.com/ethereum/EIPs/pull/11227
  * Simplified BAL max item check: https://github.com/ethereum/EIPs/pull/11323
    * EELS specs PR: https://github.com/ethereum/execution-specs/pull/2109
  * Uniqueness of BAL items:
    * [Specs](https://github.com/ethereum/EIPs/pull/11338)
    * [Tests](https://github.com/ethereum/execution-specs/pull/2261) 
  * JSON RPC update ([PR](https://github.com/ethereum/execution-apis/pull/726))

Feel free to propose additional agenda items.
cc <@&1460290804898861117>


### 2026-02-24

**matkt0** 12:56
do we have tests for BAL max item check, constraints etc ?

**raxhvl** 13:27
Soon ™


### 2026-02-25

**nero_eth** 13:57
### BAL Breakout Call happening in 3 minutes:
https://ethereumfoundation.zoom.us/j/88902627473?pwd=lP4ukflb96wx8f0jc4EWaSUPbr7adn.1

**wolovim** 18:08
BAL 13


### 2026-03-03

**matkt0** 12:41
Did we changed something on  bal-quick hive tests ? since yesterday we have new failing tests https://hive.ethpandaops.io/#/test/bal-quick/1772459676-dc4c3f2749b7788e380ea7916c396b66. I see a lot of BAL failing tests. maybe <@577788234810130432>  ?

**draganrakita** 14:22
Did we changed something on  bal-quick

**fvictorio** 17:42
Hi guys. Sorry if this is spammy, but I'm working on an explainer about BALs and I would really appreciate it if someone could give the draft a read: https://paragraph.com/@cethology/preview/lPCt2Hia1fSOm5Ah7Voe

I also wonder if there's a chance to add it to the "Community Explainer Content" section of [the website](https://blockaccesslist.xyz/) once it's published?

**jwasinger** 20:37
we should factor the bal into the block size for the purpose of the cap via eip 7934 right?  In geth, some of the 7934 tests fail because we count the access list towards the size cap.


### 2026-03-06

**nero_eth** 11:11
Yes that's true. Since big blocks from calldata and big blocks from big BALs are exclusive (you can either use your available gas for calldata OR state access/writes) we should end up in a additive worst-case.
What test are causing those issues?
The worst-case uncompressed block size is at ~5.72 MiB today at 60M gas, so, we still have some room before hitting the 8 MiB cap.

**nero_eth** 11:11
I'll check it out! Thanks for sharing, <@130156954273316865> !
Will also add it to the website then 🙂

**fvictorio** 11:27
Thanks! I already published it, but happy to edit it if there are mistakes or things that can be improved: https://paragraph.com/@cethology/understanding-block-level-access-lists


### 2026-03-11

**jwasinger** 01:07
geth was changed to not include the BAL size in the cap, but before that change, it was failing some of the 7934 tests: https://gist.github.com/jwasinger/6a988169114e05545322d9b51f448ec2

The purpose of 7934 is to cap the block size to ensure that we can propagate blocks at the head.   imo it makes sense to include the BAL size in the cap, even if it won't be hit at current gas limits.

Also I think it would simplify the static validation of BALs.

**nero_eth** 08:00
I don’t think the rationale behind 7934 was to ensure blocks are proposed and propagated faster at the tip of the chain. Blocks that approach the 8 MiB limit are typically highly compressible (mostly zeros) and end up significantly smaller than blocks containing ~70% random non-zero bytes, which compress much worse and can lead to larger Snappy-compressed blocks.
My understanding is that 7934 is more of a safety measure. Since we can’t cap compressed block size directly, the cap was applied to the uncompressed size instead.
That said, I agree the BAL should count toward this cap as well. This would just require updating the tests.

**matkt0** 12:28
Do we have a EIP-7928 Breakout call today ?

**qu0b** 12:35
I don't see one scheduled

**qu0b** 12:36
I think toni was considering merging it into ACDT

**qu0b** 12:36
but I don't recall a decision has been made on this <@792404665068158998>

**nero_eth** 12:38
Yeah I mentioned on ACDT that we'll integrate it into the testing call.
If there's need for a dedicated call still, or in the future, we can still do one.


### 2026-03-16

**nero_eth** 11:23
Since we're experimenting with splitting the 2nd half of ACDT into breakout rooms, I wanted to propose a tentative agenda for the EIP-7928 side of the call:

* BAL optimization status (focus on I/O benchmarking)
* [eth/71](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8159.md) implementation status 
* [snap/2](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8189.md) intro + proposal from <@465903001156976682> to **not reuse* message IDs from snap/1 but instead define new ones
  * see: https://github.com/ethereum/EIPs/pull/11391#discussion_r2939292215

It'd also add discussions around EIP-8037 (esp. focusing on the gas accounting topic that <@583892532644151312> brought up in the most recent ACDE, cc <@968526635735326741> ), if time and demand (although, we'd have the repricing breakout call on wednesday for that too - so probably less critical to discuss today(?))

cc <@&1460290804898861117>

**matkt0** 15:02
<@792404665068158998> if we can make a decision about the <@465903001156976682> question async

**nero_eth** 15:03
Yess!

**nero_eth** 15:11
**Let me quickly summarize the BAL breakout:**

* Optimization benchmarking are on-track
  * next steps: benchmark batch IO on shadowfork + bloatnet using worst-case stateful benchmark tests
* Based on the benchmarking results
  * Do we keep the state locations for batch IO improvements?
  * Consider reordering BAL ordering (moving from lexicographical ordering to access based ordering)?
* [eth/71](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8159.md) - not discussed: client pls have a look
* [snap/2](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8189.md) - quickly introduced: relevant for Geth, Besu, Nethermind and Reth (likely not relevant for Erigon's sync)

### Open question regarding snap/2:
**Should we reuse the Message IDs from snap v1 for snap v2, or should we keep counting?**

another question I'd add:
**Should we make sure that snap v2 is rolled out across clients with Glamsterdam to avoid some clients not supporting it (thus not being able to support nodes that already use it during sync)?** 
Would be great to get a temp check if client think this is feasible for glamsterdam. The efficiency improvements and simplification are quite significant, thus we should actively consider it.

**nero_eth** 15:13
<@&1460290804898861117> - Feel free to chime in with opinons 🙂

**mirgee** 15:52
**Let me quickly summarize the BAL

**yperbasis** 16:02
<@&1416139337179074590> we have an environment variable to disable BAL optimizations in EVM execution, `IGNORE_BAL` (see https://github.com/erigontech/erigon/pull/19903). Plz update https://notes.ethereum.org/@ethpandaops/bal-devnet-2 (and 3) - I don't have permissions to edit it. cc <@845538039169286164>

**qu0b** 16:04
thanks will update, & do you have the prefetch optimization?

**.mholt** 16:07
I'm still working on the prefetch code, it will likely hit in bal-devnet-3 as it will be tricky to cherry pick into bal-devnet-2.  Note that the IGNORE_BAL I'm currently doing local fixes on as I discovered in performance testing that we weren't getting the level of parallelization I was expecting this is a bug which will hit later today or tomorrow.

**.mholt** 16:10
As a little more context around prefetch we are partially doing this via read ahead caching, but I discovered in testing that we have a cross thread DB look-up which is pausing our parallel executers, which also needs to be removed before we see the benefits of this.


### 2026-03-23

**nero_eth** 12:36
For today's BAL breakout, as part of ACDT, I'd propose the following agenda:
* updates on benchmarking/optimizations
* next steps - getting to stateful benchmarks, focus on the batch IO optimization

**matkt0** 14:32
is there a discord channel to follow the work / result on benchmarking ?

**ahamlat** 14:34
Can we have access the benchmarks results <@131476523050860545> ?

**skylenet** 14:36
https://pop-os-shiny.taile8f668.ts.net/compare?runs=1774000622_2696dbe8_besu-bal-sequential%2C1774002127_64a46368_besu-bal-optimized%2C1774005008_106db2cd_besu-bal-noprefetch&labels=instance-id&tableBase=%220%22&filter=memory_ (Might be a bit slow to load)

**skylenet** 14:37
This is still running just on my local machine, but at some point I'll have these runs periodically running on https://benchmarkoor.core.ethpandaops.io/

**matkt0** 14:42
A (besu-bal-sequential) do you have conflict in trx to be sure it’s really sequential ?

**qu0b** 14:42
It doesn't necesarily need to be sequential just the best status quo before BAL

**skylenet** 14:43
It's just set via CLI flags. You can see the flags on the bottom of the page if you scroll down.

**skylenet** 14:43
In that case, via `--Xbal-optimization-enabled=false --Xbal-perfect-parallelization-enabled=false --Xbal-trust-state-root=false`


### 2026-03-24

**nero_eth** 07:08
We do yeah. <@508125616940515329> can provide further details but in short, transactions are crafted to have dependencies such that they must be executed sequentially with today's clients.

**jochembrouwer** 14:51
The BAL-specific benchmarks are created such that they are not able to be executed in parallel without the BAL. One example is a hash chain where tx performs SLOAD(0) and then keeps KECCAK256 this, and with the final gas remaining to execute it, SSTORE(0, result). The next tx will do the same. 
This is not possible to optimize otherwise you would have found an optimization to speed up hash calculations.
Relevant PR with these kind of BAL optimization targets: https://github.com/ethereum/execution-specs/pull/2197

**jochembrouwer** 14:51
(of course, with BAL, the intermediate results are now in BAL and you thus only have to verify the short sequences to see if the hash chain ends up calculating the same hash as was provided in BAL -> use the hash in BAL to start any hash chain from any later tx, thus you can now parallelize it)

**matkt0** 15:24
I'm also wondering about the diversity of data we will read between each transaction. If we only read the same slot and account across all transactions, a cross-block cache or RocksDB cache will necessarily improve performance and make prefetch less interesting than if the data on disk is scattered.


### 2026-03-25

**jochembrouwer** 11:03
Let me point out that these tests are crafted for a block scope (not multi-block scope). The transactions do not read the same slots, they follow a pointer (cursor). The loop does P=SLOAD(POINTER_SLOT), and then SLOAD(P), SLOAD(P+1), until there is not enough gas left (a predetermined threshold value). If this drops below, it will SSTORE(POINTER_SLOT, whatever_slot_we_were_about_to_read)
It thus reads different slots across all transactions.
Note that optimistic parallelization will cause tx2 to read the same slots as tx1 (you thus have to sequentially execute those to read all slots, the optimistic/greedy optimizaton to prefetch slots does not work here (but will work with BALs as you get the value of the POINTER_SLOT for tx2..txN in the BAL)

We could (and should) however also target different patterns, this one only does linearly increasing, we could also start accessing "random" slots (via keccak) or decreasing (we have this)

For interest: https://github.com/ethereum/execution-specs/pull/2033/
We plan to merge this, this week

**jochembrouwer** 11:04
If you have other ideas how to stress test this or other questions please drop them, we want to test all situations 😄

**jochembrouwer** 11:42
We target also the worst-case, so this means if necessary we force clients to disk.
In the average case (mainnet case) where we execute blocks where many storage targets (accounts+storage) are frequently used, we will see some benefit.
However, for the worst-case (where an attacker starts querying accounts/storage created/accessed a long time ago) the BAL should have the benefit that we can prefetch the storage (or value is already known due to write in a previous tx). Which is exactly what we want to bench (the max gain % in that case) 😄


### 2026-03-31

**jochembrouwer** 01:39
Merged. Next step is to get deterministic/verifiable benchmarks (up to some extend as there is always some random noise in hardware/software) up for these tests for clients with BALs activated. Especially the difference between the batch IO / no batch IO flags enabled to see the effect of this. This is done on isolated EL clients on top of perf-devnet-3 / bloatnet (a fork of mainnet a while ago) which has deployed specific contracts (and also bloated those with specific storage) targeted by these benchmarks.
This is super interesting and also last step to finalize the BAL spec (batch IO), so this is urgent and we are working hard on this 💪 😄


### 2026-04-09

**nero_eth** 08:01
I've just updated the snap/2 EIP, adding `bytes` to `GetBlockAccessList` for the soft cap, as well as changing the "missing BAL" response to `0x80`:
https://github.com/ethereum/EIPs/pull/11498
The two points were raised by jonny [here](https://github.com/ethereum/go-ethereum/pull/34083#discussion_r3019588205).

cc <@&1460290804898861117>

**nero_eth** 12:49
Based on <@577788234810130432> 's table for devnet-3, we have 3 clients ready to be benchmarked using the batch prefetch feature.
Is there an update from Erigon ( <@845538039169286164> ) and Nethermind ( <@348512261955911691> ) , or what's the status for your devnet-3 branch, does it match the table?
[attachment: image.png]


### 2026-04-13

**nero_eth** 11:54
Proposed agenda for the ACDT BAL breakout section:
* updates on prefetch optimizations (cc <@&1460290804898861117> )
* updates on benchmarks (cc <@508125616940515329> )
  * [new benchmark test](https://github.com/ethereum/execution-specs/pull/2657)
* [new test cases](https://github.com/ethereum/execution-specs/pull/2653) (cc <@796570016966770688>)
  * https://github.com/ethereum/execution-specs/pull/2653#issuecomment-4235678713 (cc <@762919002196410400> )
*

**jochembrouwer** 12:00
Could you also add to https://github.com/ethereum/pm/issues/2008 ? 🙂

**misilva73** 12:26
How can we watch the ACDT BAL breakout section? Is there a specific link/event?

**raxhvl** 12:30
Can someone challenge this: I think our tests dont cover client "builder path" for BAL.

All our fixtures are generated using EEST as a builder. For clients, our tests hit the validation,
and NOT the builder path. I.e We test if clients accept a correct BAL and NOT if it builds correct one.

Im thinking what are the odds that we get a consensus issue because the client genrates a wrong bal,
but accepts a correct one.

It could be that the BAL generation code is shared between both paths. But, like we've been discussing,
tests shouldnt assume anything about client implementaiton. Besides, we alteast know one key difference - 
builder path is sequential and validator path is parallel. 

Maybe the risk is low - but i want to be sure we leave no gap.

Can we do a "build parity check" - by "filling" against ALL clients (NOT just EEST) and check if it results in the same fixture.

Perhaps we should do this for all tests that touch consensus by generating this "cannonical fixture".

**mariusvanderwijden** 12:33
We are trying to do that now cc <@755913785620824175> <@427903869226582018>

**nero_eth** 12:34
I just wanted to tag you 😄
Do you think it could make sense to do BAL / 8037 breakout, basically have both in the same breakout - just in case there's need - because there's not too much on today's BAL agenda anyway?

**nero_eth** 12:37
There will be a popup during the call allowing you to either enter the BAL breakout or the ePBS breakout  (so, there is no separate link), does this answer your question?

**nero_eth** 12:39
This wouldn’t cause a real consensus issue, the block would just be invalid, get no attestations, and be reorged.
As long as all clients agree on validation, a bad builder path just means proposing bad blocks, not a chain split.

**nero_eth** 12:40
But agree, this must not happen as it could mean we lose liveness

**qu0b** 12:40
One could argue that the block building path can be left to the client to test

**spencer_tb** 12:41
BAL Block Building Testing

**qu0b** 12:48
bal-devnet-4 spec to discuss in ACDT <https://notes.ethereum.org/@ethpandaops/bal-devnet-4>

**raxhvl** 12:58
I think this bug is exactly the kind - Nethermind's BAL had phantom entries. It computed BAL too early and ended up also picking rejected txs from mempool.

https://github.com/NethermindEth/nethermind/pull/10971

**nero_eth** 12:58
<#844188570101350470>


### 2026-04-16

**sahil.sojitra** 16:48
Hi,
<@1126229231572094976> <@555483069038198827> <@755590043632140352> 
EIP-7928 states that BAL enables parallel transaction validation, but validators only verify BAL correctness after executing the block and regenerating the actual BAL.

How should validators safely use proposer-provided BAL for dependency scheduling/parallel execution before that verification step?

Specifically, if a malicious proposer provides an incorrect BAL that omits a dependency (e.g. two transactions actually touch the same storage slot but are declared independent), then a validator that schedules based on BAL could speculatively execute conflicting transactions in parallel before discovering the mismatch during BAL verification.

How is this adversarial scheduling scenario intended to be handled?

Is the expectation that clients:

- "trust BAL only for prefetch/IO but not for dependency scheduling until verified, or"
- "use speculative parallel execution with rollback/re-execution, or"
- "employ some other conflict-detection mechanism?"

Since the EIP currently mandates BAL verification but does not specify safe scheduling semantics, clarification on the intended parallel-validation model would be helpful.

**dankrad.eth** 17:05
The BAL would be invalid in this case, so as soon as the node discovers this, it can drop all the work and discard the block


### 2026-04-17

**sahil.sojitra** 03:29
Hi, thanks - I understand that the block will be rejected once the BAL is found invalid.

My question is more about how the validator actually detects this mismatch efficiently without losing the performance benefits of BAL.

As per the EIP, the validator needs to execute the block, track actual accesses, regenerate the BAL, and compare it with the proposer-provided BAL. But in an adversarial case where a dependency is missing in BAL (e.g., two transactions actually touch the same slot but are declared independent), this mismatch is only discovered during execution.

So I’m trying to understand the intended model here:

Does the validator need to execute transactions in a safe way (sequentially or with conflict detection) to correctly derive the BAL?
If yes, doesn’t that limit using BAL for parallel execution before verification, since BAL itself may be wrong?
If validators instead run transactions in parallel based on BAL, are they expected to detect conflicts during execution and discard/restart work when a mismatch is found?

More generally, is BAL mainly intended for prefetching/IO and post-execution optimizations, while execution itself still needs to be conservative until BAL is verified?

Trying to understand how validators can detect incorrect BALs while still benefiting from parallel execution, especially in adversarial cases.

**nero_eth** 04:44
So there are 2 BALs, the one in the block that is passed to the EL over the engine api and then used for parallelization + calcularing the BAL hash in the block header, and then there is a "virtual BAL" that clients generate during execution themselves to be able to verify, the correctness of the given BAL by hashing the virtual BAL after execution and comparing the hash with the one in the block header.
Thus, an invalid BAL would lead clients to parallelize txs wrongly (using the wrong state) but would also cause the whole block to turn invalid.
On top of that, there are some "tricks" clients apply to be able to fail invalid blocks as early as possible, e.g. check if the items in the BAL are realistic/feasible to be accesses based on the available gas. This is further documented in this post:
https://ethresear.ch/t/early-rejection-of-adversarial-bals/23995

An invalid BAL would never "remove" the execution parallelization, it would just cause execution to be done against the wrong state.

**nero_eth** 08:00
------------------
Something for <@&1460290804898861117> :
With [eip-2780](https://eips.ethereum.org/EIPS/eip-2780) as it stands today (cfi; reducing tx base cost from 21k to 4.5k), and assuming a 300M gas limit, we exceed the `uint16` range used for `BlockAccessIndex` in eip-7928.
Before eip-2780 there was enough headroom, but now it feels safer to move to `uint64` to avoid future issues.

I drafted a PR [here](https://github.com/ethereum/EIPs/pull/11535).

Related to this topic, I saw there're inconsistencies across clients:
* geth, nethermind, erigon use `uint16` (should be updated to `uint64`)
* besu and reth already use `uint64` (fine)

On json-rpc:
* geth omits empty change lists (e.g. `storage_changes`)
* besu, erigon, reth, nethermind include empty lists
* the execution-apis spec marks these fields as optional

Open question: should we make those fields required (and update geth), keep them optional and accept divergence, or standardize on omitting empty lists (update all clients except geth)?

**mariusvanderwijden** 08:04
Wouldn't be u32 be enough? Seems like a bit jump between 16 to 64

**mariusvanderwijden** 08:05
4.5M transactions per block seem unlikely

**.paulharris** 08:06
Fair, esp as times come down

**nero_eth** 08:14
yes, would be enough too, then all clients would need to change though. I think that's even better, and also future-proof.

**nero_eth** 08:14
will update my msg and pr based on that

**nero_eth** 09:41
Curious what other clients think. I don’t have a strong opinion on uint32 vs uint64, and it won’t matter much. The important part is moving away from uint16, which could become too small in the future.

**matkt0** 10:11
not sure what we want to use. in the description you are saying go to uint64 but in the PR modification I see uint32

**nero_eth** 12:37
Yeah, updated to uint32 based on marius input. I'm fine with either.
Also updated the description of the PR now.

**nero_eth** 12:38
I'd proposed we just go with uint32, having all clients update to that.

**potuz** 12:51
I removed the hash from the header (the header itself doesn't exist in Gloas), can you check if this is a breaking change for you?

**potuz** 12:54
Is there any reason to use u32 though? Only 64 bit architectures are supported by clients and often times operations with 64bit registers are more performant than 32, is this something that gets repeated a lot and it's a storage worry? Otherwise for computation we should default to 64bit on scalars

**nero_eth** 12:57
Yeah, thanks, I reviewed it and looks good! The bal hash still exists on the EL side (derived from hashing the BAL after receiving it over the engine api) and we won't need it on the CL side, esp. now that the ExecutionPayloadHeader is about to be removed. Originally, I only put it there to follow the existing practices, but fine with it being removed now.

**mariusvanderwijden** 12:59
bandwidth

**potuz** 13:04
How many times this is repeated?

**nero_eth** 13:05
But u32 isn't bigger than u64 in RLP, assuming numbers are limited by gas limit anyway, no?

**potuz** 13:05
Oh in  ssz it is smaller

**mariusvanderwijden** 13:06
Interesting, yeah you're right I think

**nero_eth** 13:07
I'm happy to go back to u64, which means only geth, nethermind and erigon must go from u16 to u32 and besu and reth can keep it as-is.

**nero_eth** 13:08
I think nimbus had is at u64 already too, so, fine.

**nero_eth** 13:24
Reverted back to u64, now. If there's a good reason to go with u32, happy to update again.

**barnabasbusa** 13:26
I have a rpi 1st gen thats 32bit 😂

**matkt0** 14:13
yes we are using u64 for RLP and we have  the same rlp hash

**potuz** 14:21
Me too! Until a couple of months ago it was my email server still


### 2026-04-18

**nero_eth** 07:21
This is the related execution-specs change, going from u16 to u64:
https://github.com/ethereum/execution-specs/pull/2713

cc <@796570016966770688>


### 2026-04-20

**nero_eth** 10:06
For today's BAL breakout as part of ACDT, I'd propose to use most of the time in the BAL breakout for 8037 discussions (cc <@968526635735326741>):

For the first part of the breakout (EIP-7928), that's the proposed agenda:
* Move BlockAccessIndex from `uint16` to `uint64`.
  * EIP update: https://github.com/ethereum/EIPs/pull/11535
  * Specs update: https://github.com/ethereum/execution-specs/pull/2713
* Benchmarking updates 

Please lmk if there are any other agenda items to discuss.

**draganrakita** 10:29
<@792404665068158998> i would like to discuss idea on how we can sort BAL items. The statements:
* Sorting them by first access makes sense as you can load state with priority.
* It is very complex to sort access of every sload/sstore, account load/write with reverts etc inside tx. We dont want this.
* We can still have benefit if we order tx batches.
* So proposal is, tx batch output gets sorted and appended in order to the BAL lists.
* Upside ordered load (great), downside additional verification vector. If client are recreating BAL for verification than downside is maybe not of high impact.

**nero_eth** 11:19
yes, good point that has also been brought up by other clients in the past, e.g. I remember <@628018527470616606> and <@316280621783580673> advocating for exploring this too.

**nero_eth** 11:20
What would you define as a tx batch here? Multiple txs?

**draganrakita** 11:20
one tx

**draganrakita** 11:20
i meant batch as state reads/writes inside one tx

**nero_eth** 11:20
I see, you we would not order by access within a tx, but by order of txs, and within a tx we keep it lexicographically ordered?

**draganrakita** 11:21
Yes, imo it is too complex being in consensus if we order them by access within a tx.

**nero_eth** 11:23
Yeah, let's discuss that today. I could see this being a good trade-off between adding gains with still minimized complexity.

**nero_eth** 11:59
Would be great if you could summarize your idea briefly, how each item in the BAL would then be treated. E.g. storage reads would be ordered by actual access I assume? What about addresses inside the BAL?
E.g. a worst-case would be I access an address in the first tx, by doing a simple call do it and then only in the last tx I read many storage slots (the actual work) of that address. In that case, I would trick your sorting approach, no?
<@429719902363058177>

**matkt0** 12:22
If I understand correctly If we have slot 1 of account A that we will read in the first transaction, then slot 2 of account A read in the last transaction

We will read the same storage at different times and therefore maybe not benefit from locality in the database

**matkt0** 12:25
If the storage of an account is not very large and we can have all its slots in the same RocksDB block, reading the first one will allow us to already have the second one in memory; with this proposition we risk losing the block because we will have other reads in between

**nero_eth** 12:42
Since we're now getting first benchmarking results it's time to look closer into those and see what goes well and where there may be potential bugs.
For that, I created the following page using benchmarkoor results (h/t <@131476523050860545>):

https://nerolation.github.io/bal-dashboard/

For Besu, the benchmarks ran smoothly, look unsurprising, and in general very good:
* clear benefits from parallel execution
* clear benefits for state locations in the BAL (batch I/O)

For geth the parallel exec benchmark look very good as well, but the batch I/O ones are sometimes weird/surprising. <@427903869226582018> 

For nethermind, erigon and reth, benchmarking results are underway or tbd.

Lmk if you have feature requests regarding the page!
cc <@&1460290804898861117>

**matkt0** 12:45
could be interesting to try also the proposition and compare but as it is changing a lot of code it will maybe not easy to have everything in the same branch with a flag

**nero_eth** 12:53
we have already two tests playing with the bal item order. It's
[`tests/benchmark/stateful/eip7928_block_level_access_lists/test_block_access_lists_max_sloads.py`](https://github.com/ethereum/execution-specs/blob/0345cf1feead986c867d07b7d47c40b510f2e249/tests/benchmark/stateful/eip7928_block_level_access_lists/test_block_access_lists_max_sloads.py#L64)
There are two variants:
1) BAL items and actual access over txs align (txs read storage keys in the lexicographic order as they are in the BAL)
2) BAL items and actuall access over tx is reversed (txs read stroages keys in the reversed lexicographic order as they are in the BAL)

E.g. for (2) is the first transaction reading the storage slots that are last in the BAL. You find the results of that on the page.

**draganrakita** 13:53
It goes something like:
* after tx is executed in revm we have state as a output of that execution.
* We can take this state as list of account and order them by lexi sort.
* In BAL we append accounts from tx to the list. so Accounts touched by later tx will be later in the list.

As you mentioned <@792404665068158998> problem is with storage, as it is part of the account, there is double ordering. Good edge case.

**nero_eth** 15:09
As agreed on ACDT, in the BAL breakout, we'll move from uint16|uint64 -> uint32. The main arguments were that it's big enough + we want to make sure we use the same across clients.

**nero_eth** 15:09
Specs PR:
https://github.com/ethereum/execution-specs/pull/2731

**nero_eth** 15:11
EIP PR:
https://github.com/ethereum/EIPs/pull/11550

**qu0b** 18:22
updated <https://notes.ethereum.org/@ethpandaops/bal-devnet-4>


### 2026-04-21

**matkt0** 05:53
<@577788234810130432> eth71 is implemented in Besu 
and I think also eth70 cc <@741651225576996935>

**matkt0** 05:54
Updated besu to use uint32

**nero_eth** 07:17
awesome! Is that on the devnet-4 branch?

**fab_10** 07:20
Eth/70 is already on main branch

**matkt0** 07:52
everything is on main and devnet 4 yes

**nero_eth** 12:09
I updated the eth/71 EIP, aligning it with snap/2, clarifying that the missing BAL response is 0x80 (empty string) instead of empty list.
https://github.com/ethereum/EIPs/pull/11553


### 2026-04-28

**.mholt** 09:37
Erigon now has support for the following flags merged intio bal-devnet-3:

```
--exec.batched-io  | true      | Turn on/off batched ahead of time db reads
--exec.state-cache | true      | Turn on/off local caching of db reads
--exec.workers     | num cpu/2 | Number of workers used for exec
--exec.serial      | false     | Force workers to be 1 
--exec.no-merge.   | false.    | Turn off background merging
--exec.no-prune.   | false.    | Turn off db removal
```

For bench marking run with --exec.no-merge=true, becuase merging has known issues during benchmark runs for bloatnet.  There is a fix in progress but may not land this week.


### 2026-04-29

**skylenet** 07:50
Erigon now has support for the following


### 2026-04-30

**b.hartnett** 00:39
<@131476523050860545> Are you able to share details of the hetzner machine model that is being used for the benchmarks? We are looking into getting Nimbus EL added to the benchmarking. If you can share a link to the exact model the other teams are using would be good.

**skylenet** 07:31
Dedicated AX42-U : ( 2x 512 GB NVMe SSD + 1x 3.84TB NVMe SSD Datacenter Edition )


### 2026-05-06

**matkt0** 13:48
do we have some references tests to verify the parallelization with multiple transaction . because I tried to add a bug in my code in order to have an invalid prestate for the second transaction using BAL and the tests are still green maybe <@577788234810130432> or <@508125616940515329> ?


### 2026-05-08

**nero_eth** 10:18
How far are clients with their eth/71 implementations? 
cc <@680337202521440470> <@427903869226582018> <@902806914252021830> <@845538039169286164> <@348512261955911691> <@429719902363058177> <@281967554572976128> 

Would be great to get a quick update on that 🙂

**.mholt** 10:20
eth/71 is implemented and locally tested in erigon/main and bal-devnet-3, so should be in all subsequent branches.

**.mholt** 10:21
I have tested it by checking that local erigons talk to each other and if the client can find a supporting other client exchanging messages.

**mattsse** 10:26
reth has it implemented but not wired properly to the newPayload flow, meaning we dont store any bals yet, can integrate this on monday

**matkt0** 10:36
eth71 is implemented on Besu

**jwasinger** 10:49
geth has a draft PR for it.  we can add it to devnet branch for upcoming devnets

**nero_eth** 11:25
I opened a PR with some changes to the execution api specs:
https://github.com/ethereum/execution-apis/pull/794

* replace 4445 error with standard -32001 Resource not found
* add uint32 base type and switch `BlockAccessIndex` fields (`StorageChange`, `BalanceChange`, `NonceChange`, `CodeChange`) from uint64 to uint32 per EIP. 
* Add `blockAccessListHash` (`hash32`) to Block header schema. 
* Add `debug_getRawBlockAccessList` returning RLP-encoded BAL.

cc <@&1460290804898861117> , <@425572898787426305> , <@962726279336046633>, <@372731338031366165>

**b.hartnett** 11:41
Nimbus EL has eth/71 implemented

**yperbasis** 12:23
Erigon has eth/71 implemented

**ivanlitteri** 15:58
We have it implemented, currently under review in a PR


### 2026-05-11

**matkt0** 12:17
We have documented with <@465903001156976682> our approach for implementing snap sync v2 on Besu . This is a first version and may change in the future. 
https://gist.github.com/matkt/07861d6606a84e8774373b9b17c134fd


### 2026-05-12

**matkt0** 11:26
any news on this one ?

**nero_eth** 14:57
are you saying there is a bug in the specs? Or is it more like dependable transactions in a test that allow you to test that your parallel execution optimization is working?

**nero_eth** 14:59
If it is the latter, there are a bunch of tests [here](https://github.com/ethereum/execution-specs/tree/forks/amsterdam/tests/benchmark/stateful/eip7928_block_level_access_lists) that should all have dependent transactions (where each tx depends on the prev ones), such that if you use the wrong pre-state for parallelization, you shouldn't be able to pass them.


### 2026-05-13

**matkt0** 05:14
not an issue in the spec more missing tests . This one are benchmark tests I was hoping to have the same kind of tests in https://github.com/ethereum/execution-specs/releases/tag/tests-bal%40v7.0.0

I don't know if it is easy or not to add them but it will be better to have that in order to avoid regression in the code . from what I saw we don't have any tests like that on this part

**nero_eth** 07:31
What would that test be testing? That a client is able to pass the test fast enough, such that we can be assured it implements the parallelization correctly, and the test would fail if the execution speed is too slow?

**matkt0** 07:42
The test will verify that I obtain the correct state root if I execute two transactions with parallelization where an account or a slot is shared between two transactions. for example, tx 1 writes to slot A and tx 2 reads from slot A . If we don't have this, it means we are not really testing the parallelization logic with these tests, specifically the fact of applying the state changes (BALs) from previous transactions before running a transaction in parallel.

**matkt0** 07:44
In any case, I haven't seen a test doing this on my side. We can execute transactions correctly without parallelization and have a bug in the code that applies the BAL for transactions in parallel. Not a performance test, just a test to verify this part of the code.

**nero_eth** 07:44
yeah this feels like we could just copy one of the BAL-benchmarking tests over to the BAL tests. cc <@762919002196410400> <@796570016966770688> <@508125616940515329>

**m0_ox** 16:19
will add a few of these variations to the consensus tests, thanks <@680337202521440470> 👍🏽

**m0_ox** 18:10
Put up some scenarios in a PR here: https://github.com/ethereum/execution-specs/pull/2851. Important to include different senders, different scenarios of dependency, etc... so we know clients can't just use `nonce` checks if same sender to parallelize, etc. I think a lot of cases may be covered from previous fork tests when filled with Amsterdam but wanted to make sure we have some multi-tx tests that cover one tx `CREATE` and another sender access, one tx delegates and others trigger code in succession, multiple balance change pass-throughs for exact gas while the last tx uses that gas w/ a off-by-one OOG case as a sanity check.

Lmk in the PR if you think of some other cases that would be good to add.


### 2026-05-14

**matkt0** 05:10
thanks seems to be a good list of scenarios . maybe a test when slot exist in tx1 come back to zero on tx2 and tx3 read it. something like that


### 2026-05-18

**nero_eth** 14:29
Which clients have already completed their post-state root optimization using the BAL?
<@&1460290804898861117>

**jwasinger** 14:31
Geth has implemented it

**lukaszrozmej** 14:38
we have it implemented and had first batch of optimization, we are working at 2nd batch of optimizations here: https://github.com/NethermindEth/nethermind/pull/11573 (hopefully will be done this week). We will still have more optimizations incoming based on profiling devnet 7 and benchmarks on devnet 7 spec + few more optimization ideas from: 
https://github.com/NethermindEth/nethermind/pull/11436#issuecomment-4398512462
https://github.com/NethermindEth/nethermind/pull/11436#issuecomment-4401374379
https://github.com/NethermindEth/nethermind/pull/11436#issuecomment-4401421566
https://github.com/NethermindEth/nethermind/pull/11436#issuecomment-4405040731

**mirgee** 14:42
Besu has

**omerfirmak** 15:53
Hey everyone, I have been working on a EIP-7928 impl and have a quick question.

wrt delegations, spec says:

```
EIP-7702 Delegations: The delegation target MUST NOT be included during delegation creation or modification **and MUST only be included once it is actually loaded as an execution target** (e.g., via CALL/CALLCODE/DELEGATECALL/STATICCALL under authority execution).
```

but in `tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists_opcodes.py::test_bal_call_revert_insufficient_funds[fork_Amsterdam-call_opcode_CALL-blockchain_test-delegated-cold_target-cold_delegation]` a CALL to an account with delegation fails due to the caller not having enough funds for the value transfer. But BAL still includes the authority address, even tho the code at authority was never needed to be read. I'm wondering if this was ever discussed?


### 2026-05-19

**emmajamiesonhoare_30642** 08:01
<@465919937597276181>

**edgl_dev** 12:01
ethrex in a soon to be merged PR


### 2026-05-20

**nero_eth** 06:25
Relaying this message from <@796570016966770688> :

> Heads up, there is a BAL expectation update that is coming to insufficient balance BAL test for 7702 delegated paths with balance transfer.
> This is the [EIP change](https://github.com/ethereum/EIPs/pull/11699/changes/780cc420f00de2ba21283b6c9a61fa95e978f7d6..daa60674d01258d86593bb20c130736ead879c77) and in there I link the recent spec change that was merged as well as the updated test expectation.

I'd put it on the agenda for the next ACDT for discussion.

**nero_eth** 06:26
If ACDT on money is skipped, we can also discuss it on tomorrow's ACD.

**nixo.eth** 21:30
looks like majority is for skipping so far, so adding a placeholder on the agenda for tomorrow


### 2026-05-21

**omerfirmak** 09:31
there seems to be a slight difference between the EIP and spec. 

spec (https://github.com/ethereum/execution-specs/blob/eips/amsterdam/eip-7928/src/ethereum/forks/amsterdam/vm/instructions/environment.py#L397-L402) charges the whole total cost of the opcode (`access_gas_cost + copy_gas_cost + extend_memory.cost`) before accessing the target address, but EIP (https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7928.md?plain=1#L147) requires only `access_cost + memory_expansion` to be charged before the state access.

**nero_eth** 12:06
Thanks for the heads-up!

**nero_eth** 12:08
You're right and I clarified/fixed it [here](https://github.com/ethereum/EIPs/pull/11718).

Tests and specs had it already correct, so, clients passing the `test_bal_extcodecopy_and_oog::oog_at_memory_boundary` test are fine.

**nero_eth** 12:08
cc <@762919002196410400> <@796570016966770688>

**holgerd77** 12:36
We are now ready with our EthereumJS BAL implementation, passing all tests from v7.1.0.

These are the identified test gaps after implementation. <@547171287831805972> let me know if you identify some of these as legit, I could eventually help with test creation on some of them.

**EIP-7928 BAL — suggested test additions**

**1. CREATE2 early failure** (insufficient endowment)
Same bug class as CREATE: the computed address must **not** enter the BAL on early failure. Only CREATE is covered today.

**2. Cross-tx storage no-op preserves prior change**Tx2 re-writing the **same** value must not remove tx1’s `storage_changes`. Single-tx no-op is covered; cross-tx zeroing is covered — this middle case is not.

**3. BAL gas limit after post-tx system work**Item count must be checked on the **final** BAL (incl. EIP-7002/7251), not right after txs. Current test uses an empty block only.

**4a. 7702 delegation blocked by insufficient CALL value**
Updated spec: delegated address stays out of BAL if load gates fail. No dedicated test yet; may conflict with existing insufficient-funds fixture.

**4b. 7702 delegation blocked by stack depth**
Same gate family as 4a — stack at limit before delegation load.

**raxhvl** 12:38
On it!

**gurukamath** 12:40
[PR#2882](https://github.com/ethereum/execution-specs/pull/2882) and [PR#2473](https://github.com/ethereum/execution-specs/pull/2473) should already handle 4a iirc. As far as 4b is concerned, the stack depth limit cannot be triggered with the current tx gas limit

**nero_eth** 14:16
Relaying this message from @felipe :

**nero_eth** 14:17
Let's use this thread to discuss this further. Would be great to get input from all clients (how they're handling it today and what they'd prefer).

**nero_eth** 14:18
The thread: https://discord.com/channels/595666850260713488/1506543443172921464

**omerfirmak** 15:41
question about `Early Rejection of Malicious BALs`. It feels like syscall state reads that happen at the end of the block can invalidate normally valid blocks, since they don't count towards block gas limit. Should this be addressed? It might complicate block building unnecessarily.

**nero_eth** 15:55
there is a rather big buffer, bigger than syscalls would add in items

**omerfirmak** 15:56
Ah, I didn't see the buffer in EIP text.

**omerfirmak** 15:57
ok, I see it now. thanks!

**nero_eth** 15:59
yeah, under the section Block Access List Size Constraint in the eip, we have

```text
The storage_keys is the total number of storage keys across all accounts, and addresses is the total number of unique addresses accessed in the block. With EIP-7981, the cheapest way to add an item to the BAL is a cold SLOAD at COLD_SLOAD_COST (2100, as defined in EIP-2929). ITEM_COST is set deliberately below this minimum to create a buffer of approximately block_gas_limit / 42000 extra items, which absorbs BAL entries from system contract execution (e.g., EIP-2935, EIP-4788, EIP-7002, EIP-7251) and withdrawal recipients (EIP-4895) that do not consume block gas.
```

**nero_eth** 15:59
This will still be updated based on EIP-8038, which changes the price for SLOAD.


### 2026-05-22

**deme1744** 08:42
I am not directly working on the BAL implementation, so I do not have a very good insight of the development of BAL tests/specs, but the way this specific issue was discovered (zkevm eest tests hitting it by chance?) raises a concern for me about how systematic the testing is being approached.

More of these ordering or a like issues might still exist. Do we have a view on how much of the code that matters here is covered by the eest bal testing (i.e. for ref implementation / spec)?

**nero_eth** 08:47
Testing coverage is quite broad already, for sure e.g. relative to other EIPs, BALs is already among the most tested EIPs, but there's definitely always a need for more eyes.
We've now entered a phase in which more and more people look into the EIP, specs, test coverage etc, which I can tell by the increased engagement with the EIP, multple independent contributors raising points where things can be clarified/reworded/further-specified etc. So I'm quite positive but would still be great if you can take a look too.

**deme1744** 08:57
Yes, it does seems a lot of testing is already being done, which I think is especially important for BAL. The risk with BAL is that it indirectly adds a whole set of new rules on state accesses and such that before did not exist (might have existed in EIPs, or not, or ambiguously). Hence, it is not necessarily always clear from just the "new feature" what extra needs to be done.

Of course there is the spec (ref implementation), but most (all?) of these clients were implemented before its existence.

**raxhvl** 08:57
Its difficult to predict. I would say most standard paths are covered by tests. 

The issues coming up now are niche edge cases where clients access state out of order.  7702 had most of these - because it loads multiple accounts so the edge cases can be chained between authority and delgate and the surface area increases. I think we should start fuzzing inputs to expose more.

**raxhvl** 09:13
BAL forces clients to sync up on reads not just writes. This is something new in the protocol, although the tests are in a good shape - there could always be a case where two clients read different state for the same tx (and arrive at the same post state; because how each interpreted the EIP)  - we are constantly discovering such txs and tightnening how clients implement existing EIPs. Fuzzing should help discover more of these.

**nero_eth** 09:35
We know all the opcodes that can get items on the BAL, SSTORE, SLOAD, CALL\*, EXT\*, CREATE\*, BALANCE, COINBASE, SELFDESTRUCT, sys contracts, withdrawals, delegations and deployed contract addresses from initcode calls to empty addresses, which should be a complete list(?), and would want tests that eventually enforce the exact same access order we have in the specs, ensuring everything in the specs - every check - is tested to be sure one cannot even have a different order of checks while still passing.

I think we have that but it might be worth double-checking, <@762919002196410400> and <@796570016966770688> , if there is a way how we could test that even stricter, if not done in the most precise way already. I remember, when we had that topic, we created tests particularly for those edge cases, e.g. `test_bal_extcodecopy_and_oog::oog_at_memory_boundary`, but just to double check, might be worth 🙂

**raxhvl** 10:28
Some of these edge cases occur outside opcode boundary - for example loading a account (such as 7702) is not triggered by an opcode but a tx type. But will double check all our opcode coverage again.

**raxhvl** 10:51
Thanks for these suggestions!

TLDR: 2 test cases extended

1. Agree. `CREATE` test case extended to for `CREATE/CREATE2`
2. Agree. Extended the exsiting test case. 
3.  The existing test already covers the same bug class. Can you explain how the proposed test increase coverage?
4. (a) already covered h/t <@830368514225340436> , <@774033563732541451> . (b)  Agree with guru that we cant reach call stack depth ( rough math: with amsterdam's gas limit of 16M, we can only reach less than half of the 1024 call stack limit)

PR: https://github.com/ethereum/execution-specs/pull/2897


### 2026-05-25

**m.kalinin** 13:49
Engine API. Amsterdam spec has statements about validity of BAL and its inclusion into a payload as a part of the build process. Given that this is EL-only responsibility, should this be in the Engine API?


### 2026-05-26

**nero_eth** 08:46
yeah agree!
What do you think about removing both, from the builder as well as the validator path:
https://github.com/ethereum/execution-apis/pull/811

**m.kalinin** 10:00
looks good to me!

**holgerd77** 10:19
Cool! 🙂 

Test case 3 is a bit of an addition, so tx + system combined and a gas limit tuned in a way that tx only is still under cap and tx + system is over. I am not so deeply in all/the test cases though that I can judge how useful that is or justified. Feel very free to skip, might be too incremental!

**raxhvl** 16:44
Make sense! <@796570016966770688> added this case to our suite - that covers everything so far.


### 2026-06-01

**b.hartnett** 05:19
Does the BAL EIP mandate that the List[StorageChange] field of each SlotChanges tuple is non empty? It wouldn't make sense to add SlotChange with an empty change set so I imagine that this has been implied up to this point but it might make sense to enforce this rule. Should clients validate that the change set is non empty in the BAL validation?

**raxhvl** 06:52
You mean something like this

```
...
"storage_changes": [
      {
        "slot": "0x02",
        "slot_changes": []          // empty inner list
      }
    ]
...
```

The EIP doesnt enforce this validation.  Yeah this is meaningless and bloats the BAL, agree we should add it to the spec.

**b.hartnett** 07:05
Yeah exactly

**raxhvl** 07:08
PR'ed it: https://github.com/ethereum/EIPs/pull/11750

**danceratopz** 08:50
That was fast! Adding to the ACDT agenda!

**nero_eth** 12:54
how far is that draft pr? Asking because we may want to test eth/71 on the next devnet.
EDIT: Found it: https://github.com/ethereum/go-ethereum/pull/34879

**nero_eth** 12:59
Great, all clients should have an eth/71 implementation


### 2026-06-03

**b.hartnett** 13:43
Considering that precompiled contracts are not actually stored in the state trie, then why does EIP-7928 require the precompile addresses to be added to the block access list? The motivation for the read locations in the BAL is to support batch IO but there is no disk IO in this case.

**nero_eth** 19:10
It reduces edge cases

**nero_eth** 19:10
E.g. CALL to a precompile would not be included but BALANCE would?


### 2026-06-04

**b.hartnett** 03:57
But this is not ideal for performance and increases the size of the BAL when the tracked precompile addresses are not needed. In eip-2929 precompiles are pre-warmed (I guess because they don't require any state trie lookup?) so it doesn't seem ideal to record them in the BAL.

**b.hartnett** 03:58
This would be fine in my opinion. If the balance is updated then the account access is needed but not otherwise.

**b.hartnett** 04:22
One potential issue with this idea is the account empty check for EIP-161 which requires the account to be loaded even for precompile addresses but since no empty accounts exist now (since the merge?) this check should no longer be required and clients can skip it as an optimization. See https://eips.ethereum.org/EIPS/eip-7523. Whether clients have implemented this optimisation or not would create differences in the BAL if we didn't track all precompiles accessed.


### 2026-06-16

**spencer_tb** 09:51
What was the end result of this PR: https://github.com/ethereum/execution-specs/pull/2900
Can we close it, or is it a change we want in for glamsterdam-devnet-6? <@792404665068158998>

**omerfirmak** 09:56
https://discordapp.com/channels/595666850260713488/1506543443172921464


### 2026-06-18

**jwasinger** 15:15
did we ever determine whether including the reads in the BAL leads to a real performance gain?  or at least alleviates some pathological benchmark?  For geth, trying to load state from the reads makes execution slower overall in the general case


### 2026-06-19

**nero_eth** 08:15
Yeah, that one one of the big focuses at interop. For most clients, comapring full BAL with "no reads", the gains we saw were quite significant (up to 1.5-2x on avg).
Also, if we go for splitting the BAL from the ExecutionPayloadEnvelope in hegota and make it travel the wire independently, then builders can publish it even earlier (nothing signed inside the BAL that could be an unbundling risk) and clients can start prefetching (+ post-state root) calculation even before the payload arrived.

**jwasinger** 11:43
okay, so only geth is an outlier, in that we haven't found the reads to lend a performance gain yet


### 2026-06-29

**matkt0** 13:27
Yes, in Besu, we're seeing better results with read. We haven't tested the possibility of linking the read to the transaction. I remember discussions about that. <@792404665068158998>

**matkt0** 13:29
we are the dicussions regarding that ? it could be a really good improvement

**nero_eth** 13:31
Yeah we discussed that but decided against after reviewing the benchmarks gathered in svalbard.
What results do you see for those two tests: `test_single_opcode.py__test_sload_bloated_prefetch_miss[1GB-fork_Amsterdam-benchmark_test-existing_slots_False-distinct_senders_False-benchmark_*M]` and `test_block_access_lists_max_sloads.py__test_bal_max_sloads[fork_Amsterdam-benchmark_test-forward-benchmark_*M]`?

**nero_eth** 13:32
[test 1](https://github.com/ethereum/execution-specs/blob/forks/amsterdam/tests/benchmark/stateful/eip7928_block_level_access_lists/test_block_access_lists_max_sloads.py#L64) and [test 2](https://github.com/ethereum/execution-specs/blob/forks/amsterdam/tests/benchmark/stateful/eip7928_block_level_access_lists/test_block_access_lists_max_sloads.py#L64).

**matkt0** 13:43
How do you prevent prefetching? Because if they're not in the BAL, we'll get BAL mismatches. or do you mean prefetch of missing keys in the database ?

What is the name of the test suites with this tests? We can't find them in benchmarkoor or in our local environment.

**nero_eth** 14:00
one tests includes the bal items in revers order in which they are accesses, this is the worst-case. The other is the happy case

**nero_eth** 14:01
let met forward that to <@508125616940515329> and <@131476523050860545> who may know why you don't see those tests.

**nero_eth** 14:01
Test is called `test_bal_max_sloads`

**nero_eth** 14:03
If there's be huge differences between reverse and forward and this turns out to be a state-access worst-case, then changing it would be the way to go.
Last time we checked in svalbard this wasn't the case. If things change across clients we could change that in hegota, adding the indices to reads but I wouldn't change anything for glam now.

**skylenet** 14:39
we haven't ran the BAL benchmarks for some time now, but this should change soon since building the stateful tests payloads got quite easier in the past days. 

But here's a sample run from past benchmarks with `test_bal_max_sloads` :  https://benchmarkoor.core.ethpandaops.io/compare/groups?suite=cc318a7af147902c&groups=besu%3Abal-mode%3Dsequential%3Bbesu%3Abal-mode%3Dnobatchio%3Bbesu%3Abal-mode%3Dfull&sample=%2210%22&tableBase=%220%22&filter=file%3Dblock_access_lists_max_sloads (Takes a bit to load)

**nero_eth** 15:01
but <@680337202521440470> should be able to run them himselves I guess? Where is the problem karim?

**malanicastrol** 15:06
what is the issue mate?

**eth_pooly** 18:23
<@1513367182694678544> SCAM

**eth_pooly** 18:23
<@792404665068158998> watch out


### 2026-06-30

**matkt0** 05:14
I was not able to retrieve them . With the link from Rafael I think it is good

**matkt0** 07:18
ok I verified and it seems the last generated tests was for devnet 3 https://github.com/NethermindEth/gas-benchmarks/actions/runs/25216010948
So I don't think it will work anymore with the modification we did. if you can build the statefull tests again it will be nice

<@792404665068158998> if you look at the old tests it seems there is a difference between the two tests

https://benchmarkoor.core.ethpandaops.io/runs/1778599648_9c3f07e5_besu-bal-full?page=1&pageSize=20&sortBy=order&sortDir=asc&q=py__test_sload_bloated_prefetch_miss+existing_slots%3DFalse+distinct_senders%3DFalse+label%3D1GB

https://benchmarkoor.core.ethpandaops.io/runs/1778599648_9c3f07e5_besu-bal-full?page=1&pageSize=20&sortBy=order&sortDir=asc&q=test_block_access_lists_max_sloads+label%3Dforward

but we changed a lot the code , so it will be nice to verify again

**nero_eth** 09:42
have to loop in <@131476523050860545> and <@508125616940515329> who can help you better on that

**jochembrouwer** 09:52
ok I verified and it seems the last

**minage_17933** 23:52
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-07-18

**nero_eth** 10:03
Looking at the BAL json rpc methods, we have the following specs:

**User-facing**
  • `eth_getBlockAccessList(number|tag|hash)` -> json access list (array of account changes), `null` if block unknown or `pending` - errors: `-32001` pre-Amsterdam, `4444` pruned
  • `debug_getRawBlockAccessList(number|tag|hash)` -> raw rlp bytes, `0xc0` when empty - errors: `-32001`, `4444`

  **Engine API**
  • `engine_newPayloadV5` - `ExecutionPayloadV4.blockAccessList` (rlp data) required, `-32602` if missing
  • `engine_getPayloadV6` - returns `ExecutionPayloadV4` incl. `blockAccessList`
  • `engine_getPayloadBodiesByHashV2` / `...ByRangeV2`- each body carries `blockAccessList: DATA | null` (`null` = pre-Amsterdam or pruned)                                              
                                                                                                                                                                                        
  **Block**                                                        
  • `eth_getBlockByNumber/Hash` include `blockAccessListHash` for Amsterdam blocks

Here's a summary where client still differ in their BAL specific json rpc implementation based on glamsterdam-devnet-7:
https://hackmd.io/@Nerolation/Hk1WTpuVze

Right now, every client deviates from the specs a here and there.
Also created a PR that clarified certain points where clients differed:
https://github.com/ethereum/execution-apis/pull/851

cc <@&1460290804898861117>


### 2026-07-20

**matkt0** 08:12
<@792404665068158998> do we have a rpc compat tests suite for glamsterdam in order to validate all the changes in https://hive.ethpandaops.io/#/group/glamsterdam-quick . Because I don't seem them

**qu0b** 09:19
cc <@372731338031366165> do we have something like this for glamsterdam?

**mysticryuujin** 12:15
I don't think so, rpc-compat depends on hivechain, and hivechain is still pre-osaka. Idk if STEEL has tests?


### 2026-07-21

**qu0b** 05:44
lets get hivechain updated?

**boma_naps** 07:19
That can be possible and also maybe after the update we can officially cut a release for JSON RPC with all this detail in it what do you think <@372731338031366165>

**qu0b** 07:25
It would be great to have the JSON RPC tests running before the amsterdam goes live

**qu0b** 07:26
How can we get hivechain updated?

**qu0b** 07:29
can we just run the rpc-compat tests directly against the nodes like we do with the hive comsume tests?

**matkt0** 07:42
regarding your document, why slot keys and slot values should be padded ? why not short hex ?

**mysticryuujin** 12:45
We have PRs to upgrade hive's test chain to Osaka, but it needs reviews from maintainers, and upgrading to Glamsterdam is possible but same problem, need help from smart people 😅

**qu0b** 13:04
could you share the links of what the current blocks are so we can ping people to take a look

**mysticryuujin** 13:12
This is my hacky PR for Osaka: https://github.com/ethereum/hive/pull/1567 - all the logic is in https://github.com/ethereum/hive/tree/master/cmd/hivechain

**qu0b** 13:12
cc <@892053833121923094> could you have a look?

**marioevz** 15:00
Taking a look now

**marioevz** 15:40
This needs <@194432762315407360> attention because of hivechain, sorry for the delay

**.fjl** 18:52
Hello

**.fjl** 18:52
I will check the PR!

**mysticryuujin** 18:59
My PR is only for Osaka because of an issue with go-ethereum seemed to warrant a bump. But I'm not sure how we get to Glamsterdam given that it's still WIP 😅

**mysticryuujin** 19:00
It would probably make sense to just do one big bump of the chain if possible since we have to regenerate all the tests anyway

**.fjl** 21:51
I just merged it

**.fjl** 21:53
We will usually add some tx-modifiers to test fork-specific features, but there wasn't anything worth testing on RPC in Osaka really, except eth_config.


### 2026-07-22

**taratorio** 06:42
Looking at the BAL json rpc methods, we

**mirgee** 07:42
<@372731338031366165> <@194432762315407360> 
Not sure if it's relevant but in May I have opened a PR enabling amsterdam block generation in hive: https://github.com/ethereum/hive/pull/1468
It was tested against at this point quite old geth version so it may be out of date


### 2026-07-27

**matkt0** 08:52
we merged the rpc modification on Besu https://github.com/besu-eth/besu/pull/10828, feel free to ping us when some tests are available to be sure we are not missing something

**matkt0** 08:52
do we want to merge the fix on glamsterdam devnet 7 ?


### 2026-07-28

**mysticryuujin** 15:29
I created a new hive PR that in theory updates the hivechain to glamsterdam using geth's devnet-7 branch:
https://github.com/ethereum/hive/pull/1589


### 2026-07-29

**qu0b** 14:48
can we get this merged cc <@892053833121923094> 🙏, when rpc-compat glamtserdam?

**marioevz** 16:32
Tagging <@194432762315407360> again because this touches hivechain+rpc-compat

**mysticryuujin** 17:09
I'm trying to build a branch in execution-apis that contains all the PRs and fixes needed but it's a moving target with a lot of dependencies spread out

**.fjl** 22:51
Is the fork definition somewhat settled now?

**.fjl** 22:51
I usually delay making execution-apis tests for the next fork until it is somewhat stable and the chain can be loaded in production clients.

**.fjl** 22:52
It's kinda annoying if we have to keep remaking the tests for every EIP change when it touches blockhash

**.fjl** 22:53
I realize this can be a blocker because we really want to test the next stuff. So it might be time now, and also seems like not too many EIP changes will still happen

**mysticryuujin** 23:09
I think there be bugs still, I tried to use the ethpandaops/glasterdam-7 branches to build hivechain in one of my PRs and the other clients refused to import the block. I opened an issue about it in the specs repo. 🤷🏻‍♂️ but I'm mostly fumbling around in the dark lol

**qu0b** 23:49
it should be time


### 2026-07-30

**marioevz** 15:11
<@372731338031366165> I saw your issue in the specs repo and I think it has all info I need, I'll get to the bottom of this today

**marioevz** 17:52
Hey <@372731338031366165> I've created https://github.com/MysticRyuujin/hive/pull/2 to your branch to fix this issue.

The culprit was EIP-7997 handling by geth at the fork boundary. This should be gone by Devnet-8 spec, but prior to this, if the contract was absent, Geth would put it in the state at the beginning of the first Amsterdam block, and this diverges from all other client implementations, and this was the difference you were seeing in the BlockLevelAccess list.

The spec tests nor devnets ran into this issue because they placed the contract directly in genesis, so at the time of the fork, geth did not modify the state and was in agreement with other clients.

This PR places the contract in the genesis to side-step this issue in Devnet-7 implementation of geth (again, gone by Devnet-8 hopefully and we do include a test for this now already).

I've verified that nethermind, erigon, reth, and besu process the block correctly without issues.

**marioevz** 17:54
I will however still consider this bit of the issue you created and add tests in the specs:
> tests/amsterdam/eip7928_block_level_access_lists/ has a BAL file for every sibling block-level/system EIP — eip2935, eip4788, eip4895, eip7002, eip7251, eip7702, eip7708 — but none for EIP-8282 builder deposit/exit requests.

This is a true gap and we will address it 🙌


### 2026-07-31

**matkt0** 10:17
quick question <@755913785620824175> is this PR was already in the devnet 7 test https://github.com/ethereum/EIPs/pull/11902 or it is something new to devnet 8 ?

**spencer_tb** 10:50
This was in devnet 7 and wrapped within: https://github.com/ethereum/execution-specs/pull/3126 🙂

**matkt0** 11:07
ok thanks


### 2026-08-05

**nero_eth** 13:34
Would be great to have a quick status update how far clients are with snap v2.
cc <@&1460290804898861117>

**barnabasbusa** 13:35
afaik nobody is ready 😄

**barnabasbusa** 13:35
but many are working towards it

**edgl_dev** 13:36
we have an outdated pr, need to rebase it, but have done almost no testing


### 2026-08-06

**mirgee** 06:12
Besu’s snap v2 implementation is functionally complete and tested (including reorg handling). Next, we’ll focus on expanding test coverage and benchmarking performance gains compared to v1.

**edgl_dev** 12:37
is it on a branch or image we could use? would be useful to test with it

**mirgee** 12:38
It's on the main branch


### 2026-08-14

**b.hartnett** 13:53
Have any ELs implemented the 'Early Rejection of Malicious BALs' section from EIP-7928?https://eips.ethereum.org/EIPS/eip-7928#early-rejection-of-malicious-bals. I'm wondering how important this is to implement.


### 2026-08-17

**nero_eth** 21:50
It might depend a bit on clients' exact timings (how long I/O vs execution takes) and how parallelization is implemented using BALs. 
The attack is more on the theoretical side, I'd agree with that, and is economically irrational as it would require to win a bid.


### 2026-08-27

**nero_eth** 14:59
I looked into engine rpc responses for undecodable bals and only reth and geth returned the correct INVALID. Other clients return -32602. This has been defined in the EIP but not in the execution-apis.

This PR specs it in execution-apis:
https://github.com/ethereum/execution-apis/pull/869
(find links to PRs against affected clients in the PR too)

cc <@425572898787426305> <@&1460290804898861117>


### 2026-08-28

**m.kalinin** 06:01
merged!


### 2026-09-01

**nero_eth** 08:29
There's a bug in besu accepting invalid BALs, with fields having values with leading 0s:
https://github.com/besu-eth/besu/pull/11216

This is the EELS PR for testing:
https://github.com/ethereum/execution-specs/pull/3486

cc <@680337202521440470>

**matkt0** 10:03
do you have hive tests to validate the fix ?

**nero_eth** 10:33
Yeah in the EELS pr

**matkt0** 10:46
ok I will take a look thanks

**matkt0** 11:16
<@792404665068158998> Right now your modification expects INVALID_BLOCK_ACCESS_LIST (status: INVALID), but if you decode these fields as real RLP scalars, a leading zero fails at parse time. on Besu that’s -32602, same as any other bad blockAccessList encoding.

Feels more like malformed params than a BAL content/hash mismatch. Why not engine_api_error_code=EngineAPIError.InvalidParams here?

**nero_eth** 11:26
yeah I agree! will fix that

**matkt0** 11:28
also I'm not sure regarding this PR https://github.com/besu-eth/besu/pull/11177, I did a revert because it was creating new failing tests as hive is waiting for 32602 but your change is changing that

**matkt0** 11:28
for example https://hive.ethpandaops.io/#/test/glamsterdam-quick/1788209685-4abba6b644db119cad4f972f03248056?testnumber=578

**matkt0** 11:29
for me it is the same for https://github.com/ethereum/execution-specs/blob/e5b6e3b5ccd68eb47f2cba35da16cd2b240cb8b8/tests/amsterdam/eip7928_block_level_access_lists/test_block_access_lists_invalid.py#L1700


### 2026-09-09

**mattsse** 10:25
do we also need some early rejection on rlp decode level?
like additional limits, on nested vecs or size limits in general, because a large malicious BAL can be quite expensive to decode both memory and cpu
but I guess this "issue" is similar to payload decoding in general
so perhaps more of an issue for the relay validation apis with untrusted access


### 2026-09-26

**nero_eth** 15:21
Yes, clients should probably have such additional limits, that go beyond the 10 mib payload size which the CL enforces already.
I'm less sure if this should become part of the specs, as every of those new limits (e.g. nestedness) would need to be a superset of what the protocol allows and we'd never introduce new actual constraints.
If that's the case, I think it's also fine to view it as a client optimization where clients must minimize the time to invalidate a payload and invalidation must never take longer than then worst-case valid payload.

**nero_eth** 15:22
<@&1460290804898861117> would love clients to double check their early-invalidation logic. For some clients that are fast, slow invalidation might be less of an issue. For others it could be.


### 2026-09-30

**nero_eth** 09:34
Can EL clients increase the BAL retention window?
<@&1460290804898861117> 

All accept geth prune BALs. The ask would be to increase it to 14299 epochs (from 3533), to match the CL payload retention window.
cc <@586161934425128960> <@845691100072509460> <@796570016966770688>


### 2026-10-02

**matkt0** 07:39
we are merging it on Besu https://github.com/besu-eth/besu/pull/11417


## Thread: BAL 12


### 2026-02-11

**wolovim** 17:32
https://forkcast.org/calls/bal/012

**nero_eth** 17:35
The summary is amazing! Never saw it before.

**wolovim** 17:43
glad its useful! dms open for any further feedback or feature requests


## Thread: BAL 13


### 2026-02-25

**wolovim** 18:08
https://forkcast.org/calls/bal/013


## Thread: BAL Block Building Testing


### 2026-04-13

**spencer_tb** 12:41
So I think <@796570016966770688> is working on a `consume build-block` hive based simulator. The idea here as I understand is to use the existing tests to create a new fixture type with just the transactions via the `testing_buildBlock` endpoint, and verifying the output is what we expect from the fixture. Somewhat adjacent, I would like/prefer if clients had a module level tests runner for this, like evm blocktest/statetest/enginetest(new idea)

**spencer_tb** 12:47
<@762919002196410400>, right now the way we are filling with t8n means the client only be used for the state transition function, where EELS always builds the block.

Originally within EEST we were filling with geths t8n and something called b11r (the block builder). So the client handled all state transition instances as well as block building. This is something we could add, and fill using each clients t8n/b11r for all the tests. Get a has of the fixture result. Compare against call clients. More complex (client team maintenance) but faster.

Then we have "filling" with the method which I think you suggested recently, and is more integrated with the stateful benchmarking process. Where we use a live clients real `testing_buildBlock` endpoint to "fill" the tests. Do for all clients and then compare. This feels more end to end. Less complex (only one endpoint to maintain) but slower I think.

**spencer_tb** 12:51
The question I have now is which do we do, all, some or one of them:
- New fixture in EELS, consume engine like simulator (consume build block), use the client endpoint directly, compare against expected fixture result.
- New fixture in EELS (same one), but module level for all clients, evm blocktest style but "evm blockbuild"
- Add b11r back to geth and all clients, fill tests like we currently do but across all clients, and compare fixture hashes.
- Fill against live clients using the `testing_buildBlock` endpoint, and compare fixture hashes.

**spencer_tb** 12:51
Just dumping my thoughts here.. 😛

**jochembrouwer** 12:52
For the live variant we would need to control the gas limit in the testing_buildBlock endpoint, as otherwise the fixture hash will diverge if a client bumps up/down/changes the gas limit compared to the fixture

**spencer_tb** 12:53
Yeah I'm really thinking we'll need a `--block-gas-limit` flag for filling now!

**jochembrouwer** 12:56
For current benchmarkoor runs we are filling these tests against a snapshot using Nethermind, also using testing_buildBlock, so in some sense the block builder of Nethermind is tested here: if it would fill incorrect blocks then when re-executing these blocks on other clients (also on Nethermind - but would be a bit weird if it would reject their own built blocks (this is ofc. possible as re-execution is different code path than `testing_buildBlock`)) if a client rejects it could be a problem with block builder, or a problem in that specific client.

Filling directly from EELS where EELS drives `testing_buildBlock` would be a very handy endpoint/tool 🙂

**spencer_tb** 12:58
I would like 1/2/4 here personally

**raxhvl** 13:13
could we add gas limit to the testing endpiont. It seems logical to me, "Hey client build this **test** block with exactly these txs in this order and use this gas limit for the block"

**jochembrouwer** 13:16
Yes I have [asked](https://github.com/ethereum/execution-apis/pull/710/changes#r2944088614) on the testing endpoint PR 🙂

**jochembrouwer** 13:17
Note that we cannot set the gas limit to a specific value, as we are bound by the chain rules (bump at most 1/1024 or lower at most 1/1024 w.r.t. previous block gas limit)

**raxhvl** 13:20
Thinking out loud: What if we dont follow the rule?

The testing endpoint is stateless, do you think setting the gas limit to an arbritary value for a certain test block will have harmful side effects?

**jochembrouwer** 13:30
Testing endpoint would need a parentHash to build on, so it depends on the approach if you would override chain rules to make it build something (invalid block if you re-execute).
It also makes it hard in my mind to execute the built block if you want to do this, because you would ask to run a block which is invalid due to chain rules. This requires clients to override rules, e.g. ignore gas limit bump rule

**raxhvl** 13:33
fair point - gas limit doesnt exist in vaccum and it bounded by pre state (parent block). So breaking that will obvisouly have side effects.

**jochembrouwer** 13:36
So the current approach to fill benchmark tests against a snapshot (e.g. recent mainnet snapshot) is to config client to set a high gas target, then make client build X blocks without transactions on top of this (to reach gas target) and then start building the blocks for the benchmark(s). This creates a valid chain such that other clients can re-execute if they also can start their client at the used snapshot height


### 2026-04-15

**jochembrouwer** 07:47
I was not aware but testing_buildBlockV1 got merged https://github.com/ethereum/execution-apis/pull/747
I thought that https://github.com/ethereum/execution-apis/pull/710 was the active one 😅 

Have asked for the gas limit, ideally this would be discussed before the merge, but I guess I was on the wrong PR all the time 🙁


## Thread: Can EL clients increase the BAL


### 2026-09-30

**nflaig** 09:35
there is an issue on each EL repo for this already

**nflaig** 09:35
but there was a question from Erigon on why this is needed, explained here https://github.com/erigontech/erigon/issues/24100#issuecomment-5908405242

**tersec** 09:36
see also https://discord.com/channels/595666850260713488/1552704440946139209

**nero_eth** 09:41
At a 200M gas limit with BALs growing linearly from today's measured ~72 KiB (about 241 KiB compressed per block), retaining BALs for 3,533 epochs is about 28 GB. Retaining for 14,299 epochs is 113 GB, so this adds 85 GB of compressed BAL data per node (130 GB uncompressed).

**nflaig** 09:51
we can probably reduce this to 8192 with Kev's EIP https://eips.ethereum.org/EIPS/eip-8383 in hegota

**nflaig** 09:52
other than that, to decouple this dependency further we would need
- https://eips.ethereum.org/EIPS/eip-8146 (so bals are no longer part of `ExecutionPayload`)
- or https://eips.ethereum.org/EIPS/eip-8237 (which completely removes the payload syncing on CL side)

**tersec** 09:53
8237 was already DFI'd

**nflaig** 09:55
but what Marius is saying here https://discord.com/channels/595666850260713488/1551749131289235487, it seems BALs help out a lot during full sync for ELs as well

**nero_eth** 10:23
yes they do.
ELs that are offline for longer than 3533 epochs, are maybe better-off re-syncing using snap than trying to catch up, but this is still to be validated.
Without a BAL they have a 4-8x disadvantage compared to nodes at the tip of the chain. They can use the full slot (12s) vs only 6s of it (= worst-case at tip of the chain), so they also get a 2x.
Still, they end up 2-4x slower (which for avg blocks is still easily doable as we don't see blocks that take that long to execute),  so they would probably still easily catch up, but longer retention would def help here

**tersec** 10:25
Looks like 8146 was already DFI'd also

**nero_eth** 12:27
Correcting myself, I don't think that discarding state and starting with a fresh snap sync is fast for avg node setups. There's just a lot of state to download for mainnet.
So, keeping more BALs is not only great for CL blinding - avoiding keeping duplicated data on both layers, and also for EL catch-up with re-execution.

**nflaig** 13:01
yeah both of these are DFI'd, just floating ideas how we can remove this dependency, but if BALs are required for efficient full sync this might not be a good idea either way

**jochembrouwer** 13:17
Can we find out in ELs that if we are beyond BAL retention window that we do not discard old state, but use BALs (of those what we can retrieve, so at least ~3533) to help with healing? This seems like snap/1 healing phase, but we get bonus that all recent "touches" are in the BAL (which helps sync with snap/2)
Maybe <@402853454126776320> has some ideas here? 😄

**nero_eth** 13:21
it's a trade off, after all. 
I'd say it's more "in theory" they are useful for full-sync catch-up. In practice nodes are rarely offline for that long and would probably accept re-sync. In the end we increase disk footprint for every node such that a tiny fraction can catch up faster.

**nero_eth** 13:24
healing is not the problem here, syncing on the EL neither. It's more that CL nodes want to blind the BALs but can't because in order to provide valid responses to peer they would also need to unblind the BALs again and, right now, only geth would be a reliable partner to do so because they for sure still have the BAL.

**nero_eth** 13:25
To me it sounds reasonable to extend the retention window to 14299 * 32 blocks, and as a follow-up, we should integrate the non-finality clause for keeping more BALs in cases of non-finality (which might be a more involved change)

**garyrong** 15:26
It’s always acceptable and cheap to retain more BALs in geth

**m0_ox** 20:42
~~Can CLs agree to only blind finalized payloads, or accept that BALs may be unavailable if non-finality lasts longer than `HISTORY_PRUNE_EPOCHS`?~~ [answered this myself below – not likely]
That would keep the EL pruning simpler. Otherwise, could the EL adopt something like `[min(current_epoch − HISTORY_PRUNE_EPOCHS, finalized_epoch), current_epoch]` for BAL retention (keeping the usual window plus anything not yet finalized)?

**m0_ox** 20:44
Also... doesn't this also apply to transactions and withdrawals for blinding unfinalized payloads? 🤔

**m0_ox** 20:51
ah jsut catching up on this discussion [here](https://discord.com/channels/595666850260713488/1549841282652971111/1551613020759916557). Answers my question on the blinding alignment.


### 2026-10-02

**matkt0** 07:37
If we see that we're far from the head and no longer have the BALs, we could use a technique that heals the state by running only the last phase of snap sync v1. We can detect the paths that changed and fix them afterward. The tricky part is updating the flat DB, especially for deleted slots. That's still doable if we analyze the paths we're healing. This could let us catch up to the head faster without running a full snap sync again. It does take some code, though, and we'd need to keep snap v1's `GetTrieNodes`. I already had a similar feature in Besu in the past, but I'm not sure the coding effort is worth it.

That said, it's still the problem: if the state changes faster than we can heal it, we'll never catch up.


## Thread: Did we changed something on  bal-quick


### 2026-03-03

**draganrakita** 14:22
Do they include devnet-3 changes, maybe this is a reason?

**qu0b** 14:22
I think its because of this <https://github.com/ethpandaops/bal-devnets/pull/37>

**qu0b** 14:23
spencer also updated the workflows to <https://github.com/ethpandaops/bal-devnets/pull/34> target bal-devnet-3

**qu0b** 14:23
is this okay fo you or do you still want bal-devnet-2 tests running?


## Thread: Erigon now has support for the following


### 2026-04-29

**skylenet** 07:50
Can you double check if this looks good for you. (Ignore override timestamps):

```yaml
    - id: erigon-bal-full
      client: erigon
      metadata:
        labels:
          bal-mode: full
      image: ethpandaops/erigon:bal-devnet-3
      extra_args:
        - --override.osaka=1774899169
        - --override.amsterdam=1774899169
        - --fcu.background.commit=false
        - --exec.no-merge=true

    - id: erigon-bal-sequential
      client: erigon
      metadata:
        labels:
          bal-mode: sequential
      image: ethpandaops/erigon:bal-devnet-3
      extra_args:
        - --override.osaka=1774899169
        - --override.amsterdam=1774899169
        - --fcu.background.commit=false
        - --exec.no-merge=true
        # Bal mode flag
        - --exec.serial

    - id: erigon-bal-nobatchio
      client: erigon
      metadata:
        labels:
          bal-mode: nobatchio
      image: ethpandaops/erigon:bal-devnet-3
      extra_args:
        - --override.osaka=1774899169
        - --override.amsterdam=1774899169
        - --fcu.background.commit=false
        - --exec.no-merge=true
        # Bal mode flag
        - --exec.batched-io=false
```

**skylenet** 07:50
🔝  <@845538039169286164>

**skylenet** 12:05
I'm also seeing this happening on a bloated mainnet based snapshot:

> [INFO] [04-29|12:01:26.516] [4/6 Execution Prune] pruning table periodic progress table=ChangeSets3 blockNum=24384166 
> 
Should I also set ` --exec.no-prune=true` ?

**skylenet** 12:27
Doesn't seem to work. I still get those logs. run in here: https://github.com/ethpandaops/benchmarkoor-tests/actions/runs/25108509096/job/73575863337#step:5:709 

Can you guys help me on this and have a look? <@845538039169286164>

**skylenet** 13:56
<@954738828445372416>

**taratorio** 14:38
hey, Mark is looking into it


## Thread: Hey everyone, I have been working on a


### 2026-05-18

**omerfirmak** 15:59
I believe it is just due to the order of checks in the spec, which results in a false depedency on the authority account.

**m0_ox** 17:03
All gas checks are performed before the balance is assessed - in yellow paper also I believe this is true. This is the reason it's still in BAL because these were touched when assessing the gas.

**m0_ox** 17:09
OOG / exceptional halt check on the instruction takes precedence to insufficient funds / balance check

**omerfirmak** 17:10
Yes, but reading the delegated account's state and it's code is not a part of gas checks, no?

**omerfirmak** 17:11
Only checking if it is warm/cold is required for gas checks

**m0_ox** 17:11
It would create some efficiencies I think, though, if we could check balance earlier

**m0_ox** 17:11
I see, let me check the exact test case you referenced

**omerfirmak** 17:16
my impl works something like

```diff
diff --git a/src/ethereum/forks/amsterdam/vm/instructions/system.py b/src/ethereum/forks/amsterdam/vm/instructions/system.py
index 14a8bd133..00f37d267 100644
--- a/src/ethereum/forks/amsterdam/vm/instructions/system.py
+++ b/src/ethereum/forks/amsterdam/vm/instructions/system.py
@@ -455,9 +455,6 @@ def call(evm: Evm) -> None:
         if code_address not in evm.accessed_addresses:
             evm.accessed_addresses.add(code_address)
 
-    code_hash = get_account(tx_state, code_address).code_hash
-    code = get_code(tx_state, code_hash)
-
     # TODO: Consider consolidating charge_gas + charge_state_gas into
     # a single gas charge to avoid duplicate EVM trace entries.
     # Applies here and in create, create2, selfdestruct. See #2526.
@@ -491,6 +488,9 @@ def call(evm: Evm) -> None:
         evm.gas_left += message_call_gas.sub_call
         evm.state_gas_left += call_state_gas_reservoir
     else:
+        code_hash = get_account(tx_state, code_address).code_hash
+        code = get_code(tx_state, code_hash)
+
         generic_call(
             evm,
             message_call_gas.sub_call,
```

**omerfirmak** 17:17
but for all CALL* opcodes, obviously

**m0_ox** 17:19
Yes I see your point

**m0_ox** 17:21
I think there is some reasoning here that we charged the gas for the access, therefore we have accessed it. But technically you don't need to do so if there isn't enough funds, you only need to assess whether there is enough for COLD / WARM and if it can succeed, only then do you need to actually load it.

**omerfirmak** 17:23
could be an easy optimization

**m0_ox** 17:25
I'm not sure if this exact case was discussed, but I believe the reason is something like "we charged for access therefore we access it". I think there is room for making this optimization for sure... but we'd have to all agree on this.

**omerfirmak** 17:27
Yeah, of course, I just wanted to bring it up.

**m0_ox** 17:27
It's a good point. I think it's worth discussing.


### 2026-05-19

**omerfirmak** 08:43
if this goes thru,  `process_message_call` will need a touch up as well to align the top level call behaviour.

**deme1744** 12:14
This seems to be the same issue we have been hitting in nimbus? see https://discord.com/channels/595666850260713488/1498758081016889464/1501512775048888400

I saw there is a PR open to reverse the order: https://github.com/ethereum/execution-specs/pull/2473

**gurukamath** 13:17
This seems like a reasonable thing to expect imo. We don't access the delegation unless we absolutely have to. In this case, that means

1. There is enough gas including to pay for the delegation access
2. There is enough balance for the call to transfer value
3. The stack depth limit is not violated

**m0_ox** 15:42
EIP clarification and I linked here to the spec change and the test change: https://github.com/ethereum/EIPs/pull/11699

**omerfirmak** 17:45
do the tests cover top level calls failing due to insufficient funds too?

**omerfirmak** 17:46
seems like https://github.com/ethereum/execution-specs/pull/2473 only changes the inner calls' behaviour

**draganrakita** 17:59
wait wait, what is reasoning for changing order of this?

**draganrakita** 18:00
Delegation loading is done when gas for it is consumed

**omerfirmak** 18:00
not necessarily

**omerfirmak** 18:02
it only needs to be loaded when we know the bytecode will be executed

**draganrakita** 18:03
Every part of BAL works when gas is spend load the account, why make a difference here?

**draganrakita** 18:03
I know it can be different, but the reasoning is wrong imo

**draganrakita** 18:04
It needs to be loaded to check if it cold or warm, so you need to access the state to know about it

**omerfirmak** 18:05
> It needs to be loaded to check if it cold or warm
why would you need to load the actual account state or bytecode from db to know if it was warm or cold?

**omerfirmak** 18:06
regardless of the warm/cold, if you don't have enough gas to access it, BAL won't include it.

**omerfirmak** 18:07
so, the node shouldn't need to load to figure out what the dynamic gas would be either

**draganrakita** 18:08
Bcs this is a place you load accounts, this is what all clients have implemented

**draganrakita** 18:09
<@126385519469789184> not sure why you want to change this, this is not small change and all clients would need to do it

**omerfirmak** 18:09
Sorry but they have implemented it in a suboptimal way then :/

**draganrakita** 18:09
No they didn't

**draganrakita** 18:09
It is implemented in right way, when you spend gas for loading it is included in BAL

**draganrakita** 18:10
This assumption is why it is in that place

**omerfirmak** 18:10
So, loading the bytecode regardless of actually needing it  or not is optimal?

**draganrakita** 18:11
You are breaking assumption here <@126385519469789184> this is what matters

**omerfirmak** 18:12
which is what exactly? If user pays for some state access, it should be in BAL?

**draganrakita** 18:12
Yes

**omerfirmak** 18:12
What is the benefit?

**draganrakita** 18:13
And btw we are talking about edge case here, this is not usual path you are talking about

**draganrakita** 18:13
> What is the benefit?
Not breaking assumptions

**omerfirmak** 18:14
I am not saying that this is a huge deal, just the natural thing to expect

**draganrakita** 18:14
Lets a least discuss this with broader crowd, this is not small change as all clients have checks in different places

**draganrakita** 18:15
>  am not saying that this is a huge deal, just the natural thing to expect
I would say expectations are different here.

**omerfirmak** 18:15
of course, I just brought it up.

**omerfirmak** 18:16
Looks like it. I think of BALs as the smallest set of state interactions that nodes can to do in order to execute a block.

**omerfirmak** 18:18
> Not breaking assumptions

if you actually think of it as "checking that the caller has the funds to cover the transfer before doing anything else ~~(incl target related gas checks~~)", it doesn't really break any assumptions.

**omerfirmak** 18:38
~~actually with that thinking even the target account should be omitted from BAL when that check fails~~

**m0_ox** 18:54
Exceptional halt / instruction validity is done before any insufficient fund checks. The target is loaded to check its code, etc. There is a boundary for this earlier in the static checks but if you clear enough gas for that you check if account is alive, etc, so no the target would not be omitted if this check fails.

**m0_ox** 18:58
There are a few cases where if we check balance we can make things more optimized, but for the sake of simplicity and not breaking previous assumptions, the gain is not worth the increase in complexity. I think this suggestion inches into this territory so while it is an optimization, it is worth discussing whether this is worth the added complexity across client teams.

**omerfirmak** 19:08
> Exceptional halt / instruction validity is done before any insufficient fund checks
that is just one way of doing it tho. it doesn't have to be that way. an implementation might very well just do the fund check first and avoid doing any target related state lookups and it wouldn't have created a consensus issue before BALs.

**omerfirmak** 19:11
wait, insufficient funds don't consume all forwarded gas. ignore that:)

**m0_ox** 19:12
lol just erased my response 👍🏽

**omerfirmak** 19:12
my bad:)

**m0_ox** 19:12
all good

**m0_ox** 19:14
But yeah these boundaries were discussed back in the BAL breakouts as well. There are some advantages perhaps but at most of these points we discussed that the least complexity makes sense. I think this 7702 case is an interesting one. I can see both sides of the argument. I'd like to hear the push back before we enshrine something like this though.


### 2026-05-20

**omerfirmak** 09:12
Another similar edge case that could be optimized, about SELFDESTRUCT with 0 value this time. You can see it in `tests/tangerine_whistle/eip150_operation_gas_costs/test_eip150_selfdestruct.py::test_selfdestruct_to_precompile_state_access_boundary`

Since the value is 0, beneficiery account is not required to be accessed, but BAL includes it unconditionally.

**m0_ox** 14:47
Yes this is the kind of thing that was discussed in breakouts and we've agreed to keep it this way for simplicity. I believe this one was discussed explicitly.

**omerfirmak** 15:42
Uh, interesting. Thanks for letting me know.


## Thread: Looking at the BAL json rpc methods, we


### 2026-07-22

**taratorio** 06:42
ive updated Erigon, thanks for flagging

**matkt0** 06:55
link my question https://discord.com/channels/595666850260713488/1364000387195076608/1529030878330880060


### 2026-07-23

**matkt0** 11:43
it seems also there is an inconsistency regarding the unknown block case

name: eth_getBlockAccessList
  summary: Returns the block access list for a given block.
  description: >-
    Returns the EIP-7928 block access list of the given block, decoded into JSON.
    Every account entry contains all six fields, with empty change lists encoded
    as empty arrays, and entries follow the ordering of the canonical RLP
    encoding. The result is null if the block is unknown or the pending tag
    is requested. For blocks that predate the Amsterdam fork clients MUST return
    the -32001: Resource not found error, and for blocks whose access list has
    been pruned clients MUST return the 4444: Pruned history unavailable error.

vs

name: debug_getRawBlockAccessList
  summary: Returns the RLP-encoded EIP-7928 block access list for a given block.
  description: >-
    Returns the EIP-7928 block access list of the given block as raw RLP-encoded
    bytes. A block with no state accesses returns the empty RLP list 0xc0.
    For unknown blocks and for blocks that predate the Amsterdam fork clients
    MUST return the -32001: Resource not found error, and for blocks whose
    access list has been pruned clients MUST return the
    4444: Pruned history unavailable error.


### 2026-08-05

**nero_eth** 04:43
Each method follows the conventions of its namespace: the `eth_*` block getters return `null` for unknown blocks (the same `notFound` behavior the schema already defines), while the `debug_getRaw*` methods return only bytes and report unknown resources as errors (matching Geth's `getRawHeader` and Nethermind's existing `getRawBlockAccessList`). Making them consistent would mean breaking one family or the other. 
cc <@680337202521440470>


## Thread: Relaying this message from @felipe _


### 2026-05-21

**nero_eth** 14:16
7702 Delegation Address in the BAL (Async ACDE)

**mariusvanderwijden** 14:24
I am for moving the balance check _before_ the account load

**nero_eth** 14:28
To double-check, this supports the change we made to the specs + EIP right?

**nero_eth** 14:29
I interpret it as balance failures keeps DELEGATE out of the BAL (while call target stays in).

**mariusvanderwijden** 14:32
yes


### 2026-05-22

**nero_eth** 07:01
up until now it feels there's support for this latest change. It's merged alread and I'd say we then also go with it if there's no opposition with good arguments against.
cc <@429719902363058177> <@680337202521440470> <@281967554572976128> <@628018527470616606> <@902806914252021830>

**b.hartnett** 07:23
Yeah we agree with this change. Nimbus EL's EVM already worked this way so that the delegated address wouldn't appear in the BAL when prior checks fail. It makes sense to do the minimal state lookups and the BAL should only include the state read/touched.

**omerfirmak** 08:00
please keep in mind that the PR from <@774033563732541451> needs to be extended to cover top level calls as well (process_message_call). Which currently behaves differently than inner calls. There might be a gap in tests wrt top level calls as well.

**draganrakita** 09:04
It is discrepancy, we are adding eip7702 delegation to the access list, while the account is not loaded in BAL. This is especially hard in revm as access list is not separate structure in Journal but the State map that is used to store account is used as access list, that same structure is used to create BAL. It is most performant way to handle journal access.

**draganrakita** 09:13
Could we move access list inclusion to be after those check for caller balance and call depth? It would require some workaround for us but it is possible to do.

**mirgee** 09:21
It is a simple and reasonable rule to record state access only when access is necessary and Besu already works this way, so I think Besu is OK with the change.

**omerfirmak** 09:22
so the delegation cost is deducted from inner frame's gas?

**draganrakita** 09:25
Just adding it to access list is delayed after those checks

**omerfirmak** 09:30
That is fine too, but moving the cost as well makes more sense to me. But it might be a worse breaking change.

**draganrakita** 09:31
It is strange, that now child call needs to arbitrary pay for gas.

**draganrakita** 09:42
For revm, charging gas and then loading it again would be basically mean an additional hashmap, but that should be okay.

**nero_eth** 10:37
So, geth, besu, reth and nimbus are all supportive to move along with this change.

**nero_eth** 10:38
Nethermind and ethrex signaled to be in support too.

**draganrakita** 10:48
I would not like to move towards it, but only way to make it work (if majority wants is) is to move inclusion of it in access list after those checks.

**draganrakita** 10:58
<@792404665068158998> if others wants it, then we should include it. But for revm to be able to work (without major rework), we need to access list to be moved.

**nero_eth** 11:09
So, you're fine with the EIPs changes or would you move any charge/access differently?

**draganrakita** 11:10
For us to support it, we need to move inclusion to access list after those checks.

**nero_eth** 11:19
But that's what the new changes propose no?

**nero_eth** 11:19
The delegate address is only added after all checks pass

**draganrakita** 11:21
Maybe I missed it then. I think I assumed adding it to access list is different notion from adding it to BAL. If they are same then than is great!

**draganrakita** 11:22
So we still want to charge gas for warm/cold load before those checks, but do the cold load, adding to access list and BAL after those checks.

**omerfirmak** 11:26
I believe your initial understanding was correct. In spec, warming up of the delegate addr still happens before the check.

**draganrakita** 12:54
<@792404665068158998> wdyt about moving warming after check? <@126385519469789184> you said you are okay with it

**nero_eth** 13:43
Would this be a separate change, as this behavior is defined in 7702?

**nero_eth** 13:48
Thinking about it, it's just not specified bc not relevant until BAL.

**nero_eth** 13:57
Is it that what you'd want?
https://github.com/ethereum/EIPs/commit/3b7a8f15fc8ac4448c0e6749b017df63824395d7

**draganrakita** 14:07
Yeah, this would work.

**omerfirmak** 14:10
it might be good to add that the caller is still charged for cold/warm access

**nero_eth** 14:34
This would be the execution-specs change:
https://github.com/ethereum/execution-specs/pull/2900

Would then need everyone to review carefully.
<@796570016966770688> <@830368514225340436> <@762919002196410400>

**m0_ox** 14:37
Yeah this looks good I think (I will check if there's anything else here) but we need to know when to introduce this change. Did we say this wouldn't be until the next devnet?

**draganrakita** 14:41
Imo `glam-devnet-5` is good place, making `bal-devnet-7` stable with EIP-8037 is big lift.

**gurukamath** 15:03
Left a quick note on this PR. Charging the gas and adding the address to the warm list should ideally happen in sync. Moving only the warming to a latter point like this could result in situations where we have charged the gas for warming but failed to warm the address.

**m0_ox** 15:11
Yeah this is a good point. This is a divergence from warming behavior.

**m0_ox** 15:24
The gas cost needs to be done before the balance check so as long as the warming was paid for, we need to warm it. This is different than the BAL where it shows _when it was accessed_, more like a witness.

**nero_eth** 18:49
yeah agree, what do you thin about this:
https://github.com/ethereum/EIPs/compare/master...nerolation:EIPs:toni/state-access

**m0_ox** 19:18
I think that works. In which case, your open PR would be closed right?

**m0_ox** 19:18
<@429719902363058177> is this a problem for reth if the warming is done when the gas is checked / charged?


### 2026-05-23

**draganrakita** 13:06
<@796570016966770688> this will be hard for us to support and why I asked for warming to be moved later (after checks). We have optimized version of journal, where state is inside one hashmap and it is use for both warming, BAL and data carrier.

Can we move warming of eip7702 and its pricing after depth and balance check?


### 2026-05-24

**draganrakita** 13:52
Alternatively we could check depth and caller balance before even loading the CALL target (and eip7702 delegate) and before consuming gas?

This will be most performant solution, and even better as we can optimize child account from BAL.

Pseudo code:

charge(100gas) // static gas for CALL
check depth; // if false push 0 to stack, continue exec.
check caller balance; // if false push 0 to stack, continue exec.
load target account; // if cold, charge cold gas and add it to BAL 
if delegated account // charge warm gas
   load delegate account; // if cold, charge cold gas, warm it and add it to BAL.

Previous fork path still needs support, but this is more optimal path for BAL. Additionally removes wasting of gas if depth or balance checks are false.


### 2026-05-25

**omerfirmak** 11:24
I’m curious, whats the performance hit you are seeing?

**nero_eth** 11:37
also flagging for <@689161464829050960> <@830368514225340436>

**draganrakita** 11:39
We have optimizes state in revm, one hashmap access to get warming and insertion and BAL so we dont need to have multiple accesses for state, then for is warm and them insert to BAL.

**omerfirmak** 12:27
I meant % wise

**draganrakita** 12:46
Dont have numbers

**draganrakita** 12:47
btw solution I am proposing is best option if we want to optimize BAL, dont touch accounts if we know the call is going to fail.

**omerfirmak** 13:20
yeah, sounds good to me

**nero_eth** 14:06
Yes while I agree with you, I'd still say, for now, until we don't have rough consensus over this topic apart from moving along with it, let's do so and keep the reording topic open. My feeling is that this shouldn't be changed with BALs anyway and is more a change to EIP-2929 or call semantics, but be its own EIP, e.g. Deferred Account Loading in CALL Family Opcodes.

**draganrakita** 16:10
I would like to hear what other clients think, it should be small change to code that we already touches bcs of BAL.

**m0_ox** 16:25
Yeah imo I think it comes down to consensus across clients if we can get this optimization with low complexity. We should bring this conversation outside this thread.

**omerfirmak** 17:15
> shouldn't be changed with BALs

I believe the situation here is no different than "two phased gas validation"  that BAL defines. IMO, this change could be bundled with BALs too.

**nero_eth** 17:59
I prepared this PR to-be-discussed on ACD this week, potentially again in 2 weeks on acde for a final decission, but I would prefer to get to a decision rather soon.


Pls let me know, <@126385519469789184> and <@429719902363058177>, if that's what you guys prefer:
https://github.com/ethereum/EIPs/compare/master...nerolation:EIPs:toni/state-access

**nero_eth** 18:03
I'd then put it on the agenda and we can discuss if we want to do this and if it would be a too-big deal to just to with BALs. I can def see the argument that we're touching those code paths anyway. Also, it's something that we can test quite isolated as there're already quite similar tests.


### 2026-05-26

**draganrakita** 07:22
It is slightly different that we talked about. Order is something like:

* Gas costs (memory expansion, base opcode cost, warm value cost, value transfer cost): Without cold check cost.
* call stack depth limit not exceeded and sender balance sufficiency: failure on any skips later steps and only previous gas is consumed.
* Gas cost ( cold cost, account creation cost, warm/cold cost for eip7702 delegation). Warming and BAL insertion.

**draganrakita** 07:38
This is most optimal flow of checks that removes both target and delegation from BAL (if there is no balance), and dont introduce edge cases on warm/cold access.

**nero_eth** 07:41
I updated it (see above link). Pls let me know if I captured it correctly now


### 2026-05-28

**mirgee** 10:31
If we go with this, we should also update `access_cost` definition in the pre-state validation table to not include the cold access surcharge

**mirgee** 10:32
I like that this flow avoids unnecessary accesses and wasted work and pairs BAL insertion with warming, but it affects not only BAL inclusion but also gas accounting. Besu can implement either direction, however it's not a small change and I’m not fully convinced the benefit is worth expanding the consensus change surface. I don't have a hard objection either way and my understanding is that Besu (cc <@680337202521440470> ) would slightly prefer avoiding gas accounting changes.

**draganrakita** 13:20
My guide on this is if i would design the order today, what would it be

**matkt0** 14:36
Personally, I'd prefer to avoid a change to the gas part. At least for this fork. We already has a lot of changes in that area. And adding yet another big change that isn't directly link to BAL seems too much imo


### 2026-05-29

**nero_eth** 05:55
Let's discuss this on next week's ACDT.
Right now, the default is not changing it and I'd propose, for the sake of not touching the code anymore as we're getting closer to the fork, we put it up for hegota and ship it by then.
The alternative is we just do it.


### 2026-06-01

**nero_eth** 07:29
I have now updated the specs PR:
https://github.com/ethereum/execution-specs/pull/2900

And the EIP:
https://github.com/ethereum/EIPs/compare/master...nerolation:EIPs:toni/state-access

Will bring it up on today's ACDT, and would be great to arrive at a final decision.

**nero_eth** 07:30
pls double check <@429719902363058177>

**draganrakita** 09:51
Just read it, it looks good. Thank you <@792404665068158998>

**raxhvl** 13:51
> I think I assumed adding it to access list is different notion from adding it to BAL. If they are same then than is great!

BAL is a much truer representation of state access and should not be coupled with the warm set.

The warm set is much more liberal and includes: untouched precompiles, coinbase (even for a zero tip), and untouched 2929 addresses.
BAL includes them only if touched by a transaction, and warm set include address that are *likely* to be accessed in a transaction, even if they ultimately are not.

The reverse holds too. System contracts touched during pre/post-execution show up in BAL. Since the warm set is scoped to transaction execution, they are naturally excluded.

I don't think we should worry too much about syncing the warm set and BAL, as they already diverge quite a bit.

**nero_eth** 14:02
Do they actually diverge in both directions?
E.g. with the change that dragan proposes, the BAL would become a strict subset of the wam/cold access (not including things that are warm for free such as precompiles)

**draganrakita** 14:07
I would propose clients to implement this solution as it is faster and performance matters.

**omerfirmak** 14:19
> I don't think we should worry too much about syncing the warm set and BAL

I don't think that is what is being proposed here. Only the `CALL*` opcodes' interactions with BAL and warm set is getting further specified. No?

**raxhvl** 14:25
EIP-2930  optional access list is one case i can think of , (not free but charged per item AND transaction scoped). If the warmed address is NOT accessed by tx then BAL is not a strict subset of warm set

**nero_eth** 14:30
right but 2930 itself is treated as an edge case wrt BALs

**nero_eth** 14:31
Apart from that, there shouldn't be any such case

**raxhvl** 14:36
I'll double check to see if i can find anything else. Im for the performance gain by making BAL a subset. It quite logical.

**raxhvl** 14:37
<@429719902363058177> Curious how are you handling this eip-2930 diversion in your code

**draganrakita** 14:48
Access list is accessed only if account is cold and needs to be warmed. If it is already warmed it is part of main state map. I needed to add separate HashMap so it is not included in BAL, previously all access list were loaded directly to main state map.

**nero_eth** 15:15
<@&1460290804898861117> pls chime in on this one (see replied to msg). Best, we get to agreement soon, otherwise, we go with not merging it and keeping things as-is.

**raxhvl** 18:51
I have combed through the EELS implementation, I found these differences.
[attachment: image.png]

**raxhvl** 18:54
(This is except the 7702 delegate we are discussing, which is currently number 4 on the left)

**draganrakita** 19:17
I don't understand the system addresses part, this looks like impl specific as no gas is stored in system calls right?

**raxhvl** 19:48
So this was meant to show the difference between access list and BAL at block level. Both are set of addresses.

On the left is set of all addresses from the access list for all txs in the block. (Union of individual tx access list)

On the right is set of all addresses  from BAL for the same block.

Not saying anything about implementation, just that BAL records system address while access list does not (naturally because access list are bounded to user txs).


Access list on the other hand has some surplus pre-warmed entries which were not actually read from disk, and thus does not end up in BAL.

Does that makes sense?

**draganrakita** 20:18
Imo, bal is subset of access list, hence my comment about system addresses, it looks that you saying that it is implementation specific, and not bounded by protocol.


### 2026-06-03

**gurukamath** 08:19
In this implementation, a call that does not have enough balance to send value, ends up paying only the warm cost to access the target account, even if it is cold. In that case, the target account ends up in BAL but is never added to the access list. This in itself violates the "BAL is a strict subset of access list" assumption.

**gurukamath** 08:25
The previous proposal seems more consistent imo where
1. An address is added to the access list when the user has paid enough gas to add it to the list
2. An address is added to the BAL when the user has actually accessed the account


### 2026-06-04

**draganrakita** 12:17
<@830368514225340436> i would propose for client to do an optimization and make them faster, previous proposal breaks this and original and newest proposal make this possible.

**ben_a_adams** 12:45
Is the optimization only for out-of-gas scenarios?

**draganrakita** 12:47
It is optimization bcs access list and state are one map, so when you want to fetch values you can directly fetch the warming. And we use this same map for building BAL (as we have all accesses) so it has nice performance


### 2026-06-06

**raxhvl** 07:55
Does your access list map contain all *warm* addresses or only addresses that has been accessed from disk?


### 2026-06-08

**matkt0** 13:56
On Besu side we are working on this part , but we will need one more week before being 100% confident with that


### 2026-06-11

**draganrakita** 11:39
Is there any decision made regarding this?

**raxhvl** 20:37
We'll decide on next ACDT


### 2026-06-12

**matkt0** 10:58
for the moment I didn't found a clean and easy way to change that in Besu. It either requires a lot of changes in order to avoid too much duplication or condition everywhere and it leads to a loss of readability.

**omerfirmak** 15:44
I'm confused. I thought the change in https://github.com/ethereum/execution-specs/pull/2473 was agreed upon. But it was apparently reverted in BAL 7.3.0?


### 2026-06-15

**draganrakita** 12:39
Hm, this was not agreed or discussed with clients

**omerfirmak** 12:50
wasn't this exactly what people approved at the very beginning of this thread?

**omerfirmak** 12:50
https://discordapp.com/channels/595666850260713488/1506543443172921464/1507026179008237649

**omerfirmak** 12:51
https://discordapp.com/channels/595666850260713488/1506543443172921464/1507282755162079292

**draganrakita** 14:04
It was never included, PR merge was done prematurely

**omerfirmak** 14:10
maybe, but people approved it after it was brought to their attention. https://discordapp.com/channels/595666850260713488/1506543443172921464/1507277169447927818

**nero_eth** 14:40
It was merged yeah. What's the problem, was it reverted?

**nero_eth** 14:41
Regarding the change <@429719902363058177>, we didn't really reach consensus

**draganrakita** 14:41
I am confused, what consensus was not reached?

**draganrakita** 14:42
And what is latest state

**nero_eth** 14:43
for this one

**nero_eth** 14:43
the default would be we keep everything as it's implemented/spec'ed today

**draganrakita** 14:44
> the default would be we keep everything as it's implemented/spec'ed today
Is this the split between warming and BAL inclusion?

**draganrakita** 14:45
I thought it will be discussed today?

**omerfirmak** 14:45
yes

**omerfirmak** 14:46
https://github.com/ethereum/execution-specs/issues/2912

**omerfirmak** 14:46
> Revert this change: refactor(specs): delay get_code calls in CALL-like opcodes after gas charging and stack-depth checks #2473

**draganrakita** 14:48
Imo <@792404665068158998> <@126385519469789184> i did miss one call, but imo we should at least discuss it, options are: original, split between warming and bal, and my proposal. Those are three options.

**nero_eth** 14:48
yeah I just had a deja vu thinking we have discussed it already, no?

**omerfirmak** 14:48
Yeap, it was discussed on an ACDT and then this thread was created.

**omerfirmak** 14:49
to finalize it async

**nero_eth** 14:49
the thread existed before

**nero_eth** 14:49
I remember saying something like "pls chime in" in ACD

**nero_eth** 14:49
..posting this thread when it already existed

**omerfirmak** 14:49
> original, split between warming and bal, and my proposal
your proposal is the best one, but original is just wrong imo.

**nero_eth** 14:50
do we have a eels/eip pr for that?

**omerfirmak** 14:53
https://discordapp.com/channels/595666850260713488/1506543443172921464/1510908205558005903

**nero_eth** 14:54
hmm but is this one still the version you guys wanted or a later one?

**draganrakita** 14:55
I would like origin or my proposal. split proposal is strange for me (it splits warming and bal insertion).

**omerfirmak** 14:56
I wouldn't mind either the split (changes in <@774033563732541451> 's reverted PR) or <@429719902363058177> 's proposal.

**omerfirmak** 14:57
"split" had the support of majority but not many people expressed their opinion on <@429719902363058177> 's proposal.

**nero_eth** 14:59
So, should we bring those two prs up on ACDE this week:

I have now updated the specs PR:
https://github.com/ethereum/execution-specs/pull/2900

And the EIP:
https://github.com/ethereum/EIPs/compare/master...nerolation:EIPs:toni/state-access

**nero_eth** 15:05
Put it on the ACDE agenda:
https://github.com/ethereum/pm/issues/2115#issuecomment-4709317795

**nero_eth** 15:06
Also, please check the PR again as <@830368514225340436> also raised some issues with it:
https://github.com/ethereum/execution-specs/pull/2900

**nero_eth** 15:32
also looping in <@830368514225340436> to help us guide the decision

**nero_eth** 15:37
.. and <@796570016966770688>  🙂

**gurukamath** 15:47
Yeah. The decision has to be whether we go with the "split" or implement Dragan's suggestion.
The split is conceptually cleaner imo and was agreed upon by all clients except reth iirc.
However, the counter argument made was that Dragan's proposal allows clients optimise the implementation. So it would be good to have the clients look at it and agree if its feasible or not. (I don't think we've got a lot of feedback from other clients on it)

**draganrakita** 21:21
I guess if people want to optimize for BAL, than my proposal is best outcome. Optimizing for only eip7702 case is underwhelming and it is the firt time that we break warming and BAL bond.


### 2026-06-16

**gurukamath** 08:04
Why can't we just charge the warm/cold gas for accessing the target upfront? Instead of splitting it into warm upfront + a cold surcharge later.
We don't need to access the state to determine if the target is cold

**draganrakita** 08:08
> We don't need to access the state to determine if the target is cold 
This would be first time in evm this is done too, in revm is_warm is a flag inside accounts hashmap, it is more optimized if we can do it in same place (loading and warm check). We could move warm cost later when loading happens?

**draganrakita** 08:28
On one hand this is not a big deal, on other we are charging 100gas for tload/tstore that is basically a hashmap access. So i look at every hashmap access as 100gas.

**gurukamath** 08:29
Ah. Ok. The split access gas cost (warm upfront + cold surcharge later) makes sense in that case.

**gurukamath** 08:40
However, does this then mean, that all account accessing opcodes should follow this pattern? Also, would the delegation target access gas cost have to happen in two steps?

**spencer_tb** 11:19
FYI this change is in our `forks/amsterdam` branch, just kept it out of the `bal-devnet-7` spec. We are moving towards `glam-devnet-6` spec now so would be nice to finalize on all the BAL changes asap 😄

**jsign** 14:19
Spent a bit of time catching up with #2473 (my original PR) and #2900 (the new proposed variant by <@429719902363058177> / <@792404665068158998>  ).

A bit of context first: the original reason why I did #2473 was to delay as much as possible the `get_code(...)` of the bytecode that was going to be executed by a CALL-like opcode, such that if this never happened (e.g. due to OOG or stack depth overflow), we didn’t do that `get_code(...)`. This `get_code(...)` isn’t much relevant for BALs since pre-state bytecode isn’t part of BALs, but it was relevant for me since I was focusing on the execution witness for zkVMs where *it does* get included (basically, execution witness is BALs plus bytecode and extra nits). So, I wanted to avoid “bytecode waste” in the execution witness in these OOG/stack-overflow situations.
(All this mosty to 7702-delegated ones, since non-delegated still do `get_code(...)` to know if they are delegated for propoer gas charging)

From what I see in #2900, the problem I wanted to solve is still solved, so I’m happy reg my original motivation. So, from that angle, I’m fine with both.

**jsign** 14:19
Forgetting about zkVMs and execution witnesses and just thinking which change makes more sense “in general”: I see #2473 as a narrower change and #2900 as a more general and cover other nice savings by moving earlier things that can fail. e.g. if we’ll get a stack depth overflow, it doesnt’ make senes to add a lot of stuff that #2473 still was okay adding.

I’m not part of an EL client team so I’m just thinking theoretically, but feels like although #2900 seems a bit bigger change, feels more elegant in putting the order of things in check and being more optimal for BALs. I would guess if #2900 happens, might worth double checking some border-case tests to see these new “savings” properly materialize (or I should say do not materialize) into the BAL (but I guess that’s obvious post-spec change work).
I also don't know how much of an impact this implies to existing EL codebases and if this is a big deal or not either -- so I guess that also should be accounted for the final decision.

Sorry for being verbose -- I'm repeating things that I think most people already know here, just doing it to double-check if I might be misunderstanding something.


## Thread: __Let me quickly summarize the BAL


### 2026-03-16

**mirgee** 15:52
> Should we reuse the Message IDs from snap v1 for snap v2, or should we keep counting?

I think the question is slightly broader than this specific snap/2 change: should message codes in devp2p protocols be increment-only across versions, or should codes freed by removed messages be reused? The Besu implementation currently assumes the former.

**nero_eth** 15:54
Cc <@194432762315407360> <@402853454126776320>


### 2026-03-17

**garyrong** 01:34
From my pov, both approaches are practical. 

In devp2p, the base protocol reserves baseProtocolLength (16) message IDs for the p2p transport layer, and the remaining IDs are available for upper-level protocols. Since message codes are represented as uint64, the ID space is theoretically more than sufficient.

With an increment-only approach, the implementation might be simpler (though I’m not entirely sure, since it's generally fine for two protocol versions to define messages with the same numeric ID). On the other hand, reusing IDs can look cleaner at the protocol specification level, since it avoids gaps in the message numbering.

I would prefer the reusing one.

**nero_eth** 07:14
Someone from Nethermind and Reth with a take on this?
cc <@348512261955911691> <@429719902363058177>

**mirgee** 07:28
> On the other hand, reusing IDs can look cleaner at the protocol specification level, since it avoids gaps in the message numbering.

Avoiding gaps makes a single version’s table look slightly tidier, but it makes the protocol harder to reason about across versions, because message IDs stop being stable identifiers and become version-relative.

If someone sees `0x08` in code, traces or metrics, increment-only numbering makes it easier to reason about what message type that refers to. With reuse, `0x08` is not a stable reference; you first need to know the negotiated protocol version.

Reusing freed IDs may remove gaps, but it can also make semantically related messages end up with arbitrary IDs, whereas increment-only approach preserves some historical or semantic structure.

I think that aliasing message IDs across versions is more error prone, whereas gaps are operationally harmless and ID space is abundant, so that seems like a bad trade.

**matkt0** 07:35
A message code 0x08 always means the same thing, regardless of context. This makes debugging straightforward: logs, traces, and metrics become immediately readable without needing version context. It eliminates the risk of misinterpretation when reading code or analyzing network data.

And also removing gaps in numbering are purely cosmetic. they have no functional impact. But reusing IDs creates invisible technical debt: every retired message becomes a potential pitfall for future developers. Code is easier to read when the ID history is transparent and linear.

**nero_eth** 07:40
Yeah, so to summarize, besu has a clear stance for NOT reusing them.
Geth hasn't voiced a strong opintion but is more for reusing them.

Let's wait for the arguments from nethermind and reth (Erigon isn't using snap sync) and I'm then happy to update the EIP 🙂

**lukaszrozmej** 09:37
Let me ground the question - it is should GetBlockAccessLists be (0x06) and BlockAccessLists be (0x07)  or GetBlockAccessLists be (0x08) and BlockAccessLists (0x09) ?

**nero_eth** 09:37
Yes!

**lukaszrozmej** 09:38
As for the 2nd question, we should recommend snap/2 being implemented and mark snap/1 obsolete - so it can be removed in the future. But I wouldn't rip out snap/1 for a long time (chains without BAL's still need it), as well as I wouldn't require snap/2 implementation to be dependency for the fork.

**lukaszrozmej** 09:39
what a complicated way to ask a simple question then 😄

**lukaszrozmej** 09:40
ok we are in favour of NOT reusing message id's. I don't think we were reusing them in eth/xx protocols at any point and it does have banned messages.

**nero_eth** 09:43
yeah I generalized it as this might also guide what we'd do with snap v3 or something potentially coming in the future

**nero_eth** 09:44
great, thanks! I will then prepare a PR and we can still keep the discussion ongoing in case someone has a big problem with that

**lukaszrozmej** 09:44
yeah no problem, but do both generalize and ground otherwise it is sometimes hard to wrap your head what are we talking about 😄

**nero_eth** 09:44
agree! 🙂

**nero_eth** 09:46
And great to have your input on the 2nd question (should all clients ship snap v2 together (e.g. use glamsterdam as a date, without strictly binding it to the fork?)!

**lukaszrozmej** 09:47
no everyone can ship when they are comfortable with it

**lukaszrozmej** 09:47
we have enough deadlines already

**lukaszrozmej** 09:47
and are overextended

**nero_eth** 09:47
Wouldn't you see it as a risk of not every client being able to support it at the same time, potentially degrading its effectiveness?

**lukaszrozmej** 09:47
it is `nice to have` for the fork

**lukaszrozmej** 09:48
no, why? If we can sync now and we cap state growth, we should be able to sync after?

**nero_eth** 09:48
Thinking of, imagine one client rolls it out but no other, then no one can help those client nodes syncing

**lukaszrozmej** 09:49
hm...

**nero_eth** 09:49
true but if you want to do snap/2 sync, you'd need other nodes/clients to support it too?

**nero_eth** 09:50
you could just fall back to snap/1 which would just work fine in that case but it might be cleaner to "move over" to snap/2 together

**lukaszrozmej** 09:50
ok maybe different approach:
- You need to serve BAL's for the fork
- You can still heal old way? (that would require not removing those TrieNode messages from snap/2, leave them for backwards compability for now?)

**lukaszrozmej** 09:51
kind of best of both worlds for transition

**lukaszrozmej** 09:51
also failsafe if healing with BALs implementation buggy?

**lukaszrozmej** 09:52
or just force snap/2

**lukaszrozmej** 09:52
does anyone have already working healing implementation?

**nero_eth** 10:06
I know that geth has been starting to work on it ( <@402853454126776320> , <@1057495364564946944> ) and besu is also on it ( <@465903001156976682> , <@680337202521440470> ). 
Haven't heard from Reth apart that they're bullish on snap/2 too 🙂

I'd personally find it cleaner to not commingle snap/1 and snap/2, have a clean separation, but I'll leave the decision to clients, ofc.

**lukaszrozmej** 10:28
IMO we can make decisions easier later and see when everybody is at that time

**lukaszrozmej** 10:29
I asked out main "tree" guy to work on it so I expect we will have some implementation relatively soon (maybe end of month)

**matkt0** 10:54
I believe we can keep snap/1 with TrieNodes and snap/2 without them. In my opinion, clients can continue using snap/1 for synchronization.

**nero_eth** 11:02
yeah we can always just fall-back to snap/1 in case no peer supports snap/2 but it's more about the most efficient way to move over.
Snap/2 will be significantly faster during the healing phase (to-be-measured) but instead of iteratively discovering what changes, you would just apply the BAL to your state and you're done.
While things will keep working fine without, it could make sense to have at least a few clients roll it out at the same time being able to support each other during sync.

**matkt0** 11:19
we don't really need to have all the client implement the sync part, if they can share BAL using the snap/2 protocol it's enough

**lukaszrozmej** 11:19
yeah but by default you negotiate highest protocol, so if you connect on snap/2 you won't connect on snap/1?

**matkt0** 11:22
I don't know , I need to check

**nero_eth** 11:54
I agree with <@628018527470616606> that we don't need to rush things here. Clients can take their time for implementation and in a month or so, we can discuss that further, based on how far with the implementation clients are. If there are enough clients ready (or will be ready until the fork) we can still decide to ship it alongside glamsterdam - if not, nothing breaks.

**garyrong** 12:46
Yes it's true. 

If the sync part is implemented, then snap/2 will be used as the default sync method, all snap/1 peers are useless and will still be served by the local node;

If the sync part is not implemented, all snap/2 peers are useless and they are served by the local node;

**garyrong** 12:52
I think it would be preferable to roll out both the serving and syncing parts of snap/2 at the same time.

If snap/2 is deployed for serving only, it will be negotiated as the primary protocol version with all peers that support snap/2. In that case, it may become difficult to find snap/1 peers for syncing.

**garyrong** 12:55
I also don't think it's necessary to roll out snap/2 across different client teams. 

For example, if Geth is the only client supporting snap/2, it can still use snap/2 as the primary syncing method by syncing from other Geth nodes that support it.

When connecting to peers from other clients, snap/1 will be negotiated instead, and Geth will still retain its serving capabilities.

**nero_eth** 14:56
Awesome, thanks everyone for the feedback so far! This was helpful.
I'll then proceed with updating the EIP (assigning new Message IDs instead of reusing those of snap/1), and regarding the rollout we don't need to rush things: it be good if we have a simultanous rollout but not strictly necessary (esp. not for majority clients).
We can then revisite this in a month or so.


## Thread: ok I verified and it seems the last


### 2026-06-30

**jochembrouwer** 09:52
Hiya! We are targeting to move to the state-actor tool which will also help so you can run these benchs locally more easily (and are less dependent on us 🙂 ). I intend to start running these (updated) suites again. If you want you can bring it up later at the benchmark call today.

If you want more info on the details of these tests and how they differ let me know, happy to explain 🙂

**matkt0** 11:52
nice thanks if we can run them again it will be interesting 

we can run the tests locally but we still need the test suites updated and the snapshot

**skylenet** 12:17
Yes, that's where state-actor comes in play. It will be able to generate a snapshot on demand. 
And then we'll be able to also generate the payloads on top of the generated snapshot using the `fill-stateful`  from the execution-specs repo. 

This functionality will all be wrapped into a simple `build` command on the benchmarkoor side. There's gonna be a config file defining the snapshot and which payloads should be build. It's gonna be a single command that builds the state(snapshot) + builds the payloads. 

This will make it way easier to reproduce and run the full benchmark environment end-to-end ( Snapshot generation -> Benchmark payload generation -> Benchmark Execution ).

