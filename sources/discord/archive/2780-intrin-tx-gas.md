# #2780-intrin-tx-gas

Eth R&D Discord, category: EIP-development. Source: github.com/ethereum/eth-rnd-archive.


### 2026-05-19

**gurukamath** 06:53
<@968526635735326741> Is it safe to assume that [this PR](https://github.com/ethereum/EIPs/pull/11645) is the general direction that EIP-2780 is moving in and that we are just waiting for the final numbers from the benchmarking? If that is how it is, I can get moving on updating the EELS implementation and tests to align with this.
IIRC, there are no other design points that need clarification

**draganrakita** 08:20
I am reading the EIP and can we simplify edge cases:
* Remove self-transfer case
* Remove precompile case
These are really not necessary or important and just make EIP more complex.

**gurukamath** 09:06
Good point. They made sense from the initial thought process behind the EIP. That you pay for whatever work has to be done. But they are probably too niche to carve out an special rule in the spec.

**draganrakita** 09:12
self-transfer does nothing, it is basically a troll call. While precompile call can be used as a cheaper way to "burn" eth but this does not make sense to stipend burning of eth 😄

**misilva73** 12:27
Yes, I think this is the general direction. However, two caveats there:
1. We will likely not have the cost of an ETH transfer to an existing EOA go above the 21k. We are currently collecting benchmarks to check the base performance of these transfers and we will likely adjust the numbers based on the results.
2. Once the BAL optimizations are more stable, we will see if the performance of accessing EOA is significantly lower than accessing contracts. At the moment, their are not, but this may change. If it does change, we may want to bring back the CODE NO_CODE costs

**misilva73** 12:28
I was trying to cover as many cases as possible. I think is is usually better to have more info the EIP than less info

**draganrakita** 12:39
But this is not about more info, it introduces additional checks that are not necesarry. Now in txpool we need to know what precompile addresses are, it complicates things.

**misilva73** 12:46
Ah, so you are saying that self trasfers and precompiles should pay the same as a transfer to a EOA?

**draganrakita** 12:46
Yeah, would just remove those cases

**misilva73** 12:49
Ah, got it. <@316280621783580673> , would you be ok with this simplification?

**ben_a_adams** 12:55
You mean with value?

**ben_a_adams** 12:58
Precompiles I don't care about; sending ETH to a precompile is just silly 🙂

**ben_a_adams** 12:59
But to self you are already updating balance; so is net 0

**ben_a_adams** 13:00
Also already don't emit Eth transfer event for this case; so have the branch?

**ben_a_adams** 13:08
Could be sending 50bits of data to an inbox with your blob 🤔

**draganrakita** 13:10
It is in different part of code as this is about intrinsic gas calc, the simpler it is the better. But dont have stronge stance on it.

**draganrakita** 13:11
wdym, this is only active if value is sent.

**ben_a_adams** 13:11
Is good for theoretical TPS numbers 😅

**ben_a_adams** 13:11
Can record something onchain via value rather than calldata


### 2026-05-27

**draganrakita** 13:33
PR to remove self-transfer and precomile target cases: https://github.com/ethereum/EIPs/pull/11735


### 2026-05-29

**gurukamath** 09:11
Why does this say that we charge the cold access cost for 7702 delegations, even in cases where the address is in the access list?

**draganrakita** 13:20
It is pain and not performant to touch access list  (access list is vec struct, while you would need hashmap) to figure out if any of caller, target or eip7702 delegate are present. Especially within txpool.

Access list is always going to cost more than ordinary cold load so using it is going to be discouraged.

Only people that made mistake would add items to access list. Purpose of access list was mitigate storage/account gas load increase, but with all gas changes that we do, its purpose is decreased.

So after taking all of above into account, it looks beter to simplify checks and make a cost be always a cold load.


### 2026-06-01

**gaxanh** 17:36
Do you mean that only cold access charges will be applied to precompiled at the top level, while internal calls to them will be exempt under 2929?

**draganrakita** 17:40
Yeah only top level, idea is to consider everything as cold load


### 2026-06-02

**gaxanh** 02:50
Does the exception to EIP-3651 (warm coinbase) implicitly apply to this EIP?

**draganrakita** 10:28
On top level i would say we dont want it, it is more problematic to support in txpool and it is niche usecase with not big impact or benefit. Coinbase (or block builder) is chosen pseudorandomly so it is hard to filter those, so you would always assume target is cold in txpool (as you dont have this info), and you could charge less when exeuction starts but having this diff is not worth the effort imo.

**gaxanh** 16:22
I mean, you should add something to clarify its interaction with this EIP.


### 2026-06-05

**gurukamath** 13:25
Two more nuances of EIP-2780 that are worth clarifying in the EIP document. Both have to do with how this interacts with EIP-7702 transaction type 4. 

1. If the `tx.to` did not have any delegation target before the current transaction and the current transaction set / changed the delegation, we should not charge the cold access cost for the delegation since that is already paid for
2. If `tx.to` is a non-existent account before the transaction and the current type 4 transaction sets a delegation on it, we should not charge a new account cost on it since this is also already paid.


### 2026-06-10

**misilva73** 08:50
Did a major rewrite to 2780 here: https://github.com/ethereum/EIPs/pull/11645

After some back and forth of client optimizations, it is becoming likely that having eth transters cheaper than the current 21k will not be possible. I update the eip flavor to match this and also added the most likely numbers based on what I am seeing in optimizations. 

This rewrite should also cover the issues already raised by <@429719902363058177> and <@830368514225340436> . Would love to have your feedback there. Also <@316280621783580673>, when you are back, let me know what you think


### 2026-06-16

**misilva73** 07:36
Pinging here again. It would be great to get your comments on the new EIP draft so that we can work on the spec for glamsterdam-devnet-6


### 2026-06-24

**garyrong** 03:22
Question, EIP-2780 doesn't state what if the gas budget is insufficient for charging the account-creation if the recipient is empty and transaction carries value; or the charge for accessing delegate;

This must be processed after applying the authorization, therefore, not part of IntrinsicCost.

My question is, if gas is not enough, shall we invalidate the entire the transaction as we do in other cases (before entering the call frame)? Or we just interpret it as an exceptional halt.

**gurukamath** 06:22
If the transaction OOGs here, I believe it is to be interpreted as an Exceptional halt. I remember this was part of the EIP text at one point but might have been deleted by accident.
<@968526635735326741> I think it might be worth adding back the OOG scenario explicitly in this [line](https://github.com/ethereum/EIPs/blob/34f7405965ea5cc7135050e1741d903971a1fb6b/EIPS/eip-2780.md?plain=1#L85), along with contract creating tx initcode revert.

**gurukamath** 06:27
The whole idea behind splitting the gas charges into intrinsic gas + later charge for new account creation/ delegation access, was to allow transactions to be validated/invalidated without needing further state access

**misilva73** 07:38
Agreed. I will update the EIP

**draganrakita** 09:30
For confirmation, spec (and tests) are still doing eip7702 refund to the reservoir, and not doing source based refund, right?

**draganrakita** 09:41
For confirmation, spec (and tests) are

**chfast** 10:21
I have a question why the access list doesn't worm the 7702 delegations? See  test `test_top_frame_charges_delegation_in_access_list`.

**gurukamath** 10:58
The delegation is in the access list, but the top level frame continues to charge cold access cost. See [here](https://github.com/ethereum/EIPs/blob/34f7405965ea5cc7135050e1741d903971a1fb6b/EIPS/eip-2780.md?plain=1#L80)

**gurukamath** 10:58
More context here https://discord.com/channels/595666850260713488/1504670887851327648/1509909296471736472

**chfast** 12:45
It seems we are stacking up exceptions to the exceptions... and the EIP is not consistent. https://github.com/ethereum/execution-specs/pull/3045

**chfast** 12:47
But at least we make it very hard for zkEVM to catch up... very well.

**chfast** 12:51
For me this is horrible change. I have a warm account (because access list says so) and suddenly during EVM execution in one place how am I suppose to know if an account was warmed by access list or some other rule?

**misilva73** 13:42
Cany you explain this? I am not following what the issue is

**chfast** 14:09
I'm confused by this rule: 

> if the recipient is an [EIP-7702](./eip-7702.md) delegated account, charge an additional `COLD_ACCOUNT_ACCESS` in regular gas;

where we consider the delegation address always cold, although in some cases it is not actually cold.  But I start understanding this is for instrinsic cost simplicity. 

But note ( <@429719902363058177> <@755913785620824175> ) that there are ways to warm an address other than the access list: sender, coinbase, precompiles. And all of these cases must be tested now.

**gurukamath** 14:20
There are already tests for these other cases (sender, coinbase, precompile) in the previous release. But yeah, do we even actually want to carve out this exception to the warm/cold behaviour is a discussion worth having


### 2026-06-25

**garyrong** 02:19
QQ, for the empty recipient and transaction carrys the value, if the recipient is the precompile, shall we charge the account-creation cost?

**mariusvanderwijden** 06:21
Currently we don't in the spec tests

**gurukamath** 06:36
Yeah. Going by the EIP document, we should charge the account-creation cost here. Probably not worth it to carve out an exception for no-balance pre-compiles. I'll update the EELS implementation and the spec tests.

**danceratopz** 10:35
Updated by <@830368514225340436>:
- https://github.com/ethereum/execution-specs/pull/3048
- https://github.com/ethereum/execution-specs/releases/tag/tests-glamsterdam-devnet%40v6.1.0

**danceratopz** 10:35
Thanks for catching and raising this!

**misilva73** 12:37
EIP updated to clarify this: https://github.com/ethereum/EIPs/pull/11834

**garyrong** 13:44
<@968526635735326741> May i have another change request? <@360491619402776577> found that with 2780, we should also use TX_BASE_COST for floor calculation IIUC. It's worthwhile to explicitly mention that in the EIP

**misilva73** 14:49
Here you go: https://github.com/ethereum/EIPs/pull/11836

Good catch!


### 2026-06-26

**garyrong** 03:29
The change looks good to me.

One comment (I think it's correct, but just to double-confirm):

> if the recipient is non-existent and tx.value > 0, charge STATE_BYTES_PER_NEW_ACCOUNT × CPSB in state gas;
Here we use non-existent check for account-creation condition. It's correct because EIP-7523 ensures all the empty objects have been cleared and before executing any bytecode, it's not possible to **touch the non-existent account** and make it becomes **existent but empty**. 

Empty is the most correct condition to determine if account creation should be applied. For example, SelfDestruct can leave a transient EIP-161-empty account (transfer zero to beneficiary). In this case, we must charge the account-creation for transient empty account if it's changed to non-empty status.

But here, I think it's fine to use non-existent check.

**garyrong** 03:31
For future defensive consideration (like we introduce some touch operation beforehand), this will be broken. Maybe just use Empty check is better?

**garyrong** 03:31
I don't have strong opinion, i think both ways are fine for me

**misilva73** 07:02
Happy to change. What do you think, <@830368514225340436> ?

**gurukamath** 08:12
I'm ok either way. The EIP-161 already says "No account may change state from non-existent to existent-but-_empty_. If an operation would do this, the account SHALL instead remain non-existent."

**garyrong** 08:28
OK, so at the protocol level, esp after EIP-7523, `Empty` is semantically equivalent with `Non-existent`.
  
- All `Empty` accounts should be cleared before EIP-7523. 
- And any operation (such as zero-value transfer) touchs the non-existent account, the account should remain non-existent. 
- transient EIP-161-empty account is no-longer possible/valid at the protocol level, during the execution

**garyrong** 08:29
I am fine with both. Just confuses me a bit with different terms in different place

**draganrakita** 10:30
Charging just `COLD_ACCOUNT_ACCESS` was a simplification from previous EIPs, but it does feel strange with new mechanism of halting in this part of code.

**draganrakita** 10:31
I think this new mechanism is really important (we didn't have it before) and imo we should leverage it as much as possible (Expecially with open questions that we have rn).

Mechnanism that could halt transaction (tx is still valid) even before creating first frame.

**draganrakita** 10:41
So if this mechanism is propagated, it would mean:
* Intrinsic gas for authorization list covers: warm loading and signature recovery per auth item.
  * Runtime gas should cover cold load and state creation.
* Intrinsic gas if value is zero: should cover value change (We could even do runtime check for it).
   * Runtime gas should cover: cold loading of target, loading of delegation target (be that warm or cold), and target creationg (if it happens).
   * Intrinsic Tx create, would do similar (init code analysis charge, and warm accesses), and charge gas in rutime if account is not existing etc.

**draganrakita** 10:51
My thinking is intrinsic gas should be easy to check (without a lot of state access bcs of txpool) and it should cover most basic things. Overcharging that returning gas back is getting abused. For CREATE/CREATE2 opcodes we need it as callee and caller interaction and who sets gas limit, and who is charged matters, and this was the way how it is done, but for intrinstic gas, this does not feel the same.

**chfast** 11:51
Does this play nicely with floor gas?

**draganrakita** 11:53
Floor gas is seperate from this, it is calculated from bytes, and it is applied at the end, so it should play nicely aka we need to spend at least floor gas amount in any case.

**chfast** 11:55
We check if the sender can cover it before execution, that's why I'm asking.

**draganrakita** 11:58
Oh true, but i would guess you need to check `if floor_gas > tx.gas_limit { invalid_tx!()}` so this wouldn't change, right?

**chfast** 12:25
I think I wanted to say there are other checks than intrinsic gas which can fail a transaction. But I like your direction.


### 2026-06-29

**garyrong** 03:01
floor cost and intrinsic cost is computed without interacting the state. So for the case of warm/cold delegation, it's fine.

**chfast** 07:39
I agree. My point was: the idea is good, but we should come with a prototype impl as this parts of EVM are massive.

**misilva73** 08:26
I think we should discuss this on ACDT today. <@429719902363058177> , can you raise it? Also, do we have a resolution on <@1252939266871263294> 's proposal?

**draganrakita** 10:07
Added comment to github issue


### 2026-06-30

**gurukamath** 08:28
Just to get a bit more concrete on the proposed changes here

1. `REGULAR_PER_AUTH_BASE_COST` -> charged per auth from regular gas; charged at intrinsic phase
2. `STATE_BYTES_PER_NEW_ACCOUNT × CPSB` -> Charged from state gas for every non-existent authority; charged at  run-time phase 
3. `STATE_BYTES_PER_AUTH_BASE × CPSB` -> Charged from state gas net-new delegation bytes are written; charged at  run-time phase
4. `ACCOUNT_WRITE` -> Charged from regular gas for every non-existent authority; charged at run-time phase

A transaction can be included in a block if 1 passes. If 2, 3 or 4 OOG, it exceptional halts and consumes all gas

Open question would be if we revert the state updates upon OOG?

**gurukamath** 08:38
On the partial state update reversion question, I'd argue that we should revert.
1. Partial delegation setting seems likely to open the surface area for edge cases without significant upside benefits. (This is almost never what a type 4 transaction sender wants)
2. Also, that choice makes the gas consumption semantics consistent (similar to `create-revert`. State gas refunded upon revert, regular gas is consumed)

**draganrakita** 08:43
Yes this is more concrete! Would add warm/cold access as it is missing.

**draganrakita** 08:46
Reverting does feel more aligned with expectations. And Partial state change open more edge cases for bugs and unexpected state transitions. But on this topic, I dont mind either way.

**misilva73** 11:26
I think we should revert the state updates upon OOG. Otherwise, we may risk undercharging for state creation


### 2026-07-02

**draganrakita** 11:28
Have made PR that introduces runtime cost and splits previous gas function intro intrinsic and runtime: https://github.com/ethereum/EIPs/pull/11844 pls take a look

**misilva73** 11:58
Left a couple comments. The main one is about the addition of the WARM_COST pre-charge. I am not sure I see the point in that. That will then chnage a lot of the remaining changes, so I wnated to settle that one before sontinuing the review

**draganrakita** 12:12
I wanted to be accurate about it, and the gas for warm/cold is considered. This means that if target/to address is already in auth_list/access_list we will not charge additional cost for warming. 

Initial version of eip2780 did this as part of intrinsic gas this meant fetching state and doing this inside txpool, if it is part of runtime it looked okay to me. We already need to add cold/warm cost if target/to is delegate.

**misilva73** 13:12
> Initial version of eip2780 did this as part of intrinsic gas
Did it? This was not how the EIP was drafted, right?

I think there is a simplicity argument for doing it simpler for the auth_list/access_list. Both mechanisms are not that much used, so I would rather that just everything as cold

**gurukamath** 13:18
I think we should always charge cold access for recipient in `intrinsic` and warm/cold (as applicable) for delegation target during `runtime`

**gurukamath** 13:19
Adding a cold `to` surcharge in run-time seems too complex without much payoff

**draganrakita** 13:19
From [here](https://github.com/ethereum/EIPs/blob/75e3e82c22f30dc8465ced0bbbf984b4f03e8667/EIPS/eip-2780.md)  `CALL warms its to after charging the appropriate cold cost if cold.` and even there was case if `tx.to` is precompile

**draganrakita** 13:21
At this point, i dont mind it, it is more accurate to charge warm/cold even for `tx.to` but it is not something that matters a lot to me.

**gurukamath** 13:25
Just want to confirm. This comment still holds right? https://discord.com/channels/595666850260713488/1504670887851327648/1509909296471736472

**gurukamath** 13:27
Cause if it isn't, we can just charge warm/cold recipient at the intrinsic level itself

**draganrakita** 14:02
This comment was about intrinsic gas and additional fetch inside txpool. With runtime gas I am fine to be more precise.

**misilva73** 14:04
You are using an old version of the EIP. I don't think we want to do this

**chfast** 14:07
Have you discussed the clash with EIP-7623? I.e. what is `TX_BASE` now?

**draganrakita** 14:12
We didn't, will add note about it in EIP-2780, `TX_BASE_COST` is `12,000` rn.

**chfast** 14:18
Thanks. Back to messing with 8037 then...

**gurukamath** 14:27
In that case, I'd propose the following
1. transaction recipient - charge cold access at intrinsic level. (no warm at intrinsic + surcharge at run-time)
2. Type 4 transaction auth tuple authority - charge cold access at intrinsic level. (no warm at intrinsic + surcharge at run-time) => `REGULAR_PER_AUTH_BASE_COST = 7816`
3. delegation target of the transaction recipient - no charge at intrinsic; charge warm/cold (as applicable) at run-time

**mariusvanderwijden** 14:31
You're coming from this from a different angle than us.
We figured out today 🙈  that in the current spec we are not using LIFO  but refund straight to the state gas.
This is (afaiu) only necessary because of this.
I would like to get to a world where we either
(1) Don't refund state gas in the outer tx frame
(2) Use LIFO when returning state gas in the outer tx frame

**mariusvanderwijden** 14:32
cc <@402853454126776320>

**draganrakita** 14:33
I think this is really good summary! I wouldn't mind it, but still prefer more granular thing that is in RP.

Would like to see what other clients think about it (dont want to tag all teams, but <@&1460290804898861117> tag looks okay)

**garyrong** 14:34
But the state gas refund is inevitable even with dragan's proposal. One example is for creation-tx, it's always possible the creation frame will fail and the pre-charged state cost has to be refunded

**draganrakita** 14:38
That looks fine, as it aligned with what sub frame would do.

**garyrong** 14:39
Yeah I am replying to Marius. (1) is not possible


### 2026-07-03

**gaxanh** 02:16
I noticed that transferring ether in intrinsic tx has a `TX_VALUE_COST = 4,244`, while transferring ether internally has an `ACCOUNT_WRITE = 8000`. This means the price for transferring ether is inconsistent, which seems illogical.

**misilva73** 07:51
Based on our benchmarks, to have an execution performance of 100Mgas/s, a eth transfer with value should be 21k and a eth transfer without value should be 15k. The diff (6k) is the added cost of sending value. I am not sure why is lower than the difference between a CALL with value and without value (which atm is 8k), but this is what we observe in benchmarks

**misilva73** 07:54
One possible reason for this is that given that eth transfers do other stuff besides IO (and their total cost is higher), we cannot fit as many IO operations as when we do this with CALLs. So the diff could come from the IO bottlenecks

**garyrong** 07:56
it's the sum of the regular-gas primitives. Checkout  Interactions with other EIPs section in 2780

**garyrong** 08:03
I like this proposal. I am prototyping dragan's proposal today, semantically it's more correct to charge the warm in intrinsic and apply surcharge in runtime, but it comes up with these complexities:

- when process the authorizations, we must explicitly check if the remaining gas is sufficient for an authority access, if not, the authority access should be avoid for minimizing the BAL size
- when process the authorizations, we should still surcharge the cold access after loading the authority even if the auth is invalid (nonce mismatch), EIP change doesn't mention that
- when process the call recipient, we must explicitly check the gas affordability before accessing it (for account-creation)

With overcharge cold access, these complexities can be avoided

**misilva73** 08:04
I noted on the [PR](https://github.com/ethereum/EIPs/pull/11844) that I think we should simply do the cold charge. The use cases where we have overcharge are not big enough to compensate the complexity in my opinion

**garyrong** 08:06
And can i have a quick clarification, **current 2780 EIP says**: 

> If a contract-creation transaction’s initcode reverts, the transaction remains valid. In that case STATE_BYTES_PER_NEW_ACCOUNT × CPSB is not charged and is refilled to the state_gas_reservoir
It sounds weird to me. After executing the create-frame, we already split the regular/state and shouldn't we use the LIFO for refund?

**misilva73** 08:41
I think this is a good point. We can use LIFO here

**draganrakita** 09:57
It looks like other clients didnt give oppinion on this so they are probably fine.

**draganrakita** 09:59
Will change PR to address this and include cold charge in intrinsic, this is supported by Maria, Gary, Guru and i see spencer put 100 emoji 🙂

**garyrong** 12:16
<@968526635735326741> <@429719902363058177> <@1126229231572094976> for authorization processing in new EIP-2780

With new 2780, we process all the authorizations in runtime, it's still possible to cancel the previous delegation, e.g., delegate from 0->a->0. The net state change will be zero and nothing should be charged for state growth.

We have a few options here:
- process authorizations one by one and charge the gas accordingly, for 0->a, we charge the state cost (and the regular), for a->0, we refund the state cost and charge the regular. In this way, we can minimize the BAL size just in case the remaining gas is insufficient to cover all auths (prevent authority access for following auths)
- we calculate the gas for the entire authorizations and then charge them in one shot. As we will pay the cold access in IntrinsicCost, so it's fine to blindly access all the authorities. The good side is we can get rid of the charge-and-refund mechanism, the downside is we may include some extra authorities in BAL which can be prevent by checking the gas step by step

Would be appreciated to get some insights!

**draganrakita** 12:18
Isn't nonce bumped in account?

**garyrong** 12:20
Yes, i think charging gas step by step is semantically more correct, but we still need the refund mechanism there (for delegation indicator)

**draganrakita** 12:21
refund about what, account gets changed right?

**draganrakita** 12:21
Can you be more precise what item goes from 0->a->0

**garyrong** 12:22
For the delegation marker.

**garyrong** 12:23
`STATE_BYTES_PER_AUTH_BASE × CPSB`

**draganrakita** 12:26
I see

**draganrakita** 12:26
Imo if we want with simplification on cold load gas, i would just ignore this case, if user added three authorization that does nothing, let him pay and not complicate things.

**garyrong** 12:38
In both approaches i proposed, user will all pay nothing for state cost (it's correct). 

The main difference is for (1) we charge the gas step by step, and if gas is insufficient, we can abort this process earlier and minimize the BAL size, for (2), the only good side is we can simplify the implementation by getting rid of the auth-charge-then-refund, but we may do more work than the gas supplied.

I think (1) is better in general

**jochembrouwer** 12:49
We should think of the edge cases as well. For (1), we need to strictly specify the order of gas cost deductions are handled with the newly introduced gas costs. Especially EIP-7702 is tricky here. The test set would be something like EIP-7702 transactions with up to N authorizations (which could for instance set delegation, remove delegation, set delegation on same account) where we test for an exact range of tx gasLimit (which is exactly on the boundary where something "else" happens, e.g. a BAL item inserted or changed)

Note that the pre-execution gas costs deduction is a new concept. This is especially weird in the EIP-7702 context: currently, the gas cost to do any operation is always there by definition (part of intrinsic gas cost). If the execution part fails/OOGs, then all the state changes in the execution part are rolled back, but the authorizations stay. Current EIP draft changes this, where if the pre-exec gas cost deduction fails, it rolls back authorizations (?).

Why are we not raising the intrinsic gas cost of EIP-7702 such that this state creation gas is covered? Then we don't have to change anything regarding this logic. Has this been considered?

**garyrong** 12:54
> For (1), we need to strictly specify the order of gas cost deductions are handled with the newly introduced gas costs.
Yes true.

> Current EIP draft changes this, where if the pre-exec gas cost deduction fails, it rolls back authorizations (?).
I think the authorizations will also be reverted

**draganrakita** 18:01
You have same mechanism already in frame, so I assume bal already supports this.

We already have case where tx can be halted in pre execution, so we are just propagating this to auth list. And overcharging feels weird, if we apply it in tx context than basic gas_limit would be 200k and you would return back what is not spend.

And eip7702 already needs changing as with state gas it has state refund. Idea for design in PR is to see what is best protocol by ignoring what is currently implemented, and that basically means unifying what is done inside frame to pre execution.


### 2026-07-04

**gurukamath** 07:03
One nuance worth deliberating over at this stage is what happens if a type 4 transaction has enough gas to pay for all the authorizations at the run time level but OOGs due to one of the other gas charges at this level (it's recipient is non-existent for example). In that case, do we roll back the set authorizations or not?

Option 1 - We roll back. This is better in terms of protocol simplicity (we don't have to create 2 different OOG handling semantics at the run time level) and is consistent with the line we have taken so far - the user has to make sure they have included enough gas for what they want to do in the tx.

Option 2 - We don't roll back. This is consistent with current 7702 semantics - once the tx has enough gas for authorizations, it gets the authorizations done.

I'm leaning towards option 1 just from a simplicity perspective but curious to hear what others think


### 2026-07-05

**gaxanh** 04:55
My guess is that the 8k cost actually represents two account updates, one for the caller and one for the callee. Comparing 6k to 8k is illogical because 6k already includes the cost of emit logs; removing that leaves 4244, approximately half the value of 8k, I'm not sure if this is a coincidence from the measurements. I recall that previous versions of this EIP had a `STATE_UPDATE` parameter and the cost was based on the number of account updates, but I don't understand why we removed it. Similarly, the 12k figure could be derived from 3k ecrecover + 3k access + 4244 account updates + 110 * 16 envelopes.

I also believe that the 10k cost of `STORAGE_WRITE` includes the cost of updating the storage root on the account, meaning the actual cost for updating one slot is 10k - ~4k account updates = ~6k


### 2026-07-06

**garyrong** 06:13
https://github.com/ethereum/EIPs/pull/11844/changes#r3526635702

<@429719902363058177> <@968526635735326741> let two questions, please take a look

**gaxanh** 06:35
I don't see a case for self-transfer to 7702 delegated. This case should be similar to ETH transfer to self except for the additional cost of accessing the delegated address, meaning the price is 15k instead of higher

**misilva73** 07:20
> My guess is that the 8k cost actually represents two account updates, one for the caller and one for the callee. 

No, this is not true. The `TX_BASE` covers the access and write for the caller

**draganrakita** 07:43
<@508125616940515329> you had a lot of question around values of TX_BASE and why can't we use values from EIP-8038

**draganrakita** 07:58
Yes, this should be defined. I dont mind both option. I would say for Option 2 that journal checkpoint is easy to create so would ignore protocol simplicity argument.

Lets frame it like this, in future if we have new tx that does state change (for example after or before eip7702) what would we expect if we dont have enought gas. I would say revert is better as atomicity of tx is preserved.

**misilva73** 07:59
I would also lean towards option 1

**misilva73** 08:00
<@429719902363058177> , did another round of comments and answered a coupld of questions

**misilva73** 08:00
Are we ok to sort all the remaining questions? Or do we need to bring up anything else on ACDT?

**draganrakita** 08:03
Going through the comments, but i think most of them are clarifications. Only open question is what to do if create target is already existing, pavel raised this for frame [here](https://discord.com/channels/595666850260713488/1504670813339652169/1522522217152253962) but it does apply on eip2780

**gaxanh** 08:52
As I mentioned above, `TX_BASE` is the cost of tx.sender (caller) alone, but it's also always written in tx.sender and is understood as **half of** `ACCOUNT_WRITE` (`TX_VALUE_COST`). The `TX_BASE` analysis shows that updating tx.to is **half of** the remaining `ACCOUNT_WRITE` (and we only have a maximum of one update in the case of transferring ether at the intrinsic level). In internal tx, there are always a maximum of 2 accounts updated, so the cost is folded into `ACCOUNT_WRITE`. Did I misunderstand anything?

**gaxanh** 09:37
I think it's better to keep the current EIP-7702 behavior. I initially expected reverts to be atomic, but since they are not, I don't think the authorization tuples should be affected by them either.

**gaxanh** 10:32
I'd be in favor of removing the intrinsic costs from EIP-7702 altogether and instead charging gas lazily on each access. If execution runs out of gas, it should halt and revert all prior state changes. Assuming there are no technical objections, this is the approach I'd prefer to see.

**draganrakita** 10:37
I think all PR questions are addressed, pls check it again: https://github.com/ethereum/EIPs/pull/11844

**jochembrouwer** 10:38
I'll re-read the entire EIP 🙂 Thanks for the feedback on my comments 😄

**chfast** 10:42
Will 8037 update follow? there is a big overlap and they contradict now.

**jochembrouwer** 13:55
I am sadly late for acdt. One of the points which I think make the repricing set of the EIPs confusing is the (circular?) dependency tree. 8038 should lay out the storage costs, 8037 the state creation costs, and 2780 the tx level costs. Now it seems like rules are in multiple places and contradicting each other in some cases. We should fix this by having each EIP have clear "boundaries" what it defined and what rules it "owns"

**jochembrouwer** 13:55
Will attempt to listen in on first half

**misilva73** 13:57
> 8038 should lay out the storage costs, 8037 the state creation costs, and 2780 the tx level costs

I think this is the right breakdown. I what I had before these new changes was this, but then I would also reference the other EIPs when it made sense.

For now, let's focus on moving on the the design and then I can clean up the EIPs

**lu_pinto** 14:17
I share the same opinion as <@508125616940515329>  these 3 EIPs should all be a single EIP. The authorization list part also has state costs associated so I guess the intrinsic part and the state part of 7702 will now be split across 2780 and 8037

**jochembrouwer** 14:22
I disagree that it should be a single EIP, this would be too big and all-over-the-place. With the mentioned "focus points", these EIPs do not have circular dependencies but instead link or build on the EIPs they depend on. That would be 2780->8037->8038, so EIP-2780 can link back to EIP-8038, but EIP-8038 cannot link back to EIP-2780, it should all build upon each other

**jochembrouwer** 14:22
The main part is that we should remove the circular dependencies and rules in multiple EIPs, which "should be" the same rules but tend to diverge, the reason is the EIP process where you cannot update two EIPs at once

**lu_pinto** 15:04
thanks for clarifying, misunderstood your stance then. Still think they should be altogether - impossible to not split the authorisation costs between 2 EIPs. Anyway, this is a small nit and a waste of time discussing but just wanted to get it out of my chest 😄

**gaxanh** 16:21
I think it would be reasonable to keep EIP-8038 as a standalone data source, with EIP-8037 depending on EIP-8038, and EIP-2780 depending on both EIP-8037 and EIP-8038


### 2026-07-07

**garyrong** 03:17
Question A: <@1126229231572094976> <@429719902363058177> 

> if the recipient is an EIP-7702 delegated account, additionally charge the delegation-target access in regular gas — COLD_ACCOUNT_ACCESS if cold, WARM_ACCESS if warm.
Shall we also include the delegation in the BAL in this case (runtime gas charging before enterring the first call frame)?

EIP-7928:
> The delegation target MUST NOT be included during delegation creation or modification and MUST only be included once it is actually loaded as an execution target (e.g., via CALL/CALLCODE/DELEGATECALL/STATICCALL under authority execution).
I am not sure for the top-most transaction, if it satisfies this condition as the execution target

**garyrong** 03:39
Question B: 
I think we kind of agree to revert the authorization changes if tx fails with runtime gas charging (such as call recipient gas charging, authorization runtime gas charging).

What if the top-most call frame is halted? Shall we also revert authorization changes? Just need the clarification

**garyrong** 04:32
Question C: the ordering of pre-existing pre-warming runtime gas charge

We have a few states to be pre-warmed, such as coinbase, tx.sender, tx.to. Just want to confirm we will pre-warm these accounts (and EIP 2930 accessList) before the runtime gas charging, right? The order matters as we need the warmth for charging the delegation access in runtime.

If so, EIP 2780 `Then the recipient account is loaded and added to accessed_addresses` this sentence is irrelevant and can be deleted?

**draganrakita** 08:05
My takes on this:
Question A:
We have few examples of this, is there is no gas, dont include it, if gas is spend include it.

Question B:
If top most frame halts, dont touch auth list.

Question C:
I think this is correct and we should assume those accounts are warmed.

**garyrong** 11:55
For A, yeah it's a good point to pair the bal inclusion and accessList update (gas charging). So in this case, we **need to include the delegation in the BAL explicitly**.

For B, can you elaborate it? Do you mean the auth list changes **shouldn't be reverted** if topmost frame halts?

For C, I agree we should assume these accounts are pre-warmed. Maybe we need to clarify the 2780 EIP a bit, the tx.to is already warmed when we charge the runtime gas

**gurukamath** 12:13
I had a very similar question to B. See [here](https://github.com/ethereum/EIPs/pull/11844#discussion_r3534845959)
Out of the scenarios I outline there, I think only OOG at 1 and 2 should revert the state changes made by the authorizations processing. 3 should not.

**garyrong** 12:29
I have the same stance as yours, i also think the authorization changes should be kept if top most frame halts, 3 in your example. We need to explicitly mention that in the EIP, and also need the insights from other people

**misilva73** 12:31
Agree as well. Happy to add this clarification in my clean up PR


### 2026-07-08

**garyrong** 06:31
https://github.com/ethereum/EIPs/pull/11891/changes

Please take a look, clarify a few things

**garyrong** 12:01
As <@830368514225340436> pointed out in my EIP-PR, `TX_VALUE_COST = 4,244 < ACCOUNT_WRITE = 8,000.`

Maybe it worths a discussion here. In https://eips.ethereum.org/EIPS/eip-2780, it says 

`TX_VALUE_COST    4,244    Recipient balance write performed by a value transfer`

I will interpret the balance write as a account-write, so `TX_VALUE_COST`  should implicitly cover the account write.

My hunch is 4244 is derived with formula: 21,000 - TX_BASE_COST - TRANSFER_LOG_COST - COLD_ACCOUNT_ACCESS for backward compatibility. I will interpret it as a technical debt. Maybe <@968526635735326741> has some insights?

https://hackmd.io/@bFEBbZiVSAO0IURh9qzEFg/By_QgEoXMe

Also I have this writeup for myself, but maybe worth to share here, some quirks around AccountWrite charging can be interesting

**gaxanh** 12:16
Wasn't this already discussed? https://discord.com/channels/595666850260713488/1523595332448030730

**garyrong** 14:01
Thanks, I was not aware of it!

**gurukamath** 14:26
Yeah. That thread is helpful. Wasn't aware of it either.
So just to be sure, if `authority == tx.to and tx.value != zero` we are going to assume that this is not the first write and so, not charge `ACCOUNT_WRITE`, correct?
Because the current EELS implementation does not see it this way and we'll need to update it

**misilva73** 15:04
This is my understanding, yes


### 2026-07-09

**garyrong** 01:06
to be more precise, in the following cases, we don't charge the account write for authority
 - is `tx.sender`, covered by `TX_BASE_COST`;
 - was written by a preceding valid authorization;
 - is `tx.to` of a value-bearing transaction, covered by `TX_VALUE_COST`;

**misilva73** 13:03
Hi all! I am starting to clean up the repricing EIPs. But before finishing it, I wanted to understand what to do with https://github.com/ethereum/EIPs/pull/11891

Should we merge this before, <@830368514225340436> and <@402853454126776320> ?

**garyrong** 13:07
Yes

**gurukamath** 13:14
Yup. I think this PR has some good clarifications that are helpful to implementers

**misilva73** 13:23
Thank you, merging now

**misilva73** 16:01
<@402853454126776320> , now that we are processing 7702 authorizations in the pre-execution phase, as described in 2780, can I remove all that counter logic described in 8037 (the Gas accounting for EIP-7702 authorizations section)?

**misilva73** 16:24
[Here](https://github.com/ethereum/EIPs/pull/11906) is the PR with the EIP clean-ups. Should be merged shortly


### 2026-07-10

**garyrong** 04:23
> If the transaction goes out-of-gas in this pre-execution phase, the sender pays for all gas consumed
Clarification needed. In the pre-execution, the gas is already split into regular and state. If OOG, shall we preserve the state portion or burn the entire tx.GasLimit? According to the latest 2780 EIP, we need to consume the entire `tx.GasLimit`, just want to double-confirm it

**misilva73** 07:05
Happy to make an edit to the EIP. Not sure what the best approach is. I would tend towards the option that makes implementation more consistent and with less edge cases. At first glance, it should be to use the same rules as 8037 in the pre-execution phase.
What do you think <@830368514225340436> ? What about client devs?

**gurukamath** 07:12
I don't think the interpretation of "we consume the entire `tx.GasLimit`" is strictly true. The way I reconciled these two (and please let me know if I got something wrong here - it is a bit complex) is: on OOG, the regular part is zeroed out (consumed fully), the state reservoir is is restored.

For example, A type-4 transaction with many auths and a non-zero reservoir enters the top frame with `R` regular gas and a state gas reservoir of `S` (and a non-zero `S` implies `R` is the full regular budget, `TX_MAX_GAS_LIMIT − intrinsic`). Suppose the preparation demands more than `R + S` and OOGs. The halt rolls back the entire preparation — the delegations and account leaves the state charges paid for never materialize — so every state charge is refilled, in LIFO order: first back into `gas_left` (undoing any spill), then into the reservoir, which returns to exactly `S`. The halt then consumes all remaining regular gas. At settlement the sender is charged `tx.GasLimit − gas_left − state_gas_left = tx.GasLimit − S`, which is exactly `TX_MAX_GAS_LIMIT`. So "an OOG consumes the full tx.GasLimit" is only true when the reservoir is zero; with a non-zero reservoir, the burn is capped at the regular dimension and the reservoir comes back untouched.

**gurukamath** 07:14
I will include this as a test case in the next release, it is important to get these edge cases right

**garyrong** 07:22
So, just to summarize, 

- if OOG occurs in pre-execution, **before entering the first frame**, revert state changes, refill the state costs with LIFO, burn any leftover regular with reservoir preserved;

- if OOG occurs **after entering the first frame**, keep the state changes made in pre-execution (auths), refill the state cost with LIFO (such as pre-charged account-creation cost), burn any leftover regular with reservoir preserved;

The reservoir portion will be preserved once it's initialized conceptually, in the pre-execution step. EIP-2780 needs to be edited

Is it correct? <@830368514225340436>

**gurukamath** 07:37
**if OOG occurs in pre-execution** (authorization processing or the recipient's dispatch charges): everything rolls back — including already-applied delegations — so every state charge is refilled, LIFO. Regular gas burns, and the sender gets the full reservoir back. Your first bullet is right.

**if OOG occurs after entering the first frame** (while executing code): the applied delegations persist, per EIP-7702, so the state gas that paid for them — the authorities' account-creation and delegation-indicator bytes — ***stays consumed***.
The LIFO refill covers only charges whose state dies with the frame: storage writes inside the call, and the recipient's account-creation charge (the recipient leaf materializes with the value transfer and rolls back with it). So "refill the state cost, such as pre-charged account-creation cost" is not true for the authorities.

**gurukamath** 07:38
<@968526635735326741> Please let me know if something is off in my understanding

**misilva73** 08:21
I think this is the correct approach, <@830368514225340436> . It is good that the specs are already like this. I can push a fix tot he EIP to clarify the text

**misilva73** 13:12
<@830368514225340436> , when charging `NEW_ACCOUNT` cost, 7702 authorities are charged when `not account_exists`, while all other charges (e.g., call with value, CREATE, SELFDESTRUCT, etc.) are doing when `not is_account_alive`. Should we make 7702 authorities consistent with all other charges?

**garyrong** 13:44
`not is_account_alive` == `eip_161_empty` right? I think it's better to keep consistency

**garyrong** 13:45
`The spec keeps the AUTH_BASE state charge even when a delegation is set then cleared in the same tx ("charged at most once per authority and never credited back"). Our code refunded it via
  RefundState(authBase) on clear — undercounting by 35190`

From <@360491619402776577> . The spec is wrong? For clearing a previous set delegation (zero net change), the previous state cost should be refilled, isn't it?

**gurukamath** 15:11
I think we got rid of this refund case on purpose, iirc

**garyrong** 15:17
I hope we can restore the original behavior, refilling the state cost back if the net state change of delegation becomes zero. Or please correct me if there is something wrong, I think it's more correct semantically 😅

**gurukamath** 15:24
My understanding is that we dropped the refunding idea in the previous update to the EIP-2780 document, since the clearing-then-set again case isn't the best argument of a genuine use case and we want to go with something less complex.

**gurukamath** 15:24
https://discord.com/channels/595666850260713488/1504670887851327648/1522579398153211934

**garyrong** 15:35
So, afaik, except for wiping the pre-existing state data, we always use the same principle across the entire state transition that state cost is only paid for the net state change. With this clause, the delegation indicator becomes the only exception that users may overpay.

For the "additional" complexity, it's just one more rule: `auth.address == null && curDelegated == true && prevTxDelegated == false => refund the state cost`. And also, the refund and the auth charges in pre-execution  can never apply to the same authorization. The ordering of the refund and the charge is therefore irrelevant.

Maybe I am a bit perfectionistic, chasing the protocol consistency across the entire state transition function.

**gurukamath** 15:56
This one is from this update https://github.com/ethereum/EIPs/pull/11828
I have no strong opinions on that since this is a distinction that is only reachable via hand-crafted test cases and not on Mainnet/Testnet

**gurukamath** 17:40
Chasing protocol consistency on principle is worth it imo, so I went back and formulated both sides from scratch:
**1. Arguments for no refund**
- **1a. Simplicity** — refund was already considered and dropped (my comment above).
- **1b. No genuine use case** — set→clear requires deliberately constructed consecutive-nonce authorizations, and the intermediate delegation is never even observable (cleared before execution starts). No one hits this by accident.
- **1c. Always conservative** — only ever overcharges, never undercharges, for both fees and state-growth budgeting.

**2. Arguments for a refund**
- **2a. Consistency of the design principle** — state cost tracks net new state bytes everywhere else in the STF; not refunding carves out the delegation indicator as the single exception.
- **2b. The mechanism already exists** — SSTORE's set-then-clear case credits the state gas back the same way, and the delegation case is strictly simpler (top frame, pre-execution). Formulated SSTORE-style on (pre-tx, current, new) values, it also removes the need for "once-per-authority" tracking, so it's not obviously more complex than the status quo.


I was initially leaning on 1a, but it may not be as strong as I first thought — happy to go with consensus here.


### 2026-07-11

**gaxanh** 01:18
In fact, even SELFDESTRUCT is an exception, although it is still more useful than re-delegation in many cases, for example, creating temporary execution containers without maintaining the account long-term
In my opinion, if SELFDESTRUCT had removed the functions that burdened Verkle, it would be a more worthwhile refund target than re-delegation

**garyrong** 01:45
<@1361003005691822160> You are right!

> creating temporary execution containers without maintaining the account long-term
It's possible to pay for the account-creation while at the end, the account is gone with zero state growth. Specifically:
- Selfdestruct contract A, B as the beneficiary with non-zero balance
- Deploy contract on B with create2
- Selfdestruct B
We charge the account-creation fee at step (1), but no refill at step (3). Thanks for catching it up

**garyrong** 01:48
<@830368514225340436> OK, as Ga Xanh pointed out, re-delegation is not the only exception and my point is meaningless. I am fine for simplicity preference


### 2026-07-13

**garyrong** 13:43
What's the status of this proposal?

**garyrong** 13:50
Given that all the empty-but-existent accounts have been fully cleared in mainnet, the divergence between these two assertions can only be this exception: *transient empty account created in execution* (such as the recipient of zero-value-transfer, beneficiary of self-destruct with zero-balance).

In pre-execution, there is no way (at least currently) to create such transient accounts. I think it would be better to use `Empty` as the account-creation charging across the entire STF.

**chfast** 14:42
Who summoned me?

**garyrong** 15:31
sry it's me 😅 btw, i just realized that the scenario you put in the 8037 is no longer practical

> the one exception is a destination that collides on storage alone while having zero nonce, zero balance, and empty code — it is non-existent, so it was charged, and the charge is refilled by the failure rule below.
how it's possible to have such accounts? For 7610, these accounts have non-zero balance, zero nonce, zero code and non-zero storage. They are non-empty and won't be considered for account-creation charging.


### 2026-07-22

**misilva73** 15:50
Clean-up on eip-2780 : https://github.com/ethereum/EIPs/pull/11997

Note: the specs need to be updated as the cost of create transaction with value changes. Can we include this on devnet-8, <@830368514225340436> ?

**gurukamath** 17:55
Sure. I'll take a look


### 2026-08-03


### 2026-10-08

**gaxanh** 16:05
I’d like to clarify this point, even if I’m bringing it up rather late. The Rationale seems to imply that the transaction should be statically analyzed during the intrinsic phase, and therefore the cost is charged unconditionally at that point.

If that is the case, there is little reason to read tx.to or the EIP-7702 delegation designations at this stage. The only exception would be reading tx.sender to perform the validity check before payment.

This suggests that we could defer both the reads and the associated cold-access charges to the pre-execution phase. At that point, state reads are allowed, so we can determine whether the account is warm or cold, which seems more consistent with the rules defined by EIP-2929 and EIP-7702.


## Thread: EIP-2780 TX_BASE and EIP-8038 values


### 2026-07-06

**draganrakita** 07:45
It is not the same, values inside EIP-8038 is about state access that are first encountered in execution for transaction all clients do a lot of pre block loading and preparing so its work is compensated

**draganrakita** 07:45
12k value iirc is taken from benchmarking (that makes sense to me) cc <@968526635735326741> for confirmation.

**misilva73** 07:59
Yes, I replied in the PR. <@508125616940515329> , read the rationale section for more info on how the values are set

**draganrakita** 08:53
<@1361003005691822160> i think this should explain things around TX_BASE pricing

**gaxanh** 09:01
I agree that those values ​​are derived from measurements, but I think we should also have a reasonable justification based on the pricing model we have to justify the observed values, and I have provided a relatively suitable explanation (in essence, `TX_VALUE_COST` is **half of** `ACCOUNT_WRITE`) with the given pricing model.

**draganrakita** 09:11
But those are not the same, and will never be same, a lot of pre block work is done in clients that compansates the cpu

**draganrakita** 09:13
> have a reasonable justification based on the pricing model we have to justify the observed values
We dont need it, benchmarks shown the data for tx transfer, in same way how `ACCOUNT_WRITE` is defined for frame.

**gaxanh** 09:27
So, is it correct to say that the similarity in the values I observed is merely coincidental?

I also wanted to clarify the semantics of `ACCOUNT_WRITE`. Is it intended to represent the cost of updating both the caller and the callee as a single unit? If so, does that imply that the cost of account state transitions is identical across all execution paths?

For example, suppose account A (cold write) transfers Ether to account B (cold write), updating both A and B. Later in the same transaction, A (warm write) transfers Ether to account C (cold write). Would both operations still incur the same `ACCOUNT_WRITE` cost, regardless of the warm/cold status of the individual account writes?

**draganrakita** 09:30
> So, is it correct to say that the similarity in the values I observed is merely coincidental?
Would say yes, for example all tx sig recoveries are done in parallel, so cost is a lot lower, and it is hard to measure. TX_BASE is good guess done in benchmark.

**draganrakita** 09:35
> I also wanted to clarify the semantics of ACCOUNT_WRITE. Is it intended to represent the cost of updating both the caller and the callee as a single unit? If so, does that imply that the cost of account state transitions is identical across all execution paths?
This is not taken into account when doing calculations, we dont check if target has already changed or not. This is something that got proposed in saparate EIP but was not included in Glamsterdam.

**gaxanh** 09:40
I see now, ERC20 is being favored over ETH 🤣

**draganrakita** 10:09
> I see now, ERC20 is being favored over ETH 🤣
This could be true in terms of gas. Charles proposed to do EIP-2200 but for accounts, it makes a lot of sense imo, but it is complex and in the end just a gas optimization.

**gaxanh** 10:16
I don't think that's correct. Optimizing gas usage is effectively a legitimate way to increase block throughput, so the benefits are far from negligible.

**draganrakita** 10:34
btw <@1361003005691822160> what team are you on?

**gaxanh** 10:40
I'm just an individual developer who wants to contribute to building EIPs 🙏

**misilva73** 10:56
> I also wanted to clarify the semantics of ACCOUNT_WRITE. Is it intended to represent the cost of updating both the caller and the callee as a single unit?
I replied to this already, <@1361003005691822160>. `ACCOUNT_WRITE` is a single account write. The callee cost is part of `TX_BASE_COST`

**gaxanh** 11:08
I'm not sure I understand. You describe `ACCOUNT_WRITE` as "a single account write", but operations that modify account state, such as `CALL` and `CREATE`, always result in two accounts being updated simultaneously. Am I misunderstanding something here?

**misilva73** 11:14
`ACCOUNT_WRITE` only covers the cost for the callee. If you see how we benchmarked `TX_BASE_COST` and how we justify what parts of the costs are considered there, you see that it includes the access and write for the caller.

**gaxanh** 11:32
I've agreed from the beginning that `TX_BASE_COST` only accounts for the caller's cost. I was simply trying to understand how that value was derived, and I think I understand it now.

That said, I'm still not entirely convinced by the explanation of `ACCOUNT_WRITE`. If this cost is intended to account only for the callee, is the cost of updating the caller—which occurs at the same time—implicitly folded into it? I don't find that interpretation particularly intuitive.

**misilva73** 11:35
The reason to have it separate is because there are eth transfers that don't require an update to the callee, e.g., a self-transfer or a transfer without value. So, we benchmark these cases seperately.

**gaxanh** 11:49
That said, I don't think the fee structure should be skewed to accommodate a few exceptional cases. Those cases can still be handled without introducing an asymmetric fee model, can't they?

**misilva73** 11:54
that is the whole point of 2780 - instead of having all eth transfers cost the same 21k (which is too cheap in some cases and too expensive in others), we breakdown the cost of eth transfers based on their actual perf


## Thread: For confirmation, spec (and tests) are


### 2026-06-24

**draganrakita** 09:41
Probably not as i read: https://discord.com/channels/595666850260713488/1504670813339652169/1518625187149385738
i thought we already did it 🙂

**garyrong** 09:45
I think we should do LIFO refund for 7702

**draganrakita** 09:46
I am still confused by LIFO naming 🙂

**garyrong** 09:46
Yeah, we should probably improve that

**garyrong** 09:47
the intention is to repay the borrowed part from regular first per frame

**draganrakita** 09:47
If you return to the source or just do `initial_gas-eip7702_refund` and then do reserovir split it should be equal

**draganrakita** 09:49
This is what Luis is proposing, but in general it is same as source based refund. Only "cavity" (or maybe edge case) is on halt/return you dont touch this gas.


## Thread: Will 8037 update follow_


### 2026-07-06

**draganrakita** 10:43
How do they contradict?

**draganrakita** 10:43
Will 8037 update follow?

**draganrakita** 10:44
Idea is to have same bahaviour as in EIP-8037

**draganrakita** 10:45
But we do need to talk about your proposal on create,  https://github.com/ethereum/EIPs/pull/11858

**draganrakita** 10:46
I see Maria left comment [here](https://github.com/ethereum/EIPs/pull/11858#pullrequestreview-4633976676)

**chfast** 10:48
Basically, 8037 defined `intrinsic_state_gas` which after your changes to 2780 should not exist any more... At least this is my understanding.

**draganrakita** 10:51
I see, i think this part could maybe be removed from EIP-8037 as it is redefined in EIP-2780.

**misilva73** 10:54
I think we should update 8037 once we merge 2780

**misilva73** 10:54
I can propose the edit, <@425274498732916736>

**chfast** 10:57
btw <@968526635735326741>, I can resync my PR to 8037 after the 2780 one lands.

**misilva73** 11:02
I would rather we close you PR today so that all the design decision are done

**misilva73** 11:02
The fixes to 8037 can come after

