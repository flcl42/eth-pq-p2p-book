# #cryptography

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2021-01-18

**sky.cactus** 17:08
Current situation:
* Core devs do not have the cryptography background to review and/or fix bugs post-release for BLS stuff.
* BLS is desired/needed for a number of different highly desirable use cases on Ethereum, and alternatives available are less secure or don't work.

**sky.cactus** 17:09
(please correct me if above is wrong)

**sky.cactus** 17:11
Open question: How do we get core devs to be more confident that either there will be *no* bugs in any of the client implementations or that if there are bugs they will get fixed quickly.  Core dev confidence + need of BLS in the community must be perceived as greater than the risk of bugs in BLS (chain split).

**timbeiko** 17:11
Yes. I personally would like to see the second point expanded. What I got from the call was:
1. Interop with Eth2. AIUI, this doesn't matter until the merge. 
2. Interop with other chains (e.g. Celo). 
3. Improving the security of current ZK apps (h/t <@!539495253418180618>)
4. Enabling new ZK apps (but it seems like BLS isn't the only option here).

**timbeiko** 17:12
Also, yes, what is the contigency plan if something breaks on the major implementation.

**sky.cactus** 17:13
Perhaps it would help to put together a more concrete list of what BLS brings to the table for Ethereum?  Rather than trying to increase core dev confidence we can focus on increasing the perception of value-add to Ethereum (such that it outweighs the fear)?

**sky.cactus** 17:14
What specific apps have reduced security on mainnet?  What specific applications need BLS?  What other options are available to either of those sets of apps and what are the tradeoffs they are making by choosing a different primitive?

**sky.cactus** 17:14
Or, on the flip side, maybe we'll realize that we don't really need BLS that badly after all.

**ralexstokes** 17:16
to elaborate on the above, the current elliptic curve precompile we have for altbn256 is known to suffer some attack reducing its security level below 128 bits (generally accepted by cryptographers as "secure")

**ralexstokes** 17:16
so ideally we can deploy a curve that meets this threshold, e.g. BLS12-381

**sky.cactus** 17:17
Is there a simpler curve (one easier for core devs to audit themselves, or something with more battle tested libraries available) that meets those requirements?

**ralexstokes** 17:17
i don't think it works like that

**prestwich** 17:23
<@!552133098075193354> even before the merge there are some cool tricks to allow group ownership of eth2 staking rewards via smart contract. these are very unlikely to be built tho

**benjaminion** 17:24
The security level of BLS12-381 is estimated to be somewhere between 117 and 120 bits: https://hackmd.io/@benjaminion/bls12-381#Security-level

**ralexstokes** 17:25
ah so 128 is a magic number 🙂

**ralexstokes** 17:25
either way, from what i understand, altbn256 fails to meet the "considered secure by cryptographers" standard

**ralexstokes** 17:25
bls12-381 does meet the standard

**benjaminion** 17:26
"mostly psychological" 😀

**djrtwo** 17:29
>  Interop with Eth2. AIUI, this doesn't matter until the merge. 
deeper than "interop", bls is a native curve to ethereum at this point so elevating it to a first class citizen in the EVM will open up many use cases around validators and accounts in general. A ton of ETH is secured and controlled by BLS so not being able to interact with this curve in the EVM will be restrictive
^ not a terribly concrete argument...

Also of note: there are many BLS libs used in production today and the most performant (blst) is undergoing extensive formal verification. I would argue for not reinventing the wheel and re-using this libs as much as possible in any EVM exposed functionality

**sky.cactus** 17:31
> bls is a native curve to ethereum
You mean for ETH2 specifically, or is it somewhere in ETH1 as well right now?

**djrtwo** 17:34
eth2 specifically
I consider eth2 the be the PoS consensus bootstrapped for Ethereum (eth1), so consider it native at this point. But... don't mean to squabble over semantics

Assuming eth2 is to be the PoS consensus for Ethereum in the relative near future, BLS becomes a pretty native curve to the stack. Exposing it to the EVM/user-layer is very natural. (1) it will open up many use cases simply related to the fact that a ton of ETH is secured/controlled by BLS and (2) there are many robust implementations so we don't need to re-invent the wheel by rewriting the crypto libs

**timbeiko** 17:48
> deeper than "interop", bls is a native curve to ethereum at this point so elevating it to a first class citizen in the EVM will open up many use cases around validators and accounts in general.

This reveals the limit of my knowledge about the inner workings of clients, but does the precompile vs. evm384 make a difference to how "first class" of a citizen BLS is?

**timbeiko** 17:49
> Also of note: there are many BLS libs used in production today and the most performant (blst) is undergoing extensive formal verification. I would argue for not reinventing the wheel and re-using this libs
I think the tradeoff here is we _could_ have all clients use the same library, which would reduce consensus failure risks, but it does lead us away from the "multiple implementations" ethos.

**timbeiko** 17:49
Do eth2 clients use multiple BLS libraries?

**sky.cactus** 17:54
To me it feels like we should be targeting native BLS long term, since we need native BLS for The Merge anyway.  Building something that lets people implement BLS in the EVM doesn't solve The Merge problem, which will still need BLS in the protocol.

**jgm** 17:54
There are multiple implementations available, not sure who uses what but Herumi used to be used a fair bit separate to BLST.  Not sure about the python/javascript libraries, they may be independent implementations.

**sky.cactus** 17:55
My **feeling** or the matter is that this is really a question of "when BLS precompile" more than "precompile vs 384".

**holiman** 17:56
Perhaps not terribly concrete, but thanks for the perspective.

**jgm** 17:57
Some of the question of single vs multiple implementations comes down to the amount it is used.  Ethereum 2 is BLS-heavy, so all client implementations will gravitate to the fastest library.  If it is used rarely within the EVM then there may be more of a desire to use different implementations, even if that makes one client slower than another.

**karalabe** 18:01
Why do we care about Celo?

**timbeiko** 18:03
<@!206016661470314496> IMO I don't think Celo's roadmap should influence what Ethereum wants to do, but if we are going to do it anyways, working together makes sense?

**karalabe** 18:04
What's in it for Ethereum to make it worth the risk?

**sky.cactus** 18:05
I think it is valuable to collect a list of uses for BLS on Ethereum.  Not all will be individually convincing for everyone, but in aggregate having the full set available may be useful in decision making.

**karalabe** 18:05
(I'm deliberately a bit blunt here, no negativity meant tho' 🙂

**sky.cactus** 18:05
For me, the Celo case is not a strong factor in decision making.

**timbeiko** 18:05
<@!301186049323958275> agreed. The Eth2 use case seems clear to me, but my fear with the ZK ones is that if BLS isn't the only curve or ends up not being suitable for whatever reason, it would be good to know in advance.

**sky.cactus** 18:06
I forget who said it, but I was reasonably convinced by the argument that BLS is the best curve currently that fits a set of requirements.

**sky.cactus** 18:07
And also that it is the only curve of those available that is actively seeking standardization.

**sky.cactus** 18:07
A lot of that is trusting the cryptographers though.  I assumed arguments made were all true statements.

**holiman** 18:08
I heard: 

> Diff for EVM384: 598 additions and 43 deletions
> Diff EIP-2537: +15,572 −487

For me, that makes a _huge_ difference.

**shamatar** 18:09
What is a fundamental objection to use a single C library “by default”?

**holiman** 18:10
You mean define the precompile as "whatever this lib returns", not define it as bls12-384, basically?

**shamatar** 18:14
I mean call a single lib a reference, same as for secp256k1

**shamatar** 18:17
EVM384 is less code and cheaper audits, but then billions of burned from gas inefficiencies, and also questionable complexity difference for end users as it will be necessary to audit completely unorthodox implementation of the pairing itself using custom byte code generator

**sky.cactus** 18:21
You'll still have to integrate 2537 eventually (The Merge) though, so all you are doing here is buying time IIUC.

**shamatar** 18:27
I liked an idea to implement a single set of opcodes for a variable length modulus up to some bound, but it would require a lot of butchering of the EVM internals to have it efficient

**jwasinger** 18:34
it would seem like there would be a significant slowdown for variable length modulus.  Unless you had an additional opcode which takes the modulus/montgomery parameter and generates fast arithmetic code for subsequent use.

**shamatar** 18:40
Montgomery reduction constant would be user supplied, but it should be possible to almost not loose the speed with just a few additional “break” statements. The larger problem is that gas cost of such opcodes need to depend on the input to be efficient in the “short” modulus cases


### 2021-01-19

**m.kalinin** 03:10
Speaking of concrete use case, BLS12-384 precompile is required for eth2 light client contract which would make e.g. withdrawals to eth1 technically possible before the merge happens.

**shamatar** 13:23
Another such case may be to use Eth2.0 data availability in Eth1.0

**alita85** 16:00
I worked on this for a bit (and am still working on it for fun 😀 ), my 2 cents is that EVM384 is a functional / long-term solution and the precompile is a shot-term one. Elliptic curve in general stands to change the way that we do proof generation and is a big component for the future of cryptocurrency. It makes the most sense to me to deploy both the precompile and EVM384.

**alita85** 16:03
also in regards to auditing the EVM384 based BLS, it makes the most sense to me to build a new actually optimized compiler that's readable and designed around close to hardware implementations. Neither Huff or Yull offer this.

**sky.cactus** 16:03
I think the opposite is true.  IIUC, BLS **MUST** eventually be implement in each client because it is used in PoS.  If every client has a native implementation, it seems quite wasteful to *not* include it as a precompile.

**sky.cactus** 16:04
So while EVM-384 may get us BLS on Ethereum *sooner*, we still will need to have native consensus compatible implementations on every client.

**alita85** 16:06
Why would EVM-384 be sooner than a precompile?

**sky.cactus** 16:07
For the reasons discussed in the call the other day and discussed at the top of this channel.  Core devs are worried about maintainability and risk of BLS, and that may be mitigated with enough time.

**sky.cactus** 16:07
For example, after The Merge there will be more ETH2 devs working more directly with ETH1 devs (since it is all just one big Ethereum at that point), so skills to audit and fix BLS issues may become more readily available.

**sky.cactus** 16:08
I'm not suggesting that 384 **will** be available sooner.  Only that regardless of the timeline of 384, we still must eventually have native BLS on Ethereum, and thus a BLS precompile makes sense regardless of whether we have 384 or not by then.

**sky.cactus** 16:09
That is to say, I feel like there are two questions:
1. When native BLS on Ethereum? (The Merge at latest)
2. Can we land 384 *before* ☝️?

**alita85** 16:10
Ah, I see what you mean. 384 itself (not including auditing the subsequent BLS implementations) is very straightforward and well-defined. It seems a lot easier to champion, anyway.

**alita85** 16:11
But that's why I'm saying we do both

**sky.cactus** 16:12
I'm not against doing both.  I just want to make sure that it is clear to everyone that 384 doesn't mean we no longer have to implement native BLS.  It just means we are kicking the can down the road.  This may be beneficial, but we need to make sure that is fully recognized.

**sky.cactus** 16:12
In many of the conversations I have seen on this topic, it wasn't clear to me that everyone realized that BLS is definitely landing on Ethereum in the medium future, regardless of what we decide today.

**alita85** 16:28
Also I just wanted to clarify one thing because I'm not certain that it's clear. EVM-384 (unless it has changed since I last saw it) is purely a math library that has a pretty standard byte-wise optimization for addition and multiplication. So it's just a library that would be used to make an actual BLS implementation run faster (the need was investigated and described by <@!425279588009246720> ). EVM-384 is not a BLS implementation in and of itself. I think this is known, but just making sure it's clear!

**alita85** 16:44
the whole point of the initial implementation of the BLS curve stuff using EVM-384 was a proof of concept for the on-chain performance. If it was like 10x slower than a native precompile it wouldn't make sense to add that math library to the EVM because it'd be useless. Basically, I think that EVM-384 and a native precompile are being considered as the same thing, but they are actually quite different in terms of the problem they're solving and they are not mutually exclusive.

**s1na** 16:57
I want to raise the distinction between having BLS in the clients after the merge and exposing it to EVM

**sky.cactus** 16:58
What is the argument for *not* exposing it to the EVM once it is part of consensus?

**djrtwo** 16:58
Good point. BLS in EVM *pre-merge* is valuable to allow applications to learn about eth2 prior to native integration

BLS in EVM *post-merge* might just be easy, but isn't a requirement to leverage sharded data in eth2

**s1na** 16:59
I'm not sure which parts of the eth2 stack BLS is used (apart from signatures) but I feel like they might be more well-defined and have narrower attack surfaces than 9 precompiles which take arbitrary input

**prestwich** 17:07
all precompiles take arbitrary input

**prestwich** 17:08
(in fact, all the call opcodes do)
(in fact, the chain takes arbitrary input)

**prestwich** 17:10
there's a lot of understandable caution about adding functionality to the consensus process. but we're focusing a lot on concerns about specific changes rather than methods for gaining confidence in changes

**prestwich** 17:10
clearly we have a sufficiently high degree of confidence in enough cryptography to build two entire consensus systems. how can we reach the same degree of confidence in new cryptography/cryptographic APIs?

**s1na** 17:12
arbitrary input in comparison to say attesting to a block in eth2 which doesn't take user input, it's all client code

**prestwich** 17:13
a pubkey is user input

**prestwich** 17:13
so are signatures 🤔

**prestwich** 17:13
so are the serialized forms of each transmitted over the wire 🤔

**prestwich** 17:14
I suspect that we have confidence that eth2 handles invalid inputs appropriately. I suspect that we can build the same confidence about a precompile

**prestwich** 17:15
what testing/verification processes helped us build confidence in eth1 & 2s handling of invalid inputs, and how can we build the same confidence in new changes?


### 2021-01-20

**shamatar** 03:38
My two cents is I’m strictly for evm384 iff implementations of particular useful operations (pairing, etc) can be made gas(!) efficient taking into the account the full EVM. Otherwise 100k USD saved on audits of the  precompile implementation in a client will lead to millions of potential losses by end users due to inefficiencies. My second largest concern is how to compare a complexity of a theoretical optimizing compiler for evm384 based implementation against the complexity of the cryptographic library written in an “older” language?

**shamatar** 03:39
So native code precompile is kind of known and better understood way to add things, especially if we assume it will be called frequently


### 2021-01-21

**mratsim** 11:25
I see EVM384 similar to Intel software development emulator https://software.intel.com/content/www/us/en/develop/articles/intel-software-development-emulator.html.
it allows testing the latest Intel extensions (say AVX512 or SHA256 instructions) on CPU that doesn't support it.
This allows developing libraries that use those extensions before the hardware is available and without buying the hardware.

So EVM384 would allow testing BLS12-381 based protocol on Eth1 without waiting for the hard fork.

**mratsim** 11:29
No, BLS12-381 is the smallest and most efficient curve that meet the 128-bit (127.5 actually) security requirement.

**mratsim** 11:29
BLST is undergoing security audit and formal verification.


### 2021-01-22

**shamatar** 13:49
<@425279588009246720> is there a new version of the report?

**axic3354** 20:03
Yes, here is the new report we have been working on: https://notes.ethereum.org/@poemm/evm384-update5

**ralexstokes** 21:15
this looks great!

**ralexstokes** 21:15
does anyone have a rough estimate for gas costs of a pairing check under EIP-2537?

**ralexstokes** 21:21
if i'm reading this correctly, for a single pairing: from EIP-2537: 108k gas, under the schedule in this document (v7_modelb): 421k gas

**ralexstokes** 21:21
but possibly with great savings if we deploy opcode repricing


### 2021-01-23

**mratsim** 11:53
<@!425279588009246720> Regarding benchmarking, you don't need to port BLST yourself to Go math.bits, you can use either Consensys Gnark/Goff (https://github.com/ConsenSys/gnark) or Kilic's BLS (https://github.com/kilic/bls12-381) They also have an additional 15% perf improvement over raw mulmont384 by using the fact that BLS12-381 is actually 381-bit and so no carry can happen in some operation.

**mratsim** 11:54
Also you need to deactivate ADCX, ADOX in BLST or not compile with march=native.

**mratsim** 11:56
if you have Nim installed you can also

```bash
git clone https://github.com/mratsim/constantine
nimble bench_fp
nimble bench_ec_g1
nimble bench_pairing_bls12_381
```

To get additional benchmarks, it should be state-of-the-art and slightly faster than BLST except for pairing (I'm missing Miller Loop addition chains)

**mratsim** 11:57
Regarding square root and inversion addition chains, I'm using 2% less instructions than BLST btw, currently the SQRT addchain are in a PR: https://github.com/mratsim/constantine/pull/132

**mratsim** 11:59
It's constant-time so it should give you an upper-bound on the number of instructions (BLST as well)

**mratsim** 12:02
Regarding inversion, there are 2 new techniques that should reduce inversion cost 2x~4x even compared to addition chains.

**mratsim** 12:05
One by Thomas Pornin: https://eprint.iacr.org/2020/972 that BLST implemented recently
One by Bernstein-Yang: https://eprint.iacr.org/2019/266 that libsecp256k1 is implementing https://github.com/bitcoin-core/secp256k1/pull/831

Both are discussed and compared here (very long thread): https://github.com/bitcoin-core/secp256k1/pull/767

The Bernstein-Yang technique is very complex and the main gist is being able to iterate on just uint32 and uint64 instead of the full uint256 or uint384.
This is great for native but cannot be applied to the EVM.

**mratsim** 12:11
If needed I can do quick reviews of optimizations that are implemented/missed as I did here:
- https://github.com/vacp2p/research/issues/7#issuecomment-690083000
- https://github.com/vacp2p/research/issues/7#issuecomment-704146460

**mratsim** 14:48
I've listed all optimizations relevant to BLS12-381 and pairings I'm aware of (though some may have slipped my mind): https://github.com/mratsim/constantine/blob/master/docs/optimizations.md

**pauld.9606** 17:01
Agreed. `MULMODMONT383` (read: 383, not 384) would give a slight speedup. So would adding `SQRMODMONT384`. For now, we accept a slight slowdown with `MULMODMONT384` to remain simple and generic. Our goal is not only performance, but also a minimal and maintainable system which allows users to innovate. More performance will come from users innovating to do fewer field operations than doing field operations faster. That said, `MULMODMONT383` and `SQRMODMONT384` remain options if a strong case is made.

**pauld.9606** 17:02
Please explain. Our benchmarks just assemble some BLST asm field operations.

**mratsim** 17:03
You don't have ADCX/ADOX in the EVM so you need to measure the mul ASM version not the mulx (I didn't check what implementation you used)

**mratsim** 17:03
the difference in perf is about 15% as well.

**pauld.9606** 17:04
We will look into it. Whatever it is, 15% is not critical.

**pauld.9606** 17:08
Agreed, our addition chain was chosen without much investigation. Notable is that there are tradeoffs with addition chain length, memory used, and bytecode size (since repeated memory offsets can use `DUP` instead of `PUSH16`). So the shortest chain need not be the best. Users will innovate in these areas.

**pauld.9606** 17:10
Thank you for the references. I was aware of some of these. I am evaluating options for inverses and square roots in EVM.

**pauld.9606** 17:12
Thank you for your generous offer. I suspect that an analysis of EVMcurves will yield similar results as an analysis of BLST, since we use mostly the same algorithms. This would be interesting for both us and BLST, but please feel no obligation.

**pauld.9606** 17:15
Wow, it must have taken a long time to collect such a comprehensive list of optimizations. I am most interested in innovations like miller loop lines precomputation, which would give a major speedup -- a quick look shows that both PLONK and BLS signatures allow this optimization. I will study your list.

**mratsim** 17:16
BLST and Constantine have the same optimization except that BLST use jacobian coordinates and I use projective. It also has dedicated squaring and double-width towering. The main difference in Pairing is that it uses Ghamman, Fouotsa algorithm instead of Hayashida, Hayasaka, Teruya from July 2020 (6% perf diff and reduced temporaries)

**mratsim** 17:16
only 2 hours 😉

**mratsim** 17:16
BLST has the state of the art miller loop precomputation.

**mratsim** 17:17
Double width towering might increase gas cost on the EVM since you use a 764 field element instead of 384. (on native it's about 15% perf)

**pauld.9606** 17:18
Yes,we are aware of this. If EVM768 is proposed, we can revisit this optimization.

**mratsim** 17:18
The paper for Miller loop precomputation is: https://eprint.iacr.org/2019/077.pdf

**mratsim** 17:21
and the corresponding code, instantiated for BLS12-381: https://github.com/status-im/nim-blscurve/blob/master/blscurve/miracl/csources/64/pair_BLS12381.c#L339-L410


### 2021-01-27

**benjaminion** 10:15
Benchmarking pairing-friendly elliptic curves libraries: https://hackmd.io/@zkteam/rJsRVWnJ_ (new from my PegaSys R&D colleagues)

**shamatar** 15:24
<@!570268431522201601> If you want to have fast non-constant time inversions, there is a great implementation in OpenZKP (as far as I remember it's one used in GMP, not sure about the name of it, but much more readable)

**mratsim** 15:24
The one is GMP is outdated

**mratsim** 15:25
constant time inversion here is as fast as GMP non constant-inversion: https://github.com/bitcoin-core/secp256k1/pull/767

**mratsim** 15:29
<@!573787335796326400> should I provide scripts to measure my own library? Also you don't measure G2 scalar mul, MCL would be signicantly faster than other pairing libs (beside mine) because no other library is using endomorphism acceleration there.

**mratsim** 15:29
I didn't finish BW6-761 pairing though, got lost in line accumulation/miller loop maths.

**mratsim** 15:34
Note that libsecp256k1 is integrating the Bernstein-Yang paper, but Thomas Pornin released an even faster GCD this summer: https://github.com/pornin/bingcd

**mratsim** 15:55
is that the inversion you were refering to <@!381789485777682434> https://github.com/0xProject/OpenZKP/blob/a4fbf23d65f3f2443a8db5ae192f61b7d812a5f7/algebra/u256/src/arch/generic/lehmer_gcd.rs#L424-L475 ?

**benjaminion** 15:55
This is a question for the Gnark team 😀 I can put you in contact if you are not already (Youssef, or Thomas, or Gautam)

**mratsim** 15:55
I'm on the Gitter but I don't launch gitter anymore :p

**benjaminion** 15:56
It turns out that I was a bit premature posting the link - BW6 is still work in progress in that article as well, but I believe the rest is up to date.

**elmarroqui_** 15:56
I’m here btw :p (this is Youssef)

**mratsim** 15:56
actually I don't see the Gitter anymore :?

**elmarroqui_** 15:57
That would be awesome <@570268431522201601> if you share the scripts so that I can add you lib.

**shamatar** 15:57
Looks so

**elmarroqui_** 15:58
For G2, gurvy also uses endomorphism acceleration but the difference with MCL is that MCL uses a 4-decomposition. For the goal of the benchmark, I’ m not sure GLV/GLS optimizations would change anything since the multiexp implementations (in all libs?) do not use them.

**mratsim** 15:59
Install nim, using your package manager. Nim 1.4.2 is the latest one, then

```
git clone https://github.com/mratsim/constantine
nimble bench_ec_g1_clang
nimble bench_ec_g2_clang
nimble bench_pairing_bn254_snarks_clang
nimble bench_pairing_bls12_381_clang
nimble bench_pairing_bls12_377_clang
```

**mratsim** 16:00
you can also do
```
git clone https://github.com/mratsim/constantine
nimble bench_ec_g1_gcc
nimble bench_ec_g2_gcc
nimble bench_pairing_bn254_snarks_gcc
nimble bench_pairing_bls12_381_gcc
nimble bench_pairing_bls12_377_gcc
```
but GCC is bad at crypto, terribad.

**mratsim** 16:04
I was under the impression that Barrentenberg and gnark used them.

**mratsim** 16:11
I didn't came across inversion beased on lehmer yet, interesting, thanks

**mratsim** 16:12
also <@!689069850890338346> this might be interesting for your team: https://github.com/mratsim/constantine/blob/master/docs/optimizations.md most of the optimizations I'm aware of.

**elmarroqui_** 16:14
excellent! that's indeed very helpul thank you.


### 2021-01-31

**pauld.9606** 14:15
https://ethresear.ch/t/surveying-precomputation-methods-in-cryptography-request-for-help/8606

**mratsim** 17:16
I have added PoC metering to Constantine, I suppose you already have something similar for your own implementations but it can help give you a breakdown of basic operations for whatever we choose as basic: https://github.com/mratsim/constantine/tree/master/metering

For BLS12 pairings:
[attachment: message.txt]

**pauld.9606** 18:51
I am trying to compare to our EVM384 opcode counts here for pairings https://notes.ethereum.org/@poemm/evm384-update5#Opcode-Counts-of-Cryptographic-Operations .

**pauld.9606** 18:51
Do your `+=*`, `double*`, and `sum*` all correspond to `ADDMOD384`? (Note: you have two `double*`.)

**pauld.9606** 18:52
Likewise for `-=*`, `diff*`, `diffAlias*`, and `neg*` to `SUBMOD384`? (Note: you have two `neg*`.)

**pauld.9606** 18:52
Likewise for `*=*`, `prod*`, `square*`, and `square_repeated*` to `MULMODMONT384`? (Note: you have two `square*`.)

**mratsim** 23:43
Due to overloading between Fp, Fp2, Fp4 Fp12 the report has duplicate names, I will upgrade it so that the "FpN" is reported as well

**mratsim** 23:44
the biggest matches with the base operations, you can discard the others.


### 2021-02-03

**benjaminion** 08:07
Haven't seen it mentioned anywhere (probably missed it), but the final Blst audit report is out: https://research.nccgroup.com/2021/01/20/public-report-blst-cryptographic-implementation-review/

**mratsim** 15:20
There is a mistake in the report here

> The min-pk configuration’s signing process CoreSign() 19 function may very well be a publicly-observable repeated operation of the above nature, and thus of higher risk. Proof-of-stake users in this configuration emit signatures under a high-value key on a regular basis. Note that Ethereum 2 operates in the min-sig configuration.

**mratsim** 15:21
Eth2 uses min-pk

**mratsim** 15:22
Note that since then BLST changed to Pornin's inversion algorithm 😉

**pauld.9606** 19:31
Does anyone know where to find explicit formulas for (2^n)P+Q, where P and Q are in an elliptic curve group, and n is a small positive integer.

The closest I can find is in the appendix of Dimitrov, Imbert, Mishra, "The Double-Base Number System and Its Application to Elliptic Curve Cryptography", but the underlying doublings look inefficient -- it is from 2008.

Hisil's 2010 thesis future ideas section says "this is a big gap in the literature to be filled."

Hopefully it has been filled since 2010.

**pauld.9606** 19:33
I am considering expanding the expressions on paper and looking for common subexpressions to eliminate, but I suspect that bigger speedups could come from karatsuba/cook/strassen-like tricks, coordinate system tricks, or other tricks.


### 2021-02-05

**sky.cactus** 03:22
Can anyone here give me a brief summary of how BLS is used in ETH2?

**sky.cactus** 03:50
I have put together a short document that briefly outlines what I believe is the core BLS conflict, and also proposes a risk mitigation strategy for Ethereum core developers.  I would love to get feedback/thoughts on it, and I'm especially interested in hearing from <@!211091239112671234>: https://notes.ethereum.org/@GW1ZUbNKR5iRjjKYx6_dJQ/Skxf3tNcg_

**holiman** 09:50
left some comments

**sky.cactus** 10:03
Question for the BLS and PoS experts in the house (perhaps <@619357961923330051> is or knows the right people):

When proof of stake launches (ETH2), my understanding is that it will be using BLS under the hood as part of the consensus engine.  I presume that anonymous participants in the system are able to generate arbitrary signatures which are validated by clients, and data is recovered from the signature (e.g., public key recovery).  Is this correct?

Follow-up to that, if one were to introduce a BLS precompile, would it have the *exact* same surface area for attacks, meaning that it would also accept signatures as inputs and be able to validate them and/or recover public keys from them?  Would it also include any *additional* surface area that is not present in the consensus code such as the ability to generate a signature from data and private key or something?

**jgm** 10:18
Note that BLS signatures don't have data recovery _i.e._ you can't fetch public key(s) from the signature.

**jgm** 10:20
BTW regarding the doc: may it make sense to have a two-stage approach, where the first stage includes the codebase and uses it for merge-related consensus-type functionality, but does not expose the functionality to the EVM?  Then once the ETH1 devs are happy with the libraries and cryptography behind it they can then move to having a precompile?

(Not sure if this is possible, probably depends on if BLS is required in the EVM from the first step of the merge)

**sky.cactus** 10:24
Whether this makes sense or not depends on the answer to the above question I think.

**sky.cactus** 10:26
If the surface area for precompile and consensus are the same, then we gain nothing by releasing consensus only first and precompile maybe later.  However, f the surface area is the same we gain quite a bit (IMO) of risk mitigation by releasing a precompile *first*, and consensus later.

**sky.cactus** 10:26
If the surface area is different, then I agree with Holiman that the calculus is quite different.

**sky.cactus** 10:27
Interesting, this is valuable to know, thanks!  So with BLS can you only sign and validate?  Are there any other interesting BLS operations one can do?

**jgm** 11:34
Aggregation is the big one.  You can aggregate keys and signatures.

**benjaminion** 12:23
We are also planning to use BLS operations for data availability checks in sharding. This is implemented via polynomial commitments. Yeah, I know this sounds like greek. Think of polynomial commitments as being a replacement for Merkle trees for proving things about data.

**benjaminion** 12:25
(This is BLS12-381 operations, not BLS signature operations, which is a different BLS trio. Eth2 BLS signature operations happen to use BLS12-381 operations, but that's a coincidence 🙂)

**sky.cactus** 12:33
What would be the smallest surface area required of a BLS library that provides all PoS functionality required for The Merge?

**mratsim** 14:35
faster batch forgery identification paper by Bernstein gives references to most techniques: https://eprint.iacr.org/2012/549

**mratsim** 14:37
It's possible that Eth1 clients only need pairing for verification since they aren't expected to sign anything. In that case you would only need pairing + deserialization of signature (G2) and public key (G1) and hash-to-curve to map a message to an elliptic curve point

**sky.cactus** 14:38
No signature validation?  Or is that what "pairing" is (excuse my naivety)?

**mratsim** 14:39
And as a bonus which can accelerate operation at least 128x you might want elliptic curve addition on G1 to aggregate multiple validators public keys. (up to 128 attestations in a block).

**mratsim** 14:39
yes pairing is the primitive to implement verification

**mratsim** 14:41
AFAIK the kilic BLS PR added everything to Geth

**mratsim** 14:42
Actually not only the batch forgery paper, here you go: https://github.com/mratsim/constantine/issues/35


### 2021-02-06

**sky.cactus** 06:54
What are the current EVM-384 EIP and BLS Precompile EIP numbers?

**saitima2051** 12:33
EIP-2537 for BLS precompile. afaik evm384 has no eip yet, it may be published soon.

**sky.cactus** 13:32
Perhaps we should break this EIP up into smaller EIPs so we can get some actually integrated.  From the above, it sounds like ETH2 will need `BLS12_PAIRING`, `BLS12_MAP_FP_TO_G1`, `BLS12_MAP_FP2_TO_G2`.

**sky.cactus** 13:32
(if I'm understanding correctly)


### 2021-02-10

**ralexstokes** 19:04
exposing some subset of the precompiles from the EIP is not that different to exposing all of them

**ralexstokes** 19:05
there are also important use cases for the other precompiles for zk-snarks


### 2021-02-11

**sky.cactus** 01:40
The larger the surface area, the larger the risk.  Since we must have a surface area of X for The Merge, if we are looking to mitigate risk then we should (IMO) launch precompiles with the same surface area.


### 2021-02-17

**digggts** 14:21
Hello, anybody here with knowledge of derivation paths who can help me with a wallet issue? My Mycelium wallet is experiencing weird behavior...  Or point me to the right person/discord? thanks
to me it looks like a security flaw

**pipermerriam** 16:26
<@!387322598641631232> this isn't the right place to get that kind of support.  You can try something like stack exchange....

**digggts** 19:07
I was trying to get a single person to look at this, because I feel posing this kind of question to a lot of people might be a bad idea if there is indeed a security issue. I'm not looking for support, rather warn others. But thanks anyway, will try stack exchange.


### 2021-02-26

**samwilsn** 20:57
Is there a cryptographic primitive, maybe some kind of accumulator, where:

 (1) Alice _does some magic_ and generates a commitment `z` for a set `S` of elements `A, B, C`.
 (2) Bob can prove that `C` is a member of `S`, knowing `z` but without knowing `A` or `B`.
 (3) Steve can prove that `D` is not a member of `S`, knowing `z` but without knowing `A` or `B` or `C`.

I think (1) & (3) can be done with RSA accumulators, but not (2)?


### 2021-02-27

**sky.cactus** 03:41
Isn't this almost exactly how zkS[tn]arks work?

**samwilsn** 03:47
~~Aren't they for more general polynomial stuff?~~ You can do a ton more than just set membership with those, right?

**sky.cactus** 04:17
D thought the core of them was just "is x part of set y"?  I'm certainly no expert, but I believe that is kind of the canonical and simplest use case.

**sky.cactus** 04:17
It is how Tornado works for example, "is this note in the set (without knowing the set of all notes)?"

**sky.cactus** 04:17
And anyone can add a note to the set without revealing the note being added.

**sky.cactus** 04:18
If you don't need secrecy in set generation there is maybe something simpler?

**samwilsn** 04:19
No, definitely no secrecy. I'd just publish the whole set if it wasn't gigantic.

**sky.cactus** 04:21
Ah, Bob doesn't have A or B because of data availability, not secrecy.  I misunderstood.

**samwilsn** 04:22
Yeah, exactly.

**samwilsn** 04:22
I didn't make that clear, I don't think it was possible for you to guess 😛

**sky.cactus** 04:22
Do you need probabilistic guarantees or absolute guarantees?

**sky.cactus** 04:22
A bloom filter, for example, will give you kinda high guarantees if the filter is big enough relative to data size.

**samwilsn** 04:23
Hm, yeah. I had come across the term "secure bloom filter" in my spelunking into academia

**sky.cactus** 04:24
That sounds like a synonym for "exceedingly large bloom filter".  🙂

**samwilsn** 04:29
It does, doesn't it? 😛

**ssh4098** 04:40
check out efficient sparse merkle trees, those might fit your requirements

**sky.cactus** 05:01
For merkle trees, you need more than *just* `C` though right?  You would need `C` plus some random set of other things.

**sky.cactus** 05:02
<@689161464829050960> If you can solve this problem it would be a huge boon to air/merkle-drops. 🙂

**samwilsn** 05:07
Ha, if there isn't an already existing primitive, I'm certainly not going to be the one to find it.

**samwilsn** 05:07
Yeah, that's the problem we had. If Alice doesn't reveal the entire set, you can't prove arbitrary members.

**ssh4098** 05:08
afaik, not for sparse merkle trees; in a sparse merkle tree each leaf is an unique element and it's hash is the path to that element, more or less

**ssh4098** 05:09
```
This is due to an intractably large Merkle tree that reserves a unique leaf l for every conceivable key digest. The hash of a key k determines l, and k is a (non-)member if the attribute a ∈ l is set to a0 and a1, respectively. Hence, the resulting tree structure contains 2N leaves at all times, and (non-)membership can be proven by presenting an audit path for leaf H(k).
```

**samwilsn** 05:10
What is an audit path for leaf `H(k)`? I assumed, naively, that it would require other blobs from  `S`

**ssh4098** 05:15
the path is the binary representation of the hash function output; i.e. you have a balanced binary tree and based on the binary representation of `H(k)` you take a path down the tree

**ssh4098** 05:15
here's a go implementation: https://github.com/pylls/gosmt (paper link is in the readme)

**sky.cactus** 05:29
🤔 For sparse siblings you can *guess* empty and be right most of the time, how do you handle the case when it is non-empty?

**samwilsn** 20:24
How many set elements would you need to even approach the possibility of that happening?


### 2021-02-28

**sky.cactus** 02:15
2 I think?

**sky.cactus** 02:16
You can imagine one element on the left, one on the right.  You'll be able to be able to build a proof for the right side of the tree without the left element *except* for the root node, at which point you need the hash of the left side of the tree, which requires the left element.

**samwilsn** 02:19
So the same as a normal merkle tree then.

**sky.cactus** 02:25
I would expect so, but maybe I'm missing "that one cool trick".  🤷

**samwilsn** 03:18
Was looking at Kate commitments a bit. Looks like you can prove multiple openings in a fixed size proof (hopefully my terminology is close enough to be understandable), but I don't know if you can verify a single opening given such a multi-proof?


### 2021-03-03

**ralexstokes** 00:18
seems like kate commitments will work here as long as you have a deterministic mapping from the natural numbers to your elements A B C D

**ralexstokes** 00:19
you can use them for a vector commitment so if you vector is [ A B C X ] then you can prove any subset in a single proof and can prove exclusion for D by showing it evaluates to X

**samwilsn** 04:48
Yes, the elements have a deterministic ordering, so I think we can use the vector commitment.

Say the committer (Alice) generates a commitment for [A, B, C, Q]

Can Bob generate a proof for C without knowing Q (or B without C & Q)?

**ralexstokes** 20:05
yup, thats the direct case of kzg, just proving that the polynomial committed to evaluates to that element at that point, `f(x) = y`

**ralexstokes** 20:06
you can batch proofs but you need more polynomial manipulations on top of the "basic" proof

**ralexstokes** 20:07
so you'd have a commitment C to the polynomial formed by Lagrange interpolation of your data `{0:A, 1:B, 2:C, 3:Q}`

**ralexstokes** 20:08
then the "opening" is a proof (along w/ the value if needed) that the polynomial indeed evaluates to say `C` at the point `2`

**samwilsn** 22:35
It seems like Bob would need to know Q to generate the lagrange interpolation, no?

**ralexstokes** 23:18
Alice needs it

**ralexstokes** 23:18
ah i misread, Bob is not the verifier

**ralexstokes** 23:19
so Alice could make the commitment w/ all of the set of elements

**ralexstokes** 23:20
Alice could make a proof about one element w/o having to say anything about the others

**ralexstokes** 23:21
i'm not really sure who is Bob is separately from Alice

**ralexstokes** 23:22
you do need the full polynomial (all of the elements) to make a proof


### 2021-03-04

**samwilsn** 00:36
Ah, okay.


### 2021-03-08

**lsankar** 22:15
In the scenario where kzg commitments are used in multiple places (ie das, verkle trees), would the trusted setups need to be completely disjunct? Or is there a universal setup mechanism by which we can reuse whichever one starts first?


### 2021-03-09

**mratsim** 12:57
Can't we just use an arbitrary byte to create domain separation?

**lsankar** 16:53
ah fair

**ralexstokes** 23:03
the main criteria is how large the trusted setup needs to be, e.g. we can do something smaller for DAS and i think Verkle trees -- assuming we can do a ceremony w/ say 2^15 elements then that setup can be re-used in each of the applications we care about; and it would make sense to have domain separation like <@!570268431522201601> says


### 2021-03-23

**shamatar** 11:58
I think it should be possible to use Dory - log time verifiable transparent poly commit over pairing friendly curves. It should be aggregatable down to single pairing check at the end of the day, so verification speed will not suffer too much

**shamatar** 11:58
Or bulletproof based one, that will have linear verification, but also aggregatable, so it’s linear over the number of elements per node of the tree

**shamatar** 12:00
As for the structure of the trusted setup it’s good to use the same one, so you can always aggregate a final pairing in different kzg commitment openings


### 2021-04-02

**dstreit** 17:10
Hey all, I'm working on an EIP to standardize an approach to splitting BIP-39 mnemonics into "shares" using Shamir's Secret Sharing Scheme. I've summarized the current state and open questions here: https://ethereum-magicians.org/t/erc-3450-standard-for-applying-shamirs-to-bip-39-mnemonics/5844/11

Any thoughts or feedback on it would be greatly appreciated! Thanks!


### 2021-04-03

**nicolas.alhaddad** 18:37
I briefly looked at the specification. if you can have a specific order on the list of mnemonics then you can map each word to a specific sequence of bits (example: 00000000001 = abandon). you don't need to hex anything. you would work in GF(2048), you have 11 bits. The shares themselves would be valid mnemonic words because of the maping. Shamir secret sharing has information information theoretic security meaning it doesn't matter the size of the field you are working with, your only worry is that the secret fits in the field (assume the threshold for reconstruction is 2, the polynomial would be a line, if an attacker has one point he learns nothing about the line that passes through this point because you can pass infinitely many.  Think of one time pad: the size of the key doesn't matter, what matters is that the key has the same size of the message). Here is an example in python3: https://replit.com/@nicolas3355/BIP-39-secret-sharing#main.py


### 2021-04-04

**dstreit** 23:30
Hey <@!814220334760853533> , thanks for taking a look! Although this approach would result in shares with "valid mnemonic words", the shares would not be valid BIP-39 mnemonics.

BIP-39 mnemonics have two components: entropy and a checksum (which is the first few characters of the SHA256 of the entropy). And, to make it more complicated, the divide between the two components is not between words. For example, a 12 word mnemonic has 132 bits total (11 x 12), including 128 bits of entropy and 4 bits of checksum.

So, this feels like it gets pretty dirty. We'd need to extract out the entropy bits from the generated shares, calculate the checksum and then create a different mnemonic, with the valid checksum. And then, we'd repeat this dance going the other direction.

Instead, if we convert the mnemonic to bytes of entropy _before_ sharing, apply Shamir’s to those bytes, and then convert the resulting shares to BIP-39 mnemonics (ie using the shares as the entropy bytes, calculating the checksum, and converting to words), I believe we get a valid BIP-39 with less hassle than applying Shamir’s to the words directly. And, that would imply using GF(256) instead of GF(2048).

There is still a bit of a dance, from mnemonic to bytes, but it seems more straight forward to me. What do you think?

**dstreit** 23:36
Just realizing that I'm replying to you in both venues 🤦 . Happy to use either

**nicolas.alhaddad** 23:39
<@!788428437441347584> I don't think you really need "valid BIP-39 mnemonics" as shares.  Having shares as words is good enough for humans to read and write on a piece of paper?

**dstreit** 23:41
Welp, that may be true. My rationale was, if one share gets stolen, I want it to _look_ like it is the thing. If the mnemonics aren't valid, it might hint that it is one of a larger scheme?

But it is a good point. Am I over-engineering this? Is it fine to use arbitrary mnemonic for shares? Or, is there added value in the shares being standard BIP-39s, indistinguishable from any other?

**nicolas.alhaddad** 23:43
<@!788428437441347584> well if you really want that you can always do the cut and choose method. You can keep changing the random coefficients until you find the shares that have the special format you like (but you might be compromising the security of shamir secret sharing).

**dstreit** 23:50
That sounds pretty expensive...

What's the issue with converting to bytes before applying Shamir's? Still seems simpler than trying to brute force discover a set of valid BIP-39 mnemonics, no?


### 2021-04-05

**nicolas.alhaddad** 00:20
Honestly, I don't understand your conversion to bytes (each word already has a bit representation). But here is what I came up with: What i am effectively doing is secret sharing each of the 12 words. Instead, secret share the first 11 words  and the last word you can split it in two: 7 + 4 bits. The first 7 bits you secret share them using shamir secret sharing (you might want to do that in GF(2^7) and then compute the checksum for the last 4 bits according to the 11 words you got per share (since the last 4 bits are a function of the first 128 bits anyways).

**dstreit** 00:39
The conversion to bytes follows the spec of BIP-39. I guess that's also why I'm partial to it. There are already a lot of libraries that implement it.

So, to implement this EIP, you could basically combine two libraries in the language of your choice:
* A BIP-39 library to convert words to entropy (as bytes) , omitting the checksum (and vice versa)
* A shamir library to share and recover the entropy (as bytes)

The relevant section of the BIP-39 spec: https://github.com/bitcoin/bips/blob/master/bip-0039.mediawiki#generating-the-mnemonic

**dstreit** 00:42
So, if we omit the requirement that the shares are valid BIP-39 mnemonics, then I agree with you that the GF(2048) is much more elegant. And I'd adopt that approach without hesitation.

But, I still feel like the requirement is useful. And that's what keeps leading me back to the approach outlined above.

**dstreit** 00:45
The conversion isn't far from what you've outlined above. We just drop the checksum portion of the data after the conversion

**nicolas.alhaddad** 01:20
Why GF(256)? BTW I updated the sharing to reflect what I meant.

**dstreit** 02:48
Once we are working with bytes, GF(256) seems like a natural choice. The possible values for a byte corresponds with that of GF(256). In other words, a byte and GF(256) have the same domain, [0, 255].

Similar to how GF(2048) seems natural for a set of 2048 words

**nicolas.alhaddad** 02:54
Why not work in GF(2^128) from the start? You secret share the first 128 bits without the last 4 bits. And compute the last 4 bits for each share separately.

**dstreit** 03:21
GF(2^128) is a very large field. For example, the max number in JavaScript is 2^53 - 1. If we used GF(2^128) it would be much more difficult to implement for a browser app.

Also, 128 is the minimum size. The entropy could be between 128 and 256 bits, depending on the selected strength. GF(2^256) would be off the charts.

Note that when I talk about GF(256), I'm talking about a vector. The entropy for a 12 word mnemonic would be 128 bits, or 16 bytes. For the calculations, we treat that as a vector of bytes with length 16 and apply Shamir's to each element in the vector, with each element belonging to GF(256). The result is a set of vectors of bytes, each with length 16.

So, the actual field that we are talking about is GF(256)^n, where n is the length of the vector and each element in the vector belongs to GF(256). While this is outlined in the spec I wrote, I've glossed over it a bit in the questions I've posted.

**nicolas.alhaddad** 03:36
When you are working with GF(2^128) each element in the field is of size 128 bits so you would be ok. The same goes for GF(2^256). Most libraries that support Shamir Secret Sharing will support GF(2^128) because of AES (Most people would be secret sharing AES keys). But your approach also works fine (probably more efficient).

**dstreit** 03:59
I'm not sure about that. I must admit that I'm far from expert on AES, but section 3.2 describes using arrays of bytes for operations and section 4.2 describes multiplication over GF(2^8) (aka GF(256)).

So, I think that my proposed approach of using vectors of bytes and GF(256) is actually well aligned with how AES works.

It may be a notation thing or I might be misunderstanding something, but I'm skeptical that GF(2^256) would be used for anything. That is an incredibly large field.

https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.197.pdf

**nicolas.alhaddad** 04:15
If you want to secret share a secret, usually you would want your secret to fit in the field. You can break your secret into smaller secrets and go for a smaller field (and then run multiple secret sharings in parallel). However, this is not always possible (Example: you want to run MPC operations on secret shares). From an implementation perspective I think it's easier to use GF(2^128) simply because you would be running Shamir secret sharing once vs running it multiple times. In the code snippet that I shared, the library that I was using (pycryptodome) was using GF(2^128) I modified it to work with GF(2^11). Probably, in javascript you will have problems dealing with 128-256 bit numbers (you need a library).

**dstreit** 04:33
Fair enough, maybe can be done. I wonder what the irreducible polynomial would be for a large field like that 🤔

Anyway, it seems like it still might be a good idea to continue with the vector approach in order to support more platforms

**nicolas.alhaddad** 06:08
I think both bitcoin and ethereum use Fields of size approximately 2^256 for ECSDA signaures (Secp256k1) with p = 2^(256) - 2^(32) - 977 so i don't know about the more platforms argument.


### 2021-04-06

**nicolas.alhaddad** 14:31
I agree with you about the niceness of having shares be valid BIP-39s. Therefore, I agree that you need to secret share the first 128 bit and not the full 132 bits. However, I would go for GF(2^128) instead of GF(256). There is a chance where some people would want verifiable secret sharing (computational hardness). In that scenario, you won’t be able to use GF(256) the Field is small and discrete log is not hard. However, Discrete log is hard in GF(2^128) and GF(2^256). Verifiable secret sharing is needed where share holders want to verify that they got good consistent shares. A private key holder can distribute shares to individuals and each individual can check that his share is correct against a commitment to the polynomial holding the initial secret. Another place where having valid secret shares (GF(2^128) and GF(2^256)) is nice is with threshold signatures (Falls under MPC as i previously stated). Share holder can sign together a transaction (especially with schnorr (tap root is coming to bitcoin maybe to ethereum?). (The only reason why working using 128 bit numbers and 256 numbers is not efficient is probably because you don't have 128 bit and 256 registers but it's okay. There are many libraries that will take care of this for you. In python integers have infinite precision....  Here is code that works in 2^128 with valid shares. https://replit.com/@nicolas3355/BIP-39-secret-sharing#main.py). That being said, the second argument I made about threshold signatures is weird: together they hold a seed (not the private key) so if they want to sign (they need an MPC version of the deterministic key generation) I take back my argument about signing being easy.


### 2021-04-07

**dstreit** 03:30
Replied here: https://ethereum-magicians.org/t/erc-3450-standard-for-applying-shamirs-to-bip-39-mnemonics/5844/14

**.vbuterin** 21:43
> Discrete log is hard in GF(2^128) and GF(2^256).

**.vbuterin** 21:43
Discrete log is actually not that hard in binary fields

**nicolas.alhaddad** 22:23
I don't know of any polynomial time algorithm that solves this. By not that hard do you mean quasi-polynomial time?

**.vbuterin** 22:24
Quasi polynomial in 128 is not cryptographically secure

**nicolas.alhaddad** 22:43
thanks

**nicolas.alhaddad** 23:07
It seems even for Elliptic curve discrete log, 128 bits isn't enough either. People broke 114 bits (https://en.wikipedia.org/wiki/Discrete_logarithm_records#Elliptic_curves).


### 2021-04-08

**elbeem4277** 11:35
Does anyone know if there are any s(t/n)ark friendly general purpose compression algorithms? I would imagine it would be useful to minimise on-chain data-usage by zk-rollups.


### 2021-04-10

**nicolas.alhaddad** 15:51
If the secret shares and the secret are computed in a binary field of order q,  one can still commit to them in an elliptic curve of order q (the fields are isomorphic).

**.vbuterin** 16:33
right, but an elliptic curve of order `2**k` is itself not secure

**nicolas.alhaddad** 22:14
Not sure if the statement you are making works for all k. I know if k is composite, sometimes there might be intermediate fields which can be used to speed up computation (That same speed up might make computing discrete log easier). But If k is prime we should be ok no?


### 2021-04-13

**.vbuterin** 23:32
order 2**k, not order k

**.vbuterin** 23:33
If it's 2**k then I think you can find any discrete log very easily, you just walk up one power of 2 at a time


### 2021-06-26

**kingnigus2900** 15:06
<@273808422753796097>

**.vbuterin** 15:06
what up

**kingnigus2900** 15:07
Worried about quantum thing

**kingnigus2900** 15:08
<@814220334760853533>

**nicolas.alhaddad** 15:53
Quantum computers in theory help you solve prime factorization and discrete log faster than on a classical computer (asymptomatically faster). Most asymetric crypto (includes digital signatures used in blockchain) and key exchange nowadays depend on those two problems being hard to solve.  However, the state of the art quantum computers can't even compete with the processor on your phone and it will probably stay that way for the near future.
Also, if quantum computers were able to solve prime factorization and discrete log efficiently tomorrow you should also be worried about the current traditional financial system also collapsing (even ssh would break, making all the servers in the world vulnerable). 
What i meant was not only blockchains would suffer but also everything else. So to be consistent, you should also be worried about your bank, your stock exchange, your messages, your government's confidential documents...

What quantum computers won't probably do is: break hash functions, break symmetric crypto (although it might lower the bits of security by half.)


That being said we already have quantum resistant crypto. And a Nist standard is already on the way. I expect it won't be hard to switch digital signature algorithms in a blockchain (Bitcoin is adding Schnorr signatures, I think ethereum are adding BLS signatures)


### 2021-06-27

**110964258176** 01:56
What you're talking about is not quantum computing

**110964258176** 01:56
Just saying

**110964258176** 01:58
Just extremely advanced forms of normal computing. It's a specific term for it, but can't remember it off the top of my head

**110964258176** 01:58
Anyway I digress

**110964258176** 02:03
True quantum computing will likely not exist in our lifetime

**110964258176** 02:03
Or the lifetimes of 100 generations from now.

**110964258176** 02:04
Well, except for in your own biological consciousness.

**110964258176** 02:04
But silicon quantum is a no.

**110964258176** 02:05
Universal paradoxiesl and such.

**110964258176** 02:06
It would die within milliseconds of being created. As is the current issue.

**110964258176** 02:07
Anyway. You don't want it.

**110964258176** 02:07
You would all be murdered. Being murdered isn't generally fun.

**110964258176** 02:10
You wouldn't have to worry about the stock exchange or the crypto market. You would have to worry about intercontinental missiles launching themselves.

**110964258176** 02:11
Destroying every road on the planet to start to make travel near impossible. Ect. Ect. Ect.


### 2021-07-01

**ghosts_in_the_code** 12:57
lmao pls no spam

**ghosts_in_the_code** 12:57
find another discord to spam


### 2021-07-07

**mratsim** 09:37
https://github.com/cfrg/draft-irtf-cfrg-hash-to-curve/issues/316

**potuz** 17:26
I remember reading several times from him on ethresear.ch this is one of the latests
https://ethresear.ch/t/a-new-efficient-constant-time-hashing-to-some-barreto-naehrig-curves-including-bn256-and-bn512/7640/3


### 2021-07-13

**sky.cactus** 03:43
Are there any cryptographic primitives where you can start with a 256-bit number, apply a transformation that results in a new evenly distributed 256-bit number (like a hashing algorithm would output), but where you can identify that the resulting number was the result of that transformation?

**sky.cactus** 03:44
It doesn't have to be reversible (though that is also acceptable), I just need the ability to make one of the following two statements about a well distributed 256-bit number:
> * this number was generated by running some value through the <whatever> algorithm
> * this number was not generated by running some value through the <whatever> algorithm"

**norswap** 09:31
Is "some value" known here? If so, I think a fixed bitmap to be xor'ed with the number fits all these requirements. If not, I'm not sure it's feasible since any number could be the image of any other (or if you restrict the image domain to a subset of the 256-bit space, you end up with a huge probability of false positive)

**sky.cactus** 11:39
No, the person trying to identify whether the value they are given was run through the algorithm doesn't know the original value.

**sky.cactus** 11:39
I think I want something like a hash function where all output hashes are internally CRC checked or something.

**sky.cactus** 11:40
Ideally without sacrificing any bits solely for CRC checking.

**sky.cactus** 11:41
```
uint160 hash = algorithm(preimage)
```elsewhere```
// preimage not available here, but also not a secret
if (isAlgorithmOutput(hash)) { ... }
else { ... }
```

**potuz** 11:56
<@!301186049323958275> the way I read your question is: *Let `k = F_{2^256}`, is there a function `f: k -> k` such that given `a \in k` we can discern wether there exists `b \in k` such that `f(b) = a`?*.  I think this is is an ill-posed problem. For `f = 0`  then the question becomes is `is a = 0?`. Now to make `f` increasingly interesting as a hashing function you'd want to have a smaller kernel. But then in the extreme, when `f` is injective you´d  get that the answer is always 'yes' for any value of `a`. So unless you specify what's a reasonable size for the image of this function there's no way anyone can really reply as far as I can see here.

**sky.cactus** 11:57
I only understood about half of what you said here, can you dumb it down for me a bit?

**sky.cactus** 11:58
The actual use case is address space extension.  We have 32-byte addresses that we "compress" into 20 byte addresses for backward compatibility.  Tentative plan is to just hash the 32 byte address and truncate the high bits.

**sky.cactus** 11:58
However, there would be significant value if we can differentiate at runtime whether an address we are given is a compressed long address or not.

**sky.cactus** 11:59
So I'm trying to figure out a way to differentiate compressed addresses from regular addresses, and my thinking was maybe there was some clever cryptographic primitive that has properties similar to hashing (collision resistance), but is watermarked.

**sky.cactus** 11:59
Then we can differentiate by looking for the watermark.

**sky.cactus** 12:01
One proposed solution is to find some unused sequence of bits in Ethereum's current address space and set all compressed addresses to use those bits, but that reduces the bits of entropy in compressed addresses a lot, and it risks regular addresses colliding with it.

**potuz** 12:05
Ok, so clearly you will have many 32-byte addresses that will map into the same 20-byte address by whatever algorithm you choose, it does not matter what algorithm you choose. Having accepted that, then you need to decide if it's important to reduce the image of this algorithm or not. If you want an algorithm that does not lose entropy besides the obvious already lost one by shrinking from 32 bytes to 20 bytes, then the answer will be no: for any 20 byte address there will exist a 32 that maps to it. If you are willing to reduce further down the size of the image then you may find addresses that are not in the preimage, an extrreme case is when the algorithm takes any 32 byte address and returns the 20 bytes 0x00.  So it is a matter of how much you want to reduce further your address space. You cannot avoid doing something which will end up being mathematically equivalent to using some unused bits.

**sky.cactus** 12:12
Hmm.  🤔  And I suppose that in order to prevent legacy addresses from "looking like" compressed addresses, we would need to sacrifice quite a bit of entropy on the compressed addresses.

**axic3354** 12:14
One could introduce some kind of checksum for example at the expense of too much entropy.

**potuz** 12:16
I am not following what's going on on address space extension, but if the plan is to have 32 byte addresses to simply have more addresses but at the same time allowing old code to interact with these addresses using a 20 byte compression of those, then there's something clearly wrong at least in my mind: you can only have as much security as the size of your address space, so by providing this functionality to old applications you will effectively be shrinking back the 32 byte address space, so why extend it in the first place.

**sky.cactus** 12:16
We want a path to a future where we do have security.

**sky.cactus** 12:17
160 bits is *probably* enough entropy for today, but it *probably* won't be enough in 5 years.

**sky.cactus** 12:17
The compressed address stuff is an attempt at backward compatibility during the transition.

**axic3354** 12:18
"during transition" which will last years 🙂

**norswap** 12:19
What does "entropy" refer to here?

**norswap** 12:20
It's probably impossible to prevent the compressed addresses from colliding with legacy addresses right?

**potuz** 12:21
you can prevent this happening if legacy addresses do not use the entire 160bits

**potuz** 12:21
but what you cannot prevent for sure is two 32 bytes addresses colliding in their shrinked form

**norswap** 12:22
Going back to the original formulation, if you map 32 bytes numbers to 32 bytes number, but the valid pool of images is only say `2^(20*8)` items, then your `is_mapped(uint32B)`  predicate returns a false positive with probability `1/(2^(12*8))`

**norswap** 12:22
So even "not using the entire 160 bits" is not enough if you don't tolerate false positives.

**norswap** 12:25
Of course, that probability is fairly small...

**kevaundray** 12:29
Do you mean:

- Let K = Sha256(Address32)
- Remove first 12 bytes from K to make TK (TK is now 20 bytes)
- Let K' = Sha256(TK)
- Let NewAddress = First 12 bytes of K' || TK

?

**axic3354** 13:10
I mean to make some bytes of the 20-byte address a checksum. Potentially the checksum has to refer to the rest of the publicly visible bits, otherwise it is not possible to distinguish them without knowing the long form.

i.e. `compressed = C || TK` where `TK` is 17 bytes and zero padded on the left, and `C` is the "checksum" of `TK`, shrunk to 3 bytes.

(In this I use the vague checksum word, but can be part of a hash, etc. And use the arbitrary 3-bytes prefix, but have no claim whether that is adequate or not.)


### 2021-07-16

**alyeska_97** 18:44
I had a question about ZK-STARKS - in this article Vitalik created: https://vitalik.ca/general/2017/11/09/starks_part_1.html, he talks about how it is tough to mock a polynomial P(x) of degree N, since any two polynomials of degree N will agree at most on N points. If the range of the domain verified is >> N, then it is not feasible to "recreate" a polynomial to satisfy a ZK-STARK.

However, one problem has been bugging me - the prover is the one who creates the merkel tree that contains the values of the polynomial (`P(x)`) and the multiplier of Z(x) to get P(x) (`D(x)`). Since the values of Z(x) are public knowledge, instead of trying to create a polynomial, couldn't a crafty prover create a merkle tree where each value of `P(x)` is equal to each value of `Z(x)` and `D(x)` is always equal to 1? 

If I need to explain my question in more detail, my DM's are open 😄


### 2021-07-18

**yperbasis** 09:18
Vitalik highlights this problem at the end of Part I and addresses it in Part II, so read on 🙂


### 2021-07-23

**jordan16452** 21:49
Working on a customizable-load hashing algo, the more power you allocate, the more secure the hash is

**jordan16452** 22:02
Ok... just made the algo, how secure your hash is is up to you https://github.com/jordan69420/Custom-load/tree/main


### 2021-07-24

**jordan16452** 20:23
anyone want me to do some cryptography or something? I am rlly bored, and I need some eth to hire an html dev, cause I can encrypt stuff, but I cant make stuff look pretty


### 2021-07-28

**mariusvanderwijden** 14:44
I don't think rolling your own cryptography without a security proof is good. You can take a look at gitcoin for work 💪


### 2021-07-30

**jordan16452** 21:10
Will do


### 2021-08-08

**t0biiiiii** 14:57
Is there a discord server or any other form of forum/chat/whatever dedicated to zero knowledge proofs and zk rollups?

Or if I have questions concerning zks, where would be the best place to ask them?

**ssh4098** 16:10
you can try the zengo x research telegram or the zk podcast telegram


### 2021-08-09

**ghosts_in_the_code** 08:50
I'm not sure this exists yet but it would be hugely beneficial to have.

**ghosts_in_the_code** 08:51
Esp. if you can get all the existing teams in it.


### 2021-08-30

**ghosts_in_the_code** 18:35
https://www.gwern.net/docs/www/eprint.iacr.org/d64c7bc76433490220640bfc59cfdb6c61d7e311.pdf
Author claims this can also be used so that smart contract conditions can trigger file unlocks

**ghosts_in_the_code** 18:35
Keen to know what people here think - is it feasible / what are the challenges

**pipermerriam** 18:37
A more specific question will get you better engagement.  As it's stated, your question seems to be asking others to do the work of understanding the topic and then breaking it down for you which is not really inline with the way discussions on this server work....

**sky.cactus** 18:37
Eh, I think in the case of cryptography that is often necessary.

**sky.cactus** 18:37
There are *very* few people in the world who understand cryptography well enough to evaluate a novel concept, and it is unrealistic for everyone to go "learn cryptography".

**ghosts_in_the_code** 18:38
Okay then just - is it feasible? I don't fully understand witness encryption (just started reading up) but it looks really cool. Main concern I have is with how it handles difficulty adjustments

**ghosts_in_the_code** 18:38
Seems approximation / handwavey

**sky.cactus** 18:39
I generally agree with Piper's sentiment, as we do get a lot of such questions in this server, but I feel like that class of questions is appropriate beyond a certain minimum threshold of understanding where you really do need an expert that you probably can't find anywhere else.

**sky.cactus** 18:39
On the flip side, I can appreciate the desire to not have to draw a fuzzy line where "Is X possible?" is acceptable in some contexts but not others.

**pipermerriam** 18:40
Yeah, don't take my statement as a fundamental axiom

**ghosts_in_the_code** 18:40
I'm happy to summarise what I've understood of it so far but didn't want to in case I get it wrong

**pipermerriam** 18:41
feasible question is better.  Without having read the paper my gut reaction based on what I know is to say, "no", I can't imagine how this would work, but that answer doesn't mean much because... I didn't read the paper 🤣

**pipermerriam** 18:42
In this context does "unlocking" a file mean something like "decryption"?

**ghosts_in_the_code** 18:42
Haha makes sense. Witness encryption is broadly just - create a ciphertext that can be decrypted by only someone who has a solution to a hard problem (NP). And in this case that problem is blockchain

**ghosts_in_the_code** 18:42
Yup, finding out the key to decrypt the file

**sky.cactus** 18:44
The gist, as I understand it, is that you encrypt something with a key that is not yet known but will eventually be known.

**sky.cactus** 18:45
However, I'm quite confident the cryptography here is beyond me, it feels like it is in the realm of zkSNARK stuff (which is also beyond me).

**sky.cactus** 18:45
You are basically saying, "I want to encrypt this thing with the key that is returned by this function" where "this function" is something that hasn't been executed yet (and in this case, may take a very long time to execute).

**sky.cactus** 18:47
One can imagine a very weak similarity here to public key cryptography, where you are encrypting something with the public key.  In that case, the public key is the returned value from "the function" so definitely not a perfect analogy, but we can see how one can imagine a system where you can encrypt something without knowing the decryption key.

**ghosts_in_the_code** 18:48
Nice summary, thank you!

**sky.cactus** 18:50
Also potentially a very wrong summary.

**ghosts_in_the_code** 18:50
Nope, it's correct

**ghosts_in_the_code** 18:50
This is summary for witness encryption

**sky.cactus** 18:51
Well, correct only if witness encryption is actually a real thing that one can do.  😄

**sky.cactus** 18:51
I still classify witness encryption as black magic.

**ghosts_in_the_code** 18:51
Decryption key is found by someone who has solution to a hard problem. But you don't need to know this solution to encrypt

**ghosts_in_the_code** 18:51
Why

**sky.cactus** 18:51
Because it makes no sense to my brain how that can be possible.

**sky.cactus** 18:52
If I accept that witness encryption is a thing, the leap to using Bitcoin's hashing function as "the function" is actually quite easy for me.

**sky.cactus** 18:52
It is the first leap to witness encryption that I cannot grok.

**ghosts_in_the_code** 18:53
I will read more and see if I can understand how they do it then :)

**ghosts_in_the_code** 18:53
Witness encryption isn't invented by authors of this paper though

**sky.cactus** 18:54
No, but it is invented by other humans outside of my knowledge network.  😆

**sky.cactus** 18:54
My knowledge network doesn't have a lot of cryptographer nodes, and I haven't heard of any of them talking about witness encryption.  This doesn't mean it isn't real, only that if it is it exists outside of my knowledge network at the moment.

**sky.cactus** 18:55
Thus, it is black magic.  😄

**ghosts_in_the_code** 19:04
This went above my head but does "this is being taught in UC Berkeley" count for legitimacy?
[attachment: lec18.pdf]

**sky.cactus** 19:05
No.  UC Berkeley is not within my knowledge network.  🙂

**ghosts_in_the_code** 19:06
For cryptography I'd rather trust "these cryptographers all consider each other reputable" than "I know this cryptographer well" cause I don't know how to evaluate a good or bad cryptographer :)

**ghosts_in_the_code** 19:07
Bad = good but makes mistakes, not bad sorry


### 2021-08-31

**sky.cactus** 04:58
<@488328812501663744> Please post whatever you learn here.  I'm very curious if witness encryption is actually possible.  Combining it with blockchain state transition functions, it opens a number of doors for some fancy stuff one could build on top of it.

**sky.cactus** 04:59
A simple example is that it simplifies commit-reveal schemes *greatly* from a UX standpoint.

**sky.cactus** 05:00
Rather than needing to first commit, then wait, then reveal you can instead commit a witness encrypted thing and then have it be revealed by bots after the triggering event occurs.

**sky.cactus** 05:00
My suspicion is that going from "it is theoretically possible to turn any function into a witness function" to "actually turning a full Ethereum client into a witness function" is a pretty huge leap though.

**treyzania** 05:00
iirc there was a construction based on multilinear maps

**treyzania** 05:01
but we don't have multilinear maps yet

**sky.cactus** 05:01
"We" meaning humanity?

**treyzania** 05:01
yeah

**sky.cactus** 05:01
Hmm, so it is purely theoretic at this point?

**treyzania** 05:01
unfortunately yeah

**treyzania** 05:01
ikr

**treyzania** 05:02
multilinear maps also gives us iO, which would make privacy *very* easy and *very* expressive

**treyzania** 05:03
¯\_(ツ)_/¯

**treyzania** 05:03
but guess we'll have to wait

**sky.cactus** 05:03
Can't we just point GPT-5 at the problem or something?  😬

**ghosts_in_the_code** 08:30
Will do. I think treyzania is correct though.


### 2021-09-14

**potuz** 11:17
I have a question: cryptography is great to prove that "I have done something". Is there a way to prove "I have done something before this given timestamp"? Even with a controlled error margin it'd be useful

**sky.cactus** 11:23
Yes, use a blockchain.

**sky.cactus** 11:23
Blockchains are *really good* at proving timestamps of things.

**potuz** 11:23
well, I want to use this so that a block proposer needs to prove that it submitted the block before a given timestamp, so relying on a blockchain doesn't work

**sky.cactus** 11:24
1. Create a file.
2. Hash the file.
3. Write the hash of the file to Ethereum block 12345.
4. Sometime later, reveal the file and point at the hash written at block 12345 to prove that you created the file prior to that block.

**sky.cactus** 11:24
Oh, you can't do this.

**potuz** 11:25
oh, so there's a theorem like this?

**sky.cactus** 11:25
This is a well known problem because you have a problem of not being able to identify whether the payload was sent and not received or not sent at all.

**sky.cactus** 11:25
Byzantine Generals problem.

**potuz** 11:26
Thanks for the keywords!


### 2021-09-23

**sky.cactus** 09:37
<@488328812501663744> Did you come across this in your research? 
 https://eprint.iacr.org/2015/838.pdf

**ghosts_in_the_code** 09:52
Thanks! Nope I didnt.

**experience_** 14:25
I was just gonna come here to post this 😄

**experience_** 14:26
I was discussing this with Micah in DMs when I came across that paper. I'm desperately looking for someone who could interpret it and let me know whether it gives any key to practical witness encryption, thought some people here might know?

**experience_** 14:27
It's extremely hard for a non-cryptographer to figure out whether the methods outlined in this paper are actually implementable to encrypt non-trivial messages without expending unrealistic computational power

**experience_** 14:28
So I'm also eager to know what interpretation you make of the above paper <@!488328812501663744>

**ghosts_in_the_code** 14:29
Nice

**ghosts_in_the_code** 14:29
I dont have any cryptography background, hopefully others can help

**ghosts_in_the_code** 15:04
This is practically implementable.
https://eprint.iacr.org/2015/1073.pdf

**experience_** 15:23
I saw that but it says "for algebraic languages", I have no idea what this means

**experience_** 15:24
Seems to be a limitation of some sort


### 2021-09-27

**kclowes** 19:08
Hey everyone - there is an issue with the py-evm codebase with (we think) points at infinity for ecrecover. Here is the issue to add a test case in ethereum/tests: https://github.com/ethereum/tests/issues/941. If you follow along to the bottom of that issue, you can see that those inputs correctly fail Geth’s validation here: https://github.com/ethereum/go-ethereum/blob/master/crypto/secp256k1/libsecp256k1/src/modules/recovery/main_impl.h#L120 . For py-evm, the underlying function that recovers the address can be found here: https://github.com/ethereum/eth-keys/blob/dd4f00a5d2f2b394665ccecc9817f753e58cc7bc/eth_keys/backends/native/ecdsa.py#L140. The `r` and `s` values from the test case generate a point of `(0, 0, 1)` for `Q` on line 161 in that same function: https://github.com/ethereum/eth-keys/blob/dd4f00a5d2f2b394665ccecc9817f753e58cc7bc/eth_keys/backends/native/ecdsa.py#L161 . In my searching, I’ve only found points at infinity represented by either `(1, 1, 0)` or `(1, -1, 0)` (For example: https://crypto.stackexchange.com/questions/41468/point-at-infinity-for-jacobian-coordinates). So I guess my questions are: 
1) what does the Jacobian point  `(0,  0, 1)`  represent if not a point at infinity?
2) Should we also be validating that `Q` does not equal the Jacobian points at infinity `(1, 1, 0)` and `(1, -1, 0)`?
/cc <@!343424945914904577>  - Piper said you have a good grasp on the underlying math and might be able to help 🙂

**kevaundray** 21:32
Not cc, but maybe this will help:

1) (0,0,1) in Jacobian coordinates would not be a point on secp256k1. 

Since you cannot represent the point at infinity in affine coordinates, one way to do this is to use a point that is not on the curve in the code, I think typically this would be (0,0) along with a flag to say “is infinity”.
This is not needed for jacobian coordinates however, since you can state a representation of the point at infinity. Typically this is (1,1,0). My guess is that it’s done this way for some optimisation purposes and as long as you’re careful to check the “is infinity” flag, it should be fine. I have only skimmed the Bitcoin code, so please take my guess with a grain of salt.

2) I believe so, also I think you want to be checking that r and s are not zero, r being zero is not a point on the curve, since that implies y^2 =7 but 7 is not a quadratic residue for secp256k1’s base field. s should not be zero, because this cancels out the R point in the equation to derive Q

To check for infinity, if you don’t have an “is infinity” flag, you may be able to get away with checking for (0,0,1) and (0,0,0), given that the rest of the code returns those points where it should. The latter point (0,0,0) occurs in jacobian_double

**kevaundray** 21:36
The go-ethereum code linked also checks for r and s to be non-zero. Although the check for “is infinity” is different since there is a “is infinity” flag

**kclowes** 22:14
Thank you, that helps a lot! I'll have to dig into the `is_infinity` flag, I don't think py-evm/eth-keys has that 🤔

**kevaundray** 22:29
It doesn’t, but you can probably check for the two internal representations (0,0,1) and (0,0,0). On mobile right now, but I checked the jacobian file and it seems to be those two points that are hard coded to represent ♾


### 2021-09-28

**kclowes** 03:08
Aha! That was one of the missing pieces. Thank you!

**potuz** 16:30
That's an odd choice, `(0,0,0)` I guess is fine cause it's not even a point in the projective plane, but choosing a valid point in the plane which is not in the curve to represent another point in the plane is weird. As far as I know for elliptic curves in Weierstrass form people typically use homogeneous coordinates which would lead to `(0,1,0)` being at infinity, or Jacobian coordinates which would lead to `(1,1,0)`.

**kclowes** 22:45
Yeah, I'm not sure of the reasoning behind picking `(0, 0, 1)` there. I'm going to explore returning the Jacobian `(1, 1, 0)` and see what breaks downstream, or I also like the idea of adding an `is_infinity` flag


### 2021-10-07

**pipermerriam** 17:22
If there's anyone here with an adequate understanding of the underlying math to give a review of https://github.com/ethereum/eth-keys/pull/76 it would be appreciated.

**kevaundray** 19:32
I added a comment on the PR,  I have not used python in any meaningful capacity, so I did not comment on about half of the PR

**kevaundray** 19:35
It might make sense to split this PR into two:

- First one to push just the bug fix in a naive way (without breaking any assumptions the library is making for example)
- Second to make improvements on the code

**sky.cactus** 20:15
I'm a huge fan of this strategy in general for PRs.  Code cleanup/refactoring in separate PRs from bug fixes in separate PRs from feature additions is great for reviewability.


### 2021-10-08

**potuz** 02:10
I'm curious why is `t>0` in your comment? I would have thought the points `(1,1,0)` and `(1,-1,0)` to be the same

**kevaundray** 09:35
Oh that should say more than or less than 0

**potuz** 09:56
AKA "different than"  😆

**kevaundray** 10:11
Yep! Im not sure why I was trying to write “> 0 or < 0”, instead of just writing != 0 . Thanks for spotting 😄

**potuz** 10:19
more importantly, something that strikes me as surprising from your comment though, is that most (if not all) mathematical software that I know will represent points internally in a normalized manner. So for example if you were in homogeneous coordinates and wanted to represent the point `(x:y:z)` in the patch where `x != 0` then you would either consider the unique representation with `x=1` if you are over a field, or divide by the gcd if you are over a domain. Something similar is adopted for Jacobian coordinates. So I would have expected the same to hold here, so that it would be a non-issue to compare two different representations of the same point. But I haven't read a single line of this code nor the PR, just pointing that storing points in a non-normalized way is non kosher. At the very least Sage, Singular and Macaulay 2 do this, specifically for elliptic curves as well.

**kevaundray** 10:55
My understanding was that points represented using projective co-ordinates should not be considered to be normalised. For example, here is an equals function on projective co-ordinates in code I've recently looked at: https://github.com/zkcrypto/bls12_381/blob/main/src/g1.rs#L465

**kevaundray** 10:57
Maybe it is the case in mathematical software that they are always normalised (?) I've not used enough of them to say

**kevaundray** 11:01
Here is also the (batch) normalise method in that repo: <https://github.com/zkcrypto/bls12_381/blob/main/src/g1.rs#L769> I think we want to avoid frequently normalising in code because the main driving point for using Projective instead of  Affine co-ordinates is that you can avoid field inversions when doing point arithmetics, which are expensive

**potuz** 11:35
Here's the constructor that ultimately gets called in Sage when you construct a point in an elliptic curve, it doesn't matter what coordinate system you use. I highlighted the line with the normalization
https://github.com/sagemath/sage/blob/develop/src/sage/schemes/projective/projective_point.py#L1002
This holds actually for any projective scheme. And Sage is built upon other software that actually handles the computations, so those have also normalized internal representations. But these are mostly symbolic math software. I am not acquainted (at all) with cryptographic libraries, so as you point the norm may be different than in the math community

**kevaundray** 11:51
To be clear, does it also normalise after each operation? 

In the library I linked, I think it’s also the same ; you can only construct a projective point from an affine point, but it’s not guaranteed that it stays normalised after each operation

**potuz** 11:57
Yeah, that's the internal representation of the point, but the normalization depends on the base ring so you'll have to track the corresponding class

**potuz** 12:01
You could argue the same for points on the affine line: all libraries I know would store rational points by coprime pairs even though it's not necessary in principle

**sky.cactus** 13:28
My library just stores Jacobian points as `{ x, y, z }`, and Affine points as `{ x, y }`... is that wrong?

**kevaundray** 14:04
This is correct to me!


### 2021-10-11

**norswap** 23:10
I'm trying to understand the scheme at https://dankradfeist.de/ethereum/cryptography/2021/06/18/pcs-multiproofs.html
Is it correct to say that the scheme can only be applied with EC curves whose finite field has order `p` such that `p-1 % 256 == 0` ? (where 256 is the project width for Verkle tree)

The reasoning being that the scheme relies on having 256 roots of unity available which is only possible in the above case: if `p - 1` and 256 are not coprime, then the only Nth root of unity (here N = 256) is 1, at least according to https://crypto.stackexchange.com/questions/63614

**potuz** 23:31
Didn't read the scheme, but the SE post is misleading to say the least. There's a leap from `n` and `q-1` being coprime to `n` divides `q-1`. In general in a finite field of `q` element, there are `gcd(n, q-1)`  n-th roots of unity.  Now  the finite field has order `q = p^k` for `p` prime and `k` some positive integer number. If `p` is not the prime 2, then certainly you will have at least two 256-roots of unity  in F_q since q-1 is even. Your scheme though seems to require that you have 256 distinct roots of unity (I am assuming d=256 in the example you have in mind). And this can only happen indeed if 256 divides q-1.

**potuz** 23:39
~~Edit: a browse of the scheme and is not clear to me that you need 256 distinct roots of unity, it seems to use that you have one w which is a 256 root of unity. which is weaker.~~ He does seem to imply that w^0, ... w^{d-1} are distinct, so you really want to have 256 dividing q-1.


### 2021-10-12

**norswap** 00:09
that's my understanding as well
interesting note on the number of roots 👍

**norswap** 00:11
my issue with all this is that I was prototyping the scheme using SECP256K1 because I have no Java implementation of Bandersnatch, but the field order for SECP256K1 does not match that condition
I have other things to build before getting there, but I guess I'll have to implement the curve myself — I'm not exactly sure how involved that is (or isn't)

**0xjepsen** 18:00
this is a good paper on Lattice based cryptography which i am learning about. https://eprint.iacr.org/2015/938.pdf

**0xjepsen** 18:05
Also a math professor at my university has written this very amazing C++ library for computing combinatorial objects. I have used it exhaustively generate irreducible polynomials in certain Galois Fields, but it also can used to for elliptic curve fields and many more abstract operations. https://github.com/abetten/orbiter


### 2021-10-14

**potuz** 15:53
<@!218397452309495809> do you have a working link to the scheme? I think you may be better off making the scheme working on BLS than changing the curve

**potuz** 15:54
I can take a look and try to give you points to evaluate other than roots of unity if that's doable...

**potuz** 17:00
This one works <https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html>

**potuz** 17:06
reading that it seems that the condition that the points where you are evaluating the commitment are constructed from roots of unit is a computational optimization, and not a theoretical imposition. So I'm not sure if you are after a PoC or an actual optimized implementation, but in principle you can interpolate a polynomial passing through any 256 points and you can use that scheme.

**kevaundray** 18:00
yeah you do not need to use the domain \omega^0, \omega, ....\omega^{d-1} where \omega is a 256th root of unity. In the new scheme, the domain is 0,1,...255

**kevaundray** 18:02
Because the roots of unity form a group and the domain 0,1,...255 does not, the part about dividing on the domain is more involved

**potuz** 18:05
Yep, so it seems this can be carried out on any curve given any arbitrary set of distinct points

**kevaundray** 18:05
The scheme sticks to evaluation form for polynomials, but if you want to just do a PoC, you can IFFT to get the polynomial in monomial basis, then have the polynomial commitment scheme be on polynomials in monomial basis. This way might be faster to get going because dividing on the domain is replaced with polynomial division which you can copy and paste from some repo, and IFFT is also something that I think can be copy and pasted


### 2021-10-15

**norswap** 15:39
Yeah I think I can compute the Lagrange polynomials without the roots of unity on SECKP256k1 (which is what I was using before) or some other curve
I was thinking about doing that if implementing Bandersnatch proved too challenging

I have a partially working implementation right now (it works to validate pedersen commitments but fails in the inner vector proof)
the downside is that it's much slower, because I implemented all operations naively, I can probably implement the endomorphism (such a funny thing to say when I don't even know what an endormorphism is) to speed up multiplication and see if that helps

**norswap** 15:40
what "new scheme" are you referring to?

**kevaundray** 17:02
I was referring to the scheme with IPA

**kevaundray** 17:02
Vs the scheme that used KZG

**norswap** 21:47
verkle tree commitment proofs


### 2021-10-16

**norswap** 11:41
https://twitter.com/claudiorlandi/status/1448950438104080396
Bulletproofs proved non-malleable — well that's a relief


### 2021-10-20

**kclowes** 17:02
<@!427491045308235776> Would you mind taking one more look at this PR when you get a chance: https://github.com/ethereum/eth-keys/pull/76 ? There's one outstanding question on whether or not we should be checking for the point at infinity representation as well as the identity points

**potuz** 17:44
I didn't understand the choice you made for those points in that PR. If by "identity" you mean the identity element for the group operation in the EC, then that point is the point at infinity. If you choose Jacobian coordinates then this point is  (1,1,0) or any of the other representations (t^2,t^3, 0) for any non-zero t. But (0,0,1) is not that point, and (0,0,0) is not even a point in the plane.

**potuz** 17:56
By the way, perhaps we are talking about different things so I'll be very explicit, typically one takes an elliptic curve in Weierstrass form 
`y^2 = x^3 + a  x + b` and we complete it by replacing `y -> y / z^3` and `x -> x / z^2 `. Now you clear denominators and that equation is written as

**potuz** 17:56
`y^2 = x^3 + a x z^4 + b z^6 `

**potuz** 17:56
so the point (0,0,1) is not even in that curve

**kclowes** 17:58
Thanks for taking a look. Did you see the review on the PR here: https://github.com/ethereum/eth-keys/pull/76#issuecomment-938089646 ? Originally, I changed the code to return (1, 1, 0) and then check for that point, but that introduced a few bugs that are outlined in the comment

**potuz** 18:00
yeah I remember <@!427491045308235776>'s comment, and admittedly I didn't look at the code, but it is very weird to use a point outside the curve, and a point outside the plane to represent a point in the curve. This can certainly lead to subtle bugs. Mostly cause one of these points is the origin in the original affine xy plane.

**potuz** 18:01
I would have expected that the right approach to check if any given point (x,y,z) is the point at infinity would be to check if z = 0, then that x, y  = t^2, t^3 for some t. Equivalently that y^2 = x^3.

**kclowes** 18:02
Yeah, I'm not sure why those points were chosen. I think the original code is <@!273808422753796097> 's 🙂

**potuz** 18:09
But also assuming that you are using the representation in Weierstrass form mentioned above, then the point at infinity happens when z=0, not when y=0. The point at infinity is not in the open plane y=0 (again reading your reply to carver)

**kevaundray** 19:48
Yep, it looks good to me. If I'm reading correctly, it now reverts back to returning (0,0,1) or (0,0,0) and to check for the identity point we just check for either of those. 

Does the signature test that was failing before pass (the original issue)?

**kevaundray** 19:57
I believe we need to choose a distinguished point which acts as the identity point, it's just that we always usually choose the points at infinity.  The points listed were chosen are the distinguished points, but they are not the points at infinity. My guess is that there are two of them, so that when debugging you can determine if the error occurred when doubling or in another operation.

It's possible to change to the points at infinity, I think it should probably be done in another PR since the issue seems to be orthogonal to the original bug.

**potuz** 21:05
My complaint is that the points aren't even points on the curve :)

**kclowes** 21:14
Yep, changed it back to the original points, and that does fix the original issue when I check for those points. Thanks again for looking!

**kclowes** 22:02
I'll add an issue to change to the points at infinity rather than using the distinguished point. Thanks for the help <@!427491045308235776> and <@!755590043632140352> !

**potuz** 22:13
So my issue is purely mathematical and not about implementation: you can choose any point in the curve to be the identity of the curve. If you choose any point that is not the point at infinity in Jacobian coordinates then good luck implementing the group operation other than 1) change coordinates do that your chosen point goes to infinity 2) perform the operation in the Jacobian coordinates and 3) change back. 
But even if you go all the way to do this. Your chosen point needs to be a point in the curve, which is not the case here. I understand that this at an implementation level can make sense since  it's just a point to check against, but I'm convinced that this choice is subject to a number of bugs. For example a) what does the program give me for the sum of (0,0,0) and (1,1,0)? Either of those two could be an answer here. And b) people  may start reading the code and assume incorrectly that points are points in the curve, so if they read (0,0,1) as the identity, it's justifiable that they'll assume that coordinates are homogeneous and therefore the group operation is carried in those coordinates.

**potuz** 22:21
My guess is that the implementation is that points are given by two coordinates only and then it's fine that the identity element is not representable this way (since it's not in the plane) and then we need to choose anything to represent it. And yes (0,0) makes sense. I just wouldn't call that the point (0,0,0) nor (0,0,1) anywhere in the code


### 2021-10-21

**sky.cactus** 05:16
~~Converting from Jacobian to Affine is pretty easy, so I just do that before checking against (0,0).  However, I may be doing it wrong.~~  I lied.  I actually check if it is at infinity while it is a Jacobian point.  It appears I do thisk because it is necessary when converting a jacobian point to an affine point, so I *can't* convert first then check.

**potuz** 09:42
The Jacobian or homogeneous coordinates cover the whole projective plane. The afffine coordinates cover this minus a line at infinity. If you give me a point of the projective plane that is not on this line, and therefore is in the affine plane, then it is trivial as you say to find the affine coordinates. But the identity element is not in the afffine plane so you can't express it in affine coordinates.

**kclowes** 16:51
<@!301186049323958275> do you have a link to your implementation that I could take a look at?

**sky.cactus** 16:52
<https://github.com/Zoltu/ethereum-crypto>


### 2021-12-16

**Deleted User** 17:31
Anyone know what the origin of using "she" for unknown people in cryptography comes from? I've seen/heard it a few times

**daniellehrner** 19:14
I don't know the answer, but my guess would be that it refers to Alice. Who is, normally together with Bob, used as placeholder for sender and receiver of cryptographic messages.

**Deleted User** 19:20
that's my guess too but I've been looking around and can't even find anyone mentioning this little quirk at all

**Deleted User** 19:20
top tier fun fact though


### 2021-12-27

**sky.cactus** 20:01
OH: That feeling when you learn that elliptic curves cryptography involves things that are neither elliptical nor curved.  😆


### 2022-01-01

**sky.cactus** 08:26
Is there such a thing as VDF encryption?

**sky.cactus** 08:27
I want to encrypt something such that the *solution* to a VDF is the decryption key (or part of it at least), but I want to be able to encrypt the data prior to knowing the solution.

**sky.cactus** 08:28
I *think* witness encryption is something along these lines, but I'm wondering if there is a more simple primitive that would work with a VDF specifically rather than requiring some more complex problem to solve.


### 2022-01-02

**.vbuterin** 21:34
Yeah, I think there are some VDF designs that explicitly support encrypt-to-output

**.vbuterin** 21:34
Also, of course there's good old timelock encryption

**.vbuterin** 21:34
Which does that, except with the property that whoever created the instance can decrypt anything immediately


### 2022-01-03

**sky.cactus** 01:13
I specifically need something where *no one* can decrypt until after a period of time.

**sky.cactus** 01:13
This would include a colluding set of keyholders.

**sky.cactus** 01:14
Have any details or links to details about this?

**sky.cactus** 01:17
The idea is that the encryption would be done by a computer running some audited code in some sort of secure environment (e.g., SGX) and the keys would immediately be thrown away and the output would become decryptable at some point later.


### 2022-01-05

**.vbuterin** 18:58
Ask Justin?

**.vbuterin** 18:59
Well if you have a secure environment that is capable of throwing away the keys then you could just use timelock encryption

**.vbuterin** 19:00
The encrypt-to-VDF stuff is solving a harder problem, where there is a VDF and then some unrelated party who can't influence the VDF input has data that they want to encrypt to the output

**sky.cactus** 19:13
What do you mean by timelock encryption here if not what I am describing or a multisig?

**sky.cactus** 19:14
This is what I want.  I want to encrypt something and publish it to the world and be certain that anyone can decrypt it in the future, but no one can decrypt it today.

**sky.cactus** 19:15
By running in SGX and deleting the data and keys, there is a point-in-time trust of SGX, but not an ongoing trust of SGX (which greatly reduces the normal SGX risks).

**.vbuterin** 19:16
right, so with timelock encryption you can do that if you can convince people to solve your own VDF instance

**.vbuterin** 19:16
If you want everyone doing this to share a VDF instance (eg. use the ethereum one), then you can't

**.vbuterin** 19:16
And you need encrypt-to-VDF

**.vbuterin** 19:16
<@!269786774660710400>

**.vbuterin** 19:16
What's the latest on VDF schemes that support encrypt-to-output?

**sky.cactus** 20:03
As soon as one person solves the VDF they can choose to share the result.  In my case, it can be assumed that sharing the result is desired by almost everyone, so there isn't a worry that people will keep the results to themselves.

**sky.cactus** 20:04
Or are you saying that you can only decrypt by solving the entire VDF yourself, you can't "share the decryption key" later or prove that the result you present is the encrypted data?


### 2022-01-06

**justindrake** 07:55
<@!301186049323958275> There's a super simple and elegant scheme that allows anyone to encrypt arbitrary messages to future values of a threshold BLS randomness beacon like Drand (https://drand.love). Basically, anyone can encrypt a message to the `n`th  round of Drand, and as soon as the beacon produces the `n`th random output (scheduled to happen at a well-defined point in time) anyone can immediately decrypt the corresponding encrypted messages. Encryption and decryption are cheap and don't require special hardware like VDF evaluators. The main downside is the threshold assumption: you're trusting a `t`-of-`n` committee (`n` is roughly 20 for Drand). If the threshold assumption is not acceptable then I'm happy to expand on time-based cryptographic primitives (like delay encryption https://eprint.iacr.org/2020/638.pdf and homomorphic timelock puzzles https://eprint.iacr.org/2019/635.pdf).

**sky.cactus** 08:33
Can something similar be done with the Beacon chain RANDAO, or does the thing need to be designed specifically for this use case?

**sky.cactus** 08:33
I do like the idea of drand, and it *may* work for my specific use case.  However, I do not like the assumption of 20-person trust if it can be avoided.

**sky.cactus** 08:34
Do the other two you mentioned require everyone who wants to know the result do the full VDF, or can one person complete the VDF and then share their result with everyone (who can trustlessly verify it)?

**sky.cactus** 08:35
I guess the `V` in VDF implies you can skip to the last step once anyone has shared the result, but I want to make sure the encryption mechanism doesn't require all of the steps in-between.

**sky.cactus** 08:37
For the first paper, they answer it in the paper:
> When the auction key associated with the auction identifier is known, anyone in possession of it can decrypt all bids and determine the winner

**sky.cactus** 08:37
So I think that one would work for me.  Not a fan of trusted setups, but I think in this case that is quite reasonable.

**justindrake** 08:50
> Can something similar be done with the Beacon chain RANDAO

Not without very fancy cryptography (too fancy to be practical today) like witness encryption.

> Do the other two you mentioned require everyone who wants to know the result do the full VDF, or can one person complete the VDF and then share their result with everyone (who can trustlessly verify it)?

Delay encryption and homomorphic timelock puzzles only require one person to evaluate the VDF and then share the output and proof with everyone.

**justindrake** 09:10
**background on threshold BLS beacons**: You have `n` secret shares `s_i` held by `n` committee members where any `t` shares are sufficient to recover the master secret `s` by interpolation. The master secret is hidden in a public parameter `P = s * G_1`. In round `r` committee members are invited to release `s_i * hash_to_G2(r)` and the random output is `Q = s * hash_to_G2(r)` obtained by interpolation.

**key idea**: As the encrypter I'm going to hide a random 256-bit `nonce` that can be recovered by anyone once `Q` is public. Specifically, I'll publish `A = nonce * G1` and `B = nonce XOR sha256(nonce * e(P, hash_to_G2(r)))`. Notice that when `Q` is public `nonce` can be recovered as `B XOR sha256(e(A, Q))`. For actual encryption of a message `M` is suffices to encrypt against `nonce` (e.g. as `M XOR nonce`).

**justindrake** 10:07
Here's a more detailed writeup https://protocollabs.notion.site/protocollabs/Timelock-Encryption-drand-f5df65a54a6641dfa77f9b8168c9b90b


### 2022-02-09

**cryptocraftsman** 09:01
when we made a tranjaction on centralized exchange then this transjaction record is stored on blockchain or not. because in this case we don't have the private key?

**pietjepuk** 09:04
This server / channel it not for support questions, see <#745072678079168654>

**pietjepuk** 09:06
Cross-posting is also 🙅‍♂️


### 2022-02-14

**mratsim** 10:24
In the New sharding document (https://notes.ethereum.org/@dankrad/new_sharding)
> Compute KZG proofs for 32 MB of data in ~1s. This requires a 32-64 core CPU. I think a machine that is capable can be built for <5,000$, proof of concept to be implemented. According to conversations with Dag Arne Osvik, it’s likely possible to do this on a GPU much cheaper

How many (multi) scalar multiplication / (multi) pairings is that? I'm trying to get the sense of the optimizations I would need to do to get into that ballpark with my lib.
[attachment: unknown.png]

**mratsim** 10:26
GPUs aren't cheap anymore (if you can find them) and they are very expensive to rent.

**3xmd1559sporebraytondingo** 23:32
post-merge discrete GPUs may drop in price, and Apple silicon is only going to get more powerful: relying on one brand isn't nice but the M1X seems to be available (in stock) for those who can afford it. Would it have adequate performance?


### 2022-02-15

**mratsim** 09:54
Apple has no solution for GPGPU since they dropped OpenCL.

Also ARM hardware has a 2x inherent slwdown compared to x86 for bigint arithmetic due to lacking 64x64 -> 128 multiplication.

**mratsim** 10:01
I recently read something comparing pairings on ARM and x86 with timings (was it? https://uwspace.uwaterloo.ca/bitstream/handle/10012/6722/Grewal_Gurleen.pdf) but it was a paper from over a decade ago.
But even then current ARM needs 2 instruction for extended multiprecision multiplication (MU and UMULH: http://arith24.arithsymposium.org/slides/s2-liu.pdf)

Pretty sure there were some website with OpenSSL benchmarks somewhere at the release of M1.
[attachment: unknown.png]

**mratsim** 10:04
Now ARM CPU have the very big advantage of not being starved for registers.
Re: GPU, it's likely powerful enough. One way to be portable across Apple/Intel/AMD/Nvidia would be to target LLVM IR, and have LLVM JIT the GPU code, it can also target DX12 or OpenGL shaders.

That would require bundling LLVM but it would avoid having to bundle Cuda kernels on Windows (ethminer style) and installing OpenCL isn't straightforward as well (especially in CI).

**mratsim** 10:05
Also Apple is expensive as well.

**potuz** 12:09
What are the target processors for such comparison, if I remember correctly something like the A72 of a raspberry pi 4 could do both MUL and UMULH in parallel with a latency of 1 clock tick, the cost of having to use different registers to store the result and thus being able to pipeline them in parallel is minimal if you have 32 X registers

**mratsim** 14:25
oh interesting. That was a paper from 2010~2012. I don't remember a recent paper with pairings on ARM unfortunately. And I didn't get to add ARM assembly to my library yet.

**potuz** 14:28
pipelining for A64 is quite interesting, specially in the situation you're describing. I'm talking out of my butt, but I imagine you can perform a bunch of vector additions for example but are forced to do these multiplications in the scalar unit. So you can alternate NEON instructions at a latency/throughput of 3/2 with the scalar ones at a latency/throughput of 1/2  and be able to run them all in parallel since they use different units.

**potuz** 14:30
at least that's the situation when you do SHA256 with several buffers at a time

**mratsim** 14:35
you can also do this with SSE or AVX on x86 (but  not mixing both there are penalties).

But you need to change the representation of bigints to avoid carries

**mratsim** 14:36
I'll have to play with this https://github.com/MariusVanDerWijden/gpusnarks


### 2022-03-21

**rabia7933** 07:15
Hello 
I have been reading a publication on how trusted setups works by <@!273808422753796097> 
Although we have snarks construction with non-trusted setups too such as pickles by coda. why we are opting for trusted setups? is there any particular reason?

**sky.cactus** 07:39
Please don't cold mention people.  Many can answer that question beyond those 3 people (like JY above).


### 2022-03-22

**rabia7933** 11:24
on what basis we decide the degree of polynomial?


### 2022-03-24

**sauliusgrigaitis** 09:39
The blob (data) size decides the degree of the polynomial. The data is (directly or indirectly) in the coefficients of the polynomial, so the more data you have - the more (limited size) coefficients you need. And the number of coefficients is the degree of the polynomial.


### 2022-03-29

**jimjamlin** 23:53
Hey everybody! I have been working on an article exploring Program-Obfuscation in context of existing primitives and Ethereum with the research team at Mycelium to present a concentrated resource and alternative ways to conceive such a system. 

As Ethereum gradually begins to move beyond solving the Zero-Knowledge space it will become increasingly likely that further effort will be concentrated towards Program-Obfuscation. I believe having this resource and others will serve as an important foundation for this next stage. 

If anyone is interested in providing feedback or contributing to further developments in this field, please feel free to reach out.

https://mycelium.xyz/research/obfuscation-and-verification-of-functions/


### 2022-03-30

**rabia7933** 06:29
Thankyou:)


### 2022-05-09

**rjected** 18:17
Not sure if the right channel for this but I've been wondering: what is the current state of VDFs and applications to eth?

**rjected** 18:17
Any way to get involved or learn more?

**rjected** 18:18
refs: https://twitter.com/badcryptobitch/status/1523683367363149824
https://twitter.com/bryan_gillespie/status/1519145775967649793

**rjected** 18:20
I have a bit of background in VDFs but would love to know if anyone is currently working on VDFs or other delay crypto (witness encryption seems **very** promising for related use cases?), whether it's implementation, protocol design, applications, or theory


### 2022-05-10

**sky.cactus** 05:39
https://vdfresearch.org/


### 2022-05-11

**rjected** 18:29
cool! yeah ive read a lot of the stuff on there


### 2022-05-28

**chfast** 10:17
I'm investigating how many precompiles you can implement with OpenSSL.
1. I did priv key → address. Maybe ecrecover is possible too.
2. Can you do expmod?
3. Can you do the set of BN curve precompiles (up to pairing)?


### 2022-05-30

**sky.cactus** 13:11
Are delay encryption and/or homomorphic timelock puzzles solved pragmatically, or only theoretically?

**sky.cactus** 13:48
Actually, just delay encryption.  I think that is *exactly* what I need.

**justindrake** 15:06
It’s at the boundary between theoretical and practical 🙂 Someone could probably put in the R&D effort but we’re talking about a multimillion project by a dedicated team.

**sky.cactus** 15:13
That isn't what I would consider "at the boundary".  😬

**sky.cactus** 15:13
But I appreciate the honest answer.  🙂


### 2022-06-04

**killari.** 06:46
I have been reading about cryptographic accumulators (eg, RSA). They appear to be superior to Merkle trees in many ways. Is there some reason why they are not used more in the space? I think there's something I am missing about them? They are more complex than Merkle and the accumulator needs to be bigger than 256 bits to have the same security as an equivalent Merkle tree, but are those the only downsides?


### 2022-06-05

**ralexstokes** 15:28
RSA accumulators require a trusted setup, whereas Merkle trees do not


### 2022-06-06

**rjected** 01:51
there is stuff like utreexo (merkle tree dynamic accumulator) + class group accumulators as well

**rjected** 01:56
merkle trees are static accumulators naively


### 2022-06-24

**sky.cactus** 07:18
What is `v` in an Ethereum prefixed signed message?  Is it the y parity bit plus 27?

**sky.cactus** 07:18
AKA: `recovery_parameter + 27`?

**m.kalinin** 13:51
From https://eips.ethereum.org/EIPS/eip-155:
> `{0,1} + CHAIN_ID * 2 + 35` where `{0,1}` is the parity of the `y`

**sky.cactus** 13:54
That is for transactions, I'm trying to sign a message.

**m.kalinin** 13:55
ohhh, sorry

**sky.cactus** 13:55
I did find the answer, `y_parity + 27` was the magic.

**m.kalinin** 13:55
> The currently existing signature scheme using v = 27 and v = 28 remains valid and continues to operate under the same rules as it did previously.
From the same EIP, v = 27/28 is the old scheme, yes. And messages seem to use that old one


### 2022-07-15

**sky.cactus** 13:52
Is there a ZK construct that can easily recover an Ethereum address from an ECDSA signature that results in a proof that is easy to verify on Ethereum?

**ralexstokes** 15:12
why not just `ecrecover`?

**sky.cactus** 19:27
I need to prove ownership of an address that meets some requirement (e.g., has X ETH balance) without leaking any details about the address.

**sky.cactus** 19:28
I can create a merkle proof of the balance and verify that in a ZK proof, but I'm not sure if I can do an ECDSA recovery in a merkle proof.

**sky.cactus** 19:28
More specifically, I'm not sure I can do it easily/quickly.

**ralexstokes** 19:39
yeah the EC ops may be expensive inside a snark

**killari.** 20:54
https://github.com/0xPARC/circom-ecdsa


### 2022-08-09

**sky.cactus** 08:05
In light of recent events, what (if any) work has been done to speculate how Ethereum might be able to move to a privacy-first model?


### 2022-08-11

**chfast** 12:01
Is it parity or sign of y though?


### 2022-08-12

**sky.cactus** 07:02
I believe everything is done with unsigned integers, so there is no sign.

**chfast** 07:18
This is by analogy to real number where the curve is symmetric by X axis. The signature gives you x coordinate and therefore two matching points on the curve (one with positive and one with negative y coordinate). So you need additional 1 bit information to select one of these points.

**m.kalinin** 07:27
In field arithmetics you have a notion of `-a` (inverse element) where `a + (-a) = 0 (identity element)`. `{0, 1}` represents a fact of whether it's `y` or `-y` but I guess for field arithmetics it's the same as parity

**m.kalinin** 07:29
Though, I am not sure where "parity" term is coming from in this context

**chfast** 07:39
Ha! It looks you can check the least significant bit (I'd call it "parity") or check if point is `< p/2` ("sign"?). I believe we are using the second method so calling it "parity" instead of "sign" may be confusing.
https://crypto.stackexchange.com/questions/29429/determine-if-a-public-key-point-y-is-negative-or-positive-odd-or-even

**m.kalinin** 07:46
Ah, so, it's a parity of least significant bit

**m.kalinin** 07:48
So, there are two candidates for `y` and the parity bit shows the parity of the least significant bit of the right canidate

**sky.cactus** 08:02
Yes, this.


### 2022-08-13

**msolomon** 15:52
Given https://twitter.com/anomalroil/status/1558269374691250176, is timelock encryption now finally practical? I though it was only theoretical so this feels like a big deal, but I could definitely be missing something as I’m not an expert here (e.g. maybe the threshold assumption makes it less exciting?)

**justindrake** 17:35
It’s definitely a cool (and surprisingly simple and practical) construction but as you write it suffers from a threshold assumption.


### 2022-09-13

**paperliss** 04:27
I'm working on a project that is going to need a payment scaling solution. It involves 3rd parties collecting payment recites off-chain and then posting them in batches on-chain. I have yet to find great libraries for using STARK's in a blockchain context. Is there a good resource someone could point me to for this? Or should I be looking into plasma instead?

**sky.cactus** 10:04
I recommend looking into some of the ZK Rollups that are under development.  While none of them are (IMO) worthy of being called L2s yet (as they all are permissioned/trusted), the underlying tech behind them is quite sound.

**sky.cactus** 10:04
Some search terms: StarkWare, Cairo, Aztec, Circom, zkSync

**lapdo** 13:54
Hey everyone, I have recently started writing my MSc thesis on the Quantum Threat and Ethereum, but currently i am still writing my research proposal. I will be analysing the current cryptography methods that are used in Eth and see how one would be able to make the network quantum-safe by integrating the appropriate post-quantum cryptography methods (e.g. the four finalists announced by NIST and potential other ones that are relevant). After this, i will look at technological barriers for implementation (compatibility, trade-offs etc.), while also looking into organisational obstacles (soft/hard fork). Is there anyone in here that can give me some advice/guidance on this particular topic. Thank you very much!!

**pietjepuk** 15:22
Please don't cross-post.

**lapdo** 16:29
I am sorry, I just don’t know which specific server to post this.

**lapdo** 16:30
I initially presumed to post in here, but after searching ctrl f, I found that the topic of post quantum cryptography was mentioned in multiple servers, hence my action.


### 2022-09-27

**frozenfire.eth** 21:12
What would be the most gas-efficient approach to non-interactively proving knowledge of the preimage of a succinct (<=32 bytes) commitment on Ethereum, in a manner which is secure against frontrunning?


### 2022-09-28

**sky.cactus** 04:46
Commit reveal probably.

**frozenfire.eth** 04:46
Someone on the ZK podcast TG actually suggested a super good solution.

**sky.cactus** 04:46
I think the cheapest ZK proof verification is around 500,000 gas.

**frozenfire.eth** 04:47
The commitment can be an Ethereum address, and the proof can be a signature of any important parameters.

**frozenfire.eth** 04:48
Then you just ecrecover

**sky.cactus** 04:48
Oh, yeah.  If you can pick an arbitrary preimage then just "sign" something.

**frozenfire.eth** 04:49
The tricky part was figuring out a preimage that doesn't restrict the proof from varying.

**sky.cactus** 04:50
The idea here is that you just treat the preimage as a private key?

**sky.cactus** 04:51
IIRC, there are a handful of 32 byte values that aren't valid as private keys, so take care with that.

**frozenfire.eth** 04:52
The rough goal here is that I'm specifying an Ethereum address as the salt to a CREATE2-generated address, the init code for the contract being nothing more than a signature verification and a delegatecall to the signed target.

**frozenfire.eth** 04:54
So you can generate an address, have someone send to it, then have a wallet contract (e.g. an EIP-4337 wallet) drain any supported assets into your account in its ledger by deploying the code + providing its own function as a signed target.

**frozenfire.eth** 04:55
The overall point of which is that when using a pooled contract wallet which maintains a hidden ledger, you don't have to identify yourself to receive assets using a standard address.

**sky.cactus** 04:56
What do you mean by a "hidden ledger"?

**frozenfire.eth** 04:56
E.g. a ZK merkle ledger (viz. Tornado Nova)

**frozenfire.eth** 04:57
The assets in the consumed address are pulled into the wallet contract, and you perform a ZK merkle update to credit yourself.

**sky.cactus** 04:57
Ah, this is for depositing assets such that you define the withdraw address at deposit time but without linking deposit and withdraw?

**frozenfire.eth** 04:58
Not quite

**frozenfire.eth** 04:59
Think of this perhaps as having an unwitting sender create a deposit for you.

**frozenfire.eth** 04:59
The CREATE2-generated address acts as a sort of deposit note

**frozenfire.eth** 05:00
Since you're not deploying the contract until after the sender has made the transfer, they know nothing about that they're sending to an anonymity pool

**frozenfire.eth** 05:01
And, if this can all be done in init code, there's no runtime code actually stored in the deposit contract.

**sky.cactus** 05:02
Ooh, that is clever.

**frozenfire.eth** 05:02
Not even sure what it'd look like on etherscan, honestly. It'd probably require an archival node to see the history

**sky.cactus** 05:02
So you could do a centralized exchange withdraw directly to an anonymity pool?

**frozenfire.eth** 05:02
Yeah

**frozenfire.eth** 05:02
This is L1 private transfers in high-efficiency form, IMO

**sky.cactus** 05:02
The depositor would be able to link to the withdraw though, couldn't they?

**frozenfire.eth** 05:03
All they will see is the pool contract address and some proof data which specifies a merkle root transition

**frozenfire.eth** 05:04
And that'll only be after the fact.

**sky.cactus** 05:04
Do you have a more complete writeup of this design somewhere?

**frozenfire.eth** 05:04
https://github.com/TheFrozenFire/slurp This is where I'm working on it

**sky.cactus** 05:04
I'm not following it fully, and I suspect I'll need to see the full design to understand better.

**frozenfire.eth** 05:04
I'm currently ripping out the use of any ZK proof. That was early thinking.

**sky.cactus** 05:13
Someone else created a version of my deterministic deployment proxy that has support for salts, which it sounds like you need here.

**sky.cactus** 05:14
https://github.com/Arachnid/deterministic-deployment-proxy/

**frozenfire.eth** 05:15
Yeah, found that. 🙂

**sky.cactus** 05:17
Hmm, I'm still not following how exactly this works/provides privacy.  I think it would be helpful if the readme included an example with Alice, Bob, Carol, Dave, etc. going through the process and describing what each know at each point in time.


### 2022-09-29

**frozenfire.eth** 15:58
After following this rabbit hole further, I've realized that I've essentially reinvented EOA contract calls, but worse.

**jc6763** 17:06
FHE https://queue.acm.org/detail.cfm?id=3561800

**jc6763** 17:14
Might as well post this too https://vitalik.ca/general/2020/07/20/homomorphic.html


### 2022-10-15

**Deleted User** 11:58
Hello everyone, not sure if this is the right place for this but we are a group of academics wanting to try and look at some open theorems needing proving..at some point I came across 3 problems still open to be solved but cannot find the page again. Can anyone help please? Thanks🙏

**jwasinger** 17:51
Does anyone know the most optimal way to compute `x%y` where  x is a power of two, y is odd?

**potuz** 19:40
In which language/CPU? Perhaps someone can come up with a fancy mathematical argument using Euler's theorem or similar but I bet a beer that you can't beat the naive approach: it's just two scalar instructions in assembly: a SHL and a DIV


### 2022-10-16

**jwasinger** 01:35
Sorry I should specify that x and y are multiprecision numbers, x>y.

**jwasinger** 01:46
Hmm also not quite sure how shift would be applied here because the divisor isn't a power of 2.

**potuz** 04:30
Oh I was assuming you were doing scalar operations up to your register size, so the SHL is just to compute x which is a power of two. Yeah if your x and y do not fit in a single scalar register then perhaps there are smarter ways than performing the full division. I don't have a clue, will think if no one comes here with a reasonable answer, my first intuition would be  perhaps computing p=\phi(y) and replacing x=2^k by dividing k=p q + r and now your problem is computing 2^r % y which is surely scalar.


### 2022-10-26

**sky.cactus** 09:31
Lets say Alice, Bob, and Carol have a ZK STARK/SNARK contract that the two of them know the code for, but it isn't published publicly.  There is an on-chain verifier that has the root/hash (or whatever it is called) of the contract so either Alice, Bob, Carol is capable of generating a proof, but no one else is because they don't have the code.  Lets further assume that Alice, Bob, and Carol all have individual secrets (e.g., private keys).

**sky.cactus** 09:31
*Is there a mechanism by which one can make it so the only way for any of those three to prove that the contract with the root/hash in the on-chain verifier is for them to *also* reveal their individual secret?*

**sky.cactus** 09:32
The goal here is to make it so the contract is a private contract between the three parties, but if any of the three parties were to make the contract public it would reveal which of them betrayed the privacy agreement.  Bonus points if the party who leaked the code can be proven on-chain so they could be punished in some kind of staking game.


### 2022-10-27

**jsign** 16:29
"any of the three parties were to make the contract public": by that you mean someone post the code bytecode on-chain in a txn? (e.g: as calldata or blob?)

**sky.cactus** 16:30
Posts it anywhere that someone other than Alice, Bob, or Carol can see it.

**sky.cactus** 16:30
This could include on-chain, or off-chain.

**jsign** 16:34
The on-chain commitment is the root of that merkle tree. 
If Bob publishes the code on-chain, then Alice or Carol can generate a merkle proof that proves Bob was part of the deal. And the fact that the on-chain txn has his signature (of the code) makes him responsible for slashing?
Naive-ish solution since why on earth Alice, Bob or Carol would post on-chain a signed transaction with the bytecode.
[attachment: unknown.png]

**jsign** 16:35
I'd expect you're looking for a way for each of them to have a unique representation of the contract, such that if that is leaked it can uniquely identify "which of them" made the leak?

**sky.cactus** 16:35
Yes.

**jsign** 16:35
Cool yeah, that's interesting

**sky.cactus** 16:35
The goal is to make it so you can identify *who* leaked the contract.


### 2022-10-29

**killari.** 15:16
After couple of days thinking, I think this is an impossible task as the leaker can make a new zk circuit (and a new zk proof) that proves that some new set of data matches to the root hash without the users privatekey

**killari.** 15:24
if you disregard that, you can initially allow everyone to make their own contract, and submit a hash of its to the chain, and when making proofs, you make a proof that says that the zk circuit is one of the hashes provided to the contract (but you dont tell which one)

**sky.cactus** 18:45
You would need a way to prove that your version of the contract is functionally identical to the other participant's version of the contract.

**sky.cactus** 18:46
Maybe original contract is mutually shared, then salted, then you generate a proof that your root is the shared contract plus salt?

**killari.** 18:47
right, you can make zk proof of it in theory

**sky.cactus** 18:47
You would share the proof of "contract is just X + salt" off-chain, and after Alice, Bob, and Carol confirm they would mutually "start" the on-chain verifier (which would be inactive until all 3 had asserted that they have validated the proof).

**sky.cactus** 18:47
Pretty big "theory" here I think.  😬


### 2022-11-01

**emrah1760** 12:51
Hi All, is there a library that I can use that is offchain to perform bilinear pairings that pre-compiled smart contracts can verify? In other words, Etheruem has support for alt_bn128 groups while I can't find a library that does operations in the same group


### 2022-11-02

**yperbasis** 10:45
There're https://github.com/zcash-hackworks/bn, https://github.com/scipr-lab/libff, and https://github.com/ethereum/go-ethereum/tree/master/crypto/bn256


### 2022-11-23

**frozenfire.eth** 19:23
Does anyone know of a ZK-friendly encryption scheme which has the property that a public key can be used to encrypt a message into a succinct output, such that the holder of the private key can recover enough of the original message to find that message within a set of known messages?

But, knowing the set of known messages and the public key must not be itself enough (through brute force) to know which message the encrypted message corresponds to.


### 2022-11-24

**sky.cactus** 15:46
Couldn't you just encrypt the hash of the message?

**frozenfire.eth** 21:09
If an adversary knows the set of possible messages (as one does in this case), then `encrypt(pk, H(message))` can be computed for every possible message and then compared to ones which are otherwise published. This would reveal which message is being encrypted without having to know the private key.

**frozenfire.eth** 21:11
This would similarly be the case if one just includes entropy in the encryption process (`encrypt(pk, H(r + message))`), because the private key holder would need to know the entropy in order to know what message was encrypted.

The person publishing that encrypted message would have to publish both the entropy and the encrypted message, and so an adversary can just check every message with that entropy.

**frozenfire.eth** 21:19
I suppose maybe I could do `encrypt(pk, r + H(message))` where len(r) + len(H(message)) is constant. Then the output can be decrypted, r can be discarded, and H(message) can be used.


### 2022-11-25

**frozenfire.eth** 00:57
Still working through this, but I think that I'm leaning towards ECIES (https://en.wikipedia.org/wiki/Integrated_Encryption_Scheme) with XOR encryption.

**frozenfire.eth** 01:07
Since we just need to encrypt a single element, we should be able to just prove the relationship between a public key `A`, `bA`, and `bG`, and then prove `element XOR bA`, outputting `bG` and the XOR encrypted element.

**sky.cactus** 04:20
Maybe I am being dense, but how can you compute `encrypt(pk, H(message))` without the private key?

**frozenfire.eth** 20:16
I'm not sure if there are other strategies for encrypting a message for a public key, but ECIES seems to be the most straightforward.

**frozenfire.eth** 20:17
It's a non-interactive diffie-hellman, some sort of KDF if the message is more than one element, and then whatever encryption method makes the most sense.

**sky.cactus** 20:28
Does ECIES allow you to `verify_decryption(public_key, message)`?

**sky.cactus** 20:29
It feels like that would be necessary in order for `encrypt(pk, H(message))` to not work for your use case.

**frozenfire.eth** 20:30
In my particular use-case, I don't need to verify decryption. Only prove encryption correctness.

**sky.cactus** 20:30
Ah, I see.  It does because `encrypt(public_key, H(message)` is what is actually happening, not `encrypt(private_key, H(message))`.

**frozenfire.eth** 20:30
Yeah, should've been clear, `pk` is public key

**frozenfire.eth** 20:31
Apparently MACI already tackled the ECDH part: https://github.com/privacy-scaling-explorations/maci/blob/v1.1.0/circuits/circom/ecdh.circom

**sky.cactus** 20:31
You cannot share a secret between the sender and recipient I assume?

**sky.cactus** 20:33
This *feels* impossible, as the attacker has exactly the same set of information as the sender has.

**sky.cactus** 20:34
The attacker knows the public key of the recipient, and they know all of the possible messages.  Similarly, the sender knows the public key of the recipient, and they know all of the possible messages.

**frozenfire.eth** 20:34
It's a sort of three-party identity commit-reveal. Alice knows N identity commitments in a merkle tree (Semaphore). Bob proves he knows the preimage to an identity in that tree, and encrypts the commitment he's using, using Joe's public key. Joe can decrypt Bob's identity commitment if needed, and go to Alice to find out who Bob is.

**sky.cactus** 20:34
Unless "all possible messages" is too voluminous to brute force, it seems like the attacker can simply try every combination?

**frozenfire.eth** 20:35
Alice needs to not know which identity Bob is encrypting for Joe.

**frozenfire.eth** 20:36
But since Alice doesn't know Joe's private key, and ECIES takes a random input for the ECDH, Alice doesn't know what Bob's revealing to Joe until Joe tells Alice.

**sky.cactus** 20:37
So you want Bob to create a proof of knowledge that only Joe can read, but such that Joe can forward that proof to Alice.

**sky.cactus** 20:37
And the goal is to have that proof be as small as possible?  Or as fast to create as possible or as fast to verify as possible?

**sky.cactus** 20:38
The naive solution is a simple ZK Proof of knowledge encrypted against Joe's public key.

**frozenfire.eth** 20:38
Yup. That's what I'm doing.

**frozenfire.eth** 20:39
Bob constructs an identity and gives it to Alice, who includes it in a tree, which Bob then proves he knows a leaf of, and makes some claims about the identity's construction, plus encrypts his identity for Joe, who is able to reveal to Alice what Bob is using his identity for.

**frozenfire.eth** 20:40
Most of this is done in SNARKs

**frozenfire.eth** 20:41
To complicate things a bit, Joe is actually The Council of Joes, who use threshold decryption to recover Bob's identity. 🙂


### 2022-12-02

**samlafer** 16:25
Hello. Wondering if anyone here knows why EIP197 (bn254 pairing precompiled contract: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-197.md#encoding) encoded the imaginary part first (asking because I had bugs in my code because of it):
`Elements a * i + b of F_p^2 are encoded as two elements of F_p, (a, b)`


### 2022-12-03

**arxis75** 19:34
Hi. Noob question about transaction signatures: shouldn't the 'v'/'signature_y_parity' parameters take up to 4 different values, to support the case when R.x is > curve_order and < field_order? Thanx

**arxis75** 19:40
(curve and field orders refer to the secp256k1 elliptic curve)
(R.x refers to the x coordinate used to calculate r = R.x % curve_order)

**arxis75** 20:06
With a 4-values parameters, it would save at least one round of keccak256 to verify against the sender address, as the public Key would become deterministic from the signature.

**sky.cactus** 22:53
I believe `r`/`x` cannot be larger than base point order in Ethereum signatures.

**sky.cactus** 22:54
If it ends up greater than base point order, you should try again with a new nonce.


### 2022-12-04

**arxis75** 09:16
Is it even possible to retry with a new nonce? According to RFC6979, another user attempt with the same transaction would end up with the same invalid signature (same k), and unless the user tries out another transaction (he might have no clue of such a possibility), the user would basically be stuck.

**sky.cactus** 09:35
Yes.  The curve point that `x` is drawn from is just `basePoint * nonce`.  `nonce` here is just a random number.

**sky.cactus** 09:35
This is not the same as the transaction's `nonce`.  The signing stuff just signs over arbitrary bytes.  It doesn't have any understanding of the transaction parameters.

**arxis75** 09:39
I understand that. But still, this random nonce is generated according to RFC6979, so it is only pseudo-random. If you try to generate a new k from the same message hash and the same private key, don't you end up with the same k, and thus the same invalid r?

**sky.cactus** 09:46
You can deterministically iterate through nonces until you find a working one.

**sky.cactus** 09:46
I *think* that RFC even describes how somewhere...

**sky.cactus** 09:48
> The DSA and ECDSA standards mandate that, if r is zero, then a new k should be selected.  In that situation, this document specifies that the value k is "unsuitable", and the generation process shall keep on looping.

**sky.cactus** 09:52
See https://github.com/Zoltu/ethereum-crypto/blob/master/library/source/secp256k1.ts#L183-L204 for an example of how to generate a nonce.  First call to that function gets `0` as the last parameter, if that results in an invalid nonce then it gets called again with `1`, etc. until it finds one.

**sky.cactus** 09:53
The probability of hitting an invalid nonce is pragmatically 0 though, so you could just crash the app with a message that says "if you see this, please email me @ xxx and I'll pay you to release your private key and message to the public".

**sky.cactus** 09:53
The world desperately needs a test case for this particular code path (in all libraries).  Right now everyone writes it but no one can test it because it is unreachable in reality.

**sky.cactus** 09:54
(which is a hint that you shouldn't trust any single implementation of that code path, since no one can test it)

**arxis75** 09:57
Using p=211 and n=199 for example as field/curve orders for the y^2=x^3+7  would allow you to test such an event. But I agree with you that the probability of such an event is very low.

**sky.cactus** 09:58
True, if your library is generalized for any arbitrary ECDSA curve.

**sky.cactus** 09:58
Many are specific to one or a few curves though.

**sky.cactus** 10:00
I don't *think* it is worth it to generalize the library (which adds complexity/risk) just to be able to test a code path that likely won't ever be hit.  Though, I could be wrong on this particular trade.

**arxis75** 10:02
Yes, I understand the inherent risks of updating critical pieces of code just for handling this low-probability edge case. I was just being a bit pedantic, being myself in a process of re-coding the ethereum signing/verifying functions...
Anyway, thank you for the insight. 🙂


### 2022-12-14

**arxis75** 16:22
Hi Micah. A quick question about EIP1559: does `signature_y_parity` = `0x00` means `R.y` is odd or `R.y` is even? It is confusing for me as it is typed `bool` in the EIP1559, so I would expect `0x00` means `false` a.k.a odd, but this seems to contradict the old `v` parameter meaning (`v = y % 2`).

**sky.cactus** 16:23
`y_parity` is *not* the same as `v`.

**sky.cactus** 16:24
> `YParity` The parity (0 for even, 1 for odd) of the y-value of a secp256k1 signature.

**sky.cactus** 16:24
EIP-2930 has a better definition: <https://eips.ethereum.org/EIPS/eip-2930#specification>

**sky.cactus** 16:24
Which is where it first appeared in the protocol.

**arxis75** 16:25
Ok, so it is not a boolean, because parity = true(1) means even

**sky.cactus** 16:26
It is a `bit`.  😄

**sky.cactus** 16:26
The idea was to make code easy with `y % 2` instead of `!(y % 2)` or something.

**arxis75** 16:27
Ok, I get it. Thanks for the clarification! 🙂


### 2022-12-15

**arxis75** 18:10
Hi! Another question regarding ECDSA implementation for ethereum; have noticed that 2 "opposite" signatures are valid for the same (msg hash, privKey). k representing the random nonce, both following signatures seem to be valid:
Signature1:
    k1
    r1
    s1
    parity1
Signature2:
    k2 = -k1
    r2 = r1
    s2 = -s1
    parity2 = !parity1
Is there a criteria to favor one over the other, or are they both considered canonical/valid?


### 2022-12-21

**arxis75** 18:32
Hi Micah. Looking at the ``ethereum-crypto/library/source/secp256k1.ts`` code, I noticed that you choose to sometimes reverse ``s`` and consequently ``R.y``  in the ``sign`` function. The comment is: 
``// if there are multiple valid values of s, prefer the smaller one``
``const s = maybeS < basePointOrder / 2n ? maybeS : basePointOrder - maybeS`` [...]
Could you please explain that choice to me? Is this formally specified somewhere?

**arxis75** 18:39
Or is it just to speedup the double&add algo?

**sky.cactus** 19:16
IIRC (it was a while ago) this is an Ethereum thing to avoid needing 4 values for `v`?

**sky.cactus** 19:16
Though, I may be thinking about something else.

**sky.cactus** 19:17
Hmm, actually maybe that is the `if (point.x >= basePointOrder)` thing that I am thinking of.

**sky.cactus** 19:19
<@273808422753796097> probably remembers why `s` is changed if it ends up being greater than half of the base point order.

**.vbuterin** 19:19
It's to make signatures not malleable

**.vbuterin** 19:19
So to prevent third parties from changing the signature while the tx is inflight

**sky.cactus** 19:20
Meaning, two valid signatures for a single transaction?

**.vbuterin** 19:20
Yep

**.vbuterin** 19:20
Where third parties can flip which one it is

**.vbuterin** 19:20
Which could cause the included txhash to be different from the sent txhash

**.vbuterin** 19:20
Which would screw up ux

**sky.cactus** 19:20
Oh, you don't need the private key to flip between the two?

**.vbuterin** 19:20
No you don't

**sky.cactus** 19:21
Yeah, I see it now.  Thanks!

**.vbuterin** 19:21
With the private key, you can make almost 2**256 different valid signatures for each (tx, key) pair

**.vbuterin** 19:22
BLS is the only scheme we have (well technically lamport/winternitz too) which tries to have a "one valid signature per (message, key) combo" property

**sky.cactus** 19:23
That is a neat property.  Are there any big wins from it, or just "simplifies some things"?

**arxis75** 19:45
So should a node/wallet assume that signatures with ``s > PointOrder/2`` are invalid?  Since a specific bloc?

**arxis75** 20:59
Nevermind, I think I found the specification. It appeared in the EIP-2 for the Homestead hardfork (a while ago!) Thank you both for your kind help! 🙂


### 2022-12-23

**arxis75** 14:34
Hi Micah. In the following test of your recover function (r=1, s=1), I seem to find both a R and PubKey candidates that are on the curve and of the right order:
https://github.com/Zoltu/ethereum-crypto/blob/master/tests/source/index.ts#L487-L491
My solutions are:
``R = (1, 0x4218f20ae6c646b363db68605822fb14264ca8d2587fdd6fbc750d587e76a7ee)``
``PubKey  = (0xc37c38e15e2d375cb8b4dfc6b4202fb28c39acac38c268fdaf13e560f3b793c0, 0xdd50c04fe95fdb6ed527d8906b37aa63fc72eb07f5b9aa7abf41e1eb9a174f3a)``
Could you help me find out what is my mistake?

**sky.cactus** 14:37
~~IIRC, something is special about r=1,s=1.~~

**sky.cactus** 14:43
```ts
1^3 + 0 + 7 = 8
modularHasPerfectSquareRoot(8, 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f) == false
```

**sky.cactus** 14:45
I believe the magic is in https://mathworld.wolfram.com/LegendreSymbol.html which I never actually understood, just implemented.

**arxis75** 14:48
Weird....I find that sqrt(8) = 0x4218f20ae6c646b363db68605822fb14264ca8d2587fdd6fbc750d587e76a7ee modulo 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f...let me see...

**sky.cactus** 14:49
Does my library agree with that?

**sky.cactus** 14:49
Particluarly, does this function return true or false when passed those parameters?
```ts
export function modularHasPerfectSquareRoot(value: bigint, modulus: bigint) {
    if (value === 0n) throw new Error(`value cannot be 0`)
    // technically this can work for values greater than or equal to modulus, but we would need to deal with value % modulus == 0 then
    if (value >= modulus) throw new Error(`value (${value}) >= modulus (${modulus})`)
    const legendreSymbol = modularPower(value, (modulus - 1n) / 2n, modulus)
    // legendareSymbol will always be -1 or 1 here (0 is not possible because we don't allow value >= modulus)
    return legendreSymbol === 1n ? true : false
}
```

**sky.cactus** 14:50
Also, you should validate the test against another library.  Don't blindly trust my library!

**sky.cactus** 14:52
Especially on erroring when it shouldn't have, as I tended to make decisions that preferred incorrect failure over incorrect success.

**arxis75** 14:52
If FieldOrder%4 = 3, shouldn't it be x^(modulus+1)/4?

**sky.cactus** 14:52
Like the fact that that function just hard fails if `value` is greater than `modulus`.

**sky.cactus** 14:53
Shouldn't what be?

**sky.cactus** 14:54
Oh, the code isn't making it that far.

**arxis75** 14:54
Sorry, the square root of x: sqrt(x) = x^(modulus+1)/4

**sky.cactus** 14:54
That function is returning early with `undefined` because value == 0, modulus == 2, or `modularHasPerfectSquareRoot` returns false.

**sky.cactus** 14:54
So we don't even get to the point where we run the modular square root.

**sky.cactus** 14:56
If you aren't doing that check I think that is the problem.

**sky.cactus** 14:56
I'm going to go out on a limb here and suggest that that function will *always* return a value if you omit the `has perfect square` check.

**arxis75** 14:58
Ok. Maybe I missunderstand what a "perfect" square root is. I happen to simply have found a working square root % field order.

**sky.cactus** 14:58
You do appear to be correct that `0x4218f20ae6c646b363db68605822fb14264ca8d2587fdd6fbc750d587e76a7ee^2 mod 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f = 8`.  My guess is that the term "perfect square" means something different than one expects it to mean, which I have found to be common in cryptography.  😖

**sky.cactus** 14:59
https://math.stackexchange.com/a/2515595

**arxis75** 14:59
Ouch! I definitely need to read more on that requirement.

**sky.cactus** 15:01
My instinct is to assume that "perfect square" means "whole integer square", but perhaps within a finite field one can *always* find a whole integer square?

**sky.cactus** 15:01
I bet <@427491045308235776> knows what a "perfect square" in a finite field is.  😬

**sky.cactus** 15:01
Though, you can probably just look it up online.

**sky.cactus** 15:02
Or, again, maybe my code is wrong.  😬

**sky.cactus** 15:03
That SO answer suggests that maybe my code is wrong and I should not be erroring.

**kevaundray** 15:03
Hello 👋  I think it just means that it is a quadratic residue. Unlike the rational numbers, when you take a square root, you don't get a decimal number if it is not a "perfect square". So the square root either exists in the field or it does not

**sky.cactus** 15:04
Is `0x4218f20ae6c646b363db68605822fb14264ca8d2587fdd6fbc750d587e76a7ee` a perfect square of `8` in the finite field `0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f`?

**kevaundray** 15:04
I think this works depending on what the modulus is

**sky.cactus** 15:05
If you naively square the number mod field, you get `8`.  But I have some code I wrote a long time ago that checks to see if a value is a perfect square that is returning false.

**kevaundray** 15:06
Yeah I did this in a online python interpreter:

```python
a = 0x4218f20ae6c646b363db68605822fb14264ca8d2587fdd6fbc750d587e76a7ee
modulus = 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f

print((a * a) % modulus) // 8
```

**sky.cactus** 15:07
And that is sufficient to mean 8 is the perfect square of a?

**sky.cactus** 15:07
There aren't any other requirements that a must fulfil?

**potuz** 15:09
What does "unlike the rational numbers" mean here? 😬

**kevaundray** 15:12
We can say a number `x` is a perfect square, if you can find another number in the field `a` such that `a * a = x` modulo the prime

**kevaundray** 15:12
*real 😄

**sky.cactus** 15:12
In that case I have no idea why I have some code that claims to check if something is a perfect square that is returning `false` for those inputs.  😬

**sky.cactus** 15:13
Welcome to the land of cargo culting.

**sky.cactus** 15:13
Surely there is a good reason for it...

**kevaundray** 15:13
This is the modulus you are using `0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f`?

**sky.cactus** 15:14
It is a secp256k1 test case that claims the signature `r=1, s=1, recovery=0` is "invalid".

**kevaundray** 15:15
I think here you may want `modularPower(value, (modulus + 1n) / 4n, modulus)` I'll look for a reference

**sky.cactus** 15:16
That is what I do, but not until *after* checking `modularHasPerfectSquareRoot` (which may be a misnamed function!).

**potuz** 15:21
Got no clue what is your application but the very first check here is wrong, 0 is a square on any field

**sky.cactus** 15:22
It is for secp256k1 (ECDSA).

**sky.cactus** 15:22
And I believe `0` is not allowed in this context, and my guess (based on my knowledge of past me) is that it adds complexity if you try to make that function work for `0`.

**sky.cactus** 15:24
My current suspicion is that the function is named wrong.

**sky.cactus** 15:27
<@457453632254640140> My recommendation is to find another library and run that test case against it to see if it also says that the signature is invalid.  If it does, then it likely means my code is right in this case, but perhaps the function is named poorly.

**sky.cactus** 15:27
If 2+ libraries say that the signature `r:1,s:1,recovery:0` is valid, then it probably means my code is wrong (but in a safe way as it just means it'll fail when it should succeed, rather than succeeding when it should fail).

**arxis75** 15:30
Ok, will do. I might try to run that testcase in remix and keep you in touch. Thank you very much for your time!

**potuz** 15:38
I'm sorry <@301186049323958275> but I don't understand what your confusion is here, the code you posted there, modulo the little thing with zero, checks whether the Legendre symbol (v/m) == 1 (for v = value and m = modulus).  If m is prime then this is if and only if v is a square in the field F_m, which is precisely what the name indicates.

**potuz** 15:38
This is a result that goes back to Euler.

**sky.cactus** 15:39
So you think that function should not be returning `false` for `8, 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f`?

**potuz** 15:39
what is 8 and what is 0xffff.... ?

**sky.cactus** 15:40
`value=8, modulus = 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f`
For context: `0x4218f20ae6c646b363db68605822fb14264ca8d2587fdd6fbc750d587e76a7ee^2 mod 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f = 8`

**potuz** 15:40
if that equation is correct then yes, the function should return `true` for that pair

**potuz** 15:41
this is also asuming that the modulus is prime

**sky.cactus** 15:41
Presumably it is (modulus for secp256k1).

**potuz** 15:42
I do not know anything about cryptography, so got no clue what that curve is, but typically elliptic curves over finite fields are defined over F_q where q = p^k is a power of a prime,

**potuz** 15:44
and if it's referring not to the base field but to the field of invertible points the same applies, if it's a cyclic group then yes that m should be prime

**sky.cactus** 15:44
Internet seems to suggest that ECDSA field modulus has to be prime.

**potuz** 15:44
ok, so then your code above is correct

**potuz** 15:44
it checks that there exists a such that a*a = v in the field F_m

**sky.cactus** 15:45
<@457453632254640140> I just tested my code against `8, modulus` and I get back true.  🤔

**potuz** 15:45
so it should return true

**sky.cactus** 15:50
<@457453632254640140> The answer is the most terrifying answer possible.  😬

**sky.cactus** 15:50
That test is actually failing, but for some reason Jasmine is reporting it as a success.  😬

**sky.cactus** 15:52
Oh thank god.  Only two tests had the particular bug that caused Jasmine to not actually report on them.

**sky.cactus** 15:52
throws on invalid signature
throws on wrong message

**sky.cactus** 15:52
Hmm, that second one is still terrifying.

**sky.cactus** 15:52
Hopefully no one uses this code in production.  😬

**arxis75** 15:54
List your repo subscribers and reach out to them to inform them of an update?

**sky.cactus** 15:55
Need to figure out if it is a bug in the test or in the code first.

**sky.cactus** 15:59
Ah, I think the test was just testing something that it shouldn't have been.

**sky.cactus** 16:00
If you have a signature and a message hash, you can always* recover it to an address, it just won't recover to the address that signed the message.

**arxis75** 16:03
Yep. And unless one find a collision in the keccak256, the address check should always be enough.

**sky.cactus** 16:04
Would be nice to have a test case for invalid signature.  Apparently they are fairly rare though I guess?

**sky.cactus** 16:04
That is, it is non-trivial to find an `r,s` pair that is invalid.

**arxis75** 16:06
It might be impossible for a specific hash, without predefining the pubkey.

**sky.cactus** 16:55
<@457453632254640140> <https://github.com/Zoltu/ethereum-crypto/commit/da9516c5826cecb41258ea077ebdc59894e4b995> I did find one bug researching this.  Not super critical, but worth fixing none the less and it resulted in being able to write a test that actually fails.

**kevaundray** 17:09
<@301186049323958275> think I found the bug

**sky.cactus** 17:09
Too late, already found.  😆

**sky.cactus** 17:09
My test was incorrectly passing when it should have been failing.  😬

**kevaundray** 17:09
damn 😄

**kevaundray** 17:10
<@301186049323958275> Oh wait, so to be clear, this `modularHasPerfectSquareRoot(8, 0xfffffffffffffffffffffffffffffffffffffffffffffffffffffffefffffc2f) == false` should return true in theory, but it returns false

**sky.cactus** 17:16
Correct.  That should return true.

**kevaundray** 17:16
I think you habitually postfixed n to the constant, whereas without it you would get back 0 which is probably what <@457453632254640140> did

**sky.cactus** 17:16
And it does return true.

**sky.cactus** 17:16
I thought it returned false because my test harness was setup incorrectly.  😬

**kevaundray** 17:17
I get back false when I don't postfix the `n` constant, but once its postfixed, I get back true

**kevaundray** 17:19
Was reading a bigint crypto util package and they also commented:

```
/* Stage 3 BigInts with value 666 can be declared as BigInt('666')
or the shorter syntax 666n.
Notice that you can also pass a number, e.g. BigInt(666), but it is not
recommended since values over 2**53 - 1 won't be safe but no warning will
be raised.
*/
```

<https://github.com/juanelas/bigint-mod-arith#api-reference-documentation>

**sky.cactus** 17:20
The `n` tells JS that it needs to be a `bigint`.  Otherwise it is stored in memory as a double precision floating point number which results in rounding.

**sky.cactus** 17:20
In other words, every single one of your integer constants should have an `n` if you are doing anything in cryptography or finance.

**kevaundray** 17:24
What got me was that I thought typescript was sane enough to deduce that `BigInt(number)` means that I want to create a BigInteger whose value is number

**sky.cactus** 17:24
JavaScript is *not* sane.


### 2022-12-27

**sky.cactus** 07:45
Optimizing for size, what is the best accumulator for an ever growing (never shrinking or mutating) set of values that will allow you to prove that a particular value is in the set, without needing knowledge of the full set (only knowledge of the accumulated value)?

**sky.cactus** 07:47
One could imagine the most naive implementation which is the full set of values are just appended to the accumulator.  You could take this a step further by "compressing" the accumulator in some way.  But I'm hopeful there is some sort of fancy-math way to store a single value or two that one can use to check to see if the value is part of the set.

**kevaundray** 10:16
Do you care about non-membership ,can two different users prove membership of the same value and do you know in what context these values are added to the accumulator?

**sky.cactus** 10:18
I care about being able to *definitively* say that X was part of the accumulation (so a bloom filter won't work), which I think implies that I must necessarily be able to infer non-membership?  However, if there is some situation where I can get certainty about inclusion without certainty about non-inclusion that is fine (but weird).

**sky.cactus** 10:18
If you can present a value that was part of the accumulation, then the function should return true.  Doesn't matter how many users call it, or when, or anything like that.

**sky.cactus** 10:19
Just a simple `isInSet(data): boolean`

**kevaundray** 10:19
Wouldn’t an append-only merkle tree work?

**sky.cactus** 10:20
Yes, but proving you are in the tree requires knowing the whole tree I believe?

**sky.cactus** 10:20
Or at least, knowing enough to generate a proof.

**sky.cactus** 10:21
And since the merkle tree changes with every addition, it means to generate a proof you need everything after your item was appended as well.

**kevaundray** 10:23
Is there a timeframe in which one will generate proofs?

**kevaundray** 10:23
Or is it feasible that I prove membership for a value that is 100 years old for example

**sky.cactus** 10:25
No time constraint.

**sky.cactus** 10:25
You may need to prove something was included a long time ago.

**kevaundray** 10:25
One algorithm that comes to mind is utreexo, but I’d need to re-read it when I get on my laptop as it’s been a while

**kevaundray** 10:29
You need both the prover and the verifier to have constant storage? Ie the person who is calling IsInSet also does not have knowledge of the full state 

If the verifier can grow unbounded, they can store all of the historical merkle roots

**kevaundray** 10:29
or well they can store a tree which holds all of the merkle roots

Proving then requires you to prove that the merkle root you have is a part of the historical roots, then you show that your value is a part of that merkle root

**sky.cactus** 10:35
Both the prover and the verifier need to be similarly small.

**sky.cactus** 10:36
Merkle roots is how this problem has historically been solved.  It is just unfortunate that the prover needs to have access to the latest version of the tree to prove inclusion.

**sky.cactus** 10:37
For an unbounded accumulator, this becomes problematic.

**sky.cactus** 10:37
You could do a *little* better by having trees *eventually* stop accumulating and roll over to another tree and have the `isInSet` function take an array of merkle roots and it proves that your item is in at least one of the trees.

**kevaundray** 10:38
Not if they can prove membership of their historical root 🤔

**sky.cactus** 10:38
Then at least there is a constrained window of time that you need to track tree changes before you can stop, but it still requires you track tree changes *after* your item is included, and if you don't know *which* tree your item was included in you need to have all of the trees to find it.

**sky.cactus** 10:39
Isn't that the same problem still, just recursive?

**kevaundray** 10:50
Oh right, the prover would need to ask the verifier for the merkle path for their historical root or the verifier would need to have a lookup table for historical roots (which would mean they are no longer succinct)

Naively, I’d say you can achieve this if there is some relationship between the values that can be exploited or if you are okay with using stronger assumptions, then instead of a merkle tree accumulator, you can use a pairing based accumulator or an rsa accumulator

**kevaundray** 10:50
I believe this is the state of the art for dynamic accumulators based on pairings: https://eprint.iacr.org/2008/539.pdf or https://www.cs.yale.edu/homes/cpap/published/accumEUROSP2017.pdf

**kevaundray** 10:56
I’m not sure what it is for rsa unfortunately, I’d have to search a bit more

**potuz** 10:58
Looked a little bit and several people have asked the same question to some degree, and they are always led to direct mapped cashes, eg. <https://cstheory.stackexchange.com/questions/6596/a-probabilistic-set-with-no-false-positives>

**kevaundray** 11:02
With this, if you are replacing elements, then I think you can’t say for sure if a value was in the multiset

**sky.cactus** 11:21
Hmm, that is unfortunate.  😢

**sky.cactus** 11:23
I *think* I have looked into RSA accumulators before and they didn't fit my needs for some reason, but I don't remember why... I think it was that the prover still needs to know the full set at some point in time?


### 2023-01-04

**timbeiko** 19:51
Sharing this EthMag thread from someone wanting to improve the current BLAKE2 precompile: https://ethereum-magicians.org/t/eip-add-precompile-for-blake2s-blake3/12407

**laudiacay** 23:28
Hi^^ I wrote that!

**laudiacay** 23:28
here to discuss


### 2023-01-13

**albusdompeldorius** 12:12
Does anyone know the fastest way to prove many signatures of the same message in a zk-snark circuit? Verify a BLS-signature inside the snark perhaps?

**sky.cactus** 20:25
If you control the signing system, then some kind of aggregating signature seems ideal.  Then you can aggregate outside of the prover.


### 2023-01-14

**albusdompeldorius** 08:02
Yes, I control the signing system. Do you mean just generating an aggregated BLS-signature of the message signed by a set of public keys outside the prover, and just prove that the signature is a valid signature of the message by the sum of the public keys?

**sky.cactus** 08:02
Yeah, basically.

**sky.cactus** 08:03
That way you only need to validate a single thing inside the circuit, rather than needing to validate multiple.

**albusdompeldorius** 08:06
Yeah, except adding the public keys of the signers, but that's cheap.

**albusdompeldorius** 08:07
(The set of signers is not fixed)


### 2023-01-15

**laudiacay** 06:23
following up on this. if i were to want to write an EIP is there like a guide or something

**laudiacay** 06:23
or an implementation- which eth impl should i do this against? can i pick? can i do revm or hevm or another rust one?

**laudiacay** 06:24
would i need to do test vectors?

**antoniusatori** 07:09
Gm

**ralexstokes** 16:22
i'd just pick another EIP and use that as a template

if you want to implement in Geth or another execution client, that would help demonstrate the complexity of the EIP's change

test vectors aren't exactly required but the more you do the more convincing your argument for "why this change and why now" is

**ralexstokes** 16:23
this being said, are there concrete, compelling use cases for this particular hash fn as a precompile?

**ralexstokes** 16:23
this is just my one take but i'm not seeing enough so far to justify this addition

**ralexstokes** 16:24
(point being, i'd work on having wide buy-in on the motivation before even doing any of the engineering work)

**sky.cactus** 18:57
https://raw.githubusercontent.com/ethereum/EIPs/master/eip-template.md

**laudiacay** 18:57
Makes sense. Is this the right place to try and get that buy-in?

**laudiacay** 18:58
thanks <@301186049323958275>

**laudiacay** 18:58
I put a defense of why I think this should be added on ethmagicians

**laudiacay** 18:58
but I’m not sure how to get people to engage hehe

**sky.cactus** 19:08
The hardest part of the Ethereum development process is getting people to engage.


### 2023-01-16

**laudiacay** 02:12
sounds bad

**laudiacay** 02:12
do you have any tips

**laudiacay** 02:12
i've never done this before

**sky.cactus** 09:39
If you are able, write sample implementations and submit PRs to clients.  That often is a way to get feedback from them on the EIP.

**sky.cactus** 09:39
Keep EIPs as short/simple as possible.  Complicated EIPs are harder to get people to engage on.

**sky.cactus** 09:40
If you can, break your EIP up into small useful parts rather than trying to do a monolithic EIP that introduces a lot of changes.  However, don't go smaller than "useful change in isolation".


### 2023-01-21

**jwasinger** 09:53
I'm studying up on the glv method for ec point multiplication.  In the kilic library, the scalar decomposition code (https://github.com/kilic/bls12-381/blob/master/glv.go#L123-L155) references Guide to Pairing Based Cryptography 6.3.2 .

does anyone have a link to a pdf of the book/chapter?

**hectorcascos** 10:29
Is on the website of one of the authors https://www.math.u-bordeaux.fr/~damienrobert/csi/book/book.pdf

**jwasinger** 10:29
thanks!


### 2023-01-30

**mratsim** 20:49
I've used that book to implement my own so if you have questions feel free.

See:

- sage code to derive the endomorphisms constants https://github.com/mratsim/constantine/blob/master/sage/derive_endomorphisms.sage
- A bit more clear, the lattice decomposition finder without all the fluff surrounding code https://github.com/mratsim/constantine/commit/ac37b55aa134f8adacc4df306dc905e11875af86 (deleted, replaced by something generic)
- Lattice decomposition for BLS12-381 https://github.com/mratsim/constantine/blob/ac37b55/sage/lattice_decomposition_bls12_381_g1.sage (deleted later once working)

**mratsim** 20:50
One pitfall that made me lose time. endomorphism acceleration only works on points in the correct subgroup, so don't forget to clear the cofactor when testing.

**mratsim** 20:54
also I don't remember which one, but one of the lattice they gave for BLS was incorrect hence why I derived my own.

Appendix A of this paper https://eprint.iacr.org/2014/401.pdf was also very helpful

**mratsim** 20:54
[attachment: image.png]


### 2023-02-03

**aragirtas** 13:51
Hi <@301186049323958275>! I couldn't find any analysis on the splitting zero attack (https://eprint.iacr.org/2021/323.pdf) against aggregate bls signatures. Is there any writeup on that?

**sky.cactus** 14:05
I know nothing about BLS, so am not the right person to ask.  😬

**aragirtas** 14:28
Thanks <@301186049323958275>! 
Is there anyone we can discuss? I mean i saw that the earlier version of this attack was solved by adding a nonzero secret key check during the registration. But I couldn't see any action for the newer version which is basically against aggregation.

**aragirtas** 14:29
BTW i hope this is the right place to ask thi question 🙂


### 2023-02-04

**paulmillr** 10:54
What’s the status on BLS precompile? It’s stupid that “zk” apps currently rely on bn254 which could be broken by powerful adversaries. Imagine all tornado transactions deanonimized.


### 2023-02-06

**antoniusatori** 15:11
Hi


### 2023-02-10

**albusdompeldorius** 09:10
Hi, did you get an answer to this?

I just learned about the splitting zero attack, and if my understanding is correct, this attack just proves that BLS aggregation does not have the property that the individual signatures in an aggregate signature are message-binding. In other words, some of the individual signatures (belonging to the attacker) that make up an aggregate signature of some message M, can in fact be a valid signature of a different message M'.

My guess is that the message-binding property is not necessary for the security of BLS signatures in Ethereum, but I haven't seen a confirmation of this. Can anyone confirm if this is true?


### 2023-02-24

**aragirtas** 13:35
Hey! Unfortunately, i got no answer.


### 2023-03-02

**odyxes** 08:52
Is this the right channel if I have a question about SNARKs (and more precisely QAP) ?

**chfast** 09:40
Hi, I'm playing with EVMMAX implementation. And I'm also noob in cryptography implementations.

I have implemented bn254 point addition (precompile 6). I used basic exponentiation for compute a field element inversion. Now looking for improvements because it takes ~90% of total time.  I've checked libff uses extended GCD algorithm. There is also option to generate "addchain" with ~300 multiplications. Any recommendations what to choose?

cc <@427903869226582018>

**kevaundray** 10:55
The easiest thing to implement imo is addition chain, then you can see if its performant enough.

Here is a tool to generate addition chains: <https://github.com/mmcloughlin/addchain>

gnark uses binary gcd which should be pretty performant, but its not as easy to implement as add-chains <https://github.com/ConsenSys/gnark-crypto/blob/8f7ca09273c24ed9465043566906cbecf5dcee91/ecc/bn254/fp/element.go#L1197>

**chfast** 17:44
Thanks. We will try to implement the binary GCD from the linked paper.


### 2023-03-05

**jwasinger** 05:00
speaking of "EVMMAX", I'm cross-posting this from the evm channel as it may be of interest to people here:  https://ethereum-magicians.org/t/eip-6601-evm-modular-arithmetic-extensions-evmmax .

Would be great to get feedback on this proposal from crypto-minded folks.


### 2023-03-16

**arxis75** 15:04
Hi.Trying to wrap my head around DiscV5 spec.
Concerning DiscV5 test vectors (https://github.com/ethereum/devp2p/blob/master/discv5/discv5-wire-test-vectors.md), the AES_GCM Encryption/Decryption test specifies that 16 byte MAC is prepended to the ciphertext. Is that correct? Shouldn't it be : 16 byte MAC is POSTpended to the ciphertext ? Thanx


### 2023-03-26

**paulmillr** 18:18
Generally, Mac can be stored/transferred in any way. They have just chosen to prepend it. Seems ok to me.


### 2023-03-27

**arxis75** 07:10
Considering the last DiscV5 AES_GCM encryption/decryption test, the use of the following tool shows that the MAC/Tag is postpended to the ciphertext:
https://gchq.github.io/CyberChef/#recipe=AES_Encrypt(%7B'option':'Hex','string':'0x9f2d77db7004bf8a1a85107ac686990b'%7D,%7B'option':'Hex','string':'0x27b5af763c446acd2749fe8e'%7D,'GCM','Hex','Hex',%7B'option':'Hex','string':'0x93a7400fa0d6a694ebc24d5cf570f65d04215b6ac00757875e3f3a5f42107903'%7D)&input=MHgwMWMyMDEwMQ


### 2023-04-19

**sky.cactus** 14:07
Is anyone aware of anyone working on building a library (and ideally an EVM verifier) that can generate a proof of the contents of a given IPFS hash?

**jsign** 18:42
Some years ago I wrote https://github.com/jsign/go-unixfs-proof [UnixFS is a particular format that IPFS uses for storing files/folders] [A "weekend" project...]
But "IPFS hash" is a bit of a black box, since in cidsv1 you can have many data-chunking, hash functions, node fanout, tree layout, and similar tweaks... so probably it should be something "nice" to have something like that viable.
I know some people from protocol labs which might have a true answer to your question, if you want I can connect you with them.

**sky.cactus** 18:44
I am OK with being limited to simple files with a particular CID version and such.

**sky.cactus** 18:45
Is the proof verifiable on Ethereum (not using a ZK system that is prohibitively expensive for Ethereum)?

**jsign** 18:45
I wonder if having proofs for data in a Cid could have good answers today after all the Filecoin work.

**jsign** 18:46
Never measured the size of the proofs, but I expect them to be quite big since each node in the tree i think was biggish.

**sky.cactus** 18:46
Is the number of nodes in the tree a function of the size of the file you are proving the hash for?

**jsign** 18:47
yeah


### 2023-05-03

**golddragon0507** 21:57
Hello, everyone!
This is Jackson from Canada.
I'm a dedicated Blockchain / Web developer with extensive experience in building chains using Cosmos SDK and writing smart contracts using Rust/Cosmwasm. I have proven expertise in developing complex technology-based systems for businesses, along with significant experience in full-stack and frontend development. My skills with Cosmos SDK, Golang, Rust, Cosmwasm, and Solidity make me an excellent candidate for any Blockchain/Web engineering position. 
I have worked on various projects that include building token bridge chains and NFT marketplaces, developed token and DEX platforms, built protocols for private smart contract programming using Rust and Web3 APIs, and more. I am highly knowledgeable in network, concurrent, and distributed programming/debugging, and has experience shipping commercial products with Intel SGX. 
I hold a Bachelor of Computer Science from the University of Manitoba and is fluent in both English and Japanese. I am an excellent communicator and problem-solver, with a passionate commitment to creating solutions that align with human values. I would be an asset to any team looking for a skilled and experienced Blockchain/Web developer.
If you interested,  please DM me.
Have a nice day!


### 2023-05-05

**mratsim** 12:49
https://github.com/mratsim/constantine/pull/172#issuecomment-1033131094

**mratsim** 12:54
I later added a variable-time inversion https://github.com/mratsim/constantine/blob/1c5341fd7e8af9084223b5bce616b4a8262eab14/constantine/math/arithmetic/limbs_exgcd.nim#L684

It's significantly faster than GMP.

**mratsim** 12:54
Writeup: https://github.com/bitcoin-core/secp256k1/blob/85b00a1/doc/safegcd_implementation.md

**chfast** 13:04
Good docs, thanks. I wonder if this is implementable in EVM.

**mratsim** 13:06
The main speedup of both Bernstein-Yang (libsecp256k1 and Constantine) and Pornin (BLST and Gnark) algorithms is doing the computations on 62 bits at a time instead of the full 254 bits.

**chfast** 13:36
For EVM we want exactly the opposite: use 256-bit values preferably.


### 2023-05-07

**mratsim** 10:24
yes, and so those algorithms are not applicable.

You can use this one for 256-bit ops, it's constant time, it can be modified to exit early when b == 1 for variable-time inversion: https://github.com/mratsim/constantine/blob/f1cb2de0bdb347104f05d8cf3ad392281324f9f8/constantine/arithmetic/limbs_generic_modular.nim#L51-L77
But addition chains will be faster: https://github.com/mratsim/constantine/blob/f1cb2de0bdb347104f05d8cf3ad392281324f9f8/constantine/arithmetic/finite_fields_inversion.nim#L356-L495

There is still over 5x difference compared to Bernstein-Yang. https://github.com/mratsim/constantine/pull/172
[attachment: 153080676-5c57e33f-ac66-4748-8109-954a9a0d7f99.png]

**chfast** 10:41
I generated addition chain for EVM. This is pretty neat for EVMMAX but not very fast. But fine if we cannot do any better.

**mratsim** 20:20
IIRC the fastest inversion in the EVM was this one: https://github.com/thehubbleproject/hubble-contracts/blob/master/contracts/libs/ModExp.sol following experiments in https://github.com/ChihChengLiang/modexp
If you want to bench vs EVMMAX.


### 2023-05-10

**chfast** 12:51
Previously I used other addchain generator and I have 303 muls (instead of 308 in the example) but more temp values. https://github.com/ethereum/evmone/blob/evmmax/lib/evmmax/bn254.cpp#L159

**mratsim** 15:07
My addchain was also 303 before I switched to fast GCD: https://github.com/mratsim/constantine/pull/172/files#diff-37b75c07ac738b380507af0c6268ad8f4d086b10d4e6d9a7f41b1797b4cb462aL154

**mratsim** 15:08
but 288 squares + 15 mul instead of your 247 squares 56 multiplies

**mratsim** 15:10
ah no, I messed up my accounting

**mratsim** 15:11
the count is not of mul/squares


### 2023-05-11

**potuz** 14:44
<@425274498732916736> re. your tweet: thanks! it'll be 
```
HAVE_OPENSSL=1 make bench
./src/bench
````
Not sure even if it will compile, your CC has to be GCC though

**chfast** 14:45
But what project is this 😓 ?

**potuz** 14:45
It's this pull request https://github.com/prysmaticlabs/hashtree/pull/8

**potuz** 14:46
if you have an ARMv8 with crypto extensions I'm hoping that it doesn't go so bad against openssl

**potuz** 18:04
<@449019668296892420> <@784446040073175040> ran tests on his rock machine, using the sha instructions, which are not vectorized, the library still beats OpenSSL considerably because of the hardcoded padding block
```
rock@proteus:~/hashtree$ HAVE_OPENSSL=1 make  bench
make -C src bench
make[1]: Entering directory '/home/rock/hashtree/src'
cc -g -fpic   -c -o sha256_armv8_neon_x4.o sha256_armv8_neon_x4.S
cc -g -fpic   -c -o sha256_armv8_neon_x1.o sha256_armv8_neon_x1.S
cc -g -fpic   -c -o sha256_armv8_crypto.o sha256_armv8_crypto.S
ar rcs libhashtree.a sha256_armv8_neon_x4.o sha256_armv8_neon_x1.o sha256_armv8_crypto.o 
cc -g -Wall -Werror -DHAVE_OPENSSL -L . -o bench bench.c -lhashtree -lm -lcrypto
make[1]: Leaving directory '/home/rock/hashtree/src'
rock@proteus:~/hashtree$ src/bench
[==========] Running 5 benchmarks.
[ RUN      ] armv8.neon_x1_one_at_time
[       OK ] armv8.neon_x1_one_at_time (mean 38.769ms, confidence interval +- 0.008991%)
[ RUN      ] armv8.neon_x1
[       OK ] armv8.neon_x1 (mean 38.197ms, confidence interval +- 0.016511%)
[ RUN      ] armv8.neon_x4
[       OK ] armv8.neon_x4 (mean 24.244ms, confidence interval +- 0.009266%)
[ RUN      ] armv8.crypto
[       OK ] armv8.crypto (mean 6.049ms, confidence interval +- 0.011850%)
[ RUN      ] openssl.openssl_one_at_time
[       OK ] openssl.openssl_one_at_time (mean 10.020ms, confidence interval +- 0.521858%)
[==========] 5 benchmarks ran.
[  PASSED  ] 5 benchmarks.
```

**jcrtp** 18:04
I have been summoned

**jcrtp** 18:05
Resident ARMbassador reporting for duty

**potuz** 18:06
So using Neon looses over native SHA2 instructions, but using native SHA2 vs native SHA2 it's still almost 65% faster than openssl

**potuz** 18:06
it's considerable

**tersec** 18:06
How does OpenSSL implement this?

**potuz** 18:09
I haven't read that assembly, I presume it's pretty similar to mine, probably better than my pipelining as they are the experts. But hardcoding the padding block is a bit

**tersec** 18:09
If it's their usual style, it's Perl-as-macro-assembler

**jcrtp** 18:09
Oh lord

**potuz** 18:09
yeah that's always the case

**tersec** 18:09
So nontrivial to sort of directly read out any one architecture

**potuz** 18:10
this is always the case, the difference here are twice: to run with open ssl you need to loop in C hashing chunks at the time, so there's a loop with lots of calls per chunk

**potuz** 18:11
to implement using hashtree you just send each level of the tree to the library, so there's log(n) calls vs n calls

**potuz** 18:11
on top of that there's the hardcoded padding block

**potuz** 18:11
those are the only differences here, if someone cares to read openssl assembly and port it to hashtree I'm more than happy to take a PR, but with these results I'm already quite happy

**arnetheduck** 18:13
my first thought was actually to patch openssl (blst really) with the padding trick and call it a day - the block batching part requires much more surgery in our codebase to take advantage - but then I saw perl...

**jcrtp** 18:14
I'm all for boosting `arm` performance in BLST but I don't have the cycles to run openssl through IDA right now

**potuz** 18:18
So the biggest difference comes from that change, that's orders of magnitude gain vs just 20-50%

**potuz** 18:18
we did that change and it was a game changer, but still screwed up and are using `[][32]byte` instead of simply `[]byte` as the Erigon guys are doing

**sauliusgrigaitis** 18:34
Regarding this blst adx issue, did anyone try to load two instances of blst (one that uses adx and another one that doesn't use it), then at runtime check does the cpu support adx, and then accordingly use the right instance of blst. Is it how nimbus does it? Any issues with this approach?

**tersec** 18:36
Nimbus,  unfortunately, does nothing interesting right now in this regard. We just added some support for an optimized flavor, but won't necessarily deploy it, because it comes with the usual `SIGILL` deployment risks

**tersec** 18:38
Trying to  load two instances of BLST is definitely an option, though one we've avoided in general if it relies on two separate split loadable libraries (`.dll`/`.so`) to retain the single-binary aspect, for now.

**arnetheduck** 18:38
teku does this by compiling to dll and dynamically choosing which to load at runtime

**arnetheduck** 18:39
batching or padding is "orders of magnitude"?

**sauliusgrigaitis** 18:40
I see, so this is actually better than loading two instances and then choosing at runtime which to call.

**arnetheduck** 18:41
there's no difference really - runtime selection is effectively done by an indirect call in both cases

**arnetheduck** 18:41
or rather, if you like to distribute single binaries, there's a practical difference for your users that now have to deal with multiple files

**sauliusgrigaitis** 18:42
well, in this two instances approach actually two instances are loaded in memory. Teku approach seems only need one instance actually loaded

**potuz** 18:43
So the bench on your RPI that shows Neon being x4 faster on trees than openssl (or on AVX512 this is about 12 times faster than the usual approach) this is mostly because of the vectorization and has very little to do with the padding. So you have the most to gain by moving to using arrays and exploiting the signature of the library. However a disclaimer: this library is doomed in that most CPUs are starting to implement SHA natively, in which case vectorization is null and we only gain the padding block. On the other hand, on very large trees (think validator registry) vectorization beats native sha, that is, AVX512 is faster than SHAni on new intels. So if there's something like AVX1024 (coming soon) that will be way faster than native sha instructions, hashing 32 blocks at a time. Having vectorized versions of sha opcodes would be awesome though

**arnetheduck** 18:44
but neon x1 was also faster, 3x vs openssl?

**arnetheduck** 18:46
63 vs 46 vs 160 - I mean, I'll take 63  for free without any refactoring any day 🙂

**potuz** 18:48
yeah, I never understood this, there was a comment of dot-asm somewhere that vectorizing ARM for scheduling was not worth it. But that  neon x1 the only vectorization it does is in scheduling 4 words at the time. I do not know why is it so much faster than the openssl version. Perhaps I screwed up in the benches 😅

**potuz** 18:49
Anyway all the arm pipelining I think it's mostly mine, again, even running 1 block at a time the fact that you don't call the function in loops is already a big difference

**arnetheduck** 18:50
these algos are like a few kb of code - it's not like you'll notice their presence in memory really

**arnetheduck** 18:51
but really - if dll:s are fine in your client, go for it!

**sauliusgrigaitis** 18:52
yea, should not be much, but just looks not clean 🙂

**tersec** 18:52
was looking for more information on this AVX-1024, and from e.g., https://dreampc.com.au/2022/09/05/intel-emerald-rapids-5th-gen-xeon-cpu-family-specs-leaked-up-to-64-cores-ddr5-5600-80-gen-5-0-lanes-125-350w-skus/ and some others it seems to be still basically Granite Rapids rumors which might appear in a couple of years?

**sauliusgrigaitis** 18:53
dlls actually feels tricky in terms of cross-platform support. Pretty sure it comes with some hassle.

**potuz** 19:11
<@784446040073175040> perhaps you know, how do I **disable** crypto extensions from `quemu-aarch64` on Arch linux (running in user mode)?

**potuz** 19:11
I want to test runtime CPU detection but the damned thing always supports them

**potuz** 19:11
I should get offchainlabs to buy me an Apple 😄

**jcrtp** 19:17
I'm gonna level with you, if I want to test arm stuff these days I don't bother with qemu - I just do it on hardware now

**jcrtp** 19:18
I don't know how you'd tell it to ignore certain extensions unfortunately

**potuz** 19:18
I don't have that luxury 🙂 and I need to test constantly these libraries

**jcrtp** 19:18
Do you want an arm box

**chfast** 19:18
<@755590043632140352> 
```
[ RUN      ] armv8.neon_x1_one_at_time
[       OK ] armv8.neon_x1_one_at_time (mean 39.511ms, confidence interval +- 0.030296%)
[ RUN      ] armv8.neon_x1
[       OK ] armv8.neon_x1 (mean 39.221ms, confidence interval +- 0.056897%)
[ RUN      ] armv8.neon_x4
[       OK ] armv8.neon_x4 (mean 25.029ms, confidence interval +- 0.070985%)
[ RUN      ] armv8.crypto
[       OK ] armv8.crypto (mean 6.131ms, confidence interval +- 0.033526%)
[ RUN      ] openssl.openssl_one_at_time
[       OK ] openssl.openssl_one_at_time (mean 10.135ms, confidence interval +- 0.196459%)
```

**potuz** 19:19
nice! thanks <@425274498732916736> that's in line with Joe's bench

**potuz** 19:20
Thanks Joe, I can ask the people at prysm, but now that I have qemu working was hoping it's something like -cpu cortex-a35,pmu=off or similar

**jcrtp** 19:21
Ok, I can't help there unfortunately but happy to help you test stuff at least

**jcrtp** 19:24
Ping me when you need me

**chfast** 19:25
Can't you setup SSH access?

**potuz** 19:27
on an ARM box? yeah I suppose I can


### 2023-05-14

**mratsim** 05:49
I doubt avx1024 is coming soon, they removed avx512 already in Alder lake due to space and efficiency core compat

**mratsim** 05:53
<@755590043632140352> <@449019668296892420> bitcoin also has hardcoded padding for merkle trees with intrinsics and C fallback. Unsure about ARM though

**mratsim** 05:55
They do here: https://github.com/bitcoin/bitcoin/blob/master/src/crypto/sha256_arm_shani.cpp#L9

**mratsim** 05:57
And for <@784446040073175040> , you can use the Rpi GPU for sha256 using this: https://github.com/obijywk/qpusha

**jcrtp** 05:59
Thanks, but I don't use the Pi anymore - I'm an rk3588 guy now

**potuz** 09:43
Yeah both hardcoding the padding block and multi buffer hashing are not my ideas, but looping them in merkle trees is the difference. Adapting bitcoind's algo for us is not entirely trivial. I gave up when realized that dealing with RPIs with neon and no crypto extensions was going to be impossible

**potuz** 09:46
This is really cool! I wasn't aware of this one, what's the cost of calling the GPU here? I suppose it's not justified to hash an attestation but definitely better to hash the full validator set

**potuz** 11:33
There's also AMX since Sapphire rapids that may be a game changer. I don't think it's currently useful since the only accelerator is TMUL, but if new ones are added one could load entire chunks to one tile with a single instruction

**mratsim** 11:35
didn't try, Rpi 4 are too low powered anyway now. But if Rpi5 (next year hopefully) uses something similar, I'll look intousing its GPU.

**mratsim** 11:35
I'll try to find the blog post, iirc it was 14x faster than CPU

**mratsim** 11:38
https://forums.raspberrypi.com/viewtopic.php?t=77231

**mratsim** 11:38
a different impl it seems


### 2023-05-16

**chfast** 09:16
<@570268431522201601> I assume you use asm for montgommery multiplication. Any good source I could copy-paste (for 256-bit)?


### 2023-05-18

**paulmillr** 05:53
<@570268431522201601> how’s the msm perf?

**mratsim** 16:08
with 256-bit integers in the EVM? Mmmh not really

**mratsim** 16:11
Faster than any other library out there: BLST, Barrentenberg, Arkworks, Bellman, ...

Only Gnark can reach similar speed (but 10% slower on the number of cores I benched).

- SIngle-threaded benches: https://github.com/mratsim/constantine/pull/220
- Multi-threaded on 8 cores: https://github.com/mratsim/constantine/pull/226#issuecomment-1505143179
- Multi-threaded in 18 cores: https://github.com/mratsim/constantine/pull/227#issuecomment-1508372663

Note that the Gnark team has been tuning on 96 cores and I don't have such a machine so I may be slower on very large core counts.

**chfast** 16:32
No, just x86-64 asm.

**chfast** 16:32
Or whatever is the fastest currently on x86-64.

**mratsim** 16:35
There is an optimization when you use at most 255 bits out of the 256 bits, it would work for BN254, it's 15% faster by saving some carries, or do you want the generic one?

**mratsim** 16:37
with the optim, this is the fastest: https://github.com/mratsim/constantine/blob/master/constantine/math/arithmetic/assembly/limbs_asm_mul_mont_x86_adx_bmi2.nim#L231-L240

**mratsim** 16:38
I don't have asm without the optim because all pairing curves (BN254, BLS12-381) have spare bits, unlike secp256k1 for example

**mratsim** 16:41
For generic one, here you go: https://github.com/mratsim/constantine/blob/master/constantine/math/arithmetic/limbs_montgomery.nim#L215-L305

FIPS is faster than CIOS (unless you use MULX/ADOX/ADCX)

**mratsim** 16:57
<@774033563732541451> <@750602516613431366> I'm reading this https://ihagopian.com/posts/tonelli-shanks-with-precomputed-dlog-tables

Have you tried https://eprint.iacr.org/2020/1407.pdf
`Computing Square Roots Faster than the Tonelli-Shanks/Bernstein
Algorithm`

**jsign** 17:13
I'll defer having a good answer to that to <@750602516613431366>  or <@761645159095599144> . I basically reverse engineered how the idea work by reading <@761645159095599144> original implementation, so I might not have the exact reference of the paper the idea is based.

I remember reading a chat between <@750602516613431366>  and <@761645159095599144>  about that particular paper, and _I think_ wouldn't improve the performance that much for the Bandersnatch case at least. But don't take my word... probably they can confirm!

**chfast** 17:15
Does the "sparse" mean the top bit is unused? We can use non-generic impl because EVMMAX can pick different implementation on modulus param.

**chfast** 17:19
We can use ADOX. I want to make a performance baseline (how fast we can go with the best montgomery multiplication and very simple EVMMAX-like API)

**mratsim** 17:24
spare, yes

**chfast** 17:33
Is this nim code direct implementation or it generates asm code?

**jsign** 17:39
<@570268431522201601> , very interesting work https://github.com/mratsim/constantine 
Do you have an idea how much performance (and where) is left on the table due to the design decision of having constant-time algorithms?

**paulmillr** 18:36
That’s great. Which batch size is going to be used in eth? 128?


### 2023-05-19

**mratsim** 05:48
Not much, my library is the fastest of the libraries I'm aware of.

Here are the libraries I know: https://github.com/guild-of-zk/pairing-bench/tree/master/vendor

There are key low-level algortihm where you need a variable time for speed like inversion.

For MSM too, but for pairings you don't really need it. Even compared with Gnark or MCL I'm faster.

**mratsim** 05:50
4096 for KZG.

I didn't optimize this one yet though. Focused on <512 and >16384 so far

**paulmillr** 05:52
So that’s 40 ms per kzg batch single-threaded with the fastest library. 

Feels like JS impl perf would be too slow 🥶

**mratsim** 05:53
I'll have to bench the wasm zprize single threaded. But wasm doesn't have "add-with-carry" and neither do MIPS or Risc, so they are really hindered for bigints.

**mratsim** 06:04
I plan to create a JIT compiler for targets like Nvidia/Intel/AMD GPUs and Wasm.

Unfortunately using raw uint256 even when the compiler provides the intrinsics is too slow, see https://forum.nim-lang.org/t/10187#67460

I don't think the IR for zk I've seen so far (zkLLVM from Nil foundation, Zirgen from Riszc Zero, VampIR from Anoma) go so deep.

I think there is 30% or so extra perf to get on GPUs or RiscZero VM or Optimism VM (cc <@203220829473996800> https://github.com/ethereum-optimism/cannon/wiki/Cannon-High-Level-Overview)

And for an ISA to emulate I'm curious about the choice of RISC/MIPS vs the restricted ARM Thumbs-2 ISA.

**protolambda** 10:42
The Cannon wiki is outdated, see notice on wiki home page. I’ve been working on updating it to work on top of our next upgrade, and it’s getting faster too :). Also have been working on a RISC-V fault proof. That said, performance is less of an issue than ZK, since proof generation is already very viable on any machine, and onchain we bisect the work before doing a small proof of what’s left

**mratsim** 13:37
Fault proofs are different from fraud proof?

**protolambda** 15:26
It’s the same thing, but we don’t like calling it fraud proof, since it implies malicious behavior, whereas bugs can also cause differences in truth


### 2023-05-24

**gottfriedherold** 15:32
Regarding efficient square root computations modulo p (with hardwired p, as is usually the case), where p - 1 = 2^n * m, i.e. binary representation of p ends with n-1 0s, followed by a 1.

There are various algorithms for that. Some algorithms do not depend on the value of n at all, whereas some do. Those that do not depend on n at all have a runtime of O(log p), but with a larger constant hidden in the O that the algorithms that depend on n.
The other algorithms basically split the square root computation into a part that only depends on m with complexity O(log m) and a 2-adic part
Tonelli-Shanks has a complexity of O(log m) + O(n^2).
Bernstein's improvement essentially improves the constant in the O(n^2) part at the expense of lookup-tables.
The Sarkar algorithm that you cite has O(log m) + O(n^3/2), again with potential improvements to the constant in the O(n^3/2)-part using lookup-tables.

For Bandersnatch, we have n = 32. The constants in the big-O are more important than the asymptotics here.

 While Naive Tonelli-Shanks is kind-of-bad for this case (the quadratic part dominates the running time), Bernstein's improvement to Tonelli-Shanks is enough to make the quadratic part no longer dominating.
Concretely, the non-2-adic part requires 298 field ops, whereas the 2-adic part requires 34 field ops in my implementation for Bandersnatch (assuming I did not mess up the benchmarking).

Sarkar's algorithm would only slightly modify the 2-adic part. There is just no room for significant improvements here. Also note that the "plain" Sarkar algorithm without lookups is actually not competitive here.
Sarkar has made a Sage implementation public (as part of zcash) that I just tried out. If (that's a big if) I understand its benchmarking outputs correctly, running for n=32 gives a cost of 80 field ops (with the same lookup table size).
So it's actually *worse* than Tonelli-Shanks here. Sarkar's algorithm only starts to shine for larger values of n.

**jsign** 16:31
Thank you very much for the detailed explanation 🙏 

> Concretely, the non-2-adic part requires 298 field ops, whereas the 2-adic part requires 34 field ops in my implementation for Bandersnatch (assuming I did not mess up the benchmarking).
I did that counting a while ago too (https://hackmd.io/1UTMmZqMRTOwPYTtql7Gdw#Detailed-comparison) and my results where 265 and 34 respectively. So, ~looks that's the case.


### 2023-05-25

**mratsim** 09:57
very interesting.

Since all curves used in blockchain have high 2-adicity, this would accelerate even sqrt-friendly curves with p = 3 (mod 4) like BN254 or BLS12-381.
I'm thinking in particular of point decompression which is a bottleneck in some protocols.

**gottfriedherold** 11:00
<@570268431522201601> You may be confusing p with the elliptic curve group size:
The relevant quantity p for square roots as part of point decompression is the size of the field of definition (and its 2-adicity). The size of the elliptic curve group (i.e. the number of points on the relevant (sub-)group) and its 2-adicity is not relevant.
Having p = 3 mod 4 means that the 2-adicity is very low and there is no potential for further acceleration of square roots; it's already sqrt-friendly.
For BLS12-381, you indeed have p=3 mod 4, meaning essentially no 2-adicity for the field of definition. It's the size of the elliptic curve subgroup that has high 2-adicity, but that doesn't harm here.

For Bandersnatch, the size of the field of definition is chosen to be the size of BLS12-381's elliptic curve subgroup, which is why it matters a lot for Bandersnatch.

**mratsim** 14:42
ah right


### 2023-05-26

**arxis75** 09:37
<@301186049323958275> Hi Micah! Following the Ledger black swan, I'm currently auditing some usual wallets signature schemes.
Testing their message signature with this simple test:
- private key = 1n,
- message = "hello"
You provided me with some test code you wrote for this case: https://github.com/Zoltu/ethereum-crypto/blob/master/tests/source/index.ts#L403-L410
It is weird, because Metamask/Rabby/Frame/Geth all agree on a signature that is different than the one your test expects. And according to Etherscan, there is no "\x19Ethereum Signed Message:\n32" prefix in neither your signature, nor the wallet signatures, so the message hash is consistent I suppose (the k nonce is different?).
I wrote a piece of code myself of ECDSA including RFC6979 in C++, and my code agrees with your signature...
So my question is: Is your test still valid and up-to-date with the latest canonical signature specification? Or have the common wallets moved away from RFC6979?

**sky.cactus** 09:39
Most things will silently prepend the `\x19Ethereum Signed Message:\n...` stuff.

**sky.cactus** 09:39
It makes me incredibly angry that they do.  If someone asks you to sign X, you either sign X or you say you cannot sign X.  You don't sign Y and then return the signature for Y to the request to sign X!

**sky.cactus** 09:40
The test you linked does exactly what it says it does, which is signs the `messageHash`.  It does not mutate/alter the `messageHash` in any way before signing it.

**sky.cactus** 09:41
In fact, `secp256k1.sign` will *only* sign integers, and they may even need to be less than 2**256 (not sure about this).

**sky.cactus** 09:42
For that library in particular, you probably want to hash before signing if you want to match higher level library output.

**sky.cactus** 09:42
(and again, many libraries will hash something other than you ask them to)

**arxis75** 09:43
Well I thought it was this prefix thing too. But the signatures I get from MM/Rabby/Frame/Geth seem to NOT include the prefix; it would be otherwise detected by the etherscan tool I use for verification, which displays "Message Signature Verified (with Geth Prefix)." in such a case.

**arxis75** 09:47
The process I follow is to import a private key = 1n in every wallet, and then go to the etherscan tool (https://etherscan.io/verifiedSignatures#) to sign "hello". Etherscan verifies successfully each of them, but never displays " (with Geth Prefix)" when it verifies them.

**sky.cactus** 09:48
EtherScan *used* to always add the prefix to every message it verified.

**arxis75** 09:49
Still, I can clearly identify on etherscan 2 different behaviours during signature verification:
- "Message Signature Verified.",
- "Message Signature Verified (with Geth Prefix)."

**sky.cactus** 09:50
With the prefix, this is the output I get from Etherscan verification:
[attachment: image.png]

**arxis75** 09:50
The message is just "hello", not "Hello World!"

**sky.cactus** 09:50
It is not.  This is what I was talking about how the whole ecosystem is insane.

**sky.cactus** 09:51
What was *actually* signed is not `Hello World!`.  Instead, what was actually signed was:
```
\x19Ethereum Signed Message:\n12Hello World!`
```

**sky.cactus** 09:52
```json
{
        "address": "0x7E5F4552091A69125d5DfCb7b8C2659029395Bdf",
        "msg": "hello",
        "actualMsg": "\x19Ethereum Signed Message:\n5hello",
        "sig": "0xe5ddc160e4c8f92de507c7db9b982d4f9b7197bfa421864aeadc586bc96b09ae0ba0c5b131650ae4994cff1839341d00f3735ef5abc62ac8fe2cf50f65208e2a1b",
        "version": "2"
}
```

**arxis75** 09:54
Really? I thought it was ``keccak256(\x19Ethereum Signed Message:\n32<keccak256(Hello World!)>)`

**sky.cactus** 09:54
The code I wrote a while back says no.  😄

**sky.cactus** 09:54
And that code verifies in Etherscan correctly.

**arxis75** 09:56
Ok, let me try that in my C++ implementation...

**arxis75** 09:58
Now we agree...🙂

**arxis75** 09:59
So there is never ``\n32`` in the prefix. In fact, it is ``\n<size of the unhashed message><unhashed message>``if I understand properly...

**arxis75** 10:01
Still if you sign ``keccak256(\x19Ethereum Signed Message:\n32<keccak256(message)>))``, etherscan will validate your signature and display "Message Signature Verified (with Geth Prefix)."

**sky.cactus** 10:02
I'm not familiar with this format.

**sky.cactus** 10:02
I wouldn't be surprised if it exists though.

**arxis75** 10:04
Ok, I was confused and thought it was the canonical way of prefixing. I was encouraged by etherscan verifying properly this format with the extra "(with Geth Prefix)." comment...

**arxis75** 10:05
Is there an EIP specifying the correct way of prefixing ("\x19Ethereum Signed Message:\n5hello")?

**sky.cactus** 10:06
~~I don't think so.~~ Not that I know of, but maybe.

**arxis75** 10:08
OK, I will simply take this "\x19Ethereum Signed Message:\n5hello" format for granted. Thank you so much for your kind help, once again! 🙂


### 2023-06-06

**jwasinger** 10:38
is anyone here aware if there is an EVM implementation of bn128 ecrecover?

**mratsim** 11:13
ECRECOVER is only for ECDSA signatures. BN128/254/256 is attractive due to BLS signatures

**jwasinger** 11:16
ah whoops.  got confused.  ecrecover precompile is for secp256k1..  my corrected question would be:  is anyone aware of an EVM implementation that corresponds to the ecrecover precompile?

**mratsim** 11:17
Since all clients use libsecp256k1 I'm pretty sure they just call libsecp256k1 underneath but maybe py_ecc has a generic one.


### 2023-06-23

**chfast** 08:29
I've done secp256k1 ecrecover using EVMMAX at ETHPrague.


### 2023-07-16

**paulmillr** 03:58
Hey folks. I really feel like BIP32 has terrible developer experience. Why don’t we introduce a proper alternative, that works for all curves (including BLS when needed)? There is no need to remove backwards compatibility, just something to think for the new future products.

Should I create EIP for that?

https://gist.github.com/paulmillr/a3f2c2aa3cbc70d3457685a85621225a

**sky.cactus** 04:35
I'm a fan, but know that there have been multiple attempts to standardize on something better than BIP32/44/39 and they all have failed.  Be prepared to spend a huge amount of effort pestering all of the stakeholders and potentially writing PRs yourself to many libraries/wallets in order to get something like this pushed through.

**paulmillr** 05:54
I’m used to it.

**Deleted User** 07:02
Hi there, can someone tell.me how to deal with defi-eth

**Deleted User** 07:06
I wan to one event 3.88 eth, i tried to withdraw them in my wallet and they blocked my account.

**Deleted User** 07:07
After that they asked me to add 35% from tge existing amount in my mining pool to unlock it, i did add and some more and the account is still locked.

**paulmillr** 07:08
This is not the place. You’re flameposting here.

**Deleted User** 07:15
They request the second deposit because without mentioning before the first one that the deposit should be exact. I did the second deposit helped by a friend because i did not have all the money and i made the deposit from 2 diferent wallet. Account and the money are still blocked and they are accussing me now for money laundering and they request tobdeposit an amount of 45% from the total amount in the mining pool

**Deleted User** 07:16
How can i go out from this situation to get my money invested back?

**sky.cactus** 07:18
Scammed

**chfast** 18:21
<@570268431522201601> maybe some day we will be able to just use Clang. https://godbolt.org/z/qcsfrjM57

**mratsim** 18:45
I remember seeing something in LLVM mailing list or review about overflow having different semantics from carry in some cases. Have to check if I savec the thread though


### 2023-07-18

**chfast** 10:15
The semantic of "overflow" is more/less clear and it matches carry flag in x86. Originally, I forgot about `unsigned` originally, this is the correct version: https://godbolt.org/z/3zenoMEG4

I'm also working on a patch to LLVM to fix the `sub`. https://github.com/llvm/llvm-project/issues/63910


### 2023-07-26

**adammbq** 15:30
hi guys, dumb question, is a sparse merkle tree considered a universal accumulator since it supports non-membership proofs


### 2023-09-08

**chfast** 18:00
Hey cryptography experts. Is it easy to find an elliptic curve point `P` such that `2P = 𝒪`? Or `2P = 𝒪 ⇔ P = 𝒪`?

**sky.cactus** 18:22
Is that a walnut?

**chfast** 18:26
0

**potuz** 21:46
Hi Pawel, it is typically easy to find the two torsion of an elliptic curve, the property that P + P = O is the property that P = -P. Depending the parametrization you have in your curve, computing -P is very simple. In the typical examples that are used in Ethereum for a point P = (x,y) the parametrization of -P is (x, -y), so you are looking to finding points P such that y = 0, which now becomes a polynomial equation in x. But keep in mind that there are elliptic curves without any torsion, see for example <https://mathoverflow.net/a/95122>, but these are defined over Q which is not what is used in cryptography AFAIK

**chfast** 21:52
Thanks. I see I was too generic. I'm asking about short weierstrass curves, BN254 specifically.

**chfast** 21:55
It seems solving x³ = -3 mod p will give me this point, but this equation looks difficult to solve.


### 2023-09-09

**potuz** 10:21
ahh but aren't those BN curves always of prime order? they can't have two torsion over the field of definition.

**chfast** 10:34
Yes, but I didn't connect the dots. But I also checked that there is no solution for `x³ = -3 mod p`. https://www.wolframalpha.com/input?i=x%5E3+%3D+-3+mod+21888242871839275222246405745257275088696311157297823662689037894645226208583

**chfast** 10:37
So this is true? `For P != 0: rP = 0 <=> r is the group order`

**potuz** 10:38
or a multiple of it

**potuz** 10:38
but yeah the order of any element in a group divides the order of the group, which in this case is prime


### 2023-09-10

**mratsim** 20:57
```python
from sage.structure.proof.all import arithmetic
arithmetic(False) # use probabilistic proofs to accelerate compute

curve_config = {
    'BN254' : {
        'p': Integer('0x30644e72e131a029b85045b68181585d97816a916871ca8d3c208c16d87cfd47'),
        'b': 3
    },
    'BLS12_377' : {
        'p': Integer('0x01ae3a4617c510eac63b05c06ca1493b1a22d9f300f5138f1ef3622fba094800170b5d44300000008508c00000000001'),
        'b': 1
    }
}

def get2torsion(curve_name):
  p = curve_config[curve_name]['p']
  b = curve_config[curve_name]['b']

  Fp = GF(p)
  G1 = EllipticCurve(Fp, [0, b])

  P = G1(0)
  print(P.division_points(2))

if __name__ == "__main__":
  get2torsion('BN254')
  get2torsion('BLS12_377')
```

**mratsim** 20:58
BN254 doesn't have any, BLS12_377 has some.


### 2023-09-18

**sleepingshell** 01:39
I'm implementing KZG and multiproofs in evaluation form (with the domain defined at roots of unity). How can I properly perform the division at a point outside of the domain? Won't this point also end up just being one of the roots of unity?

**mratsim** 08:21
There is the KZG multiproofs blog post by Dankrad

**mratsim** 08:23
for division off domain https://github.com/mratsim/constantine/blob/master/constantine/math/polynomials/polynomials.nim#L137-L155


```Nim
func differenceQuotientEvalOffDomain*[N: static int, Field](
       r: var PolynomialEval[N, Field],
       poly: PolynomialEval[N, Field],
       pZ: Field,
       invRootsMinusZ: array[N, Field]) =
  ## Compute r(x) = (p(x) - p(z)) / (x - z)
  ##
  ## for z != ωⁱ a power of a root of unity
  ##
  ## Input:
  ##   - invRootsMinusZ:  1/(ωⁱ-z)
  ##   - poly:            p(x) a polynomial in evaluation form as an array of p(ωⁱ)
  ##   - rootsOfUnity:    ωⁱ
  ##   - p(z)
  for i in 0 ..< N:
    # qᵢ = (p(ωⁱ) - p(z))/(ωⁱ-z)
    var qi {.noinit.}: Field
    qi.diff(poly.evals[i], pZ)
    r.evals[i].prod(qi, invRootsMinusZ[i])
```

**sleepingshell** 17:33
Ah yes, thank you. I read the article and implemented basically this, but wasn't sure about simply using the point itself and not doing some sort of transformation regarding the domain.

**mratsim** 17:57
Sometimes when implementing math, you can just implement what's written on the box.

**sleepingshell** 17:58
Yup, I've come to realize that. Implementing it has made me understand the math better, though.

**mratsim** 18:02
Oh I was joking, too many times something looks deceptively simple and then you have a rabbit hole.

Like you pick the formula for elliptic curve addition in the Elliptic Formula Database and then you learn that they don't deal with doubling, negation and infinity points ....

**sleepingshell** 18:25
Deceptively simple is definitely a good term for it!


### 2023-09-20

**chfast** 20:25
They don't document it well, do they?

**mratsim** 20:47
For academics maybe, the formal protocol is enough. But as Churchill (?) almost said "No theory survives first contact with reality" (No plan survives first contact with the enemy)


### 2023-10-05

**nunocloth** 16:12
Hi, 
In Ethereum consensus, the XOR of the hash values of the block proposers' BLS signatures for the epoch numbers is used as the RANDAO value.
https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md#aside-randao-seeds-and-committee-generation
Is there a security proof for this? Also, why is the hash value of the BLS signature used instead of VRF? Thank you in advance!


### 2023-10-06

**mratsim** 18:05
isn't that a one-time pad?


### 2023-10-07

**nunocloth** 00:59
Yeah, I think the reason for using XOR is the same as that of a one-time pad. But in my understanding, the RANDAO value and each value taken by XOR need to be (1) deterministic, (2) uniformly distributed, and (3) unpredictable (for those who do not know the private key). VRF satisfies these three conditions, but I have not been able to find any literature proving (3) for the  BLS signature + hash.

**mratsim** 09:11
In 2018-2019 <@269786774660710400> was hyping a VDF for RANDAO, but more research was needed and the current RANDAO is/was a stopgap as far as i remember. Then other stuff took priority.

**mratsim** 09:12
https://ethresear.ch/t/minimal-vdf-randomness-beacon/3566

**justindrake** 09:28
The reason for using XOR is that it’s commutative. That marginally reduces the grinding opportunity for an attacker that can recursively use grinding to have some control over the ordering of validators.


### 2023-10-19

**pcaversaccio** 15:27
hey guys, happy to announce our initiative about helping support the NIST ECC Bug Bounty: https://twitter.com/pcaversaccio/status/1715021011576320011. TL;DR: For `secp256r1`, the seed is `c49d360886e704936a6678e1139d26b7819f7e90` and we don’t know how it has been exactly calculated. That is what this bounty essentially seeks to change. Apparently, it's something close to "SHA1("Jerry deserves a raise")". Would appreciate spreading this initiative & any donations are ofc welcome 😃

**elliottdehn** 17:55
So if we're talking about "login" on the blockchain, we need to use ZK Proofs so that the password doesn't leak. However, can't someone sniff the ZK proof you use to login and use it themselves ahead of you? How do we make ZK proofs such that we provide an expected salt (address of prover) to an unknown password? Can anyone tell me how something like login could be made to work without front-running? Thanks.

**_shemnon** 20:41
ERC-4361 / Sing-in with Ethereum is likely the system you want instead of ZKP.  Comparing it to a traditional password login system instead of hashing the password and storing the hash the password creates a public/private key pair and the public key is stored where a hash would be stored.  The "salt" is the challenge login message used by login with ethereum (which has a nonce to serve as salt anyway).


### 2023-10-23

**mratsim** 07:39
you don't need ZK-proofs. It's one way, but Augmented PAKE protocol can do password auth without password exchanges: https://en.wikipedia.org/wiki/Password-authenticated_key_agreement#Augmented_PAKE

**mratsim** 07:40
see: https://blog.cloudflare.com/opaque-oblivious-passwords/

> At Cloudflare, we’ve been asking if there is something that can be done now, imminently. Today’s deep-dive into OPAQUE is one possible answer. OPAQUE is one among many examples of systems that enable a password to be useful without it ever leaving your possession. No one likes passwords, but as long they’re in use, at least we can ensure they are never given away.


### 2023-11-14

**jwasinger** 09:58
how do zk-EVMs support EC primitives which work over base fields that are larger than the one used in the circuit?  For example, upcoming bls precompiles

**sky.cactus** 10:10
Taking a wild guess, but can't you just break the problem up into smaller parts, solve them independently then combine the results?

**sky.cactus** 10:10
e.g., you can do big number addition via a series of small number additions that you accumulate.

**sky.cactus** 10:11
I would *assume* that similar techniques are possible over finite fields.

**jwasinger** 10:13
that seems reasonable


### 2023-11-15

**mratsim** 16:49
I don't think any zkEVM has EIP 2537 implemented though. But as <@301186049323958275> said you can stitch, actually the modexp can serve as inspiration as parameters can be > 256 bits.

I remember seeing a spec but it's not here :/ https://github.com/privacy-scaling-explorations/zkevm-specs/tree/master


### 2023-11-30

**norwayfish** 18:44
Someone's told me Quantinuum projects the quantum volume growth to be x10/year vs Moore's law 2x/2 years. With that estimate, they expect to start breaking elliptic curve diffie hellman within 2-3 years. It seems like majority of people here are unbothered by this fact though, I was wondering what people were thinking of this?


### 2023-12-01

**sky.cactus** 04:22
I wouldn't put much stake in the predictions of a company that needs to pitch to investors.

**sky.cactus** 04:23
I would estimate that the time required to migrate away from ECDSA is on the order of a year if there was sufficient pressure to do so, so as long as there is ~1 year notice of breaking elliptic curve cryptography there would be time to adjust.  That being said, as always I feel like the right solution is a new blockchain that people can *voluntarily* migrate to at their leisure.

**norwayfish** 18:14
But how exactly do we migrate away from ECDSA? Everyone's public key is forever in the history? You can't simply update the nodes to use a new algo for the same key pair, you literally need a mechanism to move funds from one key to another?

**norwayfish** 18:15
Am I understanding this correctly?

**norwayfish** 18:17
If that's the case, then this should be offered and forced to be done by every user like today? Are we just betting that everyone will migrate 'quickly enough' (when it's offered), otherwise you lose your funds?

**norwayfish** 18:25
and even then our only bet is lattice based PKE

**sky.cactus** 18:26
One could imagine a migration from one key type to another, and once you migrate the old keytype cannot be used anymore.

**norwayfish** 18:28
but this requires the user to explicitly use their key to transfer all of their funds from all of their accounts to new accounts before a certain deadline

**norwayfish** 18:28
how do you even announce to everyone that this needs to be done and as soon as possible

**sky.cactus** 18:30
It is certainly a hard problem!  I would also like to see account abstraction focused on sooner rather than later, which would allow users to use other cryptographic primitives.

**sky.cactus** 18:31
However, I am a bit hesitant to say that this is a problem that needs to be solved *immediately* just because one company claims that quantum computers are soon (especially since they have incentive for people to believe this).

**tersec** 18:32
One challenge is that one cannot simply specify "a new algo", one has to specify which new algorithm. There are leading contenders, but it's also a relatively immature space, where even competent cryptographers are submitting algorithms which get (by usual cryptography standards) quickly/catastrophically broken: https://arstechnica.com/information-technology/2022/08/sike-once-a-post-quantum-encryption-contender-is-koed-in-nist-smackdown/

**tersec** 18:35
Or Rainbow, another post-quantum candidate, https://eprint.iacr.org/2022/214 was also broken (and not just in the "it takes 2^120 time rather than 2^128 time", but "Breaking Rainbow Takes a Weekend on a Laptop")


### 2023-12-06

**mratsim** 09:32
in 2021, they managed to factor https://www.nature.com/articles/s41598-021-95973-w


### 2024-01-06

**cryptocurrencycambodia** 18:55
Hi


### 2024-01-15

**cornwell9739** 13:21
Any luck in finding a reply to this BLS related question (Splitting zero attack)? I also opened a stackexchange post about it since I saw this question asked in several venues, but never found an answer. https://ethereum.stackexchange.com/questions/158462/bls-signatures-and-the-splitting-zero-attack

**aragirtas** 17:52
Unfortunately no reply.


### 2024-01-18

**mratsim** 12:46
The splitting zero attack has been known since 2019 and addressed by https://ethresear.ch/t/fast-verification-of-multiple-bls-signatures/5407
in all libraries used in Ethereum.

**mratsim** 12:47
They are part of the Ethereum BLS test suite: https://github.com/ethereum/bls12-381-tests/blob/master/main.py#L483-L501


### 2024-01-27

**.fjl** 21:21
About ECDSA again, one problem I see with moving to a different account cryptosystem, is that moving all funds of a user account might not be possible so easily. We could already start preparing for the migration now by sketching out a protocol feature where an account can be named as the 'heir' of another account, i.e. you could sign a 'will' with your ECDSA key nand authorize a different address to act in the old one's place.

**.fjl** 21:22
The main issue is that people need to have fully completed their migration/will by the time ECDSA gets broken


### 2024-01-28

**sky.cactus** 04:55
In theory, an account could be upgraded with a non-ECDSA public key while still retaining their ECDSA generated address.  Transactions would need signed against the non-ECDSA key, the second public key would need to be indexed, and ecrecover would need to way back to the original address.

**sky.cactus** 04:56
I suspect that migration is a better strategy overall, but I wanted to mention the alternative.

**sky.cactus** 04:57
I'm still pro ossification and multichain though, and think that people should just be building new blockchains that use quantum resistant addressing which, over time, people can migrate to.


### 2024-02-08

**wzht** 09:17
Is there a twisted edwards form of bn254? I can only see a short weierstrass form where a = 0, b = 3, g(1, 2)


### 2024-02-17

**7legs** 19:51
Howdy, I’m just here for the cryptography discussion but I think this discord server boots you if you don’t talk after a few hours, so, hello


### 2024-02-18

**sky.cactus** 04:44
Discord doesn't kick you for not talking.  Please don't spam.


### 2024-02-24

**ken_kaneki420** 12:54
Pretty sure i saw a Twisted edwards form of bn254 in the arkworks github


### 2024-02-29

**sky.cactus** 04:37
I would love to see a more human readable version of this: https://eprint.iacr.org/2024/264.pdf

**sky.cactus** 04:37
(yes, I am saying that cryptographers are not human)


### 2024-03-02

**treyzania** 00:49
is this as big of a deal as it seems from the abstract?

**treyzania** 00:50
or is there some caveats to it beyond the usual trusted setup reqs?


### 2024-03-05

**chfast** 18:08
Considering the bn254 pairing, is there a way to generate example of `e(A, B) = e(C, D)` where `D` is not from the G2 subgroup?


### 2024-03-06

**.vbuterin** 09:26
`e(G, random) = e(G * k, random / k)` , where `random` doesn't have to be from the subgroup?

**chfast** 10:58
I made something simpler for the precompile: `e(A, random) * e(-A, random) = 1`.

But thanks, I may generate examples with your approach too.

So why do we need the subgroup check anyway?


### 2024-03-07

**mratsim** 10:15
The subgroup check avoids small subgroup attacks which would allow people impersonating a private key.

- https://jonasnick.github.io/blog/2017/05/23/exploiting-low-order-generators-in-one-time-ring-signatures/
- https://www.getmonero.org/ru/2017/05/17/disclosure-of-a-major-bug-in-cryptonote-based-currencies.html
- https://loup-vaillant.fr/tutorials/cofactor

**chfast** 10:16
But this is a user concern, isn't it? Or a smart contract actually need to know the inputs are not from a small subgroup or otherwise it cannot trust the proof.

**mratsim** 10:52
User's key are using secp256k1.
There are no user keys on BN254 G1 or G2.

BN254 G1 has no cofactor, so the only potential issue is for G2.
Then the question becomes, can a smart contract use the lack of subgroup checks to break pairings.

I have no cryptographic answer, but I know from debugging that if you're not in the correct subgroup, you get wrong result anytime you use an endomorphism.
And pairings use the "twist-frobenius endomorphism-twist" for efficiency.

**mratsim** 10:57
Now regarding the question, is it possible to generate D not in the subgroup,

Yes.

But you should not start the random point by multiplying with the generator point.

Instead you should start from a random x coordinate, then compute `x³ + 3/(9+i)` and then take the square root.

**mratsim** 10:57
This will give you (x, y) coordinates on the E2 curve (the "full group")

**mratsim** 10:58
You can check if that point is in the subgroup with: https://github.com/mratsim/constantine/blob/master/constantine/math/constants/bn254_snarks_subgroups.nim#L191-L217

```Nim
func isInSubgroup*(P: ECP_ShortW_Jac[Fp2[BN254_Snarks], G2] or ECP_ShortW_Prj[Fp2[BN254_Snarks], G2]): SecretBool =
  ## Returns true if P is in G2 subgroup, i.e. P is a point of order r.
  ## A point may be on a curve but not on the prime order r subgroup.
  ## Not checking subgroup exposes a protocol to small subgroup attacks.
  # Implementation: Scott, https://eprint.iacr.org/2021/1130.pdf
  #   A note on group membership tests for G1, G2 and GT
  #   on BLS pairing-friendly curves
  #
  #   The condition to apply the optimized endomorphism check on G₂ 
  #   is gcd(h₁, h₂) == 1 with h₁ and h₂ the cofactors on G₁ and G₂.
  #   In that case [p]Q == [t-1]Q as r = p+1-t and [r]Q = 0
  #   For BN curves h₁ = 1, hence Scott group membership tests can be used for BN curves
  #   
  #   p the prime modulus: 36u⁴ + 36u³ + 24u² + 6u + 1
  #   r the prime order:   36u⁴ + 36u³ + 18u² + 6u + 1
  #   t the trace:         6u² + 1
  var t0{.noInit.}, t1{.noInit.}: typeof(P)
  
  t0.pow_bn254_snarks_u(P)  # [u]P
  t1.pow_bn254_snarks_u(t0) # [u²]P
  t0.double(t1)             # [2u²]P
  t0 += t1                  # [3u²]P
  t0.double()               # [6u²]P
  
  t1.frobenius_psi(P)       # ψ(P)

  return t0 == t1
```

**mratsim** 10:59
In my experience, it's very likely to get a point out of the subgroup.

**mratsim** 11:00
oh actually my comment confirms that you can't use endomorphisms except if in the proper subgroup ^

**chfast** 11:17
Thanks, I already did this.


### 2024-03-15

**kevaundray** 10:53
You might be referring to another curve; the group formed by the bn254 using the short weierstrass form has prime order whereas all twisted edwards curves form groups which have an even order/ a cofactor


### 2024-03-29

**.vbuterin** 00:48
https://notes.ethereum.org/@vbuterin/raise_hash_gas_costs

^ proposed EIP

**kevaundray** 15:00
- Is there consensus that gas costs should now take into consideration zk-SNARKs? (I’ve not been keeping up with that)

- What is the rationale for the new values? If we use a R1CS/Vanilla plonk proving system, then the numbers would differ versus if we consider something like binius which uses binary extension fields or even a plonk proving system which has custom relations for those hash functions in question

**kevaundray** 15:03
Maybe im missing something; why does ripemd stay the same?


### 2024-03-30

**.vbuterin** 22:38
> Is there consensus that gas costs should now take into consideration zk-SNARKs? (I’ve not been keeping up with that)

If not, there should be!

ZK-EVMs are at a level of maturity that L1 ZK-EVMs are on the horizon.

Also, there's the consideration that today ZK-EVM L2s are often using extremely ugly and centralizing tricks to put limits on how many hashes per block they support, and increasing gas costs is the obviously correct solution, but they're scared to give their devs gas costs inconsistent with the "mainstream". That problem alone could be solved by making this an RIP, but the fact that we also want to prove L1 makes it worth doing as an EIP as well.

I'm happy to adjust exact values based on benchmarking results.


### 2024-06-07

**staticc_x** 16:05
Hey guys,

Has anyone tried to use ZoKrates' onchain verifier recently? I've got an issue where it reverts during the onchain proof verification. If you want to know the details --> https://ethereum.stackexchange.com/questions/163951/invalidfeopcode-when-running-hello-zokrates


### 2024-06-17

**gerceboss2109** 06:38
Hi can anyone provide me a list of things I need to implement peerDAS what kzg related functions I need to introduce etc ?


### 2024-06-19

**sauliusgrigaitis** 15:09
You can start here https://github.com/ethereum/c-kzg-4844/compare/main...das

**gerceboss2109** 15:10
Thanks a lot . I read about it a bit, like it is also referring go-kzg


### 2024-06-27

**0xabix** 18:30
Hey all, 

If I want to understand formal verification in a more structured manner, is this a good way to do that?


### 2024-07-01

**mratsim** 14:37
"this" ?


### 2024-07-22

**batenieth** 15:39
https://x.com/koeppelmann/status/1815334467189330053


### 2024-08-17

**chfast** 16:54
In the KZG proof verification (aka point evaluation precompile) the G1 subgroup check is not needed.

**potuz** 17:45
This has been one of the issues where lack of understanding in implementers has lead to a lot of unnecessary cycles. Prysm aggregation got divided by 10  because of finding this bug  essentially. I'm sure there's many more places where we're verifying subgroup belonging when we shouldn't

**chfast** 18:50
So confirmed? I wasn't sure. Is there any write up about it?

**chfast** 18:53
Is this enough? https://github.com/ethereum/consensus-specs/blob/dev/tests/core/pyspec/eth2spec/utils/bls.py#L341

**potuz** 19:19
I remember discussions in the C-KZG channel a year ago about this. I think it was  Herold Gottfried arguing that it was unnecessary. Don't know his handle to tag here

**kevaundray** 20:22
why?

**kevaundray** 20:23
I'm not sure about the case for the bls API, but with the 4844 precompile, the API was pretty hard to get wrong imo because the "bulk" of the work was being abstracted away into the crypto library. 

The subgroup check is not seen by the implementor of the precompile

**kevaundray** 20:25
For reference:

```python

def kzg_to_versioned_hash(commitment: KZGCommitment) -> VersionedHash:
    return VERSIONED_HASH_VERSION_KZG + sha256(commitment)[1:]

def point_evaluation_precompile(input: Bytes) -> Bytes:
    """
    Verify p(z) = y given commitment that corresponds to the polynomial p(x) and a KZG proof.
    Also verify that the provided commitment matches the provided versioned_hash.
    """
    # The data is encoded as follows: versioned_hash | z | y | commitment | proof | with z and y being padded 32 byte big endian values
    assert len(input) == 192
    versioned_hash = input[:32]
    z = input[32:64]
    y = input[64:96]
    commitment = input[96:144]
    proof = input[144:192]

    # Verify commitment matches versioned_hash
    assert kzg_to_versioned_hash(commitment) == versioned_hash

    # Verify KZG proof with z and y in big endian format
    assert cryptolibrary.verify_kzg_proof(commitment, z, y, proof)

    # Return FIELD_ELEMENTS_PER_BLOB and BLS_MODULUS as padded 32 byte big endian values
    return Bytes(U256(FIELD_ELEMENTS_PER_BLOB).to_be_bytes32() + U256(BLS_MODULUS).to_be_bytes32())
```

**kevaundray** 20:35
Still not sure I understand why it would need to be removed though I would be against removing subgroup checks for a few reasons:

- They should cost about 200microseconds for both subgroup checks vs the pairings which costs 1ms (So I don't think its a major bottleneck?)
- I've been strongly for cryptography APIs to always sanity check user input at the beginning of the function call, so there is no way for the user to mess it up. 

> There is one exception which I think is what Potuz may have been referring to in c-kzg

**kevaundray** 20:38
I think this was me (?)

Go-kzg does not do subgroup checks when loading the trusted setup because its a static file that doesn't change. Instead, there is a recommendation which is to add a test in their codebase that does the subgroup check on the static file.

EDIT: I don't see this in downstream codebases, but go-kzg does have this test on the static file

**potuz** 20:46
Oh I wasn't referring to Kzg itself: in Prysm there were plenty of subgroup checks for keys that were previously verified to be valid. Seemed like the rationale pre merge was: if in doubt, check, better safe than sorry. Two years later and  1M validators more, the story is different

**kevaundray** 21:05
Oh right, I think the bls api could be improved in that regard. If it becomes an issue in the future, feel free to ping me with a Prysm issue and I'll take a look


### 2024-08-18

**chfast** 09:19
I need to do some work with the KZG precompile. It is always a big warning if there are cases in the implementation which are not covered by the test vectors. This usually means that tests sucks. But it this situation, it looks such test vectors are mathematically improbable to create.

Furthermore:
- the reference implementation doesn't have the subgroup checks.
- the implementation I'm working with (Silkworm, probably based on c-kzg) does have the subgroup checks.
- the procompile is heavily downpriced. for me it runs at ~50Mgas/s while EVM itself ~1000Mgas/s.

**chfast** 10:09
BTW, why is the proof allowed to be 0?

**kevaundray** 16:53
> the reference implementation doesn't have the subgroup checks.
I'll need to double check if this is the case for eip7594, though for 4844, I think it should have these checks.

The method for the precompile specifically should be this one: https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/polynomial-commitments.md#verify_kzg_proof

When we receive the raw untrusted byte, then we call: `bytes_to_kzg_commitment` for the commitment or `bytes_to_kzg_proof` for the proof.

These methods respectively should call `validate_kzg_g1`

I do think that the naming of `bytes48_to_G1` is probably confusing since its only called internally to convert the bytes type into actual elliptic curve points so that you can do something like an MSM or elliptic curve operations on it. 

It would be less confusing if we removed `bytes48_to_G1` and `bytes96_to_g2` entirely from the "public spec API" I think or added more docs to say why one would call them

**kevaundray** 16:55
----------------------------------------------------------

> the implementation I'm working with (Silkworm, probably based on c-kzg) does have the subgroup checks.
To be concrete, this is the correct behaviour -- can you link a PR that I can look at ?

**kevaundray** 16:59
-----------------------------------------------

> the procompile is heavily downpriced. for me it runs at ~50Mgas/s while EVM itself ~1000Mgas/s.

You are suggesting that it should possibly be doubled? I have not looked at these in a while, so would be interested in any new findings re this, the bn254 benchmarks which last time I checked seem to be overpriced, and EIP 2537

**kevaundray** 17:31
------------------------------------------------

> BTW, why is the proof allowed to be 0?
Any point on the elliptic curve should be a valid witness and it should still be sound

**kevaundray** 17:52
Heres a rough sketch as to why proof == 0 is okay and needed for completeness:

https://hackmd.io/@6iQDuIePQjyYBqDChYw_jg/SkdbQn1sC

You can skip to verification for brevity (Haven't fully proof-read 🙂 )

**chfast** 18:30
O wow, this is great. Big thanks for your time. If you publish this I'm happy to link it from my code.

**chfast** 18:38
Sorry, my bad. I really missed the `bytes_to_kzg_commitment` function because later the commitment still looks like bytes because the `bls.bytes48_to_G1` is used...

**kevaundray** 18:49
Yeah, I think thats a bit confusing  in hindsight -- a tongue in cheek rename for  `bls.bytes48_to_G1`  would be : `bls.typed_bytes48_to_concrete_g1_type_needed_by_underlying_bls_library`

So it is bytes, its just that its "typed bytes" and the current API needs you to convert it to the concrete type needed by the underlying library

**kevaundray** 18:49
Feel free to copy-paste wherever you want!

**chfast** 18:56
I mean you can give it a nice URL...

**kevaundray** 19:06
changed to <https://hackmd.io/@kevaundray/kzg-is-zero-proof-sound>

**chfast** 19:06
One more stupid idea: can you combine the subgroup checks by adding the points and performing the check once?

**kevaundray** 19:12
This would not be sound because the resultant point could be in the subgroup whereas the two individual points are not necessarily.

If you imagine that you have P1 = P + B and P2 = Q + 3B

Lets say P and Q are in the subgroup, but B is not, so P1 and P2 should get rejected.

When I add them together, I get P1 + P2 = (P + B) + (Q + 3B) = (P+Q) + (B + 3B)

The (P+Q) part is in the prime order subgroup, but if B has order 4 for example, then (B+3B) will become 0 and as a result you have P1+P2 = (P+Q) which does past the test.


### 2024-08-19

**rjected** 21:24
Do you have a link to these benchmarks?

**chfast** 21:32
I don't propose changes, but because of the low price it may be tempting to remove not-strictly-needed checks. And this runs 20x slower than the EVM on average.

<@122421399213047814> if you are asking me, I'll probably add the benchmark results later to the implementation PR. https://github.com/ethereum/evmone/pull/972

**rjected** 21:55
Was asking Kev, specifically bn254/bls benchmarks that show it is overpriced, but this is also helpful

**kevaundray** 22:32
Ah right, the point eval precompile for example is doing a pairing, yet the whole precompile was cheaper than just doing a bn254 pairing — on mobile, so I can’t remember the difference, though I do remember it being significant

You can also check the difference between eip2537 gas costs (though it’s not finalized) and the gas cost for the existing bn254

**kevaundray** 22:38
Just comparing field sizes, I would expect bn254 to cost something on the order of 30-40% less than bls12-381


### 2024-08-20

**chfast** 07:06
I'll include numbers for other precompiles too.


### 2024-08-23

**mratsim** 13:18
https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/76

**rjected** 14:44
Would be interesting to see how other libraries fare, I imagine not every client uses constantine

**mratsim** 16:23
None at the moment but Besu and Nimbus are integrating it.

EIP-2537 aren't too bad.
max 15% perf difference between state-of-the art and slowest on non-MSM operations
up to 70% perf difference between Constantine/Gnark and blst for MSM due to BLST not using batch affine additions.

BN254 impls are really bad, AFAIK current Nimbus and Besu, and probably Nethermind are using a port of https://github.com/zcash-hackworks/bn/ to their language and this is at minimum 10x slower than kilic's or gnark go implementations.

**rjected** 16:23
yes

**rjected** 16:25
We use the fork as well, it's extremely slow, there's one library that's 2x faster, but ultimately it's hard to find bn bindings in rust that are fast _and_ not a nightmare build system wise

**rjected** 16:26
When you say up to 70% perf different between constantine / gnark and blst, you mean that blst is slower right?

**mratsim** 16:26
yes

**mratsim** 16:27
if you have Nim and Rust installed

```
git clone https://github.com/mratsim/constantine
cd constantine
cargo test
```

**mratsim** 16:28
see CI: https://github.com/mratsim/constantine/blob/master/.github/workflows/ci.yml#L325-L338

**mratsim** 16:29
and you just pass the input as byte buffer: https://github.com/mratsim/constantine/blob/master/constantine-rust/constantine-ethereum-evm-precompiles/src/lib.rs#L62-L111

**rjected** 16:29
Given the speed I may write a bench to see what it would take to integrate in revm

**mratsim** 16:30
another venue I was considering is to have an assembly code generator so that Cosntantine directly generates assembly file that can be used with nbindgen, and no nim is needed anymore.

**rjected** 16:31
can you get portable binaries that way?

**rjected** 16:31
that would be my only concern

**mratsim** 16:32
I would generate binaries for x86, arm, risc-v, mips, nvidia, amd with a fallback to Nim.

**mratsim** 16:32
with the various relevant OS as well

**mratsim** 16:33
Ihave some of my experiemnts there for AMD, Nvidia GPU: https://github.com/mratsim/constantine/tree/master/constantine/math_compiler

And reported perf issues to LLVM folks for x86 and ARM: https://github.com/mratsim/constantine/pull/456

**mratsim** 16:39
```
git clone https://github.com/mratsim/constantine
cd constantine
CC=clang nimble bench_eth_evm_precompiles
```

**mratsim** 16:39
You need Nim 1.6.x or Nim 2.0.2, 2.0.4 or latest 2.08 installed.

**mratsim** 16:40
This will give you a table like this
[attachment: image.png]


### 2024-08-28

**chfast** 12:34
Can I use `blst_fp12_finalverify` for the KZG proof verification?

**mratsim** 18:20
yes

**mratsim** 18:21
It would be hidden here: https://github.com/ethereum/c-kzg-4844/blob/main/src/eip4844/eip4844.c#L369

**mratsim** 18:23
and you would replace what's at the end there by finalverify: https://github.com/ethereum/c-kzg-4844/blob/main/src/common/utils.c#L184-L187

it would look like this: https://github.com/status-im/nim-blscurve/blob/master/blscurve/blst/blst_min_pubkey_sig_core.nim#L269-L297

**chfast** 18:49
Ok, thanks. Although the `blst_fp12_finalverify` is simpler API. It takes two GT points. Not sure why c-kzg didn't use it.


### 2024-08-29

**chfast** 10:48
There is a typo, it should be [s - z]₂.

**chfast** 19:52
<@427491045308235776> <@122421399213047814> I finished the implementation of `point_evaluation`. Benchmark number for all precompiles are included in https://github.com/ethereum/evmone/pull/979#issuecomment-2318808162.
Also, it would be great if you could review the implementation (`kzg.cpp` file).

**rjected** 20:49
are there hardware details for this bench?

**chfast** 20:50
Intel Ultra 7 155U 4.0 GHz

**rjected** 20:50
awesome thx

**mratsim** 21:47
how come EVMMAX add is so much slower than libff (4x) and scalar mul is actually as fast?

**mratsim** 21:48
can you run constantine benches on the same machine?

```
git clone https://github.com/mratsim/constantine
cd constantine
CC=clang nimble bench_eth_evm_precompiles
```

**mratsim** 21:48
(assuming nim v2.0,8 and Clang are installed)

**chfast** 21:49
This is quite bad machine for benchmarks 🙂 But I'll try tomorrow

**mratsim** 21:49
due to the 3 types of cores?

**chfast** 21:50
I pin the benchmark to a performance core, but I also need to down-clock it from 4.5 to 4.0 GHz to keep the temperature stable.

**chfast** 21:52
The evmmax is somehow PoC. No assembly, keep it simple. although there are some improvements in the pipeline.

**chfast** 21:53
Specifically, we generated the field inversion using addchain tools, but it is relatively slow. libff in this context is using GMP.

**chfast** 21:54
On the flip side there are high-level optimization missing in libff. They make pairings 2-4x faster than libff even without assembly.


### 2024-08-30

**chfast** 08:48
Here you go https://github.com/ethereum/evmone/pull/979#issuecomment-2320526219.
This was smooth.

**chfast** 08:48
Oh, I have nim 1.6, but it worked...

**mratsim** 19:45
awesome, thanks. I need to find some time to add the KZG point precompile


### 2024-09-03

**julierobb.** 11:41
Any support team here 
Or cryptocurency advocate
I got an issue


### 2024-09-25

**pacrob** 18:29
Hey folks! We're adding basic EIP-2537 support to the `py_ecc` library. I've followed the existing patterns and reference docs/tests as best I can, but I'm not a cryptographer. Could someone take a look when they have time?  - https://github.com/ethereum/py_ecc/pull/146

Just looking for gut-check, verifying that I'm not missing or breaking something horribly 😄
Thanks!


### 2024-09-27

**chfast** 14:05
We finally reached the point we can implement the MSM via BLST and it has definitely linear complexity. So the EIP-2537 gas pricing has no sense in this context.

**rjected** 18:42
why does it make no sense? Linear complexity w.r.t what?

**chfast** 19:51
w.r.t. to the number of inputs. The spec says a sub-linear complexity is expected therefore there is gas discount.

**rjected** 19:53
I don't read anything in EIP-2537 referencing sublinear complexity being expected, just that compared to naive MSM, pippenger is better, hence the discount?

**rjected** 20:07
or, does the runtime just not match the gas pricing based on number of inputs?

**chfast** 20:55
I'm getting exactly the same cost per input no matter how many inputs. I.e. the cost is `num_inputs * C`. And BLST is using the pippenger algorithm or at least they claim they do.

**rjected** 21:45
hmm, I see, will try to replicate


### 2024-09-30

**draganrakita** 10:51
Just to note that blst rust bindings does some workflow in thread pool so when calculating gas this needs to ba taken into account. It will use clot `blst_p1s_mult_pippenger` only if `cpu_n < 2` https://github.com/supranational/blst/blob/6f3136ffb636974166a93f2f25436854fe8d10ff/bindings/rust/src/pippenger.rs#L143

**draganrakita** 10:52
Do we have code that did this gas estimations, this could be very valuable?

**chfast** 11:20
As we discussed with geth, we don't want a precompile to run on multiple threads. <@427903869226582018> <@360491619402776577>

**draganrakita** 11:33
Agreeing on this, gas pricing should be made on single thread. Just making a note **if** benchmark for gas discount was made in rust and this feature was enabled we should revisit it.

**kevaundray** 14:39
In deployment, would you be running it on multiple threads? Or is this just for gas benchmarks?

**kevaundray** 14:40
Interested in what <@427903869226582018> , <@425274498732916736> and others are doing here

**jwasinger** 14:43
Geth will run it with multiple threads.

**kevaundray** 14:47
Whats the rationale for this? Versus running it on a single thread?

**kevaundray** 14:47
just trying to figure out how folks are thinking about benchmarking on a single thread and then running on multiple threads

**draganrakita** 14:47
There is no reason not to run in multiple threads

**kevaundray** 14:49
The discrepancy between measuring on a single thread is fine then I’m guessing?

**jwasinger** 14:52
I think for gas benchmarking:  conceptually the EVM is a single thread of execution, and we want to keep the pricing tuned to not break that assumption.

But clients are free to run it however they want to maximize performance.

**kevaundray** 14:54
Yeah makes sense — do clients do this with other precompiles too?

**jwasinger** 14:54
off the top of my head, I can't think of another existing precompile that benefits from multithreading

**kevaundray** 14:55
Or perhaps there has not been a precompile big enough to warrant it?

**kevaundray** 14:55
Okay I see

**chfast** 16:09
I'm also against of considering multi-threading execution:
1. As already mentioned, since 10 years EVM is single-threaded. You should not suddenly and silently drop a thread-pool to it.
2. What is your baseline? 4, 16 or 256 threads?
3. You need a thread-pool in your EVM. This is complicated component with non-deterministic properties. You benchmark it in clean environment, but in production other CPUs may do something useful (e.g. networking, io, beacon chain client, db compacting, metrics).

**kevaundray** 16:35
To clarify, when you deploy, you will be running the msm precompile on a single thread?

**chfast** 16:38
Yes. We actually have no other option even for testing.


### 2024-10-02

**chfast** 09:46
Do we need to prepare anything for ACDC tomorrow?

**kevaundray** 10:55
Mainly just recommended gas numbers based on your benchmarks, so that all clients can come to consensus on the appropriate repricing

**chfast** 12:45
Ok, this is simple because this is linear: so `k * multiplication_cost`

**kevaundray** 12:48
Is multiplication_cost the cost for a regular scalar multiplication?

**chfast** 12:48
yes

**kevaundray** 12:49
Shouldn’t it be lower? Since doing multiple scalar multiplications and then adding the results together should be slower than using the pippenger algorithm to compute one large msm

**chfast** 12:50
That's why addition is for free.

**kevaundray** 12:54
I mean to say that the following should not have the same cost unless there is something wrong with the precompile:

res = scalarMul(a_0, G_0) + scalarMul(a_1, G_1) 

vs 

res = msm([a_0, a_1], [G_0, G_1])

**kevaundray** 12:55
In the latter, it should be able to amortise the cost of the scalar multiplications across the two inputs in those case

**chfast** 13:00
Unfortunately, we are not able to make BLST match this theory and execution is linear. Either someone shows me how to get sub-linear complexity using BLST or we are shipping linear costs.

**potuz** 19:42
I'm curious have you tried this on different hardware? Blst is notorious for having different ARM paths and it seems that Apple is popular among Ethereum core devs

**chfast** 20:37
The same is on Apple M3

**potuz** 20:41
Ahh yeah that's also ARM, can you run on intel? if you tell me what benches you're running I could try at home tomorrow

**chfast** 20:42
I did run on recent Intel, my colleague on M3.

**potuz** 20:43
Ohh I see, you are getting linear on AMD too, gotcha


### 2024-10-03

**chfast** 10:57
I think I overshoot here. The curve is ~0.5n

**chfast** 12:05
Sneak peek...

**chfast** 20:09
[attachment: G1MSM_cost_per_input_normalized_to_G1MUL.png]

**chfast** 20:10
https://ethereum-magicians.org/t/eip-2537-bls12-precompile-discussion-thread/4187/81


### 2024-10-04

**rodiazet** 09:01
Is someone interested in reviewing pairing precompile for BN254 curve? https://github.com/ethereum/evmone/pull/852

**jwasinger** 12:30
does an implementation of ecmul for bls (whether g1/g2) using GLV require a subgroup check?

**jwasinger** 12:37
obviously the precompiles are specced to require subgroup checks.  But does the GLV optimization require it?

**mratsim** 16:47
multipairing can also benefit from multithreading

**mratsim** 16:50
the discount being too steep matches my own benches, however BLST does implement the bucket algorithm and should be sublinear.

**chfast** 16:51
It is. But see the report https://discord.com/channels/595666850260713488/800773302213279784/1291492438678044694.


### 2024-10-07

**rodiazet** 13:26
According to the msm recent benchmarks it looks that in case we check the  subgroup (which means we can use the endomorphism acceleration) we lose all the benefits of using the endomorphism speedup. The algorithm becomes linear. It looks even much worse for many points which I assume is the most important case for ZK.  Even gnark with subgroup check looks very bad. W/o the check it's much faster than blst.

**rodiazet** 13:59
[attachment: G1MSM_cost_per_input_normalized_to_G1MUL.png]


### 2024-10-09

**chfast** 13:38
Is this change for BSL ok? https://github.com/ethereum/evmone/pull/1046


### 2024-10-11

**jwasinger** 07:57
I did some benchmarks for bls ecmul in gnark for glv, double-and-add and subgroup checks.
```
BenchmarkG1JacScalarMultiplication/double_and_add_(2_bit_window)-12                 9188        124130 ns/op
BenchmarkG1JacScalarMultiplication/GLV-12                                          15762         75613 ns/op
BenchmarkG1JacScalarMultiplication/subgroup_check-12                               21189         56661 ns/op
...
BenchmarkG2JacScalarMultiplication/double_and_add_(2_bit_windowed)-12                 3000        403193 ns/op
BenchmarkG2JacScalarMultiplication/GLV-12                                             5066        236869 ns/op
BenchmarkG2JacScalarMultiplication/subgroup_check-12                                 14960         82193 ns/op
```

**jwasinger** 07:58
so keeping subgroup checks for mul makes sense with gnark

**mratsim** 11:58
i think it was for MSM.

The gas formula is sublinear (and too steep) but on their benchmark, MSM + N subgroup checks have a linear cost.

**kevaundray** 12:04
can you show the code used for double_and_add_2_bit_window? Is it using wNAF?

**jwasinger** 12:06
no NAF: https://github.com/Consensys/gnark-crypto/blob/master/ecc/bls12-381/g1.go#L505-L537

**kevaundray** 12:06
BenchmarkG1JacScalarMultiplication/GLV <- This is without subgroup checks? 

and BenchmarkG1JacScalarMultiplication/subgroup_check <- This is GLV with subgroup checks?

**jwasinger** 12:07
ah... sorry, it's confusing:  `*subgroup_check` is only the subgroup check.  `GLV`/`double_and_add...` are multiplication without subgroup check.

**jwasinger** 12:08
https://github.com/jwasinger/gnark-crypto/tree/subgroup-check-bench

**kevaundray** 12:10
So without subgroup check, a regular scalar multiplication without the glv optimization is `124,130 ns/op`

The subgroup check costs `56661 ns/op` and the glv version of scalar multiplication costs `75613 ns/op` so altogether the cost would be `132,274 ns/op`

Does that sound correct?

**kevaundray** 12:19
Thanks for the link -- so I would draw the opposite conclusion from those benchmarks then; if the subgroup check is needed with glv, then its not better than having no subgroup check without glv optimization

**jwasinger** 12:21
>  keeping subgroup checks for mul makes sense with gnark

That was the same opinion I was trying to express

**jwasinger** 12:22
"from geth pov: keeping subgroup checks for the mul precompile makes sense if we use gnark/GLV" - is what I meant to convey

**mratsim** 19:49
Those are my bench in cosntantine.

subgroup check + GLV + wNAF is faster than a naive double-and-add but slower that plain wNAF.
[attachment: spectacle_20241011_094803.png]
[attachment: spectacle_20241011_094718.png]


### 2024-10-14

**rodiazet** 08:09
To use glv you have to use point from prime order subgroup. This is the requirement which makes the endomorphism a multiplication map which is exactly what we need to make this acceleration. Haven’t analyzed the proof yet but it I think we can be quite sure about it

**rodiazet** 08:22
BTW. For G2 point multiplication blst uses GLS which is faster than GLV. Did not have time to read the paper yet but from its very beginning it looks similar and uses the same assumption of the subgroup order.


### 2024-10-15

**potuz** 09:21
I'll ask here instead of the BLS precompile thread as there are more cryptographers that look here. The issue is the following
- the algorithm to perform a linear combination in BLS is sublinear in the number of points
- problem is that we perform the subgroup check on each of the points in the input. Since this check is O(1) for each point, the check itself is linear in the number of points. 
- this makes the whole linear combination take linear time in the input. 
- I claim that if instead of doing the check point by point we do (possibly multiple) random linear combinations of the same input points and check the sum is in the subgroup then we keep the sublinear structure of the algorithm and it's safe anyway, since each such random combination would give approx 1/h probability of certainty where h is the index of the subgroup.

**potuz** 09:22
Is the above standard or not? Cause it seems straightforward

**chfast** 10:39
A nit pick: generating N random scalars is also O(N).

**potuz** 10:52
Oh right crap, that's not a nit probably that's a killer

**potuz** 10:52
Thanks

**potuz** 10:53
I guess it's a matter of magnitude, the coefficients need be quite small so with a few bits of randomness you can cover large combinations but yeah, linear none the less

**potuz** 11:00
Now I'm curious to run the benches against your implementation, with just 8 bits of randomness per point I wonder when it becomes cheaper than doing the check on all points

**potuz** 11:02
Although 8 bits may be two little, that's at least  2^-16 likely to find a false positive

**potuz** 11:02
Assuming an attacker crafted the input

**chfast** 11:05
I think RNG should be fast enough that in the range we care about (1000) it will not dominate the picture. Although, I have a lot of questions about RNG (e.g. should it be a secure one, how to seed it). But this is for later, after we should the idea works at all.

**chfast** 11:06
I've found interesting post exploring similar idea in signature verification. https://ethresear.ch/t/security-of-bls-batch-verification/10748

**potuz** 11:09
Oh no it's much worse than this :(, imagine there's an element g that is not in the subgroup but it's double is.

**potuz** 11:09
Then it's about 1/4 to get false positives

**potuz** 11:11
So any torsion elements would produce attack vectors that would require many random throws

**potuz** 11:12
Alright, I feel better, it did seem like either completely standard or broken 😆

**kevaundray** 11:13
I think this is not secure because the probability of an element passing the check that is not in the subgroup is 1/size_of_subgroup.

If we imagine there is a point P in the prime order subgroup, ie the check should pass for P. 

Then we imagine that there is a point of order 2 called B. The check should fail when given B, or P + B.

I will now check B and P+B.

We generate two random elements r1, r2 and the sum S = r1 * B + r2 * (P+B)

If r1 and r2 are even then the check passes since B has order 2. The probability of r1 and r2 being even is (1/2)^2

**kevaundray** 11:14
I wrote something similar here yesterday, but it might not have been legible 😅  https://discord.com/channels/595666850260713488/1293956979848380529/1295374332666712074

**kevaundray** 11:17
haha yep exactly -- in general if the random number generated "kills" the small order component of the point, then you will get a false positive

**potuz** 11:18
Yeah that's the exact same example above for the torsion element :(, it'd require many throws

**potuz** 11:18
Jinx

**potuz** 11:22
Do you know what's the size of the torsion of these curves <@427491045308235776> ?

**kevaundray** 11:24
For G1, I think it was ~64 bits -- it was a lot larger for G2

**potuz** 11:25
Ah nvm, it doesn't matter for this

**potuz** 11:49
ok, at least this got me to learn and read, is this the algorithm you guys use to check for membership? https://eprint.iacr.org/2019/814

**kevaundray** 12:04
I think most implement https://eprint.iacr.org/2021/1130.pdf

Though the proof in the above paper was corrected in https://eprint.iacr.org/2022/352.pdf so it might be better to read the latter for a complete view. The former is a bit easier to understand imo

**potuz** 12:06
thanks a lot, I'm trying to find the corresponding code in BLST to match up

**potuz** 12:08
hmm, BLST links to the same paper I posted

**rodiazet** 12:08
Yes. It uses this for subgroup check.

**potuz** 12:08
oh interesting there's also a link to Kev's paper, so probably both are used

**rodiazet** 12:09
yes and I think they chose faster one. Not sure.

**potuz** 12:11
Lol, the check for Bowe seems to be under an #if 0, and then they use Scott on the #else branch. Apologies for the noise in this channel, but found this funny

**kevaundray** 12:13
was grepping the issues and this seems to be the related issues for the rationale in blst:

- https://github.com/supranational/blst/issues/88
- https://github.com/supranational/blst/issues/79

**rodiazet** 12:27
In our bn254 pairing implementation we use something newer I believe. https://eprint.iacr.org/2022/348.pdf

**rodiazet** 12:33
https://ethresear.ch/t/fast-mathbb-g-2-subgroup-check-in-bn254/13974#and-even-better-5

**rodiazet** 12:34
BTW. We are still looking for someone who woud like to review the pairing I mentioned. We would really appreciate. https://github.com/ethereum/evmone/pull/852

**marchhill** 13:49
Drafted a change to the EIP to add MSM and pairings precompiles without subgroup checks: https://github.com/ethereum/EIPs/pull/8965


### 2024-10-28

**ralexstokes** 13:49
does anyone have an up-to-date solidity library for verifying BLS signatures using the EIP-2537 precompiles?

https://x.com/xenowits/status/1850181202289868864


### 2024-10-29

**chfast** 08:26
This is something we should have before considering the EIP.

**chfast** 08:27
Here is one, just replace BN with BLS. Easy. https://github.com/Layr-Labs/eigenlayer-middleware/blob/mainnet/src/BLSSignatureChecker.sol


### 2024-12-08

**makerphase** 12:41
Need someone who have very good knowledge in Arbitrum and ZK Snarks or ZK cryptography… had some freelance work for them

**gibson.ether** 16:23
This is interesting  am in


### 2024-12-09

**paulmillr** 22:14
Can someone create “post-quantum” channel? Let’s discuss migration in there. Google’s today announcement requires us to speed up.


### 2024-12-16

**mratsim** 20:07
or we can just use this channel? it's not like there would be a lot of conflicting noise

**asn_d6** 20:50
Agreed. This channel seems good enough!


### 2024-12-19

**paulmillr** 00:21
Some thoughts on small details of post quantum transition

https://ethresear.ch/t/tidbits-of-post-quantum-eth/21296

**.fjl** 22:10
Good overview!

**.fjl** 22:17
Someone mentioned p2p networking cryptography there

**.fjl** 22:18
We can migrate to another signature scheme in discv5 / ENR as well, just need to pick one.

**.fjl** 22:20
For ENRs, a big challenge is that the definition of ENR kind of relies on signatures and pubkeys being small

**.fjl** 22:20
In each ENR, we pack the public key and a signature made by the key

**.fjl** 22:21
This will not work with PQ signature schemes because they are usully much larger than in ECDSA

**.fjl** 22:22
We need to either implement some kind of 'detached signature' solution in the protocol, or find an alternative with smaller signatures, or give up on signed records.

**.fjl** 22:32
CSIDH looks promising for discv5: https://csidh.isogeny.org/index.html

**kevaundray** 23:05
> Currently aggregates signatures of all validators once per epoch (6 mins)

I read this as: at the end of an epoch all 1 million signatures are aggregated together. Is this what you meant?

**paulmillr** 23:35
Sidh was broken terribly a few years ago
Not sure diff w csidh

**paulmillr** 23:36
I’m not sure how comitees work. My impression was that 1m aggregared together but maybe it’s different?

**paulmillr** 23:36
Kyber or other KEM would work and we can combine them with existing secp256k1


### 2024-12-20

**kevaundray** 00:11
I think this would be the simplest and nicest design in theory.

My understanding is that:

**Committee selection**

- For each epoch, we take the set of active validators
-  Assign those validators to a committee of some size Y such that each committee has roughly the same size. 
- Then for each slot in the epoch we have N committees such that each slot has roughly the same number of committees.

**Voting**

- For each slot, a proposer proposes a block
-  The committees assigned to that slot vote on it. In total, we have N * Y signatures for the slot
- The votes in each committee gets separately aggregated, so we then have N aggregated signatures per slot, one for each committee

**kevaundray** 00:12
I think there was an EIP to allow us to aggregate the N * Y signatures into 1, and the issue was that each committee is signing over a slightly different message

**paulmillr** 00:13
So everyone signs now but it’s msgs which differ per comitees?

**kevaundray** 00:13
Yeah exactly -- the message is basically the same except that it includes the committee index, so we cannot aggregate over the whole slot

**paulmillr** 00:14
Not all schemes allow efficient sig aggregation

BLS is really an exception
Schnorr etc are terrible at that

So q is which pq scheme would be as efficient

**paulmillr** 00:15
People say schnorr good for threshold while in reality it’s just orders of magn worse

**kevaundray** 00:16
I think the closest thing to BLS would be lattice based or aggregation using the stark hammer

**kevaundray** 00:16
This EIP removes the index: https://eips.ethereum.org/EIPS/eip-7549

**paulmillr** 00:16
Have you seen any real benchmarks? Are they production ready?

**kevaundray** 00:19
Currently we have benchmarks of how long it takes current known proving systems to do a certain amount of hashes, which roughly lets you know how efficient hash based signature schemes will be.

It would also be good to look into lattice constructions, just so we have the numbers there

**kevaundray** 00:20
hash benchmarks: https://hackmd.io/@han/bench-hash-in-snark

**paulmillr** 00:20
But signing something is not aggregation?

**kevaundray** 00:20
Yep exactly, you would need to aggregate it inside of a stark

**kevaundray** 00:21
So the committee signs using lets say some post quantum signature scheme, then the aggregators will create a stark that aggregates them together

**paulmillr** 00:21
Great

**sky.cactus** 02:11
If we want stuff like that then I think we should be looking for signing schemes that are Stark friendly?

**kevaundray** 02:25
Yep exactly — or cheap enough given our constraints


### 2024-12-22

**mratsim** 10:24
There is a web page that tracks the status of isogeny based crypto: https://issikebrokenyet.github.io/

**mratsim** 10:25
[attachment: image.png]

**mratsim** 10:27
csidh was done by one of the folks that broke SIKE and SIDH btw

**mratsim** 10:31
Given that lattices are homomorphic, I would expect it should be possible to create an aggregation scheme using lattices

**mratsim** 10:31
[attachment: image.png]

**mratsim** 10:35
Here is one based on lattices: https://eprint.iacr.org/2022/1036

**mratsim** 10:36
aggregation is a linear combination
[attachment: image.png]

**mratsim** 10:42
there is also this for isogenies but can't access it:  https://doi.org/10.1007/978-981-99-7032-2_28


### 2025-01-08

**mariusvanderwijden** 17:34
Just fyi: https://x.com/vdWijden/status/1877046148386451732


### 2025-01-09

**potuz** 17:11
Hello, are there implementations of Pedersen commitments to an elliptic curve with the following properties:
- They are very fast, say Ristretto or similar. 
- The scalar field is F_q with q = p^r and p is small, I only need p to be at least 8 bits or so, r needs to be large enough so that it's computationally hard to find collisions for the commitments. 

Ristretto works with q=p having 255bits, are there better options?


### 2025-01-10

**kevaundray** 15:38
For 1) GLS254 is probably the fastest curve -- they should have benchmarks against Curve25519 which is the curve under Ristretto255

**kevaundray** 15:40
paper: <https://eprint.iacr.org/2023/1688.pdf>
repo: <https://github.com/pornin/crrl>

Though the repo does not look like it implements MSM, just scalar multiplications -- if your pedersen generators are fixed, you can probably try to use scalar mul with precomputations initially

**potuz** 19:33
Oh if the characteristic is 2 and they perform like Ristretto that's truly awesome I can reduce the coefficients from 32N to about N in our RLNC POC. CC <@862973562243252234>

**kevaundray** 20:31
Are you trying to optimize for CPU time?

**kevaundray** 20:36
Looking at the dalek codebase, you could probably just optimize the MSM algorithm, if the issue is CPU time. 

This is better because GLS254 has not been as battle tested as Curve25519 and there is likely a Ristretto impl in each language. If its bandwidth, not sure as I've only skimmed the RLNC post


### 2025-01-12

**potuz** 00:15
no, it's bandwidth: by choosing a field with a small subfield, I can keep the coefficients in the subfield and that is smaller to send

**kevaundray** 01:26
Is it the case that when using ristretto, the field elements themselves are also small, or do you need a small subfield to have small coefficients?

**potuz** 09:02
You need a small subfield to have small elements. In Ristretto they take 32 bytes


### 2025-01-13

**potuz** 16:24
<@427491045308235776> seems that GLS254 doesn't  have an implementation in Golang? At least I didn't see bindings from the assembly/C/Rust implementations. 

Incidentally, what is the implementation of Ristretto that I should be using? I see there's https://github.com/gtank/ristretto255  and there's https://github.com/bwesterb/go-ristretto where you yourself added code. This latter library does not have an explicit MSM implementation it seems and you need to loop, while the previous library relies on https://github.com/FiloSottile/edwards25519 which does have a variable time MSM it seems.

**potuz** 16:25
It's driving me crazy that it seems that every single cryptographer that wanted to work with this curve reinvented the wheel instead of reuing code... which one should I be using?

**potuz** 17:06
A quick look and it seems that ristretto255 is the right option

**kevaundray** 18:21
- Yep the GLS254 doesn't have a golang impl

- They both look interopable, I would use the gtank one if it has MSM -- I imagine that if we use Ristretto255, we would probably just re-implement the Ristretto part on top of stdlib and optimize the MSM algorithm

**potuz** 18:22
there's no Ristretto on the std lib afaik

**kevaundray** 18:22
Can you clarify, right now are the ristretto elements mostly zero bits?

**potuz** 18:23
No they are random

**kevaundray** 18:23
Ristretto is built ontop of edwards25519, which should be in the stdlib -- though yep the Ristretto part is not in the stdlib

**potuz** 18:23
you can start with very small Ristretto scalars, but 1) they get multiplied in each hop and 2) you need to invert them

**kevaundray** 18:24
Ah I see

**potuz** 18:24
exactly, but the Ristretto255 library does not use the stdlib it uses the upstream fork which is more complete and is is against a previous version also

**potuz** 18:24
not having a Golang impl is a killer for me, I' ll stick to Ristretto for the time being

**kevaundray** 18:25
Yeah that should be updated I think

**kevaundray** 18:35
I spoke too soon 🙂 

The version in the golang stdlib is private, so they don't expose the necessary API, see `crypto/internal/fips140/edwards25519` 

So for updates, you would need to submit it to the golang stdlib, and then wait for the upstream fork to point to a newer version of the golang stdlib with that update


### 2025-01-18

**potuz** 21:53
I'll ask here in the long shot that someone already tried this. I need to encode data as in `[]byte` as a sequence of `[]*ristretto255.Scalar`.   I can't find a library that allows me to do this in an efficient way. Actually I can't find a library that allows me to do this in an innefficient way either. I need to cook up the mapping from say each chunk of `[31]byte` to some canonical way of getting a `[32]byte` slice that encodes a unique Scalar.  Since this is clearly an intended use for these libraries, I assume that it's me that's not understanding here.  I need this in Golang, and I'm looking into https://github.com/gtank/ristretto255/blob/master/scalar.go, did anyone here have some interaction with these paths? Perhaps you <@427491045308235776> that contributed to the other library?


### 2025-01-20

**kevaundray** 14:03
I don't think I've seen any library with this functionality or at the very least, its not common in a cryptography library. 
What I usually see is a function that takes in a byte slice `[]byte` and then returns a scalar which encodes the data *but* it truncates if the data does not fit into a scalar or it returns an error if it does not fit into a scalar.

<@360491619402776577> I believe you had a library that allowed one to efficiently encode data into blobs, which sounds closer to what I think Potuz is asking for

**mariusvanderwijden** 14:04
https://github.com/MariusVanDerWijden/blob-me-baby (no guarantees)

**potuz** 14:06
yeah I can do that (already done it for Ristretto) but I'm pretty sure every single person doing Pedersen commitments has faced this problem and I'd be surprised if this is not already done correctly. 

<@360491619402776577> did you do it the most efficient way using the maximum number of bits available or did you truncate at the byte level?

**mariusvanderwijden** 14:08
I think I have one for the maximum number of bits as well

**kevaundray** 14:26
Yeah I agree that someone must have come across this usecase before.

What I usually see is:

- Assume data fits into a scalar, since its a unsigned integer of say 64 bits
- Pack it by using half of the scalar. So each ristretto scalar encodes 128 bits
- Use some hash-to-scalar (elligator) method which truncates data

**potuz** 14:28
Ristretto scalars are 252 bits and typically are encoded from 32 bytes. Problem is that I need to make linear operations on actual data, so can't truncate anything. Anyway, for my POC I'm being very lazy and using 248bits instead of 251+ and be happy with the loss of performance.


### 2025-01-22

**.asanso** 14:32
I;d personally try to 1. avoid  binary curve 2. use a curve with prime order

**.asanso** 14:33
what's the max value in bits for 'p' you are looking for <@755590043632140352>  ?

**potuz** 14:43
There's no 1 and 2, I need both properties 😄 I need any such combination that is better than Ristretto. Qualitatively we have: 
- the faster the curve the better CPU performance is
- the smaller the p the better bandwidth is. 

I prefer the second as long as it doesn't really take a big toll on the first one

**.asanso** 14:47
sorry for the misunderstanding 1. and 2. were "my 2 suggestions"

**.asanso** 14:48
about p i would not go under 64 bits (max of the stretch i would concede)

**.asanso** 14:49
we could create such a curve with Complex Multiplication in order to enable the GLV endomorphism fairly easily

**.asanso** 14:49
but it is well known that for MSM GLV advantage decreases with the amount of entries...

**.asanso** 14:50
(this would also apply to GLS curve for the record...)

**asn_d6** 15:30
I guess <@755590043632140352> was looking for something already **implemented**. I suspect that a brand new curve is less interesting here.

**.asanso** 16:00
i do not think there is any curve in production over F_p^r with small p and big r (at the net of r =2)

**potuz** 16:06
I don't mind implementing myself the assembly if it satisfies the two properties above. <@750602516613431366>  why not under 64 bit? I myself have no conditions on it. For my application 8 bits are more than enough

**.asanso** 16:09
because well security https://hal.science/hal-01981526/document 🙂

**.asanso** 16:10
this is how a curve built over 26 bit field extension got broken


many years ago


so i think something along 64 bits is the minimum I'd be able to risk (personally)

**potuz** 17:35
Just to be very clear, is the claim that commitments over F_q with q = p^r and p small, but r >> 0 can be forged probably?

**potuz** 17:35
or is it the claim only for r=1?

**potuz** 17:36
I need the commitments to be secure, but the coefficients can be on a very small subfield of F_q

**potuz** 17:38
Oh that article seems to claim this in great generality.... hmm if the statement above is true (about 64 bits) then perhaps Ristretto is already good enough, I'd get maximum a reduction by 4)

**.asanso** 19:07
that article brakes ECDLP for curve with characteristic q = p^r with p being 27 bits

**.asanso** 19:08
so more general than pedersen commitment


### 2025-01-23

**.asanso** 08:25
<@755590043632140352> the other option is to use binary curve over F_2^k , these curves are NOT broken yet but considered potentially the weakest family (with no evidence so far....)

**potuz** 10:35
That was Kev suggestion above but I couldn't find a Golang implementation of any. Given that the benches I found are much worse than Ristretto I suppose that Ristretto is the way to go for now

**.asanso** 10:55
there are binary curves standardized by nist , i am sure you'll find some implementation

**potuz** 11:31
Can you point me to one that you guess could be performant as Ristretto? I can try running benches on the MSM

**potuz** 11:31
It should be relatively simple for me to switch from one curve to another

**.asanso** 12:10
these curves (binary) are usually really fast BUT I thought that for you is really impprtant to have a small p (and binary curve have the smalles p =2)

**.asanso** 12:10
while the binary curves and koblitz binary curve are nist standard (EG K-283) they never gain any popularity because people are "scared"

**.asanso** 12:10
so far noone found an attack on those though

**.asanso** 12:13
found this https://github.com/deatil/go-cryptobin/blob/81cc2c63eda1f694396d945764762926d4cf2f19/elliptic/nist/nist_curves.go#L78

**.asanso** 12:13
but i would not use in production 😄

**kevaundray** 12:20
If we can get a massive reduction in bandwidth with Ristretto, I would go with that for now, since you can always change it to something more efficient in the future

**.asanso** 12:36
i agree ristretto is a good choice (i personally like more prime order curves though) BUT AFAIU of this protocol it it's optimal to have smaller 'p'

**.asanso** 12:36
ristretto p (hence its coefficients) are 250-ish bits

**kevaundray** 12:41
I don't know how much is saved when going from secp256k1 to Ristretto255 -- If it's negligible, then I would also choose secp256k1 since the former is already in the protocol


### 2025-01-24

**paulmillr** 17:43
hash to curve / hash to scalar rfc may help


### 2025-01-26

**potuz** 00:15
Yes indeed characteristic 2 would be perfect for me. If they're fast that'd be great. I'll look into the ones you mentioned for implementation. Even if they're not secure it would be nice to know the attack surface here. The attack vector for Ethereum would be to produce two different blocks with the same commitments and signature but different root, so it is two fold. In the one hand it will be a way for a proposer to avoid a slashing but in a perfectly identifiable way. So doesn't seem to be so bad. The other attack is the bad one: it is a way for a malicious operator to DOS the system with garbage blocks that pass signature verification or even worse to send his own blocks. But this has to be done very fast and only after having seen the original block. After all for what I want this is only for gossip so any collision needs to be found in a manner of milliseconds. Perhaps these curves are more than secure under these restrictions?

**potuz** 00:20
Just to be precise on the problem. If we split the block/blob in N chunks. Then we need to send N scalars, N points and a signature with each chunk. This is the extra data that's added to the current gossip mechanism. So these are in total N^2 scalars and points and N signatures that need to fly. The signatures are contstants and unavoidable. The points I hardly think we can make less than 32 bytes. But the scalars is where we can gain by having 1 byte instead of 32, it saves 3KB per block which is not negligible and it also makes decoding faster

**potuz** 00:21
Difference in CPU performance among these is huge

**kevaundray** 00:36
Oh interesting, I think that if the group elements being used in the pedersen commitment do not change and the size of the pedersen commitment is not too large, then you could trade off memory to potentially get a faster pedersen commitment. 

This would apply for Ristretto and secp256k1


### 2025-02-10

**frozenfire.eth** 20:41
If `a` and `b` are padded outputs of cryptographic hash functions, and `N = pq` (RSA modulus), is there any plausible malleability/forgery attack on signatures `s^3 ≡ ab (mod N)`?


### 2025-02-15

**paulmillr** 16:59
Hey folks can we maybe stop using fully deterministic signatures? Maybe we can make EIP.

There was another CVE which leaks private keys in a popular JS lib which eth deps used. Hedged signatures solve this.

https://paulmillr.com/posts/deterministic-signatures/


### 2025-02-16

**paulmillr** 19:00
https://ethresear.ch/t/hedged-signatures-ftw/21757


### 2025-02-18

**mratsim** 22:46
Alternatively, something like Curve4Q might be fast for you? 

Go implementation: https://github.com/cloudflare/circl

writeup: https://bifurcation.github.io/fourq/

It's based on 2^127-1 extension field which should be decently fast.


Or alternative 2, use a Curve on an extension like https://github.com/pornin/ecgfp5
which uses Goldilocks (2^64 - 2^32 + 1) base field with extension of degree 5.

**mratsim** 22:47
bonus: it's cheap to prove in Plonky2 / Goldilocks based proof systems

**mratsim** 22:49
For what is worth, Ukrainian digital identity is using binary curves: https://github.com/ikripaka/dstu4145-rust/pull/1

**potuz** 23:03
Thanks yeah alternative 2 will lead to better bandwidth,  do you know how these two curves compare ? (Speed of MSM)

**mratsim** 23:04
you still use extension fields so you send 5x 64 bits for EcGfp5

**mratsim** 23:05
basically small base field --> extension fields needed to grow the number of bits

**mratsim** 23:05
now there might be way to store points in a compressed form but I don't know enough of this curve for it.

**mratsim** 23:08
Curve4Q has a 4 dimensional endomorphism, I expect the speedup is similar to BLS G2 with/without endomorphism.

Goldilocks can be implemented without carries on a 64-bit CPU meaning it's extension field benefits maximally from instruction-level parallelism (4 independent additions in 1 CPU cycle on Intel CPUs, 6 on Apple Silicon).

All to say, i have absolutely no idea.

**potuz** 23:10
Thanks. At this stage it seems the larger risk is patents and the fact that Vitalik didn't like it, but will benchmark with some curves when shadow is available

**mratsim** 23:11
4 dimensional endomorphisms make a nice speedup on BLS G2, like 1.8x or so
[attachment: image.png]

**potuz** 23:11
If it's substantially faster than reed Solomon it may be worth it

**mratsim** 23:11
patents on?


### 2025-02-19

**potuz** 01:24
https://ethresear.ch/t/faster-block-blob-propagation-in-ethereum/21370


### 2025-02-20

**paulmillr** 16:39
Hmm why don’t eth specs account for ecdsa recovery values 2, 3? yParity, v are always assumed to be 0, 1.

**_shemnon** 17:03
To prevent transaction malleability attacks. See https://github.com/kadenzipfel/smart-contract-vulnerabilities/blob/master/vulnerabilities/signature-malleability.md

**paulmillr** 17:38
You’re talking about s>n/2
i’m talking about q.x>n (r is made from q.x)

**_shemnon** 17:51
So points at positive/negative infinity?  Doesn't the ECDSA algorithm implicitly or explicitly ban them due to representaion issues?

**_shemnon** 17:53
Even then, isn't the rate of occurrence exceedingly rare?  (but not as rare as a hash collision)

**paulmillr** 17:55
These are not infinity

**paulmillr** 17:56
there is N curve order and P curve field
x is always < P but CAN be > N:
N < x < P

The case is rare but can happen

**sky.cactus** 18:34
I believe it is to save a bit.

**chfast** 20:02
I have little understanding of this but last time I checked it's infeasible to find such an example.

**sky.cactus** 20:41
1 in 2^128 chance.

**sky.cactus** 20:42
In Ethereum, x is not allowed to be greater than the order, but ECDSA allows it.  This makes recovery parameter 1 bit instead of 2 bits.


### 2025-02-21

**merkleplant** 10:56
posted similar comment about `ecrecover` recently, see [here](https://ethresear.ch/t/you-can-kinda-abuse-ecrecover-to-do-ecmul-in-secp256k1-today/2384/19). 
Slightly more dangerous in this case imo bc input is public key.


### 2025-02-22

**paulmillr** 15:45
Save one bit here, waste 192 bits everywhere else bc everything including pointers is uint256 🤨

**sky.cactus** 22:37
Saving bits on the wire is far more important than saving bits during execution.  Signatures are uncompresable with encoding schemes like RLP, gzip, etc. So it is even more critical to manually compress where possible than in other places where you can compress at a higher level.


### 2025-02-23

**paulmillr** 04:52
Eth can save 50-100+++ bytes in complex txs if some sol design choices were adopted. Just a matter of priorities.

**sky.cactus** 04:53
The people who design and build Solidity (and the ABI it uses) are different from the people authoring the core protocol.

**paulmillr** 04:55
Not talking about solidity — this is tx design
Check out https://solana.com/docs/core/transactions

**paulmillr** 04:57
Lots of cool engineering choices

**sky.cactus** 04:58
If you think there is a good opportunity to reduce bytes used by the protocol it is probably worth discussing as a proposal.  A question that will certainly come up is how much it will affect Ethereum across the board, so something that only impacts 0.1% of transactions that land on the network is less likely to get support than something that helps 99% of transactions.


### 2025-02-24

**rjected** 15:15
"saving a bit" is a completely incorrect justification for this discussion, when it has to be encoded as a byte anyways

**rjected** 15:16
in networking

**rjected** 15:18
Representing yParity as 0/1 in newer (1559) signature representation makes sense as 2/3 is contrived (2^128 ish chance) / generated as a test sig

**rjected** 15:24
For eip155 tx signatures, I'm not sure if it causes any problems there

**sky.cactus** 16:36
Hmm, good point about the wire protocol not actually supporting 1-bit.  🤔


### 2025-02-25

**chfast** 11:12
libsecp256k1 uses the addchain of `x^((P+1)/4)` to compute a square root. Do you know if they may exist better methods?

**kevaundray** 13:58
what is the length of the chain? and is the problem with efficiency or you don't want an addition chain?

**chfast** 14:00
253 squares 13 multiplies

**chfast** 14:01
Some said that the addchain is great for inversion, but turned out it is 5x slower than GCD. I'm wondering if we can get similar effect with sqrt.

**kevaundray** 15:37
Ah this is surprising, unless maybe the add-chain was not great

**kevaundray** 15:39
For secp256k1, we have p = 3 mod 4 so the introduction in this paper: https://eprint.iacr.org/2020/1407.pdf

should be the state of the art, re Tonelli-Shanks bieng good on average

**kevaundray** 15:40
Also links to a Bernstein paper on using precomputations to speed up TS -- I've never benchmarked TS vs the addition chain for secp256k1, so you might need to experiment to see if it faster on average

**chfast** 16:32
To be precise, the numbers are from the addchain used in evmone and generated by a tool. However, libsecp256k1 has very similar or identical chain. The code in libsecp256k1 is very old (12 years), but maybe they strictly prefer constant-time code... https://github.com/bitcoin-core/secp256k1/commit/f8ccd9befdb22824ef9a845a90e3db57c1307c11

**0xsqualo** 16:32
<@425274498732916736> I was reviewing silkpre as part of a potential integration and believe I have found a potential bug - what's the usual reporting practice? Saw you were the most active in the repo

**chfast** 16:35
Is this a security issue? If yes, follow https://ethereum.org/en/bug-bounty. Erigon and evmone (probably) are included so they will forward it to me or others. Otherwise, you can report a bug at https://github.com/erigontech/silkworm.

**chfast** 16:41
We can also talk about the "potential integration" because we are going to ditch silkpre soon.

**0xsqualo** 16:45
Got it thanks! yes was more speculative / inital review than anything - will go through those channels and reach out separately if there's anything else

**0xsqualo** 16:45
Is there already a roadmap for whats next?

**chfast** 16:50
Not strictly a roadmap, but at some point evmone should have implementation of all precompiles. Currently only expmod is missing but can fallback to silkpre (GMP) or potentially to OpenSSL. We are working on builtin implementation too. In other words, if you need a library with all precompiles, evmone may be better option long term. silkpre is unmaintained. It has been merged back to silkworm. evmone uses it mostly as a fallback.

**chfast** 17:04
Hm... I'm reading this as: because p = 3 mod 4 the exponentiation to (p-3)/4 is the best we can get.

**paulmillr** 20:23
Correct

**paulmillr** 20:24
Tonneli is really slow

**paulmillr** 20:24
3 mod 4 fastest, 5 mod 8 fast


### 2025-02-28

**jwasinger** 16:08
I have a question about blob tx sidecars.  I want to verify if my understanding is correct:

If a blob tx header is validly-formed (number of commitment hashes in `blob_versioned_hashes` is in the range of the blob count that the chain is willing to accept at the time), we cannot definitively say that the given tx header cannot correspond to a correct blob transaction regardless of what we receive in the sidecar, as the sidecar contents are not signed over (only the hashes of the commitments).


### 2025-03-10

**cperezz.eth** 13:42
<@427903869226582018> addition chains are rarely faster. They're focused more on giving a ct_time impl rather than optimizing to oblivion.

That said, there are exceptions. I think Whaby built a go lib to derive addition chains for curves. Maybe worth checking that.

**dank_sharder** 16:58
?Are there any EIPs / data for doing Homomorphic operations onchain


### 2025-03-11

**cperezz.eth** 09:30
Not to my knowledge. Decryption anyways would become an issue if we don't do 2Party stuff and try to do more than it.

Also, this looks unfeasible to be executed within block time. Specially if FHE is needed. The cost of almost anything in terms of gas would make it unappealing to be used.


### 2025-03-12

**mratsim** 21:02
When you do Tonelli-Shanks, there is a large part that has to be computed and can be accelerated via addition chains and a part that depends on input and prime modulus. If prime modulus is congruent to 3 mod 4, there is actually no input dependent part and you can do full addition chain. if prime modulus is congruent to 5 mod 8, there is only 1 computation that may be skipped if not constant-time. 2 if p congruent to 1 mod 16, etc

**mratsim** 21:05
I have a full example here on BLS12-377: https://github.com/mratsim/constantine/blob/master/sage/square_root_bls12_377.sage#L133-L145

**mratsim** 21:07
Addition chains are really about minimizing the number of additions/squarings, see: https://www.briansmith.org/ecc-inversion-addition-chains-01


### 2025-03-13

**cperezz.eth** 05:42
Hmmm. I understood there are more performant/parallelizable algorithms to use. Addition chains weren't always faster per se.

I should revisit this then. 
Thanks Mamy!

**chfast** 09:56
Are the Jacobian coordinates better than "projective"?

**cperezz.eth** 09:56
Better as in speed?

**chfast** 09:59
Yes

**cperezz.eth** 10:22
What curve are we talking about? Generic one? Does it have birrational equivalences to any other curve? 

Or just generically? I say because not all curves can use all coordinate systems. Depends on the type of curve they are. 
ie. For curve25519, Extended Twisted edwards coordinates yield the fastest formulas. The problem is that only Twisted Edwards curves have access to use those.

**chfast** 10:28
For now what we have in precompiles: BN254, BLS, secp256k1, secp256r1. We have basic implementation with projective coordinates (X,Y,Z) but looks everyone else uses Jacobian. We will likely switch to Jacobian and compare performance, but I'm not 100% our formulas for projective are optimal so I'm not sure the comparison will be fair.

**jwasinger** 10:53
are you using the complete formulas?  those are not optimal

**chfast** 10:57
I'm using this one, except there is a variant of it reduced by a=0 (although I cannot find it in this db): https://www.hyperelliptic.org/EFD/g1p/auto-shortw-projective.html#addition-add-2015-rcb

**cperezz.eth** 10:57
Jacobian will be the fastest for all except secp256r1 maybe.

Modified Jacobian for `r1`: This is a variant of Jacobian coordinates that introduces a fourth coordinate (often noted $Z^2$ or $Z^4$ precomputed) to save a couple of multiplications in point doubling. It’s particularly useful when the curve equation has a special form like $a=-3$. For example, on curves with $a=-3$, one can store $Z^2$ to avoid computing it during doubling. In secp256k1 and BLS12-381, $a=0$, so this particular optimization isn’t needed (the doubling formula is already simpler). Thus, modified Jacobian coordinates are more relevant to curves like secp256r1 (where $a=-3$) rather than secp256k1. The memory overhead is one extra field element per point (for the additional coordinate), and the complexity is slightly higher due to maintaining that extra parameter, but it can reduce the instruction count for each doubling.

Mixed Coordinates for all except `r1`: As highlited for example in https://eprint.iacr.org/2016/103.pd Table 3. 
Most real-world implementations use a mix of representations to get the best performance. A common approach (mentioned earlier) is Jacobian + affine mixed addition: one point (from a precomputed table) is kept in affine, while the accumulator is in Jacobian. Addition then uses the mixed formula (saving multiplications)​.

Secp256k1, Bn256 and BLS12-381 see their best performance with projective coordinate systems (Jacobian), supplemented by algorithmic techniques like windowing, wNAF, and endomorphisms. Affine coordinates, while simple, are far too slow for large-scale use due to inversions. 
Montgomery and TwEdw are out of scope as one can emulate them bit would always perform worse than Jacobian(for the curves you shared ofc).

**cperezz.eth** 10:59
Also, it's ofc useful to consider complete formulas. Although to my knowledge, don't always bring the best performance. But constant-time and also simplicity.

**jwasinger** 10:59
yeah, I think these are the same as the ones I originally used for the implementation of BLS add/mul with EVMMAX, where they were chosen because of the relative high cost of EVM control flow, stack, arithmetic compared to the EVMMAX arithmetic ops.

**chfast** 11:00
True 🙂

**kevaundray** 17:51
It depends on the use case I think -- for precompiles I would look into using affine coordinates though


### 2025-03-14

**0xsqualo** 09:52
Just following up on this; the response was that it's out of scope for them (EVMOne is not included FYI). As a reminder, this is an issue specifically with Silkpre, do you want me to just open a public issue on the Silkpre repo? (or silkworm you said previously?) Might make sense to point out the potential issue in a DM so it's not publicly disclosed until fixed (or you agree I can open the public issue anyway)

**chfast** 10:03
Just following up on this; the response


### 2025-03-16

**cperezz.eth** 06:41
What's the point? Only CALLDATA size optimization I assume? Or simply that since we don't do MSM within EVM you actually won't feel the difference in perf?

**kevaundray** 11:36
My thinking is the following:

For precompiles and the evm in general, it’s important that the functions are deterministic wrt the state. So given a block and some state, I should always get the same output. 

For elliptic curve precompiles, this means that they cannot/shouldn’t return projective/jacobian points because those have multiple representations. Or more precisely they should always return a canonical representation as the output.
Currently this is the affine representation/when z=1

This means that all point addition precompiles for bn254 for example will always have an inversion, which defeats one of the main purposes of jacobian/projective coordinates, if that is not amortized over multiple point additions.

I would then try to do the addition in affine coordinates and do the inversion to compute the gradient/slope

For scalar mul with an unknown base, I think there are enough point additions to justify mixed addition with Jacobian points that amortise the cost of the inversion at the end

**cperezz.eth** 12:53
That's fair. Indeed what I thought that we won't amortize the cost.
I agree then yup! Affine definitely is the less overcomplicated solution.

As for uniqueness/reproducibility, I don't think that matters as you should always reduce prior to return the result. That would solve it. But that means we eat up the inversion we were saving.


### 2025-03-18

**paulmillr** 15:28
Imo one should always consider them

Either go all in and use complete formulas for security

Or just use whatever algo is available + unsafe ec multiplication + precomputes for speed


### 2025-03-19

**cperezz.eth** 09:41
I mean certainly we don't care about speed. As no one is going to do MSM within EVM (at least of a decent sizel).

So I think this goes back to <@427491045308235776> 's concern of just making the easiest thing. I don't remember if you can use complete formulas in affine. If you can, surely a potential path to go towards.

If not, Kev's concerns are still valid.

**chfast** 12:10
Do you mean we are shipping useless precompile? How dare you...

**cperezz.eth** 15:16
Nooo hahahah!!

At the end, anything that is audited will do.
I just thought that indeed, here the best tradeoff is simplicity and security vs. speed.

As gast costs are prohivitively expensive to try to perform MSM. And within large MSMs is where you'll get the benefits of the optimizations you were interested on!!

I appreciate a lot your work!!! 🙏🏾  hahahaha


### 2025-03-24

**mratsim** 14:09
if you have a curve I can help you bench.

In summary:
- if vartime, Jacobian are always faster than projective.
- if constant-time and the equations is of the form y² = x³ + b, then projective is likely faster than Jacobian (this is the case for all secp256k1, BN254 and BLS12-381)


### 2025-04-04

**frozenfire.eth** 18:07
What would be the cheapest way to implement big integer modular exponentiation on chains which don't natively support modexp? We did a test implementation of montgomery multiplication, and found that the gas cost quickly blows up to millions on EVM-like L2s which don't have modexp - versus the ~5-10k gas of 1024-bit modexp with the EVM precompile.

I'm directionally thinking of finding some approach where a pre-computed witness of the modexp can be verified, but I haven't found any simple algorithm for that.

**mratsim** 19:55
I'm afraid there is no cheap way.

If the chain supports elliptic curve precompiles, and modexp is used for cryptography (say RSA), maybe switch RSA to ECC based protocols.

Now if you really really need to implement modexp, here is a guide: https://github.com/status-im/nim-stint/issues/126

This allows achieving the speed of GMP modexp without assembly.

My implementation is there: https://github.com/mratsim/constantine/blob/master/constantine/math_arbitrary_precision/arithmetic/bigints_views.nim#L114-L222

**frozenfire.eth** 20:00
Yeah, our fallback is implementing blinded Schnorr signatures, which I've made good headway on.

However, for our approach, that requires implementing them over the various curves that different chains support, and since we're proving the message + blinding construction in a SNARK, that becomes super complicated. 

Even Ethereum doesn't support babyJub natively.

We originally picked RSA blind signatures because they're cheap in SNARKs, and RSA verification is cheap on Ethereum L1.

**frozenfire.eth** 20:00
Will look at your implementation, though. Thank you.

**mratsim** 20:02
if it's 256-bit EVM and you work with say 2048-bit numbers, you might save 15~20% in gas cost by using Karatsuba multiplication all the way down to 256-bit

**mratsim** 20:03
Since you use it for RSA you don't have to worry about even moduli, those are a pain and need the chinese remainder theorem to be computed efficiently.

**frozenfire.eth** 20:05
Since our use-case isn't super sensitive, we're targeting RSA-1024 with an exponent of 3. There are probably a few optimizations to be had under those assumptions.

**mratsim** 20:07
Also look into what the folks did for "EVM384" which was trying to do 384-bit arithmetic on the EVM. They had a lot of stuff inspired by Weierstrudel using yul or huff to significantly reduce gas cost.

Iirc status reports were made by Casey Detrio.

**mratsim** 20:08
To get you started:

- https://notes.ethereum.org/@axic/evm384
- https://notes.ethereum.org/@poemm/evm384-update5

**_shemnon** 22:45
EVM384 became EVMMAX, EVM384 is not being persued anymore.  Currently the EVMMAX implementations use off-memory registers (IIRC 1 gas to load and unload) and the evmone implementation stores them in the register in montgomory form. I think the spec limits the numbers (maybe just the modulus) to 4096 bits as that is the reasonable upper limit of RSA at the moment.


### 2025-04-05

**chfast** 07:37
Here is the prototype EVMMAX-like implementation of the modexp precompile up to 8k bits. There are two challenges for the generic modexp implementation (as defined in the precompile):
1.  EVMMAX can handle arbitrary moduli from a user, but you need to specify its size up front. So to handle arbitrary size, the program switches to different code paths for different sizes.
2. EVMMAX only supports odd and power-of-two moduli. To handle even moduli the program splits it into two: odd and power-of-two ones, computes intermediate values for both and then combines them into the single result.

If you usecase is more constrained (e.g. odd moduli up to 1024 bits) the usage of the EVMMAX would be straight-forward. 

https://github.com/ethereum/evmone/pull/1135


### 2025-04-19

**paulmillr** 21:00
We've released new js library for zk cryptography. Good idea to try it for groth proofs!

https://github.com/paulmillr/micro-zk-proofs


### 2025-05-24

**ben_a_adams** 17:06
https://x.com/qdayclock/status/1925986454984950165
[attachment: image.png]


### 2025-06-05

**yperbasis** 07:46
What's the difference between https://github.com/crate-crypto/go-eth-kzg and https://github.com/crate-crypto/go-kzg-4844 ?

**kevaundray** 09:00
Hey, go-kzg-4844 contains the audited code for just 4844.

go-eth-kzg extends and refactors it to include peerdas code

**kevaundray** 09:02
So go-eth-kzg is an unaudited superset

**yperbasis** 11:43
Do you intend to audit go-eth-kzg and replace go-kzg-4844 going forward? cc <@976542403269910539>

**kevaundray** 14:05
yep


### 2025-06-24

**suburbandad_** 20:45
r1 / eip-7951 question - I am trying to assert that we do not need explicit R' checks in besu for either openssl or boringssl.  Specifically that R' is not infinity and r' ≡ r mod n  

it is circuitious to track down, but I believe that openssl's verification function is https://github.com/openssl/openssl/blob/master/crypto/ec/ecdsa_ossl.c#L444

I believe this is implicitly checking that R'  is not at infinity https://github.com/openssl/openssl/blob/master/crypto/ec/ecdsa_ossl.c#L536-L539

and this is verifying r' ≡ r mod n    (not just r' = r)
https://github.com/openssl/openssl/blob/master/crypto/ec/ecdsa_ossl.c#L541-L544

can I get a cryptographer to double check this for me?  Otherwise if we have to do these checks explicity, we will either have to write our own verify function or take the time to re-recover R'.

Same question for boringssl, but I haven't delved into its verify code yet.

**suburbandad_** 22:07
as far as I can tell boringssl does the R' infinity check implicitly, and comparison correctly.  Would be great to have feedback on that assertion for both boringssl and openssl.  🙏


### 2025-07-04

**0xsqualo** 15:40
<@425274498732916736> found some potential issues relating to the crypto side of things in EVMOne, are you the best person to report to?


### 2025-08-04

**nicksaferesearch** 09:57
Hey, sorry if this is not the correct channel for this question, but I had a question about EVM's `secp256k1::ecrecover` implementation.

It looks like Ethereum signature recovery only accepts recovery IDs (`v - 27`) of 0 or 1 (so, the yPairity bit of the recovery ID) but does no accept 2 or 3 in order to indicate that the `Rx` coordinate is greater than the curve order `N` (i.e. the signature's `r` value is `r = Rx - N`).

AFAIU the chance of this happening is extremely small (~0.000000000000000000000000000000000000373% assuming uniform distribution of `Rx`). _"It is almost impossible and the added complexity of handling this case isn't worth it"_ is a valid reason to not allow `v` values of `29` and `30` of course, but was curious if the explicit rational for disallowing is documented anywhere? (I had originally thought it was something that was just inherited from Bitcoin from a long time ago, but it _looks_ like Bitcoin does support this, at least this wiki page seems to suggest it: https://en.bitcoin.it/wiki/Message_signing#Detailed_specification_of_the_message_signature).

**daniellehrner** 11:24
It's defined in the yellow paper: https://ethereum.github.io/yellowpaper/paper.pdf

Appendix E: Precompiled contracts (page 22), formula 212 specifically seems what yoou are looking for

**nicksaferesearch** 12:17
Sorry if it wasn't clear - I am aware that the EVM is specified to only allow values `27` and `28` for `v` (i.e. only encode yParity). In fact, appendix F which describes the `ECDSARECOVER` function goes into some more detail as well:

> The recovery identifier is a 1 byte value specifying the parity and finiteness of the coordinates of the curve point for which `r` is the x-value; this value is in the range of [0, 3], however we declare the upper two possibilities, representing infinite values, invalid

My question was more _why_ was it chosen to be specified like this (as in, why did the specification for the precompile and `ECDSARECOVER` not say "v can be any of `27`, `28`, `29` or `30`" and "this value is in the range [0, 3]" respectively), and whether or not the rationale behind that decision is documented anywhere.

I'm also not trying to change the behaviour or anything - I'm just curious 😛.


### 2025-08-05

**paulmillr** 09:48
Page 26 of yellow paper bans recovery 2 and 3

**paulmillr** 09:49
“Why?”

For simplicity. It’s unlikely to happen.

**sky.cactus** 09:52
I think compression as well?  1 bit vs 2 bits.  And as <@943912959057461258> indicated, 2/3 are *nearly* impossible to actually be reached, so it is just wasted space purely for the sake of completeness.

**paulmillr** 09:52
Yep, 1 less bit is cool


### 2025-08-07

**nicksaferesearch** 09:08
Thanks for the confirmation, this is what I imagined (from my original post "_It is almost impossible and the added complexity of handling this case isn't worth it_").


### 2025-09-11

**chfast** 12:34
I noticed that having two EC points we can check they are equal by only checking their y coordinate. Is this used in practice? Does it work for all curves? Does it work for the extension fields?


### 2025-09-12

**potuz** 18:52
This can't possibly be true on any curve, the natural map to P^1 is 2:1, so I assume that to make the statement above true is that you are only allowing one of the two possible fibers to be one of your EC points.


### 2025-09-15

**potuz** 17:41
<@425274498732916736> can you point me to where the benches for BLS MSM benchmarks were carried? I'm interested in comparisons of these curves vos secp256k1 for example. Perhaps <@427491045308235776> knows?

**chfast** 17:45
I believe my data was from my internal tooling in evmone (and we use BLST). I don't think there are universal benchmarks for these, but now it may be easier to add these to EEST.

**chfast** 17:46
Well, actually the basic cases are already in EEST: https://github.com/ethereum/execution-spec-tests/blob/main/tests/benchmark/test_worst_compute.py#L1614-L1656

**potuz** 17:54
I trust better your data, or even any data from people I can contact directly to see how they were performed. Can you point me to yours? do you have for both BLST and secp? what I was asked is to see that indeed BLS is actually much slower than secp


### 2026-01-08

**yperbasis** 12:39
<@427491045308235776> please review https://github.com/crate-crypto/go-eth-kzg/pull/123 by <@687974325072035882>

**kevaundray** 13:07
Have been DMing Giulio, will review when back!


### 2026-03-09

**catwith1hat** 07:31
Paper out that claims a 3.43x speedup for BLS verification over BSLT via vectorization (AVX512) https://eprint.iacr.org/2026/393


### 2026-03-10

**potuz** 03:36
This is impressive, it's across the board, not only BLS, but also other curves we use. At first I was skeptical it was only about addition but it applies to pairing as well.

**ak36** 14:04
Interested in implementing this?

**catwith1hat** 16:58
And it's constant-time!

**catwith1hat** 17:08
https://github.com/SimonLangowski/VROOM seems like the authors kindly published their code

**samyxandy** 17:08
would make an nim impl as my bachelor thesis 👀

**catwith1hat** 17:14
Hmm, that seems pretty hard, because I believe that you need to teach Nim a lot about vectorization first. I don't think that there is native support.

**catwith1hat** 17:15
Last time I touched low-level vectorized code was with C++ intel intrinsics. It won't get better than that in terms of compiler support, and often times it still far from trivial to mix __m128/256/512 types with C++ semantics

**catwith1hat** 17:17
There would be a lot more value to cleanly merge the VROOM/blst fork into the main blst library.

**samyxandy** 17:17
I do have some prior experience with vectorization on llvm/mlir

**samyxandy** 17:18
But yeah blst impl would be the most beneficial to all


### 2026-03-11

**catwith1hat** 10:20
Nothing is sacred anymore. (because it was written by Claude Opus) https://github.com/catwith1hat/blst/commit/8e92b005f7d8baf1804dc12a0f162f8cbda0f62a


### 2026-04-02

**yperbasis** 08:36
<@427491045308235776> https://github.com/crate-crypto/go-eth-kzg/pull/131

**exploittheexploit** 11:45
Rust!


### 2026-04-03

**catwith1hat** 09:24
Rust needs to learn how to ship stable software and get away from "oh you need to run the nightly builds for this to work" as the default answer. Even https://github.com/rust-lang/portable-simd (required for AVX512 I presume) has `rustup update -- nightly` literally in the setup instructions. C (+inline assembler) is the only game in town for cryptography libs. Let's be honest.


### 2026-04-20

**mratsim** 21:16
Some folks want to chime in in the standardization of serialization of BLS12-381? https://github.com/cfrg/draft-irtf-cfrg-pairing-friendly-curves/issues/74#issuecomment-4282141691

**mratsim** 21:17
Nim is trivial to use with SIMD

**mratsim** 21:18
This is my matrix multiplication with float and integer SIMD, including fallbacks and AFAIK no C/assembly/C++ implementation actually implements fast integer matmul: https://github.com/mratsim/laser/blob/master/laser/primitives/matrix_multiplication/gemm_ukernel_avx512.nim#L10-L74

**mratsim** 21:19
```Nim
ukernel_generator(
    x86_AVX512,
    typ = float32,
    vectype = m512,
    nb_scalars = 16,
    simd_setZero = mm512_setzero_ps,
    simd_broadcast_value = mm512_set1_ps,
    simd_load_aligned = mm512_load_ps,
    simd_load_unaligned = mm512_loadu_ps,
    simd_store_unaligned = mm512_storeu_ps,
    simd_mul = mm512_mul_ps,
    simd_add = mm512_add_ps,
    simd_fma = mm512_fmadd_ps
  )

ukernel_generator(
    x86_AVX512,
    typ = float64,
    vectype = m512d,
    nb_scalars = 8,
    simd_setZero = mm512_setzero_pd,
    simd_broadcast_value = mm512_set1_pd,
    simd_load_aligned = mm512_load_pd,
    simd_load_unaligned = mm512_loadu_pd,
    simd_store_unaligned = mm512_storeu_pd,
    simd_mul = mm512_mul_pd,
    simd_add = mm512_add_pd,
    simd_fma = mm512_fmadd_pd
  )

template int32x16_muladd_unfused_avx512(a, b, c: m512i): m512i =
  mm512_add_epi32(mm512_mullo_epi32(a, b), c)

ukernel_generator(
    x86_AVX512,
    typ = int32,
    vectype = m512i,
    nb_scalars = 16,
    simd_setZero = mm512_setzero_si512,
    simd_broadcast_value = mm512_set1_epi32,
    simd_load_aligned = mm512_load_si512,
    simd_load_unaligned = mm512_loadu_si512,
    simd_store_unaligned = mm512_storeu_si512,
    simd_mul = mm512_mullo_epi32,
    simd_add = mm512_add_epi32,
    simd_fma = int32x16_muladd_unfused_avx512
    )

template int64x8_muladd_unfused_avx512(a, b, c: m512i): m512i =
  mm512_add_epi64(mm512_mullo_epi64(a, b), c)

ukernel_generator(
    x86_AVX512,
    typ = int64,
    vectype = m512i,
    nb_scalars = 8,
    simd_setZero = mm512_setzero_si512,
    simd_broadcast_value = mm512_set1_epi64,
    simd_load_aligned = mm512_load_si512,
    simd_load_unaligned = mm512_loadu_si512,
    simd_store_unaligned = mm512_storeu_si512,
    simd_mul = mm512_mullo_epi64,
    simd_add = mm512_add_epi64,
    simd_fma = int64x8_muladd_unfused_avx512
    )
```


### 2026-04-21

**catwith1hat** 21:36
You seem to use GCC's intrinsic under the hood via some escape-to-GCC-compiler escape hatch, no?


### 2026-04-22

**mratsim** 07:45
There is no escape hatch, Nim compiles to C or C++. It also works with MSVC or Clang.

**mratsim** 07:46
https://github.com/mratsim/laser/blob/master/laser/simd.nim#L6-L40

```Nim
when defined(i386) or defined(amd64):
  # SIMD throughput and latency:
  #   - https://software.intel.com/sites/landingpage/IntrinsicsGuide/
  #   - https://www.agner.org/optimize/instruction_tables.pdf

  # Reminder: x86 is little-endian, order is [low part, high part]
  # Documentation at https://software.intel.com/sites/landingpage/IntrinsicsGuide/

  when defined(vcc):
    {.pragma: x86_type, byCopy, header:"<intrin.h>".}
    {.pragma: x86, noDecl, header:"<intrin.h>".}
  else:
    {.pragma: x86_type, byCopy, header:"<x86intrin.h>".}
    {.pragma: x86, noDecl, header:"<x86intrin.h>".}
  type
    m128* {.importc: "__m128", x86_type.} = object
      raw: array[4, float32]
    m128d* {.importc: "__m128d", x86_type.} = object
      raw: array[2, float64]
    m128i* {.importc: "__m128i", x86_type.} = object
      raw: array[16, byte]
    m256* {.importc: "__m256", x86_type.} = object
      raw: array[8, float32]
    m256d* {.importc: "__m256d", x86_type.} = object
      raw: array[4, float64]
    m256i* {.importc: "__m256i", x86_type.} = object
      raw: array[32, byte]
    m512* {.importc: "__m512", x86_type.} = object
      raw: array[16, float32]
    m512d* {.importc: "__m512d", x86_type.} = object
      raw: array[8, float64]
    m512i* {.importc: "__m512i", x86_type.} = object
      raw: array[64, byte]
    mmask16* {.importc: "__mmask16", x86_type.} = distinct uint16
    mmask64* {.importc: "__mmask64", x86_type.} = distinct uint64
```


### 2026-04-26

**niek0105** 21:07
Hey guys. I have been benchmarking stark verification on a RP2350 Cortex-M33 vs Hazard3 RV32 and that all in 250kb heap.

I'm looking for somewhere to discuss to be honest.

**niek0105** 21:13
https://github.com/Niek-Kamer/zkmcu


### 2026-04-27

**niek0105** 15:06
I just want to hear some feedback about this worth being continuing, so from what I have measured is that I'm getting 2 ZK verifications a second on the CORTEX m33

**niek0105** 15:06
I might be looking over something please don't be afraid to be critical.

**niek0105** 17:10
$ ~ zkmcu boot: heap=384K sys=150MHz core=cortex-m33 alloc=tlsf stark-prover-threshold N=64 value=37 threshold=100

[boot] prove start

[boot] N=64 stack=4672 heap_base=0 heap_peak=65880 cycles=72[2] stark_prove start

[2] stark_prove: cycles=7188650 us=47924 ms=47 proof_bytes=5787 security_bits=21 ok=true
[2] stark_verify: cycles=4348036 us=28986 ms=28 ok=true
[2] prove_verify_total: prove_us=47924 verify_us=28986 total_us=76911 total_ms=76 heap_after=10 ok=true
[3] stark_prove start

[3] stark_prove: cycles=7192762 us=47951 ms=47 proof_bytes=5787 security_bits=21 ok=true
[3] stark_verify: cycles=4339596 us=28930 ms=28 ok=true
[3] prove_verify_total: prove_us=47951 verify_us=28930 total_us=76882 total_ms=76 heap_after=10 ok=true
[4] stark_prove start

[4] stark_prove: cycles=7201861 us=48012 ms=48 proof_bytes=5787 security_bits=21 ok=true
[4] stark_verify: cycles=4332667 us=28884 ms=28 ok=true
[4] prove_verify_total: prove_us=48012 verify_us=28884 total_us=76896 total_ms=76 heap_after=10 ok=true
[5] stark_prove start

**niek0105** 17:12
And it's consistent over 2k+ iterations

**niek0105** 17:13
All below 512KB ram

**niek0105** 17:14
I mean I feel like that is pretty insane I'm not gonna lie

**niek0105** 17:55
12.9 per second

**niek0105** 18:06
It's 21 bits but I feel like with compression I can get more out of it


### 2026-05-03

**potuz** 05:35
I got a silly question. Is there a crypto primitive that takes a post quantum secure private key and returns a pair of private/public algorithms.  The private algorithm takes as input a random string and returns a sec/public pair of keys that is not quantum secure. The public algorithm only shows the public output of the private one.

The public algorithm can be revealed some time in advance of revealing signed messages with the insecure keys. As long as this time is not too long then the messages are also PQ safe. 

I guess the question I'm asking is why do we want PQ secure signing of attestations in the hot path for lean Ethereum instead of searching for a quantum secure way of revealing insecure keys with some anticipation?


### 2026-05-04

**potuz** 18:01
<@269786774660710400> Perhaps you guys have thought of this problem and discarded it. Can you explain me if this is proven to not exist? I see that there's a lot of effort in getting signature aggregation for hash based signatures, and that the aggregator would have to produce  a ZK proof. But I would have expected that the natural way to solve for attestations would be to keep using BLS keys in the hot path of attesting/aggregating, just that these BLS keys are just temporary and they are periodically being updated by a PQ secure signature that the validators produce outside of the hot path. As long as this periodicity is longer than the time it takes for a quantum computer to break a considerable amount of the stake, we should keep forkchoice safety.

**justindrake** 20:48
Ephemeral keys are being studied as a potential temporary solution for the EL, e.g. https://ethresear.ch/t/achieving-quantum-safety-through-ephemeral-key-pairs-and-account-abstraction/24273 I also think ephemeral keys may work as a temporary solution for the p2p layer.

Having said that, for attestations, ephemeral keys may interfere with the slashing conditions where the slot number(s) of the slashable attestation(s) could be significantly smaller than the current slot number. Ephemeral keys are also on somewhat shaky foundations because quantum computers may eventually run faster than we expect.

**potuz** 20:52
hmm, yeah it's similar to ephemereal keys. I can see the point in slashings but that also doesn't sound like a fundamental problem. For example for surround votes, the commitment to both keys is on chain and you can validate both slashings belong to the same validator.  For double voting the ephemereal key could not have changed in the two attestations.

**potuz** 20:53
So only for surround votes on completeley separate chains is that this may be a problem, but it sounds like something that can be easily solved.

**potuz** 20:53
Or ignored

**justindrake** 21:18
Another issue with temporary BLS keys is re-registration. Having to reregister keys every few minutes would be expensive. (I don't see how to carry over aggregation in the context of re-registration.)

**potuz** 23:10
oh wait you think the time for getting say 10% of the stake in Ethereum would be around 10'? If that' s the case then yeah, you can forget about this idea. I was thinking that with hours/days we would be fine for years. In this case then those registrations can be settled in blobs safely


### 2026-05-25

**chfast** 14:07
The [High-Speed Software Implementation of the Optimal Ate Pairing over Barreto–Naehrig Curves](https://eprint.iacr.org/2010/354.pdf) has bugs in algorithms. They are listed in https://notes.ethereum.org/@ipsilon/pairing_linear_function_evaluation#Comparison-with-original-algorithm by <@450651770243252225>. Can someone check/confirm/review?


### 2026-05-27

**mratsim** 15:58
Constant factors are removed during final exponentiation

**mratsim** 15:59
if you want to triple check, I have put all the litterature I could find here: https://github.com/mratsim/constantine/tree/master/constantine/math/pairings

**mratsim** 16:00
I used Grewal et al formula though:

https://github.com/mratsim/constantine/blob/master/constantine/math/pairings/lines_eval.nim#L231-L330


### 2026-06-05

**catwith1hat** 16:23
https://www.ecdsa.fail/ you can see the PQ timeline compressing in realtime. last submitted result ~1h ago.


### 2026-06-30

**vinsmoke_42234** 00:02
[attachment: IMG_5459.jpg]
[attachment: IMG-20260617-WA8605.jpg]
[attachment: 1782229037880.jpg]
[attachment: photo_2026-06-06_22-25-47.jpg]


### 2026-07-01

**0xramprasad** 10:58
Hey guys
I'm Ramprasad
New to the server
I wana study cryptography
Can you guys share some resources i can go through.

Thank you


### 2026-07-17

**kokomi_batako** 11:36
I'm diving deep into L1 SNARKify recently—do you have any recommended reading, articles, or ongoing ethresear.ch threads on this?

