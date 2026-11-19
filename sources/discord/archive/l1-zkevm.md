# #l1-zkevm

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-05-22

**timbeiko** 16:53
gm <@427491045308235776> 👋

**ralexstokes** 16:53
gzkevm


### 2025-05-23

**holgerd77** 10:38
🏎️  👀


### 2025-06-02

**kevaundray** 20:59
Testing

**bridge-bot** 20:59
<kevaundray> testing

**bridge-bot** 21:03
<corcoranwill> 👋

**bridge-bot** 21:10
<kevaundray> Hello, 

Posting a summary of some of the sub-projects we have been working on and their statuses here: https://hackmd.io/@kevaundray/BymXlcsfgx for those that have not been following github

**bridge-bot** 21:11
<kevaundray> On standardization, one thing we are currently thinking about are the precompiles and how we can start to at least, have a standardized set that we agree is useful.

Current proposal is for us to have one github org, that initially contains all of the precompiles/libraries being used. 

This org would be maintained by the zkEVM team at the EF and when benchmarking, we would use this repository as the source of truth.

Over time, I'd expect that we want to decrease the number of different libraries that perform the same functionality, for example risc0 uses tiny-keccak while sp1 uses sha3-keccak. 

And also experiment with ways to decrease the number of syscalls, for example, what is the impact on prover performance if we had a bigint syscall instead of a syscall for each elliptic curve.

@jbruestle @pumatheuma @yisun @moodlezoup and of course others, it would be great to get your opinions on this proposal

**bridge-bot** 21:15
<kevaundray> A different and better proposal which was proposed by @jbruestle was to upstream some of these changes into the respective repositories, however RustCrypto maintainers noted that they would only accept pure rust code and would like to only support Tier 1 targets. 

Since this is the library that is patched the most, we went with the proposal above instead

**bridge-bot** 21:40
<jbruestle> Definitely excited on anything that makes cross zkVM interoperability easier for users.  As <@427491045308235776> mentioned, longer term I'd very much like to see more efforts on deeper standardization, as well as pushing precompile patches upstream.  That said given the disinterest by some upstream libs in providing  support for non Tier 1 platforms (which rules out even rv64gc, much less zkVM platforms), I think looking at doing something simpler near term is the right approach.  A way to allow users to use the same patches across zkVMs and have the patches then use feature flags or platform information to appropriately call the right acceleration on the zkVM side seems like a good intermediate step.  In general though, open to consideration of multiple approaches.

**bridge-bot** 21:41
<jbruestle> Regardless, I think as the use of RISC-V zkVMs seems to be expanding, some coordination to make things easier on users at a technical level is good for everyone.

**bridge-bot** 22:25
<gakonst> Super bullish zkboost


### 2025-06-03

**bridge-bot** 02:19
<moodlezoup> re: **@jbruestle**
> Definitely excited on anything that makes cross zkVM interoperability easier for users.  As <@427491045308235776> mentioned, longer term I'd very much like to see more efforts on deeper standardization, as well as pushing precompile patches upstream.  That said given the disinterest by some upstream libs in providing  support for non Tier 1 platforms (which rules out even rv64gc, much less zkVM platforms), I think looking at doing something simpler near term is the right approach.  A way to allow users to use the same patches across zkVMs and have the patches then use feature flags or platform information to appropriately call the right acceleration on the zkVM side seems like a good intermediate step.  In general though, open to consideration of multiple approaches.
I'd be fine with a universal patch per library, and a feature flag per zkVM (unless someone comes up with a more elegant solution)

**bridge-bot** 12:36
<justindrake> Has anyone tried to use non-deterministic hinting to speed up Ethereum precompiles such as pairings and modexp? For pairings this paper (https://eprint.iacr.org/2024/640) is relevant. Elliptic curve scalar multiplications have also been non-deterministically optimised here (https://eprint.iacr.org/2025/933).

**bridge-bot** 12:37
<ElMarroqui> re: **@justindrake**
> Has anyone tried to use non-deterministic hinting to speed up Ethereum precompiles such as pairings and modexp? For pairings this paper is relevant. Elliptic curve scalar multiplications have also been non-deterministically optimised here.
Yes Linea uses both these papers

**bridge-bot** 12:38
<enitrat> re: **@justindrake**
> Has anyone tried to use non-deterministic hinting to speed up Ethereum precompiles such as pairings and modexp? For pairings this paper is relevant. Elliptic curve scalar multiplications have also been non-deterministically optimised here.
Yes, extensively through Garaga https://github.com/keep-starknet-strange/garaga for Keth

**bridge-bot** 12:38
<ivokub> And to add on top of that, in Linea we use something called PLONK-in-Wizard. These optimised implementation are implemented as gnark circuits which we compile into PLONK and then verify in Linea zkEVM the correctness of PLONK traces

**bridge-bot** 12:39
<NicolasCsgy> re: **@justindrake**
> Has anyone tried to use non-deterministic hinting to speed up Ethereum precompiles such as pairings and modexp? For pairings this paper is relevant. Elliptic curve scalar multiplications have also been non-deterministically optimised here.
If teams are interested in using this and are looking for help feel free to reach out to @simonmasson, @RenoRen79  or myself

**bridge-bot** 12:45
<justindrake> re: **@ivokub**
> And to add on top of that, in Linea we use something called PLONK-in-Wizard. These optimised implementation are implemented as gnark circuits which we compile into PLONK and then verify in Linea zkEVM the correctness of PLONK traces
Do you have a link (for my slides)? :)

**bridge-bot** 12:48
<ElMarroqui> re: **@justindrake**
> Has anyone tried to use non-deterministic hinting to speed up Ethereum precompiles such as pairings and modexp? For pairings this paper is relevant. Elliptic curve scalar multiplications have also been non-deterministically optimised here.
Linea also uses some ideas from this paper https://eprint.iacr.org/2022/1162.pdf for the pairing precompile

**bridge-bot** 12:49
<justindrake> What about modexp? It's currently by far the worst prover killer and it feels like we could do some non-deterministic magic with it.

**bridge-bot** 12:53
<ivokub> re: **@justindrake**
> Do you have a link (for my slides)? :)
* @alexandrebelling presentation from Devcon - https://drive.google.com/file/d/18BC5R9QvxaV67ChCL7bKhOa1dXXomtfA/view
* gnark circuits for modexp and pairing - https://github.com/Consensys/gnark/blob/master/std/evmprecompiles/05-expmod.go - https://github.com/Consensys/gnark/blob/master/std/evmprecompiles/08-bnpairing.go
* integration from gnark to Linea https://github.com/Consensys/linea-monorepo/tree/main/prover/zkevm/prover/modexp (modexp) and https://github.com/Consensys/linea-monorepo/tree/main/prover/zkevm/prover/ecpair (bn_pair)
* Linea proof system description: https://eprint.iacr.org/2022/1633.pdf

And hackmd about the field emulation techniques we use in gnark https://hackmd.io/dDJmqQiKRWSRzEiqUYTA0Q

**bridge-bot** 12:54
<ivokub> re: **@justindrake**
> What about modexp? It's currently by far the worst prover killer and it feels like we could do some non-deterministic magic with it.
For modexp we only use non-determinism for emulated field arithmetic. We shortly thought about trying to use some ideas from VDFs, but it didn't work out in the end.

**bridge-bot** 12:57
<ivokub> But for modexp I have a hunch that it should be nicely parallelizable - essentially we could flatten full modexp of n-bits into n instances of 1-bit modexpos and then assert that the inputs and outputs are consistent.

**bridge-bot** 13:00
<ivokub> The problem with modexp is that the complexity depends really on the modulus and the computational time grows quadratically in the bitlen of the modulus. So 4k modexp is 256x as expensive as 256-bit modexp. In Linea we have "small-modexp" circuits for 256 bit modulus and "large-modexp" circuit and then choose the most optimal one.

**bridge-bot** 13:03
<ivokub> re: **@ivokub**
> But for modexp I have a hunch that it should be nicely parallelizable - essentially we could flatten full modexp of n-bits into n instances of 1-bit modexpos and then assert that the inputs and outputs are consistent.
And as it is that nicely parallelizable, then maybe sumcheck/gkr based approach dedicated for modexp may even be more suitable. To be honest, I don't recall anyone having implemented modexp using GKR. So a low-hanging fruit for someone to try it out :)

**bridge-bot** 13:06
<ivokub> We didn't bother that much into optimizing too much as some historical data shows that most cases are with 256-bit modulus (https://docs.google.com/spreadsheets/d/1Q0jTsob5rmOkHXPmX4ITEV5WsgW41xBkxavyxgVsCG0/edit?usp=sharing) and as a L2 we weren't that much constrained with worst-case performance


### 2025-06-04

**bridge-bot** 16:37
<ElMarroqui> re: **@justindrake**
> What about modexp? It's currently by far the worst prover killer and it feels like we could do some non-deterministic magic with it.
Here is a PR in gnark where I tried to do hinted modexp https://github.com/Consensys/gnark/pull/1506
*tl;dr* it doesn't work systematically because the modulus is not necessarily a prime.


### 2025-06-16

**bridge-bot** 05:03
<gakonst> Hacked? Seems sus^^


### 2025-06-26

**bridge-bot** 11:59
<developeruche> Hey @jordibaylina please can you throw more light to how this is done:

"The trick? Custom x86 assembly via ahead-of-time (AOT) compilation. 3 or 4 x86 instructions per RISC-V/ZisK instruction, plus 2 x86 instructions to segment the trace into correctly-sized chunks."

source: https://x.com/eth_proofs/status/1937083157519458687

This image, illustrates the flow "From RISCV elf to Proof".

Riscv -> ZiskRom -> EmuTrace -> Wit Gen -> Proof gen


The EmuTrace is obtained by emulating this ZiskRom [here](https://github.com/0xPolygonHermez/zisk/blob/main/emulator/src/emu.rs), and this is the trace the constraints is created with;

What's confusing is, looking at Zisk's ISA, it looks more like an extension of RISCV also adding some pre-complies.

How doe this happen? 
"The trick? Custom x86 assembly via ahead-of-time (AOT) compilation. 3 or 4 x86 instructions per RISC-V/ZisK instruction, plus 2 x86 instructions to segment the trace into correctly-sized chunks."
[attachment: file_0.jpg]

**bridge-bot** 12:02
<developeruche> Hey @jordibaylina please can you throw more light to how this is done:

"The trick? Custom x86 assembly via ahead-of-time (AOT) compilation. 3 or 4 x86 instructions per RISC-V/ZisK instruction, plus 2 x86 instructions to segment the trace into correctly-sized chunks."

source: https://x.com/eth_proofs/status/1937083157519458687

This image, illustrates the flow "From RISCV elf to Proof".

Riscv -> ZiskRom -> EmuTrace -> Wit Gen -> Proof gen


The EmuTrace is obtained by emulating this ZiskRom [here](https://github.com/0xPolygonHermez/zisk/blob/main/emulator/src/emu.rs), and this is the trace the constraints is created with;

What's confusing is, looking at Zisk's ISA, it looks more like an extension of RISCV also adding some pre-complies.

How does this happen? 
"The trick? Custom x86 assembly via ahead-of-time (AOT) compilation. 3 or 4 x86 instructions per RISC-V/ZisK instruction, plus 2 x86 instructions to segment the trace into correctly-sized chunks."
[attachment: file_0.jpg]

**bridge-bot** 16:00
<jordibaylina> Do you have a concrete doubt?

The idea is just to take riscV instructions and translate the to x86 instructions. The translated instructions not only execute the code, but also generates a minimum trace, so that then you can reexecut any chunk of the code in parallel for creating the witness and generating the proofs.

**mariusvanderwijden** 16:03
This transpilation step is not formally verified right? 
So even if we formally verified the ZKevm and the riscv instruction set, we could still prove something thats not correct.
Afaiu you need to execute the program once, then split up the intermediate states and then prove them in parallel, right?

**bridge-bot** 16:05
<alexanderlhicks> re: **@jordibaylina**
> Do you have a concrete doubt?

The idea is just to take riscV instructions and translate the to x86 instructions. The translated instructions not only execute the code, but also generates a minimum trace, so that then you can reexecut any chunk of the code in parallel for creating the witness and generating the proofs.
On that note, does this give you a better sense of how good risc-v hardware would have to be relative to x86/ARM hardware to be useful (years in the future)?

**bridge-bot** 16:38
<jordibaylina> re: **@L1zkevm_bot**
> <mariusvanderwijden This transpilation step is not formally verified right? 
So even if we formally verified the ZKevm and the riscv instruction set, we could still prove something thats not correct.
Afaiu you need to execute the program once, then split up the intermediate states and then prove them in parallel, right?
No, this is just a way to generate a witness faster, it has no relation with security.

**bridge-bot** 16:40
<jordibaylina> re: **@alexanderlhicks**
> On that note, does this give you a better sense of how good risc-v hardware would have to be relative to x86/ARM hardware to be useful (years in the future)?
If we are already at 1.5GHz (may be 2GHz with overclocking) I don’t see a lot of margin for riskV hardware. It’s a huge investment for jus a 2x best case.   I think it’s better idea in investing i mutithread proving..

**bridge-bot** 17:58
<alexanderlhicks> re: **@jordibaylina**
> If we are already at 1.5GHz (may be 2GHz with overclocking) I don’t see a lot of margin for riskV hardware. It’s a huge investment for jus a 2x best case.   I think it’s better idea in investing i mutithread proving..
Yeah I was only wondering about this over a 5+ year period as the availability of risc-v hardware increases, not as something to focus on.

**bridge-bot** 18:04
<alexanderlhicks> re: **@jordibaylina**
> No, this is just a way to generate a witness faster, it has no relation with security.
You'd still want to ensure that the witness generator produces only witnesses that satisfy the constraints, or is the witness generation logic entirely separate from this?

**bridge-bot** 18:06
<alexanderlhicks> re: **@alexanderlhicks**
> Yeah I was only wondering about this over a 5+ year period as the availability of risc-v hardware increases, not as something to focus on.
One reason for thinking about this is that Qualcomm and Samsung are apparently increasingly at odds with ARM and looking more into risc-v as a result. Nvidia has also been shipping an increasing amount of risc-v cores (1B in 2024).

**bridge-bot** 18:09
<jordibaylina> re: **@alexanderlhicks**
> You'd still want to ensure that the witness generator produces only witnesses that satisfy the constraints, or is the witness generation logic entirely separate from this?
It’s an enterally logic that is replaced. Before you had an emulator and now you replace for this compiled version. But the output is the same.

In general, the security is in the verifier side.  Once you have a verifier that’s “safe” you don’t care how you generate the proof if it is verified.

**bridge-bot** 18:13
<mratsim> re: **@alexanderlhicks**
> One reason for thinking about this is that Qualcomm and Samsung are apparently increasingly at odds with ARM and looking more into risc-v as a result. Nvidia has also been shipping an increasing amount of risc-v cores (1B in 2024).
It's the same as interpreting a brainfuck program: https://github.com/mratsim/jitterland/blob/02febc47ce5267180e16a11351289b6900dcaf24/bfVM_v02.nim#L85

vs compiling it to x86: https://github.com/mratsim/jitterland/blob/02febc47ce5267180e16a11351289b6900dcaf24/bfVM_v03_jit.nim#L51

**bridge-bot** 18:26
<alexanderlhicks> re: **@jordibaylina**
> It’s an enterally logic that is replaced. Before you had an emulator and now you replace for this compiled version. But the output is the same.

In general, the security is in the verifier side.  Once you have a verifier that’s “safe” you don’t care how you generate the proof if it is verified.
Completeness?

**bridge-bot** 18:31
<moodlezoup> iiuc it's not necessarily a completeness issue, but a liveness one. The proof system itself might be complete, i.e. there exists a witness, but the tracer may fail to generate the correct witness

**bridge-bot** 18:39
<alexanderlhicks> Yep

**bridge-bot** 18:41
<jordibaylina> re: **@alexanderlhicks**
> One reason for thinking about this is that Qualcomm and Samsung are apparently increasingly at odds with ARM and looking more into risc-v as a result. Nvidia has also been shipping an increasing amount of risc-v cores (1B in 2024).
Assuming that we have riscV procesors at the same speed the mainstream procesor (x86, arm, etc). We need to add the “minimal trace” generation. I’m not sure if Qualcomm and co will add this functionality… And doing this separatelly using the curring age IC tech, not sure if it’s possible and at whst costs..

**bridge-bot** 18:44
<jordibaylina> Agree in the liveness issue. But this is true for the full prover, not only the execution part. A buggy prover may stop the proof generation.

**bridge-bot** 18:45
<moodlezoup> you could hypothetically have multiple trace/witness generation implementations that plug into the same prover implementation, just as you could have multiple prover implementations for a single verifier implementation. it's not dissimilar to consensus/execution client diversity

**bridge-bot** 18:48
<alexanderlhicks> I expect we will have this, but there's a practical question which depends on how the prover is integrated. If you imagine a prover that receives a block from a builder, with no option but to prove it, then these bugs matter more than if provers can choose what they prove (i.e. discard anything they fail to prove). Diversity mitigates this, but it's not a reason to not look at this.

**bridge-bot** 18:48
<jordibaylina> Would be good to understand the liveness requirements from the protocol perspective. It’s not the same commiting and proving in one transacion that having two phases one for committing and another for proving.  The second option is more sensible to liveness..

**bridge-bot** 19:06
<kevaundray> If the validity of the block depends on there being a proof, is it possible that provers can choose to not prove a block?

**bridge-bot** 19:06
<kevaundray> re: **@jordibaylina**
> Would be good to understand the liveness requirements from the protocol perspective. It’s not the same commiting and proving in one transacion that having two phases one for committing and another for proving.  The second option is more sensible to liveness..
what does committing mean here?

**bridge-bot** 19:07
<alexanderlhicks> re: **@kevaundray**
> If the validity of the block depends on there being a proof, is it possible that provers can choose to not prove a block?
You could define it that way, but then there's a question of sending back to the builders to produce another block with time to spare to still prove a block in that slot

**bridge-bot** 19:08
<alexanderlhicks> And the question of censorship

**bridge-bot** 19:10
<sophiagold0> I expect builders will run their own provers based on the comparable opex of each

**bridge-bot** 19:10
<barnabemonnot> re: **@alexanderlhicks**
> And the question of censorship
we're talking about censorship in the sense of not adding a non-FOCIL tx that is unfavourable in proving costs, if the tx doesn't repay at least that cost to the builder? or censorship that can be solved with FOCIL?

**bridge-bot** 19:12
<mratsim> re: **@sophiagold0**
> I expect builders will run their own provers based on the comparable opex of each
It's completely different hardware. Current builder is a fast single-thread machine with low-latency and fast networking.

A prover currently needs a cluster.

**bridge-bot** 19:12
<alexanderlhicks> re: **@sophiagold0**
> I expect builders will run their own provers based on the comparable opex of each
I do too, incl because of this, but since that isn't settled (let alone defined in the protocol in some way) we need to make this part of the discussion.

**bridge-bot** 19:15
<mratsim> What I expect is that we will still have infra teams like bloxroute and chainbound that will optimize latency between builders, relayers, validators and now provers.

**bridge-bot** 19:15
<kevaundray> re: **@alexanderlhicks**
> You could define it that way, but then there's a question of sending back to the builders to produce another block with time to spare to still prove a block in that slot
I'm not sure we could do this because if you imagine we have two builders, Builder A and Builder B. 

Builder B is also a prover.

If Builder A builds a block and it has not been committed to, ie its not chosen by the proposer. 

Then Builder B who is also a prover, would receive the block and decide to not create a proof, but instead propose that block themselves

**bridge-bot** 19:16
<alexanderlhicks> re: **@barnabemonnot**
> we're talking about censorship in the sense of not adding a non-FOCIL tx that is unfavourable in proving costs, if the tx doesn't repay at least that cost to the builder? or censorship that can be solved with FOCIL?
Censorship in the form of rejecting to prove a valid block produced by an honest builder, idk whether a refinement of FOCIL to take into account the role of prover solves this, as it depends on how you define the idea of a valid block (per Kev's comment)?

**bridge-bot** 19:17
<kevaundray> re: **@kevaundray**
> I'm not sure we could do this because if you imagine we have two builders, Builder A and Builder B. 

Builder B is also a prover.

If Builder A builds a block and it has not been committed to, ie its not chosen by the proposer. 

Then Builder B who is also a prover, would receive the block and decide to not create a proof, but instead propose that block themselves
I think the only way to have many tries would be if the builder and the prover combine and the builder does it on the fly -- though proof creation would need to be a lot faster I think

**bridge-bot** 19:17
<alexanderlhicks> re: **@kevaundray**
> I'm not sure we could do this because if you imagine we have two builders, Builder A and Builder B. 

Builder B is also a prover.

If Builder A builds a block and it has not been committed to, ie its not chosen by the proposer. 

Then Builder B who is also a prover, would receive the block and decide to not create a proof, but instead propose that block themselves
Yeah I'm not arguing for doing it that way, just that you could define a valid block that way if you wanted (and deal with whatever ramifications ensue)

**bridge-bot** 19:17
<mratsim> Time for peerPAS: Proof Availability Sampling

**bridge-bot** 19:17
<alexanderlhicks> re: **@kevaundray**
> I think the only way to have many tries would be if the builder and the prover combine and the builder does it on the fly -- though proof creation would need to be a lot faster I think
That's one reason for integrating the prover/builder role (see also dealing with prover killers, ...)

**bridge-bot** 19:17
<sophiagold0> re: **@mratsim**
> It's completely different hardware. Current builder is a fast single-thread machine with low-latency and fast networking.

A prover currently needs a cluster.
I’m told it costs ~$100k/month to operate a builder

**bridge-bot** 19:18
<mratsim> re: **@sophiagold0**
> I’m told it costs ~$100k/month to operate a builder
But I expect the cost is on networking, not CPU.

10G networking in the cloud is expensive for example

**bridge-bot** 19:19
<kevaundray> re: **@mratsim**
> What I expect is that we will still have infra teams like bloxroute and chainbound that will optimize latency between builders, relayers, validators and now provers.
What is the incentive to minimize latency here if its not on the critical path for block production? (Assuming delayed execution)

**bridge-bot** 19:20
<mratsim> re: **@kevaundray**
> What is the incentive to minimize latency here if its not on the critical path for block production? (Assuming delayed execution)
even with delayed exec you still have a deadline no?

And penalties if you miss it?

**bridge-bot** 19:20
<kevaundray> re: **@mratsim**
> Time for peerPAS: Proof Availability Sampling
Would be great if we could sample a proof 🙂

**bridge-bot** 19:24
<kevaundray> re: **@mratsim**
> even with delayed exec you still have a deadline no?

And penalties if you miss it?
Yep, but the latency requirements are around 6-8 seconds, or roughly  SLOT_TIME - ATTESTATION_DEADLINE

**bridge-bot** 20:54
<developeruche> re: **@jordibaylina**
> Do you have a concrete doubt?

The idea is just to take riscV instructions and translate the to x86 instructions. The translated instructions not only execute the code, but also generates a minimum trace, so that then you can reexecut any chunk of the code in parallel for creating the witness and generating the proofs.
No concrete doubt at all, was reading through the codebase but got a little confused;

you mean, there are 3 stages;

1. Take RISC-V instructions and translate them to x86 instructions.
It reads the entire RISC-V program before running it and translates every instruction into its fastest possible equivalent in x86_64 machine code. The result is a brand-new executable file that can be run directly by the CPU, eliminating the interpretation overhead. This is the source of the immense speed gain from 150 MHz to 1.5 GHz.

2. generate a minimum trace
the translated x86 code is engineered to produce only a "minimal trace" or "summary trace." This trace is like a set of high-level checkpoints. It does NOT contain the state of every register after every single instruction. Instead, it contains just enough information to enable parallel processing later. this trae would include `Initial State of Each Chunk`, storage/input reads and so on.

3. re-execute any chunk of the code in parallel for creating the witness

The full execution witness is obtained by re-executing this chunks of the minimal trace, using this traces, witness is obtained and proof is generated;


This explanations is correct right? @jordibaylina


Please could you point me to the crate or module performing stage 1 and 2 @anyone

**bridge-bot** 21:00
<developeruche> re: **@developeruche**
> No concrete doubt at all, was reading through the codebase but got a little confused;

you mean, there are 3 stages;

1. Take RISC-V instructions and translate them to x86 instructions.
It reads the entire RISC-V program before running it and translates every instruction into its fastest possible equivalent in x86_64 machine code. The result is a brand-new executable file that can be run directly by the CPU, eliminating the interpretation overhead. This is the source of the immense speed gain from 150 MHz to 1.5 GHz.

2. generate a minimum trace
the translated x86 code is engineered to produce only a "minimal trace" or "summary trace." This trace is like a set of high-level checkpoints. It does NOT contain the state of every register after every single instruction. Instead, it contains just enough information to enable parallel processing later. this trae would include Initial State of Each Chunk, storage/input reads and so on.

3. re-execute any chunk of the code in parallel for creating the witness

The full execution witness is obtained by re-executing this chunks of the minimal trace, using this traces, witness is obtained and proof is generated;


This explanations is correct right? @jordibaylina


Please could you point me to the crate or module performing stage 1 and 2 @anyone
@jordibaylina would the also mean the `pil` program and `state-machine's encoding the zkVM constraints is bounded to this `Trace``. This trace having essential props of the Zisk's ISA, regs ans so on?

**bridge-bot** 21:08
<jordibaylina> re: **@developeruche**
> No concrete doubt at all, was reading through the codebase but got a little confused;

you mean, there are 3 stages;

1. Take RISC-V instructions and translate them to x86 instructions.
It reads the entire RISC-V program before running it and translates every instruction into its fastest possible equivalent in x86_64 machine code. The result is a brand-new executable file that can be run directly by the CPU, eliminating the interpretation overhead. This is the source of the immense speed gain from 150 MHz to 1.5 GHz.

2. generate a minimum trace
the translated x86 code is engineered to produce only a "minimal trace" or "summary trace." This trace is like a set of high-level checkpoints. It does NOT contain the state of every register after every single instruction. Instead, it contains just enough information to enable parallel processing later. this trae would include Initial State of Each Chunk, storage/input reads and so on.

3. re-execute any chunk of the code in parallel for creating the witness

The full execution witness is obtained by re-executing this chunks of the minimal trace, using this traces, witness is obtained and proof is generated;


This explanations is correct right? @jordibaylina


Please could you point me to the crate or module performing stage 1 and 2 @anyone
Yes, this is correct.

**bridge-bot** 21:21
<jordibaylina> re: **@developeruche**
> @jordibaylina would the also mean the pil program and state-machine's encoding the zkVM constraints is bounded to this `Trace`. This trace having essential props of the Zisk's ISA, regs ans so on?
No, this is not correct. May be the problem is that we are using the term trace for 2 different things. 

The minimal trace are mainly the memory reads in a normal execution of the program. Every time that you do a memory read you just apppend the read value to the “minimal trace”.  For each chunk, you also store the stete of all the registers of the processor including the PC.  Now with this minimal trace you can reexecute each chunk without memory. You just recover the state of the registers at the begining of the chunk and every time you have a memory read, you just read the value from the minimal trace.

This second time of execution, can be done in parallel, and it’s in those executions where the “witness”/“normal trace”/“evaluations of the polinomials” are build.

Actually, the minimal trace is evaluated in each node of the cluster, and there is a deterministic algorith that knows which chunks needs to build in each node.

This is what allows us to build the proof in a super-parallel way (many nodes building the proof).

The PIL is related to the witnes/“regular trace”/polinomial evaluations that are calculated in the second stage.  The minimal trace is asolutely unrelated to PIL, it’s just a trick that allows this parallelization on the witness generation.

**bridge-bot** 21:42
<developeruche> re: **@jordibaylina**
> No, this is not correct. May be the problem is that we are using the term trace for 2 different things. 

The minimal trace are mainly the memory reads in a normal execution of the program. Every time that you do a memory read you just apppend the read value to the “minimal trace”.  For each chunk, you also store the stete of all the registers of the processor including the PC.  Now with this minimal trace you can reexecute each chunk without memory. You just recover the state of the registers at the begining of the chunk and every time you have a memory read, you just read the value from the minimal trace.

This second time of execution, can be done in parallel, and it’s in those executions where the “witness”/“normal trace”/“evaluations of the polinomials” are build.

Actually, the minimal trace is evaluated in each node of the cluster, and there is a deterministic algorith that knows which chunks needs to build in each node.

This is what allows us to build the proof in a super-parallel way (many nodes building the proof).

The PIL is related to the witnes/“regular trace”/polinomial evaluations that are calculated in the second stage.  The minimal trace is asolutely unrelated to PIL, it’s just a trick that allows this parallelization on the witness generation.
Oh this is very clear now... 

Thank you very much!

**bridge-bot** 22:33
<barnabemonnot> re: **@alexanderlhicks**
> Censorship in the form of rejecting to prove a valid block produced by an honest builder, idk whether a refinement of FOCIL to take into account the role of prover solves this, as it depends on how you define the idea of a valid block (per Kev's comment)?
It sounds like this reduces to making ourselves very confident that we can never output a block that only a few parties could prove, and all these few parties refuse to prove it. I discuss such a scenario in the fifth bullet of this section https://ethresear.ch/t/decoupling-throughput-from-local-building/22004#p-53517-block-production-liveness-7

Actually it's a case where FOCIL could hurt, in the sense that it forces more inputs to the block. The only insurance really is to set the max throughput to a level where we have the property that one prover will step in with very high confidence. This way even if FOCIL fattens the block, it will always remain provable under that property. If a proof does not come, can the block simply be reorged then?

**bridge-bot** 23:00
<alexanderlhicks> re: **@barnabemonnot**
> It sounds like this reduces to making ourselves very confident that we can never output a block that only a few parties could prove, and all these few parties refuse to prove it. I discuss such a scenario in the fifth bullet of this section https://ethresear.ch/t/decoupling-throughput-from-local-building/22004#p-53517-block-production-liveness-7

Actually it's a case where FOCIL could hurt, in the sense that it forces more inputs to the block. The only insurance really is to set the max throughput to a level where we have the property that one prover will step in with very high confidence. This way even if FOCIL fattens the block, it will always remain provable under that property. If a proof does not come, can the block simply be reorged then?
Yes, the point I was trying to make at the start of this thread was basically this: although soundness bugs are what everyone thinks of with respect to zkVM security, issues with the witness generator or prover (intended or not) also matter once you consider integrating zkVMs into a system like the L1, so we shouldn't only care about soundness. Whilst we can formally verify circuits/verifiers, we're very unlikely to verify GPU provers, for example, so we need to deal with the case that a bug happens with probability p that prevents even an honest prover from proving an otherwise valid block.
As you put it: "We should ensure that this reliance is as wide as possible, i.e., that there always exists a builder ready to deliver this block. This is not the case if we can find ourselves in a situation where only super computer-sized nodes are able to deliver, for some reason, but this can be easily mitigated by setting a network throughput limit to a level that guarantees a wide enough market, even if this limit exceeds the capabilities of local builders." Currently, however, we shouldn't assume that we can fall back on local provers, even w <clipped message>

**bridge-bot** 23:03
<alexanderlhicks> re: **@barnabemonnot**
> It sounds like this reduces to making ourselves very confident that we can never output a block that only a few parties could prove, and all these few parties refuse to prove it. I discuss such a scenario in the fifth bullet of this section https://ethresear.ch/t/decoupling-throughput-from-local-building/22004#p-53517-block-production-liveness-7

Actually it's a case where FOCIL could hurt, in the sense that it forces more inputs to the block. The only insurance really is to set the max throughput to a level where we have the property that one prover will step in with very high confidence. This way even if FOCIL fattens the block, it will always remain provable under that property. If a proof does not come, can the block simply be reorged then?
I don't think the analogy makes sense here: the likelihood of being unable to prove a block does not depend on its size* (assuming you aren't running out of time, but this is better acknowledged and being dealt with via opcode repricing, single transaction size cap, ...), and assuming a bug rather than malicious prover, ignorance of the bug means being unable to filter out inputs that would trigger it.

* bigger size => larger input space of course, but it's not the only factor

**bridge-bot** 23:08
<alexanderlhicks> re: **@barnabemonnot**
> It sounds like this reduces to making ourselves very confident that we can never output a block that only a few parties could prove, and all these few parties refuse to prove it. I discuss such a scenario in the fifth bullet of this section https://ethresear.ch/t/decoupling-throughput-from-local-building/22004#p-53517-block-production-liveness-7

Actually it's a case where FOCIL could hurt, in the sense that it forces more inputs to the block. The only insurance really is to set the max throughput to a level where we have the property that one prover will step in with very high confidence. This way even if FOCIL fattens the block, it will always remain provable under that property. If a proof does not come, can the block simply be reorged then?
Once proving is strictly required, would a block that has not been proven be part of the chain such that it could be reorged?

**bridge-bot** 23:29
<sophiagold0> re: **@alexanderlhicks**
> Yes, the point I was trying to make at the start of this thread was basically this: although soundness bugs are what everyone thinks of with respect to zkVM security, issues with the witness generator or prover (intended or not) also matter once you consider integrating zkVMs into a system like the L1, so we shouldn't only care about soundness. Whilst we can formally verify circuits/verifiers, we're very unlikely to verify GPU provers, for example, so we need to deal with the case that a bug happens with probability p that prevents even an honest prover from proving an otherwise valid block.
As you put it: "We should ensure that this reliance is as wide as possible, i.e., that there always exists a builder ready to deliver this block. This is not the case if we can find ourselves in a situation where only super computer-sized nodes are able to deliver, for some reason, but this can be easily mitigated by setting a network throughput limit to a level that guarantees a wide enough market, even if this limit exceeds the capabilities of local builders." Currently, however, we shouldn't assume that we can fall back on local provers, even with the current throughput limit, until proving costs come down another 10x or more, and one reason to use zkVMs is to increase the throughput limit so proving time will likely always take up about as much time as possible unless we explicitly add a buffer. This will particularly be true early on, which is also when software will be less tested and more likely to contain bugs.
I think we are assuming from the start that some of the types of people doing local building now will be doing local proving. That’s why we’re targeting 10kW

**bridge-bot** 23:46
<alexanderlhicks> re: **@sophiagold0**
> I think we are assuming from the start that some of the types of people doing local building now will be doing local proving. That’s why we’re targeting 10kW
But they'll be running the same prover (or one out of 3-4 provers that may share libraries), right?

**bridge-bot** 23:46
<sophiagold0> Yes, right


### 2025-06-27

**bridge-bot** 07:00
<eliastzr> so if i understand correctly
prover completeness is a big challenge for l1 liveness
as important as prover soundness

**bridge-bot** 10:47
<barnabemonnot> re: **@alexanderlhicks**
> Yes, the point I was trying to make at the start of this thread was basically this: although soundness bugs are what everyone thinks of with respect to zkVM security, issues with the witness generator or prover (intended or not) also matter once you consider integrating zkVMs into a system like the L1, so we shouldn't only care about soundness. Whilst we can formally verify circuits/verifiers, we're very unlikely to verify GPU provers, for example, so we need to deal with the case that a bug happens with probability p that prevents even an honest prover from proving an otherwise valid block.
As you put it: "We should ensure that this reliance is as wide as possible, i.e., that there always exists a builder ready to deliver this block. This is not the case if we can find ourselves in a situation where only super computer-sized nodes are able to deliver, for some reason, but this can be easily mitigated by setting a network throughput limit to a level that guarantees a wide enough market, even if this limit exceeds the capabilities of local builders." Currently, however, we shouldn't assume that we can fall back on local provers, even with the current throughput limit, until proving costs come down another 10x or more, and one reason to use zkVMs is to increase the throughput limit so proving time will likely always take up about as much time as possible unless we explicitly add a buffer. This will particularly be true early on, which is also when software will be less tested and more likely to contain bugs.
I am not necessarily thinking we need to fall back on "local" provers (in the sense of home staking nodes), but more like we should have a node somewhere, possibly not a staking one, possibly not a home operator, who should be able to make the proof and make it available

**bridge-bot** 10:49
<barnabemonnot> re: **@alexanderlhicks**
> Once proving is strictly required, would a block that has not been proven be part of the chain such that it could be reorged?
I've not looked too deep into it but there was ideas around reducing throughput when proofs are not coming early enough, basically you try to match the chain throughput back with the proving throughput, if there is for some reason a disconnect between the two. But ofc if the reason you can't prove is a bug rather than a large object, this doesn't help

**bridge-bot** 11:07
<eliastzr> i think the separation isn’t local vs. distant but rather diversity of backends such that there are CPU provers, GPU provers such that if one has a completeness problem we can fallback

**bridge-bot** 11:10
<soispoke> re: **@barnabemonnot**
> It sounds like this reduces to making ourselves very confident that we can never output a block that only a few parties could prove, and all these few parties refuse to prove it. I discuss such a scenario in the fifth bullet of this section https://ethresear.ch/t/decoupling-throughput-from-local-building/22004#p-53517-block-production-liveness-7

Actually it's a case where FOCIL could hurt, in the sense that it forces more inputs to the block. The only insurance really is to set the max throughput to a level where we have the property that one prover will step in with very high confidence. This way even if FOCIL fattens the block, it will always remain provable under that property. If a proof does not come, can the block simply be reorged then?
just trying to make sure I understand, why would FOCIL fatten the block? with the conditional property the block can't be larger because of FOCIL at all

**bridge-bot** 11:31
<barnabemonnot> re: **@soispoke**
> just trying to make sure I understand, why would FOCIL fatten the block? with the conditional property the block can't be larger because of FOCIL at all
That's what is assumed, that it can't be larger than the limit that is set anyways. Was just a question regarding censorship, but I think it has more to do with can't prove rather than don't want to prove, in this case


### 2025-06-28

**bridge-bot** 06:05
<gakonst> re: **@barnabemonnot**
> I've not looked too deep into it but there was ideas around reducing throughput when proofs are not coming early enough, basically you try to match the chain throughput back with the proving throughput, if there is for some reason a disconnect between the two. But ofc if the reason you can't prove is a bug rather than a large object, this doesn't help
https://arxiv.org/abs/2005.06093 adaptive difficulty to proving power investigated here

**bridge-bot** 06:07
<gakonst> IMO you possibly don't need FOCIL if you can make the MEV pipeline look like MEV Geth where bundles are the default, you allow bundles to be proven, remove the MEV Relay role, and the proposer runs an aggregation circuit which combines the bundles into a block?

The SNARK is costly to recompute so MEV stealing probably cannot happen in time, and the SNARK ensures the work the proposer needs to do is just run a greedy algo for the highest paying bundles vs re simulating everything.

**bridge-bot** 07:15
<ladislaus0x> re: **@gakonst**
> IMO you possibly don't need FOCIL if you can make the MEV pipeline look like MEV Geth where bundles are the default, you allow bundles to be proven, remove the MEV Relay role, and the proposer runs an aggregation circuit which combines the bundles into a block?

The SNARK is costly to recompute so MEV stealing probably cannot happen in time, and the SNARK ensures the work the proposer needs to do is just run a greedy algo for the highest paying bundles vs re simulating everything.
wouldn't this introduce weak censorship capabilities at the prover layer? ...by just not proving a bundle/TXs at all


### 2025-06-30

**bridge-bot** 11:10
<soispoke> re: **@gakonst**
> IMO you possibly don't need FOCIL if you can make the MEV pipeline look like MEV Geth where bundles are the default, you allow bundles to be proven, remove the MEV Relay role, and the proposer runs an aggregation circuit which combines the bundles into a block?

The SNARK is costly to recompute so MEV stealing probably cannot happen in time, and the SNARK ensures the work the proposer needs to do is just run a greedy algo for the highest paying bundles vs re simulating everything.
I think it assumes:
• End users being able to prove their own bundles/transactions.
• There can't be another party with access to very fast proving infrastructure that could see the content of a pending txn/bundle, prove it, and resubmit it as their own with slightly higher fees. In other words I think it would introduce latency-proving races.

**bridge-bot** 13:45
<gakonst> re: **@soispoke**
> I think it assumes:
• End users being able to prove their own bundles/transactions.
• There can't be another party with access to very fast proving infrastructure that could see the content of a pending txn/bundle, prove it, and resubmit it as their own with slightly higher fees. In other words I think it would introduce latency-proving races.
Yah I am operating in a MEV Boost style model where users send their orderflow for "stamping" by a provernet of their choice. And the proof latency race might be desired! That's good for the user. And I think you can do it in a way that doesn't devolve to monopolistic prover market structure.

**bridge-bot** 14:31
<kevaundray> @jordibaylina , @pumatheuma , @yisun , @mratsim , @alexandrebelling , @jbruestle , @amvlasov and others that I may have missed:

(Mostly just trying to get a temperature check)

**bridge-bot** 14:33
<jpwang> ^ there is quite a strong distinction based on whether you allow use of conjectures or not

**bridge-bot** 14:36
<kevaundray> re: **@jpwang**
> ^ there is quite a strong distinction based on whether you allow use of conjectures or not
@mmaller what are your thoughts on use of conjectures?

**bridge-bot** 14:38
<kevaundray> Also on the standardization of precompiles; this proposal by @jpwang https://hackmd.io/@axiom/H1zAF9wQle was better than what I had originally proposed.

This requires changes mostly on the EL side and not its dependencies -- @gakonst we spoke already, but can you give a general ACK for these changes here?

**bridge-bot** 14:40
<jpwang> re: **@jpwang**
> ^ there is quite a strong distinction based on whether you allow use of conjectures or not
to give some additional context, for <32 bit fields, if you don't assume any conjectures there is a step change at ~120ish bits of security where you would need to change the extension field used (which I would put in the non-trivial camp). but you could get to 128 either by using some very strong conjectures or by grinding for the last ~10 bits

**bridge-bot** 14:41
<alexandrebelling> Trivial considering that the variables are well understood:
* Arity of the field extension
* Number of columns to open (regardless of the conjecture being used or not, the number of column require to achieve any security level is known)

There is also the concrete security impact of doing multiple layers of recursion which is not so trivial and the impact of being in a list decoding regime on the PIOP security

**bridge-bot** 14:46
<amvlasov> Until there are better ideas on how proofs will be validated there is little value in 128 bits (for now most uses end up in wrapping anyway, that is 80-100 at most). Consensus is 100 bits too

**bridge-bot** 14:49
<kevaundray> Sorry -- forgot to add "show answers" thanks Ladislaus.

(This is also multiple choice)

**bridge-bot** 14:52
<kevaundray> re: **@amvlasov**
> Until there are better ideas on how proofs will be validated there is little value in 128 bits (for now most uses end up in wrapping anyway, that is 80-100 at most). Consensus is 100 bits too
I think this is a bit orthogonal right now since the question was not about whether we should do 128 bits, just gathering data on the effort needed

(Not saying its not an important consideration)

**bridge-bot** 14:54
<amvlasov> As for precompile interfaces:
- pairing/ecrecover/p256 - are most likely `fn(input: &[u8], output: &mut impl NoStdWriter)`
- for hashes - quite elaborated traits that would do something like `get_impl() -> impl Digest`, otherwise it's hard to express if e.g. keccak/blake is fully unrolled/partially unrolled/decomposed

**bridge-bot** 14:55
<amvlasov> Kev, how should I mark an answer like "will be available in next version"? It's not about trivial/not (as performance is affected anyway due to recursion), but it's clearly "not right now" (2-3 months)

**bridge-bot** 14:55
<kevaundray> re: **@amvlasov**
> As for precompile interfaces:
- pairing/ecrecover/p256 - are most likely fn(input: &[u8], output: &mut impl NoStdWriter)
- for hashes - quite elaborated traits that would do something like get_impl() -> impl Digest, otherwise it's hard to express if e.g. keccak/blake is fully unrolled/partially unrolled/decomposed
> As for precompile interfaces:

You're okay with the underlying proposal of using extern C?

**bridge-bot** 14:56
<alexanderlhicks> re: **@amvlasov**
> Until there are better ideas on how proofs will be validated there is little value in 128 bits (for now most uses end up in wrapping anyway, that is 80-100 at most). Consensus is 100 bits too
For the L1 we expect to target 300kB proofs with no wrapping.

**bridge-bot** 15:00
<amvlasov> But the underlying statement is not 128 bits yet (for L2s there is a good example of deploying into same address two different bytecodes with `create2`, while people expect same address across different chains for some apps, but for L1 I think something like that can be made too. E.g. consensus layer related BLS12-381 staff). Not like it affects anything in the work, but problem is not too well defined from my view

**bridge-bot** 15:01
<amvlasov> re: **@kevaundray**
> > As for precompile interfaces:

You're okay with the underlying proposal of using extern C?
`impl Digest` is crucial, and I would prefer alignment guarantees, and have no idea if `extern "C"` can do that (what c-bindgen would produce?)

**bridge-bot** 15:05
<kevaundray> re: **@amvlasov**
> impl Digest is crucial, and I would prefer alignment guarantees, and have no idea if extern "C" can do that (what c-bindgen would produce?)
Why is impl Digest crucial?

Here is a PR that is being used to be more concrete about the proposal: https://github.com/bluealloy/revm/pull/2675/files#diff-0c07183268be3158ccbf04e1bf6173dd6e490366cb7bdfa98f33797723a5a09aR17

**bridge-bot** 15:09
<amvlasov> There multiple cases when making continuous input is painful, so stateful object (with alignment guarantees) would be move convenient

**bridge-bot** 15:11
<amvlasov> for ecrecover input is small and easy to make continuous (and it's kind-of already such in most calls) - then stateless is fine. Only hashes themselves are more convoluted

**bridge-bot** 15:13
<soispoke> re: **@gakonst**
> Yah I am operating in a MEV Boost style model where users send their orderflow for "stamping" by a provernet of their choice. And the proof latency race might be desired! That's good for the user. And I think you can do it in a way that doesn't devolve to monopolistic prover market structure.
I think MEV-boost style you lose public observability, and the prover network would have to be private/trusted not to leak MEV. So there would be no way to tell whether txns are censored in the first place

Public mempool style you get proof latency races/frontruning etc.. and there I think it would likely push the market towards hardware centralization. Also I struggle to see a world in which builders are not integrated with provers but that's a different discussion!

**bridge-bot** 15:16
<jpwang> re: **@amvlasov**
> for ecrecover input is small and easy to make continuous (and it's kind-of already such in most calls) - then stateless is fine. Only hashes themselves are more convoluted
however the actual use cases of the hash in `revm` are stateless, so the stateful implementation could be left as an internal implementation detail?

**bridge-bot** 15:22
<mmaller> re: **@kevaundray**
> @mmaller what are your thoughts on use of conjectures?
This depends a lot on the conjecture.  If we could avoid conjectures and get 128 bits of security and be efficient enough then this would be best case scenario.  If we must use conjectures, then as a minimum, I would hope the conjecture can be clearly written in a standalone manner such that we could put some resources into its analysis.

**bridge-bot** 15:34
<eliastzr> re: **@kevaundray**
> 
cc @MayaDotan for

**bridge-bot** 15:37
<amvlasov> re: **@jpwang**
> however the actual use cases of the hash in revm are stateless, so the stateful implementation could be left as an internal implementation detail?
I didn't check the codebase, but at least I used stateful approach in no_std MPT implementation. Same we do for Ethereum TX transaction format parsing (L2 specific) and signature verification

**bridge-bot** 15:38
<kevaundray> re: **@amvlasov**
> I didn't check the codebase, but at least I used stateful approach in no_std MPT implementation. Same we do for Ethereum TX transaction format parsing (L2 specific) and signature verification
Could you link these cases, so I can check it out?

**bridge-bot** 15:42
<amvlasov> Like that - accumulate from iterator https://github.com/matter-labs/zksync-os/blob/756ed34a1d91e62b69204b1ab9d59b7682015018/basic_system/src/system_implementation/flat_storage_model/mod.rs#L127 (`&mut impl MiniDigest` usage)

**bridge-bot** 15:43
<amvlasov> As I said - some code is potentially L2 specific, but in general accumulation interface is convenient

**bridge-bot** 15:52
<amvlasov> technically you can do that via
```
extern "C" {
    #[repr(C, align(..))]
    struct Opaque {
       _size: [u8; SIZE],
       _marker: // consider PhantomPinned,
    }

    fn update(stateful_object: *mut Opaque, input: *const u8, size: usize);
}```

**bridge-bot** 16:03
<kevaundray> re: **@amvlasov**
> technically you can do that via
extern "C" {
    #[repr(C, align(..))]
    struct Opaque {
       _size: [u8; SIZE],
       _marker: // consider PhantomPinned,
    }

    fn update(stateful_object: *mut Opaque, input: *const u8, size: usize);
}
I think this adds a bit of complexity to the API, so I'm trying to see why this is being done.

Do you plan to support guest programs in other languages such as go/c# etc?

**bridge-bot** 16:07
<amvlasov> If you are mainly talking about standarding interfaces for Reth/Revm, then why `extern "C"` at the first place? If you assume single e.g. Rust implementation for every language and C-header, then it's more about question if other languages codebases use or not use `update` approach on hashes

**bridge-bot** 16:13
<kevaundray> re: **@amvlasov**
> If you are mainly talking about standarding interfaces for Reth/Revm, then why extern "C" at the first place? If you assume single e.g. Rust implementation for every language and C-header, then it's more about question if other languages codebases use or not use update approach on hashes
It’s for reth/revm now, but it’s also forward looking for other languages that will have their own implementation of the execution layer state transition function

**bridge-bot** 16:14
<kevaundray> So we can’t assume that there will be one rust implementation that other languages will call into via ffi

**bridge-bot** 17:11
<jbruestle> Re 128 bits: The overall security is the *lower* of two things:  1) Query phase soundness: this is where the conjecture matters, and where grinding can help you, and generally, just adding more queries (which is usually trivial) is sufficient, if somewhat expensive for recursion 2) Everything else, which usually uses some variant of the Schwartz-Zippel lemma to show that something is *highly improbable*.  Here the security is basically: Size of cryptographic field in bits  - log2(degree of polynomial).  As an example, for our proof system, we use the rank 4 extension of baby bear, so the field size is in bits is 123.6, and let's say we are doing a 1Mi row commitment, so degree of the polynomial is 1Mi, log2(1Mi) = 20, so we end up with 123.6 - 20 = 103.6 bits of security.  This aspect of security has nothing to do with any of the conjectures, and also can't be improved by grinding or any other tricks in most cases.  The only way to really improve it is to make the field used bigger.  We could move to the quintic (rank 5) extension, and while in theory this the 'trivial' (just a change to extension size), in practice we have lots of things like hand coded CUDA assembly to do BB^4 arithmetic that would need to be modified, so in practice it's probably non-trivial, although by no means terribly hard.  Impact on perf might be significant: rank 4 fields have nicer algebraic  structure for multiplication / inverse / etc than rank 5 fields, 4 is a po2 so alignment rules are much nicer in memory, etc, etc.  In general, I think other projects are in a fairly similar boat in terms of having some non-trivial attachment to their specific field choices.

**bridge-bot** 17:16
<jpwang> I think you can also address commit phase security and other applications of schwartz-zippel via grinding?

**bridge-bot** 17:43
<pgaf775> re: **@jpwang**
> I think you can also address commit phase security and other applications of schwartz-zippel via grinding?
grinding reduces the number of queries required; i haven't seen an approach to grinding that targets the error term jeremy is describing above.

**bridge-bot** 17:44
<pgaf775> [might be possible, but it's not what is typically meant by "grinding" in the STARKish literature]

**bridge-bot** 17:49
<jpwang> yes, our understanding is that if you grind right before the fiat-shamir challenge at any place using the random oracle model in the interactive protocol, the grinding makes specific attacks on the randomness harder to find

**bridge-bot** 17:50
<gakonst> re: **@kevaundray**
> Also on the standardization of precompiles; this proposal by @jpwang https://hackmd.io/@axiom/H1zAF9wQle was better than what I had originally proposed.

This requires changes mostly on the EL side and not its dependencies -- @gakonst we spoke already, but can you give a general ACK for these changes here?
ACK from our end, as you describe we are already familiar with and comfortable with the method from Arbitrum's original suggestion

**bridge-bot** 17:52
<gakonst> Again this series of projects is a key priority for the success of Ethereum and is top of my list. Please bump things to me @mattsse or @rkrasiuk and we will see they get done promptly to assist you all to the best of our ability on our libs, PRs, refactors, PoCs or otherwise.

**bridge-bot** 17:54
<pgaf775> re: **@jpwang**
> yes, our understanding is that if you grind right before the fiat-shamir challenge at any place using the random oracle model in the interactive protocol, the grinding makes specific attacks on the randomness harder to find
ya ok i guess this feels very natural now that you say it; haven't thought through the details but ya i guess i had overlooked the fact that grinding is more general than the usage in ethSTARK 🙂

**bridge-bot** 19:26
<kevaundray> re: **@kevaundray**
> It’s for reth/revm now, but it’s also forward looking for other languages that will have their own implementation of the execution layer state transition function
@amvlasov To keep things moving, going to go with stateless functions and we can revisit if folks think we need a stateful API.

I was looking into some of your system functions like bn254 ecadd and they seemed to be stateless apart from the resouce parameter for charging the equivalent of gas. Am I missing something here re how this would be used for an Ethereum L1 guest program?

**bridge-bot** 19:26
<kevaundray> reference: https://github.com/matter-labs/zksync-os/blob/756ed34a1d91e62b69204b1ab9d59b7682015018/basic_system/src/system_functions/bn254_ecadd.rs#L11

**bridge-bot** 21:31
<amvlasov> In the first message about ABIs I mentioned that pairing/ecrecover are fine to be pure ones and they are well encapsulated. Only hashes were questionable


### 2025-07-03

**bridge-bot** 14:55
<kevaundray> @amvlasov on the ACD call, it was noted that matterlabs uses the modexp precompile. Do you know what it is being used for in matterlabs and what bit sizes?

In our benchmarks, I believe modexp was one of the worse offenders. 

Its essentially a function that allows you to do modular exponentiation with upto 8192 bits (reference for others)

**bridge-bot** 15:01
<amvlasov> We have an implementation that relies on bigint precompile for it's functionality and it's efficient, but so far it's somewhere low in drafts and priority

**bridge-bot** 15:02
<amvlasov> Or do you mean how we use modexp precompile on L1?

**bridge-bot** 15:03
<kevaundray> re: **@amvlasov**
> Or do you mean how we use modexp precompile on L1?
yep on L1

**bridge-bot** 15:06
<amvlasov> To the base of my memory it's 64 byte transcript output -> BN254 field element element challenge as suggested by some of the RFCs to get proper uniform challenge. Namely something like `(challenge)^1 mod BN254_Fq_modulus`

**bridge-bot** 15:08
<kevaundray> re: **@amvlasov**
> To the base of my memory it's 64 byte transcript output -> BN254 field element element challenge as suggested by some of the RFCs to get proper uniform challenge. Namely something like (challenge)^1 mod BN254_Fq_modulus
Okay this would make sense; so its not really modexp that you want, its really efficient modular reduction from 512 bits to ~254 bits to get a uniform challenge

**bridge-bot** 15:08
<kevaundray> Where modexp is a superset of this

**bridge-bot** 15:09
<amvlasov> yes, it can be doen with just long division as Knuth says, but it would require more time and code

**bridge-bot** 15:10
<kevaundray> re: **@amvlasov**
> yes, it can be doen with just long division as Knuth says, but it would require more time and code
Would matterlabs be fine if we 3x this? (In the sense that it doesn't break any of your usecases)

I imagine that when we reprice things for zkEVMs it will be increased even further

**bridge-bot** 15:15
<amvlasov> Do you mean gas constants?

**bridge-bot** 15:15
<kevaundray> re: **@amvlasov**
> Do you mean gas constants?
Yep, L1 gas price for modexp

**bridge-bot** 15:18
<amvlasov> We do not hardcode gas limits, so it'll work and not break, but for repricing you should contant @alocascio as he did such investigation for us already. We will not break gas constants, but will use some other mechanism to ensure no attacks on operator from sequencing


### 2025-07-04

**bridge-bot** 09:29
<alocascio> re: **@kevaundray**
> @amvlasov on the ACD call, it was noted that matterlabs uses the modexp precompile. Do you know what it is being used for in matterlabs and what bit sizes?

In our benchmarks, I believe modexp was one of the worse offenders. 

Its essentially a function that allows you to do modular exponentiation with upto 8192 bits (reference for others)
Coming back to the original question, the gas usage of modexp for proof verification in our contracts isn't too much, so this modification wouldn't have a big impact. '


### 2025-07-08

**dood6948** 10:43
I’m interested in exploring the idea of running a prover operation to support this new zk-EVM effort. I’m wondering if there’s a chance this could become a viable business model in the future, similar to how staking providers operate today.

This is probably the wrong place to ask, but if anyone has thoughts on whether there will be a sustainable role for independent provers, or can point me to good resources or communities discussing this, I’d really appreciate it.

Thanks a lot!


### 2025-07-09

**bridge-bot** 14:45
<sophiagold0> re: **@jpwang**
> yes, our understanding is that if you grind right before the fiat-shamir challenge at any place using the random oracle model in the interactive protocol, the grinding makes specific attacks on the randomness harder to find
I want to return to this discussion. Do other zkVM teams using 32 bit fields think this approach is reasonable to reach 128 bits of security without changing the extension?

**bridge-bot** 15:06
<mratsim> re: **@kevaundray**
> I think this adds a bit of complexity to the API, so I'm trying to see why this is being done.

Do you plan to support guest programs in other languages such as go/c# etc?
It's done because it allows hashing arbitrary sizes without holding everything in memory.

For example this is used to implement HMAC and HKDF as used in EIP-2333.

And it's also used in hash-to-curve to implement BLS signatures in the "expand-xmd" primitive

**bridge-bot** 15:09
<mratsim> See: https://github.com/mratsim/constantine/blob/master/constantine%2Fhash_to_curve%2Fh2c_hash_to_field.nim#L119

So zkvm will need the "update" for blob inputs and proving consensus / beam chain

**bridge-bot** 15:10
<mratsim> re: **@amvlasov**
> If you are mainly talking about standarding interfaces for Reth/Revm, then why extern "C" at the first place? If you assume single e.g. Rust implementation for every language and C-header, then it's more about question if other languages codebases use or not use update approach on hashes
I think only go doesn't use the update approach iirc.


### 2025-07-12

**bridge-bot** 15:14
<amvlasov> Someone above mentioned a clause that PoW analog can be used to boost SZ soundness contribution. Is there any writeup/analysis of it?

**bridge-bot** 15:17
<MauroT> re: **@amvlasov**
> Someone above mentioned a clause that PoW analog can be used to boost SZ soundness contribution. Is there any writeup/analysis of it?
You mean the PoW used on starks or something else ?

**bridge-bot** 15:18
<amvlasov> PoW for reduction of FRI queries is well known, but I think it was for SZ soundness (eval on random point)

**bridge-bot** 17:03
<justindrake> re: **@amvlasov**
> Someone above mentioned a clause that PoW analog can be used to boost SZ soundness contribution. Is there any writeup/analysis of it?
What does SZ stand for?

**bridge-bot** 17:03
<amvlasov> Schwartz-Zippel (up to my memory in spelling)


### 2025-07-13

**bridge-bot** 02:39
<pgaf775> re: **@amvlasov**
> Someone above mentioned a clause that PoW analog can be used to boost SZ soundness contribution. Is there any writeup/analysis of it?
The ethstark paper discusses it but not in great detail


### 2025-07-30

**bridge-bot** 10:15
<kevaundray> We've merged https://github.com/bluealloy/revm/pull/2786 

It is a generalization of the proposal by @jpwang -- we would still go with that idea, but it will be enforced by the guest program and not by revm directly. 

Usage:

- Implement the `Crypto` trait on some type `T`
- Call the `install_crypto` public function with type `T`

Crypto trait is here: https://github.com/bluealloy/revm/blob/df467931c4b1b8b620ff2cb9f62501c7abc3ea03/crates/precompile/src/interface.rs#L70

install_crypto function is here: https://github.com/bluealloy/revm/blob/df467931c4b1b8b620ff2cb9f62501c7abc3ea03/crates/precompile/src/interface.rs#L13

**bridge-bot** 10:25
<kevaundray> Zeth has also recently switched to using upstream `reth-stateless` which includes the optimized `debug_executionWitness` for faster data fetching.

PR here: https://github.com/risc0/zeth/pull/170

The plan is to upstream some of the changes made by R0 into reth, further reducing the diff between the zkEVM specific guest program and the stateless validation function that is maintained by the EL


### 2025-08-01

**bridge-bot** 18:40
<kevaundray> Zeth has also recently switched to using upstream `reth-stateless` which includes the optimized `debug_executionWitness` for faster data fetching.

PR here: https://github.com/risc0/zeth/pull/170

The plan is to upstream some of the changes made by R0 into reth, further reducing the diff between the zkEVM specific guest program and the stateless validation function that is maintained by the EL

**.fjl** 18:54
can we please have a spec for the endpoint


### 2025-08-06

**bridge-bot** 14:45
<unnawut> @asqyzeron Thanks for your early feedback on https://github.com/leanEthereum/leanSpec/pull/5 I'm going to try out the union type for optional fields.

@gr3999 If you could have a look at this PR that'd be great. I think the major points for review are:

1. `VALIDATOR_REGISTRY_LIMIT: 4096` same as zeam's impl

2. `MAX_HISTORICAL_BLOCK_HASHES: 262144` so it's enough for 12 days with 4s slot time

3. The justifications dict becomes a List + Bitlist

4. The rest are minor like `str -> Bytes32`, `int -> uint64`, removing `state.config`, etc.

**bridge-bot** 14:46
<corcoranwill> re: **@L1zkevm_bot**
> <unnawut @asqyzeron Thanks for your early feedback on https://github.com/leanEthereum/leanSpec/pull/5 I'm going to try out the union type for optional fields.

@gr3999 If you could have a look at this PR that'd be great. I think the major points for review are:

1. `VALIDATOR_REGISTRY_LIMIT: 4096` same as zeam's impl

2. `MAX_HISTORICAL_BLOCK_HASHES: 262144` so it's enough for 12 days with 4s slot time

3. The justifications dict becomes a List + Bitlist

4. The rest are minor like `str -> Bytes32`, `int -> uint64`, removing `state.config`, etc.
Hey @pjickling it looks like the new `post-quantum` bot is cross-posting to this channel by mistake...

**bridge-bot** 15:21
<felipe> I think it would make a lot of sense to move some types from `consensus-specs` directly into `ethereum-types`. As I understand it, the `execution-specs` team started out with those types internal to their repo and moved them into a separate repo / dependency as `ethereum-types` so that it can serve the purpose of housing their types. If it makes sense to move the SSZ types over there, and any others, that would be quite a beneficial change to try to centralize a lot of common Ethereum Python spec types which can then be imported as a dep to `consensus-specs`, `leanSpec`, and is already the case for `execution-specs`. This would help quite a bit with the current fragmentation and help centralize for readers / implementers where to add new types and import from for specs. If moving out of current consensus-specs doesn't make sense, then at least have leanSpecs start to use it. 

cc: <@689161464829050960> <@592004585506340885>

**bridge-bot** 17:03
<felipe> There's a tangential conversation for spec / python maintainers on whether we should move some of the `ethereum/py-ssz` types out of there into `ethereum-types` as well. It seems some of the types for the open `leanSpec` PR above could be leveraged from `py-ssz`. They can stay in there, but moving them eventually to `ethereum-types` into an `ssz` module could be ideal  for sharing types across these repos imo. These seem to re-create a lot of common types internally (e.g. uint64 / U64, etc). But we can move this conversation elsewhere (not sure the appropriate channel for this).

**bridge-bot** 17:08
<pjickling> re: **@corcoranwill**
> Hey @pjickling it looks like the new post-quantum bot is cross-posting to this channel by mistake...
sorry about that! Should be fixed now.


### 2025-10-23

**bridge-bot** 08:36
<ladislaus0x> icymi, an update from the L1-zkEVM team on their zkVM benchmarking efforts
https://x.com/ignaciohagopian/status/1981080616352297321


### 2025-12-04

**bridge-bot** 16:43
<Marcin> With regards to zkvm standardization efforts:

@jbruestle, according to https://dev.risczero.com/api/zkvm/zkvm-specification (https://dev.risczero.com/api/zkvm/zkvm-specification) Risc0 implemented 0 "page" as non-accessible to catch null pointer accesses. Do you have any thoughts about null pointer handling in C#, Go or in other languages and the utility of 0 "page" accesses trapping?

@jordibaylina <@718410824711929886> @alex_vlasoff @jbruestle @jpwang , more input is welcome and *needed*: https://github.com/eth-act/zkvm-standards/pull/8#discussion_r2589009097 (https://github.com/eth-act/zkvm-standards/pull/8#discussion_r2589009097)

**bridge-bot** 16:55
<kevaundray> Will reply later today!

More eyes on:

- https://github.com/eth-act/zkvm-standards/pull/9
- https://github.com/eth-act/zkvm-standards/pull/10

Would also be useful

**kevaundray** 17:07
Nimbus-EL

**bridge-bot** 17:37
<jbruestle> re: **@Marcin**
> With regards to zkvm standardization efforts:

@jbruestle, according to https://dev.risczero.com/api/zkvm/zkvm-specification Risc0 implemented 0 "page" as non-accessible to catch null pointer accesses. Do you have any thoughts about null pointer handling in C#, Go or in other languages and the utility of 0 "page" accesses trapping?

@jordibaylina <@718410824711929886> @alex_vlasoff @jbruestle @jpwang , more input is welcome and needed: https://github.com/eth-act/zkvm-standards/pull/8#discussion_r2589009097
Re null pointers, yes, the current R0VM fails to prove (i.e. hard faults) on access to the zero page as a security feature, which would be problematic for say C# code that relies on catching null pointer dereferences and continuing execution in some way.  However, the version of the R0VM currently under development has an MMU that goes to a trap handler on illegal access instead, and so would be able to emulate the C# behavior.  Unclear how other VMs handle the zero page.

**bridge-bot** 18:28
<jpwang> <@427491045308235776> will take a look - could you add the tagged people as reviewers on github as a reminder?

**bridge-bot** 18:45
<chfast> re: **@jbruestle**
> Re null pointers, yes, the current R0VM fails to prove (i.e. hard faults) on access to the zero page as a security feature, which would be problematic for say C# code that relies on catching null pointer dereferences and continuing execution in some way.  However, the version of the R0VM currently under development has an MMU that goes to a trap handler on illegal access instead, and so would be able to emulate the C# behavior.  Unclear how other VMs handle the zero page.
Is the MMU accessible to the guest program?


### 2025-12-08

**bridge-bot** 15:56
<Marcin> @somnergy (https://t.me/somnergy) , does the STF implementation in C++ use the STL? I'm curious if that implementation must link to libstc++ and libc effectively

**bridge-bot** 15:56
<somnergy> re: **@Marcin**
> @somnergy , does the STF implementation in C++ use the STL? I'm curious if that implementation must link to libstc++ and libc effectively
Yeah, but there are caveats

**bridge-bot** 16:03
<Marcin> re: **@somnergy**
> Yeah, but there are caveats
could you please elaborate on that?

**bridge-bot** 16:05
<Marcin> more context: I'm wondering if https://github.com/eth-act/zkvm-standards should cover the subject of libc support. More specifically whether some minimal libc implementation should be supported by zkVMs and their toolchains

**bridge-bot** 16:05
<somnergy> On what, caveats? Careful with things that try to use OS calls. Provide an sbrk implementation, if necessary. Hook into the target host's memory allocator if available

**bridge-bot** 16:07
<somnergy> re: **@Marcin**
> more context: I'm wondering if https://github.com/eth-act/zkvm-standards should cover the subject of libc support. More specifically whether some minimal libc implementation should be supported by zkVMs and their toolchains
Well, from my perspective it doesn't matter. More features = more bugs and security holes. It may be up to the prover SDK to provide if they want to. But it's a minor thing that one can adjust to - writing for thr baremetal

**bridge-bot** 16:08
<Marcin> > But it's a minor thing that one can adjust to - writing for thr baremetal

I think that the goal is that the code is portable without the need for any glue code

**bridge-bot** 16:10
<chfast> re: **@Marcin**
> > But it's a minor thing that one can adjust to - writing for thr baremetal

I think that the goal is that the code is portable without the need for any glue code
Do you consider libc to be a glue code?

**bridge-bot** 16:12
<Marcin> re: **@chfast**
> Do you consider libc to be a glue code?
Not really. What I meant is if there is a STF implementation in C++ that uses STL then zkVM's vendor toolchain should provide a pretty standard implementation of libstdc++ and libc. Put it differently: there should be need for zkVM _specific code_

**bridge-bot** 16:12
<somnergy> re: **@Marcin**
> > But it's a minor thing that one can adjust to - writing for thr baremetal

I think that the goal is that the code is portable without the need for any glue code
Writing targetted code is fairly common. And incompatibilities are due to various reasons. I think the prover SDK is upstream and I am trying to target that with my implementation of the Ethereum protocol? Is it easy? No!

**bridge-bot** 16:16
<somnergy> re: **@Marcin**
> Not really. What I meant is if there is a STF implementation in C++ that uses STL then zkVM's vendor toolchain should provide a pretty standard implementation of libstdc++ and libc. Put it differently: there should be need for zkVM specific code
There would always be target specific code when it's to be running at optimum speed, i think.

**bridge-bot** 16:16
<somnergy> But if libc is provided, it maybe makes my life 0.5% easier, but I would also want to go back in time and have the Prover SDK's document better, and not just stick to rust/reth/revm - not my call though

**bridge-bot** 16:18
<somnergy> (Sorry for the massacre of English language there)

**bridge-bot** 16:18
<Marcin> > There would always be target specific code when it's to be running at optimum speed

https://github.com/eth-act/zkvm-standards/tree/main/standards/c-interface-accelerators

Here is a future standard for accelerator / precompiles to make things happen at optimal speed. zkVMs would implement these C function and clients would use them

**bridge-bot** 16:18
<chfast> re: **@Marcin**
> Not really. What I meant is if there is a STF implementation in C++ that uses STL then zkVM's vendor toolchain should provide a pretty standard implementation of libstdc++ and libc. Put it differently: there should be need for zkVM specific code
They are already doing so by using the riscv toolchain for C/C++.

The versions and implementations of C++ and C standard libraries don't matter because you can always link them statically. What matters is if a zkVM diverges from the riscv embedded/baremetal standards.

E.g. syscall for write on riscv is 64, but in some zkVMs it is 1. So the standard output doesn't work if you pick off-the-shelf libc implementation.

**bridge-bot** 16:21
<Marcin> <@425274498732916736> , the target would be `riscv64im-unknown-none-elf` according to https://github.com/eth-act/zkvm-standards/blob/main/standards/riscv-target/target.md. Syscalls won't be use to perform side effects I think

**bridge-bot** 16:22
<somnergy> re: **@Marcin**
> > There would always be target specific code when it's to be running at optimum speed

https://github.com/eth-act/zkvm-standards/tree/main/standards/c-interface-accelerators

Here is a future standard for accelerator / precompiles to make things happen at optimal speed. zkVMs would implement these C function and clients would use them
It's not a necessity, but a good to have. Good haves go a long way tho.
I also don't use the "provided" toolchain, for example - as it's outdated. I would want to reserve my choice of writing my own memory allocator for each of the provers I am interacting with - for every last drip of performance

**bridge-bot** 16:23
<chfast> re: **@Marcin**
> <@425274498732916736> , the target would be riscv64im-unknown-none-elf according to https://github.com/eth-act/zkvm-standards/blob/main/standards/riscv-target/target.md. Syscalls won't be use to perform side effects I think
I guess you have to convince zkVMs first...

**bridge-bot** 16:25
<Marcin> > I would want to reserve my choice of writing my own memory allocator for each of the provers I am interacting with - for every last drip of performance

Then you have to be aware of the memory layout for each zkVM you target. Is my understanding accurate?

**bridge-bot** 16:26
<somnergy> re: **@Marcin**
> > I would want to reserve my choice of writing my own memory allocator for each of the provers I am interacting with - for every last drip of performance

Then you have to be aware of the memory layout for each zkVM you target. Is my understanding accurate?
Yeah

**bridge-bot** 16:27
<Marcin> Well, then I'd say that one of the advantages of libc is that it abstracts over it. If you want to access heap you just use malloc that in combination with the vendor provided linker scripts abstracts over memory.

**bridge-bot** 16:29
<Marcin> That's why I'd stipulate that every toolchain should provide linker script and libc implementation that provides working malloc (even if that's vanilla gcc/clang) and put that into https://github.com/eth-act/zkvm-standards

**bridge-bot** 16:29
<Marcin> what's your take on that idea?

**bridge-bot** 16:31
<chfast> re: **@Marcin**
> > There would always be target specific code when it's to be running at optimum speed

https://github.com/eth-act/zkvm-standards/tree/main/standards/c-interface-accelerators

Here is a future standard for accelerator / precompiles to make things happen at optimal speed. zkVMs would implement these C function and clients would use them
I've reviewed this previously and I don't think this design is good. It moves the burden of EVM precompiles from the EVM implementation to zkVM implementation. EVM implementations have a decade of experience dealing for badly specified precompiles. zkVM don't. From what I've seen so far, the current zkVM high-level accelerators are full of bugs and they usually work only in optimistic cases.

**bridge-bot** 16:38
<somnergy> So, the message is, yes zkvm's should provide something + a ton of documentation. A minimal libc can be put into standards. But if it's not good, we'll not care about it much. So a standard compliant implementation is something that nobody uses - what's the point then?
So, standards should be minimal. And libc API is higher level, so it should be optional. I would have the teams focus on stability and speed (which they already are)

**bridge-bot** 16:38
<Marcin> I think that precompile implementation must be on the side of zkVM because that's the only way to efficiently prove them. Otherwise precompiles would have to be emulated in "software".

> From what I've seen so far, the current zkVM high-level accelerators are full of bugs and they usually work only in optimistic cases.

That's why the standard is needed so that zkVMs conform to it :)

**bridge-bot** 16:40
<somnergy> re: **@Marcin**
> I think that precompile implementation must be on the side of zkVM because that's the only way to efficiently prove them. Otherwise precompiles would have to be emulated in "software".

> From what I've seen so far, the current zkVM high-level accelerators are full of bugs and they usually work only in optimistic cases.

That's why the standard is needed so that zkVMs conform to it :)
Hypothetically, there may be a way to JIT it, or use each client's implementation natively as the hook. Idk, it could go in many directions.

**bridge-bot** 16:42
<Marcin> AOT is usually faster than JIT that's why I couldn't justify JIT that happens as part of zkVM guest program.

**bridge-bot** 16:43
<Marcin> >  each client's implementation natively as the hook

Exactly, the proposed C precompile interface is a kind of a hook

**bridge-bot** 16:44
<Marcin> that hook must be provided by a zkVM

**bridge-bot** 16:46
<somnergy> re: **@Marcin**
> >  each client's implementation natively as the hook

Exactly, the proposed C precompile interface is a kind of a hook
It's an extern interface. And I agree if ZKVM's are providing custom circuits for cryptographic primitives there should be a standard (maybe even more minimal). 

As <@425274498732916736> said, if it's buggy at a higher level, for some reason, then might as well not do it.
But let's say the difference when not using the provided hook for Zilkworm is 10%, and with say [xyz]_eth is 200% - that is wholly dependent, and it moves the compulsion to the zkvm team to test and maintain it - a huge and risky ask

**bridge-bot** 16:50
<somnergy> If there is something that goes grossly against the spirit of "you shouldn't have to use glue code" or "write once, run everywhere" - it's this set of syscalls c-header. If you use a hook that uses an alternative execution path, then you can no longer claim to be the same implementation, in principle. So, yeah, we compile well, we glue it, and we optimize it - that is a balanced way forward. My hunch : the c-header would evolve a lot.
But libc is welcome.

**bridge-bot** 19:51
<kevaundray> re: **@chfast**
> I've reviewed this previously and I don't think this design is good. It moves the burden of EVM precompiles from the EVM implementation to zkVM implementation. EVM implementations have a decade of experience dealing for badly specified precompiles. zkVM don't. From what I've seen so far, the current zkVM high-level accelerators are full of bugs and they usually work only in optimistic cases.
Do you have examples of bugs you've found and cases where they've only worked in optimistic cases?

The accelerators usually have two components:

- The part written in pure Rust/C/C++ code
- The part that calls the zkVM specific circuit

I'd be interested in also knowing which of these you've found bugs in

-------

Not sure I understand the JIT approach -- how would this work concretely?

**developeruche** 20:23
Optional Proofs Implementation Prysm


### 2025-12-09

**bridge-bot** 09:23
<chfast> re: **@kevaundray**
> Do you have examples of bugs you've found and cases where they've only worked in optimistic cases?

The accelerators usually have two components:

- The part written in pure Rust/C/C++ code
- The part that calls the zkVM specific circuit

I'd be interested in also knowing which of these you've found bugs in

-------

Not sure I understand the JIT approach -- how would this work concretely?
The `syscall_secp256k1_decompress` in SP1 panics if the input cannot be decompressed (specifically, if it cannot compute the sqrt). This happens in the Rust code.

This makes this accelerator useless for the implementation of the ecrecover.

**bridge-bot** 09:33
<chfast> For the ECC we prefer to use the Fp / Fp2 accelerators. Even the point addition accelerators have their own quirks so it feels safer not to use these.

It is also much easier to integrate the low level accelerators. E.g. for the whole BLS suite of precompiles we had to just change ~6 places where we call Fp / Fp2 accelerators. We we can use "our" code for all the rest (point operations, pairing checks, kzg proof verification).

This feels much better than asking all zkVMs to "implement" all EVM precompiles.

So I see the boundary as this: if there is a need to create a dedicated circuit for some operation, make it an accelerator. If then you need to combine multiple circuits to implement specified EVM precompile with a Rust code, better leave this part to us.

**bridge-bot** 11:38
<kevaundray> re: **@chfast**
> The syscall_secp256k1_decompress in SP1 panics if the input cannot be decompressed (specifically, if it cannot compute the sqrt). This happens in the Rust code.

This makes this accelerator useless for the implementation of the ecrecover.
Ah right, I think this can be changed and tested — one way of viewing these accelerators is that they are an alternative library for the underlying cryptography used in the zkVM precompile that are efficient for a particular cpu, so they would just need to be tested and fuzzed in the same way

**bridge-bot** 11:44
<kevaundray> re: **@chfast**
> For the ECC we prefer to use the Fp / Fp2 accelerators. Even the point addition accelerators have their own quirks so it feels safer not to use these.

It is also much easier to integrate the low level accelerators. E.g. for the whole BLS suite of precompiles we had to just change ~6 places where we call Fp / Fp2 accelerators. We we can use "our" code for all the rest (point operations, pairing checks, kzg proof verification).

This feels much better than asking all zkVMs to "implement" all EVM precompiles.

So I see the boundary as this: if there is a need to create a dedicated circuit for some operation, make it an accelerator. If then you need to combine multiple circuits to implement specified EVM precompile with a Rust code, better leave this part to us.
This was something we briefly explored a few months ago, I think this works for certain zkVMs like risc0 who implement “bigint” as one of the zkVM precompiles vs others who have seen benefit in implementing the “full” cryptographic operation.

Did you benchmark the difference between using Fp/Fp2 accelerators vs using the full BLS precompile/ecc precompile?

**bridge-bot** 13:40
<chfast> re: **@kevaundray**
> This was something we briefly explored a few months ago, I think this works for certain zkVMs like risc0 who implement “bigint” as one of the zkVM precompiles vs others who have seen benefit in implementing the “full” cryptographic operation.

Did you benchmark the difference between using Fp/Fp2 accelerators vs using the full BLS precompile/ecc precompile?
No I didn't. They only comparison you can do is Fp vs point addition. SP1 doesn't provide any higher level precompiles so having just basic point addition is not big help. It is not worth investigating unless we see outstanding Mainnet blocks with BN254 ecmul.

BLS are totally unused on Mainnet. Nice that we've shipped a feature two forks ago nobody wanted and now every zkVM has to implement :)

**bridge-bot** 16:24
<tamirhemo> re: **@chfast**
> The syscall_secp256k1_decompress in SP1 panics if the input cannot be decompressed (specifically, if it cannot compute the sqrt). This happens in the Rust code.

This makes this accelerator useless for the implementation of the ecrecover.
Just to note that this is fixed and no longer the case

**bridge-bot** 16:27
<tamirhemo> re: **@tamirhemo**
> Just to note that this is fixed and no longer the case
To be more precise we deprecated that AIR for an alternative patch that really just computes the square root as a hint

**bridge-bot** 16:28
<tamirhemo> re: **@kevaundray**
> This was something we briefly explored a few months ago, I think this works for certain zkVMs like risc0 who implement “bigint” as one of the zkVM precompiles vs others who have seen benefit in implementing the “full” cryptographic operation.

Did you benchmark the difference between using Fp/Fp2 accelerators vs using the full BLS precompile/ecc precompile?
The EC precompiles were quite useful to reduce trace area dramatically and not have to pay a lot of VM overhead for them for moving memory around. In hindsight I think the ideal version would be something like projective addition perhaps, but the current versions are good enough for now. It is true that there are corner cases that need to be handled and indeed they are

**bridge-bot** 16:29
<tamirhemo> I also know some people only patch the Fp ops which is a good solution too

**bridge-bot** 16:36
<somnergy> re: **@chfast**
> The syscall_secp256k1_decompress in SP1 panics if the input cannot be decompressed (specifically, if it cannot compute the sqrt). This happens in the Rust code.

This makes this accelerator useless for the implementation of the ecrecover.
Also, to add to here, we did change the approach to decompress/sqrt and the performance hit isn't significant. This is by making use of some syscall_bigint's and could be further optimized. But if the bug is fixed, it's a great thing too.

**kevaundray** 19:36
zkboost


### 2025-12-10

**bridge-bot** 12:22
<marcinbugaj> Let's continue the discussion about zkVM IO interface: https://github.com/eth-act/zkvm-standards/pull/8#issuecomment-3636807553


### 2025-12-16

**bridge-bot** 11:25
<marcinbugaj> I think we could arrive at some conclusions in the standardization PRs. Please speak up in:
- https://github.com/eth-act/zkvm-standards/pull/10
- https://github.com/eth-act/zkvm-standards/pull/9
- https://github.com/eth-act/zkvm-standards/pull/8


### 2025-12-17

**jsign** 14:33
hey, we published part 1 of a series reg repricings for block proving: https://zkevm.ethereum.foundation/blog/repricings-for-block-proving-part-1


### 2025-12-18

**bridge-bot** 14:24
<kevaundray> Posting the link mentioned in the ACDE call: https://github.com/eth-act/planning/pull/1

We now have a discord channel for protocol related discussions in the eth r&d discord; so EL/CL/hardfork discussions will happen in that channel.

If you are not yet in the eth r&d discord, you can use this link to join: https://discord.gg/SSN5Z4qwza


### 2026-01-14

**codygunton** 14:59
Hi all, I just published a blog post that breaks down the question of security of ZKEVMs into (many!) sub-issues. Excited to work with all of you on this in 2026 🙂 
https://zkevm.ethereum.foundation/blog/zkevm-security-overview

**bridge-bot** 15:33
<marcinbugaj> Regarding unaligned accesses:

The RISC-V specification leaves unaligned memory access behavior 
EEI-dependent(https://docs.riscv.org/reference/isa/_attachments/riscv-unprivileged.pdf, page 54). Historically, possible behaviors used in practice in various hardware implementations include:
1. Raise an exception/trap - requires the zkVM to implement an exception handling mechanism that transfers control from the faulting instruction to a registered handler. Most zkVMs have been reluctant to introduce such complexity.
2. Support in hardware - handle unaligned accesses transparently, possibly without much a performance penalty if unaligned accesses are rare
3. Undefined behavior - may return garbage data or silently perform an aligned access by masking the lower address bits (e.g., clearing the last two bits for word accesses, as seen in older ARMv7-M processors).

For zkVMs, I recommend one of two approaches:
- Support unaligned accesses in hardware - handle them correctly 
and transparently within the VM.

- Make unaligned accesses unprovable - ensure that execution traces involving unaligned accesses either fail to generate a proof or produce proofs that fail verification.

Avoid undefined behavior (such as silently rounding addresses to 
aligned boundaries), as this can introduce subtle security vulnerabilities. Programs may appear to work while actually accessing incorrect memory locations, leading to exploitable conditions that are difficult to detect and debug.

**bridge-bot** 21:16
<ben_a_adams> re: **@marcinbugaj**
> Regarding unaligned accesses:

The RISC-V specification leaves unaligned memory access behavior 
EEI-dependent(https://docs.riscv.org/reference/isa/_attachments/riscv-unprivileged.pdf, page 54). Historically, possible behaviors used in practice in various hardware implementations include:
1. Raise an exception/trap - requires the zkVM to implement an exception handling mechanism that transfers control from the faulting instruction to a registered handler. Most zkVMs have been reluctant to introduce such complexity.
2. Support in hardware - handle unaligned accesses transparently, possibly without much a performance penalty if unaligned accesses are rare
3. Undefined behavior - may return garbage data or silently perform an aligned access by masking the lower address bits (e.g., clearing the last two bits for word accesses, as seen in older ARMv7-M processors).

For zkVMs, I recommend one of two approaches:
- Support unaligned accesses in hardware - handle them correctly 
and transparently within the VM.

- Make unaligned accesses unprovable - ensure that execution traces involving unaligned accesses either fail to generate a proof or produce proofs that fail verification.

Avoid undefined behavior (such as silently rounding addresses to 
aligned boundaries), as this can introduce subtle security vulnerabilities. Programs may appear to work while actually accessing incorrect memory locations, leading to exploitable conditions that are difficult to detect and debug.
I'd recommend:

> Support unaligned accesses in hardware - handle them correctly and transparently within the VM.

Or will make push2-push32 opcodes very complicated and only for RiscV (as x64 and Arm happily are unaligned, and the code section that the push data comes from is not aligned for these opcodes)

**bridge-bot** 21:21
<ben_a_adams> Undefined behaviour would be bad :(


### 2026-01-15

**bridge-bot** 13:29
<chfast> re: **@ben_a_adams**
> I'd recommend:

> Support unaligned accesses in hardware - handle them correctly and transparently within the VM.

Or will make push2-push32 opcodes very complicated and only for RiscV (as x64 and Arm happily are unaligned, and the code section that the push data comes from is not aligned for these opcodes)
What do you mean by "very complicated" exactly? (honest question)

To my understanding, implementation of these opcodes may require more instructions, but this is a compiler job, unless you want to implement these in assembly yourself.

In the end there is either more instructions in the guest program, or zkVMs support unaligned memory access with execution time penalty.

Even now there is a penalty of access addresses not aligned to some zkVM specific value (4? 8?).

**bridge-bot** 17:08
<amvlasov> Spec allows unrecoverable trap (from the program perspective - it control was not returned as it was terminated), so just provable trap (== unsatisfiable constraint) is enough

**bridge-bot** 17:09
<amvlasov> For pushX - it's memcopy + change of endianess, and it doesn't really show up in flamegraphs (much less so than even dup/swap in practice)

**bridge-bot** 19:31
<ben_a_adams> re: **@chfast**
> What do you mean by "very complicated" exactly? (honest question)

To my understanding, implementation of these opcodes may require more instructions, but this is a compiler job, unless you want to implement these in assembly yourself.

In the end there is either more instructions in the guest program, or zkVMs support unaligned memory access with execution time penalty.

Even now there is a penalty of access addresses not aligned to some zkVM specific value (4? 8?).
I just mean practically what's executed; do you read a single ulong or do you do negation on address a bunch of  bitshifts and ors (in riscv 12 instructions to 22; maybe a branch)

**bridge-bot** 19:35
<ben_a_adams> If its unaligned reads is compiled in then the zkVM _has_ to execute it; if the zkVM "supports" unaligned reads then the VM can always come up with more optimal ways over time (i.e. do you want your hands tied into something forever inefficient?)

**bridge-bot** 19:50
<chfast> Ok, I get it. But this is quite different topic. The original motivation was: Go doesn't work on rv32im because it uses unaligned access. So the main reason is: Go doesn't know what's doing, let's fix it in zkVM.

In terms of code efficiency, yes, maybe adding this extension will benefit performance long-term (zk figures out how to do it better). But also, the list of requests will probably never end.

I can very much argue that we should also include the B (bit manipulation) extension because EVM desperately needs the bswap instruction.

Oh, and the Cryptography Extension obviously.

**bridge-bot** 19:52
<ben_a_adams> Most important thing though is to specify which way (read or fail); undefined or junk reads would be a bad route

**bridge-bot** 20:59
<marcinbugaj> <@316280621783580673> , thanks for pointing this out! EVM execution inside of RISCV zvkVM would benefit significantly from unaligned access support - the PUSH2-PUSH32 opcodes pulling immediate data from non-aligned bytecode positions would otherwise require complex decomposition into multiple aligned loads with masking/shifting operations. This is yet another strong argument for supporting unaligned loads and stores in the hardware.

@chfast, thanks for the context, Paweł. To clarify: Go should not be emitting unaligned accesses in theory. The issue is that historically there have been bugs in the Go RISCV backend, and unaligned access behavior doesn't appear to be well-tested in the compiler. The status with the C# compiler and unaligned accesses is similarly unclear.

The original motivation wasn't "let's add features to accommodate compiler bugs" - it was about hardening the software stack and reducing the attack surface. When compilers have bugs or sloppy software makes assumptions, having undefined behavior (like silently masking address bits) creates security vulnerabilities that are extremely difficult to detect and debug. And aborting execution on unaligned accesses is also problematic because it can render Ethereum blocks unprovable. I've heard the proposal of testing zkVM client programs with millions of Ethereum blocks and watching for unaligned accesses, but I'm not entirely sold on that argument as a sufficient safeguard.

Supporting unaligned accesses is quite different from requests for the B or Cryptography extensions:
- no new instructions required - the existing load/store instructions would simply handle unaligned accesses
- no proving penalty for aligned accesses - zkVMs can implement this such that aligned accesses (the common case) maintain their current low cost, while only unaligned accesses trigger more complex cryptographic constraints (to be confirmed with zkVM companies)
- crypto <clipped message>

**bridge-bot** 21:47
<amvlasov> Go doesn’t work with 32im because there is no such backend. But Go does not issue unaligned loads on 64im (and on x86/arm64 they are only result of very special optimizations for specific loading patterns)

**bridge-bot** 21:48
<amvlasov> There is no sufficient control on feature flags for Go’s backend, while for LLVM based compilers one can decide whether to allow or not to issue unaligned loads by choosing feature flag. Most likely same is valid for C#


### 2026-01-16

**bridge-bot** 09:43
<marcinbugaj> However, even with proper feature flags set, developers can still write code that triggers unaligned accesses in all these languages, and the compiler can't do anything about it. For example:

- Casting a char* or uint8_t* to a uint32_t* and dereferencing it (C/C++)
- Using Unsafe.Read<T>() or pointer arithmetic in unsafe contexts (C#)
- Using unsafe.Pointer conversions and dereferencing (Go)

These are perfectly valid operations in the language - the compiler has no way to know at compile time whether the resulting pointer will be aligned or not, as it depends on runtime values. Feature flags control whether the compiler _itself_ generates unaligned accesses for normal operations, but they can't prevent developers from writing code that causes them.

**kevaundray** 11:20
Those unaligned accesses would be UB no?

**bridge-bot** 11:21
<ben_a_adams> re: **@marcinbugaj**
> However, even with proper feature flags set, developers can still write code that triggers unaligned accesses in all these languages, and the compiler can't do anything about it. For example:

- Casting a char* or uint8_t* to a uint32_t* and dereferencing it (C/C++)
- Using Unsafe.Read<T>() or pointer arithmetic in unsafe contexts (C#)
- Using unsafe.Pointer conversions and dereferencing (Go)

These are perfectly valid operations in the language - the compiler has no way to know at compile time whether the resulting pointer will be aligned or not, as it depends on runtime values. Feature flags control whether the compiler itself generates unaligned accesses for normal operations, but they can't prevent developers from writing code that causes them.
Which also applies if smart contracts are written in native Risc-V (i.e. we could maybe constrain the EVMs; but would need heavy testing, but if contracts are opened to native RISC-V in future then its a much larger eco-system and languages to try and constrain, audit etc)

**kevaundray** 11:22
ie if you want to do unaligned accesses that’s not UB, you’d need to use safe APIs, like Unsafe.ReadUnaligned in C#

**bridge-bot** 11:22
<ben_a_adams> re: **@L1zkevm_bot**
> <kevaundray> [reply]: Those unaligned accesses would be UB no?
Only undefined if cpu is undefined; so x64 and modern arm is defined and correct (as both support unaligned reads)

**kevaundray** 11:24
I think UB is orthogonal to what the hardware can do, ie if it’s undefined then the compiler can apply optimizations that assume pointers are aligned which may break with misaligned pointers

**kevaundray** 11:26
For x86-64, if Unsafe.ReadUnaligned is used or std::ptr::read_unaligned in rust, then the compiler will emit unaligned loads on x86 because it knows that the cpu supports i

**bridge-bot** 11:26
<ben_a_adams> re: **@L1zkevm_bot**
> <kevaundray> I think UB is orthogonal to what the hardware can do, ie if it’s undefined then the compiler can apply optimizations that assume pointers are aligned which may break with misaligned pointers
Ok, but if say native riscv contracts are supported in future; do you want to also check and specify the language and compilers that can be used and are assured to "do the right thing"?

**kevaundray** 11:33
I think all/most languages have the same approach for unaligned pointers, ie that you need to go through some sort of safe API for it to not be UB.

One thing to maybe note is that Zicclsm doesn’t force the compiler to emit unaligned loads, it’s mainly a hint to the compiler that the compiler can choose to ignore (though generally for x86 from godbolt, it always emits them)

**kevaundray** 11:33
Generally I would probably not make decisions on the “replacing the evm” idea based on this since it’s so far out relatively speaking

**bridge-bot** 11:40
<amvlasov> There is a huge difference between risc-v native smart contracts and their security model (and many other aspects). And in short - they have very little sense. For EVM being an isolation layer it just must not have UB inside of itself

**bridge-bot** 11:43
<ben_a_adams> re: **@amvlasov**
> There is a huge difference between risc-v native smart contracts and their security model (and many other aspects). And in short - they have very little sense. For EVM being an isolation layer it just must not have UB inside of itself
Am mostly highlighting are the zkVM only for the scope of Evm implementations (which can be constrained) or are they also for wider execution?

**bridge-bot** 11:51
<amvlasov> Provers have assumptions about code and execution models. Running external dynamic untrusted bytecode just requires different prover implementation with different tradeoffs, and there is no such practical need at the moment. In any case native bytecode being the distribution format is not a good idea

**bridge-bot** 11:54
<chfast> re: **@marcinbugaj**
> However, even with proper feature flags set, developers can still write code that triggers unaligned accesses in all these languages, and the compiler can't do anything about it. For example:

- Casting a char* or uint8_t* to a uint32_t* and dereferencing it (C/C++)
- Using Unsafe.Read<T>() or pointer arithmetic in unsafe contexts (C#)
- Using unsafe.Pointer conversions and dereferencing (Go)

These are perfectly valid operations in the language - the compiler has no way to know at compile time whether the resulting pointer will be aligned or not, as it depends on runtime values. Feature flags control whether the compiler itself generates unaligned accesses for normal operations, but they can't prevent developers from writing code that causes them.
This is invalid C/C++ (although the syntax is valid). You will not fix unsafe language by making some pieces of the underlying architecture "less undefined".

Similarly, dereferencing invalid pointer is UB. riscv cannot fix this. If we wanted we had to choose "safe" architecture (e.g. wasm).

**bridge-bot** 11:54
<ben_a_adams> Ok, regardless of what is decided. I think its important to define outcome

Either fault or read correctly; undefined or fill junk would be problematic (silent fail)

**bridge-bot** 11:56
<chfast> re: **@ben_a_adams**
> Only undefined if cpu is undefined; so x64 and modern arm is defined and correct (as both support unaligned reads)
This is not how UB works on the language level. If something is UB on the language level it is strong signal to the compiler that some conditions cannot happen and it may modify the semantic of the program accordingly. Making it not UB in the architecture fixes nothing.

**bridge-bot** 11:58
<ben_a_adams> re: **@chfast**
> This is not how UB works on the language level. If something is UB on the language level it is strong signal to the compiler that some conditions cannot happen and it may modify the semantic of the program accordingly. Making it not UB in the architecture fixes nothing.
then is defined behaviour :P

**bridge-bot** 12:00
<chfast> re: **@ben_a_adams**
> then is defined behaviour :P
Don't waste my time on jokes.

**bridge-bot** 12:01
<amvlasov> Kev had a good phrasing that it's compiler's work to decide what instructions to emit. Dereferencing an unaligned pointer (and in some languages - even creating it) is UB already - so compiler can always assume that pointers are aligned and blindly emit instructions that require alignment. There are other code sequences where compiler will benefit from unaligned loads by themselves, without any pointers involved. E.g. one compiler can decide to copy (u32, u32) tuple (size 8, alignment 4) using single 64-bit load/store on x64/arm64, but will do two 32-bit load/stores on risc-v/mips/other

**bridge-bot** 12:02
<amvlasov> But still, (u32, u32) copy is fully defined, and compiler may or may not benefit from hardware capabilities. Some compilers allow easier control of such behavior (LLVM based ones for risc-v usually have a flag), and other just do not

**bridge-bot** 12:04
<chfast> On the practical side: it is easy to detect unaligned access in zkVM during execution?. They are interpreters in the end?

**bridge-bot** 12:04
<amvlasov> So the only problem is code that is already(!) UB, but will by coincidence work on x86/arm/some QEMU with rich OS

**bridge-bot** 12:05
<amvlasov> In our prover we prove that all accesses are aligned for corresponding instructions, so hitting e.g. unaligned u32 load is unprovable program, but it mainly indicated that program is invalid by itself, so relying on it is not a thing anyone wants

**bridge-bot** 12:05
<mratsim> re: **@chfast**
> On the practical side: it is easy to detect unaligned access in zkVM during execution?. They are interpreters in the end?
For speed we'll likely want JIT

**bridge-bot** 12:06
<mratsim> but during jitting it's just an `and` mask to check for alignment before emitting the instruction

**bridge-bot** 12:07
<chfast> re: **@mratsim**
> For speed we'll likely want JIT
Don't you need "the trace" anyway?

**bridge-bot** 12:10
<ben_a_adams> re: **@amvlasov**
> In our prover we prove that all accesses are aligned for corresponding instructions, so hitting e.g. unaligned u32 load is unprovable program, but it mainly indicated that program is invalid by itself, so relying on it is not a thing anyone wants
PUSH32 for example could degrade to 32 single byte reads as no alignment can be guaranteed? (i.e. not even int alignment as is from a random byte offset in the code data)

**bridge-bot** 12:14
<chfast> re: **@ben_a_adams**
> PUSH32 for example could degrade to 32 single byte reads as no alignment can be guaranteed? (i.e. not even int alignment as is from a random byte offset in the code data)
Potentially/likely. But riscv is for simplicity, not performance (now I'm joking, sorry).

**bridge-bot** 12:14
<ben_a_adams> Ok :)

Though tbf bad example; would likely read to alignment then do aligned reads, but other PUSH opcodes more problematic

**bridge-bot** 12:25
<ben_a_adams> re: **@amvlasov**
> In our prover we prove that all accesses are aligned for corresponding instructions, so hitting e.g. unaligned u32 load is unprovable program, but it mainly indicated that program is invalid by itself, so relying on it is not a thing anyone wants
My main concern would be seeming right at "deployment" and then failing at some point in future when live

If it would fail at deployment as unprovable that's all good vs a block being unprovable as it takes a new code path

and maybe that's on the Evms to audit their code base; and their dependencies for any unaligned accesses (though that seems more human failable)

**bridge-bot** 12:29
<amvlasov> PushX is memcopy + endianess swap (memcopy doesn’t require by bytes)

**bridge-bot** 12:43
<ben_a_adams> re: **@amvlasov**
> PushX is memcopy + endianess swap (memcopy doesn’t require by bytes)
just memcopy might be an assumption https://github.com/bluealloy/revm/blob/ecd3fc5a594eae6b0ace46ed4861f310c697361a/crates/interpreter/src/interpreter/stack.rs#L324-L390

**bridge-bot** 13:28
<marcinbugaj> Which brings me to the initial point: why don't we accept unaligned accesses if they're cheap to implement (definitely cheaper than some precompiles/accelerators) and can save us a lot of headache?

**kevaundray** 14:28
@ben @marcin 

Failing at deployment was also my main concern, though I'm no longer completely convinced because there would be two ways to try and emit an unaligned load:

1) Via UB ie `std::ptr::read` or `Unsafe.Read` in c#
2) Via safe APIs like `std:ptr::read_unaligned` or `Unsafe.ReadUnaligned`

For (1), this would be UB so it's a bug in the code irrespective of whether the target is zkVMs or x86. It may just be luck that it works for that particular program version and that particular compiler or compiler version, but its not guaranteed that it should produce correct machine code.

Given that's the case, I'd lean towards this being something that ideally is caught by audits, UBSan or whatever tools are available.

For (2), this is valid user code and the compiler would decide whether it emits unaligned loads or not; so just because code has `std::ptr::read_unaligned` would not imply that the machine code being emitted would have unaligned loads. For x86, it seems to always be the case since the compiler knows that x86 supports (fast?) unaligned loads. For RISC-V, I don't think the compiler would ever opt to emit them unless there was a guarantee that it would be supported right?

**kevaundray** 14:30
Just trying to understand and document the rationale for why we would want it, ie what case(or possibly lack thereof) we are protecting against

**kevaundray** 14:33
On RISC-V in the EVM, offchain labs also published an article a while back where they nicely distinguish between the ISA being used for zkEVM proofs(pISA) and the ISA being used for the EVM (dISA) -- and the fact that they don't necessarily need to be the same.

Reference: https://ethresear.ch/t/why-risc-v-is-not-a-good-choice-for-an-l1-delivery-isa-and-why-wasm-is-a-better-one/23491

**bridge-bot** 15:42
<amvlasov> re: **@ben_a_adams**
> just memcopy might be an assumption https://github.com/bluealloy/revm/blob/ecd3fc5a594eae6b0ace46ed4861f310c697361a/crates/interpreter/src/interpreter/stack.rs#L324-L390
U64::from_be_bytes in memory, the rest is safe by itself


### 2026-01-19

**jsign** 14:32
hey, we published part 2 of the repricing blog post series: https://zkevm.ethereum.foundation/blog/repricings-for-block-proving-part-2

**bridge-bot** 14:42
<marcinbugaj> <@427491045308235776> , in hackmd you asked for an example of production code that is not UB and that leads to unaligned accesses. Here is a "kind of" instance of that:

The Linux kernel uses unaligned accesses deliberately for speed, especially in data-processing paths. It provides safe accessors which emit code leading to unaligned accesses (get_unaligned, put_unaligned) and conditionally enables fast paths when the CPU supports it efficiently (CONFIG_HAVE_EFFICIENT_UNALIGNED_ACCESS). Examples (among many in the kernel):
- https://github.com/torvalds/linux/blob/24d479d26b25bce5faea3ddd9fa8f3a6c3129ea7/include/crypto/utils.h#L18
- https://github.com/torvalds/linux/blob/24d479d26b25bce5faea3ddd9fa8f3a6c3129ea7/lib/lzo/lzo1x_compress.c#L66

That code leverages the fact that some architectures (x86_64, aarch64, some RV64 platforms) support unaligned accesses. The provided links show C code that leads to unaligned accesses (despite the fact that language spec calls it UB).

**bridge-bot** 14:43
<marcinbugaj> BTW Here is an unsolved Rust bug for RISCV64 that leads to unaligned accesses: https://github.com/rust-lang/rust/issues/145769

**bridge-bot** 14:47
<justindrake> re: **@marcinbugaj**
> BTW Here is an unsolved Rust bug for RISCV64 that leads to unaligned accesses: https://github.com/rust-lang/rust/issues/145769
When do you think we'll have a flavour of RISC-V as a Rust tier 1?

**bridge-bot** 14:48
<marcinbugaj> On the performance implications of not supporting unaligned accesses.

https://rust.godbolt.org/z/6W7GcGvbd/ shows u64 deserialization from unaligned buffer (common in deserialization frameworks). A simple function that deserializes a u64 from a byte slice of unknown alignment explodes into many instructions (loads, shifts, ORs) when targeting a strict architecture. In contrast, on aarch64 https://rust.godbolt.org/z/8r4fxGTPr (which handles unaligned accesses), it often compiles to just one or two efficient load instructions. This directly impacts parsing performance and will impact EVM emulation.

Interesting publication on unaligned accesses and performance: "Misaligned memory loads penalties in RISC-V Microcontrollers": https://reddi.unlam.edu.ar/index.php/ReDDi/article/download/177/332?inline=1 . That raises an important question what would be the cost of supporting unaligned accesses in zkVMs.

**bridge-bot** 15:08
<marcinbugaj> re: **@justindrake**
> When do you think we'll have a flavour of RISC-V as a Rust tier 1?
I think it's hard to tell unless the EF can devote some resources to work on Rust compiler for the desired platform.

**bridge-bot** 16:43
<alexanderlhicks> Yeah I wouldn't count on this in the short term, let alone having the target we are standardizing on (however that evolves) be the one that is made tier 1. I do think we can at least get a target we actually use to be tier 2 though. Beyond that is also depends on risc-v adoption more broadly (which is progressing...).

**bridge-bot** 17:11
<justindrake> re: **@marcinbugaj**
> I think it's hard to tell unless the EF can devote some resources to work on Rust compiler for the desired platform.
Can you quantify this (e.g. in dollars or man hours)?

**kevaundray** 17:15
Just to clarify, my main point is that we should be intentional as of why we want this, not that we shouldn't do it

**kevaundray** 17:16
I don't think the linux code is a counter-example because from what I can see, the get_unaligned method may or may not emit unaligned loads, see:

```
#define __get_unaligned_t(type, ptr) ({                         \
    const struct { type x; } __packed * __pptr = (typeof(__pptr))(ptr); \
    __pptr->x;                                                  \
})
```

**kevaundray** 17:18
I think this falls into the same bucket as `memcpy` where the alignment is set to 1 and its on the compiler to decide whether it does it via byte-by-byte or via an unaligned load

**kevaundray** 17:22
+1 on performance, <@381789485777682434> for reference here; is there a significant/any performance degradation for air bender if the circuit only does aligned loads?

For the emitted code you linked, the compiler may or may not emit an unaligned load, even if the hardware says it is supported

**kevaundray** 17:31
The document for reference is https://hackmd.io/@kevaundray/SkUPg3LBWe

I'm still unsure about the golang section.

Was waiting for golang devs to explicitly modify the specs re unaligned loads, since it is ambiguous and confusing imo. PR for that is here: https://github.com/golang/go/pull/77215

**bridge-bot** 18:22
<marcinbugaj> re: **@L1zkevm_bot**
> <kevaundray> I don't think the linux code is a counter-example because from what I can see, the get_unaligned method may or may not emit unaligned loads, see:

```
#define __get_unaligned_t(type, ptr) ({                         \
    const struct { type x; } __packed * __pptr = (typeof(__pptr))(ptr); \
    __pptr->x;                                                  \
})
```
It was done with direct casting in older kernels. Here's an example: https://github.com/spotify/linux/blob/master/include/linux/unaligned/access_ok.h . Now indeed, they got rid of hardware specific stuff for unaligned accesses. Still, `get_unaligned()` function gets compiled in a way that "big" loads are emitted for unaligned addresses.

**kevaundray** 18:28
For emitting big unaligned loads — this is only if the compiler wants to no? 

ie the code above does not force the compiler to emit unaligned loads similar to memcpy

**bridge-bot** 18:46
<marcinbugaj> re: **@L1zkevm_bot**
> <kevaundray> For emitting big unaligned loads — this is only if the compiler wants to no? 

ie the code above does not force the compiler to emit unaligned loads similar to memcpy
The code above forces compiler to emit unaligned loads. Casting in C and C++ enables that although it’s technically UB. That approach was used in the past in the Linux kernel

**kevaundray** 18:54
To clarify, get_unaligned would force an unaligned load? Seems like it’s using __packed which says there is an alignment of 1?

**bridge-bot** 18:57
<marcinbugaj> The one with packed leaves the decision to the compiler. I was talking about the approach in older kernels which indeed forces unaligned accesses

**kevaundray** 19:00
Ah right, I think if it's using UB to force the unaligned access, I would consider that a user bug irrespective of zk.

-----------

The main overarching point that I'm validating is that ultimately, it is the compiler that decides whether an unaligned access is emitted in non-UB code. If code uses UB, then I think this would be a bug.

For bare metal RISC-V, we can check but I think the compiler would not emit an unaligned load (in non-UB code) since that _could_ crash the device if unaligned access is not supported and there is no OS like linux to catch the trap and fix it up in software.

So then imo the justification for adding unaligned access would be to guard against compiler bugs (that you noted have happened before) that hurt performance but do not affect correctness because everything else is a bug.

This is assuming it is UB in Golang (still waiting for them to review the spec PR)


### 2026-01-20

**bridge-bot** 10:04
<marcinbugaj> Here is an example of using casting that leads to generating potentially unaligned accesses. That is from the master branch of popular google flatbuffer library (serialization). https://github.com/google/flatbuffers/blob/8914d06ab7123167424438cf293bb349833bcb7d/include/flatbuffers/base.h#L428 . I found a few issues related to unaligned accesses in flatbuffers - for instance this (https://github.com/tensorflow/tensorflow/issues/39661). That's technically UB but this style of coding used to be popular in the past and such problems can be buried deep in dependencies.

**bridge-bot** 10:56
<mratsim> re: **@marcinbugaj**
> Here is an example of using casting that leads to generating potentially unaligned accesses. That is from the master branch of popular google flatbuffer library (serialization). https://github.com/google/flatbuffers/blob/8914d06ab7123167424438cf293bb349833bcb7d/include/flatbuffers/base.h#L428 . I found a few issues related to unaligned accesses in flatbuffers - for instance this. That's technically UB but this style of coding used to be popular in the past and such problems can be buried deep in dependencies.

Cap'n proto Rust crate has a feature flag for controlling unaligned accesses: https://dwrensha.github.io/capnproto-rust/2020/01/19/new-feature-to-allow-unaligned-buffers.html
But many ISAs enforce alignment, x86 is a bit of the exception there.

**bridge-bot** 11:23
<amvlasov> re: **@L1zkevm_bot**
> <kevaundray> +1 on performance, @shamatar for reference here; is there a significant/any performance degradation for air bender if the circuit only does aligned loads?

For the emitted code you linked, the compiler may or may not emit an unaligned load, even if the hardware says it is supported
Did you mean to ask "what is a performance degradation if circuit only does UNaligned loads"? Because at the moment all loads are aligned and unaligned loads are unprovable traps

**bridge-bot** 11:36
<amvlasov> Flatbuffs is special as it has/had internal alignment check on full buffers and writable positions, so if input buffer is validated, they could expect alignments to be ok. So with a good chance it may be sound, even though this particular line of code has suppressed sanitized reporting

**bridge-bot** 11:38
<amvlasov> For Ethereum STF due to it's complexity and security requirements I'd only expect highly-restricted programs to be provable input, and for initial steps it doesn't has to be full product matrix of all programs X all provers to be needed for CL voting, but some majority/supermajority/another rule

**bridge-bot** 13:58
<marcinbugaj> re: **@amvlasov**
> Flatbuffs is special as it has/had internal alignment check on full buffers and writable positions, so if input buffer is validated, they could expect alignments to be ok. So with a good chance it may be sound, even though this particular line of code has suppressed sanitized reporting
There has been reports for unaligned accesses problems on DSP processors and older ARM hardware when using official API. These kinds of problems are quite common in serialization frameworks or any libraries that deal with stream of data. The fact that this flatbuffers code remains unmodified shows that such vulnerabilities can persist even in popular and well-regarded codebases.

**bridge-bot** 14:00
<amvlasov> I’m wondering what happens if you report/make an issue about this particular line

**bridge-bot** 14:00
<amvlasov> But as you see automated sanitizers are good for such patters

**bridge-bot** 14:00
<marcinbugaj> re: **@justindrake**
> Can you quantify this (e.g. in dollars or man hours)?
Unfortunately I can't do that. As @alexanderlhicks mentioned we haven't agreed on the target capabilities yet and that is a prerequisite

**kevaundray** 14:44
<@381789485777682434> ah no I meant if the circuit only does aligned loads -- ie if the circuit were to support unaligned loads but the guest program did none of them. 

So this is the performance degradation (if any) to normal Rust programs that do not use unaligned loads

**kevaundray** 14:53
Someone will need to commit to fixing target specific issues in perpetuity, so it's not a one off funding issue, and there are other qualitative requirements that make it hard to make any reasonable estimation on man hours needed imo.

**kevaundray** 14:57
Though everything will need to start off ar Tier 3, so we added Tier 3 support for RV64IM a few months ago: https://github.com/rust-lang/rust/pull/148790

I don't think the conversation above changes this target since RISC-V doesn't specify what happens on unaligned loads

**bridge-bot** 14:58
<amvlasov> It depends on the design (there is no such circuit). If it’s merged with less-than-word then it’s not too many such circuits per block, but I do not remember how many. Alternative is to make a separate circuit, that didn’t exist, and it’s more circuits in the system. But then it’s kind-of free circuit-side. But there are still complications with simulator.

But that is anyway unrelated on unwillingness to accept UB in STF anyway

**bridge-bot** 15:12
<marcinbugaj> @alex_vlasoff , could you please provide input in https://github.com/eth-act/zkvm-standards/pull/8#issuecomment-3759140098

**bridge-bot** 15:28
<alex_vlasoff> re: **@marcinbugaj**
> @alex_vlasoff , could you please provide input in https://github.com/eth-act/zkvm-standards/pull/8#issuecomment-3759140098
I believe you’ve meant another Alex Vlasov
 @amvlasov

**bridge-bot** 15:32
<marcinbugaj> re: **@alex_vlasoff**
> I believe you’ve meant another Alex Vlasov
 @amvlasov
Sorry for the mistake 😅

**bridge-bot** 15:32
<alex_vlasoff> re: **@marcinbugaj**
> Sorry for the mistake 😅
No problem 😊

**kevaundray** 17:51
<@381789485777682434> 

For Golang, I _think_ its not UB -- you can check the PR I made that tries to clarify the specs where they mention that its intentionally left in the gray area.

From what I gather:

- The compiler won't generate unaligned loads, if the hardware doesn't support it. RISC-V is specified to not support it. See here for the only relevant optimization: https://github.com/golang/go/blob/7251c9e0f00a6d7d37bb441f3e823c160131e9b5/src/cmd/compile/internal/ssa/memcombine.go#L19

- If an unaligned load is written in user code, then this is not UB, but it can crash devices.

- They have a `checkptr` tool that does check for unaligned loads, but only if its a struct and one of the inner fields is unaligned. This is because this could crash the GC when it chases those pointers. But if its an unaligned u64 for example, this check doesn't catch it.

**kevaundray** 17:55
The behaviour not being specified explicitly is something I think they've been aware of for a few years. See for example, the diff here: https://go-review.googlesource.com/c/crypto/+/222855

**kevaundray** 18:10
I think the above rationale has been confirmed in the last reply from Ian:

Go doesn't really have undefined behavior in the C standard sense.

Since Go doesn't have pointer arithmetic outside of the unsafe package, it's not possible to have a misaligned address in safe Go.

As Keith said above, the unsafe package is intentionally a grey area that is not fully specified. The language simply doesn't say what happens when you use the unsafe package to construct a misaligned pointer and then dereference that pointer.

I personally think that in that case the compiler is free to generate code that faults at run time. If you don't want that to happen, don't generate misaligned pointers.

The unsafe package already provides all the facilities you need to copy the misaligned pointer into an aligned value and use that. Whether the compiler optimizes that case is a quality of implementation issue. 

That issue is not affected by concerns about the language or about undefined behavior.

**shamatar** 19:33
I have a hard time to interpret it together with a response that we had in the opened issue “the pedantically correct way to phrase this is that the compiler assumes that for *p the compiler always assumes that p % unsafe.Alignof(*p) == 0”. I’m fine to say that alignment is not in spec, but implementation detail and can even change with compiler version. But AlignOf(*uint64) = 8

**kevaundray** 19:39
This was the original addition to the spec and they said its too strict. 

I think what Ian is saying is that if it is not aligned, the compiler will just emit the unaligned load and it will not break your code(due to optimizations) but it may fault on hardware. Moreover, the only way to do this is in unsafe code, so its the user's responsibility

**kevaundray** 19:43
For the *uint64 case, I think that if you do offset the address by say 2 bytes, then it would violate one of the rules of unsafe; you cannot read beyond the end of the container

**shamatar** 22:06
It’s enough to make 16 bytes and read uint64 at offset 2 to avoid length argument

**shamatar** 22:09
And I checked the codegen, they will generate load blindly (LD opcode) for *uint64 deref. So they were lazy and “assume”/“require” supported unaligned ops here, while not generating it in other places like LE integer load or memcopy. What a shame language

**shamatar** 22:16
But then I have a question - they did have mips backend I think, and mips also has alignment requirements…

**kevaundray** 22:17
In that case, the compiler would never emit unaligned loads -- but if someone were to write unsafe code, I think the hardware would fault and then assuming linux, it would be fixed up in software

**shamatar** 22:25
Well, they have it kind of covered in unsafe package - via
“(1) Conversion of a *T1 to Pointer to *T2.

Provided that T2 is no larger than T1 and that the two share an equivalent memory layout(?!), this conversion allows reinterpreting data of one type as data of another type”

**shamatar** 22:27
So there is no valid use of unsafe declared as “conversion from Pointer”, there is only same time roundtrip conversion *T1 -> Pointer -> *T2

**shamatar** 22:27
However, “equivalent memory layout” is not defined nearby

**shamatar** 22:28
So the comment about misuse of unsafe could be valid

**shamatar** 22:34
Do you have a link to latest GitHub conversation with Ian? I want to ask about this interpretation of proper use of unsafe package

**kevaundray** 22:34
conversations happen on googles review system here: https://go-review.googlesource.com/c/go/+/737121

**shamatar** 22:35
I’ll try to ask tomorrow


### 2026-01-21

**marcinbugaj_94168** 10:55
Thread to further discuss unalinged accesses

**bridge-bot** 10:59
<marcinbugaj> *Let's continue the discussion on unaligned accesses on Discord **#l1**-zkevm. Thread:

**https://discord.com/channels/595666850260713488/1463487192411148351*


### 2026-01-22

**marcinbugaj_94168** 12:17
Thread to discuss execution termination semantics for zkVMs

**bridge-bot** 12:50
<marcinbugaj> re: **@L1zkevm_bot**
> <marcinbugaj_94168> Thread to discuss execution termination semantics for zkVMs
https://discord.com/channels/595666850260713488/1463870144819364025


### 2026-01-23

**kevaundray** 16:58
Hello all, thanks for the discussions on the Zicclsm thread!

The PR will be merged on Monday (we need to update the rationale given the feedback)


### 2026-01-26

**bridge-bot** 14:54
<marcinbugaj> @amvlasov , could you please have a look at: https://github.com/eth-act/zkvm-standards/pull/8#issuecomment-3784108012

**kevaundray** 15:32
I think it makes sense to make it completely opaque, so the zkVM SDK has an if statement to check if the output is 32 bytes, instead of having the guest always do the public input compression

<@381789485777682434> I think this mitigates your concerns since its not on the VM level (but in the provided SDK).

If its in the guest program, then we will need a "wrapper" verify function that does the hashing. If its in the SDK, then the "wrapper" would be the default verify function


### 2026-01-29

**bridge-bot** 10:28
<marcinbugaj> <@427491045308235776> , @jordibaylina , @amvlasov , @maximmenshikov , @tamirhemo , @jpwang let's circle back to the topic of zkVM IO interface. Here's the final proposal: https://github.com/eth-act/zkvm-standards/pull/8#issuecomment-3816759551

**kevaundray** 11:01
Left some comments -- in general I prefer this simpler approach to IO

**kevaundray** 11:10
I guess `write_output` doesn't need to concatenate to a buffer, re <@381789485777682434> comment -- It could still do something like this internally:

```c
HashState state;
void write_output(const uint8_t* output, size_t size) {
    hash_update(&state, output, size);
}

void on_program_exit() {
    uint8_t final_hash[32];
    hash_finalize(&state, final_hash);
    commit_public_input(final_hash);
}
```

**marcinbugaj_94168** 11:15
Yes, exactly

**marcinbugaj_94168** 11:16
```
The program's output is the concatenation of buffers passed to successive calls to `write_output`.
```
means that the observable results is as if the buffers were concatenated. Do you want me to explicitly add words "observable"/"as if"?

**kevaundray** 11:26
I think this might make it more explicit since I read it as a literal concatenation of buffers

**marcinbugaj_94168** 11:38
Fixed in: https://github.com/eth-act/zkvm-standards/pull/8/commits/b434dc70152c452140760cb6fed638e3af6bb060


### 2026-02-02

**ladidan** 22:28
hi all, the inaugural L1-zkEVM [breakout call is set](https://github.com/ethereum/pm/issues/1900)

Wednesday, Feb 11, 2026 @ 15:00 UTC

—> Sign up for a [calendar invite here](https://docs.google.com/forms/d/e/1FAIpQLSdYvkF8E4w_ND_Wt6zivQ0T25aNHk5_RmR0CT9AlnwRlAo1cg/viewform?usp=dialog)

The agenda includes a recap of the L1-zkEVM roadmap as well updates from the corresponding working groups, [see more here](https://ethereum-magicians.org/t/l1-zkevm-roadmap-2026-integrating-zkevm-proofs-into-ethereums-core-protocol/27595)


### 2026-02-03

**kevaundray** 13:34
<@1408119112743256134> on the IO PR, just thinking about Tamir's comment, a streaming like API would look closer to this I think:

⁨```C
ssize_t read_input_stream(uint8_t* output, size_t count);
```⁩

**kevaundray** 13:38
Thinking possible usage would be something like:

⁨```C
uint8_t chunk[4096];
ssize_t n;
while ((n = read_input(chunk, sizeof(chunk))) > 0) {
    process(chunk);
}
```⁩

**marcinbugaj_94168** 13:38
Yes. That's equivalent to libc API that was contested by Zisk. That API requires a copy from a (potentially) internal buffer to a buffer controlled by a client. I like libc API, I won't hide the fact that I like this idea

**kevaundray** 13:39
Right because of the extra copying needed, if your input is already in memory

**kevaundray** 15:22
Just mapping this out from host to guest to SDK

Lets say, I want to have a Rust guest program that just reads two bytes and then three bytes.

**Host**

⁨```rust
fn main() {
    let input_data_1: Vec<u8> = vec![0xDE, 0x12]; // Witness
    let input_data_2 : Vec<u8> = vec![0xAD, 0x11, 0x02, 0x04]; // More witness

    // Create zkVM instance and provide all input
    let mut zkvm = ZkVM::new();
    zkvm.add_input(&input_data_1);
    zkvm.add_input(&input_data_2);

    // Run the guest program
    let proof = zkvm.prove("guest_program.elf");
}
```⁩

So host loads all inputs into memory and then calls the guest.

**Guest**

⁨```rust
fn main() {
    let input: &[u8] = zkvm_io::get_input();
    
    let first_2 = &input[0..2]; // 0xDE, 0x12
    let next_3 = &input[2..5]; // 0xAD, 0x11, 0x02
}
```⁩

zkvm_io is the SDK code that zkVM teams could expose to make it easier for the guest.

The guest could just call ⁨`read_input`⁩ directly though, which is probably what I think we would do in practice to reduce the surface area.

I only write it like this because its what is currently happening in the SDKs plus serde.

**zkVM SDK**

⁨```rust
mod zkvm_io {
    extern "C" {
        fn read_input(buf_ptr: *mut *const u8, buf_size: *mut usize);
    }
    // Return input buffer as static slice
    pub fn get_input() -> &'static [u8] {
        let mut ptr: *const u8 = std::ptr::null();
        let mut size: usize = 0;
        unsafe {
            read_input(&mut ptr, &mut size);
            std::slice::from_raw_parts(ptr, size)
        }
    }
}
```⁩

**kevaundray** 15:28
Orthogonal note: I added an extra byte to ⁨`input_data_2`⁩ that is never read, I was trying to think about whether it makes to try and catch that somehow since I think it could be indicative of a bug.

I think for our usecase we _could_ catch it by never randomly indexing the slice. Then at the end of the program, just check if the cursor read everything


### 2026-02-04

**jpw_axiom** 00:56
The VM would need to ensure this memory region is never modified? I think this does not come out of the box: even if you tell the memory allocator to never touch that region for allocation, you need some system level protection against writes to the region. After you call `read_input(&mut ptr, ..)`, I don't think you can statically guarantee even in a trusted program that the slice is never written to. I'm curious if the Zisk implementation protects against writes with the above semantics? 

<@1408119112743256134> I also left comments in the PR on `write_output`.

**kevaundray** 00:58
Yeah the VM would need to ensure that its read-only -- for Zisk I believe they have a separate memory region just for the inputs vs memory that gets allocated during the duration of the program

**kevaundray** 01:00
Reference here: https://github.com/0xPolygonHermez/zisk/blob/b3ca745b80423c8123dc24f19039865a5bc8b074/core/src/mem.rs#L30

I think one downside I can see of this is approach is that the memory region for inputs is capped at 128MB(?), this should be configurable, though I'm not sure what the effect is on the ZisK prover

**jpw_axiom** 01:01
How is it kept separate though? If it becomes just a plain `ptr: *const u8`, then if I just call `unsafe { (ptr + 5).set(prank) }`, will the VM trap?

**jpw_axiom** 01:06
For example I think almost everyone links the program ROM as text into memory, but you can in fact unsafely mutate the text -- it's only ROM in VMs where the program is also _separately_ loaded into a read-only memory space that is not addressed using the same pointers as data memory (the address is distinguished by the fact that only `pc` can reference the ROM)

**jpw_axiom** 01:09
I guess the circuit needs to have a very lightweight MMU that routes addresses based on the range? The analog of the host code: https://github.com/0xPolygonHermez/zisk/blob/b3ca745b80423c8123dc24f19039865a5bc8b074/core/src/mem.rs#L316

**kevaundray** 01:20
It seems there are three types of memory regions as noted here (ROM, RAM, free input memory): https://github.com/0xPolygonHermez/zisk/blob/b3ca745b80423c8123dc24f19039865a5bc8b074/state-machines/mem/pil/mem.pil#L17

And the circuit constrains that the input memory cannot be written to

**jpw_axiom** 02:16
Ok, it seems the `zkvm_io` API is then making a pretty opinionated suggestion on the zkVM's underlying memory regions & management that is not dictated by pure RISC-V. Let me think about whether there's other ways to support the API as written besides the three memory region approach

**kevaundray** 02:40
I think the point about writing into ROM was not brought up before — since it may require change in N-1 out of N zkVMs, then going with (1) and making a separate proposal for (2) that we explore later sounds more optimal unless we know now that (2) gives us non trivial performance gains

**marcinbugaj_94168** 11:30
<@1072958679533498398> , <@427491045308235776> : https://github.com/eth-act/zkvm-standards/pull/8#issuecomment-3846898336, https://github.com/eth-act/zkvm-standards/pull/8#discussion_r2763463624

**kevaundray** 12:22
If we assume that the application itself never manually frees that region of ROM memory, then I think it become a question of how to stop the memory allocator from freeing that memory, which for certain languages like C# and Go would mean stopping the GC from moving or reclaiming it?

**marcinbugaj_94168** 12:25
`read_input` is supposed to return always the same address. An option of freeing is not provided because that memory is not "managed" in any sense. That's not a problem for C and Rust. There must be a way of expressing the fact that the memory is not managed in C# and Go as well.

**marcinbugaj_94168** 14:53
Cranelift as alternative backend for WASM compilation

**jpw_axiom** 18:04
So the change in the doc means we impose this read-only at the code-level (e.g., by telling the memory allocator) but not machine level. This makes sense to me and is much easier to support.


### 2026-02-05

**jpw_axiom** 16:34
<@1408119112743256134> I approved the IO PR, but on https://github.com/eth-act/zkvm-standards/pull/8#discussion_r2767700555 I feel like there's some behavior on the host side that needs to be specified here: if you allow `write_output` to include hashing within the implementation, then you must require the plaintext output to be included in the proof serialization, and then the proof verifier must check that the the hash of the output matches the hash. Otherwise the output is not truly an output: it's still a private input that is only committed to via the hash.

**kevaundray** 19:19
Yeah I agree, I imagine proof verification would look something like this:

```rust
// PublicInput is always the unhashed data
fn verify(proof : Proof, public_inputs: PublicInput) -> bool {
    let maybe_hashed_public_inputs = public_inputs;

    // Needs to match write_output
    if public_inputs.len() > 32 {
       maybe_hashed_public_inputs = hash(public_inputs)
    }
    
    return _verify(proof, maybe_hashed_public_inputs)
}
```

From the perspective of the user, they will need to always pass in the unhashed public input so the data would always be available, and the verify function would encapsulate the fact that sometimes it is hashed.

**jpw_axiom** 19:32
OK makes sense, I think we're on the same page then

**kevaundray** 19:41
Do you think it should be specified explicitly or better (doesn't hurt to overspecify imo)?

**jpw_axiom** 19:50
I think adding what you said above to the spec would be clarifying to avoid future concerns around data availability

**kevaundray** 21:24
<@381789485777682434> bump -- if no additional remarks, I think we can merge this in once Jonathan's clarifying comment has been added

**shamatar** 21:30
My apologies, I’m still trying to get everything done after sick leave

**kevaundray** 21:35
No worries! 

When you look at it: I think the relevant item was related to your remark on making the output fixed size. The current solution guarantees the public input is 32 bytes or less, but this is enforced by the SDK and not the guest program

cc <@718410824711929886> too since you left a remark on streaming, but didn't seem to be blocking


### 2026-02-06

**marcinbugaj_94168** 15:38
I think that we could specify that in yet another document with a title: "prover / verifier host interface" (or something along the lines)

**bridge-bot** 15:43
<marcinbugaj> @jordibaylina , could you please approve https://github.com/eth-act/zkvm-standards/pull/8 ?

**kevaundray** 17:33
This is now being merged in 🙂 

With it, we will also be preparing the first release. As a summary, this will include:

- C interface for accelerators/zkVM precompiles
- C interface for IO
- RV64IM + Zicclsm target

**bridge-bot** 17:34
<marcinbugaj> Merged 🎉


### 2026-02-11

**bridge-bot** 10:46
<marcinbugaj> <@427491045308235776> (https://t.me/kevaundray) , @jordibaylina (https://t.me/jordibaylina) , @amvlasov (https://t.me/amvlasov) , @maximmenshikov (https://t.me/maximmenshikov) , @jpwang (https://t.me/jpwang), <@425274498732916736> please review https://github.com/eth-act/zkvm-standards/pull/14 . That's *"Standard Termination Semantics" proposal. *@amvlasov had some commants and I responded to them. @tamirhemo reviewed and approved the proposal 🙏

**ladidan** 13:56
heads-up, folks: L1-zkEVM [breakout call #01](https://github.com/ethereum/pm/issues/1900) starting in ~1 hour

**wolovim** 21:24
normally would thread, but guessing thats not bridge-friendly, so:
https://forkcast.org/calls/zkevm/001


### 2026-02-17

**marcinbugaj_94168** 12:10
zkVM Standards v0 is here! 🎉

The zkEVM team has published three initial standards to reduce fragmentation across the zkVM ecosystem:
• RV64IM+Zicclsm common ISA
• C interface for precompiles
• C interface for guest IO

This is v0 - we expect them to evolve!

https://zkevm.ethereum.foundation/blog/zkevm-standards-v0-release


### 2026-02-23

**orion3336** 15:55
Hey folks, i had the chance to talk about proof orchestration at ethproofs DevConnect.

I wanted to connect here and share the preprint of the rust proof orchestrator: https://arxiv.org/abs/2602.16338

The orchestration achieves a median of 5ms overhead and exhibits perfect linear scaling.

The tool is open sourced.
https://github.com/zircuit-labs/push0-orchestrator/

Would love to explore if there's any overlap with what you're building!

**kevaundray** 15:58
Created a thread


### 2026-03-02

**lu_pinto** 17:33
Hey <@427491045308235776> wondering in the [zkvm standards](https://github.com/eth-act/zkvm-standards/blob/main/standards/riscv-target/target.md) why the extensions for floating points (F and D) were left out? I may be late to this train but just wanted to know why. AFAIK they do not depend on OS specifics and just allow for additional bare metal instructions. I don't have a concrete prover case for adding them but I'm just curious as to why the team took the path of restricting rather than relaxing since still bare metal, and we never know what the future holds.


### 2026-03-10

**kevaundray** 18:07
**L1-zkEVM Breakout Call #02**

Starting: March 11, 2026, 15:00 UTC

**Location:** https://ethereumfoundation.zoom.us/j/81023492247?pwd=xdDpTCna7IdyWOmYTQNmwI2svBTOBT.1

**Agenda**

- Presentation from TamaGo maintainer on removing A and D extensions
- Project updates
- Short presentation from Ignacio on Project 6
- Q&A

**Notable** 

 - ELs and guest programs should now be able to use EEST to test compliance
 - List of agreed upon zkVM standards and their status
 - Open source cluster implementations blocking benchmarking


### 2026-03-11

**kevaundray** 15:00
Call starting now


### 2026-03-12

**chfast** 09:38
Can someone give me the geth witness of block 24640436?

**jsign** 11:50
Can someone give me the geth witness of


### 2026-03-13

**thegaram33** 13:34
Previously at Scroll we've had issues of some geth-generated witnesses missing entries required by revm (though we might be using outdated implementations). Is the purpose of the execution witness standardization to eliminate these differences?

**draganrakita** 13:54
BAL should clarify those cases, and make witnesses canonical. For [example](https://github.com/bluealloy/revm/issues/3484) geth previously included system call, but it got [fixed few](https://github.com/ethereum/go-ethereum/issues/33977) weeks ago. Revm for example had loaded all access list items, this is not a case any more.

**thegaram33** 14:06
Thanks! In our case the most recent discrepancy was that revm expected to read the delegated code, even if the call failed on the balance check: https://github.com/scroll-tech/go-ethereum/pull/1277/changes

**kevaundray** 14:16
yep exactly -- there is a canonical execution witness that is "minimal"

**draganrakita** 16:41
Oh this is interesting. Didnt know about it. Even if balance transfer is zero we still need to make target account (and delegate) warm and warming is essentially loading of accont to evm journal. So for this one imo it makes sense. Happy to triage if there are more cases. BAL did clear a lot of them.

**kevaundray** 16:46
Ignacio triaged some of them [here](https://github.com/paradigmxyz/reth/pull/22289) by running against an earlier version of the execution witness specs. The newer version that we released from the execution specs repo also has tests for edge cases, so it probably makes sense to use that I think

**jsign** 16:46
And this one https://github.com/paradigmxyz/stateless/pull/8 too :)


### 2026-03-18

**bridge-bot** 07:39
<zk_Lumi> https://x.com/zkLumi/status/2034172585856954690?s=20


### 2026-04-01

**0xjuliaglxy** 15:35
Where can i see the schedule for future L1-zkEVM breakout calls? Is there no agenda repo for them?

**bridge-bot** 17:13
<somnergy> Zilkworm alpha-1 is here!
Read more in the release notes:
https://github.com/erigontech/zilkworm/releases/tag/v0.1.0-alpha.1


### 2026-04-03

**bridge-bot** 10:42
<leofanxiong> Cysic’s zkVM, Venus, is open-sourced.

- Release announcement: https://x.com/cysic_xyz/status/2039753797967421917?s=46

- Code repo: https://github.com/cysic-labs/venus (https://github.com/cysic-labs/venus)

**kevaundray** 10:50
very cool! I had two questions:

- What is the performance difference between Venus and ZisK? 
- Does the computational graph approach get better with higher gas limits?

**bridge-bot** 10:53
<leofanxiong> re: **@L1zkevm_bot**
> <kevaundray> very cool! I had two questions:

- What is the performance difference between Venus and ZisK? 
- Does the computational graph approach get better with higher gas limits?
- this pr last week shows a 6% speedup: https://github.com/0xPolygonHermez/pil2-proofman/pull/452
We keep improving the performance.

- yes, observed better performance for larger blocks.

FYI, here’s the soundness cal pr: https://github.com/ethereum/soundcalc/pull/79

**kevaundray** 10:58
what does small block and large block mean from the PR?

**kevaundray** 11:02
Also opened an issue here to add it to Ere: https://github.com/eth-act/ere/issues/327

**bridge-bot** 12:20
<leofanxiong> re: **@L1zkevm_bot**
> <kevaundray> what does small block and large block mean from the PR?
Small and large refer to the gas used in the block.

**kevaundray** 12:59
Do you remember what gas was used for small and large blocks?


### 2026-04-07

**kevaundray** 12:46
**L1-zkEVM Breakout Call #03**

Starting: April 8th, 2026, 15:00 UTC

**Location:** https://ethereumfoundation.zoom.us/j/81023492247?pwd=xdDpTCna7IdyWOmYTQNmwI2svBTOBT.1

**Agenda**

- Update on evm-asm progress 
- Update on devnet
- Project updates
- Q&A

**Notable** 

- Guest programs under ZisK v0.16 have gotten 2x faster to prove
- 20x reduction in execution witness generation with new endpoint for worse cases
- Identified 29 spec compliant issues in 3 zkEVMs
- Integrated open telemetry to show proof metrics for zkboost (dashboard included)
- New spec release zkvm@v0.3.3


### 2026-04-08

**bridge-bot** 14:08
<ladislaus0x> re: **@L1zkevm_bot**
> <kevaundray> **L1-zkEVM Breakout Call #03**

Starting: April 8th, 2026, 15:00 UTC

**Location:** https://ethereumfoundation.zoom.us/j/81023492247?pwd=xdDpTCna7IdyWOmYTQNmwI2svBTOBT.1

**Agenda**

- Update on evm-asm progress 
- Update on devnet
- Project updates
- Q&A

**Notable** 

- Guest programs under ZisK v0.16 have gotten 2x faster to prove
- 20x reduction in execution witness generation with new endpoint for worse cases
- Identified 29 spec compliant issues in 3 zkEVMs
- Integrated open telemetry to show proof metrics for zkboost (dashboard included)
- New spec release zkvm@v0.3.3
FYI: starting in ~1h

**kevaundray** 15:01
Starting now!

**wolovim** 17:25
https://forkcast.org/calls/zkevm/003


### 2026-05-11

**xrs_01** 19:12
https://ethresear.ch/t/delegated-execution-sharding-des-a-hyper-parallelized-zkevm-for-theoretically-optimal-execution-layer-scalability/24724 I wrote an ethresearch post about what I call Delegated Execution Sharding (DES) if it may interest anybody. TLDR I think that zkEVM parallelism on the layer 1 is both feasible and desirable, and the architecture proposed involves recursive SNARK aggregation of valid execution proofs computed by 'execution committees' running the STF on disjointed (can be parallelized) segments of a block.

**xrs_01** 19:14
It means EVM throughput that scales with the validator set, similarly to how attestations on the Beacon chain expand with the number of validators.


### 2026-05-12

**bridge-bot** 14:00
<marcinbugaj> @Wimet, @jordibaylina, @tamirhemo, @jpwang, @maximmenshikov, @amvlasov and all interested in the subject, please review:
- https://github.com/eth-act/zkvm-standards/pull/17
- https://github.com/eth-act/zkvm-standards/pull/24
- https://github.com/eth-act/zkvm-standards/pull/28

**ladidan** 14:51
quick heads-up: next L1-zkEVM breakout call is Wed, May 13 @ 3pm UTC (in ~24h)

call assets → <https://github.com/ethereum/pm/issues/2047>


### 2026-05-13

**ladidan** 14:39
FYI: starting in ~20minutes
* [zoom link](https://ethereumfoundation.zoom.us/j/81023492247?pwd=xdDpTCna7IdyWOmYTQNmwI2svBTOBT.1)

**xrs_01** 15:53
Hey guys I wrote an ethresearch post on zkEVM parallelization that shards the execution capacity of the network by recursively aggregating snark proofs of valid execution network-wide if anybody is interested.

https://ethresear.ch/t/why-homogenizing-the-execution-of-the-world-computer-beats-scaling-through-fragmentation/24860

Hard to explain but I call it 'Delegated Execution Sharding'.


### 2026-05-14

**nero_eth** 15:32
Continuing with my ACDC question.
Why would we want validators to download/propagate proofs assuming this would slow them down which could lead to them attesting late.
Why wouldn't it be enough to set everything up but make sure that no validators are using it (e.g. not recommending it to validators) and instead testing things on regular non-validating nodes?
My concern is that opting in could degrade a validator's performance, thus the networks health.

**nero_eth** 15:32
cc <@402080271563751435> <@774033563732541451>

**jsign** 15:50
Continuing with my ACDC question.


### 2026-05-15

**brechy** 13:58
I've been reading the related files at:

- https://github.com/ethereum/consensus-specs/tree/master/specs/_features/eip8025

I'm curious to understand if there's going to be some `PROOF_FORMAT` as to differentiate which prover/proving system was used to generate the proofs? And I picture not every client will be able to verify every proof? How will clients decide which verifier to implement/embed/run, or is the hope that this tooling will advance enough so that when the time comes it won't matter how the proof was generated or it will be easy enough to support all proof types? 

(This may belong to a CL channel)

**kevaundray** 14:10
Related discussion here on proof_type encoding: https://discord.com/channels/595666850260713488/1451216716062523507/1500852681584017460

I think each client will support all proof types that the network supports or else we would have a network partition. 

Unlike client versions where for example, geth 0.16.0 works with geth 0.16.1, the proof changes with non-breaking changes, so at most, I think we would support 2 versions of single zkVM (in the case of a bug for example). If we supported N different versions, then someone would also need to create the proofs for those N different versions.

Wrote a short doc a while back on a possible way to update here: https://hackmd.io/@kevaundray/B1dE392-Ze

**brechy** 14:34
Very clear, thanks!


### 2026-05-23

**nero_eth** 08:34
I'm wondering, what'd be the impact on [EIP-7862](https://eips.ethereum.org/EIPS/eip-7862) on zkEVM?

**nero_eth** 08:58
I'm thinking, for provers who have multiple candidate blocks to create a proof for in each slot, this would be quite helpful, proving the MPT of the prev block, n-1, at the beginning of the slot with block n. 
So it def help provers/builders, at least those with multiple candidate blocks, but would it impact zkEVMs at all if, let's say, there's only one candidate block. We'd prove the MPT after the state transition of the block in n-1, in n, right at the beginning, instead of the post-state of the block in n at the end of execution.

**kevaundray** 11:00
Here are my rough thoughts on 7862:

Without 7862, we have the post state root in the current block header and the STF checks that this value is correct using the changeset/BALs we get after executing the EVM. 

The stateless STF without 7862, gets given a block header that should be the block header for the parent block. We check correctness by checking that the current block we are validating links to this previous block header. If it does, we take the post state root out of the previous block header and use that to validate the read proofs/MPT proofs for the current block.

With 7862, we put the pre-state root in the current block, so we don't need the previous block header like before for this reason. However, we do need to validate that this is indeed the post-state root for the previous block and not some random state root, else I could prove anything.

The naive/simple way to do this would be to prove the pre-state root is correct in the current block by:

- Taking in the ExecutionWitness for the previous block
- Taking in the changeset/BAL from the previous block
- Compute the post state root of the previous block and check that it equals the pre-state root of this block
- Then compute the STF for the current block

The pipelined way to do this would be to:

- Prove the previous block is correct (assuming the pre-state root of the previous block is correct, this is okay given the next step), and output the BAL hash and ExecutionWitness Hash as public inputs

In parallel:

  - Make a state proof that proves the post state root is correct. This will output a BAL hash, an ExecutionWitness hash and the post state root for the previous block as public inputs.
 - Make the proof for the current block assuming the pre-state root is correct, since it will be proven by the state proof in previous step.

**kevaundray** 11:00
A verifier will receive two proofs in order to be sure that the block is valid; the state proof and the evm proof, sice the state proof shows that the pre-state root for the current block is correct, and the evm proof shows that the block is valid. 

This _does_ mean that there are two proofs on the network, so we could mitigate this by recursively verifying the state proof in the evm proof, but probably better to benchmark first I think

**kevaundray** 11:02
I guess one thing to note is that splitting the evm proof from the state proof can be done without 7862, though with 7862 it seems like the natural thing to do


### 2026-05-25

**somnergy** 14:13
New release of Zilkworm (alpha-2)
- Identical full block and EEST paths with unifiedRLP format
- Full EEST runs for all 4 env: x86_64 native, SP1 Hypercube executor, rv64-qemu, rv32-qemu  
- EVMOne updates and initial Amsterdam support
- Faster MPT post-check

Read more in the release notes
https://github.com/erigontech/zilkworm/releases/tag/v0.1.0-alpha.2


### 2026-05-27

**marcinbugaj_94168** 09:17
https://github.com/eth-act/zkvm-standards/pull/28, https://github.com/eth-act/zkvm-standards/pull/24, https://github.com/eth-act/zkvm-standards/pull/17 - reviewers are expected to provide their review within one week for these standards. If no remarks or requested changes are submitted, the PRs will be considered approved by default and merged on June 5th.


### 2026-06-02

**somnergy** 18:36
zilkworm-hypercube for bal-devnet-7


### 2026-06-05

**marcinbugaj_94168** 15:09
Standards  https://github.com/eth-act/zkvm-standards/pull/24, https://github.com/eth-act/zkvm-standards/pull/17  have been merged. There is an ongoing discussion in https://github.com/eth-act/zkvm-standards/pull/28 so I'll hold off on merging until consensus is reached and the dust settles.


### 2026-06-08

**ladidan** 12:00
hi folks, FYI: the next L1-zkEVM breakout call is this Wed, June 10 @ 3pm UTC

call assets → https://github.com/ethereum/pm/issues/2107


### 2026-06-10

**ladidan** 13:58
starting in ~1 hour: L1-zkEVM breakout call #5
* [zoom link](https://ethereumfoundation.zoom.us/j/81023492247?pwd=xdDpTCna7IdyWOmYTQNmwI2svBTOBT.1)


### 2026-06-17

**marcinbugaj_94168** 10:24
"Static Library and Linker Script" proposal https://github.com/eth-act/zkvm-standards/pull/28 has been merged


### 2026-06-29

**chfast** 08:15
Hey, do you have any test cases for invalid witness?

**omerfirmak** 08:18
https://github.com/ethereum/execution-specs/releases/tag/tests-zkevm%40v0.4.1 has a couple of them

**chfast** 08:28
where are the source of these tests?

**omerfirmak** 08:30
I am not sure, you might have some luck trying to take a look at release branch's history.

**jsign** 11:53
https://github.com/ethereum/execution-specs/tree/tests-zkevm%40v0.4.1/tests/amsterdam/eip8025_optional_proofs reg the "invalid" most cases you can usually find them in the `tests_witness_validation_*.py` files (there might be extra concrete ones in other files too; but always in that folder)


### 2026-06-30

**somnergy** 13:18
*Re-thinking Zilkworm's State and Witness management*

I have described the motivations and initial design choices for our upcoming zilkworm release. This could potentially graduate to solving many of the current bottlenecks.
https://zilkworm.hashnode.dev/re-thinking-zilkworm-s-state-and-witness-management

**jsign** 14:29
*Re-thinking Zilkworm's State and


### 2026-07-03

**chfast** 09:09
BAL is currently not minimal. It may contain entries which are not strictly needed by EVM during execution. How does this relate to canonical witness? I'd be bad in my opinion if we cannot recreate BAL out of the witness.

**jsign** 11:54
BAL is currently not minimal. It may


### 2026-07-06

**ladidan** 09:36
quick heads-up: next L1-zkEVM breakout call is Wed, July 8 @ 3pm UTC

call assets → <https://github.com/ethereum/pm/issues/2148>


### 2026-07-08

**ladidan** 14:05
starting in ~1 hour: L1-zkEVM breakout call #6
* [zoom link](https://ethereumfoundation.zoom.us/j/81023492247?pwd=xdDpTCna7IdyWOmYTQNmwI2svBTOBT.1)


### 2026-07-15

**marcinbugaj_94168** 12:18
https://github.com/eth-act/zkvm-standards/pull/33, https://github.com/eth-act/zkvm-standards/pull/32, reviewers are expected to provide their review within two weeks. If no remarks or requested changes are submitted, the PR will be considered approved by default and merged on July 29th.


### 2026-07-29

**marcinbugaj_94168** 20:29
https://github.com/eth-act/zkevm-standards/pull/33 has been merged


### 2026-08-03


### 2026-08-11

**marcinbugaj_94168** 11:58
https://github.com/eth-act/zkevm-standards/pull/32 has been merged

**jsign** 12:47
Next L1-zkEVM breakout call is Wed, August 12 at 15:00 UTC
https://github.com/ethereum/pm/issues/2184

**marcinbugaj_94168** 13:57
There's a new standard - https://github.com/eth-act/zkevm-standards/pull/36 - that's a major feature to be implemented in zkVMs - please review it


### 2026-08-12

**wolovim** 18:23
L1-zkEVM 7


### 2026-09-07

**0xrubo** 13:20
<@427491045308235776> i want to bring your attention to [keccak-f](https://github.com/eth-act/zkevm-standards/pull/26) again. i'm having a hard time understanding why such a small proposal has been sitting unresolved for over 4 (!) months. now we'd like to develop guests for zkvms other than zisk, and this is becoming a blocker for us because we currently rely on a non-standard zisk api. i recall that online hashing was mentioned during the last breakout, but i don't have much context on it, and i'm not sure when it’s expected to land. the same applies to [logging](https://github.com/eth-act/zkevm-standards/pull/27) as well. thanks

**jsign** 13:44
Next L1-zkEVM breakout call is Wed, September 09 at 15:00 UTC
https://github.com/ethereum/pm/issues/2215


### 2026-09-09

**wolovim** 18:56
L1-zkEVM #8


### 2026-09-23

**chfast** 12:13
Is there any way to supply PRNG seed to a guest program?

**0xrubo** 13:40
Is there any way to supply PRNG seed to


### 2026-09-30

**somnergy** 07:31
We are happy to announce our new release with the new MFBD format of flat witness bundle

https://github.com/erigontech/zilkworm/releases/tag/v0.1.0-alpha.3

**somnergy** 07:33
It's still an ongoing thing for us, while the ideas are presented in this adjoining blog

https://zilkworm.hashnode.dev/introducing-mfbd-a-minimally-perfect-hash-based-flat-witness-format-for-zkevms

**bridge-bot** 07:55
<amvlasov> Will it be affected by BALs? I think it’ll be easier to witness rlp(BAL) for all initial witness and so on, and plain-hash it, instead of encoding it back. So essentially block witness will only need bytecode hashes/tree hashes preimages (including leaf values), previous block and some CL related data

**somnergy** 08:05
I would say the BAL doesn't provide the witness, but some hints. They can be useful, but we'd still need the full witness. The indexed pattern of passing still trumps many times over. Then BAL might be helpful in generating this witness and becomes a drag inside the state_transition to validate

**bridge-bot** 10:51
<amvlasov> I’m only asking in the aspect of BAL being a state diff across transactions, so it should be a witness for initial storage slot values


### 2026-10-08

**117l11** 19:19
does the l1-zkevm do `Matrix Multiplication?` Apologies for my ignorance.


## Thread: @Kev i want to bring your attention to


### 2026-09-07

**jsign** 13:24
hey <@912415191067676693> thanks for the heads up. yeah, there has been some debate around this, and we're reconsidering a bit all the merged and proposals in the standard since Marcin from our team had left the team (since he was owning the standard stuff). Sorry for the slow reply there.

I've share some thoughts about this out of band, but leaving copying thoughts here.

There are other stuff that we might worth having in mind:
- With PBT, the execution witness verification prob won't need keccak, thus at least tree nodes RLP-stream keccakf permutation shouldn't be needed. With PBT prob we'll move to a non-sponge hash func
- Maybe we end up also moving eventualy to SSZ for transaction and receipt trees, so no keccak there
- CREATE(2) woulds till remain if we keep code_hash backwards compat... but considering price per byte is going to get way more expensive, maybe CREATE(2) load isn't high enough to justify (we can measure a bit more after Glamsterdam is on mainnet)

So maybe worth waiting until PBT decides on the new hash func to really manipulate any standard reg keccak?
LMK your thoughts.

**chfast** 13:28
EVM still needs Keccak and keccakf is better abstraction than keccak

**jsign** 13:35
That's fair, but just wanted to surface how much this keccakf vs keccak might be related to proving perf impact with upcoming protocol changes compared with today.
I think it is okay to argue that lowering to keccakf might be a cleaner API for zkVM precompile for sure.

**jsign** 13:37
as an orthogonal comment reg the velocity of the standards: we usually like zkVM teams to chime in more on providing feedback before merging stuff. some funding process for their future might be baking, but sometimes is hard to simply us unilaterally merge a standard without waiting for proper zkVM feedback.
We're optimistic this will change soon, so sorry again <@912415191067676693> if some stuff felt also slow about these standards process.

**0xrubo** 15:22
my point is, if the standard has keccak, that means compliant zkvms already have keccakf and exposing it doesn't cost them a dime. it's not something new that requires a long consideration, or implementation, or testing. it's already there. at least, in my understanding.

**jsign** 16:15
Yes, I think shouldn't be a big lift for zkVMs if we swap full keccak with keccakf.
My point is that in your original issue you mentioned:
> Nethermind hashes RLP output on the fly using a Keccak implementation built on top of the Keccak-f[1600] permutation
My only point above is that if RLP-streaming-keccacking comes from the "proving performance" perspective, most of the use cases prob will disappear in the upcoming future.

So if the justification to doing this is proving performance, then under all the considerations reg not being a bottleneck for execution witness with PBT and other stuff; then would be nice to have some numbers. (Maybe we can do this after G is on mainnet a bit more)

But even if isn't justified from a future-proof argument reg proving time, then we flip the argument to being "just feels like a better API for the use-cases that will still remain and is a low lift for zkVMs".
If that's the reframing, I think makes sense and would like just a final confirm from zkVM teams. Also, if if this ends up being just "better API", might change the urgency compared to implementation cmpared with other pending standards that aren't implemented yet (just thinking out loud).

For Nethermind supporting other zkVMs than zisk today, does this mean a "big refactor" or hard-blocker to support other zkVMs? Since you can always avoid RLP-stream-keccak and use the current precompile until we resolve this standard discussion. (Can be a bit annoying I agree if requires cnditional compilation to deal with this; just saying if worth being blcoked by this for NEthermind)

**jsign** 16:24
To be clear: last pharagraph is not to slow down the decision, just mostly I'm not sure if we merge the PR that will mean zkVM will implmeent that standard quickly (although some funding stuff will get solved soon and we can move much quicker!). And would be nice to have Nethermind supported for other zkVMs that don't have this yet.

**0xrubo** 20:39
> My point is that in your original issue you mentioned:
right, that was the situation back in may. recently we refactored things to use keccak-f and dropped the `zkvm_keccak256` in favor of c# implementation, as on the latest zisk it was the most performant approach. things may change with future zisk releases or on other zkvms, so we'd like to have some leeway there. with that said, we'd like to have both `zkvm_keccak256` and keccak-f. keccak is everywhere in ethereum as of now, so i wouldn't dig deep where it is used and where it isn't until we get to the point when situation really changes.

**jsign** 20:44
Right, but given that 8025 isn't CFI yet (or maybe definitely not for H) and mandatory proofs is at least 2 or 3 forks away, we have to be maybe careful about assuming too much about current mainnet in some things.
If not, we might propose a lot of stuff that zkVM must implement and then we know they will delete it because it is not needed anymore.

Not saying is the case for keccakf, but just as a clarification on the standards have to be medium and long term scope too.

For example, Zisk has done a JUMPDEST analysis precompile which makes sense today, but with PBT that does code-chunking might be a waste of time for the rest of zkVMs to implement if we'll drop it.

**jsign** 20:45
To be clear, these are my current thoughts. There might be a chance that PBT might never happen (at this point I'm not sure about anything in ACD), so JUMPDEST precompile might make sense.
Just sharing thoughts here about the balance of potential wasteful work on some upcoming changes that _seem_ to have consensus.


### 2026-09-08

**chfast** 13:31
Chunked code doesn't fully solve the JUMPDEST analysis problem.

**jsign** 15:43
Can you expand on this? What are your thoughts?

**chfast** 15:44
create initcode must be analyzed fully.

**chfast** 15:45
my thoughts: fix it with static jumps + subroutines.

**jsign** 15:56
uhm, but how does static jumps would solve the problem? don't you still have to do O(n) work to validate the static jumps anyway? (i.e. not jumping into a PUSHX payload)
Or maybe I'm missing something?

**jsign** 15:57
BTW, the initcode point is a good one. prob we should check to have an eest worst case scenario of initcode even after PBT, and more now that was increased to 128KiB. (maybe we already created it but have to double check)

**chfast** 15:58
Kinda true, but properly priced and you skip data (99% of the initcode) from validation.

**jsign** 16:03
>  and you skip data (99% of the initcode) from validation.
EOF is back 😅

**jsign** 16:04
Or maybe try to ask initcode to have a JUMPDEST table that is very quick to check... similar to some other version of code chunking your team proposed a while ago to avoid 31-byte code chunks

**jsign** 16:05
mm not sure if what i said would work since you can't trust that table

**jsign** 16:07
Thanks for raising this point. I'll make some note to check we have some initcode jumpdest analysis worst  case in EEST; and we can see how bad can be.
Def would be ideal to avoid a JUMPDEST precompile just for initcode, and try to solve this in some other way via repricing or some other idea. food for thought

**jsign** 16:22
> I'll make some note to check we have some initcode jumpdest analysis worst  case in EEST
Checked and we have the EEST benchmark here: https://github.com/ethereum/execution-specs/blob/4d9544d8b11f4f04ed6a3fb8ab8c4e084354198c/tests/benchmark/compute/scenario/test_mix_operations.py#L28
Looked a bit the history and was [added by you](https://github.com/ethereum/execution-spec-tests/pull/1646) ~2025 😄, so it is covered. 
We can see in zkVM benchs how this works with G* 128KiB limit.

**chfast** 20:48
this is what I propsed. the 31 byte chunk is the worst possible option.

**jsign** 20:50
Yep, long ago I did actually a comparison https://hackmd.io/MYn6R7JBRnujERhvFBXR2A#31-byte-chunker-vs-32-byte-chunker
[attachment: image.png]

**jsign** 20:51
In any case, I think this is more related to created bytecode. But for initcode, we would still need to verify the table since is untrusted bytecode.

**jsign** 20:52
I actually shared this recently to Maria and Carlos which are now leading the PBT stuff for them to be aware.


### 2026-09-09

**chfast** 07:53
I don't have time for this right now (Glamsterdam kicks ass heavily) but ping me when this surfaces again.


## Thread: BAL is currently not minimal. It may


### 2026-07-03

**jsign** 11:54
We rely on the same state-tracking of BALs for execution witness creation, so both should be coherent.
This was an initial decision we did to minimize complexity and just leverage that BALs impose a strict state accessing that wasn't previously observable.

Ofc, as you know from the other CALL-* convo, BALs might not be minimal in some border cases thus the same will happen with witnesses. The main reason I proposed the famous "Option 2" was to make it minimal for the witness (and thus BALs) :) (But I think the conclusion was to go with Option 1 which is not be optimal)

TL;DR: Yes, witness will be coherent with BALs since in EEST we rely on the same logic of state tracker or when code is accessed to capture information in the execution witness.

**chfast** 12:27
I get it, but also not very happy that we give up on relatively easy fixes now which will become hard to fix later.

**jsign** 12:34
I can't agree more with you. But this is more like a BAL discussion than an executionWitness one.
I definitely don't want EL clients to have specia lrules for executionWitness different from BALs -- it is buying a lot of complexity that I don't people to maintain.

If EL teams decide to give up on relatively easy fixes to minimize BALs, they are indirectly also affecting the execution witness (at least for those border cases). But I put first not making things more complex to "workaround" this situation.


### 2026-08-31

**chfast** 10:29
Any update here? <@774033563732541451>


### 2026-09-01

**jsign** 17:46
Nope... we don't have special rules reg state tracking reg executionWitness compared to BALs. If BALs have rules that makes some special case "less efficient", we are sticking to the rule to bite the bullet and just accept the executionWitness might have some extra redundant data. Logic is still to minimize complexity and avoid special rules for executionWitness compared to BALs.


## Thread: Can someone give me the geth witness of


### 2026-03-12

**jsign** 11:50
I have a node polling for execution witness, but just looked into it now and got RPC 500 status errors so unfortunately have a gap for that block.

**chfast** 12:41
I'm currently investigating missing data in reth witness. Any know issues? in my case a target of BALANCE is missing in witness.keys

**chfast** 12:49
cc <@774033563732541451> <@427491045308235776>

**chfast** 12:49
No keys in the new witness format?

**jsign** 12:50
The things I found in Reth witness generation were mostly more things than needed added to `state` and `codes` fields.

**jsign** 12:51
Yeah we don't have `keys` field in the spec format since technically isn't needed in a canonical execution witness.

**chfast** 15:13
What is "canonical execution witness"? And why reth format needs keys?

**kevaundray** 15:14
> canonical execution witness"
Its a minimal execution witness essentially

>  And why reth format needs keys
I don't think it was used, you can use it to do all of the state checks upfront

**chfast** 15:15
We do use it. But I'm not witness expert.

**kevaundray** 15:26
what do you use it for?

**kevaundray** 15:26
Ethrex also used it, though they are making a small change to remove it

**chfast** 16:36
Isn't using hashed keys bad from the start?

**chfast** 16:44
It turned out, our RPC provider switched reth to geth. Do you have any reth endpoint to check?

**jsign** 17:32
We've access to a Reth one from pandaops -- but it is currently  replying to me 503 status codes. Asked Barnabas to see if might have a problem.
Reth only realistically allows querying for blocks around ~25 blocks from the tip... older ones take a lot of time due to state rewind and usually the RPC fails. So querying for 24640436 wouldn't be possible (i think that's the check you wanted?)

**chfast** 17:37
It turns out this reth, just says its geth 🙂 I'm trying to understand all details at once but I should be fine.


### 2026-03-16

**chfast** 13:21
I reported the bug to reth anyway: https://github.com/paradigmxyz/reth/issues/23051

**chfast** 13:22
I'm not sold on the hashed keys witness yet because of the degraded performance on the zkVM side.


## Thread: Continuing with my ACDC question.


### 2026-05-14

**jsign** 15:50
Yes, this is a very good point to discuss. I think the tradeoff here is how closer/far we try to try this out in mainnet while minimizing the risk as much as possible whiel getting valuable data. Ofc, the way to minimize risk as much as possible is to leave out validators from opt-in, but it also means we might learn less on exactly the concern you describe (which we also agree and is in fact related to the unknowns we want to discover).

For example, [hardware requirements](https://eips.ethereum.org/EIPS/eip-7870) for validators and full-nodes are different, so this is also important context that might shift a the value/conclusions we can extract from this running on mainnet. It is also true that those requirements are strictly framed for current re-execution validation, so it is important that we correctly communicate which validators would be recommended to turn on this experimental feature.

I don’t think there is a right/wrong take on this but mostly tradeoffs, so it is quite helpful to get feedback from people about this.

**jsign** 15:53
I think how to communicate properly which validators are recommended to enable this will be the main point to be careful and do properly. Ideally we want a small percentage of nodes with probably higher resources than the recommended in the EIP to start experimenting, and not everyone turning this on blindly.

**nero_eth** 15:56
I see! This makes sense and clarifies it for me, thanks!
I definitely see your points (e.g. validator hw requirments are better is a good point). So, it's a trade-off between "how realistic we want it for testing vs lowest possible impact on the live network".
Assuming we have a few validators with higher hw requirments, those might be the best candidates to opt-in first, but of course, our "best" nodes opting in could mean that worse nodes receive blocks later too (simply because their best peers are now also busy propagating proofs causing them to turn from "good" to "average" peers).


## Thread: Cranelift as alternative backend for WASM compilation


### 2026-02-04

**marcinbugaj_94168** 14:53
Cranelift as alternative backend for WASM compilation

**marcinbugaj_94168** 14:56
I've been looking into WebAssembly compilation options for our bare-metal RISC-V64IM platform and had an idea that might align with our push for tool diversity and security.

**Quick background on the landscape**

For compiling WASM to bare-metal RISC-V, the main options are:

- **WAMR (WebAssembly Micro Runtime)** - Uses LLVM for AOT compilation, has bare-metal support. This is what we're using now.
- **Wasmtime/Wasmer** - Use Cranelift as backend but target operating systems, not bare-metal platforms.

**The idea: Add Cranelift alongside LLVM**

It occurred to me that we could build a Cranelift-based compilation pipeline alongside our existing WAMR setup. This would let us compile the same WebAssembly with two completely independent compilers and compare the results before acting on them.

This feels like it fits well with the company's drive for diversifying our toolchain and improving security - we'd be able to catch compiler bugs, detect potential compromises, and have more confidence in correctness.

Cranelift is designed to be used as a library for exactly this kind of thing, so using it for bare-metal targets isn't fighting against its design.

**marcinbugaj_94168** 14:56
**What it would take**

This would be a fair amount of work:

1. **Adapt WebAssembly → Cranelift translation** - Wasmtime already does this, we'd need to adapt it for bare-metal
2. **Build the runtime environment** - Memory management, function tables, imports/exports, stack handling
3. **Configure for RV64IM** - Set up Cranelift for our specific instruction set
4. **Integration** - Run both versions and compare outputs

Since we assume that WASM files are audited and from trusted vendors, we can skip a lot of the complexity, e.g. no need for trap handling (bounds checks, division-by-zero checks, etc.) since audited code won't hit these cases (hopefully)

**Performance-wise**

LLVM would stay our primary compiler (better performance). Cranelift would be the validation path - we run both, compare results, and only proceed when they match.

**Just an idea**

Anyway, this seemed like an interesting direction that fits with what we're trying to do as a company. Wanted to get your take on it - does this seem worth exploring further, or should we stick with what we have?

**kevaundray** 14:58
I think this was discussed also with <@381789485777682434> a while back and I think it makes sense if we have more than one language that has llvm as a backend

**marcinbugaj_94168** 14:59
Well, that idea applies only to languages that (can) go through WASM as an intermediate step in the compilation pipline

**marcinbugaj_94168** 15:01
That applies to most languages of interest: C/C++/Rust/Go/C# afaik although an intermediate WASM step introduces significant (3-4x) overhead as compare to direct "native" compilation (language -> target platform)

**marcinbugaj_94168** 15:04
<@427491045308235776> , shall we discuss this idea and potentially/eventually put on the roadmap? It's actually a good time to do that after the experiments in `wasrisc` repository

**kevaundray** 15:28
Is this 3-4x overhead in terms of proving time or cycle count?

**marcinbugaj_94168** 15:28
cycle count

**kevaundray** 15:28
It might be good to quantify the effect on prover time, because it could be less than 3-4x

**kevaundray** 15:28
Last time I was looking at it, I think it was a lot more than that

**marcinbugaj_94168** 15:29
https://github.com/eth-act/wasrisc?tab=readme-ov-file#key-findings

**kevaundray** 15:32
This is 3.7x vs Go's normal WASM pipeline right?

**kevaundray** 15:34
Asking because when I was comparing numbers, I didn't arrive at this conclusion:

> The relatively similar overhead ratios suggest that Go's WASM compiler generates code quality comparable to Rust's WASM compiler

**marcinbugaj_94168** 15:48
> This is 3.7x vs Go's normal WASM pipeline right?
yes, exactly

> Asking because when I was comparing numbers, I didn't arrive at this conclusion
numbers 3.7 for Go (geth) and 2.8 for Rust (reva) as quite close to each other to my taste 🙂

**marcinbugaj_94168** 15:49
and no precompiles were accelerated - everything is done purely in software

**kevaundray** 15:51
Oh these are relative

**kevaundray** 15:51
I think when I ran it, I was considering absolute numbers

**marcinbugaj_94168** 15:57
```
Performance overhead of WASM intermediate step: The ratio of instructions required when compiling via wasmtime versus direct compilation is:
2.8x for reva-client-eth (Rust)
3.7x for stateless (Go)
```

**marcinbugaj_94168** 15:58
The best results for GO were achieved with WAMR (measured on ARM64!! becaue WAMR doesn't work on RISCV). The ratio was approaching 3

**shamatar** 20:44
I was only viewing cranelift as alternative backend for Rust in which most of STFs are written. go’s backend is unique, so it doesn’t share risks with others due to llvm backend bugs. C# compiler is custom, so same thing. But using 2-3 client programs in C++/Rust/Zig and others that use llvm backend gives only partial diversity. I don’t know if C++ (if such STF exists) can be built with GCC, but if yes - I’d prefer it instead

**shamatar** 20:45
Still, all that boils down to CL proof rules. If it’s in general “first N different proofs” irregardless of STF/language diversity, then 3x overhead makes it useless


### 2026-02-09

**marcinbugaj_94168** 13:45
The `wasrisc` experiments measured **instruction counts** without precompiles. What really matters is **proving time**. Since precompiles are expected to have much higher proving time (cost) than normal RISC-V instructions, it would make sense to enhance the benchmark by:
1. Using "hardware" implementations of precompiles in the stateless functions
2. Measuring proving time instead of execution time
3. Using zkVM providers' provers instead of qemu-riscv64

In that real-world scenario, I expect the overhead to be significantly less than 3x (though still >1x). The 3x penalty holds for general-purpose computation without precompiles. To get more accurate results for EF use cases, we'd need to improve the benchmarks by integrating accelerators and using zkVM tools for proving. For EF use cases, ~3x represents the upper bound on performance loss.

**marcinbugaj_94168** 13:52
> go’s backend is unique
Go is known to produce 30% slower code than LLVM/gcc for equivalent logic: https://benchmarksgame-team.pages.debian.net/benchmarksgame/fastest/rust-go.html. By this token it may turn out that Go will lose “first N different proofs” game

**marcinbugaj_94168** 13:53
Given that there are many moving parts (in regards of STF languages and compilers) it could make sense to invest in WASM Cranelift RISCV bare metal code generation - as an experiment or as a research project


## Thread: Is there any way to supply PRNG seed to


### 2026-09-23

**0xrubo** 13:40
afaik, no. still [draft](https://github.com/eth-act/zkevm-standards/pull/42)

**chfast** 13:44
ok thanks, this is exactly my issue. how will this work in practice? the seed will be part of proof params?

**0xrubo** 20:50
i don't think it will be of proof params. but <@548167259521286175> definitely knows more


### 2026-09-24

**taulepton_** 12:59
The idea is that the host will provide a random u64 via the `zkvm_random_u64` host function.


## Thread: L1-zkEVM #8


### 2026-09-09

**wolovim** 18:56
https://forkcast.org/calls/zkevm/008/


## Thread: L1-zkEVM 7


### 2026-08-12

**wolovim** 18:23
https://forkcast.org/calls/zkevm/007


## Thread: Proof orchestration


### 2026-02-23

**kevaundray** 15:58
CC <@466102668138512394> who works on zkboost, <@577788234810130432> <@402080271563751435> for visibility

**taulepton_** 16:27
<@838752311416193084> nice work! Out of interest why did you chose to roll your own distributed proving orchestration framework as opposed to using a pre-existing framework from traditional data industries.

**taulepton_** 16:28
Have you made optimisations that wouldn't be possible in other frameworks?

**taulepton_** 16:29
For example how does it compare to a framework like ray - https://github.com/ray-project/ray

**orion3336** 18:50
Fair question. We wanted a lightweight Rust-native orchestrator that can embed provers in-process, including intermediate parallel operations (think of optimisations we did to better distribute FFTs and MSMs) with minimal data copies when performance matters, or invoke them as opaque binaries when flexibility matters.

**taulepton_** 19:18
Do you have a sense of how much performance gain you achieve using rust-native orchestration with embedded provers / in-process optimisations. It would also be great to get a sense of reliability of push0. How has your experience been operating push0 in production?

I'm trying to get a sense of what direction you think is most practical based on your experience:
- Use an off the shelf orchestration solution like ray with compiled DAG's to match the proving workflow (this comes with off the shelf error handling, work distribution, etc)
- Build a bespoke orchestration solution like push0 specifically for execution proving (probably harder to have feature parity with industry leading orchestration frameworks but possibly more opportunity for optimisation?)


### 2026-02-24

**orion3336** 08:55
On performance: 5ms median orchestration overhead per task, which is <0.1% assuming 7+ seconds proof time. The bigger win from Rust-native is avoiding serialization of large intermediate artifacts when composing proofs in-process.

On reliability: push0 comes with built-in fault tolerance relying on ack and progress (at-least-once delivery) and has been running Zircuit's production proving pipeline since March 2025, processing over 14 million mainnet blocks.

On direction: I'm a bit biased haha but I lean more towards Rust-native for type safety and serialization overhead. Would be happy to lend a hand benchmarking push0 vs whatever ethproofs is considering to use.

On off-the-shelf vs bespoke: ZK proofs are a whole different animal than AI pipelines. Specialization opens room for more optimization but feature parity is a real concern. Perhaps a stepping stone is to compile a requirement set and shop around. Here are push0's requirements from the paper based on our experience:
[attachment: IMG_7078.png]
[attachment: IMG_7079.png]

**taulepton_** 15:25
> The bigger win from Rust-native is avoiding serialization of large intermediate artifacts when composing proofs in-process.

Is this something that is exclusively possible with rust-native orchestration? If I'm not mistaken a lot of python libraries (e.g. numpy) delegate the intensive compute / memory to a C backend. I would assume that a similar pattern can be achieved with rust bindings?

> On off-the-shelf vs bespoke: ZK proofs are a whole different animal than AI pipelines. 

Could you elaborate on this please? From my experience working with Ray, it provides core primitives (Tasks, Actors, Objects) that define your distrubuted context and you can build whatever you want using them. In many cases it is data processing or model training / inference  that is build on top but its not the only thing that can be done. From a high level we have some process (proof generation) that needs to be distributed across a cluster of GPU's and CPU's in an efficient, reliable and robust way. Imo this is very similar to AI workflows even if the implementation specifics differ. 

> Would be happy to lend a hand benchmarking push0 vs whatever ethproofs is considering to use.

It would be great if you could define a framework to perform the benchmarking. It's interesting actually because the performance of different orchestration solutions may differ based on the environement (number of hosts, GPU's, CPU's etc).

> Perhaps a stepping stone is to compile a requirement set and shop around. Here are push0's requirements from the paper based on our experience.

This sounds like a very useful step.


### 2026-03-02

**orion3336** 20:06
re rust native: Not really only exclusively possible with rust native but much cleaner and strong ownership guarantees! With bindings, even zero-copy FFI doesn't save you from maintaining two memory models, you still risk duplicates when the orchestrator needs to inspect, route, or transform witness data. Rust-native keeps you in a single memory model throughout, so no boundary tax, no duplicate risk, and ownership guarantees intact.

on zk proof needs:
Sure thing! From our experience the main needs that drove the design were:

Barrier guarantees: splitting then reconstructing recursive and aggregate proofs in batch with low data overhead.
Multi-queue pipelines: we needed to commit to batch metadata before proofs were ready, finalizing boundaries optimistically and only reverting on failure. This gave us 4x+ improvement over a linear pipeline that blocks waiting for proofs.
Custom collector for ZK-specific synchronisation: all the scheduling semantics ZK proofs need (barrier completion, partition-affine routing, pluggable strategies) are streamlined into the collector abstraction with minimal config changes.

You could probably build this on Ray, but building them natively made more sense than layering them on top of general primitives.

re benchmarking:
We covered latency analysis, fault injection, and memory evaluation in the paper. Our thesis was simple a good orchestrator has low overhead and recovers fast. From our experience network topology and regions have more impact on orchestration overhead than proving hardware, since the orchestrator itself is agnostic to what the prover is doing. Happy to start throwing ideas in a doc and extend it together. Curious what your take is though.. do you see proving hardware having a meaningful impact on orchestration overhead?


## Thread: _Re-thinking Zilkworm's State and


### 2026-06-30

**jsign** 14:29
Thanks for writing this, I'll read it in the next days!


## Thread: https___github.com_ethereum_execution-


### 2026-06-29

**jsign** 12:00
<@425274498732916736> there are other missing cases for invalidity that I would like to cover, like MPT node structure. But if you find those or any other case inspiring to be added, would love to receive any help if your interested :)


## Thread: lack of floating points


### 2026-03-02

**kevaundray** 17:41
Hey, good question -- F and D aren't required for the STF, so we would need a reason to require all zkVMs to support it

**lu_pinto** 18:06
hmm ok, the fact that creates extra work for provers is a valid concern. Just wondering if this is not limiting diversity with some compiler tooling and we should choose to relax as much as possible rather than restricting. But as I said I don't have a valid use case so can't push for that.

Am also thinking, that adding a new supported extension to the standard does not break backwards compatibility for provers I guess, rather than dropping it - so it can be added later if needed.


## Thread: zilkworm-hypercube for bal-devnet-7


### 2026-06-02

**somnergy** 18:36
We have support for bal-devnet-7 with working SP1 hypercube prover with zilkworm as a ready docker image. The code is mostly based on the public zilkworm's alpha-2 release and bits and pieces of Amsterdam PRs curated.

To prove blocks readily use the following template
```
docker run -d --name z6m_prover_bal_devnet_7 --gpus all --rm --network host \
    -v "$PWD:/work:rw" \
    -w /work \
    -e SP1_PROVER=cuda \
    -e RUST_LOG=debug \
    somnergy/z6m_prover:bal-devnet-7   \
    --data-dir /work \
    --service \
    --rpc-url http://localhost:8545 \
    --prove-every 10
```
This is a single GPU prover (as I don't yet have sp1-cluster on this). For small gas blocks it should prove in 10 seconds or so, but for a 200M block it could take more than a minute or even more than 2 minutes. You can adust --prove-every for live proving.

There is also execution-only path, with `--exeucte-every 1`   option that will execute every block and print the cycles and prover_gas.
cc <@944007601400741989> <@427491045308235776> <@425274498732916736> <@745384946310578317>

**somnergy** 18:39
Regarding the code itself: It's fragmented across our internal repo, upstream evmone and probably other places as well. We will merge code in PRs to keep account of the changes. The whole thing should be available in future release. As I understand there are still some changes still to come for Amsterdam.


### 2026-06-03

**parithosh** 06:42
if i have a machine with more than 1 GPU on a single host, would the prover use all GPUs?

**somnergy** 11:25
There is also an upcoming airbender version of this that would very easily support multi-gpu.

This one, unfortunately, would not. Only way i can think of how to do that is to pass to docker a different GPU index and run these staggered.
There is a `--start-block` option (all options can be fetched with `z6m_prover -h`. So i would do `--start-block N --prove-every 2` with docker passed gpu index 0, and `--start-block N+1 --prove-every 2` for odd numbered blocks and so on.

There is sp1-cluster that has support for multi-gpu, i haven't had time to test it out, it had some issues.

