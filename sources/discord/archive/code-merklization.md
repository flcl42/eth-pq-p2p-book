# #code-merklization

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-04-24

**grant42** 14:12
Hey <@!259648573401071617>, you mention that some experiments have been done with regard to wasm merklization. Has anything been written about this?

**grant42** 14:12
https://medium.com/ewasm/evm-bytecode-merklization-2a8366ab0c90


### 2020-04-27

**s1na** 09:34
Hey <@!544924614703185930>, no i don't believe so. <@!425279588009246720> was thinking about this mainly


### 2020-05-04

**holiman** 13:05
while waiting for some better place to discuss subroutines.. I'm analyzing the mainnet code now a bit. <@!425279588009246720> , example of code which contains both JUMP/JUMPI and BEGINSUB: 
```
6080604052600436106100615763ffffffff7c010000000000000000000000000000000000000000000000000000000060003504166338af3eed811461006657806386d1a69f14610097578063b91d4001146100ae578063fc0c546a146100d5575b600080fd5b34801561007257600080fd5b5061007b6100ea565b60408051600160a060020a039092168252519081900360200190f35b3480156100a357600080fd5b506100ac6100f9565b005b3480156100ba57600080fd5b506100c36101d3565b60408051918252519081900360200190f35b3480156100e157600080fd5b5061007b6101d9565b600154600160a060020a031690565b60025460009042101561010b57600080fd5b60008054604080517f70a082310000000000000000000000000000000000000000000000000000000081523060048201529051600160a060020a03909216926370a08231926024808401936020939083900390910190829087803b15801561017257600080fd5b505af1158015610186573d6000803e3d6000fd5b505050506040513d602081101561019c57600080fd5b50519050600081116101ad57600080fd5b6001546000546101d091600160a060020a0391821691168363ffffffff6101e816565b50565b60025490565b600054600160a060020a031690565b82600160a060020a031663a9059cbb83836040518363ffffffff167c01000000000000000000000000000000000000000000000000000000000281526004018083600160a060020a0316600160a060020a0316815260200182815260200192505050602060405180830381600087803b15801561026457600080fd5b505af1158015610278573d6000803e3d6000fd5b505050506040513d602081101561028e57600080fd5b5051151561029b57600080fd5b5050505600a165627a7a72305820fcb224e7d7358adb2c278cc3750c559920b3c5f2ac8eaebe55ab9e79486ecdd60029
```
(edited with better example)

**holiman** 13:05
Do you know what that code is all about?

**holiman** 13:10
Is that the solidity signature at the end?

**axic3354** 13:11
It is.

**axic3354** 13:11
We have run a similar check with <@!259648573401071617> and agreed we need to extend the code analysis tool to avoid these cases 🙂

**axic3354** 13:11
The Solidity metadata is at the end, but is demarcated with a STOP opcode.

**axic3354** 13:12
<@!291925846556540928> could you create an #evm channel for us (under eth1x)?

**Deleted User** 13:15
or you can just rename this one

**axic3354** 13:17
I think merklization is a different context we wanted to discuss under "evm". We wish to discuss any proposed EIP, etc.

**Deleted User** 13:18
I just thought that when we have something to discuss in merkelisation, we create a new channel for it 🙂

**axic3354** 13:18
And not particularly linked to eth1x, just to eth1 in general.

**axic3354** 13:21
`00a165627a7a72305820fcb224e7d7358adb2c278cc3750c559920b3c5f2ac8eaebe55ab9e79486ecdd60029`

Is the end of your snippet. The first `00` is the stop. The rest is CBOR encoded mapping. The very last 2 bytes are big-endian encoded length of the CBOR, excluding this length field.

**holiman** 13:34
I'm doing a variant which seems more promising now.. Where I only check if a `JUMPDEST` is located _after_ a `BEGINSUB`.

**holiman** 13:34
Found `154` occurrences so far -- the one I looked at looks like pure 'data'

**holiman** 13:34
not evm code

**axic3354** 14:04
You are only looking at deployed code and not constructor code, right?

**djrtwo** 14:04
<#706868829900505180> created!

**holiman** 14:06
Only deployed code, at block `9666637`

**holiman** 14:07
Ok, let's scoot over to the `evm` channel I guess ?


### 2020-05-05

**_drinkcoffee** 03:58
<@!425279588009246720> , I have been looking at the EVM opcode / asm output of compiled Solidity. I think more efficient Code Merklization will be possible for newly deployed contracts if the assembler layout was changed. The assembler seems to do:

happy path code
Do conditional check and jump to happy1 if a check passes
Process failure case / revert

happy1: 
more happy path code.

If this was changed to:
happy path code
Do conditional check and jump to sad1 if a check fails
more happy path code

sad1: 
error handling revert

**_drinkcoffee** 03:58
That is, aim to include the entire happy path in one contiguous piece, rather than intermixing failure code with happy path code.

**_drinkcoffee** 04:50
Assuming witness size affects pricing of transactions, then could it be desirable to have a Solidity option to generate code that minimises run-time costing (witness size), over size of the contract (deployment size / cost)?

**axic3354** 08:50
Thanks for looking into this! I think when witness size will be a factor of gas usage, this will become relevant to the optimiser. One complication is that the new IR generator may generate completely different code to the above and I expect that to be the norm by the the stateless ethereum launches.

The code generated via the IR is less strictly structured (at least in the terms of above) so not sure it will be easy to optimise it for witness layout.

**axic3354** 08:51
That's why I am more interested to get some of these restrictions into the subroutines proposal (https://ethereum-magicians.org/t/eip-2315-simple-subroutines-for-the-evm-analysis/4229) as that would simplify the work for the optimiser and merklization a potentially great deal.

**axic3354** 09:38
Another "problem" we're facing for merklization is data contracts (discussed on <#706868829900505180> briefly).

Maybe it is not a problem at all, because the high cost of the data witness will be a deterrent for users to use data contracts.

**s1na** 09:47
Hm, a code trie is in some sense like a static storage trie, cost for reading from either (assuming same depth) should be similar

**axic3354** 09:50
I mean it will be awkward to split up a data contract, perhaps only the fixed size split is workable. And this may be a reason to consider supporting multiple merklization strategies in the witness (I think I mentioned this somewhere before) and select the appropriate/shortest output.

**axic3354** 09:52
And since data contracts are not targets of execution, they will only be referenced via `extcodecopy`s and for those cases maybe we need a completely different option.


### 2020-05-06

**_drinkcoffee** 02:39
An area for investigation (<@!461762841641484302> ) is to determine whether whole data contracts are read in with the extcodecopy, or just parts of the contract. If the whole contract is read in, then I don't think it would make sense to split it up.

**_drinkcoffee** 02:39
> new IR generator 
<@!425279588009246720>   is there a link to information about the new IR generator?

**axic3354** 07:11
Not really, but can use `solc --ir <file>` and `solc --ir-optimized <file>` to get the yul output. That then needs to be manually assembled via `solc --strict-assembly <file>`. This is intentionally cumbersome so users wont use this experimental feature in production :)

**gm1251** 17:58
Hi everybody, I'm a graduate student interested in researching code merklization. I have read this medium post https://medium.com/ewasm/evm-bytecode-merklization-2a8366ab0c90 and am somewhat familiar with the EVM. I am particularly interested in researching program/bytecode analysis techniques to guide merklization towards optimal encodings. I would love to talk to/meet with people to understand the current state of this research and figure out how to make a useful contribution. Thanks in advance!

**pipermerriam** 18:00
<@!707221546330095667> connect with <@!187490121698770945> to ensure you get an invite to the next call where we'll discuss this among other topics.

**pipermerriam** 18:01
The primary experiment in this area that I know of is the one that Sina did in that blog post.  If you're feeling ambitious, then replicating Sina's experimeent on a larger data set and using a mercklization scheme with a fixed chunk size would be very useful data.

**pipermerriam** 18:02
Also, welcome!

**s1na** 18:05
Hey <@!227960531053576202> , I also had a "where to go from here" section where I highlighted some further experiments (which I haven't gotten to yet). If by optimal encoding you're referring to the proof format, you should also check out https://github.com/ethereum/stateless-ethereum-specs/blob/master/witness.md

**s1na** 18:07
Brian collected some data too: https://ethresear.ch/t/some-quick-numbers-on-code-merkelization/7260/3

**pipermerriam** 18:08
Ah yes, I forgot about brian's data, thnx sina

**gm1251** 18:18
Thanks for these links, I will look into them! Based on the "where to go" section from your post <@!259648573401071617>, I guess my interests lie in leveraging bytecode/ast analysis for better chunking strategies. You mentioned a few people had ideas along those lines. I wonder if it's possible to do better than a simple fixed chunking strategy

**axic3354** 18:19
There is also an upcoming feature of EVM (subroutines) to which this post proposes merklization-aiding changes: https://ethereum-magicians.org/t/eip-2315-simple-subroutines-for-the-evm-analysis/4229/26

**s1na** 18:24
For AST analysis you can talk to <@!273818081439121408> and <@!425279588009246720>

**madeof_tin7509** 23:15
<@364458974906548225> <@227960531053576202> DM’ed about adding to the call list 👍

**_drinkcoffee** 23:33
<@!227960531053576202> , I am experimenting with another code merklization technique. I will have a write-up in a few days - probably next week. My thought is that perhaps there could be space savings if a happy path for a function call could map to one digest. It would mean overlap of the digest, and extra pieces of code would need to be delivered for negative cases.    If this doesn't make sense, please just wait for the write up next week.

**madeof_tin7509** 23:56
If it feels like the group is ready for a code-merklization call for this working group. Not saying it is, just reminding of the possibility.

**madeof_tin7509** 23:57
Once a group gets enough traction at some point adding a call may help.


### 2020-05-07

**_drinkcoffee** 07:04
<@!187490121698770945> completely agree. I think aiming for a call in the week of May 18th would be good. What time zones are we trying to have on the call?

**_drinkcoffee** 07:05
I am in Brisbane, Australia (GMT +10).

**madeof_tin7509** 12:25
Depends on who is leading/attending the call.


### 2020-05-11

**pauld.9606** 17:46
<@!227960531053576202> A late response. This channel is called "code-merklization", but one should also be aware of bytecode compression https://github.com/ethereum/EIPs/issues/91 . There are experiments which get a 3x-4x compression ratio.

**_drinkcoffee** 22:43
<@!682078300234973185>  thank you for pointing that out. Very interesting. I will add the compression as an additional step to try in the research I am doing on Happy Path Code Merklization.

**pipermerriam** 23:55
Gentle reminder that compression is only effective in non adversarial situations. And thus we hand to assume things are uncompressable for security considerations


### 2020-05-12

**_drinkcoffee** 03:49
<@!364458974906548225> , Perhaps when a contract is deployed (or for historical contracts when they are being converted) a trial compression could be done. If the contract doesn't compress well, then don't compress it. In the code blob, have a flag that indicates if the code has been compressed + with what algorithm.

**sky.cactus** 07:48
<@636680106630316033> The problem is that everything has to be designed around the assumption of lack of compression, this we can't have any in-protocol dependency on compression.  In other words, individual clients can implement compression locally to opportunistically improve performance, bet things like gas cost must assume uncompressed.

**axic3354** 08:04
Actually the protocol implicitly assumes compression by saying "zero bytes are cheaper than non-zero bytes because they can be compressed" (in bytecode).

**_drinkcoffee** 08:06
<@!301186049323958275>  For communicating the witness, surely the smaller size the better.

**sky.cactus** 08:24
I suspect there are specific situations where compression can fit into the protocol, just not generally.  One of the things to keep in mind is that many (most? all?) compression protocols can result in a final size that is *bigger* than the compressed size.

**sky.cactus** 08:25
I suppose you could require that the user supply the smaller of either compressed or uncompressed and slash them if they give you the bigger one?

**axic3354** 08:40
We are talking in terms of the witness specification, which already has multiple options for the bytecode (store complete bytecode or only store size+hash). It would be possible to extend that to allow yet another type, compressed bytecode. The spec "stipulates" that the encoding which produces the smallest output in terms of bytes must be produced.

**sky.cactus** 08:42
The other thing to be careful of is malicious data that is smaller when compressed, but is designed to be extremely expensive to compress/decompress.

**axic3354** 08:54
That's a good point.


### 2020-05-18

**s1na** 16:05
Seems like there won't be much of an overhead for using the fixed sized variant versus basic blocks. Here I'm using a chunk size of 128 and encode the first non-data byte as a uint8 at the beginning of each chunk
[attachment: Fixed-sized_chunker_vs_basic_block_chunker_for_50_blocks.png]

**Deleted User** 16:07
what is basic block here?

**pipermerriam** 16:09
How hard to run on a larger data set?

**s1na** 16:09
im referring to the first chunking strategy i used (split by jumpdests and jumps, etc.)

**s1na** 16:10
The block processing speed is not very high in the current prototype (in JS). It'll have to be re-written in Go or sth

**pipermerriam** 16:11
Also, has anyone thought about whether we need to charge more for deployments to account for the cost of merklization?

**pipermerriam** 16:12
Deployment  > contract creation

**s1na** 16:19
I hadn't thought about it, but might be necessary. Specially to cover the cost of inserting the code trie in the db


### 2020-05-19

**_drinkcoffee** 02:42
agree with <@!259648573401071617>   it will cost more.

**_drinkcoffee** 02:45
<@!259648573401071617> , when you do your calculations, do you assume that the offset of the 128 byte chunk isn't needed, because it can be determined by virtue of where is sits in the trie? Do you include the cost / size of the extra message digests, given a tree structure?

**_drinkcoffee** 02:46
My static code analysis, splitting code based on function id is coming together. I will release the code once I shake a few more bugs out of it.

**_drinkcoffee** 02:47
<@!259648573401071617> , I am correct in assuming that to use the jumpdest of fixed size splitting, the evm will need to keep a track of what code is used?

**s1na** 10:18
> offset of the 128 byte chunk isn't needed, because it can be determined by virtue of where is sits in the trie?
yeah exactly, trie key would be the offset of the first byte in the chunk

**s1na** 10:20
> jumpdest of fixed size splitting, the evm will need to keep a track of what code is used?
do you mean how can evm tell if a jumpdest in a fixed sized chunk is valid and not pushdata?

**s1na** 10:24
> splitting code based on function id is coming together.
so you're aiming to have each solidity function as one chunk? that might get easier with the subroutines eip. <@!425279588009246720> is thinking about that too

**_drinkcoffee** 23:53
> do you mean how can evm tell if a jumpdest in a fixed sized chunk is valid and not pushdata?
<@!259648573401071617> I did a typo which made my question confusing. 
For the "split by jumpdest approach", or the "split code into fixed size chunks approach", am I correct in saying that the EVM will need to keep a track of what code is used?

**_drinkcoffee** 23:54
> so you're aiming to have each solidity function as one chunk? that might get easier with the subroutines eip. <@!425279588009246720> is thinking about that too
<@!259648573401071617> Correct 
Having subroutines will help with next code, but won't help with contracts that have already been deployed.


### 2020-05-20

**s1na** 11:41
> For the "split by jumpdest approach", or the "split code into fixed size chunks approach", am I correct in saying that the EVM will need to keep a track of what code is used?
<@!636680106630316033> Yeah the miner has to track which chunks are touched during the tx execution and generate a proof at the end. Is it any different in your approach?

**_drinkcoffee** 21:23
> <@!636680106630316033> Yeah the miner has to track which chunks are touched during the tx execution and generate a proof at the end. Is it any different in your approach?
<@!259648573401071617> yes. With my approach, the miner will look at the transaction payload, and extract the 32 bit function id. For each function in the contract, there will be a leaf which will contain the information needed for the function: the start offset program counter and length of each code chunk that the transaction will be able to reach. Additionally, the leaf will contain a message digest of the parts of the code that can be reached by the function. The information sent to the stateless node would be the leaf, plus the parts of the code that could be reached by the function call. My hope is that this should result in less opcodes and less proofs being needed to communicated than a fixed length approach. Tests will prove / disprove this.


### 2020-05-22

**s1na** 10:55
<@!636680106630316033> Ah I see. The reason I wasn't too worried about the miner having to track the chunks is that they'll have to execute the tx anyway, and this tracking shouldn't add much overhead.
Also a question is what happens if the bytecode has dynamic jumps (i.e. jumpdest is determined at runtime)?

**s1na** 10:57
But this gives me an idea for another experiment. I can see what percentage of the bytecode sent to a stateless node is actually useful for the given tx and how much is sent just due to overhead of the chunking mechanism in the prototyped approach. That should give an idea how much gains we can expect with more optimizied-though-complicated schemes

**_drinkcoffee** 23:08
> <@!636680106630316033> Ah I see. The reason I wasn't too worried about the miner having to track the chunks is that they'll have to execute the tx anyway, and this tracking shouldn't add much overhead.
> Also a question is what happens if the bytecode has dynamic jumps (i.e. jumpdest is determined at runtime)?
<@259648573401071617>  Solidity doesn't use dynamic jumps. We should be able to detect code that does dynamic jumps - I will add this to the static code analysis tool - so we will know if any existing code uses dynamic jumps.

**_drinkcoffee** 23:10
> But this gives me an idea for another experiment. I can see what percentage of the bytecode sent to a stateless node is actually useful for the given tx and how much is sent just due to overhead of the chunking mechanism in the prototyped approach. That should give an idea how much gains we can expect with more optimizied-though-complicated schemes
<@259648573401071617>  that sounds like a great idea.


### 2020-05-26

**_drinkcoffee** 05:25
<@!425279588009246720>, I have been working through some bytecode generated from some Solidity code (https://etherscan.io/address/0xd94ea6e43b7bffc9e4cba93f3ca49a191dc06d90#code). In my analysis code, I have taint analysis to detect no-static jumps. Every time an operation that isn't SWAP, DUP, PUSH pushes something onto the stack, I push (0x7ace00 & the opcode being executed). The output when executing the code is shown below.

**_drinkcoffee** 05:25
The output
[attachment: message.txt]

**_drinkcoffee** 05:27
The code does:
PUSH2  - pushes the PC offset onto the stack
SWAP1
SWAP2
SWAP1
PUSH4 0xFFFFFFFF
AND
JUMP

**_drinkcoffee** 05:28
Do you know why the value from the PUSH2 is ANDed with 0xFFFFFFFF?   or have I interpreted things incorrectly?


### 2020-05-29

**s1na** 13:06
[attachment: Chunk_utilization_in_the_basic_block_merklization_approach_with_a_minimum_chunk_size_of_32_bytes.png]

**s1na** 13:08
I wanted to see how much of the code that was being sent in the chunks were actually executed and how much were just due to chunking overhead. It seems chunk utilization is on average around 70%. Here I was using the jumpdest-based approach with a minimum chunk size of 32 bytes (those that are smaller are merged to reach the min size)

**s1na** 13:21
This prototype used a hexary trie. Assuming a binary trie reduces proof hashes 3x, the optimal chunker would yield somewhere between ~11-15% improvement (in total code witness size)

**s1na** 13:28
Oh and I was thinking maybe we could encode a contract's `codeHash` and `codeSize` (and other metadata if necessary) in a special chunk in the code trie

**.vbuterin** 17:43
Wait is that saying that an optimal chunker would only save ~11-15% relative to the witness having to contain the entire code?

**.vbuterin** 17:43
Or am I misunderstanding?

**.vbuterin** 17:44
Aaaah it's this chunking strategy compared to a hypothetical optimal chunking strategy

**pipermerriam** 18:36
weighing the option of an additional 10% improvement vs the complexity of any of the proposed alternative strategies that *might* get us that 10%, I continue to lean towards the very boring approach of fixed-size chunking for code merklization.

**_drinkcoffee** 22:34
Agreed. <@689635476826619924>  is producing an implementation to independently reproduce <@259648573401071617> 's numbers.

**_drinkcoffee** 22:36
<@259648573401071617> , I would expect more hashes needed for 32 byte chunks, compared to a larger chunking size. <@689635476826619924> and I were thinking about producing results for a range of chunk sizes. What are your thoughts on this?


### 2020-05-30

**80raghavendra** 00:33
Yes, the thought was to have plots varying the chunk sizes and choose the empirically optimal size

**s1na** 08:06
<@!636680106630316033> <@!689635476826619924> yes that's correct. if you compare this against the previous chart you'll see total proof size is bigger. That's because of the extra hashes. Just by trial-and-error I came to 128 bytes (for a hexary trie), and 32 bytes after the transition to binary. But it would be interesting to see some more rigorous results


### 2020-05-31

**_drinkcoffee** 02:07
The function id approach will have one leaf per function. My speculation is that the function id approach should require fewer hashes / less "proof" than other approaches. I will get back to implementation / verification of the approach on Monday

**80raghavendra** 06:52
<@259648573401071617> in our meeting  you mentioned another approach by Christian. Please share some details on that


### 2020-06-01

**.vbuterin** 13:53
> weighing the option of an additional 10% improvement vs the complexity of any of the proposed alternative strategies that might get us that 10%, I continue to lean towards the very boring approach of fixed-size chunking for code merklization.

wait, how would fixed-size chunking solve the "is the first byte in PUSHDATA" problem?

**.vbuterin** 13:53
Or is the idea to add extra metadata to each chunk to resolve that?

**pipermerriam** 13:55
Extra meta data, either part of the chunk like an extra prefixed byte or maybe with  the meta data merklized separately so it is two tries combined to a trie of two tries to keep it separate (only if there is a compelling reason to do so).


### 2020-06-02

**_drinkcoffee** 01:09
My vote is meta-data with the code. This will lead to fewer message digests in the proof.

**s1na** 12:27
<@!689635476826619924> here's his own description of the approach:
> [...] we came up with an alternative that might be much cheaper but is admittedly a bit more complicated. The idea is that "merkle" proofs follow execution order instead of code offset. More details: The account also contains the root of a second hash tree that is created following all static jumps across basic blocks starting from PC 0, ignoring back edges (each tree node corresponds to such a basic block and its hash is created from its code, its starting PC and the hashes of the target blocks of static jumps). This new structure is actually a forest (it needs to be computed not just starting from PC 0, but there are multiple disconnected components) and needs to be linked from a full binary/merkle tree of the code. Proofs of execution now work as follows: the code of all executed code is included as well as the hashes (in this new structure) of all static jumps that are not taken. For each dynamic jump, we use a proof in the traditional binary/merkle tree of all code/all basic blocks. Since this tree links back into the new structure, we can  go back to the more efficient proofs directly after the jump. The proof size in addition to the actually executed code should be: one hash per static jump not taken plus a full binary merkle proof per dynamic jump.
> Note that if we disallow dynamic jumps completely, the execution will need its own binary search for each function.
> 
> Actually the generation of the hash tree in my proposal above can be simplified: instead of a complicated graph search, just hash all static jumps to a pc larger than the current and treat all other static jumps as dynamic jumps


### 2020-06-03

**80raghavendra** 02:18
Thanks <@!259648573401071617>. From the text, here is my understanding. Feel free to correct me. Maintain two trees. One is a standard Merkle Tree where leaf nodes correspond to basic blocks. The second tree works on the same leaf nodes as the first one, but it has some kind of smart hashing as compared to standard Merkle hashing. The hash of a leaf basic block here is actually a hash of the basic block code + the starting pc + hashes of the chain of target blocks where execution starts from the leaf basic block under consideration. If the code that is executed is passed in, then the validator can construct this hash. If the validator is also passed in the hashes of the static jumps that are not taken, which are presumably small in number, then he can construct the root of this second Tree modulo dynamic jumps. In the case of dynamic jumps to basic blocks, such basic blocks along with their Merkle Proofs are included. So we need to revert back to the standard Merkle Tree for dynamic jumps. 

Compared to the idea where we group the entire execution path into leaf nodes, this idea avoids passing the Merkle Proofs for it, and passes a single hash / per disconnected basic block. The only burden seems to be of maintaining two separate trees and two roots in the account to me. I understand that it is conceptually effective in case there are no dynamic jumps.

**80raghavendra** 02:18
One possible extension to the idea is to statically analyse the code and find conservatively the destinations for the dynamic jumps. Being conservative, here we have to deal with an approximation of multiple destinations per dynamic jump. I see that if all the destinations fall into a single execution fragment, then the same construction of the second tree works and we get the same benefits as a static jump. If the destinations fall into different execution fragments then we will have to extend the grouping to somehow accommodate these dynamic jumps as well, then again I think we have a way of getting the same benefits. The main benefit of this extension is that it avoids the first Merkle Tree and the account maintains only one root.

Has this idea been implemented? If so, please point me to the repository. Depending on the viability of resolving dynamic jumps, I am keen to implement this idea and the extension and see how it performs.

**_drinkcoffee** 04:33
An update on the function id methodology.

The result of the methodology: have a Merkle Patricia Trie of functions in a contract. Have the root of the trie stored in account state. The key into the trie is the function signature hash (what I am calling a function id). The leaves of the trie are all of the information needed to reconstruct the code that will execute for the function. That is, the set of (start program counter, length in bytes, code fragment bytes) which make up the code that could execute for the function.

The methodology: Have code that statically analyses contract code and creates the trie. The analysis would happen for existing contracts as a conversion process and for new contracts at deployment time. 

The implementation is here: https://github.com/PegaSysEng/codewitness

The current state of the implementation is that I am still refining the code analysis. Once this can successfully analyse a large proportion of the contracts on MainNet, the task will then be to analyse how well it performs compared to the alternative approaches.
For 10000 contracts from MainNet, the analysis is currently showing: Probably Solidity: 3958, Definitely Solidity: 582, Should be able to Analyse: 3922, Successfully Analysed: 752
Probably Solidity: Starts with setting up the memory pointer.
Definitely Solidity: The contract included aux data, it could be analysed, and it indicates Solidity.
Should be able to Analyse: The methodology could detect the list of function ids in the code.
Successfully Analysed: The static code analysis worked, and generated Merkle Patricia Trie leaves for all of the contracts.

**_drinkcoffee** 05:46
> An update on the function id methodology.
After finding an issue related to EVM stack usage, the number of Successfully Analysed is now 2789!

**s1na** 11:45
<@!689635476826619924> no it hasn't been implemented. Although I like the idea of an execution graph quite a bit, the complexity was a deterrent for me personally. Like others I'm also leaning towards the simplest approach with decent savings. Oh and btw if time allows Christian might write up a post explaining his approach in more depth.

**80raghavendra** 12:42
<@259648573401071617> Is it possible to access your fixed size and jump dest chunking implementations?

**s1na** 13:47
<@!689635476826619924> Sorry in advance for the mess! here's the branch: github.com/ewasm/biturbo/pull/64
the chunking and merkleization logic: https://github.com/ewasm/biturbo/blob/merklize-mainnet-blocks/src/relayer/bytecode.ts
the test runner which takes 50 mainnet blocks, merkleizes the codes and produces stats: https://github.com/ewasm/biturbo/blob/merklize-mainnet-blocks/test/relayer.ts#L221
the blocks and their prestate: https://github.com/ewasm/biturbo/blob/merklize-mainnet-blocks/test/fixture/blocks-prestate.json


### 2020-06-04

**80raghavendra** 08:09
@s1na do you include aux_data in your chunks?

**s1na** 10:26
<@!689635476826619924> not for the jumpdest-based approach, but for the fixed-size i prepend 1 byte to keep track of the first non-pushdata offset in the chunk

**_drinkcoffee** 23:25
> <@!689635476826619924> not for the jumpdest-based approach, but for the fixed-size i prepend 1 byte to keep track of the first non-pushdata offset in the chunk
<@!259648573401071617> Does that mean you would store the whole contract separately, so the aux_data can be accessed?


### 2020-06-05

**80raghavendra** 01:24
I interpreted fixed size analysis in a slightly different way. I thought there is no benefit in splitting in the midst of an instruction (like pushdata). So, in my case, the fixed size chunks are not strictly fixed size, and they end with a full instruction. That means every chunk starts with a valid instruction not push data. It would be useful to see if this minor difference makes any impact.

**_drinkcoffee** 03:30
Would "pure" fixed size chunking mean that the program counter offset of a chunk would be implicit due to the location within the Merkle Tree (or Merkle Patricia Trie)?

**s1na** 10:12
<@!636680106630316033> 
Sry I didn't understand the question. But there's not much difference to the jumpdest approach: the MPT key is the offset of the chunk (e.g. 0 for first chunk, 32 for the second, ...), the leaf is 33 bytes long (except last chunk could be shorter). First byte of leaf tells you how many of the first bytes are pushdata, the other 32 bytes are actual code. for an example see this test case: https://github.com/ewasm/biturbo/blob/merklize-mainnet-blocks/test/relayer.ts#L152

**_drinkcoffee** 22:45
what I meant was "the MPT key is the offset of the chunk"

**_drinkcoffee** 22:45
I will have a look at the test case on Monday

**pipermerriam** 23:01
> what I meant was "the MPT key is the offset of the chunk"

yes (I think)

Also, *maybe* rather than using `PC` as the key, we could use `0, 1, 2, 3`  (integer sequence starting from `0`).  And the fixed size makes the `PC` implicit... but I'm not sure this would be a good idea since it bakes implicit structure into the protocol.  The converse issue is that if we use the `PC` then there is additional validation that we have to do on the keys during generation to validate them...  trade-offs

**pipermerriam** 23:01
On a related note, can we get any additional proof size reduction via LEB128 encoding of the leaf keys?


### 2020-06-06

**_drinkcoffee** 01:27
True on the trade-offs front

**_drinkcoffee** 01:28
LEB128... not sure.

**_drinkcoffee** 01:28
I will get back to work on the function id / function selector option on Monday.

**_drinkcoffee** 01:30
Has anyone got statistics on what proportion of contracts deployed on Ethereum MainNet were written in Solidity? This is something I have been working on guesstimating. It would be good to have independent validation of the number I come up with.

**sky.cactus** 01:46
It would be difficult to identify which contracts were written in Solidity vs not.


### 2020-06-07

**_drinkcoffee** 23:38
> It would be difficult to identify which contracts were written in Solidity vs not.
<@!301186049323958275> There is auxdata / metadata which indicates the compiler and version. Unfortunately, there isn't a large proportion of contracts with this information in them.
All Solidity contracts start by setting up a "Free Memory Pointer". This is a location that contains the memory offset where the code can allocate memory variables from. As such, all Solidity contracts start with: 6080604052

**sky.cactus** 23:51
I suppose you could use that to get a ballpark number.  However, anyone can start a contract with that, written in Solidity or not.


### 2020-06-08

**_drinkcoffee** 06:07
True. Hence the second one gives you a "likely to be Solidity".

**benjaminion** 10:56
It used to be "60606040" - see the CryptoKitties contract for example, https://etherscan.io/address/0x06012c8cf97bead5deae237070f9587f8e7a266d#code

**_drinkcoffee** 10:57
I now have a dump of all contracts deployed up to block 10,000,000. My plan tomorrow is to evaluate how good my Solidity detection is.

**_drinkcoffee** 11:00
Btw, the data set includes deployed addresses, deployment block number and time. The last access block number and time is being added. Once the dataset is complete, we will release it, to save others having to gather the data.


### 2020-06-09

**80raghavendra** 01:58
<@!259648573401071617> Can you please point me to the code that generates a multiproof, given a indices of leaf nodes?

**s1na** 08:33
<@!689635476826619924> sure, these are an implementation of the older "turboproof" format and haven't been updated to the most recent spec:
JS: https://github.com/ewasm/biturbo/blob/merklize-mainnet-blocks/src/multiproof.ts#L161
Rust: https://github.com/gballet/multiproof-rs/blob/master/src/lib.rs#L117

**rimeissner** 11:41
hey, I am following this more on the side, but do you have a document that has some basic information/ motivation? (maybe that could be pinned here 😉 ) I would love to understand this topic better and would need an entry point 😉

**s1na** 14:02
Hey <@!317706410680909834>! A more comprehensive doc is probably in order, but these are the existing ones I'm aware of:
- The 1.x blog series often mentions the topics, e.g. section "Code Chunking" here https://blog.ethereum.org/2020/01/28/eth1x-files-the-stateless-ethereum-tech-tree/
- Blog post I wrote some time ago https://medium.com/ewasm/evm-bytecode-merklization-2a8366ab0c90
- More data: https://ethresear.ch/t/some-quick-numbers-on-code-merkelization/7260

**s1na** 14:04
The main motivation is reducing block witness size in eth1x and more accurate pricing for which parts of code are executed

**rimeissner** 14:39
cool thanks 🙂


### 2020-06-10


### 2020-06-11

**80raghavendra** 06:10
<@!259648573401071617> You said you experimented with binary Merkle trees as well as hexaryfor code merkelisation. The above pointers that you gave, are for hexary. Please point to the binary ones also.

**80raghavendra** 06:10
Regarding code for multiproofs

**_drinkcoffee** 07:50
Some analysis (all blocks up to 10,000,000): We have identified:
272514 unique contracts on Ethereum MainNet
248974 are likely to be Solidity. That is, starts with 0x6060604052 or 0x6080604052
137553 are "new" Solidity. That is, starts with 0x6080604052
21583 are identified by aux data / meta data as have solc as the compiler
Function Id analysis:
242915 should be analysable by the function id analysis. I am working to make this number higher: the more contracts that this technique can be used with, the more relevant it is. 

NOTE: I haven't checked what proportion of modern contracts / contracts that are in use are likely to be Solidity... yet.

**_drinkcoffee** 07:52
<@!425279588009246720> , <@!259648573401071617> , <@!211091239112671234> do those numbers match what you would expect?

**s1na** 15:59
<@!689635476826619924> No I haven't experimented with binary yet. My binary estimates were simply assuming the transition to binary would reduce the hashes in the proof by 3x


### 2020-06-12

**80raghavendra** 06:16
<@!259648573401071617> In your experiments, how do you get the exact bytecodes along with their program counters that were executed in a transaction (or in a sequence of transactions)?


### 2020-06-17

**_drinkcoffee** 23:39
<@!689635476826619924> and I are going to be delivering a talk at the Ethereum Engineering Group meet-up on Wednesday June 24, 12:30pm, Brisbane, Australia time zone.  Prior to the talk I am going to need to finalise some initial results for the Function Id approach and <@!689635476826619924> and I are going to try to create comparison results using the various other approaches. <@!259648573401071617> , it would be great for your review. Unfortunately, I don't think our slides will be near ready for review until the end of our Monday / your Monday morning.


### 2020-06-18

**s1na** 11:14
<@!636680106630316033> I can probably have a look on Monday or Tuesday. Does your implementation allow getting data for a large number of blocks? i.e. at least tens of thousands


### 2020-06-19

**_drinkcoffee** 01:39
<@!259648573401071617> , thank you

**_drinkcoffee** 01:40
>Does your implementation allow getting data for a large number of blocks? i.e. at least tens of thousands
It could do. What I need to gather is the transaction traces. That is, which bytes of code were accessed for each transaction. Once I have that, then comparing all techniques will be very easy.


### 2020-06-23

**80raghavendra** 02:11
<@456226577798135808> In the stateless ethereum call you mentioned two strategies for migrating towards a merkelized code setting. From my reading/hearing, the first strategy is that 
* There exists an intermediate stage where the merkelizaion of code has not happened fully. Meaning some nodes chunk the code and some nodes don’t. Even the nodes that chunk the code need to maintain the code Hash, in addition to the Merkle Patricia trie.
* So, all nodes maintain a map: chunk —> sets of jump destinations, it contains
* Validation. If a miner who has done chunking sends the needed chunks for a transaction executing a contract call, then the miner with the whole code looks up the jumpdest table and collects the other chunks from its database, and stitches all the chunks, computes the hash of the whole code, and then checks with the stored code hash to ascertain that the sender has sent the chunks without tampering.
* A stateless client cannot validate here. Only the validator with full code can validate.
The next stage is where all nodes have merkelized code and are maintaining the Merkle Patricia trie. Then transition to the merkelized world, by replacing codeHashes with codeRoots through a hard fork. Am I right?

I do not understand your second strategy, where you first determine the contracts that contain invalid jumps. Please elaborate.

**Deleted User** 07:07
I meant slightly different two strategies. Number 1) perform the calculation of valid jump-dest at deployment (or one-off transformation), and prepend the list of valid jump dest to the code before computing merkle tree hash on it. So 1 or more first chunks will contain the list of valid jumpdest, and will always be part of the witness if the contract is invoked.

**Deleted User** 07:11
Number 2) during deployment or one-off transformation, perform more sophisticated analysis, with the attempt to prove that regardless of the input and the state, the contract execution will never make an invalid jump. If the proving is successful, this is marked accordingly in the contract's object. Now, for contracts that are marked this way, code chunking can be done in any way, because it is known that invalid jumps never occur. For contracts that are not marked this way (it was not possible to prove the absense of invalid jumps), witness includes the entire bytecode

**Deleted User** 07:12
Our hypothesis is that it is not too hard to make an algorithm where this analysis succeeds on overwhelming majority of contracts. For those where adversary introduces invalid jumps on purpose, or makes it unprovable, we use default strategy, which will make such contract more expensive to use

**treyzania** 07:15
Uninformed outsider here: is the code merklization scheme part of the consensus protocol or would it be up to clients to decide how to merklize it efficiently?

**Deleted User** 07:15
it has to be part of the consensus

**80raghavendra** 07:16
do you assume a jumpdest approach of code-merkelization for the first approach?

**Deleted User** 07:17
nope, I think we should just use fixed-sized chunks

**80raghavendra** 07:18
What is the role of the list of jumpdests? How does it help a stateless client to validate the sent chunks?

**Deleted User** 07:30
it will help decide for any jump whether it is valid or not, which the main reason why we cannot simply chunk fixed size without some extra things

**Deleted User** 07:31
because even if it looks like a jump going into a JUMPDEST opcode, it is not clear for a stateless client whether this JUMPDEST opcode is really opcode, or part of PUSHDATA

**80raghavendra** 07:38
<@259648573401071617> idea was to maintain a one byte along with the chunk that says the offset for the first instruction in the chunk

**80raghavendra** 07:41
I was thinking of the migration question that <@273808422753796097>  asked. How do we go replacing the codehash with the trie structure globally and updating the state Merkle root? I thought you had two strategies that were not an one-shot approach.

**Deleted User** 07:42
given that the size of the bytecode is still relatively small, I think it would be quite easy to do straightforward migration where everyone just re-hashes the contracts

**80raghavendra** 07:43
Would that require mainnet downtime?

**Deleted User** 07:43
no

**80raghavendra** 07:44
Hardfork?

**Deleted User** 07:44
hardfork would be required, because the way we calculate state root changes, but not for the migration

**Deleted User** 07:45
migration to the binary tree would also be relatively easy in the world where all implementations use flat state data model.

**80raghavendra** 07:52
Yes, I understand that. So the two strategies that you described above are not for migration, I think you were describing code Merkelization approaches actually. Right?

**Deleted User** 08:00
Yes, on the call I misunderstood the question

**80raghavendra** 08:02
Thanks for the clarification

**80raghavendra** 08:03
So, from the call we don't have any ideas for migration other than one shot. Right?

**Deleted User** 08:03
correct. At this point, it seems like more complex strategies would be an overkill

**Deleted User** 08:04
but there are lots of details even with the one-shot

**80raghavendra** 08:12
Like what? Please..

**Deleted User** 12:07
like (not exhaustive list) 1) will the cost of code-reading opcodes change and if yes, how? 2) what will EXTCODEHASH return?

**treyzania** 23:51
Could you version code so that you wouldn't have to rehash the state roots?

**treyzania** 23:52
If I'm understanding right, perhaps when a later merklized scheme is decided you could just change the version number


### 2020-06-24

**_drinkcoffee** 07:02
Code Merklization for Witness Compression: Raghavendra Ramesh and I delivered a talk at the Ethereum Engineering Group meet-up today about options for code Merklizaiton techniques. The recording of the talk is here: https://www.youtube.com/watch?v=44PEl-GIlmw&t=1s  We discuss the various options and our initial evaluation of their relative performance. We will be releasing results & writing a Medium post in the coming weeks.

**s1na** 09:53
> Could you version code so that you wouldn't have to rehash the state roots?
If account versioning is introduced you could potentially have contracts with different merkleization schemes simultaneously and transition gradually. That would mean however that clients must then be able to handle all of these variants. Interaction between different versions becomes complicated too

**.vbuterin** 11:57
Why do the ERC20 contract functions use code all over the place from the contract?

**.vbuterin** 11:57
Is it because they use lots of helpers that solidity calls into?

**.vbuterin** 11:57
Couldn't that just be changed at the solidity level?


### 2020-06-25

**_drinkcoffee** 02:05
> If account versioning is introduced you could potentially have contracts with different merkleization schemes simultaneously and transition gradually. That would mean however that clients must then be able to handle all of these variants. Interaction between different versions becomes complicated too
Another thing to consider is that we might not have "versions" which implies a higher version is newer and "better", but might have "variants", that is equally valid alternatives. One variant might be more appropriate that another for a certain contract. However, what happens if a new variant comes out, and someone wants to use the new variant.  I guess rather than methodology "version" maybe you could have a per-contract "version", and the latest per-contract "version" would be used.
I am not sure that there would be interaction between different code merklization variants. How could that happen?

**_drinkcoffee** 02:10
> Why do the ERC20 contract functions use code all over the place from the contract?
> Is it because they use lots of helpers that solidity calls into?
<@!273808422753796097> yes it is. There is the code at the start of the contract to check for (is value != 0 && none of the functions are payable), then there is the function selector jump table, and then within functions there are helpers, for example loading a value from storage. Additionally, if there are multiple functions that use common code, for instance they all end with "return bool", then that common code will be separate.

**_drinkcoffee** 02:15
> Couldn't that just be changed at the solidity level?
<@!273808422753796097> Yes. Sort of. There is a discussion about this in the Q&A time at the end of the talk / video. 
For historic contracts, they can't be changed - which is the "sort of".
For contracts deployed in the future, the pricing could be set-up to influence Solidity developers (and other programming languages) to create code that produces functions on code chunk / code merklization boundaries, assuming fixed chunking.

**s1na** 11:25
> I am not sure that there would be interaction between different code merklization variants. How could that happen?
I was referring to a general criticism against account versioning. Like if you call a contract that has a different version, or if you do CREATE from a contract with variant 2 vs variant 1, etc. So far we don't have evidence that different approaches are much more suited to some use-cases/contracts vs others, and in that case i don't see why adding this complexity of handling multiple variants is worthwhile

**pipermerriam** 18:02
I would advocate for simple account versioning and for this to only be used up determine whether an account has been "upgraded" yet, and for the upgrade to happen automatically anytime the account is touched.

**_drinkcoffee** 22:43
>So far we don't have evidence
I think we need to do more work to gather the evidence to definitively prove that methodologies are better or worse. My hope is that I will have had time to use the methodology we at TeamX have in place to analyse a million blocks (9M to 10M) for all contracts. This will still only be an approximation as it will assume all accessible code for a function is executed for each transaction.


### 2020-06-26

**_drinkcoffee** 06:32
Assuming we have strict fixed size chunking as the / a code merklization option, and people write their compilers / code to match the fixed size chunking due to some crypto economic driver we introduce, then we should try to work out how long typical functions are that execute. Having the code of a typical function in one chunk should make things more efficient. 
I will put this on my TODO list as part of the static code analysis / comparing code merklization techniques for blocks 9M to 10M.
Another thing to do is to try to work out if functions have become longer as Ethereum has progressed. Contracts have on average become longer (see graph in <@!689635476826619924>  and my slides from the meet-up talk). I assume this means contracts have become more complex, and hence functions are more complex. This could possibly be used to extrapolate future average function sizes. Of course, at the moment things are constrained by the 24K contract size limit...

**Deleted User** 06:36
if two chunks are siblings in the merkle tree, then the merkle proof of these two chunks is smaller than merkle proof of one chunk 🙂 so smaller chunks are actually better in this regard, because they make it easy for compiler to make "chunk alignment" without wasting too much space. But wasting space in a merkelised code is not a big issue either. So I don't think these are things we need to worry about too much


### 2020-08-08

**madeof_tin7509** 12:02
So, is code merklization part of the Regenesis plan?

**madeof_tin7509** 12:02
Or, is that taking a back seat for now?

**Deleted User** 12:04
it is likely that code merkelisation would be less of a priority in ReGenesis plan. How much less, not clear yet, we need to do backtesting on that

**madeof_tin7509** 12:07
Same with binary tree conversion?

**.vbuterin** 12:08
I imagine binary tree conversion must still be mandatory; there would still be a large portion of transactions going to not-yet-active accounts, and witnesses being 4x larger than they have to be for no reason is just terrible


### 2020-08-10

**pipermerriam** 20:30
<@456226577798135808> is your reasoning centered around whether the added efficiency is necessary or something else?

**pipermerriam** 20:31
(I'm personally inclined to push both binary trie-ification and code merklization forward)

**Deleted User** 21:54
I don't generally like "push for something" terminology. With all my plans, I am personally mostly concerned with the operational viability. If something is great, but I do not see a good way of migrating Eth1 there, I am not very interested (but other people obviously are, and that's good!). Code merkelisation and binary trie-ification are definitely desirable. I just don't know yet whether it would be more realistic to introduce them before or after the first ReGenesis event. I know that you would say "we should do it before", but it does not mean that it will be easy to do, if you know what I mean 🙂

**Deleted User** 21:55
i am not an adversary to any of these things and they did not "fall out of favour"

**Deleted User** 21:55
but i am constantly weighing different options for how realistic they can be introduced


### 2020-08-26

**.vbuterin** 03:17
So one topic regarding code Merklization that could be interesting

**.vbuterin** 03:17
In addition to adding a Merkle root of code to the account object, we can add a Kate commitment to code

**.vbuterin** 03:18
See https://dankradfeist.de/ethereum/2020/06/16/kate-polynomial-commitments.html on Kate commitments

**.vbuterin** 03:18
The powerful advantage of Kate commitments is that you can make an O(1) sized witness (really! just 48 bytes) for an arbitrary, even non-contiguous, subset of the code

**.vbuterin** 03:20
They do require a trusted setup, which is why I would favor adding them in addition to Merkle roots, so clients can choose which type of witness they want

**s1na** 10:05
I'd be happy to work with anyone who wants to experiment on kate commitments for code merkleization

**hmijail** 13:52
I'm interested too

**hmijail** 14:13
...though still reading about it...


### 2020-08-27

**.vbuterin** 05:23
I'm of course happy to help too.....


### 2020-08-28

**hmijail** 05:58
personally, right now I'm trying hard to finish the current merklization approaches we have in my team. I keep saying that we'll be finishing and publishing something in 1-2 weeks, and I really really want to start quoting a shorter time than that ;P.
But once I'm there I can jump into Kate commitments / catch up to anyone working on it


### 2020-09-01

**pipermerriam** 03:19
Is they're anything we can do to help support you or provide assistance?

**Deleted User** 20:06
<@!259648573401071617> <@!425279588009246720> I am late to the part of reviewing your EIP, only reading it today

**Deleted User** 20:07
and I have spotted something

**Deleted User** 21:40
the mapping `[accountAddress -> codeRoot]` is not static because of CREATE2 capabilities. And I think I have seen the contract code changing on mainnet 🙂

**Deleted User** 21:40
I have not finished reading yet though, will let you know if I find something else

**axic3354** 22:35
That’s correct, but if I understand correctly, it is still not possible to overwrite existing code (see https://ethereum-magicians.org/t/eip-689-address-collision-of-contract-address-causes-exceptional-halt/3542/3). If an account is self-destructed, code can be placed again via create2. However that section in the merkleization doc says that upon selfdestruct code is removed, and thus allows for reinsertion via create2, i.e. it can work correctly.

**axic3354** 22:36
Whenever I find the time I really want to sort out that missing clarification linked above, there are numerous issues on the EIP repo regarding to it.


### 2020-09-02

**Deleted User** 05:14
thanks Alex, if I find anything else I will comment in the FEM thread

**axic3354** 16:25
We haven't cross-posted it here, but this the EIP: https://eips.ethereum.org/EIPS/eip-2926

Still need to add the Python code drafted up by <@!273808422753796097> in the <#688075293562503241> chat.

**axic3354** 16:26
And another concern raised was if the cost increase for creation is not significant, then some simpler gas cost rule would be beneficial (as opposed to the rather complex looking one).

**pipermerriam** 18:46
Cool to see the EIP, just gave it a read-through.  At the risk of bike shedding 🤢   I'd like to float the idea of removing the RLP from the spec.  It looks like the only places that RLP is used are:

- `RLP([METADATA_VERSION, codeHash, codeLength])`
- `RLP([firstInstructionOffset, C.code])`

LEB128 looks suitable for `METADATA_VERSION, codeLength, and firstInstructionOffset`.  `codeHash` can just be fixed length bytes.  `C.code` can also just be the raw bytes, allowing us to just serialize these using concatenation:

- `LEB128(METADATA_VERSION) || codeHash || LEB128(codeLength)`
- `LEB128(firstInstructionOffset) || C.code`

**pipermerriam** 18:47
If there is negative sentiment towards LEB128, `codeLength` could be a fixed 4-byte big endian, and `METADATA_VERSION & firstInstructionOffset` could just be encoded as single bytes.

**pipermerriam** 18:50
My motivation is to chip away at the use of RLP in the protocol whenever possible.

**pipermerriam** 19:20
(cross posted this in the linked forum discussion for better visibility)

**axic3354** 20:58
I don't think it is bikeshedding -- at this point in time at least 😉

We had mentioned this in the rationale under the RLP section. The proposal is definitely not adamant on RLP, the trie format, and where the version is. In my opinion these are discussion points — also please check other stuff in the rationale, all those can be discussed.

At the time of writing (last week) we were on the side that lets make this 100% following whatever the “standard” is within the state, and as we think this should go in after or at the same time as binarification, it should just follow the rules (both for merkleization and data encoding) specified by binarification.

However based on some feedback, I would happy to consider making this self contained and defining both its own kind of merkleization and encoding rules. Perhaps the “index-based alternative” mentioned in the rationale would also warrant this approach.

**Deleted User** 21:01
RLP is an anti-feature for anything related to hashing and constructing merkle trees (anti-feature meaning it does not add any real value, but encumbers). It is only useful for creating packets sent over the network, so they can be un-packaged. When we hash, we never expect anything to be unpackaged, because hashing is supposed to be irreversible. So there is no need at all to use RLP with hashing

**axic3354** 21:02
Right, I'm personally not a fan of RLP. The motivation was as mentioned above to just follow whatever is in the system to be consistent.

**axic3354** 21:03
The metadata however, if it contains the version, would need to be serialised in a known way. Probably keeping the first byte as version is good enough.

**Deleted User** 21:03
the only requirement to the serialisation format for hashing is that it avoid collision when polymorphic types/collections are used. If in this use case, the types are well defined, you can simply use concatenation

**axic3354** 21:04
To clarify: it does not matter too much for the hash, but for the witness format. Which we do not discuss here anyway.

**Deleted User** 21:04
So if you define a fixed-sized serialisation for each basic type, and the tuple has pre-defined number of elements without possiblity of omission, then concatenation should work?

**axic3354** 21:06
We actually had a simple concatenated version prior to the RLP 😬

**Deleted User** 21:06
I am also not sure about the whole methodology of building Patricia trees where key == chunk_number, and the value is the chunk. I know this is how transactions are hashed in the blocks, but it is quite weird 🙂

**axic3354** 21:07
> I am also not sure about the whole methodology of building Patricia trees where key == chunk_number, and the value is the chunk. I know this is how transactions are hashed in the blocks, but it is quite weird 🙂
<@456226577798135808> Check the "Index-based alternative for the keys in the code trie" in the rationale. We're going to get that version out next week when <@!259648573401071617> is back. Will incorporate all this feedback into it.

**Deleted User** 21:07
Oh, I see

**Deleted User** 21:09
thank you, I was still half way through yesterday 🙂

**axic3354** 21:10
Perhaps we shouldn't have been eager to release this version (which just describes the logic used in the earlier experiments), because we realised a lot of possible simplification, but decided to include all that under "rationale". Sorry for asking y'all to read all this 🙂

**Deleted User** 21:11
No, it is great that you released it!

**Deleted User** 21:11
you should not apologise, it is great work

**axic3354** 21:14
My main concern is however the motivation. It seems that benefits are only present if we need witnesses, given code deduplication can not be achieved with this. Well definitely not with the metadata field, but even without that chances are slim for having the ability to deduplicate using chunks. And for the matter I think chances are also slim with more complex subroutine/basicblock based approaches, given the way Solidity code generation works.

**Deleted User** 21:22
Yes, the motivation is related to witnesses. I think code deduplication is mostly an "implementation detail" 🙂

**axic3354** 21:31
Code deduplication is an implementation detail, unless we want to expose the benefits to users by charging based on new chunks introduced.

**Deleted User** 21:32
as I mentioned before, I am not of the opinion that all possible optimisations need to be passed on to the users in the form of reduced gas cost 🙂 that is a self-strangling strategy IMO


### 2020-09-03

**pipermerriam** 01:21
<@!425279588009246720> thanks for the explanation.  I'm planning to dig into the binary trie spec tomorrow and am planning to make the same suggestion there (assuming it also seems ot make sense).  Assumign there is no strong opposition... I'll circle back in a few days and maybe we can update the spec to remove the RLP 😁

**.vbuterin** 07:12
I'm definitely a big fan of removing RLP

**.vbuterin** 07:12
And making sure that the code is put into a *simple binary tree*

**.vbuterin** 07:17
(it's possible that the existing binary state tree spec actually special-cases into a regular binary tree when the keys are all contiguous, would be good to see if that's true)

**axic3354** 21:09
Once <@!259648573401071617> is back next week, we'll propose a new version (probably next Friday or so) based on the "index-based approach" (see rationale), without RLP, and likely using a self contained tree specification (not relying on any external spec, like binarification or the YP).

**axic3354** 21:09
<@!364458974906548225> if you have the time please read the rationale, it lists a lot of different ideas/options we have considered and why we chose the specific one for this given version.


### 2020-09-08

**.vbuterin** 07:06
For the tree specification, using something that maps directly to SSZ hashing (it's not hard really, eg. SSZ hashing an array really is just a simple binary tree, with an extra leaf at the top level for the length) actually could be a good idea

**.vbuterin** 07:06
See allcoredevs discussion; there's benefits in starting to SSZ'ify certain pieces as the Merkle branches all become much more standardized and cleaner

**pipermerriam** 16:59
Curious to hear other people's thoughts on this. Since ssz is also well defined and includes merklization, it seems that using ssz would simplify the spec and let us lean on existing tools.

**pauld.9606** 17:07
~~Currently, there is one way to merkleize, `TRIE()` in the yellowpaper.~~

**pauld.9606** 17:08
~~Is it OK to have two different ways to merkleize things? One way for static lists like code chunks (and maybe transactions and receipts). The other way is for merkleizing "non-linear" things like accounts and storage.~~

**pauld.9606** 17:10
Asked ^ in main channel.

**pipermerriam** 18:23
I posted an example SSZ schema that could be used in the discussion thread for the EIP if anyone wants to take a look.

**pauld.9606** 18:33
<@!364458974906548225> I did not mean to change the subject from your question. My question was inspired by yours. I think that SSZ may be good for merkleizing static lists like code chunks.


### 2020-09-10

**axic3354** 00:04
Random remark: since Solidity added "immutable constants" those are actually stored at the end of the bytecode (before the metadata) and filled out by the constructor during deployment. They are read via `codecopy`.

This means it may be possible that witnesses will frequently need to have those chunks.

**.vbuterin** 01:14
> I posted an example SSZ schema that could be used in the discussion thread for the EIP if anyone wants to take a look.

**.vbuterin** 01:14
link?

**pipermerriam** 03:48
<@!273808422753796097> 

https://ethereum-magicians.org/t/eip-2926-chunk-based-code-merkleization/4555/5?u=pipermerriam

**.vbuterin** 04:24
why have `code` and `codeRoot`? If `core` is part of the structure, then `codeRoot` will be accessible automatically because it will just be an intermediate node in the hash tree

**.vbuterin** 04:24
aaah I see, you're defining all the sub-data-structures

**.vbuterin** 04:24
nvm

**.vbuterin** 04:25
Not sure what this means

**.vbuterin** 04:25
`code = List[Vector[uint8, bytes[32]]]`

**.vbuterin** 04:26
Ah, I guess you want:

```
code = List[Chunk, 24576 // 32]

class Chunk(Container):
    codeStartByte: uint8
    codeChunk: bytes32
```

**pipermerriam** 04:52
Sorry my ssz schema syntax is rusty

**s1na** 14:49
Thanks everyone for the feedback 🙏  I'll be integrating them gradually into the spec.
> (it's possible that the existing binary state tree spec actually special-cases into a regular binary tree when the keys are all contiguous, would be good to see if that's true)
I was talking to <@!353136597522448385> and it seems the binary spec *is* going in that direction, which is great for our purposes. That'd avoid 2 merkleization rules which means somewhat less complication for witness generation/verification. I think it might make sense to wait for the binarification spec dust to settle and then decide about adopting that spec or going with a new set of rules

**pipermerriam** 15:50
<@!259648573401071617> any thoughts using SSZ to both simplify and remove the dependency on binary spec?

**s1na** 15:51
I'm personally on-board with that (have to refresh my ssz background). But hearing from client devs on this would be nice

**s1na** 15:52
Specially if that's bundled with a migration of the transactions and receipts tries to ssz, so we don't end up with 3 merkleization rules

**pipermerriam** 15:54
<@!329594653097721856> <@!213672586264051717> <@!211091239112671234> <@&652918665943056397> ^ Anyone have strong opinions about the introduction of SSZ into your dependency chain? 👍 / 👎  / 🤷

**0xraino** 15:57
I think we're ok with it. It's already in teku so we could pull it out into its own library.

**Deleted User** 15:57
why? I am sorry SSZ is one of these things I keep failing to understand, though I tried a few times 🙂 perhaps it has some confusing naming in it. But, as I pointed out earlier, you do not need a serialisation just to produce input for hashing

**Deleted User** 15:59
At least I know now that there are at least 2 different things, both called SSZ

**Deleted User** 16:00
so I am not sure which one you are talking about here

**pipermerriam** 16:00
https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md

**Deleted User** 16:02
I think this document is written for people who are already familiar with SSZ, but just need a reference

**Deleted User** 16:02
I think I have tried to digest it before, but I could not figure out how all these pieces fit together

**pipermerriam** 16:03
<@456226577798135808> I think it's about simplicity.  SSZ already has a well defined format for producing a merkle root for some set of data (with some sort of schema).  Leaning on existing work.  The benefit of using SSZ is that it is both a serialization and trie hashing which means that at the networking level, you can do things like splitting the object up into smaller pieces and having proofs that those chunks are part of the whole.

**pipermerriam** 16:03
Just linked to the spec to define which SSZ I am referring to (I don't know about another SSZ)

**Deleted User** 16:04
the two things that are called SSZ are serliasation format and trie hashing algorithm

**vorot93** 16:04
not to derail discussion, but I would appreciate a split between serialization and consensus

**vorot93** 16:04
and have something more widespread like messagepack on the wire in devp2p

**Deleted User** 16:05
I think trying to squeeze in SSZ "just because" is premature

**Deleted User** 16:06
as I said, when we do hashing, we do not need to split anything

**Deleted User** 16:06
concatenation of two hashes works just fine

**Deleted User** 16:07
the way the proofs are going to be constructed is a different matter

**Deleted User** 16:07
and this is where something like common format will be useful

**pipermerriam** 16:09
> I think trying to squeeze in SSZ "just because" is premature
The reasoning isn't "just because".  It removes a dependency and simplifies the spec (by leaning on a well established specification)

**pipermerriam** 16:09
similar to how we could lean on the existing yellow paper `TRIE(...)`

**Deleted User** 16:11
ok, my knowledge of the established specification is limited, I have to admit

**pipermerriam** 16:12
The idea is that all you have to do is define an SSZ schema for the merklized code and meta data and you get a merkle trie for free

**Deleted User** 16:14
ok, I will need to understand what "get for free" really means here 🙂

**Deleted User** 16:14
I've learned that nothing is for free

**s1na** 16:15
so the alternative would be to come up with a custom merkleization rule, which is basically an alternative to ssz hashing. but i think the idea is: it's nicer to use an existsing rule

**pipermerriam** 16:15
free = At the cost of SSZ as a dependency

**Deleted User** 16:16
I don't think we need to mix in the concerns of code dependency when we are designing data structures

**Deleted User** 16:16
unless there structures are horrendously hard to implement

**djrtwo** 16:16
By defining an SSZ type, you by default get a well formed serialization as well as a merkle tree structure that respects the structure of the type. For each sub-type in the definition, you can have the entirety of the sub-tree or replace it with it's merkle root and the outer type retains it's merkle root

**Deleted User** 16:18
Ok, I feel I am not prepared to this argument, so I will need more time to think about these things

**Deleted User** 16:18
I hope there will be recourse later if I do not provide feedback right now

**djrtwo** 16:18
you are correct in that the "spec" is not optimized for onboarding. that is a fault of most eth2 specs :/
I will see if there is a good explainer somewhere

**s1na** 16:19
> I hope there will be recourse later if I do not provide feedback right now
it's almost impossible that code merkleization will make it in the next 2 HFs at the very least, so you have plenty of time 🙂

**axic3354** 16:35
Does code merkleization brings any benefit besides making witnesses smaller? This version provides no benefit for code deduplication. And witnesses are (at least in my mind) in a bit of a limbo right now until there's clarity which direction the research is going.

Given that I think there's plenty of time to get this into a hard fork 😉

**axic3354** 16:38
On the deduplication front: And mostly we assume anyhow that clients are free to optimise their storage/lookup and none of these EIPs define that.

**Deleted User** 16:39
my worry is mostly about not over-optimising in the data structures, like it was done in the design of Merkle-Patricia tree

**Deleted User** 16:48
I think I can see what is actually being suggested

**Deleted User** 16:49
it is suggested that we use part of SSZ as a notation to describe an ordinary chunking to 32 byte chunks and constructing the binary merkle tree

**Deleted User** 16:50
in effect, it will the same as just padding the code with zeroes to the first power of 2 of chunks of size 32, and then doing binary merkle tree

**Deleted User** 16:51
but just expressed as `hash_tree_root(Bitvector)` from the SSZ description

**Deleted User** 16:51
if this is what it is, then I am fine with that

**Deleted User** 16:52
but equally I don't see the reason to have SSZ as a dependency just for that. This code isn't hard to write

**djrtwo** 16:53
pros: simplicity in expression and common proof scheme that is being simultaneously developed in other areas of the stack

**djrtwo** 16:54
(not deep in this convo) that looks correct, except it would be a `BytesN` or `List[byte]` type

**djrtwo** 16:54
rather than the Bitlist

**djrtwo** 16:54
a list or vector of bytes rather than of boolean bits

**Deleted User** 16:55
Yes, I just did not see those things

**Deleted User** 16:56
but I must say that the way it is described in that spec is way too obsure

**Deleted User** 16:56
What I would do is to write down this

**Deleted User** 16:57
1) in order to build binary merkle tree, we need a piece of data of size 32*2^K bytes

**Deleted User** 16:57
2) this is how we convert any type into such piece of data

**djrtwo** 16:57
goal is to pull it out into it's own spec and make it far more descriptive
-- https://github.com/protolambda/eth2.0-ssz

some preliminary work was done by <@!203220829473996800> but hasn't hit the top of priorities recently :/

**djrtwo** 16:58
yeah, fair

**Deleted User** 16:59
all this complicated description does is tries to describe padding to 32*2^K bytes, in a complicated way 🙂

**Deleted User** 17:00
why can't we just say - here is how we convert any type into string of bytes (serialisation)

**Deleted User** 17:00
here is how we pad string of bytes to any length

**Deleted User** 17:00
here is how we build a merkle tree from a string which is 32*2^K bytes

**djrtwo** 17:01
"here are some basic types we care about, here is how you construct more sophisticated types, this is how you serialize them, and this is how you form them into a binary merkle tree with nice properties wrt the constituent types"

**Deleted User** 17:01
you don't need to describe deserialisation, because it should be obvious how to reverse serialisation

**Deleted User** 17:01
unless you want to dictate the implementation

**Deleted User** 17:02
which the spec should not do

**Deleted User** 17:03
unless, of course, there is a type erasure, but this apparently does not happen here, because there is a schema available during de-serialisation

**Deleted User** 17:03
which is another important fact the spec fails to mention

**Deleted User** 17:05
> "here are some basic types we care about, here is how you construct more sophisticated types, this is how you serialize them, and this is how you form them into a binary merkle tree with nice properties wrt the constituent types"
<@!291925846556540928> if there is more to the "merkleisation" process than just padding, then this exact difference needs to be described, and not the triviality of padding process.

**pipermerriam** 18:01
We tend to need to define the following three things for various parts of the protocol.

1. how we arrive at a `hash` to represent the data
2. how we serialize the data for transmission over the network
3. how we provide "proofs" for subsets of the data.

We can manually define these for each case which is fine, and in some cases, very appropriate.  However, SSZ provides a standard framework that gives us all three of these things already well spec'd.  From my perspective SSZ in this case is a tool that can give us easier specifications, the same way that we've historically leaned on `RLP(...)` to produce binary representations of things, or how the `header.transactions_root` leans on `Trie(<transactions-and-indices-trie>)` .

And it is my expectation that increased use of SSZ in the protocol will reduce overall client complexity and give us a robust single tool in our toolchain that can be used across different types of libraries that interact with different parts of the protocol.

**protolambda** 18:01
> you don't need to describe deserialisation, because it should be obvious how to reverse serialisation
Mixed feelings there. Yes, a good spec would make it easy to infer from serialization. But at the same time the current spec is "not good enough for onboarding". Minimalism vs readability is not easy

**protolambda** 18:03
Also, SSZ is simple, but not a single triangular merkle tree of a byte slice. The generalized indices make it look like it (nice generalization...), but each type defines its own use of a binary tree, which are then just nested.

**protolambda** 18:04
And if it comes to using SSZ for serialization, most of the time you're packing some bytes, integers little endian, and that's about it. Some offsets as well (Idea of Peter, works great) for dynamic types (edit: dynamic-length types). You indeed don't need an SSZ library in most small data type cases, to actually deal with the bytes.

**protolambda** 18:09
Also, no sparse merkle trees in SSZ, yet. There's an issue about it that discusses many options, but none of which are as pure as what's currently in SSZ. And no need for it, until maybe now. If there's a need, comment in the issue, and we can fit in something that also works for you all. (edit: issue = https://github.com/ethereum/eth2.0-specs/issues/1472)

**Deleted User** 18:10
<@!364458974906548225> I understand your intention. However, I do not yet see SSZ as a framework, but merely as a serialisation format, no more, no less. But perhaps I do not have the same context that you do

**Deleted User** 18:14
and until I see how SSZ would be used in the spec for code merkelisation, I should stop arguing and just wait

**protolambda** 18:14
There are 10 libraries and all eth2 clients intend to use it in production soon. It may not be a general-purpose does-everything framework, but it's more than a format at this point. And I think we're happy to fill the gaps to accommodate any kind of integration with eth1(x)

**protolambda** 18:20
I'd say with coordination of a new type or two in the SSZ spec, we can make SSZ do things like code-merkleization well. It's not some external format we have no control over.

**protolambda** 18:22
SSZ has well defined typing, merkle tree structures based on types, and serialization. Which would be good for a spec, and worked for eth2. Just not the types that fit code-merkleization well (yet). They can be compatible

**Deleted User** 18:28
I think I can see how this could work

**protolambda** 18:29
That said, the ssz types (existing types) vitalik proposed to use here are looking ok. But if you see some way to merkleize/serialize it better, there's definitely room for it

**Deleted User** 18:30
Yeah, I think what SSZ is really lacking is a good description 🙂

**Deleted User** 18:31
I think I am starting to understand it now after several tries in the past and arguing with you on Discord

**Deleted User** 18:31
perhaps other people get it quicker than me though

**protolambda** 18:32
Sorry, maybe my fault, but feel free to tag me and discuss as needed, this would be great to get sorted

**Deleted User** 18:33
I would not describe as fault, you were probably too closely involved into designing it

**protolambda** 18:33
I've actually introduced 0 types, and removed 1 (a second special-case hashtreeroot)

**Deleted User** 18:33
perhaps a person who did not design it could describe it better

**Deleted User** 18:33
but I remember all those partials that I never began understanding, what happened to those?

**protolambda** 18:34
No need for them

**protolambda** 18:34
Idea and compatibility is still there

**protolambda** 18:34
And described to some extent in my ssz draft repo

**Deleted User** 18:34
thanks to providence 🙂

**protolambda** 18:39
Anyway, once you're through the minimal ssz spec in the main eth2 specs repo, we can talk about those future options of ssz, if those are of interest now. Most of those don't even require a spec change. They are just abstractions over what's there, for things like light-clients etc. which are not prioritized for phase0


### 2020-09-11

**pipermerriam** 15:31
<@!291925846556540928> <@!203220829473996800> what do you guys think about bountying the extraction of the ssz spec into a stand-alone format along with the creation of more comprehensive documention that is more focused on being accessible to onboarding new people to the format?

**protolambda** 19:41
We've had a bad experience with SSZ bounty in the past. Extensions/new abstracted features are a very niche topic, hiring/bounties are hard enough for more common things. When you bounty something, it needs to be somewhat familiar to others to get good results. Otherwise no submissions, or people get stuck and abandon their work. That said, if it's purely a documentation goal, to onboard rather than to dig deep, it may work fine.


### 2020-09-13

**.vbuterin** 00:38
> all this complicated description does is tries to describe padding to 32*2^K bytes, in a complicated way 🙂

SSZ isn't just that, it also describes how to Merkle-hash compound structures, which code hashing needs because you would also want to have a top-level slice that includes the keccak code hash and some other metadata

**pipermerriam** 01:35
Having a well thought out data structure on top of which you get native merklization is way easier to work with than a trie structure that you put data into in order to get a merkle hash.

**.vbuterin** 08:42
exactly

**Deleted User** 09:02
I have updated by understanding of SSZ and my views are different now

**sky.cactus** 09:08
More positive or more negative?

**Deleted User** 09:37
I just understood where it could be useful to have such scheme. In the cases where you want (for some reasons that also need to be looked into) to construct merkle trees from heterogeneous things, and not only from byte strings. In our example, it is putting metadata somewhere along the code chunks

**Deleted User** 09:40
I did not completely review SSZ merklelisation rules to check whether it introduces any problematic issues for non-opinionated implementations


### 2020-10-09

**s1na** 08:22
Can anyone familiar with SSZ tell me whether empty subtress are compressed in the proof?

**pipermerriam** 15:34
<@203220829473996800> ^

**protolambda** 15:36
SSZ is typed, it depends on what type and proof format you are dealing with. What kind of proof are you trying to construct?

**pipermerriam** 17:18
Partial object with only a subset of a list of objects present.


### 2020-10-11

**.vbuterin** 06:44
they are not compressed; you'd need an outer compression layer to alias the 256 depths of zero-hashes to something shorter

**.vbuterin** 06:44
it's designed with an assumption that everything is being wrapped in snappy or whatever anyway


### 2020-10-12

**s1na** 06:53
ah yeah shouldn't be too hard to do it in the network layer. thanks

**atoulme** 16:22
Are SSZ partials still a thing? Wondering as IIRC they'd be good for providing rollup proofs.


### 2020-10-15

**.vbuterin** 09:34
the spec is basically written and there

**.vbuterin** 09:34
So feel free to use them


### 2020-10-16

**s1na** 14:58
we realized today that the strict version of subroutines where jumps in and out of subroutines are disallowed requires a change in code merkleization like for pushdata. i think adding a metadata field that says which subroutines does the first instruction in the chunk belong to should suffice

**holiman** 16:51
I implemented strict subroutines a while ago, to check if it was feasible. I came to the conclusion that it was, but looking back at it now, I think I'm leaning towards "not worth the effort". It does add a non-insignificant amount of client complexity, and I'm afraid it might bite us later


### 2020-11-06

**hmijail** 06:29
<@!296630428754771968> <@!259648573401071617> these are my current results after the fix: (binary tree, 32-byte hashes)
`32-byte chunks
running total: blocks=101    overhead=110.7%    exec=9092.2K    merklization=19155.2K = 11695.1 K chunks + 7460.1 K hashes    estimated median:14.0

16-byte chunks
running total: blocks=101    overhead=69.7%    exec=9092.2K    merklization=15425.1K = 10566.7 K chunks + 4858.4 K hashes    estimated median:14.0

8-byte chunks
running total: blocks=101    overhead=42.9%    exec=9092.2K    merklization=12995.9K = 9933.4 K chunks + 3062.5 K hashes    estimated median:14.0


4-byte chunks
running total: blocks=101    overhead=26.1%    exec=9092.2K    merklization=11464.7K = 9525.0 K chunks + 1939.7 K hashes    estimated median:14.0

2-byte chunks
running total: blocks=101    overhead=15.4%    exec=9092.2K    merklization=10494.8K = 9249.0 K chunks + 1245.8 K hashes    estimated median:14.0

1-byte chunks
running total: blocks=101    overhead=8.6%    exec=9092.2K    merklization=9871.9K = 9092.2 K chunks + 779.8 K hashes    estimated median:14.0`

**hmijail** 06:45
if no one reports any other problem 😅 , I'll fix the ethresear.ch post

**_drinkcoffee** 08:13
Do the figures allow for needing one byte to indicate the first opcode in the chunk? How is this offset handled for a push32 when the chunk size is less than 32 bytes

**s1na** 10:04
<@!461762841641484302> can I ask which segment that is? I'm confused because I'm getting different results (segments-9090000, binary tree, 32-byte hashes). Also the number of hashes are increasing with the chunk size in the results you shared, but intuitively they should decrease (lower tree depth)
```
1-byte chunks: running total: blocks=1000      overhead=283.3% exec=57093.0K   merklization=218830.7K = 57093.0 K chunks + 161737.7 K hashes           estimated median:23.0
16-byte chunks: running total: blocks=1000      overhead=129.3% exec=57093.0K   merklization=130905.6K = 66553.9 K chunks + 64351.8 K hashes            estimated median:23.0
32-byte chunks: running total: blocks=1000      overhead=116.6% exec=57093.0K   merklization=123666.9K = 73792.6 K chunks + 49874.2 K hashes            estimated median:23.0
64-byte chunks: running total: blocks=1000      overhead=116.6% exec=57093.0K   merklization=123666.9K = 86801.6 K chunks + 36865.2 K hashes            estimated median:23.0
```

**s1na** 10:08
You might notice something curious in my results: proof size for 32-byte chunks and 64-byte is exactly the same. I thought it's coincidence but I ran it for multiple segments and it was always like that. No idea why, I'll have to dig deeper

**s1na** 10:11
sidenote: it's cool to be able to just try all combinations of arity, chunkSize, etc. so easily, thanks for the tool!

**s1na** 10:21
> How is this offset handled for a push32 when the chunk size is less than 32 bytes
I've been setting `offset = chunkSize` for the data-only chunks, but in lower chunk sizes these data chunks will be more prevalent and we might be better off with a different trick (like storing offset only for non-data chunks in metadata)

**hmijail** 11:41
<@!636680106630316033> this is a calculation for hashes in a simple merkle tree, with no consideration for that kind of metadata, since that should be much smaller and dependent on the final format of the data itself.

**hmijail** 11:56
<@!259648573401071617> try importing the module and just using the merklize() function with any random list of chunks, it's really illuminating!

**hmijail** 14:30
(deleted a bunch of messages for clarity)

**hmijail** 14:39
First of all, the segments file 9090000 is one of only 2 in the range 9M-10M with a median >20. The median for that whole range is <15, so I *guess* that there can be some statistical weirdness. 
To avoid this kind of problem I've uploaded to the releases section of the tool an index file with the per-block, per-file and global stats for the range.
Having said that, I'm not sure how much that matters. Still looking into it.

**hmijail** 15:39
I don't understand what has changed in the code to justify the difference, but now both files 9000000 and 9090000 seem to have a minimum overhead of ~110% around chunk size 48 (better than 44 or 52). Chunks smaller than 32 do increasingly terrible. I don't get it! 😩 
I'll push my changes and try taking a fresher look in the morning.

**hmijail** 15:42
I have deleted the overheads table in the Ethresear.ch article and added a couple of warnings.

**_drinkcoffee** 23:51
> <@!636680106630316033> this is a calculation for hashes in a simple merkle tree, with no consideration for that kind of metadata, since that should be much smaller and dependent on the final format of the data itself.
<@!461762841641484302> For small chunk sizes, the metadata would have a big impact. For example, if the chunk size was 4 bytes, then an extra byte to indicate the start of the first opcode adds 25% overhead.


### 2020-11-07

**hmijail** 01:12
But if the chunk is 4 bytes , you wouldn’t need 1 byte of offset. So you first need to decide the bulk of the data. And anyway maybe it’d make sense to send that information in another way - for example, maybe a list of invalid JUMPDESTS, since those should be rare and such a list would compress better? No idea, just a wild thought

**hmijail** 04:35
also, worth mentioning: In the range 9M-10M there are lots of cases of >150K segments (basic blocks) per block; the maximum I've seen is >190K. Adding 1 byte of offset per segment, no matter the chunk size, would therefore be a lot of overhead for the (probably!) rare case of invalid JUMPDESTs.


### 2020-11-08

**hmijail** 04:53
Yet another thing to consider: assuming that the current overhead calculation is working OK, that still leaves the case of using small chunks with small hashes. For example, I've made a sweep of chunk sizes = {1,2,4,8,16,32} and hash sizes = {4,8,16,32} across blocks 9M..9M+10K. 
The minimum overhead is 26% at chunks={4,8}(!) and hash=4 bytes.
The question then would be whether 4 byte hashes would make sense, I guess.

**_drinkcoffee** 05:06
I think using we would need to think long and hard about the possible attack vectors if we used a hash size less than 32 bytes. If a hash collision could be found, then could a malicious node use that to sync different versions of the same contract?

**hmijail** 05:10
No idea, I'm not a cryptographer ;). 
For completeness: 
16-byte hashes have a minimum overhead of 71% at chunk sizes={16,32}.
8-byte hashes have a minimum overhead of 43% at chunk sizes={8,16}

**hmijail** 05:12
I should really be looking into other things, so I will commit some changes to my tool to make this kind of sweeps easier and try to let it be


### 2020-11-09

**s1na** 18:54
> the segments file 9090000 is one of only 2 in the range 9M-10M with a median >20. The median for that whole range is <15, so I guess that there can be some statistical weirdness
I investigated this but came empty handed. Don't see a correlation between median and overhead
[attachment: stats_plot_1.jpeg]


### 2020-11-12

**hykeemwells4386** 02:58
https://uspto.report/TM/88513378/RFA20190717072247/


### 2020-11-14

**.vbuterin** 08:40
Where can I find the latest proposed merklization spec btw?


### 2020-11-16

**s1na** 10:17
<@!273808422753796097> the latest that Alex and me have proposed is here: https://eips.ethereum.org/EIPS/eip-2926
we're trying to fill in the constants (create gas overhead, etc.) now

**.vbuterin** 10:47
Hmm, why are you using the full binary trie spec here? Surely it's overkill for something where keys are inherently sequential and a simple binary tree suffices?

**.vbuterin** 10:48
hmm ok so this is not trying to fit it inside SSZ, it's using various direct byte concatenation tricks

**s1na** 10:50
I have a local branch for a variant with SSZ and would be happy to propose that one too. The reason the default variant uses the binary spec and simple byte concat is to reduce complexity by avoiding to introduce a merkleization and serialization rule

**.vbuterin** 10:51
My instinct would definitely be to favor the SSZ one simply because that moves toward reducing long-run *total* complexity of ethereum

**s1na** 10:52
I can fully understand that. I'll bring up both variants on ACD next time code merkleization is discussed to see what client devs think


### 2020-11-21

**sky.cactus** 06:59
Has anyone thought about merklized execution?

**sky.cactus** 07:02
Purely brainstorming, maybe a silly idea, but the idea would be that one could prove any step of execution with a merkle proof and the entire execution would be represented by a single merkle root.

**lightclient** 07:04
i think this is sort of what arbitrum does

**sky.cactus** 07:04
Heh, I was just typing out that this sort of thing would be useful for Arbitrum.

**sky.cactus** 07:04
I guess I can ask them how they are doing it, I didn't think it was merkle proofs but maybe it is.

**.vbuterin** 08:11
We *kinda* had a version of this before where there were intermediate state roots saved after every tx

**.vbuterin** 08:12
We got rid of that because (i) it increased total state execution times by ~20% because of the extra hashing and (ii) it doesn't actually help much because in the worst case there would be one transaction as big as the block

**.vbuterin** 08:12
But I suppose if there was a version that properly does it at every point of execution that would be interesting

**.vbuterin** 08:12
Would need to watch the overhead though

**.vbuterin** 08:12
And we'd also need to make a standard serialization for memory and stack and callstack


### 2020-11-23

**_shemnon** 15:46
The overhead of Merkle Trie generation is absolutely something to be concerned about.  Right now it is a top performance concern for multiple clients.

**_shemnon** 15:46
If done from a block witness most of the performance issues subside.

**_shemnon** 15:47
(assuming said witness also has an output witness)

**s1na** 15:49
I'm measuring now how much the CREATE costs should be bumped to cover the overhead. For the hexary trie seems to be between 0-60k gas (60k for 24k contract size)

**s1na** 15:52
So you're right, it's significant enough to warrant a cost increase of a few percents


### 2020-11-25

**s1na** 17:19
Posted the performance overhead results here, for MPT and SSZ trees: https://ethereum-magicians.org/t/eip-2926-chunk-based-code-merkleization/4555/13
Not sure if a ~1-2% gas cost bump is worth it?


### 2020-12-01

**.vbuterin** 08:43
> The overhead of Merkle Trie generation is absolutely something to be concerned about.  Right now it is a top performance concern for multiple clients.

**.vbuterin** 08:43
This _really_ surprises me! What are the stats there?

**.vbuterin** 08:45
A simple binary MPT of is 2 hashes per 32 bytes, so ~1/16 hashes per byte, so a 12.5m gas block full of just contract creations (200 gas per byte) would be doing one hash per 3200 gas, which is tiny

**.vbuterin** 08:48
> So you're right, it's significant enough to warrant a cost increase of a few percents

Given how much we have to argue to make even the most necessary gas cost increases happen, surely it's better to just sweep the few percent under the rug? It's not like contract creation is anything remotely like a usable DoS vector

**s1na** 10:48
<@!273808422753796097> At the time I only had data for the hexary trie and was assuming the binary overhead would be more. Seems like the SSZ merkleization overhead is also under 60k gas for a max sized contract which is less than 2% of the 200 gas per byte. My vote would also be to sweep this overhead under the rug

**_shemnon** 15:36
> A simple binary MPT of is 2 hashes per 32 bytes, so ~1/16 hashes per byte, so a 12.5m gas block full of just contract creations (200 gas per byte) would be doing one hash per 3200 gas, which is tiny

It's not the hashing, it's the random disk access of over a billion different trie nodes.  With low latency for both reads and writes.

**pipermerriam** 15:38
<@!403707149043105803> that's an implementation detail.  Your implementation doesn't have to do it so that it uses random disk access right?  That's something that's been shown to be solveable?

**_shemnon** 15:38
It's a problem when you throw "performant" into the mix

**pipermerriam** 15:39
Can you explain what that means?

**pipermerriam** 15:39
Because my understanding is that this is exactly what TurboGeth has demonstrated recently, that there are designs that avoid the random disk access problem

**pipermerriam** 15:44
Also, implementations can store the full code as a binary blob as an optimization.  Help me understand if I'm missing something.

**_shemnon** 15:51
TurboGeths main improvement comes in leaf reads AKA the "flat storage" - most clients are going that direction for a variety of reasons.  It's the need to calculate the trie root after transaction commits that causes the random trie node reads.  TG does some node clustering but doesn't reduce the need to read. Caching potential trie nodes with the inbound TX pool helps but that only works while people gossip all their TXes.

**_shemnon** 15:52
Getting reads _and_ writes fast (microseconds) in a DB is tricky, especially when we are just below terrabyte scale, with people still expecting single box clients.

**_shemnon** 15:54
It's the root node recalculations at the end of the block and keeping it consistent and in a state it can be rolled-back in the event you commit an orphan block that gets missed in hash speed calculations.

**s1na** 15:55
<@!403707149043105803> During contract creation all the chunks should be in memory anyway right? to me it seems that hashing is the main bottleneck for code merkleization

**_shemnon** 15:56
I think we are having conversations about two different merkle tries, sorry.  Wrong chat room.

**_shemnon** 15:56
code is small enough it fits in memory.


### 2020-12-02

**.vbuterin** 01:15
> It's not the hashing, it's the random disk access of over a billion different trie nodes.  With low latency for both reads and writes.

Yeah, implementations definitely should be storing code as a blob exactly as they do today; there's no reason at all to store code chunks the way we store storage slots

**mrsimicsak** 05:48
So I read: https://blog.ethereum.org/2020/11/30/the-1x-files-code-merkleization/ but I don't understand "The Merkle proof needed for Stateless Ethereum is called a ‘witness’, and it attests to a state change by providing all of the unchanged intermediate hashes required to arrive at a new valid state root. "

**mrsimicsak** 05:48
Can someone explain it to me or point me to an explanation?

**mrsimicsak** 05:51
The part I'm struggling with is "...providing all of the unchanged intermediate hashes required to arrive at a new valid state root. "

**roboteddy** 06:06
<@!334899589582946306> take this with a grain of salt since I haven't developed a serious understanding, but: I think the text is saying that the witness needs to include a proof of the state that the transaction reads, *prior* to the transaction having taken effect

**roboteddy** 06:07
e.g. if the call reads pieces of state x, y, z, — then it'll be necessary to show a path through the merkle tree from those values all the way up to the root

**mrsimicsak** 06:15
Ok

**.vbuterin** 06:15
Correct

**.vbuterin** 06:15
The witness is basically all of the pieces of the state that the transaction reads or writes, plus the merkle branches to those pieces

**mrsimicsak** 06:17
Plus a witness of the code that forms the transaction?

**.vbuterin** 06:18
code is part of the state

**mrsimicsak** 06:22
So you start at state A and execute function F and the result is state B. The witness is some proof that B is the correct state given F(A)?

**mrsimicsak** 06:23
In order to be useful the witness must take less storage space than A + F? (Maybe + B?)

**.vbuterin** 06:24
actually you don't need B to be part of the witness

**.vbuterin** 06:24
You don't need to transmit F as F is just part of client code

**.vbuterin** 06:24
A + the merkle branch needs to be smaller than the entire code, but that's always true and by a lot

**mrsimicsak** 06:27
Ok so the code merklization "problem" is what is the most efficient representation of the part of A that is the code for the transaction?

**.vbuterin** 06:27
right, that and the merkle branch

**sky.cactus** 06:29
Don't you need the inverse of the merkle proof of B to validate that the new head block's merkle root is correct?

**.vbuterin** 06:29
no because you can always generate that from B + the pre-state proof

**mrsimicsak** 06:30
Given that the witnessing node needs to execute the code can you simply concat the opcode's (and maybe thier parameters) as you execute and take a hash of that as a proof?

**sky.cactus** 06:30
Does the pre-state proof include storage slots that are being set but not read then?

**.vbuterin** 06:30
Unless there are parts of the block that are written but not read; so for simplicity I think it's best to just count all writes as being reads

**sky.cactus** 06:31
So the pre-state proof will be invalid if the contract tries to write to anything that isn't included in the proof.

**mrsimicsak** 06:45
What happens when F() changes and Fv1(A) != Fv2(A)?

**sky.cactus** 06:56
`F()` is consensus rules?

**.vbuterin** 07:09
> So the pre-state proof will be invalid if the contract tries to write to anything that isn't included in the proof.

**.vbuterin** 07:09
yes

**.vbuterin** 07:09
Both the reads and the writes need to be known to generate the proof

**.vbuterin** 07:09
though for the writes you technically don't need to include the leaves

**.vbuterin** 07:09
F can be modeled as unchanging

**.vbuterin** 07:10
F would only change in practice when there's a hard fork, but if that happens then it would be given to clients weeks in advance


### 2020-12-07

**onqtam** 16:56
Hello,

I recently read the code-merkleization post on the ethereum blog and I have some thoughts: can't we skip code-merkleization by adding 1 new hash to the block header? I propose the following:

- regarding the contract part of the witness: instead of code-merkleization each such witness should include just the chunks of the byte-code (either of size 32, 64, or whatever) along with a (sparse?) bitmap that represents which chunk should go where in the contract when laid out as bytecode in order for it to be executable - as an example if some contract is 340 bytes and the chunking is done on 32-byte boundaries then a possible 11-bit bitmap could look something like 01101011000 and along with it should be passed 5 chunks of 32-bytes of bytecode for the relevant referenced parts of the contract - just like in the case of code-merkleization
- the witness should be comprised of the referenced state merkle proof (+ whatever else is in the witness format - I'm not familiar) + the code-related part which is a bunch of chunks & the placement bitmap for them - as discussed in the point above
- the node that produces the current block executes some transactions in a specific order - it can construct witnesses for each transaction and also hash them and we can produce a merkle trie of those witness hashes (deterministically based on the order of execution) and we can then add a new field in the block header - the witness merkle root for all of the transactions
- light clients would then need to just hash the witness(es) they've received (along with the witness proofs) and compare that to the witness root in the block - this could work for single transactions, parts of the transactions in a block, or even the whole block

**onqtam** 16:57
.
To sum up: everything related to a transaction (state merkle proof, code chunks & bitmap) ends up in a witness. The witnesses for all transactions in a block are hashed and a witness trie is constructed and then it's root is put in the block header by the block producer. Then some client may request the witness for a specific transaction and along with it a witness proof will be sent in order for the root to be validated. With blocks averaging ~200 transactions this merkle proof shouldn't be too big and multiple witnesses for multiple transactions can be sent together with a combined witness proof to validate the root for them.

With the addition of 1 root hash to the beacon block (hard fork...) we can eliminate the need for code merkle proofs by utilizing a bitmap and a witness trie - we might even be able to reduce chunking to 8 bytes if it's more optimal (roaring bitmap? etc... IMHO it could go as low as 1-2 bytes per chunk). Block producers will always be producing witnesses, and so will any other full node - they will produce the same witnesses and reconstruct the witness trie in order to validate the witness root in the beacon block from the proposer.

I think I've read somewhere that adding something related to witnesses to the block headers is being considered but I'm not familiar with that so I decided to write this here. This can reduce witness size quite a bit and might be applied to the state trie as well (even though it's constantly changing - unlike the static contract code) so that merkle proofs for the state aren't necessary - not with a bitmap but perhaps with some uniquely-identifying trie-branching addressing scheme for the state at the time of execution - for example for a tree with 8 children per node `1/3/0/7/3` is a path from the root down to level 5 of the tree => way shorter than providing a bunch of 32-byte merkle proof hashes for a specific piece of data - removing the need to switch to a binary trie for the state to reduce witness size!

**onqtam** 17:10
This might be jibberish - my understanding of ethereum state, light clients and witnesses is probably way off. However, if this does make sense I can post it on ethresear.ch (with better wording and pictures) if that's the right place for this

**howd2333** 19:27
<@709839792308748308> it's shud be a PR


### 2020-12-08

**onqtam** 15:32
There's quite a bit of misunderstanding on my end in what I wrote yesterday regarding the state trie and the granularity of witnesses (for a single transaction (if that's a thing at all..) vs for a whole block) - I'm reading up on everything I didn't fully understand and will make another attempt at this. I don't think a PR against the witness spec is the way to go, so I'll post something here again.

**s1na** 15:32
> I think I've read somewhere that adding something related to witnesses to the block headers is being considered
<@!709839792308748308> yeah a hash of the witness (or access list) might be added to the block header regardless of code merkleization.
Well here you're talking about light clients which have different security assumptions than stateless clients. You might be right that some light clients (depending on their security requirements) might be happy without code merkle proofs if the block has been buried deep enough in the chain.
Stateless clients however validate blocks independently, like a normal client. And there the problem is that without the merkle proofs (only chunks + bitmaps) they can't verify the correctness of the contract bytecode.

**onqtam** 15:34
<@!259648573401071617> I also confused light and stateless clients yesterday - I meant stateless. Will try to come up with something more coherent.

**onqtam** 15:37
<@!259648573401071617> can you point me to any online resource related to adding witnesses (or hashes of witnesses) to blocks?

**s1na** 15:37
<@!709839792308748308> Looking forward to reading it when you come up with something!
It might be difficult to overcome the need for those proofs though. To reduce the hashes sizes Vitalik proposed using polynomial commitments which have constant (and small) proof sizes. That's an interesting direction to explore

**s1na** 15:39
hm can't really think of a resource on that. I remember it only being discussed on some calls? top of my head the reason for adding a hash is to have a canonical version of the witness and to make it harder for clients to serve incomplete or too large witnesses


### 2020-12-09

**mrsimicsak** 01:58
What benefit does breaking the contract code into chunks provide over logging the bytecodes executed and taking a hash of the log as proof?

**sky.cactus** 02:10
In a stateless world, a user will need to provide all of the inputs necessary for any state transitions, which includes the code being executed.

**sky.cactus** 02:13
The contract input needs to be validated against the state root, and we want to minimize the amount of data required to be supplied.

**sky.cactus** 02:13
By merklizing the code, one can submit *only* the bits that they actually need rather than having to supply the entire contract.

**sky.cactus** 02:14
For example, if you just call one function that reads a single storage variable then you don't need the whole contract, you just need a little sliver of it.

**mrsimicsak** 04:54
Ah, so the user needs a way to prove that the code they are submitting is actually part of the contract

**mrsimicsak** 05:00
Hmn, how branchy is contract code on average?

**sky.cactus** 05:03
I believe code materialization doesn't try to do flow analysis.  It just does a dumb chunking.  It is believed this is "good enough".

**mrsimicsak** 05:03
If you assume that contract code is mostly instructions that don't branch the code could be broken up into chunks that end with a branch instruction and do the merklization on those chunks

**gichiba** 05:09
flow analysis was discussed and I think (maybe?) tested a little bit by the TeamX folks, but the general sense is that it does not offer witness size reduction proportional to the additional complexity of implementation

**sky.cactus** 05:09
Doing any kind of code analysis adds a lot of complexity which comes with high engineering cost and increased risk of consensus failure.

**gichiba** 05:10
diminishing returns on engineering effort

**mrsimicsak** 05:18
I can definitely see how doing code analysis adds complexity and risk of consensus failure, it just seems like there should be some simple rule that works better than simple chunks. I can see how it would be one of those deceptively simple at first glance, turns out to be nearly impossible on closer examination things

**mrsimicsak** 05:19
Does anybody have a link to TeamX's work? I'd be interested in seeing what approaches they looked at and what the pitfalls are

**mrsimicsak** 05:27
Has there been any consideration of allowing the chunk sizes to be different contract to contract?

**mrsimicsak** 05:30
A fixed chunks seems both almost impossible to change later and something that might end up being a bottleneck later

**.vbuterin** 06:08
> Hmn, how branchy is contract code on average?

My understanding is that it's pretty branchy, an average execution touches code in like 6 places

**.vbuterin** 06:08
(that's "mental recollection of a ballpark estimate", not statistical analysis)

**.vbuterin** 06:08
This is a big part of why I've been proposing Kate commitments to code as an option alongside (or even as an outright alternative to) the Merkle branches

**s1na** 10:19
This is based on a few number of mainnet blocks, so not representive, but it seems like most basic blocks (chunks ending with a branch) are fairly small. From here I see two options:
1. Merkleize those small chunks -> height of the tree and therefore proof hashes go up. This is why Horacio suggested truncating hashes when using small chunk sizes
2. You merge those small chunks to get bigger ones (in my experiment I merged until they're at least 32 bytes) -> it becomes much more similar to fix-sized chunking and the result I had (again based on 50 blocks or so) is that in this case there's not much of a difference between basic block vs fix-sized

**s1na** 10:21
the write-up is here: https://ethresear.ch/t/optimal-chunking-size-for-code-merklization/8185
they used turbo-geth to generate data: https://github.com/ledgerwatch/turbo-geth/pull/1320/files
and here's their analysis tool: https://github.com/ConsenSys/code_merklization_of_traces

**pipermerriam** 15:30
cc <@!296630428754771968> who's done at least some investigation into using Kate committments for contract code


### 2021-03-24

**pipermerriam** 17:19
This channel seems like it could be archived since development has shifted towards Verkle stuff.

**.vbuterin** 21:44
Sounds good to me!

**.vbuterin** 21:44
BTW we should have a more active discussion in how storage and code and account objects should be converted into Verkle tree keys

**.vbuterin** 21:45
I'm strongly in favor of mapping everything into a single tree if at all possible, or if we have to have a two-layer structure, have just a two-layer structure, don't have this weird "header in the middle"

**pipermerriam** 21:45
Agreed, unifying it *all* into a single layer structure sounds ideal, especially from my vantage point looking at things from a distributed storage network angle.

**pipermerriam** 21:46
By all I mean accounts, storage, and *maybe* the code trie.

**.vbuterin** 21:46
I say *definitely* the code trie

**pipermerriam** 21:46
I only say maybe because I haven't thought about it much so I was assuming there might be dragons hiding there.

**.vbuterin** 21:47
hmm the only dragon I can think of is that if we use the wrong map-to-key function then witnesses for N code chunks might be like 96 * N + 48 instead of just 48

**.vbuterin** 21:47
But that's easy to avoid

**.vbuterin** 21:48
The main sacrifice with a single layer that I see is that it would require either generalized branch nodes (like the current hexary tree has), or a restricted version of branch node that goes up to multiples of 32 bytes

**pipermerriam** 21:48
Yeah, code chunks should be able to be normalized/compressed using high level understanding of what the data represents, rather than naive 1:1 mapping of the trie keys/data

**.vbuterin** 21:49
Oh I don't even mean that; I think a naive `chunks[i] = code[31*i: 31*(i+1)]`  is totally fine

**.vbuterin** 21:49
We just want to avoid `chunks[hash(i)] = code[31*i: 31*(i+1)]`

**.vbuterin** 21:50
Oh sorry, add in 5 bits for "where does the pushdata end"

**pipermerriam** 21:50
a key scheme that allows for code chunks to be stored contiguously in the trie?

**.vbuterin** 21:50
right

**.vbuterin** 21:51
Basically, the desiderata for a key scheme are:

* Unexploitability for accounts (can't force an account to have a length-N branch without 256**N work)
* Unexploitability for storage keys
* Contiguous code storage

**.vbuterin** 21:51
And I think we can have all that....

**pipermerriam** 21:51
so something like the first chunk being at `hash(epoch | account | "code")` and subsequent chunks being at `hash(epoch | account | "code") + i`?

**pipermerriam** 21:52
maybe less confusing, first chunk is at `hash(<something-that-gives-us-a-random-unique-starting-point>)` and subsequent chunks being at `<first-chunk-key> + i`

**.vbuterin** 21:53
yeah I think that can work

**pipermerriam** 21:54
My intuition is that total number of chunks is limited enough that it allows for that contiguous address space without any meaningful increase in collision likelihood


### 2021-03-25

**s1na** 09:45
nothing against archiving this channel. just wanted to say <@!425343240212971521> and I are almost done with ssz-based code merkleization in geth and will soon have longer-range data on that

**pipermerriam** 14:26
<@!259648573401071617> current leading idea is to unify *everything* into a single Verkle trie, including the individual code chunks: https://notes.ethereum.org/@vbuterin/verkle_tree_structure

**pipermerriam** 14:26
So I *think* it is reasonable to expect code merklization to get swept up under the Verkle Trie migration

**.vbuterin** 21:39
https://ethereum-magicians.org/t/proposed-verkle-tree-scheme-for-ethereum-state/5805

**.vbuterin** 21:39
This is the new link btw


### 2021-03-26

**pipermerriam** 00:15
I'm moving this into graveyard and making a Verkle channel.  That way this channel stays easier to dig back up old info on what we've already done with merklization.

