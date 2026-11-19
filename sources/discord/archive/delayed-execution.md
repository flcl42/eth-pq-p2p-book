# #delayed-execution

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-04-22

**nero_eth** 09:46
You can find the EIP for delayed execution here:  
https://eips.ethereum.org/EIPS/eip-7886  
Some annotated specs:
https://nerolation.github.io/delayed-execution-docs/
And an initial research post discussing the idea here:  
https://ethresear.ch/t/delayed-execution-and-skipped-transactions/21677
---
### One open question:  
**How do we prevent free data availability (DA) usage?**

Currently, the EIP proposes that the **coinbase address** pays upfront for the inclusion costs of each transaction—this includes calldata, blobs, and EIP-2930 access lists (AL). If a transaction can’t be executed at execution time—e.g., due to insufficient balance, incorrect nonce, or block space limits—it is skipped.
However, skipped transactions still consume gas, and this gas is paid by the coinbase. For transactions that *do* get executed, the inclusion costs are refunded to the coinbase, so ultimately the sender pays. 

This approach raises some concerns:
- It requires the EL to verify signatures.
- The coinbase must be pre-funded (not a problem for most blocks built via MEV-Boost, where the builder *is* the coinbase).
- It might require a coinbase setup similar to CL validators, with signing and withdrawal keys (e.g., via [ERC-1271](https://eips.ethereum.org/EIPS/eip-1271)).

### Alternative ideas to manage "free DA":
- Use the **proposer's stake** as collateral.
- Allow **consecutive proposers to reorg** the block out..

I outlined more of the design space here:  
https://hackmd.io/@Nerolation/BkdlrYGyll

**terencechain** 21:27
Nice post! one note, the implementation complexity for (2) proposer upfront looks like this:  
today, consensus and execution can run in parallel and once both succeed, we update the canonical chain view  
with proposer upfront, this changes, because after execution runs, we need to process consensus since proposer balances might change, breaking the assumption that consensus doesn't depend on execution


### 2025-04-23

**nero_eth** 09:31
I think we wouldn't need the proposer to pay upfront since we know the proposer has stake. Essentially, we would just process the EL payload, look at the `proposer_penalty`  value (or it's hash and have the actual value in the BeaconBlock) and deduct that from the stake. So, there is no back an forth. Similar to execution requests.

**terencechain** 13:12
but you don't know what the value is until new payload finishes

**nero_eth** 13:31
right yeah, this is a good point. You'd again rely on some form of optimistic attesting where the next proposer would reorg the block out if the value is validated and perceived as wrong.

Right now, I think some form of pre-charging the full tx.gas * gas_price pre-transaction and then having blocks reorged out if they turn invalid during execution. This would allow us to not have anyone (excpet the transaction senders) being charged. not relying on the proposer or the coinbase.
The downside here is that you'd not be able to fund an account and send a transaction from that same account in the same block (which is/was a common pattern in "wallet resuce" missions).

**terencechain** 21:08
Optimistic attesting isn’t a concern here since validators can’t attest to an optimistic block in the first place. The bigger change is that the consensus state transition function now depends on the result of the new payload, whereas today they operate independently


### 2025-04-24

**nero_eth** 05:38
You'd still have to execute to determine the head. Where's the difference to today?

**terencechain** 13:44
The difference is that today we can process consensus and execution in parallel and determine the head once both are complete. With this change, consensus processing becomes dependent on execution processing (specifically the new payload result), unless `proposer_penalty` is included in the execution payload header


### 2025-04-25

**nero_eth** 06:49
Yeah I was thinking of treating it the same as a 7685 request. So, having the penalty in the CL and pass it to the EL for validation. We can also put the field in the EL header and have the CL apply it after payload execution.

**fradamt** 08:30
If we were to have proposers pay with stake, I think it would have to be a request that's included in the next beacon block. You can't know what the right payment should be until after executing

**terencechain** 12:47
Yes, this is the only design I think it will work


### 2025-04-26

**potuz** 10:20
Even this is non trivial cause only the EL can verify those requests, while the CL can fulfill them. So the next block needs to include some requests that need to be validated immediately by the EL upon block processing, meaning that the requests themselves need to be committed in the EL state


### 2025-04-28

**nero_eth** 13:20
Here's a summary of the design space, outlining several different ways we could eliminate the coinbase/proposer pre-charging mechanism:
https://hackmd.io/@Nerolation/BkdlrYGyll
Some approaches are more EL heavy, while others primarily involve the CL.
Curious to hear your thoughts, <@363800010518822915> and <@755590043632140352>


### 2025-05-06

**nero_eth** 05:18
Put the doc here:
https://ethresear.ch/t/delayed-execution-and-free-da/22265

**terencechain** 15:56
Hi, I'm still trying to understand how the optimistic gas used field works with FOCIL under delayed execution. Is the following correct?

* Before attesting, attesters already have a fixed view of the inclusion list
* When attesting, they check whether each IL tx is included in the payload, or could have been included
* There are two main reasons an IL tx might be excluded: the block is full, or the tx is invalid
* The "block is full" case is handled by the optimistic gas used field, so attesters can perform this check up front
* The "tx is invalid" case is partially handled via nonce and balance checks, but how does this work if, for example, tx A funds an account and tx B drains it — wouldn’t we need to execute the txs to know for sure?

**fradamt** 16:03
Tx validity within a block is changed to be checked *upfront*, at the beginning of the block, and fees are also charged at that point, rather than at the time of the tx’s execution. In other words, for a tx to be valid it must be the case that the sender was sufficiently funded before any execution has taken place. Being funded by another tx doesn’t work, if a tx is not funded upfront the block is invalid. Being drained by another tx doesn’t matter, because the fees have already been charged

**potuz** 16:15
Is there a refund mechanism then?

**fradamt** 16:30
There’s different ways to do it, doing it without a refund means that we can fully statically validate the payload without escrowing any funds from coinbase/the proposer, and without allowing any free DA, because we can exactly tell how much gas is going to be used: gas consumption does not depend on execution, it’s just what is declared. On the other hand it changes UX a lot. Doing it without refunds does not change anything for users (except not allowing EOA txs that are funded within the same block), but it makes the gas consumption dependent on execution. Then we can do one of these options, in all of which we can do FOCIL enforcement conditional on gas_used being correct: 
- treat gas_used optimistically, i.e. block invalid if it’s wrong. It’s better than optimistic attesting without the change in tx validity rules (with the charging upfront etc…) because it works well with FOCIL. No static validation, but also no free DA
- charge the coinbase/proposer for gas_used: full static validation, no free DA, but more complicated and a pain for local block building
- only revert the block’s execution when gas_used is incorrect. Static validation but “free DA”, or rather, you don’t pay the exact gas cost for it, you just pay the opportunity cost of a no-op payload.

**fradamt** 16:37
I like the last option, it seems to be the simplest (EL-only, no coinbase payment, no user impact), and think it’s ok to have the cost of stuffing the block with unpaid DA be a wasted payload.

**fradamt** 16:38
And we could always eventually add a coinbase/proposer payment if we wanted to make sure we always fully charge for DA

**terencechain** 16:38
Wouldn't this be a borad UX change? If a wallet over estimate for gas and senders dont have enough balance to cover, the tx will just fail right

**fradamt** 16:40
It’s the same thing today. For your tx to be valid, you must be able to cover the max tx fee (tx.gas * basefee) + tx.value

**fradamt** 16:43
In fact, in the execution-specs I didn’t change the refund mechanism at all. It’s the same exact refund mechanism that already exists, and even the same pre-payment, the only difference is when your pre-payment is made. Today, it’s made right before a tx’s execution, in that design it would be at the beginning of the block for all txs

**potuz** 16:51
I am missing something, gas consumption is determined at runtime, I don't see how this can be computed statically unless you compute a bound, which would be a major degradation of UX

**potuz** 16:52
or you require the builder to inform the exact gas used by the tx?

**potuz** 16:52
and then this is validated later

**fradamt** 16:53
Without refunds just means that everyone pays tx.gas. We don't think this is a good approach because it's a huge UX change (though it also has a lot of benefits for the protocol)

**fradamt** 16:53
With refunds the UX is entirely the same, and the `gas_used` claimed by the builder can then be dealt with in the different  ways I mentioned

**potuz** 16:54
yes, I agree that' s why I was asking if there's a refund


### 2025-05-07

**sanleo** 03:33
Not sure if this is of concern to you, but this approach would break sponsored bundles: https://docs.titanbuilder.xyz/api/eth_sendbundle#sponsored-bundles

**fradamt** 06:05
It is a concern, but we’re not sure how big of a concern. In principle it could be fixed by other means, for example more generally allowing sponsored txs (letting the builder cover the costs whenever the sender cannot), but this would also involve introducing some form of coinbase signature, so it would be nice to understand if it’s actually worth fixing (assuming we were to go down this route)

**fradamt** 06:05
In your case, is this mainly used by searchers? (since the bundle has to increase the builder’s balance enough to pay for fees)

**fradamt** 06:10
In which case, can they not do it with a smart contract?

**sanleo** 06:33
In my case, I'm not a searcher so I haven't actually used this at all.
I think primarily yes, it is for searchers, *but* I think it does also provide a potentially very helpful service in that it can be used by end users to move tokens out of wallets with 0 funds, without having to link another wallet, and other such examples.
I don't think its seen much adoption from the end user space, I'm certainly not aware of any wallets using this feature specifically, and I'm unsure on the front of searchers, I don't have any data on that.
For me, I suspect that its probably not worth fixing.

I think it would be nice to get some data on how often this feature is used though to confirm my suspicions.
Maybe I'll see if I can get in contact with Titan and see if they can provide me the data or give some insight on the best way to obtain it, if you think that would be helpful?

**fradamt** 06:34
Yeah that would be great if you feel like doing that 😄 Thanks for engaging!

**daniellehrner** 09:18
Aside from the technical aspects, I think we should also consider the UX impact of this. If I understand correctly by not executing the tx in the same block users have to wait longer until they know if their tx was successful or not.

So when a user's wallet sends the tx, the wallet or website the user is interacting with, needs to wait 2 blocks instead of 1 until it can know the outcome of the tx. That seems like a big tradeoff and we should think if it is acceptable or not.

**fradamt** 09:29
The difference is actually only that to know the outcome of the tx you need to execute the whole block, instead of the block up to that tx. For example for the last tx in the block there wouldn't be any difference

**fradamt** 09:29
You don't need to wait for the next block to execute the previous one

**fradamt** 09:37
You do need to wait for the next block in order to have a post-state root that you can prove things against, but that's necessary for delayed execution, not a particular feature of one of these designs.

**fradamt** 09:41
The one thing you could improve on is letting users have inclusion (but not execution) guarantees without executing or waiting for the next block, which could be useful for example for transfers. In this particular design you don't get that because the whole block could revert, so even if your tx is included it doesn't mean that it will actually execute. There's other designs where that's not the case but with other tradeoffs other for UX (paying for the whole tx.gas always, which imo is much worse) or for staking UX and protocol complexity (needing to fund an EOA to build locally). Not sure how much this inclusion-guarantee-without-executing is worth

**daniellehrner** 09:41
Okay, so from the EL point of view:

1) I get the block
2) I do the static analysis of the header
3) I send valid / not valid to the CL depending on the result of the static analysis
4) In the background I start to execute the block body
5) As soon as that is finished is it safe to send the tx receipt of the txs in this block when somebody requests it via RPC? Or can those get invalid with the next block? I think it's the former

**fradamt** 09:41
anyway, generally agree that UX is an important consideration here

**fradamt** 09:45
2) do the static analysis *of the block*, not just the header (includes looking at txs and doing some basic nonce and balance checks)

Otherwise, yes 🙂

**fradamt** 09:47
The static part is really just to know that the block is valid for the purpose of the CL voting, but it doesn't tell you whether the txs will actually execute or be fully reverted due to running out of gas (which is the only thing that can cause it to revert, at least in the particular design I am referring to, which is "2 + 4" in the post). But as you said, as soon as you execute you're sure that all the post-execution outputs (state root, receipts, logs etc...) are valid and cannot be changed by the next block

**fradamt** 09:48
the next block is forced to include those in its header (the header has `pre_state_root`, `parent_receipt_root` etc...)

**daniellehrner** 09:58
Okay, this mean that the tradeoff is that block execution gets more complex in the ELs, but that is a good tradeoff, we can definitely manage that.

**fradamt** 10:01
Yeah. If you have any insights on complexity that might not be obvious just looking at the execution-specs (https://github.com/ethereum/execution-specs/compare/forks/prague...fradamt:execution-specs:delayed-execution-noop-for-gas-used), early feedback would be great 🙂

**fradamt** 10:02
particularly around user facing things like anything that outputs that are relevant to RPCs

**fradamt** 10:03
in what I linked, `validate_block` would be what you do to be able to respond to the CL, and then `apply_body` is still the actual execution


### 2025-05-12

**nero_eth** 05:43
updated eip:

**nero_eth** 05:43
https://github.com/ethereum/EIPs/blob/master/EIPS/eip-7886.md


### 2025-05-14

**jochembrouwer** 20:41
Hi there, I listened to the recording of the presentation today at the Protocol Research Call (could not attend live, sorry). 

I see in the spec that nonce has been tracked of, an that also delegations (so EIP 7702) is part of the spec. It states:

> By tracking sender balances and nonces during validation, the protocol can enforce transaction validity without execution, enabling earlier block attestation.

It is indeed possible to pre-verify the nonce/balance by immediately pre-charging costs. It also would allow for delegegations to be processed (if delegation is valid, bump nonce). 

However, this does NOT take into account if the EOA is delegated to a smart contract which invokes CREATE/CREATE2. This will bump nonce during execution and will thus invalidate all pre-validated nonces. Has this been noted somewhere? This invariant has been broken since 7702 (so a week ago 😅 ) and is problematic for the pre-validation of balances and nonces 😅  

Great presentation <@520034910149410861> 🙂

**jochembrouwer** 20:45
Another point: currently during execution (so without delayed execution) it is checked that
`cumulativeGasUsed + tx.gasLimit <= block.gasLimit`. Where `cumulativeGasUsed` is total execution gas used so far by previous txs.

So this somewhats limits the amount of "batch txs" you can send from the same account, as you will have to reserve the gas and balance which expects all gas to be used. If you get "gas refunded" executing it, then this is not taken off the reserved amount. But I guess this is an incentive to optimize preliminary the gasLimit we expect to use to allow us to batch txs in the block.

**fradamt** 22:55
About nonces, the idea was that you just check them at the beginning of the block, at the same time as you're checking/pre-charging the balances, e.g. if sender_account.nonce = n and that account has k txs in the block, you check that the nonces are exactly [n, n+1, ..., n+k-1]. You only actually bump the nonce during execution, but at that point you don't require the nonce to match anymore. 

In the previous example, at the beginning you check tx0.nonce = n, tx1.nonce = n+1,  ..., txk-1.nonce = n+k-1, but during execution the nonce could be bumped to something higher than that due to a CREATE, e.g. we might have that before the execution of tx1 the nonce is n+2 rather than n+1. We just wouldn't care, and wouldn't invalidate the tx at that point. This still prevents any tx replaying afaict, and I am not aware of some other security concern related to this, but if you know of any lmk 🙂

**fradamt** 22:56
Yes, that's another (small?) UX downside of this approach

**fradamt** 23:03
However, after the presentation we figured that there might be a simpler way to do it, if built on top of block level access lists with post-tx values. With those, you can get the post-state without doing any execution, so you could:
- keep the block execution exactly the same as today, rather than pre-charging senders and checking nonces in advance etc...
- to check append-validity for FOCIL, do the normal FOCIL check of literally validating the tx against the post-state, as well as `tx.gas < gas_available`

The caveat is of course that the BAL could be wrong, since, just like the `gas_used` field, it can only be validated by executing. And since we're not pre-charging senders, a tx could also not be funded at execution time. We can deal with all of it in the same way as `gas_used` in the last approach in the presentation, by reverting the whole payload if that turns out to be the case (or charging the coinbase, whichever mechanism we prefer).

**fradamt** 23:09
Another way to describe it is that this is exactly approach (3) from the presentation, i.e., leave all execution rules as is and revert the payload if anything turns out to be invalid. In the presentation I mentioned that this was problematic for FOCIL because we can't do the append-validity check, but luckily having BALs gives us an optimistic `post_state`, which, together with the optimistic `gas_used`, is exactly what we need.

**fradamt** 23:10
And because the append-validity check here is the original one of actually running the tx's validation,  rather than only depending on balance and nonce, it also takes care of <@727296082484265073>'s concern about AA compatibility

**jochembrouwer** 23:13
I just realized via 7702 it is also possible to change the balance of the EOA (so for instance a tx "later" in the tx list (account A) could get called by a previous tx which sends value from A to somewhere else (possibly entire balance)). So you can technically only validate the first tx in case it is an delegated EOA, because execution could completely invalidate the assumptions of balance and nonce afterwards. This is different than I think the check which is done now, to ensure that the tx is completely valid even if it pays the full gas fee + value sen (excerpt from EIP):

```python
        # Verify sender has sufficient balance
        if sender_balances[sender_address] < max_gas_fee + Uint(tx.value):
            raise InvalidBlock

        # Verify correct nonce
        if sender_nonces[sender_address] != tx.nonce:
            raise InvalidBlock

        # Track balance and nonce changes
        sender_balances[sender_address] -= max_gas_fee + Uint(tx.value)
        sender_nonces[sender_address] += 1
```

So this does not hold with 7702 anymore. If the tx is invalidated after execution how does this work payment wise? Because the account could thus have 0 balance. Previously (before 7702) we can ensure that the account can always pay this fee (so it always pays also pays for the calldata for instance, the "free data" problem)

**jochembrouwer** 23:14
But from a block production point you obviously don't want this since you can't collect the fees 🤔 

I'm just thinking about this from a DoS perspective. It is economically not a good idea to do this. But you could thus create this block (as block producer) and pay minimal fees, but bloat the block space with this "free calldata"

**jochembrouwer** 23:18
Ah ok right. Yes I will give this some thought on how to combine this with the BAL 🙂

I think the problem here is to "charge" for people intentionally trying to grief the system. In general this delayed execution seems like they way to go. (The only preliminary concern I have here if this is combined with BALs this will be another extremely huge change consensus wise. But that's something to worry about later (the process to get this shipped)) 🙂

**fradamt** 23:21
That's why senders are pre-charged in that approach (this one https://github.com/ethereum/execution-specs/compare/forks/prague...fradamt:execution-specs:delayed-execution-noop-for-gas-used). Even if your account is delegated and gets drained afterward, you have already been charged before any execution takes place.

**jochembrouwer** 23:22
🤦‍♂️ Lol I just realized I contradicted myself. Yes you are right, it gets pre-charged so the data fee is already paid for. Thanks 🙂

**fradamt** 23:23
No worries, delayed execution is messy 😄

**fradamt** 23:24
As evidenced by the 8 approaches in the the table in the ethresearch post, and by the fact that the presentation from this afternoon is already outdated with a new approach <:crazycry:932693133546889216>

**fradamt** 23:24
This one feels like it might be the best one so far though

**jochembrouwer** 23:26
Wait, no, it is not exactly paid for. Because the scenario of this account where tx1 drains all balance (EOA account delgated to some code which sends entire balance) and tx2..txN posts all data, then how is it charged? We know that the balance of the EOA was sufficient pre-executing. But how would it "pay" in this attack scenario? Because if the tx2..txN get invalidated then tx1 is only paid for (and for block producing perspective it would only pay for the burnt fees)? tx2..txN do not get run 🤔 And don't "pay" for the data included? 🤔 (The payment here would actually only consist of the burnt fees, not the collected fees because block producer can just reap their own priority fees to themselves?)

**jochembrouwer** 23:26
I might again miss something obvious here or misunderstood something 🤔

**fradamt** 23:27
You don't just check that it was sufficient pre-execution, you actually charge the balance upfront

**fradamt** 23:28
You do exactly this, same as today:
`sender_balances[sender_address] -= max_gas_fee + Uint(tx.value)`

But you do it all at once at the beginning of the block's execution, rather than before each tx

**jochembrouwer** 23:29
`deduct_max_tx_fee_from_sender_balance` -> ah right. I skipped over this part of the spec on `process_transactions` 🙂

**jochembrouwer** 23:29
This fee is burned in case of invalidation?

**fradamt** 23:30
The *only* way for something to be invalidated is that the block runs out of gas, otherwise an individual tx cannot be invalidated. When the block runs out of gas, it's the block proposer's fault, not the tx sender's fault, so you can't burn their fee

**fradamt** 23:34
That's the issue with `gas_used` being incorrect essentially: the block proposer is lying about the gas usage and it can turn out that the block is actually invalid though all senders were sufficiently funded and nonces matched etc... We have different choices on how to handle this:
- we can charge the block proposer for this
- we can revert the payload (treat it as an empty payload, though it still contains the txs)
- we can invalidate the whole block

We thought the second option is best, because it doesn't have the complexity of introducing a way for the coinbase/block proposer to sign something agreeing to be charged for this, nor it requires block builders (in particular local block builders) to be funded on the EL, or some mechanism to charge them from their stake. It does not "solve" free DA, but it forces the block proposer to pay for it by missing the payload. Essentially you can choose between doing *any* execution (and collecting fees etc...) or getting some unpaiad DA

**fradamt** 23:37
I still think reverting the payload as a response to invalidity strikes the right balance between dealing with the problem and not introducing complexity that's overkill for what the problem actually is, and is what I would still want to do in this other approach

**jochembrouwer** 23:39
Yes just FYI I will in almost all cases think of the worst case scenario's and DoS vectors, so I will bring up scenarios which are weird or stupid, but things which should be addressed 🙂 So I will be "annoying" from a spec point / EIP point 😛

Will give this some more thoughts, also see I have to read the EIP more thoroughly and dive into the discussions 🙂 Super interesting topic 😄

**fradamt** 23:43
That's the right mindset 🙂 In fact that's why the first spec and proposal was taking the first approach, of charging coinbase for the inclusion costs of all txs upfront, so that you could always make sure that *all* costs were covered. The EIP was very recently changed to this other approach because we decided that the complexity just wasn't worth it

**fradamt** 23:45
However before you go through the specs keep in mind that it might well all be changed to this new approach dependent on BALs if it indeed turns out to be both simpler (at least assuming  BALs are going to be implemented anyway, which of course isn't a given) and compatible with AA 😄

**fradamt** 23:46
The payload no-op bit would be the same as in the current specs essentially. The sender pre-charging stuff would disappear, and in fact everything else would be as in the current specs + BALs


### 2025-05-15

**jochembrouwer** 00:22
I'm currently not seeing in the spec how the transactions for the current block are being tracked (so the txs which gets executed "in the block" in order to be verified in the next one). I see `parent_transactions_root`, but not the txs which current block commits to 🤔 

I.e. how to get `block.transactions`?

Should it not be that current block has a `transactions_root` which commits to block current transactions? The other introduced fields:

```
    parent_receipt_root: Root         # Receipt root from parent block
    parent_bloom: Bloom               # Logs bloom from parent block
    parent_requests_hash: Hash32      # Hash of requests from the parent block
    parent_execution_reverted: bool   # Indicates if parent block's execution was reverted
```

Seem correct, these would be the output of the `block.parent.header.transactions_root`.

So I think we need both a `parent_transactions_root` but also a `transactions_root` in the block header? 🤔

EDIT: I think `transactions_root` is missing in "Header Changes" in existing fields?

**jochembrouwer** 00:24
(BTW some side notes: 

I would love to get rid of the logsBloom in the header.  (and maybe also in receipts and repurpose it for something more useful. Or re-shape receipts altogether like https://eips.ethereum.org/EIPS/eip-6466)

Block header currently has constant fields: `nonce` and `ommers_hash`. Esp. `ommers_hash` we could (?) repurpose this for `parent_transactions_root` and keep using `transactions_root` for current block txs commitment (?))

**jochembrouwer** 00:50
I'm also wondering about this:

This is checked in `validate_block`

```python
    # Validate each transaction
    for i, tx in enumerate(map(decode_transaction, block.transactions)):
        (...)
        # Track total gas usage (using the maximum of intrinsic gas and floor cost)
        total_inclusion_gas += max(intrinsic_gas, calldata_floor_gas_cost)
        total_blob_gas_used += blob_gas_used
(...)
    if total_inclusion_gas > block.header.gas_used:
        raise InvalidBlock
```

Then in the execution part of `process_transactions` / `apply_body`:

```python
def process_transaction(...)
  if block_output.block_gas_used + tx.gas > block_env.block_gas_limit:
        block_output.execution_reverted = True
        return
```

This check itself is fine to be done explicitly, but due to the pre-checks is this actually possible to exceed the block gas limit in execution? 🤔  It should always be the block gas limit or less, right? The txs will spend the `max(intrinsic_gas, calldata_floor_gas_cost)
` or less than it? 🤔 So this gas is already being reserved in the block pre-execution?

**fradamt** 06:34
Yes you're right we should also have the existing `transactions_root` field. Actually given that we need it, it's  probably better to revert the commit that moved it to `parent_transactions_root` and instead rely on `parent_execution_reverted` (meaning, even if your tx is included in `transactions_root`, you have to wait to see `parent_execution_reverted` in order to know if it was actually executed)

**fradamt** 06:36
The check above is only about *inclusion gas*, basically the intrinsic gas. It doesn't/can't check anything about execution gas, other than through `tx.gas`, but we don't want to require `sum(tx.gas) < block_gas_limit`

**fradamt** 06:37
> The txs will spend `max(intrinsic_gas, calldata_floor_gas_cost)` or less than it 

Actually they will always spend *at least* this much, and possibly more depending on how much execution gas they consume

**jochembrouwer** 14:30
Aha, I see. I misinterpreted it thought it was the gas limit set by the user but it is indeed the intrinsic gas (corrected with the latest update for floor calldata cost). Yes I see now 😄 👍


### 2025-05-17

**jochembrouwer** 19:08
I got some minor thoughts regarding the current spec

```python
        # Calculate gas costs (both EIP-7623 intrinsic cost and floor cost)
        intrinsic_gas, calldata_floor_gas_cost = calculate_intrinsic_cost(tx)
        blob_gas_used = calculate_total_blob_gas(tx)

        # Track total gas usage (using the maximum of intrinsic gas and floor cost)
        total_inclusion_gas += max(intrinsic_gas, calldata_floor_gas_cost)
```
`calldata_floor_gas_cost` is a bit misleading, I assume this intend to be this part of EIP-7623: `Any transaction with a gas limit below '21000 + TOTAL_COST_FLOOR_PER_TOKEN * tokens_in_calldata' or below its intrinsic gas cost (take the maximum of these two calculations) is considered invalid.  '21000 + TOTAL_COST_FLOOR_PER_TOKEN * tokens_in_calldata')`. But var name only looks like it is the `TOTAL_COST_FLOOR_PER_TOKEN * tokens_in_calldata` part (without the 21000)

---- 

```python
        # Verify sender is an EOA or has delegation support
        if sender_address not in sender_balances:
            account = get_account(chain.state, sender_address)
            is_sender_eoa = (
                account.code == bytearray()
                or is_valid_delegation(account.code)
            )
            if not is_sender_eoa:
                raise InvalidBlock
            sender_balances[sender_address] = account.balance
            sender_nonces[sender_address] = account.nonce
```

This should link to https://eips.ethereum.org/EIPS/eip-3607

**jochembrouwer** 19:21
Regarding FOCIL + delayed executions if we include BALs would this be the verification algorithm for the IL?

- Check if IL tx is in the transactions already included
- If this is not the case, check available gas left in the block, the nonce of the sender (should be read from BAL, if not present read from past state) and balance (should be read from BAL, if not present read from past state). If this situation allows tx to be included, block is invalid.

**jochembrouwer** 19:23
Since in current execution spec we already make it mandatory that `gasUsed` is correct, this thus means block producer has already executed the block. To construct the BAL is a (minor) extra overhead. How much extra logic/time is usually necessary to compute the state root?


### 2025-05-20

**nero_eth** 06:52
Not exactly the "full" verification but it would be the "post-exec" verification.
So, with FOCIL, you'd do some pre-execution checks such as verifying all tx on the ILs are actually valid (otherwise you wouldn't need to include them). Additionally, you have post-exec checks to make sure that those txs that (1) were on an IL but (2) were not in the block COULD NOT have been appended to the block. If they could have been appended, then you didn't obey the IL and your block turns invalid - > and here's the problem with delayed exec. Essentially, to validate FOCIL you need pre AND post state of the block.
BALs give you the post state without requiring any execution. So, as an attester, you'd receive the block, you do the pre-exec checks, apply the BAL to the pre-state and get the post state and finally do the post-exec state against this derived post-state.

**nero_eth** 06:53
In terms of overhead, computing the BAL is simple. Regarding the state root, this is particularly challenging for zkVMs to do in time. If a block is propagated at second 2 in the slot, they's only have 2 more seconds to execute.

**nero_eth** 06:58
I saw screenshot by <@905058765022310460> (from a doc by <@764128349488152606> ) showing that 39% of the time is spent on the post state root calculation: https://hackmd.io/@8AY4P2cSSJaZliiRSkWAgw/r1TT4UUC1e

**daniellehrner** 07:22
We were talking about that just yesterday. We see the main advantage of BALs in being able to do transaction execution and state root hash calculation in parallel, because we have already the post state values. This might cut our block procssing time in half, because both of those take roughly the same time.

Running txs in parallel without conflicts is a nice feature, but at least in Besu the overhead for resolving those conflicts is only around 7% of the block processing, so it is not that much performance improvement. It is mainly reducing complexity in the client, because we can get rid of the conflict detection which is a rather complex part.

**ahamlat** 07:30
Also, related to BAL, with post tx values, we should be able to execute 100% of the transactions in parallel, which is not the case today, in Besu implementation.

**fradamt** 08:05
Imo we should anyway delay the state root, so it shouldn’t be something that blocks the critical path

**fradamt** 08:09
About BALs vs doing it optimistically and resolving conflicts, the main gain should be that we have a guarantee of being able to parallelize the execution, so we can fully rely on it to increase the total execution time/gas

**daniellehrner** 08:34
Delaying the state root, has downsides as well, doesn't it? Wouldn't light clients always be one block behind if we do that? Being able to do execution and state root calculation in parallel could solve most of our issues.

With BALs in the worst case we still would need to execute the txs one after the other because they could all depend on each other, no?

**nero_eth** 08:48
The "delaying the state root" idea originally came up with zkVMs requiring it to get closer to real-time proving. Idk if the BAL is enough for them to get there.

With BALs in the worst-case (every tx dependend on the previous one), you can perfectly parallelize all tx such that with infinite cores, the execution time becomes the execution time of the heaviest tx.

**nero_eth** 08:49
Regarding light clients lagging a slot behind, this is true yeah.

**nero_eth** 08:53
With BALs you get the post state root without executing any txs because BALs consist of (1) storage location, (2) post-tx values (a post-tx value of a tx that is a dependency for another is the pre-tx value for the dependent tx) and a minimal state diff (nonces and balances for some edge cases). So, one do.something like `apply_bal(pre_state, bal) -> post_state`.

**fradamt** 09:11
I think there's three issues with not delaying the state root:
1. Obstacle to real time proving like Toni said
2. More work in the critical path for attesters, though can be done if parallel as long as we have a state diff of some kind, as you said <@905058765022310460> 
3. More work in the critical path for the builder. Right now we don't worry about this too much because we assume that the builder is much more powerful than the attesters etc... but I don't think we should entirely discount this.

**fradamt** 09:13
Re: light clients, can't you in principle do anything that you can do with the post state root with the pre state root + state diff? E.g. if the light client wants to know a value in the post state, you provide it in the pre state, and then it applies the state diff to update it


### 2025-12-02

**nero_eth** 21:15
This can be archived

**nero_eth** 21:15
<@731289513942450317>

**nixo.eth** 21:16
archiving to the channel graveyard

