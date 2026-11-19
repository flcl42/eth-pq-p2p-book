# #Keen_to_see_the_final_form_of_eip8025

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-06

**jsign** 20:08
Reg recursive proving, we decided to leave it out of 8025 and mroe for mandatory proofs exploration, since this has some implications for proving performance and downstream effects in guest program definition in execution-specs.

So for 8025 this is why Tau simplified the syncing part recently.

Leave <@402080271563751435>  to provide more details :)


### 2026-10-07

**dapplion** 14:40
the issue is that without recursive proving the current impl is not sound

**dapplion** 14:41
a node that checkpoint syncs into block A, how can it know the validaty of payloads before that initial block? It would have to backfill somehow until when? Also without recursive proving we need sync just to follow the head, as a single missed proof breaks the linkage of validity

**jsign** 16:02
This is mainly a scope decision of 8025 reg proof being optional, given that there are other prover killers that doesn't make relying on proof being unsound anyway (e.g. bytecode code-chunking) is needed anyway.
We wanted to make 8025 as simple as possible to upstream a lot of existing work with the least amount of friction for EL/CLs/specs.

Recursive proving and benefits/implications for CL syncing is definitely somthing that isn't discarded, but not critical for getting most of the benefits of 8025 being upstreamed. We'll definitely work on recursive proving since that's necessary for proper CL-sycning; can def happen in 8025 if ACD is okay with it (since this broadens the scope of the EIP) or we can simply keep it as a further iteration more into mandatory proofs.

**jsign** 16:04
Mainly the argument here is that 8025 should be considered as something simple to be proposed for H* both for CL, EL and specs -- if not prob we're making it harder to be CFIed. 😅 
The north start is quite clear that we keep iterating on the recursive proof style for proofs.

**jsign** 16:07
LMK if this makes sense to you!


### 2026-10-08

**dapplion** 21:21
Without recursive proofs I find eip8025 useless. What's its purpose then?

**dapplion** 21:23
My take is that EIP8025 can allow a fraction of stakers to run without EL at the Gloas fork, reducing cost and giving relief to low powered home stakers for example. But we need the mechanism to be sound.

**dapplion** 21:27
Re-reading the EIP motivation:
- Constant-time payload verification: only applies if you have no EL
- Stateless verification: only applies if you have no EL

To have no EL we need recursive proofs

**jsign** 22:24
<@688748669268132001> here are the arguments for proposing 8025 https://github.com/eth-act/eip-8025/blob/main/ACD.md
The main one is having green-light to upstream changes in to execution-specs, since already all the changes (without recursive proofs) are ~[16k lines of code](https://github.com/ethereum/execution-specs/pull/2268) (I edited the pr description recently) -- not really touching STF, but new prover artifacts lead to new fields in eest fixtures; so it is mostly a lot of internal testing infra changes.

We haven been working on this for quite a lot of time with more than 15 official EEST releases plus two benchmark releases. We feel this is mature enough to plant a flag and propose upstreaming the changes.

If we don't do this, it will be hard to keep rebasing such a big branch for more than a year (at a minimum), plus trying to create further branches to understand how zkEVM interact with other upcoming changes (like PBT) which will live in other branches. (So we would have to rebase a separate branch on top of another separate branch). 

For now we feel is safer to propose these 16k lines as they are today, and we can definitely keep iterating on recursive proofs in execution-specs (and benchmarks and understand implications) afterwards more towards mandatory proofs.

Maybe from the CL angle 8025 looks simpler from the spec side; but from the EL-specs isn't really a trivial change, so we want to derisk already settling all the work that we know is solid and properly tested and refined.

**jsign** 22:26
The work on zkEVM project isn't done with 8025 alone. We still need to go further with recursive proving which not only has EL-spec changes but also zkVM design implications, know how that affects performance improvements, potential repricings of opcodes, wait for PBT code chunking, etc. So I wouldn't say we should need the endgame be 8025; that's the main reason is named "Optional" since even with recursive proofs, you can't still call it done. That's a separate goal we call "Mandatory proofs" in a future fork.

**jsign** 22:29
> To have no EL we need recursive proofs
And to be clear: 8025 EIP text explicitly clarifies no CL is allowed to attest using proofs; so 8025 does not allow not having an EL since isn't safe yet.


### 2026-10-09

**dapplion** 05:07
First I want to appreciate and celebrate your work all the zk teams work. I's absolutely crazy what has been achieved in such a short amount of time

**dapplion** 05:08
In your opinion and thinking ambitiously / long term, what's left to make eip8025 sound?

**dapplion** 05:52
Without recursion, a node that checkpoint syncs can't easily check validity of the payloads prior to the initial checkpoint sync block. CL clients are built on the assumption that ELs do that in the background with optimistic sync. Changing this would be a quite big refactor. This is a strong argument for recursive IMO

**dapplion** 05:53
Zisk team claims that the can easily do recursion today with 200ms of added latency and it's something they want anyway for the other systems using their proofs (rollups)

**dapplion** 05:59
Without recursion we need to implement proof sync in Lighthouse, which is a significant effort of ~5k lines, plus having to persist proofs bloating storage (retention window x supported proofs types (say 4) x ~0.25-1MiB = 7-29 GB / day based on retention period

**jsign** 12:15
- Proof recursion, since today's 8025 doesn't have a scalable way to sync up nodes. The amount of bandwidth require to pull individual proofs is too big. (i.e. mainly what you're focusing on this convo).
- The above has implications for zkVMs to support recursive proofs. Yes, Zisk has this; but isn't clear for others and not yet part of the standards. (Although we can do it).
- Recursive proving  requires even more performance measurements since the 2-out-3 policy requires a much tighter proving time for every 3 candidates. Also, this means provers **must** also generate the 3 proofs, even if they 99% of hte time propagate 2. The third one shoudl be as performant as the two fastest. You can't avoid proving the slowest one since the recursion forces you to always have the prevous one even if you only use it 0.01% of the time.
- A network reorg has also implications on how a prover can recover from proof creation, since now they might need to create a new chain of proofs for 3 guest/zkvms in a short amount of time.

Leaving aside recursion:
- Some opcodes and precompiles in the EL layer need repricing, since there are tail-risk prover killers that we know are possible. So we need another EIP to do proper repricing such as worst-case blocks won't halt the network liveness.
- We have to as much FV as possible in zkVMs and guest programs, since attestors will rely on 2-out-3 proofs. Soundness is critical since most of the network will be attesting using those.
- We have to double-check if we need prover incentives, or can be consider a cost paid by block rewards + MEV. Not clear yet. 
- We have to see if L1 keeps pushing the gas limit and this fits the low-ish hw requirements we want for provers.

**jsign** 12:17
Most of these things are more on the "Mandatory proof" box in the strawmap. 8025 is mainly about a million other things that don't depend on solving those problems, and upstreaming the work safely to CL, ELs, and specs.

If not, we leave absolutely everything to "Mandatory proofs" and is a huge EIP with a lot of risk and work to maintain until then, when we know a lot of engineering things are already mature and safe to upstream.

**taulepton_** 14:02
I think we can work on recursive proofs in parallel to EIP8025. <@688748669268132001> has kindly offered to lead the initial engineering exploration on the recursive proofs approach. I will write up an issue capturing all the context I have thus far and the gaps that currently exist and share this for us to collaborate on and for <@688748669268132001> to run with.

I have high conviction that recursive proofs are a no brainer for ethereum but agree more work needs to be done to get things in place before we have conviction to recommend them as the baseline. Hopefully dapplions work can help fill the gap that currently exists

