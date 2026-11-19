# #evmmax

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2024-10-16

**chfast** 13:04
It's a thing now

**funnygiulio** 19:57
<a:tbh_spin:1071439214912221184>


### 2024-10-17

**.vbuterin** 05:11
yay!

**rodiazet** 22:48
Hi


### 2024-10-22

**oniblend** 00:10
madmax:)


### 2024-10-23

**lightclient** 16:51
wdym?


### 2024-10-28

**kevaundray** 20:45
<@425279588009246720> or <@427903869226582018>  when you have the time, I had some questions after reading the eip :

- What were the current blockers with evmmax?

-  Is there somewhere I can read to see what gas pricing would roughly look like for something like the bls precompiles with evmmax?

- EIP says "Gas models assume a rate of 1 gas per 25ns of execution time." -- I don't think 25ns makes sense since there is no standardized hardware for gas costs. Can this not be measured based off of the price of another instruction?

- Since these are instructions for the modular arithmetic and not curve operations, what would be the plan to re-deploy the bls12/bn254 precompiles in client software?

One concern I have here, is that if it is contract bytecode, then it would need to be the same across all clients, which seems like a net negative from what we have now where different people(gnark, blst and cloudflare) have implemented the precompiles in different ways and they have been independently refactored/optimized over time without needing all clients to agree. 

- Was there consideration to allow something like : `addN(modulus, [n1, n2, n3], [n4, n5, n6])` This would just return `[n1 + n4, n2+n5, n3+n6]` -- This could initially be priced the same as doing 3 separate additions with the same precompile. 

- Out of curiosity, what was the rationale for not including something like INVMODX?

- I'm not sure I understand the memory model -- can you say when I would need to call STOREX/LOADX? 

I'm thinking of the case where I have a point which is two integers (x,y) and I want to do a scalar mul, then perhaps put the result into an array in my function, then do another scalar mul -- Ideally this never takes my point out of the montgomery domain

**kevaundray** 21:17
-----------------------------------------------------------

On numbers for the bls precompile, just to get a rough idea of the savings if any for the two basic bls12-381 opcodes assuming the gas cost model:

If we say that 1 gas per 25ns on some hardware is a reasonable benchmark.

Then we say that a field multiplication costs 25ns for bls12-381. (I think the average might be closer to 40-50ns when considering devices on the lower end of the spectrum)

Then we say a group addition costs roughly 20 field multiplications -- I just rounded up the numbers from: https://hyperelliptic.org/EFD/g1p/auto-shortw-jacobian-3.html#addition-add-2007-bl

Then a G1Add would cost 20 gas. In the 2537 EIP, it currently costs 500, so I think something is off here.

For scalar mul, assuming GLV with double and add. The scalar length due to GLV would be 128 bits, so there are 128 group doublings, and on average 64 additions. So thats 192 group additions, which would cost 3840 gas. 

We also need to do a subgroup check here, which boils down to doing 2 scalar multiplications with a 64 bit integer that has hamming weight 6. This means we are doing 128 doublings and 12 additions, which is roughly 140 group additions, so that would cost 2800 gas. In total G1Mul would cost 6640 Gas. Compared to 2537 which has it at 12,000 GAS

**kevaundray** 21:46
For completeness; If we use Mamy's suggested repricing, then G1Add is still better with EVMMAX, but slower for G1MUL.

I think it might make sense to wait for the bls12-381 precompile gas price to ossify, though I think in either case it would be surprising to me if we conclude that G1Add for EVMMAX should cost less than 100 GAS for example
[attachment: Screenshot_2024-10-28_at_21.22.20.png]


### 2024-10-29

**jwasinger** 03:32
Hi <@427491045308235776> , Axic is not active on this project atm.  <@450651770243252225> <@425274498732916736> and myself have been contributing in recent times.

I'm guessing you were looking at eip-6690?  there is a new draft EIP [here](https://hackmd.io/ouxz-L0ASGehx2z6EgHGTw).  In short, the changes are:
* change the opcode format to perform the same operation on multiple values with a stride/skip factor (making it possible to implement and price arithmetic opcodes based on the use of SIMD).
* support power-of-two moduli.

**jwasinger** 03:43
> Is there somewhere I can read to see what gas pricing would roughly look like for something like the bls precompiles with evmmax?

I put together implementation of g1/g2 ecmul (without conversion back to affine coords), and compared them to corresponding benchmarks of the 2bit windowed ecmul impl from gnark here:

https://hackmd.io/QzHNML0YTYGy_djuAEl5Vg?view

keeping the implementation of the arithmetic constant, I think that the performance/gas ratio should somewhat hold if the implementation used glv (in fact, it should be better for EVM because less looping + ability to coallesce doublings means that non-arithmetic/control-flow EVM overhead is reduced).

**jwasinger** 03:45
> EIP says "Gas models assume a rate of 1 gas per 25ns of execution time." -- I don't think 25ns makes sense since there is no standardized hardware for gas costs. Can this not be measured based off of the price of another instruction?

It was based off the performance of geth's ecrecover on a laptop with a weak mobile cpu that I was using at the time 😆.  nonetheless I think the previous cost models from 6690/7747 would still hold, based on benchmarks I've done more recently.  But you're right that choosing a specific target rate is not correct here.

**jwasinger** 03:47
> Since these are instructions for the modular arithmetic and not curve operations, what would be the plan to re-deploy the bls12/bn254 precompiles in client software?

Not sure what you mean here.  I don't think that we (geth) would be reimplementing already-deployed precompiles using EVM bytecode if evmmax goes live.  at least not immediately.

**jwasinger** 03:55
> Was there consideration to allow something like : `addN(modulus, [n1, n2, n3], [n4, n5, n6])` This would just return `[n1 + n4, n2+n5, n3+n6]` -- This could initially be priced the same as doing 3 separate additions with the same precompile.

Yup!  Basically this with a stride/skip factor is what we want to add.

**jwasinger** 04:09
> Out of curiosity, what was the rationale for not including something like INVMODX?

I think that so far, I'm not aware of a use-case that is really hamstrung by the lack of native inverse.  So far, we have just implemented inverse via fermat/exponentation.  for bls12381, the addchain uses about 450 multiplications+squarings with 25 allocated virtual registers (field elements).

We can also batch multiple inverses for little added overhead vs a single inverse.

That being said, we have to consider with Verkle that minimizing code-size will become very important.  so, the next cheapest alternative is using the modexp precompile (idk how much this would cost for bls12381, but I would imagine several thousand gas).

**rodiazet** 08:11
For the record. I shared our doc from first half of this year with some summary and our feedback. https://discord.com/channels/595666850260713488/800773302213279784/1295726333971791932

**rodiazet** 08:21
Right. We started implementing existing precompiles to verify what else is needed to add/change in the EVMMAX spec. We plan to focus on poseidon hash function too as a case which could potentially implemented in EVM (EVMMAX) but after devcon. We do not plan to convince clients to change their implementations of precompiles. But other idea was to use EMVMAX as a reference implementation of existing and future precompiles if it will be still a case. Even we can potentially consider  implementing a transpiler which translates EVMMAX to high level language (Go, C++ or rust i.e) and this can be used as precompile implementation in a client + probably some optimisation tweaks depending on how advanced the tool is.

**rodiazet** 08:26
Personally I think the main reason for EVMMAX is to get rid of adding new precompiles process which is difficult to coordinate between different libraries. Good example is current bls discussion.

**chfast** 08:33
I think SIMD part should not go in the first round because we will not know how much it helps if any.

**kevaundray** 11:16
Yep I was looking at the EIP and not the hackmd, will take a look

**kevaundray** 11:20
> Not sure what you mean here.  I don't think that we (geth) would be reimplementing already-deployed precompiles using EVM bytecode if evmmax goes live.  at least not immediately.

So for EVMMAX, it is not a goal to replace the existing precompiles?

**jwasinger** 11:21
yeah I'd say that's correct

**kevaundray** 11:22
For inversion, I was thinking mostly in terms of curve operations; ie converting to affine form -- is the idea here that everyone who needs it, would reimplement it in their contract?

**kevaundray** 11:22
Okay this was my wrong assumption; what's the goal of EVMMAX?

**jwasinger** 11:22
yes, or use the modexp precompile

**kevaundray** 11:28
SIMD

**kevaundray** 11:34
Implement Poseidon using EVMMAX

**kevaundray** 11:50
Blockers for EVMMAX

**kevaundray** 12:04
Possible users of EVMMAX


### 2024-10-31

**jwasinger** 04:18
https://github.com/a16z/vectorized-fields - potentially interesting:  library that implements vectorized operations over bn254 field using avx512

**jwasinger** 04:27
https://hal.science/hal-02552673/document - another interesting resource I found a few weeks ago:  the relevant example from this is the pseudocode for implementing modular multiplication where the chosen modulus is a 50 bit prime.

**kevaundray** 07:19
Avx512

**kevaundray** 08:42
EVMMAX implementations


### 2024-11-03

**kevaundray** 08:22
Why is allocation count needed?

**kevaundray** 09:07
Opstore possibly has redundant argument

**kevaundray** 09:09
simd style ops - preventing clobbering

**kevaundray** 11:04
Basic modular arithmetic API


### 2024-11-04

**jwasinger** 07:39
Suggestion to make `LOADX`/`STOREX` take modulus ID as a parameter

**jwasinger** 07:54
Suggestion to add `EXP` opcode

**kevaundray** 22:46
Why does evmmax require eof?


### 2024-11-05

**rodiazet** 10:02
Do we have any plan for the sync we wanna have in Thailand?

**kevaundray** 10:16
Syncing in Thailand

**rodiazet** 10:27
Just mentioning. There is also a topic of extending EVMMAX instruction set with opcodes helping with control flow. Like i.e. `IS_ZEROX` or `EQX`. But this can be discussed when we have more working examples IMO.

**kevaundray** 10:40
Extending EVMMAX instructions


### 2024-11-07

**oniblend** 19:36
Legend!


### 2024-11-11

**rodiazet** 04:30
Evmmax session workshop now in Breakout room 2

**jwasinger** 07:01
😐

**jwasinger** 07:01
whoops

**jwasinger** 07:16
<@450651770243252225> any highlights from this?

**rodiazet** 07:37
https://notes.ethereum.org/@ipsilon/evmmax-breakout-2024

**rodiazet** 07:39
Alex took notes


### 2024-11-19

**jchance** 02:54
i think the argument that some moduluses (moduli?) could _maybe_ be used for DOS is interesting. Maybe it's worth whitelisting some primes to start, then doing research and removing the whitelist in a future hard fork?

things this eip is useful for:
- reducing the cost of existing STARK verifiers
- reducing the cost of arithmetization friendly hash functions
- reducing the favoritism toward ECC (especially as we approach quantum supremacy)
- reducing the need for future precompiles
- allowing experimentation with more powerful cryptographic systems onchain with reasonable gas costs (this is a large blocker for PSE)
- kills demand for server based compression into alt_bn128/bls based proofs

this is super exciting for me because as we roll new implementations of arguments of knowledge/asymmetric encryption/streaming proofs/etc. we can stick them onchain immediately

It also unlocks more bespoke cryptography for smart contracts/dapps and (hopefully) pushes us away from dependence on circom

**kevaundray** 04:40
EVMMAX utility - chance

**kevaundray** 04:50
Dos vector l for certain moduli

**kevaundray** 05:16
Meeting cadence

**kevaundray** 06:37
Delegation of responsibility

**kevaundray** 07:02
Montgomery vs Barrett

**kevaundray** 07:13
Max modulus

**kevaundray** 07:15
Should evmmax memory be separate from evm memory?


### 2024-11-25

**pdobacz** 09:51
Some rough notes from the PSE-EVMMAX meeting on 15th Nov (note that's before most of the recent threads here) https://notes.ethereum.org/@ipsilon/rk0GN34fye


### 2024-11-26

**frangio_** 13:11
assembler


### 2024-12-02

**pdobacz** 14:21
The upcoming EVMMAX implementers call (Thu Dec 5th 12.00pm UTC) https://github.com/ethereum/pm/issues/1204


### 2024-12-03

**jwasinger** 15:15
Hey all, I took the liberty to update EIP 6690 based on the draft spec I posted over a month ago:  https://eips.ethereum.org/EIPS/eip-6690 .  I added a provisional cost model based on the implementation in Geth and pricing against the performance of the ecrecover precompile on my M2 macbook pro.

  The full Geth implementation is here:  https://github.com/ethereum/go-ethereum/pull/30840 .

I think that this is a good base to start implementing various crypto operations as EVM contracts using EVMMAX.

**jwasinger** 15:16
There are no state tests for this yet.  But the arithmetic library I wrote has a test and benchmark suite.

**jwasinger** 15:40
I should also note that the current implementation of 6690 exists standalone from EOF.   EOF has not yet been fully merged in the Geth codebase.


### 2024-12-05

**kevaundray** 11:56
EVMMAX call in 5 minutes: https://github.com/ethereum/pm/issues/1204

**kevaundray** 13:22
EVMMAX Implementers call

**lu_pinto** 14:11
<@427903869226582018> quick search yield this interesting benchmark between JNI and FFI: https://github.com/Glavo/java-ffi-benchmark?tab=readme-ov-file

I think the closest to our use case for ADDMODX, ... is the NoopBenchmark (performances are pretty comparable) as we are providing slot indices in EVMMAX memory for computation correct? Not sure if trivial call would be applicable to this case, maybe so since it's only arithmetics.

does EVMMAX, currently for ADDMODX and so on, store the result in an EVMMAX memory slot? if that's the case then the most costly would be STOREX and LOADX of the entire lot because you need to convert from foreign memory and currently our EVM stack implementation works with an object allocated on the heap containing a byte array (this is yet another object on the heap). For that, benchmark C String to Java String looks the most interesting but I think we should measure it ourselves because in a byte[] we have direct access to the length and it will be faster than searching for the NULL byte.

<@427903869226582018>  do you have any throughput numbers for Go? What's the throughput you were after. Maybe we could compare

PS: another note is that this project is still in preview, so not stable yet

**jwasinger** 15:49
> are providing slot indices in EVMMAX memory for computation correct?

Yeah, we are providing 7 bytes of input per `ADDMODX`/`SUBMODX`/`MULMODX`.

**jwasinger** 15:50
> does EVMMAX, currently for ADDMODX and so on, store the result in an EVMMAX memory slot?

Yeah, this is correct.

**jwasinger** 16:00
> do you have any throughput numbers for Go? What's the throughput you were after. Maybe we could compare

<@1252939266871263294> I have Go benchmarks of the arithmetic implementation here: https://github.com/jwasinger/evmmax-arith .


I have a set of self-contained benchmarks (executable EVM bytecodes):  these perform many invocations of `ADDMODX`/`SUBMODX`/`MULMODX` such that the overhead of startup is amortized.  I estimate interpreter loop overhead from these.  However, they are not updated for the latest version of EIP 6690.  I can update and post them here.

**jwasinger** 16:06
So a good measure of the FFI overhead would be to measure a method that takes a single `uint64` parameter and returns an error flag.  related:  It might be worth it to implement a C-EVMMAX library and have clients like Besu/Nethermind call into this library for speed reasons if the FFI overhead can be made low enough?

**jwasinger** 16:11
but <@1252939266871263294> to respond to the benchmarks you posted:  I think anything from the JNI/Panama categories on that graph is pretty good!

On my m2 macbook pro, Geth ecrecover precompile runs at ~65 mgas / sec which converts to ~16 ns / gas.  The JNI benchmarks you posted show ~3 ns of overhead per invocation, which seems pretty acceptable to me (obv it's not apple-to-apples.  we are not comparing benchmarks from the same machine.  but from a glance it seems like it could be okay)


### 2024-12-07

**kevaundray** 13:55
<@1252939266871263294> and Amir, I would advise to use Java’s/Javascript’s big integer library to start with because the API doesn’t change between that and having an optimised ffi library.

Whereas the ffi library will probably take more time, and the main benefit we get from it versus just using big integer initially is that we have more accurate benchmarking/gas numbers.

Another benefit of doing the big integer approach is that it allows better parallelism of work. If we get a big integer implementation using the programming languages native types, then someone else can work on the ffi implementation while another person works on the evm part

**kevaundray** 13:56
Sorry forgot to create a 🧵


### 2024-12-09

**lu_pinto** 16:37
@lu-pinto and Amir, I would advise to


### 2025-01-02

**kevaundray** 10:27
Defaulting to cancelling the meeting this week, unless there is demand

**poojaranjan** 12:04
~~If there a specific date for which we want to move the meeting, let me know else, will keep Feb 27, 2025.~~

**poojaranjan** 12:05
Also, removed from today's Protocol calendar.

**poojaranjan** 12:09
The next EVMMAX meeting will be on **January 30, 2025 at 12:00 UTC** keeping once in 4 weeks cadence.


### 2025-01-07

**pdobacz** 11:00
EVMMAX mentioned in the context of post-quantum signature scheme (FALCON)

> Adding Falcon as the Ethereum transaction signature in this scenario means coding a Falcon verifier contract that is responsible for verifying the validity of User Operation objects before they are executed by the Entry Point contract.
> Now, this may sound like all sunshine and rainbows, but there is at least one substantial underlying issue. Coding Falcon in Solidity might not be the best experience (and it’s probably quite gas-costly). On top of that, there are even nastier problems, such as the fact that Falcon deals with 13-bit numbers, while Solidity only supports U256. The latter is the kind of issue that could be addressed by adding SIMD and EVMMAX to the EVM.

thread: https://ethresear.ch/t/so-you-wanna-post-quantum-ethereum-transaction-signature/21291

Should we start thinking about including in our use-cases short-list?


### 2025-01-08

**rjected** 15:26
Maybe a dumb q, but are the evmmax extensions not a set of precompiles for gas reasons? ie using the registers end up significantly reducing cost?

**kevaundray** 17:48
Precompiles vs instructions


### 2025-01-24

**kevaundray** 19:36
Last call's action items


### 2025-01-30

**jwasinger** 02:18
I will have to skip the call tomorrow.  But will catch up via the recording.

**kevaundray** 11:13
Call in ~57 minutes

https://github.com/ethereum/pm/issues/1208

**poojaranjan** 11:36
Join Zoom Meeting
https://us02web.zoom.us/j/87248830555?pwd=Wx0XiFWUyaIQEin40h1tL63liZjQXV.1

Meeting ID: 872 4883 0555
Passcode: 132266

**rodiazet** 12:04
EIP-6690 in EVMONE
https://github.com/ethereum/evmone/pull/1120

**poojaranjan** 12:38
**EVMMAX Implementers Call 2**
https://www.youtube.com/live/_154EOcZLu4

**pdobacz** 13:13
Possibly relevant topic to track for use-cases, posting for visibility https://ethresear.ch/t/poqeth-efficient-post-quantum-signature-verification-on-ethereum/21554


### 2025-02-04

**rodiazet** 11:22
<@375430922692198411> May I ask you to share a link to your implementation of Poseidon Hash in solidity? I remember that you shared it but cannot find it now.

**jchance** 15:49
poseidon solidity


### 2025-02-13

**rodiazet** 10:57
<@375430922692198411> regarding proof verification using poseidon hash function (for binary tree). How many posiedon hash calls you need to verify? Do you have ny test cases I could use?


### 2025-02-20

**jchance** 22:57
poseidon proof verification


### 2025-02-26

**poojaranjan** 21:36
**EVMMAX Implementers Call 3**
Meeting Info: Feb 27, 2025, 12:00 UTC
Agenda: https://github.com/ethereum/pm/issues/1270


### 2025-02-27

**kevaundray** 11:52
Call in 8 minutes!

**poojaranjan** 17:03
**EVMMAX Implementers Call 3**
https://youtu.be/vHsi7QObtP4


### 2025-03-12

**chfast** 10:29
<@427491045308235776> Do you want to review this inversion implementation in evmone? https://github.com/ethereum/evmone/pull/1142


### 2025-03-20

**pdobacz** 06:37
https://github.com/ethereum/pm/issues/1351 says call today, but calendar says 27th. I also thought we were having it every 4 weeks

**kevaundray** 07:16
Call today?


### 2025-03-27

**poojaranjan** 10:46
**EVMMAX Implementers Call 4, March 27, 2025**
Date and time : March 27, 2025, 12:00 UTC
Agenda: https://github.com/ethereum/pm/issues/1351

**kevaundray** 11:56
Call in ~ 5minutes!

Zoom link: https://us02web.zoom.us/j/87248830555?pwd=Wx0XiFWUyaIQEin40h1tL63liZjQXV.1

**poojaranjan** 12:47
**EVMMAX Implementers Call 4**
https://youtu.be/OBK0o8GKXlo


### 2025-04-02

**rodiazet** 09:19
<@427491045308235776> May I ask you to remind me what are the task to do after last two calls? I cannot find that anywhere.

**kevaundray** 09:44
Tasks for EVMMAX


### 2025-04-06

**greystroke** 23:57
Where is a good summary of what EVMMAX is?


### 2025-04-07

**pdobacz** 08:04
Devcon SEA talk provides a good summary https://www.youtube.com/watch?v=4mGDMCdlzz4. 

If you're after a more dry take, there's also the main EVMMAX EIP being worked on: https://eips.ethereum.org/EIPS/eip-6690


### 2025-04-24

**kevaundray** 11:55
Call in 5 minutes

Zoom link:

https://ethereumfoundation.zoom.us/j/88182008145?pwd=i3hT4bu5kitNACvN0Ulp0GL0x8qndP.1

**kevaundray** 12:39
Action Items

**poojaranjan** 13:35
**EVMMAX Implementers Call 5**
https://youtu.be/BZvVA17uNdA


### 2025-04-28

**kevaundray** 17:06
Hi all, 

Given the recent EOF decision, EVMMAX calls will be cancelled.

<@450651770243252225> will be happy to provide assistance on adapting EVMMAX to legacy smart contracts.

<@642887713246150666> can we stop the ongoing schedule for this?

**poojaranjan** 17:39
Removed from Protocol Calendar!


### 2026-06-30


### 2026-08-03

