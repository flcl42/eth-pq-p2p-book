# #8037-state-creat-gas

Eth R&D Discord, category: EIP-development. Source: github.com/ethereum/eth-rnd-archive.


### 2026-05-15

**draganrakita** 14:34
On EIP-8038 we should talk what do to with call stipend and sstore stipend guard. Idea for it was that callee can trigger a log if needed but with transfer logs already added in Amsterdam this looks silly. Should we completely remove call stipend and sstore stipend guard?

**m0_ox** 15:45
This adds some new boundary to BALs as without the stipend you cannot do the implicit  [read] on `sstore` (read doesn't show in BAL if not enough gas for stipend). So we'd have to address this new boundary condition that is no longer based on whether you have the stipend or not.

**m0_ox** 15:46
Is there a benefit to removing these?

**draganrakita** 18:15
I dont follow this, stipend does not effect `sload` but just `sstore` and with 2d gas (state gas) it is not effective any more, so there is not a lot of propose there. About BAL it should be similar to sload first static gas then dynamic one.

**m0_ox** 18:19
Currently,  for `SSTORE`, if you don't have enough for the stipend then you don't even [read] the slot to determine the starting value. Without the stipend, the [read] happens every time. This is what I mean.

**m0_ox** 18:20
sorry by implicit sload I meant implicit read 🙂

**m0_ox** 18:39
Yeah I see, this is replaced with the cold / warm check which becomes the new boundary. I see the reasoning now. We just remove the stipend boundary from BAL test cases and check gas for cold / warm instead. I don't think this is a big change in the tests.


### 2026-05-18

**draganrakita** 08:23
Exactly, stipend is strange one, and clanker says stipend was introduced so logs can be send (but we already are going to do it with transfer logs) and stipend guard for sstore was added so no sstores could be performed.

**draganrakita** 08:28
hm on second thought, this could be breaking change is callers sets gas_limit=0 and calls some contract that expects to have at least 2k gas

**sky.cactus** 08:31
This has been the fear with changing the stipend in the past I believe.

**garyrong** 08:54
Hey guys, a question for floorDataGas in the EIP-8037.

In the https://eips.ethereum.org/EIPS/eip-8037, it specs that

- floor is not greater than 16M `Concretely, max(intrinsic_regular_gas, calldata_floor_gas_cost) <= TX_MAX_GAS_LIMIT`
- `tx_gas_used` is inflated with floor after refund
- `block_output.block_regular_gas_used` is also inflated with the floor

There is a conceptual question: shall we apply the floor on the regular gas or the total gas usage?

According to (2) and (3), it looks like we are applying the floor on the total gas usage (reguar + state), but for (1), any particular reason to cap the floor with 16M? The total usage can definitely be larger than 16M. I feel there is a inconsistency

cc <@968526635735326741>

**misilva73** 11:57
The point of that 1. check is to confirm that the intrinsic costs of the tx fit within the EIP-7825’s transaction cap, which includes the tx base costs, call data cost, access list cost and the regular components of create tx cost and authorizations costs. If we don't have that check, someone would create a transaction with more call data than the allowed 16M. At the same time, we should not include the state costs of create and authorizations in this check because those componenets can go above 16M

**misilva73** 11:58
I don't see how this would be inconsistent. Can you maybe give an example to illustrate?

**garyrong** 12:11
OK, so currently calldata_floor_gas_cost is purely part of the regular gas cost. If we enforce `max(intrinsic_regular_gas, calldata_floor_gas_cost) <= TX_MAX_GAS_LIMIT`, then the maximum regular gas usage can never exceed 16M.

We can always ensure the initial regular gas allowance is sufficient to cover the floor cost. 

- If GasLimit <= 16M, state reservoir is 0, RegularGasAllowance >= floor cost is always true
- If GasLimit > 16M, state reservoir is non-zero, RegularGasAllowance == 16M and it's always greater than floor cost

So at the end of transaction, if the floor cost is not reached somehow, we can always deduct the diff from the regular gas budget

**garyrong** 12:39
QQ, if floor is not reached and state reservoir is non-zero, we still deduct the diff from the regular gas right?

**misilva73** 15:29
I am not sure what `RegularGasAllowance` in your example is. Can you clarify?

**misilva73** 15:37
Also, now that I am thinking a bit more about this, having the floor cap depend only on regular gas maybe the safest approach as the set of blocks that hit the floor would be higher than using the total gas used. 

This would also make the block accounting more aligned with the tx-level accounting.

**misilva73** 15:38
But this is independet of your point, Gary, which I haven't yet fully understood


### 2026-05-19

**garyrong** 03:52
Consider a transaction with the following gas configuration:
  - Total gas limit: 20M
  - Regular gas: 16M
  - State reservoir: 4M
  - Floor gas: 15M (the minimum the transaction must be charged for)

After execution, the actual gas consumption is:
  - Regular gas used: 12M
  - State gas used: 2M
  - Total used: 14M

Since 14M is below the 15M floor, an additional 1M gas must be charged to bring the transaction up to the floor. Which bucket does this 1M come from?

**garyrong** 03:53
I guess the answer is it should come from regular, just want to confirm

**misilva73** 05:18
Ah, got it. Yes. It should go to regular. I can add a comment clarifying this in the EIP

**garyrong** 06:42
> State-gas accounting for CALL* and CREATE/CREATE2 operations is performed right before the respective call frame. 
> 
> **If the respective call frame reverts or halts exceptionally, the charged state-gas is refilled back to the state_gas_reservoir and execution_state_gas_used decreases by the same amount**.
it's ambiguous.

For Call, it's possible to terminate it earlier if (1) depth is too deep (2) insufficient balance for transfer. In these two scenarios, if transfer value is nonzero and destination is empty, the pre-charged account creation should be refunded, otherwise either the account creation will happen regardless of the execution result, or the account creation is never pre-charged so it shouldn't be refunded

**garyrong** 07:39
btw, at the block-level accounting, the contributed regular gas is inflated with the floor.

> block_output.block_regular_gas_used += max(tx_regular_gas, calldata_floor_gas_cost)
> 
in my example, the regular is 12m, state is 2m, floor is 15m, then
-  tx_gas_used is 15m (correct)
- block_regular_gas_used += max(tx_regular_gas, calldata_floor_gas_cost) (the entire floor is added, 15m, the actual regular gas used is 13m, 12m + 1m floor inflation)
- block_state_gas_used += tx_state_gas (2m, it's correct)

the block_regular_gas_used may be over-reserved

**draganrakita** 10:19
Small clarification on EIP-8038: https://github.com/ethereum/EIPs/pull/11696

**draganrakita** 11:57
On EIP-8038 `Special case for EXTCODESIZE and EXTCODECOPY`  i think we should just add static cold read for bytecode (warm cose does not cover it).

It is strange opcode as for some warm accounts (warmed with BALANCE opcode) there would be no need to load bytecode, so bytecode would be cold. But on other case if account is warmed with CALL we would load bytecode.

So adding static cold cost for reading bytecode would overcharge it in some cases but we would not need to introduce a notion of cold/warm bytecode load.

**misilva73** 12:13
This is an interesting point. I didn't know that if the account is warmed with BALANCE no bytecode is loaded. Is this behavior consistent accross clients?

**draganrakita** 12:15
we didn't load the bytecode as there was no need (balance was only needed), not sure if this is consistent with other clients. hm i see what you mean, every account load assumes that bytecode is loaded.

**misilva73** 12:16
To make sure I understand, are you saying that we can have an unsucessful CALL before entering the the new frame? And, in that case, we should also clarify that case and refill the reservoir

**misilva73** 12:18
Yeah, I think you have a point there. I am starting to think we should change it to:

```python
tx_gas_used = tx_gas_used_after_refund + max(0, calldata_floor_gas_cost - tx_regular_gas_after_refund)
```

What do you think, <@755913785620824175> and <@796570016966770688> ? Do we have test cases covering this?
Also curious about your thoughts on this, <@792404665068158998> : should the call data floor be compared against the regular gas or the regular + state gas?

**spencer_tb** 12:41
> To make sure I understand, are you saying that we can have an unsucessful CALL before entering the the new frame? And, in that case, we should also clarify that case and refill the reservoir

We do this in EELS and have a tests: `test_call_stack_depth_returns_reservoir`/`test_call_insufficient_balance_returns_reservoir`. So would be in favor of clarifying this behavior!

**misilva73** 12:44
So, you are saying that the current spec uses `tx_gas_used = tx_gas_used_after_refund + max(0, calldata_floor_gas_cost - tx_regular_gas_after_refund)` instead of `tx_gas_used = max(tx_gas_used_after_refund, calldata_floor_gas_cost)`?

**spencer_tb** 12:48
Sorry updated the above comment, was for other point. For this I just updated the spec locally, and refilled the tests. They all pass so we do not have test cases covering it. No strong preference on updating it but does it mean we have the case now where `tx_gas_used > tx.gas`?

**misilva73** 13:01
> does it mean we have the case now where tx_gas_used > tx.gas?

Yeah, this is the problem of doing `tx_gas_used = tx_gas_used_after_refund + max(0, calldata_floor_gas_cost - tx_regular_gas_after_refund)`. If a big portion of the gas is used for state creation (which could happen in contract deployments), then tx.gas may not be enough to cover the floor plus the state creation costs. So, I guess we need to use `tx_gas_used = max(tx_gas_used_after_refund, calldata_floor_gas_cost)` afterall

**garyrong** 13:39
Yes, that's exactly what I meant. The call will terminate early if the call depth is exceeded or the caller has insufficient balance for the transfer. In these cases, account creation will not occur, even if it otherwise would have (i.e. the target account is empty and the transferred value is non-zero, so account creation gas has been pre-charged).

However, the wording in the spec feels a bit misleading. Except for the two scenarios mentioned above, account creation will still occur regardless of whether the call frame itself eventually succeeds or reverts.

**misilva73** 13:42
I will updade the EIP

**ben_a_adams** 13:58
This is why had the NOCODE variant 😅

**chfast** 14:01
This part of the spec is dead code now with fixed CSPB.
[attachment: image.png]

**chfast** 14:01
30M of prev limit can easily handle 16x SSTORE.

**misilva73** 14:02
CPSB is fixed, but can be updated with forks. I would prefer to keep this for future maintainability

**chfast** 14:04
this kind of future proving usually goes sideways. Ask Toni about calldata tokens.

**chfast** 14:07
Main problem is that this is not testable right now. So we can leave it in the spec, but we also have to test it every time the CSPB changes.

**misilva73** 14:08
Why is it not testable?

**chfast** 14:08
All tests pass with the prev 30M limit.

**misilva73** 14:14
I see. And what is the downside of keeping the new system call limits?

**misilva73** 14:16
Data floor cap block accounting

**draganrakita** 14:31
This is why had the NOCODE variant 😅

**omerfirmak** 17:56
Quick question about 7825 and 8037 interaction. The idea behind 7825 was to avoid big txns that consume the entire gas limit of the block. But with 8037 we are back to allowing huge txns that consume a lot of state gas. Wouldn't it make sense to limit tx.gas_limit to 2 * TX_MAX_GAS_LIMIT instead of allowing it go unbounded?

**omerfirmak** 20:13
Quick question about 7825 and 8037 interaction. The idea behind 7825 was to avoid big txns that consume the entire gas limit of the block. But with 8037 we are back to allowing huge txns that consume a lot of state gas. Would it make sense to limit tx.gas_limit to something like 2 * TX_MAX_GAS_LIMIT instead of allowing it to go unbounded?


### 2026-05-20

**misilva73** 07:20
Two thoughts on this:

- What "unbounded" buys an attacker is modest. The block-level state-gas cap already bounds the worst case at one block's worth of state. Whether that's consumed by one tx or several doesn't change the disk work the network has to do (unlike regular-gas, where a single long-running tx is meaningfully worse than many short ones). The cap on state-gas would mostly impact blocking building, not validation. 
- A 2x cap (~33.5M) would break the main use case the reservoir model exists for. A max-size 24 KiB contract needs ~37.6M state-gas just for code deposit (24,576 × 1530), plus ~183.6k for the new account and a ~5M constructor budget, which adds up to around 43M total. 2x doesn't cover that.

We could derive a cap from the deployment worst case (e.g., `MAX_DEPLOYED_CODE_SIZE × CPSB + intrinsic + constructor_budget`), but I don't think the added complexity is worth it — it's another parameter to justify and maintain for a fairly small marginal benefit over the block-level cap.

**misilva73** 07:46
To pick up on the call refill clarification and the call data floor cap update, I created this [PR](https://github.com/ethereum/EIPs/pull/11706). Would be great to get <@755913785620824175> and client's feedback, specially as the call data floor make lead to implementation and test changes

**misilva73** 07:51
I just reran the analysis and now Erigon is performing on par with all the other clients. This means that based on the current numbers, we don't need to change any prices to these opcodes 🎉
[attachment: gas_costs_by_client.png]

**garyrong** 08:02
Looks good to me. By the way, I want to correct one of my earlier statements regarding the interaction with the calldata floor cost. Marius pointed out that:

Gas may be moved from the regular reservoir to the state reservoir through a pattern where state is created and then later canceled within the same transaction. 

In this case, although the regular gas budget is initially sufficient to cover the floor cost, it may become insufficient by the end of the transaction, requiring the remaining floor charge to be deducted from the state reservoir instead.

**garyrong** 08:06
The clarification will be appreciated that: in this case (part of floor cost is charged from the state reservoir), will this part be counted as state gas usage or regular gas usage?

**misilva73** 08:40
I don't think this will be an issue with my formulas. `tx_regular_gas` and `tx_state_gas` are separate of the accounting done in `gas_left` and `state_gas_reservoir`, as they record the net costs for regular and state gas. So, independently of whether gas moves from `gas_left` to `tx_state_gas`, the final `tx_regular_gas` and `tx_state_gas` are the same.

**draganrakita** 10:55
block-level regular gas

**garyrong** 11:38
[attachment: message.txt]

**garyrong** 11:38
An example from claude

**garyrong** 11:38
in this example, the state-used will be non-zero

**garyrong** 11:38
i don't think it's logically correct ...

**spencer_tb** 11:40
I feel like this change contradicts the guiding principle of 7778, that refunds reduce what is charged to the user, not what the block counts.

The key change here as I understand is:
```
# Currently
tx_regular_gas = intrinsic_regular_gas + execution_regular_gas_used
block_output.block_regular_gas_used += max(tx_regular_gas, calldata_floor_gas_cost)
```
To the following:
```
# Proposed
tx_regular_gas = tx_gas_used − tx_state_gas
block_output.block_regular_gas_used += tx_regular_gas
```
With the assumption (or principle) that block accounting and tx accounting should align, i.e. `tx_regular_gas + tx_state_gas` should equal `tx_gas_used` per tx. But to me this goes against the principle of 7778 as `tx_gas_used` should be the users costs after the refund is subtracted

The original concern feels more like a feature than a bug to me, personally I'm happy with how it is spec'd but maybe I'm missing something. Would be keen to get <@830368514225340436>'s take here!

**misilva73** 11:55
I have a caveat for how to implement this after 7778, which would exclude the refunds. It is int he PR

**gurukamath** 14:25
It looks like in cases where
`tx_gas_used_before_refund > calldata_floor_gas_cost > tx_gas_used_after_refund`
this PR violates EIP-7778. In the sense that it discounts refunds while accounting for block regular gas.
 
In such cases, if we wanted to respect the rules of EIP-7778, we ought to have 
`tx_regular_gas = tx_gas_used_before_refund - tx_state_gas`

Instead, we end up accounting 
`tx_regular_gas = calldata_floor_gas_cost - tx_state_gas` (which is lower)

And then `block_output.block_regular_gas_used += tx_regular_gas`

**spencer_tb** 14:31
Tagging this thread: https://discord.com/channels/595666850260713488/1506199660224839860

**gurukamath** 14:35
Should the block level accounting for regular gas in a post EIP-7778 be something like

```
tx_regular_gas = max(tx_gas_used_before_refund, calldata_floor_gas_cost) - tx_state_gas
```
Which I think is identical to what we had earlier

**draganrakita** 15:01
`tx_regular_gas` is gas added to `block_output.block_regular_gas_used` so idea is to remove floor_gas from this as it does not represent the gas used in CPU.

**draganrakita** 15:01
floor gas should only be used to calculate `tx_used_gas` (gas used in receipt and user fee)

**gurukamath** 15:05
This is a separate and important point that  warrants discussion. However, if we decide to not include call data floor in the block gas accounting, this should be specified in EIP-7778 since it is part of the scope of that EIP

**draganrakita** 15:06
This is the point that <@402853454126776320> made/found, and i kinda agree to it. Both EIP-8037 and EIP-7778 touches how block gas is calculated so i dont really mind where it is put. But yeah having discussion about it makes sense.

**misilva73** 15:10
Yeah, happy to put it in 7778 and leave 8037 as is, if people prefer.

**draganrakita** 15:18
Btw i guess these changes will take effect in glam-devnet-5 (if other clients agree with it)

**spencer_tb** 16:07
Yeah all changes now should go to glam 5, unless consensus critical for bal-denvet-7/glam-dev-4 imo


### 2026-05-21

**garyrong** 07:12
https://github.com/ethereum/EIPs/pull/11715 i submitted a pr for improving the auth gas accounting

**garyrong** 07:14
Specifically it can handle the scenario such as: `a->0->b`. In the current spec, the `0->b` will be charged for auth-base state cost, but it shouldn't as the net state is not changed

**chfast** 08:44
New bug: https://github.com/ethereum/execution-specs/pull/2892

**chfast** 10:16
<@360491619402776577> can you check?

**spencer_tb** 10:23
Don't know how didn't match the EIP here, looks correct! Will add it in the next release


### 2026-05-22

**chfast** 10:45
Bug in evmone and besu (unconfirmed): https://github.com/ethereum/execution-specs/pull/2898

**chfast** 10:46
I'm not testing any more until these are fixed.


### 2026-05-25

**chfast** 08:51
<@360491619402776577>  Can you potentially fix it before new EEST release? "No" is fine, I just need to plan my week.

**mariusvanderwijden** 09:06
Sorry, today is a public holiday I can check it tomorrow


### 2026-05-26

**mariusvanderwijden** 06:29
Yep it looks okay to me

**mariusvanderwijden** 06:29
<@755913785620824175> ^


### 2026-06-01

**garyrong** 01:22
<@425274498732916736> <@429719902363058177> <@316280621783580673> https://github.com/ethereum/EIPs/pull/11715 any thoughts on the changes of authorization state gas refund?

**chfast** 06:08
<@954738828445372416>  ^^^

**misilva73** 08:24
I think this would be a good topic to discuss on ACDT today. Can you attend, <@402853454126776320> ?

**misilva73** 08:56
FYI, I did the some more fixes to the 8037 EIP and the [PR](https://github.com/ethereum/EIPs/pull/11706) is being merged. These are changes that would go in the next glam devnet.
<@755913785620824175> , it includes a clarification for the charging of CREATE/CREATE2 to existent accounts. Do we have a test for this case?

**garyrong** 09:57
Yes, i will be there

**draganrakita** 10:04
Didn't dive in the details, but idea makes sense, and it is okay to add.


### 2026-06-03

**lu_pinto** 10:58
Hi I was looking into the EIP-8037 implementation in besu and notice something that looks weird to me. The worst case for EIP-7702 is charged to intrinsic state gas but then after processing them, whatever was overcharged is given back via reservoir. I feel this is unfair as it misallocates funds from compute to state. I wrote a hack md to illustrate the case: https://hackmd.io/@yLS7PKbzTHyB7H_THgC9Cg/ByN9odTgMg


### 2026-06-04

**garyrong** 06:27
A potential EIP conflict between the 7928 and 8037, <@968526635735326741> <@1126229231572094976>  <@429719902363058177> <@425274498732916736> <@316280621783580673> <@954738828445372416> Please take a look.

https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/BJmFYqCeGl


### 2026-06-05

**garyrong** 07:12
Can we give some priority to this potential issue? It blocks the merging for us and would be nice to finalize the spec first


### 2026-06-08

**misilva73** 08:48
I agree with Gary's proposal. We should move this to "charge-at-access", i.e.,  we move the CALL*/CREATE account-creation charge into the post-state phase at the access point, matching lines the SELFDESTRUCT mechanism. The fail-before-access refund logic disappears (no charge occurs); frame-revert refunds stay on the unified rule.

How are specs and implementations doing it atm? Are they aligned with the 7929 or 8037?

Happy to bring it up on ACDT today

**chfast** 15:12
Seems none of the implementations is respecting "After an exceptional halt, state_gas_reservoir is reset back to its value at the start of the child frame", or I don't understand it. I read it as: in case of failure other than REVERT, we don't apply gas spilling quirks. This way it make more sense to me. <@968526635735326741> <@402853454126776320> <@429719902363058177> <@360491619402776577> <@954738828445372416> <@755913785620824175>

**misilva73** 15:21
As an example, if we have gas_left=5 and reservoir=10 in the call frame at the start and the call reverts, I would expect the final accounting to be gas_left=0 and reservoir=10. Is this not how it is being implemented?

**chfast** 15:29
it can also end with gas_left=0, reservoir=12 if there was 2-gas spill inside the inner call.

**misilva73** 15:31
This would lead the issue we discussed during interop where depending on where the revert happens inside nested call, the final accounting can be different. It needs to be gas_left=0 and reservoir=10.

**misilva73** 15:32
Here is my report on this: https://github.com/misilva73/evm-gas-repricings/blob/main/reports/eip-8037/eip-8037-gas-accounting-cases.md

**misilva73** 15:35
Cases A and C have different gas costs, which is a problem.

**chfast** 15:39
By the same paragraph in the spec, case A should end with (0, 5) (reset reservoir to the value you started with).

**misilva73** 15:45
that is correct

**lu_pinto** 17:05
I would say leave the behaviour as is and follow the same principle.
From what I've seen, we already need to check the callee account when doing a CALL to check whether the account exists or not for charging the right cost even before EIP-8037. So this needs to OOG at the caller frame. What's good about this is that the child frame doesn't have to see its CALL frame gas budget decrease while in the frame because it has to pay for its creation.

For CREATE we don't need the account until we are in the initcode, so the account is first accessed in the initcode child frame. I would charge state gas there. That's ok since there are no gas caps in CREATEs as there are in CALLs.


### 2026-06-09

**garyrong** 07:54
I also reached out to Maria for clarification on the same issue.

I think there are a few possible approaches on the table:

- Reservoir-based refund: all pre-charged state gas is refunded back to the reservoir. In the case of an exceptional halt, the final reservoir becomes: reservoir_remaining + state_refunds.

- Source-based refund: state gas is refunded back to the source it was originally charged from.

- Reservoir-based refund + frame-level reservoir resetting: all pre-charged state gas is refunded to the reservoir, but upon an exceptional halt, the reservoir is reset to its initial value for that frame.

I guess (3) is probably easier to reason about. For (1), as Maria pointed out, the ultimate gasUsed may vary depending on the ordering between state-gas charging and the exceptional halt. Since gas is moved from the regular gas pool into the reservoir and any amount that has already spilled over is preserved. For (2), in the event of an exceptional halt, the regular-portion of state gas is returned and preserved and all other regular is fully burnt, it's a bit hard to reason about.

**chfast** 08:02
Yes, I also like 3 the most: same implementations complexity but we keep properties of calls ending with exceptional halt. 

Option 1 (and all current implementations) has "reservoir inflation effect". I dig up the spec history and this PR "clarifies" it into 1. https://github.com/ethereum/EIPs/pull/11328. However, this wording hasn't survived in the current spec and now this is vague again.

**chfast** 08:25
Moreover, I think we can restore the same property also for REVERT. At the end of a frame we have all information needed to compute the spill amount and we can return it to the regular_gas_left.

**garyrong** 08:49
Well, in this case I think we need to go (2)?

For Revert: we calculate the spilled over portion and give it back to the original source (regular)
For Halt: we calculate the spilled over portion  and burn it alongside the regular

**lu_pinto** 08:55
IMO It would be nice to have a step by step description in the EIP of what's happening at key points of the execution: top-level frame enter boundary, frame.depth >=1 enter boundary, individual instruction execution, frame return (success, halt, revert). I also agree that it is not very clear to the reader what's actually happening. I know it is a lot more work but this EIP deeply changes things and it's not easy to reason about with a general description.
This is even a win long term, as for people and AI agents reading the spec after the fork to reason what's actually happening in the EVM.

**garyrong** 08:57
Re-iterate the two approaches on the table then:

- Reservoir-based refund: all pre-charged state gas is refunded back to the state-gas reservoir.
  - In the case of an exceptional halt
    - reservoir = reservoir_remaining + state_refunds
    - regular = 0
  - In the case of a revert
    - reservoir = reservoir_remaining + state_refunds
    - regular gas is unchanged

- Source-based refund: state gas is refunded to the source from which it was originally charged.
  - In the case of an exceptional halt
    - reservoir = reservoir_remaining + state_refunds - spilled
    - regular = 0 (spilled is also burnt)
  - In the case of a revert:
    - reservoir = reservoir_remaining + state_refunds - spilled
    - regular = regular_remaining + spilled (spilled is preserved)

**garyrong** 09:19
https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/H1jEE_0xfl

**chfast** 09:39
I wasn't sure what 2 means 🫣, but yes. But this consistency should be on the call level. On the instruction level we still have regular→state gas transmutation.

**chfast** 09:41
I think you are asking for EIP implementation in markdown. This almost never works if you cannot execute and test it.

**garyrong** 09:45
> On the instruction level we still have regular→state gas transmutation.
any particular reason? Shall we keep the consisntency and all use source-based refund?

**chfast** 09:49
I have a feeling we visited this path already and somehow decided not to do it. But if this is possible, why not.

**garyrong** 09:51
Yes, i remember <@968526635735326741> mentioned it may be exploited? But I don't understand why it's possible. Anyhow, I just try to use the unified rule if possible. I would appreciate if everyone can also share the preference of this two approaches in general.

**chfast** 09:56
I'm all in.

**misilva73** 10:02
What I recall from the interop discussions was the following. The issue of giving the state refill to the place where it was taken from was mostly implementation complexity. While giving the refill back to the reservoir always had the issue of allowing transactions to move gas from gas left to the reservoir. At the time I did not have a strong view on either option, but I remember <@429719902363058177> was very in favour of doing the reservoir refill.

**misilva73** 10:04
The only thing I felt strongly about was that the case I share above where depending on the place where the recert happened within nested calls, the total ga used would be different. That cannot happen. So, we added that exception for reverts where the reservoir is set back to it's original value

**chfast** 10:40
If this paragraph is suppose to do so, it is hard to follow and all implementations decided otherwise.
[attachment: image.png]

**chfast** 10:41
<@429719902363058177> you have two counters in your state gas implementation?

**misilva73** 12:43
This is an issue then. We need to check in the specs and tests and ensure we are catching this case. <@755913785620824175> , can you help to confirm this?

**chfast** 12:47
This is covered by ~100 tests already, we may miss direct asserts though. But the spec clarification (now lost) picked the opposite direction and the execution-specs followed. I'm heavily confused now. It looks like nobody has full overview of the spec any more. https://github.com/ethereum/EIPs/pull/11328

**lu_pinto** 12:48
definitely not implementation in markdown, it is not the intent. Just think a more detailed specification would be beneficial that's all.

**garyrong** 13:16
> The issue of giving the state refill to the place where it was taken from was mostly implementation complexity.
I will try to evaluate the complexity tomorrow.


### 2026-06-10

**chfast** 08:03
<@755913785620824175> <@968526635735326741>  There are two interpretations to the initial tx gas inclusion check. https://github.com/ethereum/execution-specs/pull/2892. As this is now covered by EEST, I expect some EVMs to fail new tests.

**misilva73** 08:13
We discussed this some time ago and decided to simplify this check. I think we should use the EIP version.

**chfast** 08:15
Can you check if what I modified is what you want.

**spencer_tb** 08:19
What we do in EELS atm is not what the EIP text says, and that PR aligns the 2 from my understanding

**misilva73** 08:22
Yes, your PR looks correct to me. I will comment there

**chfast** 08:26
Should I also update existing tests to match the modified implementation?

**spencer_tb** 09:14
That would be helpful! 😄

**chfast** 10:01
done


### 2026-06-11

**garyrong** 03:31
Hey guys, I have a proposal to move the account-creation state gas **out of intrinsic gas**.
  
Currently, for a contract-creation transaction, the intrinsic gas unconditionally pre-charges the account-creation state gas, and refunds it if the creation fails. The issue with this mechanism is that it assumes the destination never exists beforehand, which is not always true: the target address may have been pre-funded in which case no account creation actually happens.

I propose to remove the account-creation state gas from intrinsic gas, and only charge it when an account creation actually happens. Combined with my previous proposal for the Create/Create2/Call* opcodes, the spec around account-creation state gas charging becomes:
  
- Creation tx, Create, Create2: charge the account-creation state gas when the account is actually created (the destination does not **exist** beforehand).
- Normal tx, Call*: charge the account-creation state gas when a non-zero value transfer targets an **empty** recipient.
- In all cases above, the charged state gas is refunded if the frame fails in the end.

Since the ordering between the state gas charge and a potential exceptional halt matters:
  
- For Creation tx, Create, Create2, the charge happens after the collision check and before the init code execution.
- For Normal tx, Call*, the charge happens after the sanity checks (call depth, balance, etc.) and before the value transfer.

This gives a single uniform rule at all depths: no special-casing of the top-level frame, and no refund path in intrinsic gas.

**draganrakita** 09:58
Catching up to the chat, was on vacation last few days, and previous week was a cowork.

**draganrakita** 10:05
It felt strange if we move it at the end of the call and then caller needs to do a math and leave necesarry gas for this.

**draganrakita** 10:08
My thinking at that point of time was to not discard the gas, gas imo should represent the amount of cpu/state used with halt we are getting empty gas. But i didn't take into consideration that this removes a edge cases on where state gas is spend, this should be good enought reason to not do refill on halt (but just on REVERT)

**draganrakita** 10:10
Yeah i have i64 `state_gas_spend` and u64 `reservoir` that is tracking the EIP-8037 [here](https://github.com/bluealloy/revm/blob/f1554a6cf0ed8fd25f716eb6eec2a4bbdba9fa3b/crates/context/interface/src/cfg/gas.rs#L16-L25). And on child frame ending, it is send to parent like [this](https://github.com/bluealloy/revm/blob/f1554a6cf0ed8fd25f716eb6eec2a4bbdba9fa3b/crates/handler/src/frame.rs#L566-L567).

**chfast** 10:31
I noticed this in my impl too. From the first look, this is a nice change.

**chfast** 10:31
No vacation during 8037 development.

**chfast** 10:35
This doesn't propose any changes to the charge part: we charge at every instruction and OOG immediately. The proposal is: when you refund/refill state gas (due to REVERT, exceptional halt or negative gas accounting) you refund it to the sources (state_gas_reservoir, regular_gas) where you charged it from.

**chfast** 10:37
I know this is implementable at frame end (because you also have frame start values). Not sure for instruction level yet.

**misilva73** 10:38
I think if you agree that implementation-wise this is ok, then I would also support this change. I think it would simplify the revert edge case and avoids the problem of moving gas from gas left to the reservoir

**draganrakita** 10:39
but there is no revert edge case here

**draganrakita** 10:40
This new proposal basically moved gas from child state gas to parent gas left, and this is strange

**draganrakita** 10:43
Impl wise, it is small change for me, so the question is what is more "correct" here. I dont have strong opinion, but lean on putting it in parent reservoir.

**chfast** 10:45
Only in the case where the child state gas was created out of nowhere (by spill refund). The full proposal (at instruction level) it removes the regular→state gas transmutation effect.

**draganrakita** 10:47
wdym by removes regular→state gas, if the sstore created the state, state gas should be incremented but regular gas could be consumed, I am not sure if we can remove this link.

**chfast** 10:56
true. but when the state increase is later reverted, you get back state gas although you spent regular gas. e.g. you can get more state gas out of a call than you started with.

**draganrakita** 11:07
I guess if call REVERTs and i only had regular gas, it would feel strange this is now part of reservoir.

**chfast** 11:08
this is current behavior. and the proposal fixes it.

**draganrakita** 11:10
Yeah i know, but idk what is better tbh. I think as more people lean on fixing it we should do it.

**chfast** 11:15
<@429719902363058177> are you passing all new tests?

**draganrakita** 11:15
Will check little bit later.

**chfast** 11:30
you may have issues with this: https://github.com/ethereum/execution-specs/pull/2892

**misilva73** 12:30
This is the problem of moving gas between gas left to the reservoir. I think returning the gas to the place where it was taken from is the most correct (and solves that REVERT edge case where depending on where you revert, you get different gas used). So, if implementation is not a big overhead, I think we should do this

**draganrakita** 12:44
I dont see a edge case here, where ever you place REVERT, it will always be different gas. Edge case would be on halt as halt can happen inside inside instruction. And amount of state gas that was spend before REVERT with new proposal will be added back to gas_used.

**garyrong** 12:49
No, it's not at the end of the call. Instead, we charge the state gas when account creation happens. For example, in Call, we charge the state gas when we perform value transfer against the empty recipient

**draganrakita** 12:57
I see so you want to move it inside calle frame, and reduce callee gas if creation happens?

**garyrong** 12:57
Yes

**garyrong** 12:59
Currently, we pre-charge the state gas beforehand, e.g., in the IntrinsicGas, before the child frame, and refund the pre-charged one if the account creation doesn't happen (e.g, reverted).

What I am proposing is: we charge the state gas in place at where it happens. If the frame is reverted/halted, we refund the state gas by using the Revert/Halt rules

**garyrong** 13:00
It fixes several things, like in the creation-tx, we blindly pre-charge the account-creation, but it's wrong. The destination can be pre-existing (with non-zero balance) and deployment is allowed by protocol. In this case, the pre-charged state gas **won't be refunded**.

**garyrong** 13:02
Apart from that, it get rids of crossing-frame charge/revert mechanism. If the frame is reverted, we undo all the changes and refund the state gas with an uniform way, it simplifies the implementation

**garyrong** 13:05
Btw, there are two ongoing topics, we should probably create two threads respectively.

a) relocate the account-creation state gas into the child frame
b) reservior-based refund mechanism vs source-based refund mechanism

**misilva73** 13:10
a) relocate the account-creation state gas into the child frame

**misilva73** 13:11
b) reservior-based refund mechanism vs source-based refund mechanism


### 2026-06-16

**misilva73** 07:34
I opened an [PR](https://github.com/ethereum/EIPs/pull/11807) to update the 8037 EIP. It includes the proposal from Gary on the CREATe charging and the source-based reservoir refill. 

I would be great to get your comments today, so that we can merge this is starting closing the spec for glamsterdam-devnet-6

**spencer_tb** 11:07
Should https://github.com/ethereum/EIPs/pull/11778 be closed if we go with source based refunding?

**misilva73** 13:12
If we do the source based refunding, yes

**garyrong** 13:21
Left a nitpick, otherwise lgtm


### 2026-06-17

**cryptowolf0346** 08:29
Thanks for the PR, this is really helpful for getting alignment ahead of glamsterdam-devnet-6.

The change to charge CREATE/CREATE2 upfront and then refund on exit makes the execution flow easier to reason about, especially in terms of when costs are incurred vs released.

I’ll take a closer look at the interaction with EIP-7928 and any edge cases around nested create frames / failure paths, but overall the direction looks clearer from a gas accounting standpoint.

Appreciate you doing this.


### 2026-06-19

**gaxanh** 12:23
I looked through the latest draft and noticed that the 7702 is still refilled into `state_gas_reservoir` instead of `intrinsic_state_gas`?

**misilva73** 12:26
It needs to be. Otherwise intrinsic cost depend on state, which we want to avoid

**gaxanh** 12:42
I also want to discuss 8038, there are still many issues surrounding it, but there isn't a chat group for it here.


### 2026-06-22

**misilva73** 14:34
On today's ACDT, we discussed this [pr](https://github.com/ethereum/EIPs/pull/11778) from <@1252939266871263294> . The plan is to make a decision on whether to make this change on ACDT next week. If we decide to change this, it will only be introduced on glamsterdam-devnet-7. 
Coredevs, please take a look until EOW so that we can make a decision next monday


### 2026-06-24

**garyrong** 09:44
We have decided to do LIFO refund mechanism, in this particular case, the overcharged state gas will be repayed to regular first if the state_gas_spilled counter is non-zero. It should automatically address the concerns raised by <@1252939266871263294> right?

**draganrakita** 10:09
Outcome would be same as what Luis proposed (i think), but yeah this is change for devnet-7

**chfast** 10:17
Isn't the LIFO already in glamsterdam-devnet-6?

**draganrakita** 11:05
(I hate LIFO name) yeah it is for frames, but it didn't get included for eip7702 state refund, that gas is added back to reservoir always.

**misilva73** 11:20
~~Yeah, I feel that we should use the LIFO for this case as well - if the charges were taken from reservoir, then give back to reservoir; if not, give back to gas_left~~

Edit: actually, <@1252939266871263294> proposal is cleaner, I think. So I feel we should go with that

**draganrakita** 11:23
Outcome should be same, but Luis PR simplifies EIP text.

**misilva73** 11:24
Wait, I remember something: we don't want the intrinsic costs to depend on the state. So, we cannot change that during the auth processing

**misilva73** 11:24
so, we need to use LIFO

**draganrakita** 11:37
True, we still want to check for max intrinsic gas, and then reduce intrinsic gas for amount of already existing accounts (and other checks). My small point here is that it should not matter that it is state refund, you can just decrease intrinsic gas and and then calculate reservoir from it.

**misilva73** 12:46
how can we decrease intrinsic gas without making a dependency between intrinsic costs and state?

**lu_pinto** 13:35
> We have decided to do LIFO refund mechanism, in this particular case, the overcharged state gas will be repayed to regular first if the state_gas_spilled counter is non-zero. It should automatically address the concerns raised by @lu-pinto right?

1. Being pragmatic about it, if one thinks this does not change consensus then why not going with this version which makes the EIP text much clearer?
2. AFAIK EIP text in this section is still wrong. It does not mention source based refunds anywhere and explicity says "refill the state reservoir..."
3. ACCOUNT_WRITE is refunded to `refund_counter` while this is just an overcharge correction. Why are we overcharging regular gas for compute that we are only giving back at the end?

**lu_pinto** 13:36
> how can we decrease intrinsic gas without making a dependency between intrinsic costs and state?
<@968526635735326741> I remember you said this during ACDT but I personally did not understand, can you explain this angle a little more? Why creating a dependency between intrinsic costs and state is bad? If it's for mempool validation, then one should use max costs (intrinsic regular + state) all the time.

**misilva73** 13:43
Yes, I am mostly worried about mempool/focil validation and block inclusion validation before we start execution

**lu_pinto** 13:45
yeah but the validation step that gets triggered is the max charge so there's no depencency there

**misilva73** 13:50
ok, got it. Then I think your proposal makes sense

**garyrong** 13:59
> AFAIK EIP text in this section is still wrong. It does not mention source based refunds anywhere and explicity says "refill the state reservoir..."
Yes it's true, we update the 7702 processing before the LIFO mechanism, the EIP is a bit inaccurate there. Thanks for pointing it out

**garyrong** 14:05
But isn;t that the whole point of IntrinsicCost?

We need a static validation mechanism that allows the mempool to reject transactions earlier if they can never be accepted. Such validation should not depend on state, otherwise the outcome may differ between nodes or over time.

Block processing should follow the same rule, treating mempool validation as a precondition and enforcing the same checks consistently.

**garyrong** 14:06
I think one thing I disagree is: we can't use the one rule in mempool validation while another rule in block processing. If we need to enforce this property with a consistent precondition, then the validation must be stateless.

**lu_pinto** 14:15
I was thinking further I actually think there could be a consensus difference between right now and returning funds to intrinsic costs during tx processing. So picture the following case:
- You start with an empty reservoir because user provided `gas_limit <= MAX_TX_GAS_LIMIT`. You pay the max charges for the authorization list in `intrinsic_gas` and then put them back into `gasLeft` which is where you took them from initially, as per the source based refund mechanism.
- Then you get a halt at the top frame so you loose all remaining gas - > you lost all the funds, even those overcharged for the EIP-7702 authorization processing.

Might be missing something but if that's the case I don't think this is fair UX

**lu_pinto** 14:17
> I think one thing I disagree is: we can't use the one rule in mempool validation while another rule in block processing
how is that the case with what I'm proposing? I'm saying do the same validation step in both cases but give funds back after to where you charged them -> `intrinsic_cost`

**garyrong** 14:17
Why? The fund losing is caused by the exceptional halt, it's consistent for all scenarios (except for non-empty reservoir)

**lu_pinto** 14:18
but you were overcharged initially though

**lu_pinto** 14:18
yeah I guess you loose all funds anyway, never mind

**garyrong** 14:19
we can use another scenario for comparison, we halt for some reasons and there are still non-zero `gasLeft`, we burn them anyway

**garyrong** 14:20
> but give funds back after to where you charged them -> intrinsic_cost
Yes, but how will you implement that: intrinsic_cost represents a cost, we charge it beforehand, then we process the auths and need to refund the cost to somewhere

**garyrong** 14:21
intrinsic_cost is an immutable variable, we need to repay the cost to somewhere, we can't decrease the intrinsic_cost afterwards

**lu_pinto** 14:23
well you are thinking conceptually, it doesn't mean it's immutable at the implementation level 😄
But I guess if there's no difference from a consensus POV, these are all implementation details. I'm fine with that

**lu_pinto** 14:24
but what about the `refund_counter` part for `ACCOUNT_WRITE` ? That looks wrong though?

**garyrong** 14:24
My argument is:

> The `(STATE_BYTES_PER_NEW_ACCOUNT + STATE_BYTES_PER_AUTH_BASE) × CPSB` portion is credited back to `intrinsic_state_gas` and the `ACCOUNT_WRITE` portion is credited back to `intrinsic_regular_gas`.
I don't know how to implement it. The only way I will do is returning the cost back to it's original source, like what we did now. Honestly this text is confusing for me.

**garyrong** 14:26
I think we are using the legacy refund rule for regular cost. `ACCOUNT_WRITE` represents a database write, in term of regular dimension. If we refund that, we just put it in the refund counter

**lu_pinto** 14:27
yeah but my point is that no database write happened and you are being charged for it

**garyrong** 14:29
I agree. I guess your concern is we over-charge `ACCOUNT_WRITE` and the ultimate refunded amount is only 20% at most, this asymmetry makes you unhappy

**garyrong** 14:34
But we do the same thing for SSTORE. 
For example, we do 0->x->0,
for `0->x`, we charge 20000;
for `x->0`, we charge 100, refund 19900;

the effective cost of the combo is 200.

but unfortunately, the 19900 won't be fully returned even the database write doesn't happen

**lu_pinto** 14:56
yes it's the same if clients are optimized to not write during transaction execution but protocol does not see it that way?

**lu_pinto** 14:57
also that case is spread throughout execution, whereas the case we are discussing is localized even before execution starts


### 2026-06-25

**garyrong** 01:12
True. But we already did it even before the Amsterdam, We refund `params.CallNewAccountGas - params.TxAuthTupleGas)` before also.

**misilva73** 07:39
> I think one thing I disagree is: we can't use the one rule in mempool validation while another rule in block processing. If we need to enforce this property with a consistent precondition, then the validation must be stateless.
I agree with this and this was my main concern

**misilva73** 07:42
On this, we were trying to not change how execution refunds work today. We did change how state creation refunds work, and that is already a big change. I would rather think about execution gas refunds in a more holistic way in a dedicated eip

**misilva73** 07:44
I think we are agreeing that we want to have a resource-based refund for auths and the discussino has mostly been on how to do it. I still find it strange to change the intrinsic costs, even though it seems easier to explain. I would rather do it to gas_left and reservoir using the same LIFO approach

**misilva73** 07:45
would that be ok for you, <@1252939266871263294> ? Should I update the EIP in a new PR or do you prefer to update your PR instead?

**lu_pinto** 10:56
I'm still not fully convinced about the `ACCOUNT_WRITE` case though.

> True. But we already did it even before the Amsterdam, We refund params.CallNewAccountGas - params.TxAuthTupleGas) before also.

This supposedly includes state also, right? We already changed the state part which is the biggest chunk of the cost. So to be clear, before Amsterdam state + regular went to the refund at the end. After Amsterdam, only regular goes to the refund counter. I do not fully follow the point you're trying to make.

We are aligned on the source based refund but where my stance differs is to label these 7702 overcharges a "refund". The user is not being refunded, it is being overcharged for validation purposes. That is fine as it needs to post more gas for the transaction to succeed but then what I don't think is right is to charge for work that it's not doing. The same way Gary suggested to add back overcharges related to invalid authorisations or already processed authorisations. This is also new and rightly fixed with 8037 and I stand behind that decision on my side. It just feels like there is a dual criteria on how to charge for these 7702 delegations.

**misilva73** 12:32
> This supposedly includes state also, right? 
No, ACCOUNT_WRITE is only the execution cost of write to an account, per eip-8038

**misilva73** 12:34
I agree that the most correct thing is to give back the overcharge in full. But this goes a bit against the spirit of the EIP, that focus on state grwoth and tries to manitain the statis quo on execution. This is why I think this should be an EIP on its own, where we really look into state access refunds more broadly

**lu_pinto** 12:38
I'm talking pre-Amsterdam, i.e., replying to Gary:
> before the Amsterdam, We refund params.CallNewAccountGas - params.TxAuthTupleGas) before also.

**lu_pinto** 12:41
could we get other clients to give their opinion on this? <@429719902363058177> <@316280621783580673> <@425274498732916736>

**garyrong** 13:29
sorry, i don't get it. 

What I meant is: before Amsterdam, if the authority was pre-existing, we return the "account-write" part (params.CallNewAccountGas - params.TxAuthTupleGas) back to the refund counter.

It's aligned with the 8037

**lu_pinto** 13:30
so where is the state part also? or am I missing something? how do you say this is explicitly `account_write` and not write access + state part?

**garyrong** 13:34
ah, gotcha

**garyrong** 13:35
true, it also includes the pay for state growth. Thanks for correcting me

**lu_pinto** 13:35
it is still CallNewAccountGas - TxAuthTupleGas = 12500. It can't all be `account_write`

**garyrong** 13:36
I agree. It's not only for a db write, but also for long-term storage cost.


### 2026-06-26

**draganrakita** 11:03
Left a option [here](https://discord.com/channels/595666850260713488/1504670887851327648/1520016266532884562) that could unify all of this, it is becoming messy. 

tldr: charge bear minimum as intrinsic gas, and charge additional gas in runtime (halt if oog and tx still valid)

**chfast** 11:49
Create new EIP 🤣

**draganrakita** 11:52
Wdym this is part of EIP-2780 <:shipit:636891691927732224>

**lu_pinto** 15:05
So if I understood correctly in your view intrinsic gas at mempool validation should cover the bare minimum for authorization lists? Like no state writing, only ecrecover and tx bytes? Is that correct?

**draganrakita** 15:59
Yes, that is the idea, and other part is done in runtime.

**lu_pinto** 16:04
Ok because I'm not sure how that helps the mempool validation. So you are not failing as early as possible anymore. You have to execute the tx to check if the sender has money to pay for the state and db writing.
I think we need to validate against the worst case always because:
- user needs to have money to cover for the state part and this needs to be checked without executing. Otherwise it makes mempool validation more difficult.
- the compute part for writing to the DB is something that is not charged in advance of doing the actual work and user must have funds to pay for it in advance of doing the actual work in EVM.

**draganrakita** 16:36
mempool has less checks to do in this way, and it is simpler for protocol.

**draganrakita** 16:37
Only thing that we must charge and check are base tx gas (inclusion of tx bytes in block) and recoveries, other things are additions.

**draganrakita** 16:38
If user want to be sure that worst case is charged, we should tweek gas estimators and wallets to put worst value. That is more elegant reasoning imo.

**draganrakita** 16:40
And thinking about frames, this would be only thing that you could do as you dont know worst case.

**lu_pinto** 21:08
That is not on builder side - that is on the user side. Either way they get impacted because in the end they want to have their transactions included anyway.

However you can't deny this will have impact on builders. They will have to work more to select txs. Frames might increase tx inclusion work, not following the latest on mempool validation designs.

**lu_pinto** 21:12
We could argue that it's in the best interest of the user to make these txs not fail. I think for state incentives it's not as problematic but for compute I still believe we need to charge the worst case so no one tries to make the node do the work without paying for it.


### 2026-06-27

**draganrakita** 09:18
You are already breaking user assumptions with eip8037 new state pricing. Overcharging is already broken.

**draganrakita** 09:18
And I don't follow the notion that builders will need to do more, or do something for free. Proposal is for builders to do exactly what is needed and all that work is covered by gas.

**draganrakita** 09:20
I am just applying what we do inside the frame to pre execution (eip7703 list and target loading). And unifying those two.

**lu_pinto** 13:31
So I may be confused about your definition of intrinsic and runtime cost:
> Intrinsic gas for authorization list covers: signature recovery and tx bytes.
> - Runtime gas should cover warm/cold load and state creation.

So builders will only find out if a tx is invalid in certain cases if they actually try to process the authorization list, as opposed to validating for worst case knowing it is going to be valid for sure? Like from what you mentioned account writes are not part of the intrinsic cost part (which is used for tx validation on selection).
The extra work I'm talking about is the authorization list processing if user doesn't have the funds to do it.

**draganrakita** 14:04
Idea is to included tx in any way, and user would pay intrinsic part of it. But for the case where there is runtime gas for first 2 auth items but not for last N items, we can decide what to do:
1. Revert all auth items.
2. Skip last N auth items. only first 2 auth items are applied.
And of course skip execution and consume all of the gas.


### 2026-06-28

**lu_pinto** 21:25
That increases the complexity at the authorization list processing side, where you can stop executing mid processing. That needs a separate EIP for sure.

You still did not mention what happens at the builder during tx selection. For the cases where the user has gas for only part of the authorization processing. It needs to execute the payload. This is a regression in UX for builders trying to check what txs to include.


### 2026-06-29

**draganrakita** 08:23
> That increases the complexity at the authorization list processing side, where you can stop executing mid processing. That needs a separate EIP for sure.

It is not different from what is done inside frame, so idea is to unify all of it. I dont know about besu but `apply eip7702` impl in revm is one function. EIP-2780 already introduces this mechanism and it changes how gas is calculated so it feel like good place to change this EIP to reflect this.

> You still did not mention what happens at the builder during tx selection. For the cases where the user has gas for only part of the authorization processing. It needs to execute the payload. This is a regression in UX for builders trying to check what txs to include.

I didn't fully understand you here what kind of regression are you talking about, this tx is still going to be included, check for intrinsic gas is enough to prove tx is valid.

**lu_pinto** 13:38
we can discuss this today at ACDT but from what I saw you are not including the compute part of state creation in the intrinsic gas. You don't know whether you are going to do a write. So how can you guarantee that, without charging worse case and then giving back?

**draganrakita** 13:57
How do you do it inside frame, on sstore or CALL?

**lu_pinto** 14:11
you read before you charge for sstore. That is doing execution already though. You can argue when execution starts or not. It is a bit of a grey area, I agree.
But are you planning to check for gas in every authorization item of the list?

**lu_pinto** 14:13
also from what Gary has suggested to be fine grained during authorization processing where you wrote state in one authorization but then reverted, you also need additional gymnastics to add gas back if the new net state result is 0

**draganrakita** 14:14
You check if target is existing or warm/cold, in same way how you do in frame.


### 2026-07-01

**lu_pinto** 13:01
ok I've been thinking about this a little more and there are benefits for making the `tx.gas` parameter tighter based on intrinsic costs for builders. I think the proposal is sound 👍

**lu_pinto** 13:05
I'm willing to forfeit this PR https://github.com/ethereum/EIPs/pull/11778 if those changes go through

**chfast** 16:54
Not sure this was discussed already, but current 8037 has this annoying property it overcharges for account creation in some cases (e.g. CREATE) and then sometimes on success refunds this cost if no new account was created. I now need to propagate this bit of information up from a child frame.

**lu_pinto** 21:35
In what cases is an account not created but the frame finishes successfully?


### 2026-07-02

**chfast** 08:16
e.g. for pre-funded accounts. We pay NEW_ACCOUNT up front although it already exists and the refund this at the very end 🙂

**lu_pinto** 08:56
thought we already charged access to the callee account so you can check if it is prefunded before you charge `NEW_ACCOUNT`

**chfast** 09:21
I'd need to double check then. So far It looks I'm not passing v6.1.0 if I change this.

**chfast** 11:06
The strange part: we check `target_alive` before a child frame, and after the frame we refund if `True`: https://github.com/ethereum/execution-specs/blob/forks/amsterdam/src/ethereum/forks/amsterdam/vm/instructions/system.py#L166-L167

**chfast** 11:13
This is the change by <@968526635735326741>, but I'm not sure the problem is fully solved. The implementation is actually doing the account check anyway before the frame. Does it mean this check is not recorded in the BAL? I.e. EELS does the checks in the prev order, just applies gas in different order 🙄

https://github.com/ethereum/EIPs/pull/11807

**chfast** 11:46
I partly understand the motivation, but still I don't understand why not fix this properly:
- charge base gas cost
- check depth,
- check balance,
- check if create target exists, if not apply NEW_ACCOUNT cost.


### 2026-07-03

**chfast** 08:39
I propose to charge new account cost in CREATE-like operations as they go. Better alternative to "charge unconditionally and refund if not used". https://github.com/ethereum/EIPs/pull/11858

**gaxanh** 12:18
I've sketched a design similar to your idea here : https://github.com/ethereum/EIPs/pull/11826


### 2026-07-05

**gaxanh** 15:19
Should we refund if the creation frame is stopped by SELFDESTRUCT? I think adding this use case would be helpful for scenarios that only require an temporary execution container, without the need to maintain a persistent account.


### 2026-07-06

**spencer_tb** 12:20
Should this be added to ACDT agenda?

**chfast** 12:22
I will not be able to make it to the call anyway. But <@968526635735326741> has left some comments in the PR so it can be discussed. The direction seems to be common to work in other EIPs: pay-as-go but don't over-charge-now—refund-later.

**garyrong** 14:00
<@425274498732916736> iiuc, you are proposing to 
- perform the checks first: nonce overflow, balance transfer affordability, call depth overflow, 
- access the create destination for: address collision, existence check (the destination will be added to AL)

These steps will be performed first, and then calculate the amount of gas to be forwarded to the create frame.

This change will be very useful in the case the destination is pre-funded, no pre-charge, more gas to be forwarded to create frame, good.

For check ordering, it should be the implementation detail (iiuc), although it's a little bit painful for geth, as we separate the gas calculation and op-execution in two func

**garyrong** 14:01
but anyway, the eip will impact the pre-funded deployment destination case a lot, but it's the only case the pre-charged state cost shou;ldn't happen

**chfast** 15:47
Generally good to me. This is what I wanted to propose if not clear from the PR. One detail: put the depth check before the balance check (although it cannot fail in Amsterdam).


### 2026-07-09

**misilva73** 16:24
[Here](https://github.com/ethereum/EIPs/pull/11906) is the PR with the EIP clean-ups. Should be merged shortly


### 2026-07-10

**jochembrouwer** 02:05
Hi all, I believe that EIP-8037 + EIP-7778 have a bug where we are able to produce blocks which are much larger than the expected max block size. PR to [fix](https://github.com/ethereum/EIPs/pull/11908), it includes a test to [reproduce](https://github.com/jochem-brouwer/execution-specs/blob/6bb0b6f5bc79d2f7d267e8190ef34ecdad3577fd/tests/amsterdam/eip7778_block_gas_accounting_without_refunds/test_calldata_floor_block_gap.py#L82)
Currently we are able to produce blocks 16x the max size we expect due to EIP-7623 flooring formula.
CC <@968526635735326741>, <@792404665068158998>

**nero_eth** 06:38
yeah looks valid! here's the eels pr:
https://github.com/ethereum/execution-specs/pull/3144

**misilva73** 07:01
Good catch! Happy to approve the EIP PR, after it is moved form draft. <@755913785620824175>, are we still on time to update the specs?

**spencer_tb** 10:58
Merged into `forks/amsterdam` (with test fixes and extra test), cherry-squashed into `devnets/glamsterdam/7` and release tagged!

**jochembrouwer** 21:56
I merged the fix PR to EIPs, converted it to non-draft this afternoon but forgot that this does not trigger eth-bot

**jochembrouwer** 21:57
I will add this spec change to ACDT


### 2026-07-12

**gaxanh** 10:08
According to the current spec, clearing a slot will be refunded and creating a new slot will be charged state creation fee, while updating a slot still applies a storage write fee, even though the net state of both is zero. Two approaches:
1. Keep it as is, this is simple for implementation
2. Charge based on the net state change, counting the total number of cleared slots and the total number of created slots and only applying the storage write fee to both slots (referred to as cross-updating). If the remainder are created slots, a state creation fee will be charged; otherwise, a refund will be applied. More complex to implement, but this is a common use case (e.g., moving balances to another account)


### 2026-07-13

**garyrong** 04:12
> while updating a slot still applies a storage write fee
shouldn't it be handled by returning the gas back to the global refund counter?

**gaxanh** 08:26
What I mean is comparing updating a slot (not clearing) with clearing a slot and creating a slot. For instance, if you clear two slots and create three slots, you only incur account write fees for the two swapped slot pairs (e.g., 2 * STORAGE_WRITE—similar to updating two slots, since only the value exchanges, there are no state creation fees or refunds involved), the remaining slot incurs the state creation fee. Conversely, if there is a net reduction in the number of slots (i.e., more slots are cleared than created), you receive a refund corresponding to the number of cleared slots


### 2026-07-21

**qu0b** 13:06
We have some proposals for a state gas tracer:

<https://github.com/ethereum/execution-apis/pull/846>
<https://github.com/ethereum/execution-apis/pull/852>


### 2026-07-22

**misilva73** 15:50
Cleanup on eip-8037: https://github.com/ethereum/EIPs/pull/11998

No spec changes, mostly rewording of some variables


### 2026-08-24

**chfast** 19:38
EIP-8037 clarification: https://github.com/ethereum/EIPs/pull/12238


### 2026-08-28

**gaxanh** 01:59
I would like a refund for selfdestruct, this is the smallest possible change that can be made: https://github.com/ethereum/EIPs/pull/12249

**misilva73** 07:09
Replied to this here: https://discord.com/channels/595666850260713488/1540737956929736766/1542792682433413140

**chfast** 08:15
Fix to the spec where it diverged from the actual implementations. I assume the implementation is right here, the spec looks like unimplementable. https://github.com/ethereum/EIPs/pull/12256

**chfast** 08:16
Moreover, I'm not sure the frame-level LIFO is actually well designed or just accidental. Do you have any data to back it up?


### 2026-08-29

**chfast** 09:42
I did track git history of 8037 and it promised full LIFO fairness but didn't deliver it. It was only frame-local so you can still irreversibly convert regular-gas to state-gas. The fix: https://github.com/ethereum/EIPs/pull/12265


### 2026-08-31

**garyrong** 15:18
Parent frame P has two children, A and B, P calls child A first

- A creates a new slot. The state-gas charge spills into gas_left

- A returns successfully.

- P calls sibling child B, and B clears the slot created by A.

- As B has nothing borrowed from gasLeft, the refill ends up in state-gas reservoir

- B returns successfully, with state-gas reservoir being absorbed by P

- P has an outstanding state-gas charge that was funded from gas_left, but the state-reservoir is non-zero

**garyrong** 15:18
Is it correct? <@425274498732916736>

**chfast** 15:26
yes. P should absorb B state-gas leftovers also in the LIFO order, but it doesn't currently. you can also similar scenario in the parent-child relationship (instead of A call, just parent sets the slot), but I stick with sibling child example because it matches ERC-4337: it is very likely that 2 user ops in the bundle will interact with the same contract.

**chfast** 15:29
However, **there is big gotcha** in this EIP we missed so far. See https://github.com/ethereum/EIPs/pull/12265/changes#diff-d4b64f73fdb76107aedcb0c719102fc1f48a82129a1e1f220959aa9f7fa12fc1R473. It is no related to the proposed change, but the change exposes it more. With EIP-8037 `GAS` values are not monotonic any more. Specifically, `GAS` difference can produce nonsensical results.

**misilva73** 16:01
Decision thread on [PR #12265](https://github.com/ethereum/EIPs/pull/12265)


### 2026-09-02

**chfast** 07:21
https://github.com/ethereum/EIPs/pull/12282

**chfast** 08:03
https://github.com/ethereum/EIPs/pull/12283

**chfast** 08:03
https://github.com/ethereum/EIPs/pull/12284

**spencer_tb** 11:09
Small text addition: https://github.com/ethereum/EIPs/pull/12285. re GAS monotonicity


### 2026-09-07

**chfast** 11:23
https://github.com/ethereum/EIPs/pull/12303

**lu_pinto** 13:55
seems a side effect from moving 7702 charges out of intrinsic gas. Now there's a pre-frame runtime window that didn't exist before, that unfortunately, behaves differently from the frame's runtime.

**chfast** 13:57
Maybe the circular dependency of EIPs wasn't so great idea.

**lu_pinto** 14:03
well if we have left 7702 alone in intrinsic costs this wouldn't be an issue if I understand correctly. I'm not sure if I don't prefer that than creating yet another counter

**chfast** 14:06
I copied the solution from execution-specs. Personally I don't care. Seems nobody is reading the EIP any more and whatever is there doesn't matter.


### 2026-09-09

**chfast** 14:00
Missing coverage: https://github.com/ethereum/execution-specs/pull/3553


### 2026-09-10

**chfast** 08:45
Proposal to bring back the tx total gas limit. This can be covered and tested after the fork (not reachable within current block gas limits). https://github.com/ethereum/EIPs/pull/12311

**spencer_tb** 12:07
Feels reasonable to add imo, given its unbounded right now

**misilva73** 16:04
Agreed. Doing a final read tomorrow and can merge after


### 2026-09-30

**misilva73** 07:37
Hey all! 

[This comment](https://ethereum-magicians.org/t/eip-8037-state-creation-gas-cost-increase/25694/47) flags a possible `eth_call` regression with EIP-8037: geth’s reservoir split limits execution to ~16.7M gas, even when the call requests 50M. This could break expensive views like SVG renderers and quoters that work today.

I’d suggest keeping `eth_call` exempt from the transaction execution cap, subject to the node’s RPC limits, and clarifying that in the EIP. Actual transactions and gas estimation would still follow the cap and reservoir rules.

Does that sound right? Would appreciate an ack from client teams, or a heads-up if I’m missing a reason to keep the split for `eth_call`, before we make the change.

**garyrong** 15:15
I already have a fix for that, allowing all the gas for execution for eth_call, trace_call and eth_simulate


### 2026-10-02

**misilva73** 07:31
<@425274498732916736> , I can approve the two PR's for adding authors to the EIP - they are more than deserved! Can you resolve the conflicts so I can approve?

**chfast** 07:39
Sure, Spencer first.


### 2026-10-05

**misilva73** 14:35
<@402853454126776320> , can you confirm whether your fix for eth_call, trace_call and eth_simulate has been merged already?

**mariusvanderwijden** 14:57
Not yet

**mariusvanderwijden** 14:57
Its here: https://github.com/ethereum/go-ethereum/pull/35845

**spencer_tb** 21:27
Fyi, it looks like all other ELs cap `eth_call` execution gas as well! So geth#35845 is the only fix that I (claude) can find on my end. Reth added the cap on purpose in reth#27633, so it would just need reverting 😄


## Thread: Data floor cap block accounting


### 2026-05-19

**misilva73** 14:17
I was thinking a bit more about how the data floor impact tx and block accounting and I think the following formulas would make more sense:

**misilva73** 14:18
Transaction accounting (unchanged):
```python
tx_gas_used_before_refund = tx.gas - tx_output.gas_left - tx_output.state_gas_reservoir
tx_gas_refund = min(tx_gas_used_before_refund // 5, tx_output.refund_counter)
tx_gas_used_after_refund = tx_gas_used_before_refund - tx_gas_refund
tx_gas_used = max(tx_gas_used_after_refund, calldata_floor_gas_cost) 
```

**misilva73** 14:18
Block accounting (new formula):
```python
tx_state_gas = intrinsic_state_gas + tx_output.execution_state_gas_used
tx_regular_gas = tx_gas_used - tx_state_gas

block_output.block_regular_gas_used += tx_regular_gas
block_output.block_state_gas_used += tx_state_gas
```

**misilva73** 14:20
Before, if we summed `tx_state_gas + tx_regular_gas`, we would not necessarily get `tx_gas_used`, so block accounting and tx accounting would not match

**misilva73** 14:21
I still need to fix the `tx_gas_refund`, as it should not be counted towards the block limit

**garyrong** 14:29
It looks good to me at first glance, but I still need to double-check the corner cases tomorrow. In particular, I want to verify that the formula still holds when gas is moved from the regular reservoir to the state reservoir, e.g. via charge-from-regular followed by refund-to-state-reservoir.

**misilva73** 14:57
To integrate this with 7778, we would need to do:

```python
tx_state_gas = intrinsic_state_gas + tx_output.execution_state_gas_used

if calldata_floor_gas_cost >= tx_gas_used_after_refund:
     tx_regular_gas = tx_gas_used - tx_state_gas
else:
     tx_regular_gas = tx_gas_used - tx_state_gas + tx_gas_refund

block_output.block_regular_gas_used += tx_regular_gas
block_output.block_state_gas_used += tx_state_gas
```

**misilva73** 14:57
<@755913785620824175> , would love to hear your thoughts on this


### 2026-05-20

**spencer_tb** 10:40
I am taking a look here, just thinking on it a bit before I give my thoughts

**misilva73** 11:54
Dragan pointed that the call data floor shouldn't be part of the block acounting. The new formulas would be as in here: https://discord.com/channels/595666850260713488/1506199660224839860/1506625886185853070


## Thread: Issue with 7702 authorizations proccesin...


### 2026-06-03

**lu_pinto** 11:01
Do not want to pollute the chat, let me know what you think there

**misilva73** 12:40
Is your proposal to refund the EIP-7702 state gas to the place where that cost was taken from? instead of using the general researvoir refund?

**misilva73** 12:42
And aagree that this is the key issue of refunding to the reservoir - we are moving gas from a more general place (gas_left) to a more restrictive place (state_reservoir)

**misilva73** 12:42
So users may need to give larger gas limits to account for this

**lu_pinto** 13:38
>Is your proposal to refund the EIP-7702 state gas to the place where that cost was taken from? instead of using the general researvoir refund?

yup! Basically I actually consider this an overcharge that is corrected shortly after rather than a refund. So I think giving it back where it was taken from makes more sense.

As you said if users give a larger gas limit enough to have the corresponding worst case 7702 authorization charges in the reservoir then this is side effect free.

**misilva73** 15:39
I see. I would love to hear thoughs on this from <@755913785620824175> and <@429719902363058177>. Also, since we have that proposal from <@402853454126776320> that is improving the refunds and charges for 7702, maybe we could fold these two things together?

**lu_pinto** 16:05
Also similarly `ACCOUNT_WRITE` may be refunded to `intrinsic_regular_gas`, where it applies, just for consistency. I forgot this part


### 2026-06-04

**garyrong** 06:20
I guess we can generalize the dicussion to reservoir-based refund vs source-based refund. The same situation applies to all revertable state charging (account-creation, sstore, code deployment). Given that the state reservoir is only initialized if tx.gaslimit > 16m, so i expect the majority of state gas charging will take from the regular.

https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/H1jEE_0xfl

a quick note, i know <@429719902363058177> has strong opinion for preserving the refunded gas in reservoir, probably it's still worthwhile to consider the alternative?

**draganrakita** 08:16
It is not strong opinion but it is most logical one imo.

any gas (regular or reservoir) -> is spend on state gas -> on revert/refund state gas is put to reservoir.

What is proposed is maybe simple if you consider only one dimension:
regular gas -> is spend on state gas -> on revert/refund is returned to regular

but you have:
reservoir gas -> is spend on state gas -> on revert/refund is returned to reservoir
part of reservoir gas and part of regular gas -> is spend on state gas -> parts are returned to its own domain even if it was spend on state gas (this is confusing).

**garyrong** 09:01
> part of reservoir gas and part of regular gas -> is spend on state gas -> parts are returned to its own domain even if it was spend on state gas (this is confusing).
well, i feel it's also logical. We borrow the gas bugdet from the regular and use it for state cost. If the cost is canceled, we return the borrowed part back to the original source

**lu_pinto** 10:14
I think there's two separate discussions here.

> I guess we can generalize the dicussion to reservoir-based refund vs source-based refund. 
IMO they are different. The EIP-7702 worst case charges are essentially an overcharge, and what is given back afterwards is a correction, not a refund - it is part of the normal happy case, you don't need a halt or a revert for it to happen.
So I think since they are fundamentally different, they should be looked at separately.

**garyrong** 10:16
Yes fair enough

**lu_pinto** 10:24
Regarding the other case of reverts/halts during execution I also thought about completely getting rid of the reservoir as it would make implementations much simpler and the reservoir kind of annoys me a little from a design POV.
However, there's a catch. If you are giving back refunds from slot deletion during execution that would create some attack vectors where people would free state and get it back for computation as they are getting it back through the `gasLeft` pool.
These attacks are also exarcebated even more as you are transitioning into the hardfork, where people might rush into creating state right now and getting much more value out of it after the fork as the refund you get is much bigger.

Only if you hold on to refunds and give them back at the end (which is the behaviour right now) would it make sense to go that route. Maybe something worth considering. Why did we decide to change that behaviour again? Final refunds are capped at 20% today which is a good property.

So what I'm saying is, if you took X from `gasLeft` for state put it back into `gasLeft` in halt or revert. If you cleared a slot get the refund at the end of tx as today. No `reservoir` needed.

**garyrong** 11:31
> However, there's a catch. If you are giving back refunds from slot deletion during execution that would create some attack vectors where people would free state and get it back for computation as they are getting it back through the gasLeft pool.
No, we don't refund the state gas if the state was pre-existing before the transaction. For the transient state clearing, we still charge the regular at least, i don't think we can attack it by playing around the slot creation-deletion

**draganrakita** 12:24
Dont have strong point here (on eip7702 refund), but this breaks a notion how other parts do the state refund.

**draganrakita** 12:26
On frame revert/halt, it is more obvious to me that is needs to go to reservoir. And impl vise this is simplest solution.

**lu_pinto** 13:32
> Dont have strong point here (on eip7702 refund), but this breaks a notion how other parts do the state refund.
Can you be more explicit as to why is that? So you still think eip-7702 "refunds" are the same as other state refills in this EIP?

> No, we don't refund the state gas if the state was pre-existing before the transaction.
This is true, thanks for clarifying. I guess the EIP doesn't mention it but refunds still happen but they go, as today, to the general refund counter subject to the 20% cap. So only 0 -> x -> 0 gets state gas refills during runtime.

https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/H1jEE_0xfl
This is an interesting read. We can't get rid of `state_gas_reservoir` because we need it for the initial allocation (because of the `TX_MAX_GAS_LIMIT` hard limit on compute). So essentially you have an extra variable `spilled`, more complexity. However, it is a fairer approach for the user. I can imagine cases where if you do enough halts and reverts along with state creations, you can possibly exhaust the compute gas for the duration of your transaction. Implies the user needs to supply a higher gas limit for txs to succeed. Has anyone looked at this case on chain to check whether it's worth the complexity or not?

**garyrong** 13:44
> So essentially you have an extra variable spilled, more complexity. 
Theoretically yes, actually it's easy to implement 😅.


### 2026-06-05

**lu_pinto** 09:58
Actually I've been thinking about it a little more. I feel the `reservoir` or the `spilled` vars are not needed at all. My reasoning is `TX_MAX_GAS_LIMIT` is not a validation condition anymore after EIP-8037 - it's now a limit that will be tripped at runtime because we run out of gas at runtime due to the initial allocation. So mempool behaviour is no different - you need to run the transaction first to figure out whether it's going to OOG.

We could just have a single `gasLeft` pool but check `regular_gas_used` against `TX_MAX_GAS_LIMIT` at runtime and OOG if it ever goes above. This would simplify the design greatly and can refill state used gas back to `gasLeft`. Just compute `regular_gas_remaining = min(gasLeft, TX_MAX_GAS_LIMIT - total_regular_gas_used)` as clients are used to doing today (the decrement gas way)

**garyrong** 11:59
I guess the regular-left and state-left is still needed in case of unexceptional halt which drains the regular


### 2026-06-06

**gaxanh** 08:20
EIP-8038 has a variable STORAGE_CLEAR_REFUND to refund gas for clearing a slot. 

Monad charges on gas limits, so operations that require consuming a large amount of the state gas and then revert them will be most severely affected. This does not happen on Ethereum.


## Thread: This is why had the NOCODE variant 😅


### 2026-05-19

**draganrakita** 14:31
wdym by new variant. I am kinda getting to conclusion that we should always load the code on BALANCE opcode.

**ben_a_adams** 14:33
In earlier variant of 2780 had a CODE vs NOCODE warming; so if you could tell from the codehash didn't need to secondary load code or enter a VM call frame was cheaper

**draganrakita** 14:55
~~Yeah i remember that, and it made sense then.~~ we did something similar with max bytecode lenght increase, i remember we had loaded or not loaded.

**draganrakita** 14:56
Is BALANCE only way to load account without loading code?

**draganrakita** 14:56
If this is true we should just make BALANCE more expensive

**draganrakita** 15:06
Lol there is SELFDESTRUCT that would load target to transfer balance to it

**draganrakita** 15:07
EXTCODEHASH too would load account without bytecode


### 2026-05-20

**ben_a_adams** 00:26
No specials for SELFDESTRUCT 😅

**ben_a_adams** 00:26
Could do warm NOCODE and then warm (CODE -NOCODE) 🤔 Tracking pita though


## Thread: Update EIP-8037_ return state-gas to gas...


### 2026-08-31

**misilva73** 16:02
Added an illustrative example, <@429719902363058177>

**misilva73** 16:08
Pinging clients to make sure this does not get lost.
Reth: <@429719902363058177> 
Geth: <@402853454126776320> 
Erigon: <@425274498732916736> 
Nethermind: <@316280621783580673> , <@628018527470616606>

**misilva73** 16:09
Besu: <@1252939266871263294> 
ethrex: <@281967554572976128>

**misilva73** 16:11
Two keys things:
1. Is this change small enough that we can deploy it on devnet-8 without breaking it?
2. Do clients things we should make this change?

**misilva73** 16:11
pinging also <@755913785620824175>, <@577788234810130432> , <@892053833121923094> and <@199561711278227457>  for visibility

**marioevz** 16:17
cc <@830368514225340436> too since he helped refactoring many of the functions affected by this proposal

**gurukamath** 17:32
I think the biggest question that needs to be answered first is if we are ok breaking the invariant that gas goes down monotonically in a callframe. As mentioned in the PR, this could give awkward results for contracts that use gas diff before and after to estimate call gas usage

**gurukamath** 17:43
As far as the change itself, it makes sense and should not super complicated imo. Would defer to the clients on that one though

**chfast** 17:48
GAS is not monotonic in a frame already, e.g. GAS SSTORE GAS.

**marioevz** 18:12
In Osaka spec or current EIP-8037 spec?

**gurukamath** 18:13
I guess one can also argue that the `before_gas; CALL; after_gas; diff` pattern is already kind of broken. 

It returns inconsistent results depending on if the reservoir was used at all i.e. it returns child frame’ `state_gas + execution gas` if no reservoir was used for state operations and `execution_gas` if only the reservoir was used for state operations (and all possible results in between)

**chfast** 18:13
In the current 8037 spec. In Osaka it always goes down (storage refunds are only collected during execution, applied in the end of a tx)

**chfast** 18:15
Yes, but this will like break real 4337 bundles: the diff will wrap and strange things will happen. Do we have any 8037→4337 impact analysis?

**chfast** 18:24
Have we considered GAS being `regular_gas+state_gas`?

**marioevz** 18:31
^ <@968526635735326741>

**marioevz** 18:42
Even if we do this, I don't think it solves the GAS-no-longer-monotonic issue as the culprit is state refunds happening in-line, isn't it?

**chfast** 18:55
yes, you are right in principle

**parithosh** 19:15
1. I think we’d need a prototype and to sync that node onto glammy8, if it can sync to head then i can coordinate the fix across all hosts without any issues

**chfast** 19:30
GAS-CALL-GAS is already not monotonic if CALL fails


### 2026-09-01

**ben_a_adams** 08:27
Sorry, was off yesterday. 

There are 3 changes are we going to do any of them? So if just this change, I wouldn't do it (risk delay), if we have to do one or both of other changes, then that changes the risk

**ben_a_adams** 08:42
i.e. I'd prefer to do more changes or none; rather than less 😅

**spencer_tb** 08:57
It's only the one change proposed here, we decided against the self destruct change in yesterdays call and the other one is just added prose for EIP!

**ben_a_adams** 09:32
Then not sure is worth it at this late stage? Adds additional risk of timeline delay; might introduce extra bugs etc (with knock on fix time)

**ben_a_adams** 09:34
Unless is very important

**ben_a_adams** 09:36
Could we add it to one of the 8037 Hegota proposals instead?

**draganrakita** 10:46
* GAS opcode not being monotonic. It is a valid concern. But imo this is not property we want to preserve. Gas observability is kinda broken with gas changes that we did. GAS usage should only be part of calculating what % you want to send to subcall.
* On original raised issue. I do agree it is more correct to do parent refill after subcall returns. But I would move this to hegota, it is small change but i dont want to think about edge cases (on subcall or tx return) this late in process. Current logic still works and is fine.

**draganrakita** 10:47
<@968526635735326741> <@402853454126776320> <@425274498732916736> thank you for explanations 🙂

**spencer_tb** 11:03
Now that the keep everything as-is train is starting, I will hop on it! +1 to potentially deferring to Hegota 🚆 

On GAS, the only way we I can see us keeping monotonicity is by moving all state refunds to the end of the tx, I don't see that ever happening, there was strong consensus not to do this in Svalbard. I do think its something to be aware about with 8037 and should be added to the EIP text more clearly!

**misilva73** 12:03
We replayed historical transactions with 8037 and found some transactions breaking for 4337 bundlers. We contacted key dev teams (e.g., zerodev) and they are looking into it. I believe it is not too breaking and they are working on fixes. [Here is the dashboard with the analysis](https://ethereum.github.io/repricing-impact/)

**misilva73** 12:05
At the time, we decided to not change the concept of GAS - the idea would be to know when your contract is almost out of gas. regular_gas+state_gas would not give the correct view since you cannot use state_gas for everything. So people bight thing they would not OOG, but still go OOG

**misilva73** 12:12
For context, <@316280621783580673> :
- [PR 12256](https://github.com/ethereum/EIPs/pull/12256) is just an edit on the EIP (no spec chnage). This is the easiest and I can merge it today.
- [PR 12249](https://github.com/ethereum/EIPs/pull/12249) is asking to goback on our decision to not give an state gas refill when a contract is created and selfdestructed in the same transaction. There were no string feeling about doing this in ACDT and this would definitely be a bigger and complex change than PR 12265
- [PR 12265](https://github.com/ethereum/EIPs/pull/12265) is trying to solve a bug in design for when we have state gas splits that need to be used across different frames. This still requires a spec change, but it is smaller and more contained than PR 12249

The question before us know is whether we want to do 12265. Also, I think it would be great if we could derisk this change going in devnet-8. Can anyone from the client teams create a prototype for Pari so we can try it?

**misilva73** 12:14
We cannot propose EIPs for hegota anymore, right?

**misilva73** 12:15
I could maybe add it to one the CPSB update EIPs, but it not yet certain we will even need to change this

**spencer_tb** 12:20
We have a spec pr and tests: https://github.com/ethereum/execution-specs/pull/3478

If anyone wants to do this!

**chfast** 12:24
I'd very much not like to **spill** 8037 to the next fork.

**chfast** 12:59
I think we could merge some tests already and just update expectations later?

**misilva73** 12:59
<@425274498732916736> , could you have a besu prototype so we could test on devnet8? I think we if derisked that, it would be a much easier decision

**chfast** 13:15
why besu?

**qu0b** 13:39
*erigon <:kek_sweat_FF:1147072272989962250>

**misilva73** 13:56
🤦‍♀️  Sorry, meant erigon, yes

**spencer_tb** 14:24
Can people create more state gas for cheaper without this change? I don't think we can. That is my only concern with us not shipping now

**misilva73** 14:37
No the only thing people can do is more gas from gas left to the reservoir, which may lead to some transaction going OOO (because they cannot use the gas in the reservoir)

**spencer_tb** 14:53
New PR for tests if we don't change the spec: https://github.com/ethereum/execution-specs/pull/3490

**chfast** 15:21
<@755913785620824175> Do I get it right that the spec change is not covered by any existing test? I.e. nothing fails if I apply the change.

**chfast** 15:21
I'm trying...

**spencer_tb** 15:25
Yeah that is correct! 🥲

**chfast** 16:04
Running Erigon on glamsterdam-devnet-8:
- `erigon/v3.7.0-dev-fbbaa00a+eip8037-pr12265/linux-amd64/go1.26.0`
- `enode://46f5751bab7d7a9da9071d83086d3795f0a019de5e0555c1fc7882917937c5feb1790e95e866d1fb544a50450eec31cd852ac6bc50c13aed98cc8ba8f2470c38@88.99.208.248:30403`

This looks promising, no bad blocks after the Amsterdam transition. Synced to the tip.

**chfast** 18:25
And the Erigon implementation change: https://github.com/erigontech/erigon/pull/23718

**ivanlitteri** 19:26
Sorry to join late. If we are to make a decision before ACDC, I agree with Ben on deferring to Hegota unless it is very important (which from what I can see, thanks to the explanations, it isn't)


### 2026-09-02

**misilva73** 08:19
This looks great <@425274498732916736> 👏 

So, it seems that changing devnet-8 should be fine. In that case, where are clients at? <@429719902363058177>  and <@281967554572976128> , do you still think we should keep as is? How about <@402853454126776320> , <@316280621783580673> , <@425274498732916736> and <@1252939266871263294> ? what are your thoughts?

**chfast** 08:22
The Erigon change is ready: https://discord.com/channels/595666850260713488/1544014390897156250/1544413009248784407. 

I think we should deploy this ASAP before we mess up the devnet by running new tests which now cover this area.

<@968526635735326741> have you reviewed the spec change itself?

**misilva73** 08:40
I reviewed the EIP changes, and I think it makes sense. That was the intended behavior, so I would be in favor of doing it

**qu0b** 08:40
I built an image for this pr `erigontech/erigon:chfast/eip8037-state-gas-merge` joining devnet-8 as well now with it to test

**qu0b** 08:41
locally

**misilva73** 08:41
however, I will defer what clients what do, given that this found later in the process

**garyrong** 10:01
We also have an implementation https://github.com/ethereum/go-ethereum/pull/35633

I and Marius think it's fine to go within G fork

**qu0b** 10:38
The erigon node managed to fully sync  to devnet-8

**misilva73** 13:38
We ned a decision on this before ACDC. Can I get the final opinions from clients., now that we now that impact on fork tiing will be limited?

**spencer_tb** 13:47
Tests are ready on both ends in EELS depending on what we decide. We can release tests as soon as we decide here or in ACDC 🙂

**lu_pinto** 13:56
sorry I was out last month on hols and the spec changed quite a bit, I need to read all of it again to make a call. It's gotten a lot more verbose than last time so not easy to digest - I'm doing this today

**qu0b** 14:24
managed to get both geth and erigon to sync to devnet 8 with the fix


### 2026-09-03

**chfast** 11:23
How are we doing here?

**misilva73** 12:26
Yes, pinging folks again. We need a decision before ACDC (1h). For now, I have:
- Go for the change: Erigon, Geth ( <@401469655669276673> , <@402853454126776320> )
- Don't go for the change: Reth, ethrex,  nethermind (<@429719902363058177> , <@281967554572976128>  , <@316280621783580673> )
- Undecided: Besu (<@1252939266871263294> )

The people that picked no, did it before we knew it would be possible to add to devnet-8. Can I get an explicit confirmation of your decision? Also, for Besu, do you have you decision already?

**ivanlitteri** 12:28
If we don’t need to delay Glamsterdam I’m ok with making the change

**lu_pinto** 12:46
sorry the delay in coming back to this. After reading through I have a feeling this is a bit of "patching" for this specific behaviour without having a more pragmatic approach.
Idea from my side, would like instead of partitioning the gas into execution and state at the start of the transaction, e.g. `execution_gas < TX_MAX_GAS_LIMIT` and being `state_gas` assigned the remainder, why not having a general unified pool `gas_left` and then have separate `execution_gas` budget for the frame (63/64th rule) but also check that the transaction cannot go over the `TX_MAX_GAS_LIMIT`. Maybe these are too many checks for the EVM at runtime but I'm failing to see a cleaner solution to this whole shebang.

**lu_pinto** 12:48
But I can see the security implications of the growth of `gas_left` at the child frame since assumptions about the `63/64th` rule is no longer an invariant one. You can get more gas for execution in the child frame above that limit. This might reintroduce problems that the `63/64th` rule tried to fix

**misilva73** 12:52
From what I can remember, the idea of the reservoir came from trying to keep gas observability still okay. If gas_left includes both regular and state gas, it could seem that if you still can spend more gas, but in fact you can't because part of that budget **can only** be used to state creation.

**misilva73** 12:52
I don't think we should change this at this point

**lu_pinto** 12:52
yeah I know I will get shot at this stage but just wanted to say it anyway 😂

**lu_pinto** 12:56
I'm in favor of the change then, as without it, we are kind of opening a small breach in the 63/64th rule from what I can see.
I would have liked the design to have gone a different way since my gut feeling tells me that yet another edge case will follow, but it could be just me.

**misilva73** 12:59
<@316280621783580673> and <@429719902363058177> , what is your final decision?

**draganrakita** 13:02
Idk to be honest, change is small ([PR](https://github.com/bluealloy/revm/pull/3893/changes)) if people are willing to do it that is okay, dont want to block it or say no.

**misilva73** 13:36
<@316280621783580673> , you are the only one missing

**ben_a_adams** 13:38
won't block (will support the overall position); but would prefer to do nothing, mostly due to timing

**ben_a_adams** 13:40
though it is a small change; when would we need it ready by?

**ben_a_adams** 13:51
Not against change

**misilva73** 14:30
Thank you all for the quick turnaround 👏  

Next steps:
- <@755913785620824175> makes the new release
- client devs implement the change
- we coordinate with <@577788234810130432> to update devnet-8

**ivanlitteri** 14:42
Do we still need to deliver this change to both trunk branch and `glamsterdam-devnet-8` one?

**qu0b** 14:44
trunk should be enough

**spencer_tb** 15:44
https://discord.com/channels/1359927674746835211/1502322852496670930/1545096425208152196 & https://discord.com/channels/595666850260713488/753271902520213625/1545097016688910407!


### 2026-09-04

**misilva73** 13:00
How are we in terms of implementing this change? <@429719902363058177> , <@316280621783580673> , <@281967554572976128> and <@1252939266871263294> , so you guys have an eta on when your change will be ready?

**ben_a_adams** 13:00
Have it in PR atm; just running through reviews

**ivanlitteri** 13:06
Pushed to glamsterdam-devnet-8 and almost merged into main

**lu_pinto** 13:35
usually it's Daniel that does that but since he's on holidays I can do it today. Will need to go through reviews too.

**ben_a_adams** 15:45
Merged


### 2026-09-05

**lu_pinto** 09:01
PR is up, there was a bit of confusion on my side on which commit to apply it on so ended up going on a rabbit hole with other failures 😓  but it's all good now. I'll chase reviews on monday if that's alright


### 2026-09-07

**lu_pinto** 14:16
merged now


### 2026-09-08

**ivanlitteri** 03:09
Forgot to update, this has been merged since Friday


## Thread: a) relocate the account-creation state


### 2026-06-11

**misilva73** 13:10
This point is super important as it is a potential conflict with BALs

**misilva73** 13:13
<@402853454126776320> did an [analysis on this](https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/BJmFYqCeGl)

**misilva73** 13:15
<@429719902363058177> , <@425274498732916736> , <@1252939266871263294> , <@628018527470616606> - can we get your view on this? I can change the EIP accordingly tomorrow if you all agree

**misilva73** 13:15
FYI: <@755913785620824175>

**garyrong** 13:16
> there's a problem with charging CALL in the child frame breaks stipend transfers, transfer() to a fresh account can never cover 183.6k from 2300 gas.
It's raised by <@1126229231572094976>

**misilva73** 13:19
This PR is also related for completeness: https://github.com/ethereum/execution-specs/pull/2900

**garyrong** 13:37
Looks like this point makes the entire proposal meaningless 🥲 . Namely we must pre-frame charge the account creation and refund after-frame if necessary.

**lu_pinto** 14:04
> a) relocate the account-creation state gas into the child frame
I've already given my opinion as well, basically:

CALL and CREATE have different behaviours right now regarding accessing the said account (for creation or not), shouldn't we distinguish both cases? I think we should charge the create at the same time we are trying to load the account. Basically my thinking is what's the rationale for changing the current behaviour?

- CALL: we need to get the code for the account for what to run in the frame. Doesn't make sense to charge the child for its account creation (this will decrease the gas stipend in the child)
- CREATE: don't need the account access until we are in the initcode frame. Which is fine cause initcode frames have boundless gas. It actually matters as CREATE returns 0 if unsuccessful. If you move the OOG check before getting into CREATE you are essentially OOGing the caller so this changes behaviour.


### 2026-06-12

**misilva73** 07:47
Ok, so it seems like we should still make changes for the place where we are charging account creation, but we will need different handling for CALLs and CREATEs. Is this correct?

**garyrong** 12:47
I guess so. there are a few alternatives, one raised by Toni is to charge the state creation after the child-frame. I need to sit down and evaluate the alternatives before saying something

**garyrong** 12:47
But one thing is for sure, we can't move the state charging for account-creation inside of the child CALL frame for backward compatibility

**lu_pinto** 13:26
yes I think the charge for CREATE is wrong right now as it OOGs the caller. I mean you can do it in the caller, as long as you return 0 for CREATE. Most likely, clients will optimize for that.


### 2026-06-15

**garyrong** 05:44
https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/BJmFYqCeGl 

Hi all, please check out this new proposal!

**lu_pinto** 16:48
Hi <@402853454126776320> quoting the hackmd, what I'm looking after answering is this bit:

> 3. Why not charge account creation inside of create-frame?
> 
> It introduces a semantic change silently. Currently (before 8037) the account creation is pre-charged before the create-frame and OOG the parent frame if budget is insufficient. Re-locating the account creation into the create-frame will OOG the child frame only if budget is insufficient.
> 
> This behavior change may introduce some unexpected compatibility issue for on-chain contracts.

I'm looking at the code in @main for besu and I can't seem to find where the account creation is charged in advance. From what I can see charges are only the following:
  - txCreateCost() (32000)
  - memoryExpansionGasCost - reading the initcode from memory
  - initcodeCost(inputSize) — EIP-3860 word cost
  - CREATE2 only: keccakCost(inputSize) for hashing the initcode
Is this something that was introduced in current devnet and I might not be synced with the latest? Can you show me where you are doing it in Geth?

**misilva73** 17:58
The 32k cost includes the cost of account creation. It always assumed the account was always new, i.e. there were no refunds in case the account already existed


### 2026-06-16

**garyrong** 01:09
Yes as Maria mentioned, Create opcode has the intrinsic cost 32K which includes the payment for account creation implicitly

**lu_pinto** 13:43
ok understood the TX_CREATE_COST is still there and that it's only made of regular now, hence decrease down to 9k.

From an engineering POV I understand the urge to make CALL and CREATE aligned but my mind is still split on the child frame approach though because:
- `32k` is much smaller than `120 * costPerByte` so even though there was, supposedly,  a cost accounting for that it wasn't very clear what it meant and it has now increased ~ 3x. Also this `costPerByte` could be adjustable in the future, causing more or less pressure to these cases.
- We are not checking any accounts until we are in the child frame, so consider the case where an account already exists at the address but you OOG the parent frame where previously your child frame just returned 0 in the case of a collision check, not sure about the existance of these kind of cases on chain.

However I guess now I don't have a strongish stance on this.


### 2026-06-17

**garyrong** 06:15
> We are not checking any accounts until we are in the child frame, so consider the case where an account already exists at the address but you OOG the parent frame where previously your child frame just returned 0 in the case of a collision check, not sure about the existance of these kind of cases on chain.

I don't understand the concern here:

Originally, 
- if the gas is sufficient to pay the Create intrinsic cost (32k), and address collision happens, child frame returns 0 and parent frame is not affected
- if the gas is insufficient to pay the Create intrinsic cost (32k), parent is OOG

The behavior is not changed in 8037 right?

**lu_pinto** 08:59
conceptually did not change but the cost did, and that changes behaviour. Cost to OOG parent is 32k right now but it's going to be 183k + 9k after glamsterdam, so the OOG happens way easily even though there could be cases where you wouldn't OOG right now

**garyrong** 09:01
Yes it's true. But the root cause is we raise the state cost significantly, not the regular/state separation.

**garyrong** 09:01
The concern can be applied generally, like the state cost is raised so it may break some on-chain contracts

**lu_pinto** 09:04
yes you could argue we are already raising the cost for writes anyway. I'm just on the cautious side since this does not OOG the current frame because things got expensive, but it OOGs the parent, rather than the child (current frame), which is gracefully handled by returning 0 in cases where it OOGs.
But anyway no strong feelings as before, if everyone feels like this is fine I'm ok with that.

**spencer_tb** 16:01
EELS specs change for this: https://github.com/ethereum/execution-specs/pull/3002
Feel free to take a look!


## Thread: b) reservior-based refund mechanism vs


### 2026-06-11

**misilva73** 13:12
I gave my opinion on this already, but to summarise: I think we should do this unless there is some catch that makes this super hard to implement and/or maintain

**misilva73** 13:16
<@429719902363058177> , <@425274498732916736>  , <@1252939266871263294>  , <@628018527470616606> , <@402853454126776320>  - can we get your view on this? I can change the EIP accordingly tomorrow if you all agree

**misilva73** 13:16
FYI, <@755913785620824175>


### 2026-06-15

**spencer_tb** 14:00
happy with source based so no push back as feels more correct, reservoir based I prefer from testing aspect as having one source for all refunds is simpler

**draganrakita** 14:14
From impl side, either case is fine. I lean on returning it in reservoir, but it is weak opinion, source base is fine too.

**garyrong** 14:16
In the current spec, we reset the reservoir back to its initial value on exceptional halt. What it does under the hood is: calculate the spilled amount into the regular, burn it alongside other regular if spill is non-zero. 

What it does is essentially source-based.

IMO, if we want to do this, source-based mechanism is better.


### 2026-06-17

**spencer_tb** 13:44
Source based specs change in EELS: https://github.com/ethereum/execution-specs/pull/2999
Feel free to take a look!


### 2026-06-19

**chfast** 11:48
The LIFO there is only a concept, but implemented by two counters?

**draganrakita** 12:02
~~I did intend to implement it with two counter, `reservoir` and `state_gas_used`, and on frame revert take into account `parent_reservoir` so any gas of `state_gas_used-parent_reservoir` would be returned to regular gas. But i am not sure if this is correct~~ i think there is a need for third counter bcs of state refunds

**spencer_tb** 12:12
We did it with 2 counters but I'm sure there are other ways!

**draganrakita** 12:16
<@755913785620824175> you have three counters, `state_gas_spilled`, `state_gas_left` and `state_gas_used` , right? After thinking about it and taking state refund into account, i think we need three

**spencer_tb** 12:21
Yeah sorry we use 3! Thanks

**misilva73** 12:26
This is how the EIP does it also. I am not sure if there are better ways to acheive it or not

**chfast** 12:36
But when do you need `state_gas_used`? Only at the end of a frame? Then you can compute it there. I'm trying to verify this claim, hold on.

**spencer_tb** 12:59
I think you are right that you can do end of frame but I think it makes sense for EELS to keep it inline (charge/refund paths etc) as it maps 1:1 to the EIP currently

**chfast** 13:02
Fine, but EIP use tx-level running counters anyway?

**chfast** 13:37
Created PR anyway for PoC. you can close it if you don't want it. https://github.com/ethereum/execution-specs/pull/3027

**chfast** 15:04
This simplification is quite interesting: https://github.com/ethereum/execution-specs/pull/3027/changes#diff-26f6bc48cc9c6fabb253819bfdaf2c76812f7422389fa1c0b2092e29b76d40e0R252.

Anyway, there is the identity for `state_gas_used = message.state_gas_reservoir - state_gas_left + state_gas_spilled`. The `message` is always "in cache" so you only need 2 out for 3 counters in the implementation. Before source-based accounting, any 2 would do, with source-based having spilled available is probable most convenient. In the EIP we could also apply this or at least add this as invariant.

**spencer_tb** 15:39
Yeah I like it 😄


### 2026-06-24

**garyrong** 03:59
Yes, you can compute it if you save the "initial state reservoir" after entering the frame.

**garyrong** 04:02
The per-frame invariant is always held: `state_gas_left + state_gas_used = initial_state_reservoir + state_gas_spilled`. Depends on the implementation, if you have `initial_state_reservoir` available in the cache, then no need for `state_gas_used` counter

**garyrong** 04:06
Btw, something irrelevant, i want to raise an interesting corner case that in "source-based" refund, it's still possible to move the gas from regular to state reservoir. For example:

- in frame a, state 0->x, charged from the regular;
- frame a ends successfully
- in frame b (sibling), state x->0, `state_gas_spilled` is initialized as zero per-frame, gas is refunded to reservoir
- frame b ends successfully, returning the gas to parent's reservoir

I don't think there is anything wrong, just want to raise that it's still possible to move gas around across the frame

**draganrakita** 09:27
Yeah this is needed so that subcalls dont go over their gas limit.


### 2026-06-25

**misilva73** 12:52
After thinking about this, I still think the current LIFO design is the best. I know this edge exists, but the alternative (i.e., not state_gas_spilled to zero when entering a new frame) has more problems.


## Thread: block-level regular gas


### 2026-05-20

**draganrakita** 10:55
Hey, I am trying to wrap my head around this. It does make sense to not use floor for `block_regular_gas_used` .

Just to confirm:
* We want `block_regular_gas_used` to be without floor. As it is not a work that was done.
* We want floor only to be included for `tx_gas_used`, as tx to pay more if floor is not hit.

Maybe confusing thing for me, for `tx_gas_used` should floor only be accounted for `regular+state` gas or just `regular` part?

**garyrong** 11:28
i think it's `regular+state`

**garyrong** 11:28
maria just opened a pr to clarify it https://github.com/ethereum/EIPs/pull/11706/changes

**misilva73** 11:53
> We want block_regular_gas_used to be without floor. As it is not a work that was done.

I think you may be right. I was going from the current spec, which included the floor, but the spec before 8037 was actually:

```python
block_output.block_gas_used += tx_gas_used_after_refund
```

So it does not incldue the floor. <@402853454126776320> , in that case, this should be simpler. The formula would be:

```python
tx_state_gas = intrinsic_state_gas + tx_output.execution_state_gas_used
tx_regular_gas = tx_gas_used_after_refund - tx_state_gas

block_output.block_regular_gas_used += tx_state_gas
block_output.block_state_gas_used += tx_state_gas
```

And after 7778, we would do:
```python
tx_state_gas = intrinsic_state_gas + tx_output.execution_state_gas_used
tx_regular_gas = tx_gas_used_before_refund - tx_state_gas

block_output.block_regular_gas_used += tx_state_gas
block_output.block_state_gas_used += tx_state_gas
```

Would this make sense, <@429719902363058177> ?

**spencer_tb** 12:22
> We want block_regular_gas_used to be without floor. As it is not a work that was done.
Why is this the case here? Can't figure this one out

**draganrakita** 13:16
We want for `block_regular_gas_used` to contain only gas that was spend on CPU work, this was a reason why refund was removed, and it is same idea why we dont want to use floor gas in its calculation.

**draganrakita** 13:17
You still want to charge the tx user for this gas, but you want to pack block with transactions that actually did the work.

**misilva73** 13:50
As an example, if a transaction triggers the call data floor, it will be charged a higher call data cost and the total gas used charged to the user is higher than the gas used during execution. The question is - how should block fullness be defined? Should it only be the execution work that was actually performed or should it be the higher call data cost that tje suer paid?

**misilva73** 13:51
e.g., in a world without state-gas, should a transaction with a 15M call data floor and 10M gas used contrinute with 10M or 15M to the block's gas used?

**draganrakita** 14:28
Slight correction on formulas:
```
1. tx_gas_used_before_refund = tx.gas - tx_output.gas_left - tx_output.state_gas_reservoir
2. tx_state_gas = intrinsic_state_gas + tx_output.execution_state_gas_used
3. tx_regular_gas = tx_gas_used_before_refund - tx_state_gas

4. block_output.block_regular_gas_used += tx_regular_gas
5. block_output.block_state_gas_used += tx_state_gas
```

And `tx_gas_used` would become:
```
6. tx_gas_refund = min(tx_gas_used_before_refund // 5, tx_output.refund_counter)
7. tx_gas_used_after_refund = tx_gas_used_before_refund - tx_gas_refund
8. tx_gas_used = max(tx_gas_used_after_refund, calldata_floor_gas_cost)
```

**draganrakita** 14:29
I guess it does not make sense to add floor or tie to `block_regular_gas_used` as they are done on `tx_gas_used_before_refund` (state+regular)

**draganrakita** 14:32
So from this formulas,
line 6: maximum refund is 1/5 of both (state+regular) gas
line 8: floor gas takes into account both state gas and regular gas. This should be okay i guess.


### 2026-05-29

**garyrong** 02:43
Any update for block-level gas accounting? Shall we do with <@429719902363058177> 's formula?

**misilva73** 06:48
Yes, I will update the EIP today with these formulas, which I think are the same s Dragan's

