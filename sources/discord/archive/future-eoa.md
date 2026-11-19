# #future-eoa

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2020-06-05

**pipermerriam** 22:46
<@!278762485497069569> <@!543900561460822016> just pinging you about this channel's existence

**pipermerriam** 22:49
Given some of my new thinking about meta transactions, I'm getting more and more keen on 1) looking at pushing forward with UNGAS as the approach to [1] "future proofing" our ability to change the gas schedule, and thus, allowing us to more easily account for witness costs in gas and 2) maintain support for meta-txns via an alternate mechanism allowing layer 0 separation between gas payer, and txn sender.

- [1]: future proof against `CALL` type operations that rely on a fixed amount of gas, explicitely not about the case where a function becomes uncallable due to gas price increases and the gas limit being too small.

**pipermerriam** 22:53
It will be interesting to explore both 1) altering the actual txn format in a backwards compatible way to allow for separate gas-payer/sender at layer-0 vs 2) an opcode/precompile that allows this at ?layer-1?  (not sure if those "layer" semantics are correct).

**pipermerriam** 22:57
As for batching...  It seems like you should be able to accomplish this without formal support for it by just having them sign multiple messages with increasing nonces.....  My intuition after thinking about this for only a few minutes is that you may be able to achieve the same guarantees but that it would require more *checking stuff* to be sure each one in the batch doesn't invalidate the next one somehow.... so it would by no means be as powerful as truly atomic batches...  and atomic batches are useful outside of the meta-txn context so.... 

But I'm probably unikely to champion the batch stuff because it isn't on the critical path for stateless, while preserving meta-txns ends up on our critical path if we ruin them with UNGAS as part of stateless.


### 2020-06-06

**sky.cactus** 00:42
https://discordapp.com/channels/595666850260713488/690694646241820682/718569264336076830
<@278762485497069569> I don't think the proposal of splitting gas payer and nonce incrementor and msg.sender is "meta transactions at layer 0".  It is simply decoupling something that should never have been coupled which opens up new possibilities for Ethereum, one of which happens to be "meta transactions".

**sky.cactus** 00:48
Would a combination of https://github.com/Arachnid/EIPs/blob/richtx/EIPS/EIP-draft-rich-transactions.md and splitting of gas spender and msg.sender fully solve the "Meta Transaction" problem, thus freeing us up to UNGAS?

**sky.cactus** 00:51
I liked the proposal someone made for splitting the signers by just appending an additional signature, which allows for backward compatibility.  We can just add a second signature on the end of a signed transaction which, if present, indicates the account from which gas fees are deducted.  The outer signature would sign the signed inner transaction *including* the inner transaction's signature.

**sky.cactus** 00:53
With these two proposals, someone could craft a rich transaction that does a sequence of two operations, one of which is to pay the gas spender and the other of which is to do whatever operation they wanted to do.  They would then sign this rich transaction and offer it up to relayers via whatever mechanism they like.  The relayer would then sign that signed transaction, appending their signature to the end of it, which would transform it from a "msg.sender pays gas" transaction into a "outer-signer pays gas" transaction.

**sky.cactus** 00:54
The one caveat with this is that the inner transaction may be valid on its own, un-relayed.  If the inner transaction signer has enough ETH to cover gas, then the relayer could submit the transaction without an outer signature.  Is there a use case for using a relayer when the msg.sender *can* cover gas costs?  Do we want to support some mechanism that prevents the transaction from being valid *unless* it is has a separate gas-payer?

**sky.cactus** 00:57
I think we will also want (maybe need) to have a new opcode or precompile for getting the gas-payer from inside the transaction.  The transaction that ultimately pays the gas-payer (e.g., the thing that sends DAI to whoever pays gas) needs to be know who to send the DAI to, so it will need access to `gasPayer` from within Solidity.  This also gives the ability for the transaction to fail if it is not wrapped with a simple `require(gasPayer != msg.sender)` check.  That way the relayer cannot send the transaction without wrapping it, thus solving https://discordapp.com/channels/595666850260713488/718596092828057631/718628928570261556.

**sky.cactus** 00:58
1. Rich Transactions.
2. Gas Payer enveloped transactions.
3. `gasPayer` opcode or precompile.

**pipermerriam** 00:58
My "gut" is worried about exposing `GAS_PAYER` for inspection... but I don't need to be convinced right now, just raising very small flag of concern and hoping to see a good justification for why it is truly necessary (and hoping it is just YAGNI)

**sky.cactus** 01:00
Without it, the inner transaction will need to hard-code who to send the DAI to.  This would be fine except for the fact that the inner transaction is *valid* unwrapped.  The relayer could choose to just submit the transaction un-wrapped and they would receive the DAI payment without having to pay for gas.

**sky.cactus** 01:02
To prevent this attack, we would need one of 4 things I believe:
1. Assert that gas payer enveloped transactions **SHOULD NOT** be used if the inner transaction can pay gas itself.
2. Provide a mechanism to flag a transaction as "must be enveloped".
3. Provide access to `gasPayer` from within the inner transaction.
4. Provide access to `wasEnveloped` from within the inner transaction.

**pipermerriam** 01:04
(thanks for clarification, makes sense now)

**sky.cactus** 01:04
As a non-core dev, each of <https://discordapp.com/channels/595666850260713488/718596092828057631/718629771155603539> feels like a pretty small change (compared to the alternatives like OIL), and I believe they provide additional value *beyond* just meta-transaction support.

**pipermerriam** 02:14
I generally agree.  I think I'm going to stab at v2 of the "megathread" to try and tie all of these together into a cohesive picture.  If that comes together, and after some time for discussion, if we're lucky we could get started on one of these first steps pieces very soon and start getting them slated for the next hard fork (all kinds of caveats about technical feasibility, dependencies, and general ACD agreement on path forward)

**pipermerriam** 02:16
cc <@!393833580033474560> ^ this may start to paint a more cohesive picture (and it is an alternate research direction than your previous post about OIL)

**lightclient** 05:46
Would returning the gas payer as part of `ORIGIN` break existing contracts? Otherwise I agree - we’d need to expose that info

**sky.cactus** 05:47
<@543900561460822016> What do you mean by `ORIGIN`?

**lightclient** 05:48
The op code, usually it returns the origination address of a transaction

**sky.cactus** 05:48
If you are proposing that it now pushes two values onto the stack then yes, that seems like it would break things.

**lightclient** 05:49
I’m proposing that origination address be set equal to the gas payer instead of the inner signee

**sky.cactus** 05:49
Ah, that would break things.

**lightclient** 05:49
Probably also breaking though

**sky.cactus** 05:49
There *has* been talk in the past about removing the `ORIGIN` opcode.

**sky.cactus** 05:50
Perhaps this is the opportunity and we just repurpose it?

**lightclient** 05:50
It seems like it could be an opportunity to give it a new life!

**sky.cactus** 05:50
Though, one of the reasons for getting rid of it is that it allows contracts to identify whether the caller is "human" or not, which is dumb and should never be done.

**sky.cactus** 05:51
This change would make it so now contracts can discriminate on "is meta transaction" which seems equally annoying.

**sky.cactus** 05:51
I think we can't avoid that though with my proposal above?

**lightclient** 05:52
I believe it is unavoidable

**lightclient** 05:52
At least with replacing ORIGIN it is impossible to tell whether it’s a meta tx or just an inner contract call

**sky.cactus** 05:56
Yeah, contracts would still be able to do `require(msg.sender == tx.origin)` which is annoying.  Contracts shouldn't be discriminating by how the transaction is constructed as it drives people away from using contract wallets, which we want to encourage. (I don't think we can avoid this though, as we need contracts to have the ability to identify the gas payer)

**lightclient** 06:00
I suppose if we really want to avoid that from happening we’d need to remove ORIGIN and also add support for transaction batching. The relayer’s address could be hard coded into one of the bundled transactions and they would verify it before relaying it on chain

**sky.cactus** 06:15
Another option would be maleable transactions.  This feels like a deep dark hole but I figure I would throw it out there.

**sky.cactus** 06:16
A transaction where the gas payer could append a bit of data to a pre-signed transaction and then that bit of data was available to the transaction (e.g., as an extra parameter on the call or something).

**sky.cactus** 06:18
🤔 Another brainstorm-only idea: `ORIGIN` is only accessible from code executed within the context of msg.sender signer.  So `ORIGIN` is only accessible from code executed at the top level of a rich transaction.

**sky.cactus** 06:18
And `ORIGIN` here would be `gasPayer`.

**sky.cactus** 06:19
Feels bad to scope `ORIGIN` to that context only though.

**pipermerriam** 17:49
this seems less like re-purposing and more like making it actually have a purpose where previously it didn't


### 2020-06-08

**lightclient** 16:10
<@!278762485497069569> in terms of your batching proposal, how does user craft a transaction that pays a relayer for the exact amount of gas expended?

**lightclient** 16:16
the way i currently understand the proposal is that although the batch of transactions are atomic, they are all independent


### 2020-06-09

**rimeissner** 11:41
Hello, do we have a doc that summarizes the discussion so far? (Maybe we could pin it here) Would love to get up to date with the discussions 🙂

**lightclient** 13:07
I thought <@!364458974906548225>'s post + resulting discussion (https://ethresear.ch/t/meta-transactions-oil-and-karma-megathread/7472) was a good summary of current thinking around meta-txs and potential changes to the observability of gas

**lightclient** 13:08
I also put together a link tree of meta-tx documents over the years: https://hackmd.io/ILfWEywjROCa5Cpi_khhIg?view

**rimeissner** 13:08
cool thank you, should this be pinned here? 🙂

**pipermerriam** 15:26
Good places to start/catch-up on the topic of meta-transactions and how it relates to witness gas accounting: https://ethresear.ch/t/meta-transactions-oil-and-karma-megathread/7472  and https://hackmd.io/ILfWEywjROCa5Cpi_khhIg?view

**phabc** 17:43
<@!543900561460822016> They don't, it's up to the relayer to make sure that when they relay transactions they don't over pay. They can also charge a small premium on all txs to cover their losses for wrong prediction, stop servicing users that to bad relays, blacklist of some type of transactions, etc. Lots of options relayers can explore.

**phabc** 17:49
There are basically two camps when it comes to meta-tx risk:

A) If the tx fails or goes off-course, the relayer still gets paid. -> User is "losing" and users have to ensure their txs will go through or the relayer can't make their tx fail
B) If the tx fails or goes off-course, the relayer *does not* get paid. -> Relayer is losing and user has to resubmit, but user doesn't pay. Relayer is the one that has to make sure the txs won't fail or cost too much

I am in camp B) because I believe relayers should be the ones doing all the checks to make sure the tx will go through and the prices are correct, not the user.With B), relayers are incentivized to be "perfect" at predicting. With A) relayers aren't incentivized to do that and could be incentivized to make txs fail. In general, I believe B will provide better services for users and users will tend to go for solutions that are like B and not A. 

Time will tell 🙂

**Deleted User** 18:15
I am also in the camp B)

**lightclient** 18:17
Is there a camp C) where relayers are always paid properly *and* user transactions can't be made to fail maliciously?

**Deleted User** 18:21
Actually, I would also be happy in the camp C 🙂

**phabc** 19:52
I don't think that's possible, because that would involve no failing transactions or that no-one would have to pay when a transaction fails. If a transaction fails, someone has to pay for the gas: user or relayer

**phabc** 19:53
I would argue that B is the closest to C, since relayers eventually get really good at knowning when/if txs will fail or not, before paying. Always some unavoidable griefing vectors, but in practice I doubt they will be frequent.


### 2020-06-10

**sky.cactus** 01:37
What is the technique that allows relayers to fail transactions?

**phabc** 02:50
Most revolve around front running or withholding meta-tx, e.g. Uniswap trade where relayer causes txs to exceed their slippage limit, wait until a tx expires (if it has a deadline), etc.

**sky.cactus** 03:31
I see.  I'm in camp (B) as well then.  If the transaction fails, the relayer should be the one to pay (not receiving compensation).

**sky.cactus** 03:31
It is up to the relayer to time the transaction such that it *doesn't* fail.

**pipermerriam** 15:34
I think there my be a falacy at play here that there is a definitive/measurable/obsurvable "fail" for the transaction. Correct me if I'm missing something.

- sender specifies txn parameters which are invariant
    - txn will execute with `G` total available gas, sent to address `T`, at gas price `P` with value `V`
- relayer must only decide if they are willing to pay `G * P` for gas costs (this includes them ensuring things like proper reimbursement)
   - relayer cannot modifie gas limit, gas price, target address, value, etc.

Relayer *can* in theory control things like *when* it is sent, front running, etc, but these are no different than non-relayed transactions since these subtle manipulations can already be done today by miners.

I think option C is the only viable path and I think we have a clear-ish path towards implementing it.

**Deleted User** 15:35
No, relayer can totally choose they own G

**pipermerriam** 15:36
Sorry, forgot to include context: <@456226577798135808> I'm not speaking about current meta-transactions, I'm thinking about this in the context of extending the layer-0 transaction protocol to allow for separate gas payer.

**Deleted User** 15:36
because it is the relayer who is signing the actual ethereum tx that gets into the block

**Deleted User** 15:36
Ah, that thing, sorry 🙂

**Deleted User** 15:37
I am tuning off and rolling my eyes then 🙂

**pipermerriam** 15:37
> I am tuning off and rolling my eyes then 🙂
<@456226577798135808> because you don't think it is viable?  or because it's outside of the area of what you're focused on right now?  or option 3?

**Deleted User** 15:39
because it is outside of the area I'm focus on right now, I currently view it as one of "going into the weeds" things. I am still convinced that we can solve our particular issue for Stateless Ethereum without native meta-transactions.

**Deleted User** 15:40
but I do not assume that all discussions on this server are about Stateless Ethereum

**Deleted User** 15:40
so please go on

**pipermerriam** 15:41
👍  I'm  chasing meta-transactions to try and unlock UNGAS as an option which inturn unlocks easier witness repricing and the three things are a chain of dependencies, and witness gas pricing is likely one of the last things we have to do for stateless.... and currently these three things feel more manageable than any of the other approaches that I'm seeing.

**rimeissner** 15:47
I find this interesting, but I don't see it viable if the relayer can be played ... the trade off of saying "the relayer charges more to cover their losses" is kind of wird. If there is a way to drain/ dos relayer someone will do it. Very interesting on for this is the discussion in the <#700028534114222171> channel as this is a major focus for them.

**rimeissner** 15:49
in genreal I like C, but if at all B is probably more realistic to get out in some form as it is simpler

**rimeissner** 15:49
just speaking out of experience when thinking about the how we want to evolve the safe contracts

**rimeissner** 15:51
also in general, how are the <#718596092828057631> and <#700028534114222171> topics related? are they pushed indepentently? or is there a common effort?

**.vbuterin** 15:54
I think the two are at least in principle unrelated

**lightclient** 16:13
Agreed. I have been reviewing the protocol meta-txs proposals to understand where there might be overlap / conflict with AA. For example, like rich transactions / batched transactions, AA gives us a lot of flexibility to design atomic multi-txs. I view this as more of a free byproduct of AA, because AA is much more about designing a framework which abstracts the concept of a valid (will pay gas) tx. Additionally, I think proposals which make tx validation harder (e.g. tying together signer and relayer nonces) is something AA must monitor closely, because it could seriously degrade the performance of AA validation.

**sky.cactus** 17:16
<@364458974906548225> Is there a reason we can't have gas amount be chosen by the relayer instead of the sender?

**sky.cactus** 17:17
The relayer only gets paid if the transaction succeeds, so it seems the relayer is strongly incentivized to set a gas amount appropriately.

**sky.cactus** 17:18
I am operating under the assumption that relayers are pretty knowledgeable about the transactions they are relaying, so they should be able to appropriately estimate gas even for transactions with variable gas costs (just as easily as the dapp they are relaying for can).

**sky.cactus** 17:20
The one caveat would be transactions that can use variable amount of gas (e.g., loop until gas runs out).  I think such contracts would be better off taking in number of iterations as a parameter instead, which would protect them from relayers short-gassing them.

**phabc** 19:15
<@!364458974906548225> 
> - sender specifies txn parameters which are invariant
>     - txn will execute with G total available gas, sent to address T, at gas price P with value V
> - relayer must only decide if they are willing to pay G * P for gas costs (this includes them ensuring things like proper reimbursement)
>    - relayer cannot modifie gas limit, gas price, target address, value, etc.

I'm not sure I understand how this addresses the case of a failing transaction. When a transaction fails, the gas still has to be paid and the transaction isn't executed. In the scheme you describe, does the relayer get reimbursed for the failed transaction or are they covering that loss? We can't have both relayer and signer not pay if the transaction fails, one of the two party has to lose.

**phabc** 19:24
> Relayer can in theory control things like when it is sent, front running, etc, but these are no different than non-relayed transactions since these subtle manipulations can already be done today by miners.

That's a fair point. though many relayers services are currently centralized and don't use a P2P system, so I would argue the risk of censorship or manipulation is higher than with miners

**phabc** 19:27
I still think B) will provide the best UX as it creates a significant incentives for Relayers to ensure that all the txs they relay don't fail  and they take on the risk of front-running and such, instead of all users taking that risk.

**lightclient** 19:28
With a native protocol for sponsoring transactions, I believe users could sign a tx for a particular nonce and vary the relayer address, then distribute the txs to different relayers, and then the first to get their sponsored tx accepted gets paid while the rest are simply not included on chain. In this case, censorship doesn't seem like a major concern

**phabc** 19:29
Indeed, shouldn't be hard to build, but now relayers will race to execute the transactoins which will increase the # of transactions going on chain.

**lightclient** 19:29
It would increase the # of txs being validated by miners, but since the replay protection is based only on the user's nonce, only 1 relay tx would actually be propagated as part of a mined block

**phabc** 19:30
Yes, that should be manageable

**pipermerriam** 21:35
> I'm not sure I understand how this addresses the case of a failing transaction. When a transaction fails, the gas still has to be paid and the transaction isn't executed. In the scheme you describe, does the relayer get reimbursed for the failed transaction or are they covering that loss? We can't have both relayer and signer not pay if the transaction fails, one of the two party has to lose.
<@!278762485497069569> under the very loose proposed scheme of separating gas-payer / txn-sender, my current thinking is this: 

1) It enables meta transactions but isn't specifically for them, only an in-protocol tool to allow new use cases that are not currently easy or possible
2) If someone chooses to use this mechanism for meta-transactions there will likely need to be some smart contract logic to do things like ensuring that the relayer gets paid.
    - in the event that the transaction does OOG and do a full reversion, then the relayer would be the one who "loses" since they would not be reimbursed.

I realized this isn't exactly situation C as described above, but I believe it provides a tool that still allows someone to build a specific relay system such that the relayer can achieve C when combined with additional smart contract logic and careful analysis of the transactions they are relaying.

**pipermerriam** 21:37
I'll also say that it is becoming obvious to me that we need a concrete specification to discuss because right now we are debating some amorphous undefined new set of protocol features.  With a real spec, we can then start to hammer in on what can and cannot be done, after which this discussion of what properties it has and what guarantees can be provided will be much more fruitful


### 2020-06-11

**sky.cactus** 05:23
First cut at Meta Transaction EIP: https://eips.ethereum.org/EIPS/eip-2711

**sky.cactus** 05:24
I went with the "the best way to get answers on the internet is to say something wrong" strategy.  That being said, there is nothing *obviously* wrong about it to me.

**sky.cactus** 05:25
I would really like some feedback on the security of it.  I don't *think* there are any risks of transaction malleability or spoofing one transaction type with another.

**sky.cactus** 05:27
I also tried to start the conversation of transaction payload format versioning in <#688075293562503241>.  I think it would be *better* to build a general solution to versioned transactions, but I haven't thought deeply on the security implications of that in a backward incompatible way, so I have left it out of this EIP.  If we can solve that, I don't mind submitting another EIP that first addresses transaction versioning, and then have this EIP depend on it.

**rimeissner** 14:21
<@!301186049323958275> Thinking about 2 different nonces again: The idea would that the miners only need to check once that the gas payer has enough funds to pay the transaction. As the "outer" nonce is increased with every transaction there is not risk that the transaction can suddenly not be paid (learning from my superfisial account abstraction understanding). The inner nonce would be an independant replay protection for the sender signature, so any gas payer could actually take the tx and wrap it.

**sky.cactus** 14:23
I agree on the inner nonce being necessary.  I'm a little less clear on the necessity of the outer nonce though.  <@317706410680909834> Can you explain a scenario in which a miner would not get paid and why they can't (with current proposal) defend against it?

**rimeissner** 14:24
so if the inner nonce is the nonce of the sender, then this will only increase when the transaction has been mined (if I got the EIP correctly)

**rimeissner** 14:24
when you submit a tx to a node it checks if there are enough funds in the paying account.

**rimeissner** 14:24
And this is kind of an invariant, since the balance for this account will not change unless there is a new tx with the same nonce

**rimeissner** 14:25
but if the payer signature only depends on the sender siganture, then the payer could have multiple transaction that are independant of order that change the payer balance

**rimeissner** 14:26
therefore you might have to reevaluate more transactions (would have to read up on the account abstraction details as there a similar challenge exists)

**rimeissner** 14:26
for them it was a potential DoS attack vector

**sky.cactus** 14:26
Wouldn't the client be able to track that itself without the nonce?

**rimeissner** 14:27
I think with a nonce it is easier, as you know an order

**sky.cactus** 14:28
I'm imagining the GAS_PAYER signing 3 different transactions (offering to pay gas for each).  It would order them by gas price, and FIFO as secondary sort.  If the sum of gas paid is higher than the GAS_PAYER can afford, the client is free to drop some transactions.

**sky.cactus** 14:28
I can't speak to whether this adds significant complexity inside of clients or not, but in my head it is "simple".  🙂

**rimeissner** 14:29
yeah, not deep enough into the topic, just remembered that it was discussed in the account abstration channel 😄

**sky.cactus** 14:29
By not requiring a second nonce we make the transaction payload a bit smaller, and potentially reduce chatter as the gas payer doesn't have to do replace-by-fee to slide in a higher priced transaction.

**rimeissner** 14:30
should we document these thought somewhere?

**sky.cactus** 14:30
It is certainly possible to include 2 nonces.

**rimeissner** 14:30
I think also the payload size consideration is important and would be valuable to have in the eip

**rimeissner** 14:32
Thinking way too much in the future: do you have a preference on what client/node you would do a test implementation? 😄 Would totally be up to hack this 😛

**lightclient** 14:32
<@!317706410680909834> my understanding of having a second nonce is that it actually creates more validation overhead as you could have a cycle in your nonce dependencies

**sky.cactus** 14:32
Nope, I'm hoping I can convince someone else to do an implementation.  😬

**lightclient** 14:33
so you either need i) check for a cycle in your accepted tx dag or ii) you need to store a thin diff of accounts for each tx

**rimeissner** 14:33
but how can it create a cycle 🤔

**rimeissner** 14:34
you can only increase your nonce with a transaction

**sky.cactus** 14:34
You could deadlock, in theory.

**lightclient** 14:34
did you get a chance to see this post? https://ethresear.ch/t/meta-transactions-oil-and-karma-megathread/7472/24

**rimeissner** 14:35
will check 👍

**sky.cactus** 14:35
`SENDER` nonce: 5; `GAS_PAYER` nonce: 12
`SENDER` nonce: 6; `GAS_PAYER` nonce: 11

**sky.cactus** 14:35
Neither transaction can go first.

**sky.cactus** 14:37
Noted some of this discussion, though I'm pretty against `GAS_PAYER` having a nonce now.  😬

**sky.cactus** 14:37
So the opposite outcome of what you proposed <@317706410680909834>!  Sorry!

**sky.cactus** 14:37
<https://github.com/ethereum/EIPs/pull/2712>

**lightclient** 14:37
how do people feel about the term "sponsored transaction"? i think native / protocol meta-transaction is a mouthful and not as accurate since txs aren't "meta" anymore

**sky.cactus** 14:38
I'm not against the term.

**lightclient** 14:38
really hoping for anything other than native / protocol meta-tx

**sky.cactus** 14:38
I will likely be using this for my own transactions, so I can put a small amount of gas-paying ETH into an account so I can't fat-finger a $2.5M gas price.  😛

**rimeissner** 14:39
yeah I see the deadlock ... still means if you don'T have the payer nonce that each time a transaction where the payer balance changes is executed you need to evaluate tx that are signed by the payer, right?

**rimeissner** 14:39
if the order is specified by the payer nonce, you only need to evaluate the next (as far as I understood)

**sky.cactus** 14:39
You don't have to re-evaluate the transactions I don't think, you just have to check the gas price, gas limit, and gas payer balance.

**rimeissner** 14:40
re-evaluate in the sense of checking how much payment is required and is it still enough to be executed with the new balance

**sky.cactus** 14:40
If you have a gas payer nonce I think you still have to evaluate all until ETH runs out or you reach the end.

**rimeissner** 14:42
hmm ok, not sure if my typing skills are failing me. I see why 2 nonce are bad, still think the payer nonce is important 😄

**rimeissner** 14:42
I need to think this up more 🙂

**lightclient** 14:54
I think about it like this: say the tx pool has some number of txs already accepted (i.e. will be in the next block) and new candidate tx comes in. To validate, the node will do all the standard validation + it will verify that gas_payer can afford the tx. To facilitate this, the tx pool will track the balances of accounts. Geth currently does not do this, but it is cheap to do and will only be a minor increase in memory footprint. Since the node is tracking balance of an account, it will not accept a tx from a gas_payer which spends more ether than they currently have minus the ether already allocated to sponsor txs in the tx pool (i.e. they lose cancellability). If a chain of several txs that are being sponsored by a certain gas_payer are invalidated by a new tx from the signer with a low nonce, its easy to replace the update the gas_payer's account since cost of each tx can be determined in constant time. This logic is very similar to what is already happening in geth.

**1n1a5** 16:11
IIUC, no gas payer nonce would mean that a client is free to decide the order of two meta transactions (arriving in quick succession and) originating from different senders but with the same gas payer right?

**lightclient** 16:45
<@!701536321381990481> afaict that is correct

**sky.cactus** 16:52
> Since the node is tracking balance of an account, it will not accept a tx from a gas_payer which spends more ether than they currently have minus the ether already allocated to sponsor txs in the tx pool (i.e. they lose cancellability).
While this isn't a concensus issue, I think the client should drop the transaction with the lowest gas price if the GAS_PAYER doesn't have enough ETH to cover them all.

**sky.cactus** 16:52
Though, perhaps it should first drop transactions with high nonce (not ready to mine)?

**pipermerriam** 16:56
My intuition on the subject is that we only need one nonce, and that the `sender` nonce is the appropriate one to include since it is their operation being performed and the nonce enforces ordering of those operations.

- I'm not seeing any reason why the gas payer's nonce would need to be incremented...
- I think it would be a bad DOS/SPAM vector if there was a 3rd signature for nonce incrementing because it would allow creation of a bunch of junk/spam accounts in the state database.

**lightclient** 17:05
> While this isn't a concensus issue, I think the client should drop the transaction with the lowest gas price if the GAS_PAYER doesn't have enough ETH to cover them all.
yeah that makes sense as well


### 2020-06-12

**sky.cactus** 02:02
Does anyone have thoughts on having `GAS_PAYER` only sign the *signature* rather than the whole transaction?

**sky.cactus** 02:03
This would make the signing logic for gas payers *slightly* easier as they wouldn't need to extract CHAIN_ID from the signature.  I think it provides just as much protection as signing the whole transaction?

**sky.cactus** 02:20
<@543900561460822016> I added a note about increased client complexity to the EIP.

**sky.cactus** 02:21
As well as changed `chainId` to be bit packed with `senderV`.

**sky.cactus** 02:26
I have decided against adding a reference to Rich Transactions.  It feels too speculative to me to include reference to an *idea for future changes* in an EIP.  The general concept is briefly mentioned in the motivation section, which I feel is enough for this standard:
> The arrangements that enable the covering of gas costs is out of scope for this EIP but it could be an extra-protocol monthly subscription, **payment could occur as part of the transaction being submitted**, the recpient may be willing to cover gas costs, or it could be a free service offered as a value-ad by a company that you are working with.

**pipermerriam** 15:53
<@!301186049323958275> when/if you're around I'd love to chat more about who controls the gas price.  I'm going to go read through the thread again right now to be sure I've grok'd all the arguments for either side.

**sky.cactus** 15:54
I'm around, though not for terribly long (it is late here).

**pipermerriam** 15:56
got it, then I'll dump here real quick.  I think you have me convinced.  My biggest *concern* has been addressed since it's clear that in the meta-transaction use case, it is easy to implement mechanisms within the EVM to cap the payment, thus mitigating the griefing issue.

We can safely ignore the case where sender/payer trust each other, or, where the payer isn't being reimbursed.

That only leaves some ambiguous use case where this is **not** a meta transaction in the sense that the payer is not necessarily being reimbursed and where the sender/payer are not in a trusted relationship of some kind....

**sky.cactus** 15:57
I would be curious to here the user story behind such a situation.

**pipermerriam** 15:57
In which case, it seems to make obvious sense for gas_price to be controlled by payer since they have the correct incentives to set it to a value that gets the transaction included...

**pipermerriam** 15:59
I can grok up some imaginary case where this would be a problem:

1. txn is in the main txn pool for Status.im token sale which did have a restriction on max gas price.  Current gas-payer gas price is below the limit.
2. griefer scoops these, re-signs them but with a higher gas price.  These new versions superceed the old ones, and will error our when included.

**sky.cactus** 16:00
We could remove the ability for contracts to read the gas price.  😬

**pipermerriam** 16:01
(BTW, I do see a set of strong cases for why gas payer should be in control of the gas price in almost all scenarios, there are just a few odd edge case ones that I can make up that I'm trying to work through)

**sky.cactus** 16:02
0x currently uses gas price to determine how much 0x fees are taken.

**pipermerriam** 16:02
One idea is to actually support both.  Signer included gas price means payer cannot.  Signer excluded gas price means payer must.

**sky.cactus** 16:02
🤔 Actually, maybe 0x uses `gasLimit`.... (checking)

**lightclient** 16:03
> One idea is to actually support both.  Signer included gas price means payer cannot.  Signer excluded gas price means payer must.
I like this a lot

**rimeissner** 16:04
Is there a use case were the gas payer could make the tx fail on purpose (e.g. to prevent a vote)

**sky.cactus** 16:04
I'm not immediately against allowing that.  We could also allow the signer to choose whether to include `gasAmount` as well.

**rimeissner** 16:04
Ahhh yeah that optional thing would solve this :D

**pipermerriam** 16:04
And I think that having a *sentinal* leading value which unambigiously lets us define new transaction formats would be a good thing to look into in conjunction with this. 

1. Retain current txn format
2. All future formats are `[TxnFormatIdentifier, [... <actual payload>]]`

That makes it very unambigous to differentiate.

**sky.cactus** 16:05
If there aren't any obvious problems with that, I'll submit an EIP tomorrow for it.

**sky.cactus** 16:05
Then we can make 2711 depend on that.

**sky.cactus** 16:06
That would also let us introduce 4 different transactions at once with 2711:
1. `SENDER` sets both `gasLimit` and `gasPrice`
2. `SENDER` sets `gasLimit`, `GAS_PAYER` sets `gasPrice`
3. `SENDER` sets `gasPrice`, `GAS_PAYER` sets `gasLimit`
4. `GAS_PAYER` sets `gasPrice` and `gasLimit`

**pipermerriam** 16:06
👍 I'm thinking that we can make this easy and do it the right way by submitting a separate EIP which just introduces the new format with the identifier, and `v1` of that format is just the current transaction format.  That should require near zero discussion debate and be trivial to include in a near future hard fork.

**sky.cactus** 16:07
The only reason I didn't start with that was that I wasn't *super* confident there are no overlap issues with existing transactions.

**pipermerriam** 16:07
Regarding the 4 formats.   Lets be sure each one has a clear use case, but in general, I am 👍 assuming they each do.

**sky.cactus** 16:07
I *think* as long as the first item (TransactionType) has high bit set we are fine though, since nonces will never reach 2^256-1.

**sky.cactus** 16:08
If we *really* wanted to generalize this (unclear if we do) we could grab a whole range of TransactionTypes and use it as a bitmask for determining which things are set by the `SENDER` and which are set by the `GAS_PAYER`.

**pipermerriam** 16:08
I'm thinking differentiation happens on length of the RLP item.  If it has ?7? items it is a legacy transaction.  If it has 2 items, then the first item is the version/type and that dictates how the second item is validated.

**sky.cactus** 16:08
So if someone *wanted*, they could let `GAS_PAYER` set nonce, or value, or to, or whatever.

**sky.cactus** 16:09
(no idea if that would be useful, just throwing it out there)

**pipermerriam** 16:09
Yup, lets start simple and see if the idea sticks and if anyone shows up with a good "we can't do that because X".

**sky.cactus** 16:09
RLP arrays don't count the number of items in the array, they count the total length of the array in bytes.

**sky.cactus** 16:10
So reading the first byte(s) of the RLP encoded transaction would not reveal whether it is a 2-item array with really big items, or a 7 item array with smaller items (they both could have the same array-length in RLP terms).

**sky.cactus** 16:10
However, by the time you finish reading the array you *would* know what type it is, because the second item would be a list instead of a value.

**sky.cactus** 16:11
So I guess having the high bit set is just convenient because it lets a parser switch on the type early, rather than having to start reading into local variables that have ambiguous meanings until it gets further along.

**pipermerriam** 16:12
I don't think that is correct.

https://github.com/ethereum/wiki/wiki/%5BEnglish%5D-RLP

RLP encodes the actual length of the lists themselves if I'm reading the spec right.

**sky.cactus** 16:13
> If the total payload of a list is more than 55 bytes long, the RLP encoding consists of a single byte with value 0xf7 plus the length of the length of the payload in binary form, followed by the **length of the payload**, followed by the concatenation of the RLP encodings of the items. The range of the first byte is thus [0xf8, 0xff].

**pipermerriam** 16:14
nevermind, you're right (just re-read)

**pipermerriam** 16:14
👍

**sky.cactus** 16:14
Been a while since I wrote an RLP encoder/decoder, so don't take my word for it.

**sky.cactus** 16:15
Ah, the `['cat', 'dog']` example shows that the length is number of bytes in the list, not number of items in the list (has a length of 8).

**pipermerriam** 16:15
I'd suggest that we *maybe* consider including another eip that caps the nonce to 2**255 so that nonces with the highest bit set are invalid.

**lightclient** 16:16
does having a high bit set to differentiate between tx types seems hacky, or is it just me?

**sky.cactus** 16:16
0x protocol fees are: `150,000 * gasPrice * orders filled`

**pipermerriam** 16:16
Yes it is hacky, but also these is precident with `chainId`

**sky.cactus** 16:17
<@543900561460822016> The core devs have a history of hacky bit packing.  I'm not a huge fan, though I can appreciate the space saving and reduced decoding complexity.

**lightclient** 16:17
> I'd suggest that we maybe consider including another eip that caps the nonce to 2**255 so that nonces with the highest bit set are invalid.
something like this? https://github.com/ethereum/EIPs/pull/2681/files

**pipermerriam** 16:17
I'm very open to hearing any alternate way to to differentiate between a legacy transaction (today's format) and some new format.

**sky.cactus** 16:17
Nonces can't skip can they?

**pipermerriam** 16:18
They cannot skip

**sky.cactus** 16:18
<@364458974906548225> Technically we can differentiate from RLP encoding alone.  However, you can't differentiate until *after* you read the second array item's first byte.

**pipermerriam** 16:19
I'm going to rhuminate on this over the weekend and see where I land, I'll post a reply to the magicians thread documenting this conversation

**sky.cactus** 16:20
The 0x protocol fee is probably the best example of `GAS_PAYER` being able to screw `SENDER`.

**sky.cactus** 16:20
Supporting *optional* `gasPrice` set by `GAS_PAYER` would address this (0x transactions would always set `gasPrice` as `SENDER`, not leave it to `GAS_PAYER`).

**lightclient** 16:21
The most important thing in introducing a new tx type imo is not breaking all existing tooling. Since we can enforce a new tx encoding after `FORK_BLOCK_NUM`, we're should be okay over devp2p so we'd need to come up with a solution over RPC. I'm thinking that we could add a new endpoint which accepts the new tx format and the old endpoint would simply wrap the tx with the type (we can say the sig of a basic tx is as it is today minus the tx type)

**sky.cactus** 16:24
We could take the opportunity to move selector calculation to the client from the dapp...

**lightclient** 16:24
That should get us away from bit packing and a bit closer to EIP-232 https://github.com/ethereum/EIPs/issues/232

**sky.cactus** 16:24
It has always bugged me that the transaction given to the client by the dapp is encoded in a lossy format (the selector is a lossy encoding of the function signature being called).

**sky.cactus** 16:25
Though, I suppose in *theory* one can submit a transaction that doesn't use Solidity's ABI encoding, even though *almost everyone* does except for some advanced bots.

**pipermerriam** 16:29
Is there a consensus on the *layers*?

- Layer 0 is the actual protocol itself (transaction/header/block format, trie spec, etc)
- Layer 1 is the EVM (execution rules)
- Layer 2 is everything built on top of the EVM?

**sky.cactus** 16:30
That aligns with my interpretation of the layers.

**lightclient** 16:31
i know when we were working on phase 2 and we tried to refer "things built on top of the EVM" as layer 2, there was quite a bit of push back since most people have made up their mind that layer 2 == plasma/rollup/state channel

**sky.cactus** 16:32
I'm not sure how you can call a single thing built at a layer the whole layer...

**sky.cactus** 16:32
That isn't a layer, that is a protocol.

**lightclient** 16:33
i'm just relaying what happened when we brought this topic up in the past 🤷

**sky.cactus** 16:33
UDP is the same layer as TCP, TCP didn't come along and say "we claim layer 4, you have to be layer 5".

**sky.cactus** 16:34
Layer 1 is EVM and maybe one day WASM (both would live on layer 1, as siblings).  Layer 2 would be plasma, rollups, side chains, drive chains, etc. (all live on layer 2, as siblings, or possibly cousins if they build off different layer 1s).

**lightclient** 16:37
I'm reading <@!364458974906548225>'s layer 2 as "smart contracts", in which case people seem to dislike calling general smart contracts L2 and prefer to reserve that term for things that scale on chain computation (in other words, protocols whose safety is not tied to L1)

**sky.cactus** 16:39
Hmm, smart contracts aren't layer 1?

**sky.cactus** 16:39
They feel like layer 1...

**lightclient** 16:39
> Is there a consensus on the layers?
I don't see a meaningful difference between the layers listed, imo they all define the protocol that every participant must follow and are L1

**lightclient** 16:40
> They feel like layer 1...
agreed, maybe i misinterpreted what he meant

**lightclient** 16:40
> It has always bugged me that the transaction given to the client by the dapp is encoded in a lossy format (the selector is a lossy encoding of the function signature being called).
to clarify, you believe that the full function name should be passed to the client?

**sky.cactus** 16:41
I think that UX would improve greatly if the full function signature were passed to the client.

**sky.cactus** 16:41
It would allow signing tools that mirror the JSON-RPC API to present the user with the thing being signed, rather than an opaque byte array.

**lightclient** 16:45
That's interesting. Why does the full function signature need to be passed, why can signing tools not be expanded to accept more information (as long as they ensure they has to the same thing)?

**sky.cactus** 16:51
Unfortunately, signing tools mostly just copy the client JSON-RPC verbatim.  I believe the primary reason is so that the dapp developers can target either client or signing tool or in-memory wallet or hardware wallet with library, etc. without having to write different code for each.

**sky.cactus** 16:51
This means that the lowest common denominator is used, which is is the client JSON-RPC because that came first and everyone else copied it.

**sky.cactus** 16:52
So if we are introducing a new JSON-RPC method, there is value in defining it in a way that improves the experience when the same method is used for signing tools or libraries.

**sky.cactus** 16:52
In this case, that means including the function signature being called.

**sky.cactus** 16:52
It could be optional, and required to match the `data` if supplied.  That way you could still call non-Solidity-like contracts.

**pipermerriam** 17:06
Micah, thank you again for taking lead on the EIP, it is immensly helpful.  As of maybe just 2 weeks ago I was still struggling with un-answered questions about how we'd be able to reprice things for witness accounting and now there is a fuzzy but progressively more defined path to getting that done (sponsored-transactions -> ungas -> reprice stuff willy-nilly).  😻

**lightclient** 17:12
<@!364458974906548225> / anyone, one thing that I'm still not quite following is how sponsored-transactions directly lead to being able to implement ungas, could you expand on that some? As I understood it, the concern with oil / ungas was that it would break relay contracts ability to only send a portion of gas to a subcall, which in turn allowed the relay contract to catch any reversions and charge the user appropriately.

**pipermerriam** 20:20
<@!543900561460822016> I think you are correct that there is still a missing piece, for how relayer can protect themselves from a full revert which is a griefing vector exploitable by the sender.  This still needs to be addressed but I think there are a few viable options to address this.

One is to do nothing and push the responsibility to the relayers.  This isn't ideal since there will be scenarios where the relayer cannot guarantee payment, though in *most* scenarios, they should be able to achieve a high degree of confidence.  I think this is viable, but likely contentious.

Another is to preserve the functionality via a new mechanism.  This could be native batch transactions, or something akin to what V proposed a while back which is having `CALL` style operations only forward 63/64th of the available gas which allows call sites to perform *some* amount of computation after a failed sub-call without being subject to a full revert, despite not being in precise control of gas amounts.

**pipermerriam** 20:21
Anyone know off the top of their head:  Do current implementations of meta-transaction base the payment off of actual measured gas used or joff of the total `gasLimit * gasPrice`, or something else...

**rimeissner** 20:22
Can only talk for the safe. There we have some base value and measure how much gas is used for the inner transaction that value is than multiplied by a gasPrice

**rimeissner** 20:23
but I am not sure if this is the best way ... it was just the most accurate way to calculate the refund on chain at the point of writing

**rimeissner** 20:23
I do see the point that contracts should not base implementations on the "gas" value.

**pipermerriam** 20:24
My current thinking is that under the "new regime", payment would probably need to be based off of `gasLimit * gasPrice` which overpays the relayer in cases where the txn doesn't use all gas.

**rimeissner** 20:24
the thing is that on the safe you could nest multiple calls to different safes in 1 ethereum tx

**rimeissner** 20:24
in that case the gasLimit would be totally off

**pipermerriam** 20:25
What is "the safe"

**rimeissner** 20:25
but I think for the metatx proposed here it is different, as this should not be possible

**rimeissner** 20:25
the Gnosis Safe contract

**pipermerriam** 20:26
ah, got it, so the Gnosis Safe has a built-in meta-transaction functionality of some sort that allows for a signed message to be sent into the contract and to pay back the relayer (restating in my own words to be sure I understand)

**rimeissner** 20:26
the contract takes as an argument the signatures of different owners and doesn't care about msg.sender .... but this is a different use case (kind of a mix of account abstraction and meta tx)

**pipermerriam** 20:26
kk, as this develops I'll be curious to hear how this will effect Gnosis Safe

**rimeissner** 20:26
> restating in my own words to be sure I understand
yes

**rimeissner** 20:27
yes, that is why I am following this 😉 (I am one of the core dev of that contract)

**rimeissner** 20:27
as the contract is a mix of AA and meta tx, I would love to see how you could make use of these to implement the safe 😄

**rimeissner** 20:27
in the future

**lightclient** 20:30
<@!317706410680909834> do you think sponsored transactions are valuable for gnosis safe? It seems like they enable better interoperability for gasless payments with EOAs but don't help the smart contract wallets too much

**rimeissner** 20:32
short answer: yes I think so; little bit longer: currently we have our own relay that wraps the transactions and submits them. and there are quite some things to consider. In this regard it should already make this easier (also because the payer nonce doesn't influence the process, which might be very nice).

**rimeissner** 20:32
I think the contracts could be more optimized and take more advantage of this logic and I would love to take this in consderation for the next big version of the contracts

**lightclient** 20:36
the other problem i foresee is this won't allow you to batch relayed safe txs, so you won't be able to amortize the intrinsic cost of the tx

**lightclient** 20:36
i think this is a great mechanism to help onboard EOA people to safes since they no longer need any ether to transfer assets over

**rimeissner** 20:36
currently we don't do that anyway (was more a theoretical thing to safe some gas) but yeah ... could be worse ... I think the advantages would outweight this quite a bit

**rimeissner** 20:37
but I would play around with this more as soon as we have a test implementation for this. (therefore I would also love to help on this)

**lightclient** 20:37
i'd also be happy to help on the implementation of this, so as soon as this eip is a little more solidified we should take a stab at it


### 2020-06-13

**sky.cactus** 05:07
Some big updates to the EIP just got merged.  See discussion link for details (or just re-read the EIP).

**rimeissner** 20:25
can we pin the eip here?

**sky.cactus** 20:38
https://eips.ethereum.org/EIPS/eip-2711
https://eips.ethereum.org/EIPS/eip-2718

**sky.cactus** 20:41
<@291925846556540928> Appears to have pin power, I'm not sure who else might.

**djrtwo** 20:42
hi!  which one do you want pinned?

**rimeissner** 20:42
the 2 eip links 🙂

**djrtwo** 20:42
done

**rimeissner** 20:42
thanks 🙂

**lightclient** 22:09
Is there an advantage of encoding txs as 2 element arrays? It seems like we can flatten it since there isn’t a reason to maintain the existing 9 element tx format


### 2020-06-14

**sky.cactus** 03:34
Backward compatibility with the current is the main reason.

**sky.cactus** 03:37
If we had a single array we would need to set the high bit of the first element and switch on that, which ends up actually being *bigger* on the wire I believe because the first item would need to be 5 bytes long rather than 1, and the array will only add 2 bytes I think (need to check on size of array encoding, it may be 3 bytes).

**sky.cactus** 03:38
Having an envelope I think results in slightly cleaner decoding code in clients and tools IMO.

**sky.cactus** 03:38
Both advantages are minor, but I see no compelling reason to go with single level structure so I'll take the minor wins.  :)

**sky.cactus** 03:38
<@543900561460822016>

**pipermerriam** 12:23
Two layer structure means that second element does not even need to be rlp which would allow for ssz in some new future format.

**pipermerriam** 12:23
So the envelope approach has some potential for big wins

**sky.cactus** 15:12
Hmm, I hadn't considered making the second item a byte array.

**sky.cactus** 15:12
For TransactionType 0 and 1 it could just be a byte array that is an RLP encoded array, but it doesn't have to be.

**lightclient** 22:40
I posted my thoughts on this on the discussion thread: https://ethereum-magicians.org/t/eip-2718-typed-transaction-envelope/4355/3

**lightclient** 22:44
> Two layer structure means that second element does not even need to be rlp which would allow for ssz in some new future format.
Why is this exclusive to a two layer structure? The tx type could tell the deserializer how to interpret the rest of the data -- so clients can be told to interpet type 2 txs as a byte array encoded as SSZ and type 0 txs as a flat rlp object with 10 elements.


### 2020-06-15

**sky.cactus** 01:40
<@543900561460822016> I think implementations should be able to use an off-the-shelf RLP decoder to read the transaction.

**sky.cactus** 01:41
This means that you would give the full payload to the decoder, and the decoder would not need to know that it is decoding a transaction.

**sky.cactus** 01:43
The decoder would simply return a tuple of either two items (2718 transaction) or 10 items (legacy transaction).

**sky.cactus** 01:46
In the 2718 case, the client/tool/app would switch on the first tuple item and interpret the second tuple item (which was just a byte array to the RLP decoder) accordingly.

**sky.cactus** 01:52
```ts
decodedEnvelope = rlpDecode(transactionBytes)
if (decodedEnvelope.length == 2) {
    switch (decodedEnvelope[0]) {
        case 0:
            decodedTransaction = rlpDecode(decodedEnvelope[1])
            // TODO: handle legacy transaction
            break
        case 1:
            decodedTransaction = rlpDecode(decodedEnvelope[1])
            // TODO: handle eip-2711 transaction
            break
        case 3:
            decodedTransaction = sszDecode(decodedEnvelope[1])
            // TODO: handle Type 3 transaction
            break
        default:
            throw new Error('unknown transaction type')
    }
} else if (decodedEnvelope.length == 9) {
    // TODO: handle legacy transaction
} else {
    throw new unexpected number of items in transaction')
}
```

**sky.cactus** 01:57
The key here is that in the above code, rlpDecoder and sszDecoder are off the shelf tools that just accept byte arrays as input, they aren't custom functions with knowledge of what a transaction is.

**lightclient** 03:38
Couldn’t we do something like this?

```ts
decodedEnvelope = rlpDecode(transactionBytes)

 switch (decodedEnvelope.type) {
        case 0:
            decodedTransaction = rlpDecode(decodedEnvelope.payload)
            // TODO: handle legacy transaction
            break
        case 1:
            decodedTransaction = rlpDecode(decodedEnvelope.payload)
            // TODO: handle eip-2711 transaction
            break
        case 3:
            decodedTransaction = sszDecode(decodedEnvelope.payload)
            // TODO: handle Type 3 transaction
            break
        default:
            throw new Error('unknown transaction type')
    }
```

**sky.cactus** 05:35
That would make legacy transactions invalid  <@543900561460822016>

**sky.cactus** 05:36
Since for them, the first item in the tuple is a nonce in that case, not `0`.

**lightclient** 06:03
Did you get a chance to read my post on the discussion forum? I explained why I don’t think the protocol needs to maintain compatibility with legacy txs. I’m curious to hear your thoughts

**sky.cactus** 06:31
Yeah, but I had just woken up and haven't grokked it  yet.  Plan to read it again in a bit.  🙂

**sky.cactus** 06:33
My gut tells me that we need to maintain support for legacy transactions in tooling.  I *think* what you are saying is that the client can transform legacy transactions into new type-0 transactions, but we cannot do that because the whole thing is signed, including the transaction type and we cannot have the user re-sign (without updating all tooling as part of hard fork).  <@543900561460822016>

**sky.cactus** 06:42
That is, we cannot wrap legacy transactions into new transactions without the signer participating.

**pipermerriam** 17:19
I just dropped two comments on the EIP-2718 thread about

1. defining rules for signing and hashing for transactions under the new type.
2. adding a "fee bomb" to the legacy transaction type as a way to achieve full deprecation of the legacy format.

**pipermerriam** 17:26
I'm still leaning somewhat strongly in favor of the transaction format being enveloped as  `[TransactionType, raw_txn_bytes]` and having each format define how that second array of bytes is to be encoded.  It seems to be the option that gives us maximum flexibility.  I respect that we can probably achieve most or maybe even all of that flexibility via single layer structure, but my thinking can be simplified to this:

If the two are roughly the same, then I chose the envelope because it gives us strong decoupling since it builds strong separation between the inner format of the transaction and the outer envelope.  A single layer structure, while potentially *simpler* also mixes the individual transaction parameter detals with the outer *generic* envelope, and this allows for unknown-unknowns to sneak in.  So if they are roughly equivalent, I prefer the envelope because it provides stronger guarantees that the outer envelope and the inner transaction format do not incidentally collide in some unforseen manner, **and** it more easily allows for the inner transaction format to not be RLP based.

**Deleted User** 17:28
There is another approach. Introduce a "magic" byte or couple of bytes that can never be the beginning of a correct RLP, and use it as a prefix for anything non-legacy. And after the magic byte, you can go wild 🙂

**Deleted User** 17:29
it is similar to what has been done to CREATE2 address generation, there was `0xff` magic byte added for purpose of not being a valid RLP

**sky.cactus** 18:10
I don't think there is any single leading byte that is invalid in RLP?

**sky.cactus** 18:10
Even 0xff is valid RLP I believe.

**Deleted User** 18:10
theoretically no, practically yes

**sky.cactus** 18:10
Though, arguably it is *silly*.

**pipermerriam** 18:10
Um, I think it's that there are bytes that are invalid to start an RLP list.

**Deleted User** 18:12
[attachment: unknown.png]

**sky.cactus** 18:12
I don't believe so.  However, 0xff leading byte means that would mean and 8-byte length, which is crazy big.

**Deleted User** 18:12
yes, that is the idea

**Deleted User** 18:13
those 8 bytes are untrimmed, so the length needs to be at least 2^56

**sky.cactus** 18:13
~~That flowchart isn't right is it?~~

**Deleted User** 18:13
which is, you know, something something atoms in the universe

**Deleted User** 18:14
> That flowchart isn't right is it?
<@!301186049323958275> maybe it is not right, but I never found errors in it. I made it back in 2016 🙂

**sky.cactus** 18:14
I just fail at doing hex to decimal in my head.

**sky.cactus** 18:14
For some reason I thought `f7` was smaller than it is.  😬

**Deleted User** 18:17
if you start using `0xff` prefix, couple of things will blow out of memory (if they don't sanitise RLP before allocating memory), but it will be fixed quickly

**Deleted User** 18:18
you can also use `0xff00` magic, which is definitely invalid RLP

**sky.cactus** 18:20
Why is that invalid RLP?  Just because it overflows?  If so, the `00` doesn't add value.

**Deleted User** 18:20
because BigEndian trimmed int would not start with the zero byte

**sky.cactus** 18:20
Why would you interpret that second byte as a big endian trimmed INT?

**sky.cactus** 18:21
Taking a step back, I think you are saying that is invalid Ethereum data.

**sky.cactus** 18:21
RLP doesn't have a concept of numbers.

**sky.cactus** 18:21
RLP only understands lists and byte arrays.

**Deleted User** 18:21
because `0xff` prefix means that it encodes the sequence of RLP-substructures with the length >= 56, and the total length of these sub-structures is encoded as a Big Endian int which follows

**sky.cactus** 18:21
Ethereum has an un-named protocol (the fact that it has no name drives me nuts) where it defines how one encodes numbers prior to RLP encoding them.

**Deleted User** 18:22
RLP encodes 3 types - bytes, byte sequences and sequences of sub-structures (which you call lists)

**sky.cactus** 18:23
I suppose you are right, that would be technically invalid.  Though, I suspect most decoders probably just read the 8 bytes and cast them to a 256-bit integer, then look at the value.

**Deleted User** 18:23
list appear when you start writing RLP encoding/decoding libraries

**sky.cactus** 18:23
So `0xff00000000` would likely decode as valid in a lot of decoders, even though it probably isn't technically correct.

**Deleted User** 18:23
but RLP does not even prepend such "list" with number of elements, so it is silly to call them lists 🙂

**sky.cactus** 18:24
The wiki calls them lists.  🤷 I'm just a follower.  😄

**Deleted User** 18:24
if any RLP decoder does not fail on `0xff00`, it is an invalid decoder 🙂

**Deleted User** 18:25
Yes, I found RLP confusing in the beginning as well, because it is actually a poor design 🙂

**sky.cactus** 18:25
While I don't disagree, that feels like a really easy to make mistake and I'm not a fan of *relying* on RLP decoders to do the right thing there.

**Deleted User** 18:25
and whoever wrote Wiki probably looked at the code

**Deleted User** 18:25
It was just a suggestion, which may make your life easier, if you accept this little technicality 🙂

**sky.cactus** 18:26
That is, if we can avoid one extra foot gun, it feels like we should unless there is a compelling argument to include the foot gun.

**sky.cactus** 18:26
My default is to go with the easiest to grok/read solution and look for compelling arguments that optimizations are *necessary*.

**sky.cactus** 18:27
So far, I haven't seen a particularly compelling argument (for me) that we should bother doing anything more complex than `rlp([TransactionType, payload])`.

**Deleted User** 18:27
ok, then I can do a different magic, which will nevertheless require a few exabytes of memory if decoded as RLP 🙂

**sky.cactus** 18:27
Which I believe to be the easiest to grok/read option.

**Deleted User** 18:29
I personally think you might be introducing a bit of contradiction in your assumption. You assume that people who will implement these things are very technical (can grok your EIP) and not very technical  (can't grok RLP) at the same time

**sky.cactus** 18:29
I assume that RLP is a primitive every client has, because it is used all over the place in Ethereum.

**sky.cactus** 18:30
I don't expect every client or tool authors to understand its inner workings, but I do expect that they either understand its inner workings **or** have access to a general purpose RLP encoder/decoder library.

**sky.cactus** 18:30
This is because RLP is used in a number of places in Ethereum and you can't really function in the space without having access to an RLP encoder/decoder.

**sky.cactus** 18:30
Unless perhaps your argument <@456226577798135808> is that you think we should work on ditching RLP from all of Ethereum?

**sky.cactus** 18:31
And this would be the first step toward achieving that goal?

**Deleted User** 18:31
no, I do not hold this ambition anymore, but I think RLP has couple of unpleasant properties

**sky.cactus** 18:31
Such as?

**Deleted User** 18:31
but I do not want to divert this conversation into that

**Deleted User** 18:33
1) you cannot easily "count" number of sub-structures, you actually have to start parsing them. That makes it a bit harder to use number of sub-structures as a discriminator

**Deleted User** 18:34
2) it is not very well suited for generating large structures, because you have to know the size in advance to present the prefix. You also cannot always know the length of the prefix either. It would be better to support chunking or something for large structures

**Deleted User** 18:35
I think it is well suited for small structures that do not evolve

**Deleted User** 18:35
but for anything else - it is quite sub-optimal

**sky.cactus** 18:36
```ts
const envelope = rlpDecode(bytes)
assert(envelope.length == 2)
switch (envelope[0]) {
    case 0:
        const [nonce, gasPrice, gasLimit, to, value, data, senderV, senderR, senderS] = rlpDecode(envelope[1])
        // TODO: process transaction
        break;
    case 1:
        const decoded = envelope[1]
        assert(decoded.length == 14)
        const subType = decoded[0]
        switch (subType) {
            case 0:
                // TODO
                break
        }
        break
    }
}
```

**sky.cactus** 18:36
That is the pseudocode for processing a transaction that I would like to see "matched or beaten" (in terms of readability/maintainability/simplicity) by an alternative proposal.

**sky.cactus** 18:38
I'm not a fan of discriminating on length, because you end up having to do silly things in order to avoid conflicting on length.  I would *much* rather have an actual discriminant, and in RLP such a discriminant is as small as 1 byte which isn't too bad.

**sky.cactus** 18:39
I think for (2) you mean it is not good for streaming?

**sky.cactus** 18:39
It can handle large structures fine, but you have to process from the inside out.  I suppose in some cases that may be problematic/annoying if the structure is large enough that keeping it all in memory is problematic.

**sky.cactus** 18:40
And I will agree, that writing an encoder/decoder would have been much easier if list prefixes counted the number of items in the list, rather than the number of bytes in the list.

**sky.cactus** 18:40
That was probably my biggest annoyance when writing an encoder/decoder... having to work inside out.

**sky.cactus** 19:00
<@364458974906548225> Did you mean 👍 here? https://ethereum-magicians.org/t/eip-2711-separate-gas-payer-from-msg-sender/4353/35

**pipermerriam** 19:01
Yes, just updated, thanks for catching that

**pipermerriam** 19:04
FYI, I keep wanting to "stir the pot" with the idea of building this new transaction type protocol on SSZ which has some nice *bonus* things like the native trie hashing, but choosing to do so is also choosing to engage in the inevitable political discussion that goes with introducing SSZ into Eth1.x protocol stuff.

**pipermerriam** 19:04
Disclaimer that I'm a big fan of SSZ and feel that doing away with RLP would be awesome

**sky.cactus** 19:06
Is SSZ documented anywhere?  Searching isn't proving helpful.

**pipermerriam** 19:07
https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md

**pipermerriam** 19:07
currently burried in eth2 specs.  <@!291925846556540928> and I have discussed the need to get it extracted into something stand-alone since it doesn't need ot be coupled with a "blockchain" spec

**pipermerriam** 19:07
Language support is currently reasonably widespread due to eth2 clients existing across a bunch of different languages.

**sky.cactus** 19:08
No JS I'm guessing though?

**pipermerriam** 19:08
Lodestar would likely have implemented something.... but I don't actually know.

**pipermerriam** 19:09
list of implementations: https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md#implementations

**djrtwo** 19:28
yes, JS support 🙂 
thanks lodestar!

**djrtwo** 19:28
As for separating into it's own spec, should be able to pull it out in next couple of weeks. been hard to prioritize more administrative feeling things but there's a bunch of value in getting it out


### 2020-06-16

**pipermerriam** 02:28
<@!301186049323958275> regarding having an EOL for the legacy transaction format... I'm starting to think we don't gain much there since:

1. Any client which exposes the option of full history sync will have to retain support for it somewhere in their code.
2. Web3 (web3.js, ethers.js, web3.py, etc) will need to retain some level of support though they *may* be able to actually drop some level of support over time.
3. Block explorers will still need to retain support for the legacy format.

In theory we can convert all of the historical transactions into the new envelope format, but the legacy `TransactionType` will still always have to be special cased in some way since it will derive it's hash differently.

**sky.cactus** 02:29
Hmm, good point.

**sky.cactus** 02:29
I was actually just typing up a PR to add a type 1 transaction to 2718 that would let us deprecate type 0, but maybe I shouldn't?

**sky.cactus** 02:30
> As of `FORK_BLOCK_NUMBER`, `rlp([1, rlp([nonce, gasPrice, gasLimit, to, value, data, chainId, senderV, senderR, senderS])])` will be a valid transaction over the devp2p protocol and in blocks where the signature represented by `senderV, senderR, senderS` is a signature of `rlp([1, rlp([nonce, gasPrice, gasLimit, to, value, data, chainId])])`.  A `chainId` of `0` represents a transaction that is valid for any/all chains.

**sky.cactus** 02:31
But if we don't deprecated type 0, I feel like having two transactions that are *basically* the same doesn't add much value.

**pipermerriam** 02:31
I **am** in favor of having both a type `0` which is the legacy format with the legacy hashing scheme and same signature scheme, **and** a type `1` which would be somethink closer to what you just posed (all of the transaction parameters we use today (with `chainId` extracted), and the hash  and signature scheme updated to include the full *everything*

**pipermerriam** 02:32
Well, the nice thing is that tooling can start using the new format which at least relegates the legacy format to fewer code paths....

**sky.cactus** 02:32
Meh, everyone will have to still handle that so I don't know if we gain much of anything.

**sky.cactus** 02:33
It would just be more code paths, thus more complexity, thus more potential for bugs.

**pipermerriam** 02:33
You may be right, but I'm still leaning towards having both, need to think about the why

**pipermerriam** 02:37
Thinking it through, if we EOL the legacy format....

- We can stop accepting it at the p2p layer (gossip network)
- We can stop accepting it at the RPC layer (this one might be tricky)
- **If** we get the p2p infrastructure built out to allow forgetting chain history which is one of the hills I'm plannign to fight my way up over the next 1-2 years: **then** clients *can* choose to omit support for it if they don't implement full sync which I think is a reasonable thing to expect to happen in this little fabricated/imagined future of mine.

**pipermerriam** 02:38
Not sure the gain is that big, but that's what I can think of off the top of my head at the end of a long day.

**sky.cactus** 02:40
Are you talking about EOL of the legacy format or the type 0 format in ☝️?

**sky.cactus** 02:41
I think we should EOL the legacy format as soon as 2718 lands.  What I'm less certain about is EOLing `TransactionType` 0.

**sky.cactus** 02:44
I'm going to hold off on this PR for now.  While I do like your 1-2 year plan of getting rid of history, I think that planning for that eventuality right now is a bit of over-engineering.  We can always deprecate later if you are successful.

**sky.cactus** 02:45
If we decide to bring it back, this is the text I wrote up for it:
> As of `FORK_BLOCK_NUMBER`, `rlp([1, rlp([nonce, gasPrice, gasLimit, to, value, data, chainId, v, r, s])])` will be a valid transaction over the devp2p protocol and in blocks where the signature represented by `v, r, s` is a signature of `keccak256(rlp([1, rlp([nonce, gasPrice, gasLimit, to, value, data, chainId])]))`.  A `chainId` of `0` represents a transaction that is valid for any/all chains.  `v` is the parity (`0` for even or `1` for odd) of the y-value of the secp256k1 signature represented by `r,s`.

**sky.cactus** 03:38
<@364458974906548225> I added the **SHOULD** recommendation for including `TransactionType` in any signatures.

**lightclient** 13:16
> If we get the p2p infrastructure built out to allow forgetting chain history which is one of the hills I'm plannign to fight my way up over the next 1-2 years: then clients can choose to omit support for it if they don't implement full sync which I think is a reasonable thing to expect to happen in this little fabricated/imagined future of mine.
curious to hear more about this!


### 2020-06-17

**pipermerriam** 00:11
<@!543900561460822016> not really much more since it's a loose plan that mostly exists in my head.  Is there any specific area that interest you or that you have questions about?

**lightclient** 00:26
What is the end result you’re hoping for? Simpler clients?

**pipermerriam** 01:44
Yes, allowing for more special purpose clients.

**lightclient** 01:51
What is stopping us from having clients today which only implement the berlin fork and on? E.g. the community decides on a root hash to snapshot against at the hard fork and this special client can only every fully validate from that point on?

**pipermerriam** 01:55
We don't have a network that can "allow" the tragedy of the commons situation that will arise if clients start forgetting chain history.  The DevP2P `ETH` protocol only remains healthy because to meaningfully participate in it you have to implement all of it which roughly means having the entire chain history available, and the entire state (or syncing towards these goals).  

If clients start dropping the chain history without us making some significant overhauls to how the network is structured, the ability to reliably sync a new node onto the network will degrade, which will cascade into the few full nodes left on the network being overburdened, and this cycle will continue until there are very few full nodes and syncing a new full node is an arduous ordeal.  The `ETH` protocol *works* because it is built on an *assumption* that all nodes have all of the data.  Once this assumption is no longer true enough it all theoretically falls apart.

**pipermerriam** 02:00
My *opinion* starts here.  To remedy this we need:

1. A gossip only network that does transaction and new block propogation (and eventually witness propogation)
2. A chain history network that allows individual nodes to store a small subset of the chain history and which has good mechanisms for finding the data you need (DHT networks do this well)
3. A state sync network that has "swarming" behavior so that only a very small number of providers can seed the state to a massive number of consumers.

With these building blocks, you can build a much wider range of clients which implement much smaller swaths of the current node functionality, specific ones that come to mind are:

- Very thin stateless clients
- Mining nodes that don't store chain history and aren't burdened by connected clients asking them for state or chain data (because they only operate in the gossip network)

**lightclient** 12:46
<@!364458974906548225> btw I've written a draft eip based on EIP-2718 Typed Transactions which supports packaging multiple transactions together. The novelty of it is the mechanism which propagates execution information (e.g. total gas spent) of the previous transaction to subsequent ones. This can be used to separate meta-tx actions from their payments in a way that is atomic and compatible with radical changes to the EVM's metering.

**lightclient** 12:46
https://github.com/lightclient/EIPs/blob/transaction-package/EIPS/eip-2733.md

**sky.cactus** 13:14
I like it!

**sky.cactus** 13:14
Why do you have a size but then constrain to 32 bytes?

**sky.cactus** 13:14
Feels like the last parameter should be `bytes` (maybe just a typo)?

**lightclient** 13:15
> Feels like the last parameter should be `bytes` (maybe just a typo)?
you're right, this is a typo

**sky.cactus** 13:16
What are your thoughts about having the transaction array signed by a different key than the outer transaction?

**sky.cactus** 13:17
Would make the transaction payload bigger, which is unfortunate, but would allow for a separate gas payer.

**lightclient** 13:18
I would really like to figure out a way to make that happen

**lightclient** 13:19
I've left it out for now for simplicity, but I believe the right way to do it is work with you and find a general definition for recursive tx types

**sky.cactus** 13:20
> An alternative to this would be to hijack RETURNDATASIZE (0x3D) and RETURNDATACOPY (0x3E) in the first frame of the inner transaction's execution and return the RESULT. This was not initially chosen since this would make it possible to determine if a transaction is executing as part of a package.
I wonder if we are working too hard to stop bad contract behavior?  I agree with the sentiment, that contracts really shouldn't be discriminating like they sometimes do, but I am uncertain that castrating ourselves is worth it.

**lightclient** 13:21
I also wonder the same

**lightclient** 13:23
I think in this instance it's more okay to hijack the return opcodes because they already exist and the `RESULT` data is really no difference in shape to return values. I don't believe it is common to check the value of `RETURNDATASIZE` when there wasn't an explicit call immediately before

**sky.cactus** 13:25
I think you would still need a mechanism for indicating failure, unless you wanted to throw a sentinel value into `RETURNDATASIZE`.

**sky.cactus** 13:26
Similar problem with gas used.

**lightclient** 13:26
failure in the previous transaction or failure in the sense that the tx isn't part of a package?

**sky.cactus** 13:26
Solidity now will error if a function receives more calldata than it expects, which will mean that this won't work with any modern Solidity function that wasn't explicitly designed to support this.  😢

**sky.cactus** 13:26
Failure in the previous transaction.

**lightclient** 13:27
ah, that is what the first 32 bytes of data should represent in the result

**sky.cactus** 13:27
So in a way, we don't even really gain any protection against discrimination via the currently proposed mechanism, so we might as well use `RETURNDATASIZE` and `RETURNDATACOPY`.

**lightclient** 13:28
> Solidity now will error if a function receives more calldata than it expects, which will mean that this won't work with any modern Solidity function that wasn't explicitly designed to support this.  😢
thanks for this info, wasn't aware of that

**sky.cactus** 13:28
Ah, you are proposing packing everything into the return data.  Got it.

**sky.cactus** 13:29
So you would fetch return data and the first 1 byte would be success/failure boolean, the next 8 bytes (or whatever) would be  gas used, and then the rest would be the previous function's return value?

**lightclient** 13:29
> Ah, you are proposing packing everything into the return data.  Got it.
alternatively, there could be a bitfield flag which packages and explicitly state what values they'd like to return

**lightclient** 13:30
> So you would fetch return data and the first 1 byte would be success/failure boolean, the next 8 bytes (or whatever) would be  gas used, and then the rest would be the previous function's return value?
for simplicity i've padded each value to 32 bytes, since they aren't going over the wire they can immediately be brought to the stack and used with `CALLDATALOAD`

**sky.cactus** 13:31
Given that Solidity will error on extraneous data, I don't think we can prevent discriminating contracts so we should just go with `RETURNDATASIZE`/`RETURNDATACOPY`.

**lightclient** 13:31
I will update it

**sky.cactus** 13:31
I think it will result in cleaner contracts, and Solidity can be updated to support it natively.

**sky.cactus** 13:32
I agree, padding to 32 bytes is a good idea.  So you would have `<result_boolean><prev_tx_gas_used><cumulative_gas_used><prev_tx_return_value>`

**sky.cactus** 13:32
I think cumulative and previous transaction gas used are both potentially valuable.

**lightclient** 13:33
Ah, yes that is a good point

**lightclient** 14:05
updated 2733 with your feedback, thanks <@!301186049323958275>

**sky.cactus** 14:06
<@543900561460822016> You probably should specify what the `gas` opcode returns when inside one of those transactions.  I'm assuming it returns the gas remaining for that transaction, but good to be clear.

**sky.cactus** 14:07
I don't think `return_size` is necessary since `return_value` is the last item.  It can be derived from `RETURNDATASIZE - 96`.

**sky.cactus** 14:08
For clarity, it may be valuable to mention that signatures are `secp256k`.  I suspect at some point we'll get non BLS or other signatures in Ethereum, so having TransactionTypes created today be explicit so there isn't confusion when that happens is valuable.

**lightclient** 14:09
makes sense

**sky.cactus** 14:09
There probably should be a per-transaction gas cost, just to account for the overhead of processing each sub-transaction.

**sky.cactus** 14:10
And you should probably carve out a spot in the EIP to specify how much the base gas for a transaction like this is.

**lightclient** 14:10
> I don't think `return_size` is necessary since `return_value` is the last item.  It can be derived from `RETURNDATASIZE - 96`.
this is true, but my concern is if additional return values need to be added in the future, they would need to be appended at the end and `RETURNDATASIZE - 96` will no longer be accurate

**lightclient** 14:12
> And you should probably carve out a spot in the EIP to specify how much the base gas for a transaction like this is.
I've listed `INTRINSIC_COST` as a `TBD` constant, I'll need to do more research on this to come up with something accurate

**pipermerriam** 18:59
On the topic of *recursive* transaction types.  It would be ideal to allow "sponsored" transactions to the allowed transaction types in the "batch" transactions.... but this approach spirals out into very high complexity very quickly and probably is untennable.  So maybe we can do this from within the EVM itself via opcode/precompile.  Sponsored transactions give us a mechanism to initiate a transaction with separate message sender and gas payer.  I can't find the EIP, but I believe it was written by Nick Johnson which allows EOA accounts to execute the `txn.data` as the bytecode on their acccount.  If we had that, combined with another precompile that allowed for changing out `msg.sender` via a signed message then those three things combined with batch transactions give a set of tools to implement meta transactions in a manner that seems to cover all the things.

**pipermerriam** 19:00
I guess we don't specifically need the ability for EOA accounts to execute code since the calls could pass through a smart contract interface and achieve the same result.

**sky.cactus** 19:04
Rich Transactions I think is what the thing from Nick was called <@364458974906548225>.

**lightclient** 19:05
My main concern with Rich Transactions is that if gas becomes completely unobservable, it won't resolve the guarded subcall issue

**sky.cactus** 19:06
My current thinking is that maybe we should combine <@543900561460822016>'s EIP with 2711.  In the case of single-transaction batches, we would waste 1-2 bytes on the wrapping RLP array, but otherwise I don't think it adds any significant overhead/complexity.

**sky.cactus** 19:06
What is the "guarded subcall issue"?

**lightclient** 19:06
e.g. the inner tx of a meta-tx is atomic with it's payment

**lightclient** 19:06
within a single tx

**sky.cactus** 19:07
In the case where SENDER == GAS_PAYER, requiring the GAS_PAYER will add ~65 bytes, which is unfortunate.

**sky.cactus** 19:08
Maybe 2711 should just include an inner array for batching, and then we can have a separate EIP for transaction type 3 that does batches without a separate GAS_PAYER?

**lightclient** 19:09
i'm wondering if we can define in 2718 two categories of txs: base txs and wrapper txs

**lightclient** 19:09
where a base tx can be transacted with on its own and wrapper txs can wrap base txs

**sky.cactus** 19:10
Sponsored Transactions and Batch Transactions are both wrappers, and there is benefit to one wrapping the other, so we would need to support wrappers wrapping wrappers.

**lightclient** 19:11
that's true

**sky.cactus** 19:11
And batch transactions as currently authored has a single top-level signature, which doesn't align well with the idea of wrapped transactions in the same way that sponsored transactions do (in sponsored transactions, the child is signed separate from the wrapper).

**lightclient** 19:13
at the most basic level, a sponsored transaction is just any valid tx + a sponsor's signature -- so in that sense, a tx package could be sponsored very easily by just appending a sponsor's sig

**sky.cactus** 19:14
Yeah, but I don't think that maps well to your current proposal for batch transactions.

**sky.cactus** 19:14
Your batch transaction proposal has a single outer signature, and the inner transactions are not fully valid on their own.

**sky.cactus** 19:15
Also, you have to deal with the fact that the inner transactions need to *not* be executable on their own, else someone could mine them without the wrapping that one might desire.

**lightclient** 19:15
the tx package is valid and therefore to become sponsored it would just need a sponsor's signature appended

**lightclient** 19:16
> Also, you have to deal with the fact that the inner transactions need to *not* be executable on their own, else someone could mine them without the wrapping that one might desire
agreed

**sky.cactus** 19:16
All in all, I tentatively agree with <@364458974906548225> that automagic wrapping of transactions with other transactions is *likely* to be a big can of worms.

**sky.cactus** 19:17
It is possible we could solve for it, and maybe even without *too* much added complexity, but my gut at the moment is cautioning me away from over-engineering this when I could just throw an array on 2711.

**lightclient** 19:18
yes, we definitely need to avoid over engineering

**sky.cactus** 19:18
```
[1, [2, [nonce, to, value, data, chainId, senderV, senderR, senderS, ...], gasLimit, gasPrice, gasPayerV, gasPayerR, gasPayerS]]
```

**sky.cactus** 19:19
Where `...` is any number of `nonce, to, value, data, chainId, senderV, senderR, senderS`.

**sky.cactus** 19:20
Where each inner transaction signature is `[1, 2, nonce, to, value, data, chainId]`.

**lightclient** 19:21
my concern is that next we're going to have a eip that specifies a new 2718 tx type replacing https://github.com/ethereum/EIPs/blob/af982f1470624791da334b09d3e4f2e4de5e1265/EIPS/eip-1681.md and now we need to figure out how to reconcile that

**sky.cactus** 19:22
We could add `valid-until` to 2711 transactions.

**sky.cactus** 19:22
Optional values only cost 1 byte if you use `0` as a sentinel.

**lightclient** 19:23
sure, we could add everything to 2711 but eventually it needs to be shipped and then how do we introduce features? we'll run into the same issues we face today

**sky.cactus** 19:24
A new transaction type presumably.

**lightclient** 19:24
i don't want this to be a blocker because obviously these things are immensely valuable, but i think this is a hard problem and we should at least take a crack at it before following the path of least resistance

**sky.cactus** 19:24
Though, it sounds like 1681 is trying to solve for account cleanup, which *requires* that legacy transactions stop working at some point.  That is a much harder sell.

**sky.cactus** 19:25
I'll take a stab at the easy path tomorrow and just add a `valid-until` field and an batch-form to 2711.

**sky.cactus** 19:26
If someone is able to come up with a clean solution to arbitrary transaction nesting I can pull some of that stuff out and reduce 2711 to just the GAS_PAYER wrapper.

**lightclient** 19:30
i'm not sure if this is what you're proposing <@!301186049323958275>, or if this is another solution, but new transaction types could simply define all permutations of existing transactions that make sense. (e.g. sponsored txs is a base unit as defined, tx packages defines base tx type + all variations of sponsored type, valid-util txs defines base tx type + all sponsored tx variations + tx package variations)

**lightclient** 19:31
this is much more verbose, but it certainly avoids opening the recursive can of worms

**sky.cactus** 19:35
I think that is essentially what I'm proposing.  2711 would be a feature superset of all the known things we want in transactions.  Separate gas payer, batches, valid-until, etc.

**lightclient** 19:36
will there continue to be a base 2711 transaction that is simply a sponsored tx, or will there be optional fields like valid until?

**sky.cactus** 19:36
Currently it has subtypes of its own, and we may end up with a bunch of them (since they are free after the first).

**sky.cactus** 19:37
My personal preference is for optional fields rather than a hundred subtypes with all of the various iterations, but I could be argued out of that.

**lightclient** 19:37
i don't have a strong preference either way

**sky.cactus** 19:37
Also, 1681 is trying to make valid-until required, so I feel like having the spot for it on every transaction is good for working toward that goal, rather than against it.

**sky.cactus** 19:38
And for batches, my preference is to just always have an array, and sometimes it is an array of one.

**sky.cactus** 19:38
That one is a bit harder of a sell though and I could be talked out of it.

**sky.cactus** 19:39
My current thought is that if you are batching, the gas payer sets gasLimit and gasPrice.

**sky.cactus** 19:39
There may be a place for child transactions to set `gasLimit`... but not `gasPrice` IMO.

**pipermerriam** 19:45
Here's the "Rich Transaction" eip: https://github.com/Arachnid/EIPs/blob/richtx/EIPS/EIP-draft-rich-transactions.md  (thanks for the keyword hint)

**_drinkcoffee** 23:53
In the Eth1.x call, there was a discussion about cross-contraction function calls that supply a limited amount of gas. The static code analysis code I have developed for the Function Selector / Id analysis for code merklization might be able to be re-used to work out which contracts do these calls, and of those, which supply static amounts of gas. Does that sound useful?


### 2020-06-18

**pipermerriam** 00:00
<@!636680106630316033> yes, if you're able to run that analysis I think it would be very valuable data to have.

**_drinkcoffee** 00:37
OK. Once I have got the Code Merklization talk and associated data done, I will aim to do that analysis - probably next Wednesday / Thursday

**sky.cactus** 04:16
Should we try to support batching of transactions from multiple users?  This feels like something that has potential to be exploited by relayers so I wonder if we should only support batches from a single signer?

**sky.cactus** 05:23
2711 is turning into basically Transaction v2, which I don't think is unreasonable.  It supports batch transactions, expiring transactions, and sponsored transactions (and any combination of those).

**sky.cactus** 06:30
I have included support for batch transactions in 2711, along with expiring transactions.  However, I did **not** include support for making return value of previous transactions available to subsequent transactions.  My current thinking is that we could generalize the `RETURNDATA*` changes <@543900561460822016> proposed in 2733 such that they apply to any transaction type that does matching, not limited to 2711 style batches.

**sky.cactus** 06:31
How would you feel <@543900561460822016> about adapting 2733 such that it doesn't define a new transaction type, but instead just defines what `RETURNDATASIZE` and `RETURNDATACOPY` do when a transaction is part of a batch of any kind?

**lightclient** 15:49
1. Curious if you've come up with any hypothetical attacks for a package with txs from multiple users that a relayer might be able to execute. My main concern with allow txs from multiple users is that cost for validation would increase linearly with the number of different sigs to verify. Which I generally hope to avoid. There are probably some tricks we can do to make it better though.
2. With 2711 becoming tx v2, is there a concern that by no longer being a minimal addition it will be much harder to gain support?
3. I'm happy to adapt 2733, that makes sense if we don't go down the path of recursive txs

**sky.cactus** 15:52
Re: attacks.  It depends on exactly how it is implemented, but in theory it allows relayers to execute guaranteed sandwich attacks.  This isn't huge, since sandwich attacks are already possible by miners, but it is one example.

**sky.cactus** 15:53
> With 2711 becoming tx v2, is there a concern that by no longer being a minimal addition it will be much harder to gain support?
Possibly, though I would like to wait and see if anyone pushes back against transaction v2 strategy first because given the options currently available, it is my favorite.  🙂

**pipermerriam** 19:14
Random thought. Can we model this new approach to transactions such that all formats can have a set of reduction rules applied to them which would map them down to some base format that we can reason about more simply. Then each new format can be more easily reasoned about by reducing it to the base format, and if the reduction rules are deterministic then we only have to reason about the base format when evaluating most security issues. Base format would be something like

sender, nonce, gas payer, value, gas limit, gas price, data

**lightclient** 19:17
That seems like a reasonable way to think about it. Then we would need to define a strict grammar which allows for certain fields to be defined at higher levels of the tx


### 2020-06-19

**sky.cactus** 02:00
<@364458974906548225> I'm open to someone figuring out a way to define transactions such that they are reducible, though I suspect that such a solution will likely constrain what we can do.

**sky.cactus** 02:01
For example, in 2711, there is one nonce for the whole payload despite the payload including two signers and `n` transactions.

**sky.cactus** 02:02
Also, maybe in the future there will be a transaction type that doesn't have a nonce at all!


### 2020-06-22

**sky.cactus** 01:45
I'm pretty happy with the general state of 2718 and 2711 at the moment.  If I don't hear any significant feedback by about next week I propose we push both toward the core devs in an all core devs call.  Anyone want to volunteer to champion either or both in a core devs call (I can never make the calls).

**lightclient** 12:39
I can champion them in ACD

**abdel.stark** 15:41
<@!301186049323958275>  Do we want a transition period for 2718 where we accept both legacy and typed transactions ? Like we have in 1559

**abdel.stark** 15:41
It is a breaking change for wallet and client implementers so maybe it would help to have a smooth transition

**lightclient** 15:42
I believe the idea is that nodes can convert legacy txs to type 0 txs, where type 0 txs have the same hashing procedure as the legacy ones

**lightclient** 15:42
this will avoid breaking wallets

**abdel.stark** 15:43
So we don't include the transaction type in the signature if type == 0 ?

**abdel.stark** 15:43
Ok that makes sense. Thank you

**abdel.stark** 15:44
It seems 2718 would be super helpful if we don't want to bundle EIP 1559 and the escalator

**abdel.stark** 15:44
Should EIP 1559 and escalator require 2718 ?

**abdel.stark** 15:46
We could have type 1 = EIP 1559 alone, type 2 = Escalator alone, type 3 = EIP 1559 + escalator

**abdel.stark** 15:46
Don't know if it brings too much complexity though

**abdel.stark** 15:47
Still better than guessing the type with different RLP decoding IMO

**lightclient** 15:47
I don't have enough context on the discussion around the escalator, but yes I think that 2718 will make things like that much easier

**abdel.stark** 15:47
Will raise this in the <#692078615269212180>

**lightclient** 15:47
i have asked to discuss 2718 at the next 1559 implementers call

**lightclient** 15:48
but any feedback in the meantime would be great

**abdel.stark** 15:48
Oh yeah i saw in the agenda


### 2020-06-23

**sky.cactus** 00:18
<@574864862338088960> As <@543900561460822016> indicated, the signature for type 0 transactions doesn't include the transaction type for backward compatibility reasons.  While only 2718 transactions will be valid in blocks and over devp2p after fork block, JSON-RPC and signing tools don't have to immediately update since the signature is the same as legacy transactions.

**sky.cactus** 00:19
Clients *will* have to do a one-time reformatting of all transactions in the pending pool on fork block, hopefully that is something that is quick enough that it can be done in under 15 seconds (I don't see why it wouldn't be).

**abdel.stark** 06:57
<@!301186049323958275> Thanks for the clarification. Indeed it seems reasonable to do this one time reformatting in under 15 seconds.


### 2020-06-24

**lightclient** 20:01
tldr from eip-1559 call: general consensus seems to be that eip-2718 makes sense to bundle w/ 1559. Their main concern is its potential to delay 1559. So as long as we can get 2718 accepted and scheduled for a hard fork before or inline with 1559 it should work out

**lightclient** 20:05
I'll introduce 2718 this week at ACD and will update with their initial thoughts

**lightclient** 20:06
i'd also like to know if anyone knows how eip-232 was received and why it was never accepted, as it is very similar to 2718


### 2020-06-25

**sky.cactus** 01:02
It was never actually introduced as an EIP.

**sky.cactus** 01:02
It was just a proposal for an EIP.  Didn't even make it to draft.

**sky.cactus** 01:03
This is an incredibly common thing, usually it means the idea has no champion.

**sky.cactus** 01:04
For example, I have an idea for an EIP from a couple years ago that I still think is a good idea and has received generally positive feedback, but I he never gotten around to pushing it through so it still sits as an issue with no formal EIP.


### 2020-06-29

**lightclient** 13:50
> The signature would be the same, but the EIP doesn't currently talk about the hash.
> Long term, my preference would be that the hashes for all transaction types is the same, which is hash of the 2718 transaction (which would include the wrapped bytes).
> I dislike the idea of being stuck with two mechanisms for hashing transactions in all clients forever just because of a transient problem that dapps may face during the transition.

<@!301186049323958275> given that the signature of type 0 is the same, the legacy hashing scheme will already have to implemented in order to verify the sig. So we're going to have two hashing schemes regardless. So imo changing the hashing format for tx type 0 seems to add undue complexity to the implementation, when we could just deprecate it at a later point if we want to have greater consistency among tx types

**sky.cactus** 14:24
> given that the signature of type 0 is the same, the legacy hashing scheme will already have to implemented in order to verify the sig
I don't believe this is true.

**sky.cactus** 14:24
The hash that is signed is not the hash of the signed transaction.

**lightclient** 14:25
ah i see

**lightclient** 14:26
that's a good point

**sky.cactus** 14:27
Having two hashes for one transaction for a short period of time has high complexity, but it is complexity that can be deleted in short order, while having only the legacy hash has low complexity, but that complexity has to live forever.

**sky.cactus** 14:28
I tend to prefer high complexity that can go away (doesn't accumulate technical debt) over low complexity that sits forever (accumulated technical debt).

**lightclient** 14:28
why can the type 0 tx not simply be deprecated?

**lightclient** 14:28
if we treat the payload exactly as a legacy tx, this code is already implemented

**sky.cactus** 14:29
You mean discourage people from using type 0 transactions *ever* and then in some future hard fork fully drop support for them?

**sky.cactus** 14:29
Type 0 transactions are a tad smaller on the wire than equivalent type 1 transactions, though not by much.

**sky.cactus** 14:29
And I'm not sure if that warrants keeping them around.

**lightclient** 14:33
i believe the code required to redirect the `.Hash()` function of tx type 0 to the legacy `.Hash()` function is very small

**lightclient** 14:37
```go
func (*tx TransactionType) Hash() common.Hash {
  if tx.ty == 0 {
    var legacyTx types.Transaction
    rlp.DecodeBytes(tx.payload, &legacyTx)
    return legacyTx.Hash()
  } else {
    // standard hashing
  }
}
```

**lightclient** 14:44
> I tend to prefer high complexity that can go away
Definitely agree, but the question is when could the old map of hashes go away? When do people stop referring to a tx? Etherscan never stops referring to txs by their hashes, so they'd need to run a migration to update the hashes from this fork. The complexity seems much higher than the technical debt that must be maintained

**sky.cactus** 14:49
In the transient 2-hash transaction model, there would be a finite and well bounded set of transactions that would need to be double keyed.

**sky.cactus** 14:50
Any transaction submitted to the chain *after* fork block would only have the new hash, and any transaction mined prior to the fork block would only have the old hash.

**sky.cactus** 14:50
Only transactions that were submitted prior to the fork and mined after the fork would need to be dual-hashed.

**sky.cactus** 14:51
And they would only need to be dual-hashed for as long as we think it is reasonable for people to still have them in memory from when they were in the pending pool.

**lightclient** 14:53
curious to hear other's thoughts, but imo its an awful lot of additional complexity that can be avoided with an extra 3-4 lines of code

**sky.cactus** 14:56
Technical debt is often made up of a whole lot of instances of 3-4 lines of code.  🙂


### 2020-07-04

**sky.cactus** 02:04
2711 and 2718 seem to be pretty stale.  We got a bit of feedback from <@!211091239112671234> on hashing which has since been added to the EIP.  I would like to move both forward and I believe the next step is bringing them both up with the All Core Devs to get general acceptance.

**sky.cactus** 02:04
Since I can't make All Core Dev calls, does anyone want to champion that?

**pipermerriam** 02:30
I can't take on championing them but I'm happy to play support for anyone who does.

**madeof_tin7509** 02:37
This next week is going to be primarily a continuation of the discussion on client diversity.

**madeof_tin7509** 02:38
But we could to have you on to discuss both things <@364458974906548225>

**sky.cactus** 02:40
<@!187490121698770945> Is there another way to get "general EIP inclusion consensus" from Core Devs other than the call?  I feel like there are some topics that don't necessarily need a *discussion*, they just need each of the core dev teams to take a look and see if they are for or against a proposal.

**madeof_tin7509** 16:15
The core dev call is the way. At least for things to move forward in an official capacity. Reaching out to the clients individually can get a lot of the same feedback. Asynchronous participation from clients is something that is requested, but we don’t have a good way record those kind of interactions.

**madeof_tin7509** 16:16
As we separate the EIP standardization track and the network upgrade track this should become easier.


### 2020-07-06

**lightclient** 14:16
I'm happy to continue championing them


### 2020-07-09

**pipermerriam** 17:17
Sanity check: [EIP-2718](https://eips.ethereum.org/EIPS/eip-2718) is not a consensus change and does not require a hard fork.  We could codify it into the protocol via an upgrade to the DevP2P ETH protocol via `eth/66` or whatever comes next and it could be rolled out as soon as the EIP is accepted.  We will want a separate EIP to specify the updated messages for the `ETH` and  `LES` protocols.

**pipermerriam** 17:19
After which there should still probably be updates to the JSON-RPC spec to support the new format in the places where transactions are found.

**lightclient** 17:20
currently, EIP-2718 specifies that the actual tx serialization in blocks will be converted to the new form and legacy txs will no longer be valid

**sky.cactus** 17:21
That is 2711 that does that technically.

**pipermerriam** 17:22
Maybe the core point is that we need to update the spec for the DevP2P protocol so that it is explicit what the new message formats are at that layer.  This could be bundled into EIP-2718 which might make the most sense, or it could be a separate EIP.

**sky.cactus** 17:22
<@364458974906548225> I am not familiar with devp2p, is there more to that then just defining what the byte array looks like?

**lightclient** 17:23
> That is 2711 that does that technically.
you're saying 2711 is when the change of serialization occurs in blocks?

**sky.cactus** 17:23
The output of 2712 is a byte array (rlp encoded blah blah), does devp2p care about the contents beyond that?

**pipermerriam** 17:23
Here's a version of the devp2p eth protocol spec: https://github.com/ethereum/devp2p/blob/master/caps/eth.md 

I'm not sure that is canonical or up-to-date, but you can see that there are messages which have the old format embedded.

**sky.cactus** 17:24
<@543900561460822016> Yes, though thinking harder on it both 2711 and 2718 do that.

**sky.cactus** 17:24
Oops, I got my numbers backward!

**sky.cactus** 17:25
Sorry, so 2718 defines part of how a transaction is encoded, and 2711 defines a bit more.

**sky.cactus** 17:26
<@364458974906548225> I don't think any additional wording is necessary in the EIP for the devp2p spec?

**sky.cactus** 17:26
Do you feel something in particular is missing?  It looks like devp2p just says, "rlp encoded transaction goes here" more or less.

**lightclient** 17:27
as written, i suppose 2718 could be implemented w/o a hard fork if the block hash is calculated with legacy txs and then transformed to 2718 txs to propagate over devp2p, correct?

**sky.cactus** 17:27
I do think we should version devp2p for this, and update those docs, but that would be it.

**sky.cactus** 17:28
> as written, i suppose 2718 could be implemented w/o a hard fork if the block hash is calculated with legacy txs and then transformed to 2718 txs to propagate over devp2p, correct?
I'm not a fan of this.  One of the things I would like to achieve with 2718 is not having legacy code lying around forever afterwards if at all possible.

**lightclient** 17:28
also not a fan, seems much more complex

**pipermerriam** 17:30
Yeah, agreed, as I was writing this I came to the same conclusion, I think we probably want both, FORK_BLOCK_NUMBER and explicit specs for a new DevP2P versions of the `ETH` and `LES` protocol messages that document their message formats.

**sky.cactus** 17:32
Where can one learn about the LES protocol?

**pipermerriam** 17:32
Thought I'm still puzzling over what FORK_BLOCK does for us.. we can't invalidate existing DevP2P protocol versions so the old format will still be used at the networking level for older clients.  I can't find a use for FORK_BLOCK.....

**pipermerriam** 17:32
https://github.com/ethereum/devp2p/blob/master/caps/les.md might be mostly up-to-date

**sky.cactus** 17:32
Why can't old versions be deprecated?

**pipermerriam** 17:33
They can be deprecated, but we can't force them to stop existing,  each client can choose to stop supporting them

**sky.cactus** 17:33
I would like to dig into what that means, but my time is limited so I'll drop it for now.  :)

**sky.cactus** 17:34
Currently, the ETH devp2p protocol doesn't actually specify what a transaction is:
> The items in the list are transactions in the format described in the main Ethereum specification.

**pipermerriam** 17:34
Oh, I know where `FORK_BLOCK` comes into play.  The `Header.transactions_root`

**sky.cactus** 17:34
So by updating how a transaction is defined in the Ethereum specification, we get devp2p for free.

**sky.cactus** 17:34
Well, technically not the transaction root, but the state root.

**pipermerriam** 17:34
That field is dependent on the RLP encoded transaction.  So after FORK_BLOCK_NUMBER that field would need to be computed using the new RLP format.

**sky.cactus** 17:35
Eh, depending on implementation, you may be able to calculate transaction root without any client changes. It is the state root that you cannot calculate without a client update.

**sky.cactus** 17:36
Since the transaction root only depends on the transaction hashes and encoded bytes I believe?

**sky.cactus** 17:36
And so a client may treat transactions received as opaque bytes (never rlp decoding them) to calculate the transaction root.

**sky.cactus** 17:36
However, to calculate the state root you have to decode and interpret every transaction, so you can execute them all.

**sky.cactus** 17:37
(someone should verify my assumption about transaction root)

**pipermerriam** 17:38
It isn't the hashes.  It's the actual RLP encoded full transaction.

**pipermerriam** 17:40
So we do have to update the spec for how `Header.transactions_root` is computed.

**pipermerriam** 17:40
(sorry I didn't grok this before, trying to play catchup now before ACD tomorrow)

**sky.cactus** 17:40
I don't believe so.

**pipermerriam** 17:41
But we can roll out the DevP2P changes prior to the fork block, and anyone stuck on older versions of the devp2p protocol will just have to do the transformation to the new format locally.

**sky.cactus** 17:42
Imagine you receive a transaction over devp2p (either as part of a block or as part of a transaction broadcast).  You don't decode it, you just treat it as an opaque byte array.  Without ever trying to decode the transaction, you can validate the transaction root.

**sky.cactus** 17:42
The state root on the other hand *does* require you to decode and understand the transaction.

**lightclient** 17:42
```
transactionsRoot: The Keccak 256-bit hash of the
root node of the trie structure populated with each
transaction in the transactions list portion of the
block
```
(from yellow paper)

**sky.cactus** 17:44
Since the state root requires decoding and understanding the transaction, the above debate is a bit pedantic/academic, I'm mainly engaging to ensure we are all on the same page/talking about the same thing.

**pipermerriam** 17:44
All I'm saying is that it would be good to be explicit in the spec about the places this change effects.  I agree that the current spec does implicitely specify this to some degree by declaring that the old RLP encoding is invalid.

We will also need some new tests for `ethereum/tests` to cover the  `Header.transactions_root` .

**pipermerriam** 17:45
(sorry for any confusion here, I'm figuring this out as I go)

**sky.cactus** 17:45
Yeah, new tests will be necessary, and old tests will need to start failing after a particular block number (I don't know if existing infrastructure supports that kind of test logic or not).

**pipermerriam** 17:46
I believe those two tests would effectively be the same, demonstrating that the header is computed using the new format should be sufficient.

**sky.cactus** 17:46
The fact that clients don't have to upgrade devp2p is news to me, but I think we can ignore it since devp2p doesn't actually define transactions at all.

**sky.cactus** 17:47
> I believe those two tests would effectively be the same, demonstrating that the header is computed using the new format should be sufficient.
I don't believe this is true.  Definitely not for transaction root (again, pedantic) but even for state root I think it is important to show that you cannot compute a new state root given a legacy style transaction.

**sky.cactus** 17:48
Meaning, if someone tries to include `rlp([nonce, ...])` in a block after fork, block production should fail rather than produce a block.

**sky.cactus** 17:49
Similarly, if someone sends a block with a transaction root that points at a transaction in legacy format, block validation should fail.

**pipermerriam** 17:50
I'm going to concede that we are saying close-enough to the same things here.  I'll review the spec and collect nodes on what specifically I think needs to be clarified, changed, (if anything).

**sky.cactus** 17:53
If you do think we need to make changes to the EIP for clarity and whatnot definitely let me know!  After this conversation I don't *think* changes are necessary (I need to look at LES still though), other than adding tests.

**sky.cactus** 17:53
I was mostly waiting on tests until there was some _very basic_ buy in from core devs that this is an avenue we want to pursue.

**sky.cactus** 17:55
Looking at LES I don't think any changes are necessary there either, though the docs are a tad less clear than devp2p and I may be making some incorrect assumptions.


### 2020-07-10

**sky.cactus** 09:00
So, on the topic of 2718, do receipts change at all?

**sky.cactus** 09:00
If not, then what about 2711?

**sky.cactus** 09:01
In 2711, we introduce batch transactions with a single gas payer.  There will be a single transaction hash for the whole thing, so that leads us to believe that means there will be a single receipt for the whole thing.

**sky.cactus** 09:01
However, there may be multiple transactions that are part of that receipt, each of which can succeed/fail independently.

**sky.cactus** 09:02
We could assert that batch transactions must all succeed, or all fail as part of 2711, which lets us get away with a single status code.

**sky.cactus** 09:02
Another option would be to have the status code field be a uint256, where each bit represents the success of an inner transaction in the batch (putting a limit of 256 transactions per batch).

**sky.cactus** 09:27
Transaction receipts also currently have a `from`, `to`, `contractAddress` in them, as well as a `logs` array.  `from` and `to` will need to be changed to something else or removed I think.  We could put the gas payer in for `from` in theory, and technically we don't need to separate out the logs by sub-transaction (can just have one big logs array for all nested transactions).

**sky.cactus** 09:27
This is making me wonder if we should version transaction receipts as well?

**sky.cactus** 09:28
A more useful transaction receipt would have something like `childReceipts` which contains an array of sub-receipts where each sub-receipt had a from, to, contractAddress, status field in it.

**sky.cactus** 09:29
If we do version transaction receipts, it feels like we should do it in 2711 so that receipt types align with transaction types, so each transaction type would define both the transaction payload and the transaction receipt types.

**pipermerriam** 15:50
To mirror what was discussed briefly on the call.  We need to decide whether:

1. We keep the current transaction format used in the current DevP2P protocols unchanged, which results in the inability to propogate new transaction types beyond `TransactionType == 0` back to the older protocol versions.
    - This would effectively deprecate all of the protocol versions prior to the first one supporting the new format, kicking all of those nodes out of the network since they would be unable to follow the chain without updating (which is already the case with hard forks...)
2. Propogate the change to RLP transaction format to the old protocol versions which is a backwards incompatible change which will result in both:
    - old outdated clients sending network messages which would be considered invalid
    - old outdated clients receiving messages that they will fail to decode because they use the new format.

**sky.cactus** 16:09
What is the situation where you have a client that is up-to-date on forks but running an old devp2p version?

**pipermerriam** 16:11
Today you can be up-to-date on forks but the client may only support up to ETH/63 (this is common today I believe).

I *think* there might be some ?miners? that use ?ETH/62? to avoid having to support `GetNodeData`.

**pipermerriam** 16:12
This *might* be the first EIP that would end up coupling the consensus protocol with the networking protocol versions.

**sky.cactus** 16:12
According to the devp2p docs page you sent me, the transaction format isn't actually part of devp2p.  That being said, I can imagine that a client who receives a valid devp2p message with contents it doesn't understand would disconnect the sender.

**sky.cactus** 16:13
There was a change to transaction receipts a while back, how was that handled?

**sky.cactus** 16:13
New clients would be shipping receipts over the wire that would not match the receipt format expected by older clients.

**pipermerriam** 16:14
> There was a change to transaction receipts a while back, how was that handled?
The original receipt had a `state_root` field that became obsolete many forks ago.  The field was re-used for the new `status` field.

**pipermerriam** 16:14
So the RLP encoding didn't change, only the way that clients interpreted that field.

**sky.cactus** 16:15
Is it inconsequential/pedantic to argue that devp2p treats transactions as opaque bytes?

**sky.cactus** 16:15
If it is I'll stop bringing it up.  :)

**pipermerriam** 16:15
I think it is typical for clients to have an RLP "schema" of sorts associated with each devp2p message, so they aren't opaque bytes because they have to be decoded in order to actually do anything with the data (as well as to validate the response)

**sky.cactus** 16:16
The transport doesn't actually care, but as soon as you crack open the payload you need to be up to date to actually decode.

**pipermerriam** 16:17
So yes, we absolutely could backport the RLP schema to the previous protocol versions if that is deemed acceptable which is entirely possible.

**sky.cactus** 16:17
So in your view, devp2p is not just a transport layer, it is transport + protocol?

**sky.cactus** 16:20
My first vote is to keep devp2p spec opaque to the payload.  When you negotiate devp2p versioning, you can send new transactions over any version of the transport.  It is up to clients to decide how to handle the receipt of transaction payloads they don't understand.

**sky.cactus** 16:21
Same clients may decide to just drop transactions they don't understand, for example.

**sky.cactus** 16:21
Or they may decide to blacklist the sender.

**sky.cactus** 16:21
I think this is option (2) of what you proposed.

**sky.cactus** 16:23
That being said, I'm not against bumping devp2p and saying that if you want to participate in Ethereum, you have to follow latest devp2p protocol.  It just seems unnecessary to me at the moment to dictate that behavior to clients.

**sky.cactus** 16:23
That being said, maybe clients are looking for an excuse to delete a bunch of code (legacy devp2p support)?

**pipermerriam** 16:32
I'm really "ok" with this going either way.  I think that backporting the new format into the old protocol versions is probably the right way to go foregoing a good argument against it which I'm not currently finding but will continue to look for.

**pipermerriam** 16:33
Here is a place in the spec where the transaction RLP format is codified into the DevP2P ETH protocol: https://github.com/ethereum/devp2p/blob/master/caps/eth.md#transactions-0x02

**pipermerriam** 16:33
Admittedly, it is very loosely specified there, only in the small code-block and would be easy to change.

**sky.cactus** 17:19
<@364458974906548225> From that link:
> The items in the list are transactions in the format described in the main Ethereum specification.

**sky.cactus** 17:19
Given that the Ethereum specification is an unversioned living document, that means that the transaction payload can change over time without versioning devp2p (pedantically).

**lightclient** 17:50
AFAICT, in geth transactions are treated as opaque data blobs until the protocol deserializes them here: https://github.com/ethereum/go-ethereum/blob/b8dd0890b3dbc5d3c1b71a0f5de026b46993a851/eth/handler.go#L790


### 2020-07-17

**lightclient** 18:09
FYI, I won't be able to make it to ACD next week. Not sure if anyone wants to take my place to ask for any additional feedback on 2711 and 2718. <@!187490121698770945> do you know what are the next steps to move these to EFI (or at least move 2718 to EFI since it was first introduced in the ACD call over a month ago)?

**madeof_tin7509** 23:03
Usually we have longer discussions in the call, but the last few have been very different.

**madeof_tin7509** 23:04
I can ask for it to be moved, but if questions come up I won't be able to address them. I am certainly happy to ask however.


### 2020-07-18

**sky.cactus** 05:08
There is still an open question on how we deal with receipts.  https://discordapp.com/channels/595666850260713488/718596092828057631/731072389923733574

**sky.cactus** 05:08
I should probably move that discussion to the discussion thread for better visibility.


### 2020-07-25

**pipermerriam** 00:28
<@301186049323958275> curious about the receipt discussion. Link not working for me (at least on mobile)

**sky.cactus** 01:17
<@364458974906548225> you can check out the ddscussion-to link from the EIP, I essentially posted the same thing there.

**sky.cactus** 01:17
I also made a call and added receipt handling to the EIP since then.

**sky.cactus** 01:50
Thanks for being a champion on the ACD call by the way.  I'm glad we were able to get this to EFI.


### 2020-07-27

**pipermerriam** 22:08
NP, I'll make sure I've re-digested the EIP before the next call so that if needed I can better answer any concerns people have.  Thanks for continuing to keep this in focus.


### 2020-08-23

**afdudley** 20:42
has anyone looked at making gastoken a part of the protocol?

**lightclient** 21:34
<@!332923501079953409> what would be the advantage of it being part of the protocol? EOAs could use the gas refunds directly without going through a proxy contract?

**sky.cactus** 22:28
<@332923501079953409> We don't actually want gas tokens, they aren't particularly healthy as they add for garbage to the chain with no benefits to the network itself.

**sky.cactus** 22:28
We can't stop them without getting rid of refunds though.

**afdudley** 22:29
> <@!332923501079953409> what would be the advantage of it being part of the protocol? EOAs could use the gas refunds directly without going through a proxy contract?
<@!543900561460822016> Basically, yes.

**afdudley** 22:29
> <@!332923501079953409> We don't actually want gas tokens, they aren't particularly healthy as they add for age to the chain with no benefits to the network itself.
<@!301186049323958275> "add age" what does this mean?

I think gastoken is horrible for the chain, but what is being done to fix the issues? if we aren't going to remove the need for gastoken then we should make it first class, IMO.

**sky.cactus** 22:30
(typo)

**afdudley** 22:30
Yes, if it was in the protocol we could cleanup the garbage, is my shoot from the hip thinking.

**sky.cactus** 22:31
What we *want* is for people to move real transactions/load to off-peak, not for people to show up during off-peak and buy peak credits.

**sky.cactus** 22:32
The electricity company, for example, isn't going to let you pay for electricity in the middle of the night (at night prices) that is then delivered in the middle of the day (when they have shortages).

**afdudley** 22:32
That's true, and basically my point.

**afdudley** 22:33
we should probably make it easier for users to actually shift the load.

**sky.cactus** 22:33
I often have load that I wouldn't mind shifting to off peak, but gas price volatility is such that it is really hard to predict that.

**sky.cactus** 22:34
Also, if you don't have your own node, low price transactions get pushed from pending queue.

**sky.cactus** 22:34
Escalator gas pricing could help with this?

**sky.cactus** 22:35
Set an escalator that escalates slowly over 2 days, giving you high guarantee that you'll get in eventually, but let's you low-ball the gas price.

**afdudley** 23:02
yeah, i mean... this stuff is fairly predictable in terms of "foreseeable problems"

**afdudley** 23:03
and the tooling to fix this should really be done at the wallet level, but there are all sorts of problems there. It's actually kinda insane that The EF funded wallet development at one point and then stopped.


### 2020-11-01

**samwilsn** 15:38
I threw together a precompile based approach to sponsored transactions over here: https://eips.ethereum.org/EIPS/eip-3074

Anyone know why the anydot folks stopped pursuing their opcode based approach?

**evanvanness** 17:44
I sent this to Patrick McCorry, he sent back:

**evanvanness** 17:44
We think its still a good solution, but for any.sender we no longer relay meta-transactions via an intermediary relay contract. We just send it directly to the target contract.

**evanvanness** 17:44
We realized if we want to support rollups, then we have to avoid .call() as the gas costs are quadratic for the calldata passed through it.

**sky.cactus** 17:45
Quadratic?

**sky.cactus** 17:45
Pretty sure it is linear with number of frames you have to pass the calldata through.

**evanvanness** 18:24
his response:

**evanvanness** 18:24
so when you do a .call(), the memory allocation is quadratic. so for rollups, we were told for a full block the overhead of the .call() can be up to 30% of the gas cost
since so much calldata is being sent through the .call()


### 2020-11-02

**sky.cactus** 00:07
<@350513362423250945> that doesn't help... why does this person think the memory allocation is quadratic?

**lightclient** 00:46
<@!301186049323958275> this is the gas cost for memory expansion, note that it is quadratic in the size of the memory `a`
[attachment: 2020-11-01-1604277787_memory_gas.jpg]

**sky.cactus** 00:46
Where/when is that used?

**lightclient** 00:47
it's used in the cost formula each step of evm execution

**sky.cactus** 00:47
I mean what opcode(s) will result in that gas costing function being applied?

**lightclient** 00:47
`C_mem(u') - C_mem(u)`

**sky.cactus** 00:48
Page 26 in the worst paper ever written.  😖

**lightclient** 00:48
it is painful to read!

**lightclient** 00:49
any opcode that writes to uninitialized memory

**lightclient** 00:49
e.g. I believe if you mstore8 something to mem[1024] on the first step of execution, you would pay `C_mem(1024)` for it

**sky.cactus** 00:50
How does it determine whether memory size changed?  If I write a single word to memory address 0xffff, does that charge me for expanding memory from 0x0000 to 0xffff?

**sky.cactus** 00:50
Or will I only be charged for writing one word at 0xffff?

**lightclient** 00:51
yes i believe it charges you for the latter (expanding from 0x0 to 0xffff)

**sky.cactus** 00:51
Any idea what this means?
> Referencing a zero length range (e.g.  by attempting to pass it as the input range to a CALL) does not require memory to be extended to the beginning of the range.  μ′i is defined as this new maximum number of words of active memory; special-cases are given where these two are not equal.

**lightclient** 00:53
i'm guessing suppose your memory has been expanded to 0x1024 and you call revert(2048, 0) it will not charge memory expansion to 2048

**sky.cactus** 00:53
Also, it is only sort of quadratic.   😬 
> linear up to 724B of memoryused, after which it costs substantially more.

**sky.cactus** 00:54
Does each call frame get its own memory page?  I think it does, but I can't remember.

**lightclient** 00:54
yes

**sky.cactus** 00:54
Does that include internal calls in Solidity?

**sky.cactus** 00:55
I want to say that internal calls would share memory with their caller... but I have never actually tested.

**lightclient** 01:02
i'm not very familiar with solidity, but i don't believe EVM supports shared memory across *CALLs

**sky.cactus** 01:06
Solidity internal calls are just jumps.

**lightclient** 01:07
ahh gotcha

**sky.cactus** 01:07
I'm just not sure if they do some magic to get a new block of memory or not.

**sky.cactus** 01:08
I wonder if there is value in having an opcode that gives access to `tx.calldata`?

**sky.cactus** 01:08
It certainly seems like a huge waste and quite the pain for layer 2 transactions to have to copy that data through every call frame.

**sky.cactus** 01:09
Alternatively, perhaps two new opcodes: one to write to a shared memory space and another to read from that shared space.

**sky.cactus** 01:10
For layer 2 stuff and merkle proof stuff, tx.calldata would be ideal I think.  You could then pass a single word down to your callees indicating the offset in `tx.calldata` or the offset in shared memory they need to read to gain access to the data of interest to them.

**sky.cactus** 01:10
Advantage of `tx.calldata` is that you save from even having to do that first copy into memory.

**lightclient** 01:10
I'm not sure exposing `tx.calldata` would help though, as the `call` would still need be retrieving arguments from memory

**sky.cactus** 01:10
Yes, but only a single word (calldata offset).

**lightclient** 01:10
ohh you mean `tx.calldata` through every frame

**sky.cactus** 01:11
Meaning the 12th frame deep can reference the transaction's `data` member (effectively).

**sky.cactus** 01:11
Without having to copy it through all 12 call frames (which is massively wasteful).

**lightclient** 01:11
I see. Is this useful outside optimism's version of an ORU?

**sky.cactus** 01:12
I wrote a storage proof validator library a bit ago and sadly we had to tell people "you must process this in the first call frame because copying it between call frames is way too expensive).  This made the usability of the library quite terrible.

**sky.cactus** 01:12
This would be useful for most optimistic rollups.

**sky.cactus** 01:13
It also works toward the general goal of making contract wallets first class citizens in the ecosystem.  Right now, contract wallets wanting to participate in ORs will have at least one additional call frame.

**sky.cactus** 01:13
And contract wallets can't reasonably use the storage proof thing I mentioned above due to prohibitive gas costs.

**lightclient** 01:14
i believe abitrums fraud proofs are much smaller as they focus on the exact point where execution diverged, whereas OVM simply replays everything and checks the roots

**lightclient** 01:14
so the issue with the storage proof library is that passing the calldata further down in calls was very expensive?

**sky.cactus** 01:15
Mainnet storage proofs are *huge* (for Ethereum).

**sky.cactus** 01:16
Almost 7kb for a single proof that includes block header, account proof, and two storage slots.

**sky.cactus** 01:17
That all comes in as transaction calldata, and if you wanted to pass that along to another call frame for validation you would be paying for nearly 7kb of memory expansion.

**sky.cactus** 01:17
Which is frustrating because all you are doing is duplicating something that is already in memory, it is just that the EVM doesn't provide a mechanism for accessing it in deeper call frames.

**lightclient** 01:18
I like this idea, and it is a very simple change. Will have to think more if it can cause any problems

**sky.cactus** 01:20
My main concern is it potentially gives people one more way to differentiate between contract callers and EOA callers.

**sky.cactus** 01:21
I think both a shared memory space and access to tx.data are valuable though, in different contexts.  They both solve a similar problem but need different solutions depending on data source.

**sky.cactus** 01:22
🤔  Maybe the solution could be generalized to give access to any call frame's call data (including the first)?

**sky.cactus** 01:23
If call frame 5 generated and passed some big blob of data to call frame 6, call frame 6 could then make that calldata accessible to call frame 7 without having to copy it.

**sky.cactus** 01:23
Then we could have a single mechanism for making both call frame `1` calldata and call frame `n` calldata available to all descendent call frames by only passing one or two words down the stack.

**lightclient** 01:26
what about something like `CALLANDFORWARD`?

**sky.cactus** 01:27
It would be *nice* if we didn't need a new `CALL` opcode.  We would then also need `STATICCALLANDFORWARD` and `DELEGATECALLANDFORWARD`, and if we introduce other calling conventions we would need to duplicate for that as well.

**sky.cactus** 01:27
What is going through my head is an opcode that flags a certain range of calldata as `shared` and gets some identifier for looking that up from any call frame below the current in the stack.

**sky.cactus** 01:33
`SHARE offset1 length` would make this call frame's calldata from `offset1` until `offset1+length` available to every call frame down the stack.  It would return some `id` (unique for the entire callstack) that could be passed down the call stack.  There would be a second opcode for `READSHARED id offset2` which would read 32 bytes from `offset2` into the shared data (which means it would read 32 bytes from the original calldata at `offset1+offset2`).

**sky.cactus** 01:33
Modeled off of `MLOAD` and `CALLDATALOAD`, which read 32 byte chunks at a time.

**lightclient** 01:40
why not duplicate the functionality of the evm's memory to create a shared scratch pad and add a `SHARECALLDATA` function?

**sky.cactus** 01:41
I'm trying to avoid having to copy the calldata at all, which includes copying it from CALLDATA into the shared scratch pad.

**sky.cactus** 01:42
I suppose there could be an internal optimization where the copy is virtual, but I'm concerned that increases client complexity quite a bit (optimizations usually do).

**lightclient** 01:43
hmm, in that case why share certain parts of the calldata at all? why not have the entire tx.calldata always accessable (by a `TXDATALOAD` and a `TXDATACOPY`)?

**lightclient** 01:44
is it too difficult to encode in calldata where certain things are?

**sky.cactus** 01:44
My thinking was that one may not want to share all of the calldata, some portion may be "private".

**sky.cactus** 01:44
Also, it would be nice if this worked for any call frame, not only the first.

**lightclient** 01:45
yeah intuitively that makes sense, it's best to share the least amount of data to get the job done

**lightclient** 01:46
but given that everything onchain is public, i'm not sure it is that important

**lightclient** 01:46
can you think of an example where that might be an issue?

**sky.cactus** 01:46
Also, you would still need to pass along offsets in most cases, since you may have stuff in the calldata that the first call frame uses, and the descendent call frame will need to know where to look for *its* data (which may not be at the front).

**lightclient** 01:46
you'd need to do that for id's too though, right?

**sky.cactus** 01:47
The data privacy thing is more of just a defensive thing.  Needing to offset I think is a hard requirement for usability.  I believe if we solve the offset problem, we can also solve the privacy problem with essentially zero extra effort so might as well.

**lightclient** 01:48
i'm about to be afk for a while, but will continue thinking about this

**sky.cactus** 01:48
A call frame can specify a block of its calldata that it wants to share (or multiple non-contiguous blocks!) and it would only need to pass along a single ID to descendent call frames to give access to that block.  Block length would be available via `SHAREDLENGTH(id)` or something (like `CALLDATALENGTH`) so you don't need to pass that along.

**sky.cactus** 01:49
Also, the ids could likely be uint8 or uint16, which is nice that we don't need a full word for them.  You can then bit pack them to further save if you are passing along multiple of them.


### 2020-11-06

**0xraino** 16:58
Is this the right place to talk about EIP-2718?

**lightclient** 16:59
probably, not sure if there is better channel

**0xraino** 17:01
Ok, I'll go ahead then. I'm implementing it and just want to make sure that there are no fields expected to be common between legacy transactions and enveloped transactions. They're fully general and, after deserialization, aren't in principal required to have nonces, tos, froms, signatures, or anything like that.

**lightclient** 17:02
Yes, that is correct. However, I implemented the envelope to still assume those constructs as it was the least disruptive to the existing code base

**0xraino** 17:03
That could make sense, pay the refactoring cost later when some crazy exotic tx doesn't end up using them? 😅

**lightclient** 17:04
exactly 🙂

**sky.cactus** 17:42
1559 at least won't have gas price, it instead will have two others.  So pretty soon we are going to have something "crazy exotic".  😄

**sky.cactus** 17:42
2930 only adds a field though.

**0xraino** 17:50
Yeah, I'm going to try to refactor it so the data model reflects full generality.

**lightclient** 17:51
curious to see what you come up with!

**sky.cactus** 17:55
> Ok, I'll go ahead then. I'm implementing it and just want to make sure that there are no fields expected to be common between legacy transactions and enveloped transactions. They're fully general and, after deserialization, aren't in principal required to have nonces, tos, froms, signatures, or anything like that.
<@213672586264051717> All transactions will have a transaction type.  That is the only guaranteed piece of data across all of them.

**0xraino** 17:56
Oh yeah, I guess I could model the legacy tx as having a transaction type of `Frontier` internally even though their serialized rep doesn't have the byte

**sky.cactus** 18:03
https://eips.ethereum.org/EIPS/eip-2972
I don't know if it will make it in yet, but this is the hope for where legacy transactions end up.

**sky.cactus** 18:05
It would be type 0 or 1, assuming those values aren't taken by the time that EIP lands.


### 2020-11-16

**pipermerriam** 16:22
1️⃣ <@&688090867927482525>  2️⃣ <@&595684226221735986>  3️⃣<@&652918665943056397> 4️⃣<@&595683059651706974> 5️⃣<@&688101493978562687> Assuming we were to go with SSZ in 2718 for transaction and receipt encoding:  Would you plan to use an existing implementation or roll your own: Existing Implementations can be found here: https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md#implementations

**tkstanczak** 16:23
we have our own SSZ implementation already

**pipermerriam** 16:29
<@!301186049323958275> for the topic of taking advantage of ssz hashing.  We would want to reference objects using the `hash_tree_root(value)` function defined in the spec here: https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md#merkleization

**pipermerriam** 16:31
and ideally things like `Header.transactions_root` would be something like:

```
TypedTransaction = Container[type: uint8, payload: List[uint8, max_length=...]]
Header.transactions_root = hash_tree_root(List[TypedTransaction, max_length=...])
```

**pipermerriam** 16:32
That's a very simplistic version, we could very likely figure something a little more sophisticated out that preserved the structure but that sort of goes orthogonal to the idea of treating transactions as opaque payloads.

**vorot93** 16:33
now's maybe a good time to split off Rust SSZ implementation into a separate library as sentry would need that

**vorot93** 16:33
cc <@&595683849225240704>

**adria0** 16:52
<@!364458974906548225>, if we can use it without upgrading parity libraries (we plan to upgrade them after Berlin) and it does not take so much time to review the  code the ovbious choice should be using an existing SSZ library.

**pipermerriam** 16:58
<@!531145505355464708> it would be nice if someone on your team could some time to do at least preliminary review of that codebase to have a more concrete indication of whether you'd be ok using the existing SSZ lib.

**adria0** 16:58
> <@!531145505355464708> it would be nice if someone on your team could some time to do at least preliminary review of that codebase to have a more concrete indication of whether you'd be ok using the existing SSZ lib.
<@!364458974906548225> cc/ <@!429719902363058177>

**pipermerriam** 17:00
sorry, I think I may have misread your statement to mean that you were unsure if an existing library would be suitable but maybe that wasn't your intent.  Either way, if it looks like the existing SSZ lib isn't something you are comfortable with, let us know.

**pipermerriam** 17:01
Felix indicated in the breakout room channel that they'd be using the existing go implemetnation of ssz

**adria0** 17:06
Reading 2972, is not the  _clients likely have access to an SSZ decoder_ reason, a little weak? Everything is RLP encoded except recipts for this reason?

**sky.cactus** 17:36
<@!531145505355464708> I believe that statement just means that there exists an SSZ implementation in every language that has a functional Ethereum client because ETH2 uses SSZ exclusively, and we have ETH2 clients in all major languages I believe.

**adria0** 17:39
I'm just trying to understand what are the defacto (not teorical) advantages of using  `SSZ`  instead `RLP` at this moment. And why not to encode blocks in `SSZ` also?

**sky.cactus** 17:40
Long term, the goal would be to encode every aspect of the block with SSZ so that we can maximally reap the benefits of SSZ encoding.

**sky.cactus** 17:41
The idea here is to introduce SSZ as we add *new* things, and figure out how to swap out *old* things later.

**sky.cactus** 17:41
<@!364458974906548225> is better able to explain the benefits of SSZ for proof stuff.

**adria0** 17:42
mmmm... like merkle proofs for light client/regenesis?

**pipermerriam** 17:42
The growing need for an SSZ explainer .... grows.

**pipermerriam** 17:43
<@!531145505355464708> so SSZ is both serialization (with a nice schema based system) and a hashing scheme for producing 32-byte hashes that represent a merkle root of the data.

**adria0** 17:44
I super-quickly readed it and yes, makes sense, it's just _when_ to introduce it

**pipermerriam** 17:44
For the serialization, there are a few benefits.  It's concise, in some cases RLP beats SSZ, but in general they are comprable.  There are some structures (particularly deeply nested ones) that SSZ produces more concise serialized formats.

**pipermerriam** 17:45
Another benefit at the serialization scheme is that you can "index" into objects without having to fully decode them.  The serialization scheme gives you something like worst case Log(N) complexity for accessing a specific part of a serialized payload without having to decode the full payload.

**pipermerriam** 17:45
These are small wins over RLP

**pipermerriam** 17:51
The "big" win is related to the merkle root based hashing.  SSZ defines a function `hash_tree_root(ssz_obj)` that gives a 32-byte root unique to that object.  SSZ uses the term "partial" to refer to an object that only contains some of the actual data, with the rest of it only represented as a minimal merkle proof.  So a full `Receipt` might be 10k of data, but maybe you only want a single log.  You could provide that "log" in an "SSZ Partial", which would be a merkle proof of just the part of the receipt that contains the log.  Compare that to the state-of-the-world today where we use `keccak(rlp(obj))` and you cannot provide such a proof. 

Another place this comes into play is in transfering data over the wire in networking situations.  In a UDP based network, we can transmit things in about 1kb chunks.  If all we have is the hash produced by `keccak(rlp(obj))` then you cannot split that object up into pieces and transmit it in a manner that makes each piece provable.  This results in a griefing vector.  If something takes 10 packets and I cannot prove each packet is correct, then I have to get all 10 packets before I know I have the right data.  If objects are instead referenced by their `hash_tree_root`, then each of those packets can be a merkle proof.  The proofs can then be individually verified, and merged iteratively to rebuild the full object.

**lightclient** 17:52
<@!364458974906548225> in terms of the UDP packets, where are you bumping into these 1kb chunks as issues? In terms of the `keccak(rlp(obj))` which is the root unit in the current trie format?

**pipermerriam** 17:53
The only part of the ethereum 1.x protocol that reliably fits into a UDP packet is the header.  Everything else has the potential to exceed the 1kb size boundary.  (block bodies, individual transactions and receipts)

**pipermerriam** 17:56
The beautiful endgame as Micah hinted at above is conversion of the header to an SSZ object, converstion of the `Header.transactions_root` and other `XXX_root` fields to use something like the `hash_tree_root` of an SSZ object, and conversion of the transaction and receipts to be SSZ objects, at which point we have a very powerful unified data structure that supports the full gambit of slicing off any arbitrary part in a "provable" manner.

**pipermerriam** 18:01
Fun history lesson.  There was a lot of excitement early on about using Swarm as a data warehouse for ethereum data.  Because the hashes that we use aren't compatible with the hashes swarm used, my conclusion after a decent bit of experimentation was that it wasn't feasible unless we changed to use the native hash used by the swarm network.  The same goes for using IPFS.  Because we don't use the same type of hash, leveraging that network for data storage can't be done because there's no way to translate the hash we have in the protocol to the has the storage network uses.

The SSZ hash is a much more versitile hashing scheme that is much better suited for both the cryptographic protocol needs and networking transmission needs.

**adria0** 18:06
Got the point, make-them-all-contentaddressable-ASAP, like IPLD

**Deleted User** 20:02
<@!364458974906548225> Looks like Prysmaitic implementation mentions Apache 2.0 in the README.md, but MIT in LICENCE file. C++ implementation does not mention the license at all in the repo. Quick scan of the Go implementation, and I see that the objective of the library is to provide marshalling and un-marshalling of the Go structs.  This is probably useful for the application and use SSZ casually, as one of the serialisation methods. If, however, we are talking about data that have to match on the binary level, then I would write custom serialiser anyway. It is worth the effort to get it exactly right, given that there are not a hundred types to maintain

**Deleted User** 20:03
please note that this does not qualify as "roll our own implementation", because I probably would not write another marshalling library

**raulj** 23:27
<@456226577798135808> we are archiving our prysmaticlabs/go-ssz implementation. The one we use in production is https://github.com/ferranbt/fastssz

**raulj** 23:27
Via code generation for structs

**raulj** 23:28
not sure if that was what you were referring to

**Deleted User** 23:36
yes, that would be the way to do it

**Deleted User** 23:37
but in this case, <@!364458974906548225> 's original question kind of changes. If you use code generator like this, you don't really need to use the library 🙂

**Deleted User** 23:37
you would do it for the convenience if something changes


### 2020-11-18

**sky.cactus** 09:38
<@!364458974906548225> With Berlin, we are not changing receipts root or transactions root, only the transactions and receipts themselves.  However, we want to ensure that once we do switch the roots over to SSZ, the transactions are "ready to play nice".

Is it going to be problematic if the transaction structure is `TypeByte || ssz(...)` for transactions?

**sky.cactus** 09:39
I suspect that most implementations will process and strip the byte *first* and then pass the remaining bytes down into the appropriate decoder, which means the type byte is not part of the ssz encoded stuff.  Will we still be able to benefit from the magical SSZ hashing stuff even though there is that prefix byte?

**sky.cactus** 09:52
<@!364458974906548225> Would I be correct in assuming that the place we want to introduce SSZ hashing is at https://eips.ethereum.org/EIPS/eip-2976#specification ?  We presumably want to change `keccak256(TypedTransaction)` to `sszhash(TypedTransaction)`, where `TypedTransaction` is `TypeByte || sszencode(...)`?

**sky.cactus** 09:53
For now, legacy transactions will continue to be hashed the old way for the purpose of the network protocol, but we'll be deprecating them over gossip at some point so there is no need to change the way they are hashed.

**sky.cactus** 10:03
Hmm, I think I am going to need someone to walk me through this....


### 2020-11-19

**pipermerriam** 19:36
Micah, you wanna have a call where we can talk through this?

**sky.cactus** 19:38
I'm in SE Asia, which makes scheduling such a thing quite difficult, which is why I tend to stick to chat.

**sky.cactus** 19:38
(I really should be sleeping right now)

**sky.cactus** 19:39
If you are around/available in like 8-10 hours perhaps?

**pipermerriam** 19:44
Get some sleep. I'll write something up and when you're up tomorrow you can let me know what questions you still have


### 2020-11-21

**sky.cactus** 05:17
Are you around at the moment <@!364458974906548225>?  Have some questions about SSZ merkleized blocks.

**sky.cactus** 05:27
For simplicity, imagine a block is just:
```
[ Parent, StateRoot, TransactionRoot, ReceiptRoot, Nonce ]
```
Would `BlockUid` (not calling it `BlockHash`, because I think that isn't quite right in an SSZ merkleization world) `SszRoot(Ssz([Parent, StateRoot, TransactionRoot, ReceiptRoot, Nonce]))`?  Or is the `Ssz(...)` step there implicit?  I'm assuming that `Parent` there would be a `BlockId`, and the various Roots in there would also be `SszRoot`s?

**sky.cactus** 05:29
I guess what I'm asking is, which of these signatures is correct?
```
function SszRoot(SszSchema schema, Struct datastructure) returns (bytes32);
function SszRoot(Bytes sszBytes) returns (bytes32);
```

**sky.cactus** 05:30
Also, can we get a new channel in `ETH1X-RESEARCH` for `#block-merklization` <@&595685821026271242>?

**lightclient** 06:41
i would say the `ssz(..)` step is not needed, since "`SszRoot`" acts on SSZ objects, not ssz serialized byte

**lightclient** 06:42
IMO the correct signature should closely follow the signature in the eth2 specs repo:
```python
def hash_tree_root(object: SSZSerializable) -> Bytes32
```

**lightclient** 06:45
> I'm assuming that Parent there would be a BlockId, and the various Roots in there would also be SszRoots?
the actual ssz object would be a normal object representing the list of txs, receipts, etc -- ssz implies that object will be recursively merklized

**sky.cactus** 06:49
I believe that for SSZ to provide what it promises, it needs to support roots directly, without the full object.

**sky.cactus** 06:49
Otherwise getting the merkle root of a block requires having a datastructure that represents all blocks.

**sky.cactus** 06:50
That is, `hash_tree_root([parentId, ...])` must be an acceptable call because `hash_tree_root([parentBlock, ...])` is recursive to the point of blowing out memory by a very large margin.

**sky.cactus** 06:51
In theory, you can do something like have `parentBlock` be some kind of virtual block that is has its UID memoized, and doesn't actually pull the whole block into memory.  Do existing implementations support this concept if so?

**lightclient** 06:53
would have to see how the ssz libs are implemented, but you can refer to any element via a generalized index in a proof

**lightclient** 06:55
i'm looking at the beacon spec again and i think i'm conflating some things together, it looks like you can have your block be `[Parent, StateRoot, ... , etc]` like you said

**sky.cactus** 06:56
I actually think what I said was wrong.

**sky.cactus** 06:56
Either you have:
```
[ Parent, State, TransactionList, ReceiptList, Nonce ]
``` or you have
```
[ ParentRoot, StateRoot, TransactionListRoot, ReceiptListRoot, Nonce ]
```

**sky.cactus** 06:57
It doesn't make sense I think to have a mix like `[ Parent, StateRoot, ... ]`

**lightclient** 06:57
ahh, gotcha - i think your second one is what the ssz repr should be

**sky.cactus** 06:57
If `[Parent, State, ....]` is reality, then it means implementations **MUST** have a concept of virtual nodes since without you would need like 300GB of memory and a *lot* of SSZ stuff.

**pipermerriam** 20:08
<@!301186049323958275> did this quick experiment:

```python
import ssz
from ssz import sedes


TransactionList = sedes.List(sedes.bytes32, max_length=256)

Parent = sedes.Container(field_sedes=(sedes.uint256, sedes.bytes32))
FullBlock = sedes.Container(field_sedes=(Parent, TransactionList))

HashBlock = sedes.Container(field_sedes=(sedes.bytes32, TransactionList))


def test_equality():
    transaction_list = (b'\x01' * 32, b'\x02' * 32)
    parent = (1234567890, b'\x03' * 32)

    parent_root = ssz.get_hash_tree_root(parent, sedes=Parent)
    full_block = (parent, transaction_list)
    hash_block = (parent_root, transaction_list)

    full_block_root = ssz.get_hash_tree_root(full_block, sedes=FullBlock)
    hash_block_root = ssz.get_hash_tree_root(hash_block, sedes=HashBlock)

    assert full_block_root == hash_block_root
```

it passes

**pipermerriam** 20:09
so these produce equivalent hash_tree_roots:

```
Full = [Parent, StateRoot, ...]
Partial = [ParentRoot, StateRoot, ...]

SSZHash(Full) == SSZHash(Partial)
```

**pipermerriam** 20:09
You can simply replace objects with their hash-tree-roots and the resulting root is the same.

**pipermerriam** 20:16
The ability to simply replace objects is pretty badass since it means that you can do something like any of the following and they are all equivalent in terms of ssz hash.

```
full_objects = [txn_1, txn_2, txn_3]
mixed = [txn_1, ssz_hash(txn_2), txn_3]
all_hashes [ssz_hash(txn_1), ssz_hash(txn_2), ssz_hash(txn_3)]
```

All three of the above will hash to the same value.

**pipermerriam** 20:17
A proof can either be an actual merkle proof, or you can do something like this where you simply replace all the un-necessary parts of the data with their SSZ hashes.


### 2020-11-22

**sky.cactus** 02:32
<@!364458974906548225> Does that mean that
```
ssz.get_hash_tree_root(apple) == ssz.get_hash_tree_root(ssz.get_hash_tree_root(apple))
```

**djrtwo** 02:34
no, that would be the hash_tree_root of the hash_tree_root of apple which is essentially the hash of a hash

**sky.cactus** 02:34
That is my intuition as well, but it *seems* like what Piper has above implies that the tree root of a thing is the same as the thing itself when it comes to calculating a tree root.

**pipermerriam** 02:35
Only when it's inside an object

**sky.cactus** 02:35
Ah.

**djrtwo** 02:35
essentially, you can replace any object with it's hash-tree-root when it's in a container and the container will have the same htr

**sky.cactus** 02:36
TypedTransactions are `Type || ssz(...)`.  Is it possible to do `ssz.hash_tree_root(Type || ssz(...))` and if so is that going to break our ability to do the fancy recursive proofs if that ends up in a block?

**pipermerriam** 02:37
The proof boundary will be at whatever point things are no longer part of a valid ssz schema

**sky.cactus** 02:38
```
block.transaction_root = ssz.tree_root([Type_0 || TransactionTreeRoot_0, Type_1 || TransactionTreeRoot_1, ..., || Type_N || TransactionTreeRoot_N)
```

**sky.cactus** 02:39
I *think* what you are saying is that the "single byte type prefix" thing we have proposed in 2718 won't help us achieve the desired goal of being able to do recursive proofs.  😖

**sky.cactus** 02:40
And we really need transactions to be SSZ enveloped if we want those fancy proof features.

**pipermerriam** 02:40
Define that as List[Container[uint8, bytes32], max_length=...]

**pipermerriam** 02:40
Which I think serializes the same

**sky.cactus** 02:41
I don't think that works for legacy transactions, where the payload is RLP encoded?

**pipermerriam** 02:41
(I'm on mobile, slow typy)

**pipermerriam** 02:41
I think it still works

**sky.cactus** 02:42
Currently, 2718 asserts that the first byte of a transaction is a type, and the rest of the bytes of the transaction are the payload.  2718 doesn't define how those remaining bytes are encoded.

**sky.cactus** 02:42
If we assume that all future transactions are SSZ encoded payloads, but legacy transactions are RLP encoded payloads, what does that mean for us?

**pipermerriam** 02:42
For some transactions, the hash will be opaque since they are rlp. For others where the hash is an ssz hash, you can make a proof that reaches down into the transaction.

**sky.cactus** 02:43
Does SSZ support union types?

**pipermerriam** 02:43
No, but I don't think that is needed

**sky.cactus** 02:43
And does it support infinite recursion (self referential)?

**pipermerriam** 02:43
No clear way to define anything self referential work the scheme

**sky.cactus** 02:44
```ts
// recursive
Block = Container[Block, ...]
// union
TransactionList = List[Container[uint8, Union[Transaction, Vector[uint8,0xffffff]]]
```

**djrtwo** 02:44
unions  are currently defiend in the ssz spec but not used anywhere in eth2 specs or otherwise

**djrtwo** 02:45
They were added for something but it was decided they werent really needed for that use case and made things messy

**djrtwo** 02:45
can't remember the use case at the time...

**sky.cactus** 02:46
For the block scenario, we would need to define the container as
```ts
Block = Container[TreeRoot, ...]
``` where TreeRoot is the `hash_tree_root` of some `Block`?

**sky.cactus** 02:47
Is there a special type for TreeRoots to let the system know that it can be drilled into?  Or is it just a `uint256`/`bytes32`?

**pipermerriam** 02:48
uint256/bytes32

**sky.cactus** 02:48
I think we need to change 2718.  😢

**sky.cactus** 02:49
```
Container[uint8, ...]
```is not the same as
```
uint8 || ...
```and the two will hash differently.

**pipermerriam** 02:50
I recognize that I need to write up how this can work but I don't think I can manage explaining it from my phone

**pipermerriam** 02:50
If... Is a fixed size value this two are the same.

**sky.cactus** 02:50
I *think* we will need to define 2718 transactions as `TypeByte || 0x05000000 || TransactionPayload`

**sky.cactus** 02:51
`...` isn't fixed size, unfortunately.

**sky.cactus** 02:51
Well, unless you only include the hash_tree_root... 🤔

**pipermerriam** 02:51
It is if you use bytes32 and just use the ssz tree hash on the churns

**sky.cactus** 02:51
This is where things are weird to me.  If you simplify some complex datastructure down to just its tree root, the entire container shape changes.

**pipermerriam** 02:52
The underlying thing can be opaque

**sky.cactus** 02:52
I suppose I can just trust the lot of you that you know what you are doing and what you say is true.  🙂

**pipermerriam** 02:52
But If the underlying thing is valid ssz, you can "monkey patch" the actual thing into the place of the hash

**pipermerriam** 02:53
Trust but verify. I'll write this up when I'm at my computer

**sky.cactus** 02:53
```
Transaction = Container[Type=uint8, PayloadHash=bytes32]
```where the `PayloadHash` may be an `ssz.tree_hash_root` for some types, and it may be `keccak256(rlp` for others.

**pipermerriam** 02:54
Yes

**sky.cactus** 02:54
Bleh, but that leads to a whole lot more complication in devp2p I think.

**sky.cactus** 02:54
Since a transaction list will now just be a list of hashes which you then need to fetch.

**sky.cactus** 02:54
Unless that payload isn't a list of "things you hash" and instead is something else.

**sky.cactus** 02:55
But then we have multiple ways of wrapping up and listing transactions, which is unfortunate.

**pipermerriam** 02:55
Yeah, I need to think about that

**pipermerriam** 02:56
It might work fine... But it might be ugly... Intuition isn't clear for me on that part

**sky.cactus** 02:57
```
TransactionHash = ssz.hash_tree_root(Container[Type=uint8, PayloadHash=bytes32])
TransactionList = rlp([Type_0 || Payload_0, Type_1, Payload_1, ..., Type_N, Payload_N])
```

**sky.cactus** 02:57
So when you get a transaction over devp2p you'll have to unpack it and then repack it in order to get the transaction hash.

**sky.cactus** 02:58
The same is true pretty much anywhere you are shuffling around transactions, they hash quite differently from how they serialize.

**sky.cactus** 02:59
```
TransactionForHashing = Container[Type=uint8, PayloadHash=bytes32]
TransactionForSerializing = uint8 || Container[Payload]
```

**pipermerriam** 03:00
And payload varies by type?

**sky.cactus** 03:00
Yeah.

**sky.cactus** 03:00
```
Payload = Union[TransactionType0Payload, TransactionType1Payload, ..., TransactionTypeNPayload]
```

**pipermerriam** 03:01
And they might be mixed?

**sky.cactus** 03:01
In the sense that one serialized array will have different typed items, yes.

**sky.cactus** 03:01
Item at index 0 may be a type 0 transaction while item at index 1 may be a type 5 transaction.

**pipermerriam** 03:02
I think it might still work.

**sky.cactus** 03:02
I suspect that long term we may be better off by defining 2718 to be `Type || 0x05000000 || Payload`, which is just SSZ.

**pipermerriam** 03:02
But it'll require some programmatic decoding. One pass to figure out the types, another pass to decide the payloads once the types are known

**pipermerriam** 03:03
Schema for hashing and encoding stay the same.

**pipermerriam** 03:03
Proofs should be able to cross into the transaction objects themselves

**sky.cactus** 03:04
Multipass sounds like it is going to be an implementation nightmare.

**sky.cactus** 03:04
Essentially a custom deserializer just to deal with transaction lists.

**pipermerriam** 03:04
It's the same ssz or not unless the encoding is self describing and then you'd still have to validate it matched the expected schema

**lightclient** 03:06
What if the transaction list is the hash_tree_root of ssz objects =
{
  type: uint,
  tx_hash: bytes 32,
}
?

**pipermerriam** 03:06
That's what I'm wanting /suggesting

**sky.cactus** 03:06
See https://discordapp.com/channels/595666850260713488/718596092828057631/779902458389856287 and the following comments.

**lightclient** 03:07
Why not SSZ for all types?

**sky.cactus** 03:07
I'm not a huge fan of having serialization for hashing be different from serialization for transport.

**pipermerriam** 03:07
Because you can transparently swap that schema for one that replaces the hash with an ssz schema of the underlying transaction and the two schemas will hash the same

**sky.cactus** 03:07
It feels like serialization for transport should be the same as serialization for hashing.

**pipermerriam** 03:07
I'm saying that they can be

**lightclient** 03:08
What transactions would still be RLP?

**sky.cactus** 03:08
I am really struggling to wrap my head around this.  I believe you, but I don't fully grok it yet.

**sky.cactus** 03:09
You are essentially saying that the tree root for `Container[bytes32] == Container[<something complicated>]`, which kind of breaks what it means to hash a thing in my head.

**sky.cactus** 03:09
I think the problem is that I keep thinking of the tree root as a hash, but it is not (at least, not in the traditional sense).

**pipermerriam** 03:09
So those are the same in terms of hashing

**pipermerriam** 03:10
So if you are verifying something against a hash, you can sort of interchange those two depending on the context.

**pipermerriam** 03:10
If you are serializing for transmission over the wire , you use the rich one

**pipermerriam** 03:11
In the block header you use the terse one that only has roots

**pipermerriam** 03:11
And you get  the same hash in both contexts

**sky.cactus** 03:12
End goal:
```
Block = Container[
  Parent = Block,
  TransactionRoot = List[
    Union[
      Container[Type = 0, Payload = Vector[uint8, 0xffffff],
      Container[Type = 1, Payload = Vector[uint8, 0xffffff],
      Container[Type = 2, Payload = Container[...]],
      Container[Type = 3, Payload = Container[...]],
    ],
    0xffffff,
  ],
  ...
]
```

**sky.cactus** 03:13
Adjusted to account for legacy transactions (which are currently up in the air).

**sky.cactus** 03:17
> union: union type containing one of the given subtypes
>     notation Union[type_0, type_1, ...], e.g. union[null, uint64]

**lightclient** 03:19
one issue with unions is that i don't believe most ssz implementations support them

**sky.cactus** 03:27
<@!203220829473996800> Do you know if the various SSZ libraries have implemented Unions?  I understand they aren't used for ETH2 at the moment, but they are defined in the spec.  We would *like* to use them for Berlin potentially, but needing to implement that across all libraries is likely unrealistic for Berlin timeline.

**protolambda** 03:30
Lighthouse has rust SSZ, which supports unions. I think they have some Optional type definitions in their caching, which is basically a union of null and something.

**protolambda** 03:31
Don't think the others have it

**protolambda** 03:32
That said, it's literally just 4 bytes that determine the type of the next decoded thing. It's easy to implement if actually required

**protolambda** 03:34
Afk now, but happy to look later why you need them, what you're trying to achieve. XY problem and all that. Don't ask for fixing the solution, ask to fix the problem ;)

**sky.cactus** 03:35
<@!203220829473996800> Typed transaction encoding is the use case: https://discordapp.com/channels/595666850260713488/718596092828057631/779907080130789376

**sky.cactus** 03:36
In a number of places (such as a block) we have a list of transactions, and the transactions in that list are each one of a number of different types.  Each type of transaction has a different shape.

**sky.cactus** 03:36
Unions seem like the perfect solution to the problem.

**protolambda** 03:38
Sounds reasonable to me. And are size constraints ok, will it repeat a lot? I always thought 4 bytes for a union selector were a bit much, but it does offer flexibility and is consistent with offset size in SSZ

**sky.cactus** 03:40
4 bytes seems exceedingly excessive.

**sky.cactus** 03:40
We need 1 byte.

**sky.cactus** 03:40
We currently have maybe 4-10 typed transactions in discussion, and 2718 defines the `TransactionType` as a `uint8`.

**protolambda** 03:42
Not opposed to changing the SSZ spec if it's a type that has never actually been used anywhere else in the spec

**sky.cactus** 03:43
<https://github.com/prysmaticlabs/go-ssz/issues/3> suggests that the Go library supports Unions.  Maybe <@!118185622543269890> can comment (assuming you are 0xKiwi)?

**protolambda** 03:43
I don't recommend go-ssz

**kiwi.eth** 03:43
Yes thats me

**protolambda** 03:43
Use fastssz

**kiwi.eth** 03:43
go-ssz is pretty much deprecated

**kiwi.eth** 03:43
And yeah fastssz is the way to go

**sky.cactus** 03:43
fastssz isn't linked on <https://github.com/ethereum/eth2.0-specs/blob/dev/ssz/simple-serialize.md#implementations>, where can I find it?

**protolambda** 03:44
Or ztyp, my opinionated implementation 😅

**sky.cactus** 03:44
If someone drops some links on me I can submit a PR to the specs repo to add them.  🙂

**kiwi.eth** 03:45
Thanks! 😃

**kiwi.eth** 03:45
Here ya go: https://github.com/ferranbt/fastssz

**protolambda** 03:45
https://github.com/protolambda/eth2.0-ssz
We're not changing the spec for listing every implementation all the time. The list in this doc may be more complete

**protolambda** 03:46
^ that repo was an old attempt at extending the ssz spec with more info. But the old minimal doc is more direct, and kind of frozen into the spec at this point

**sky.cactus** 03:47
Would it be worth removing the implementations section of the spec and just linking to that list instead?

**sky.cactus** 03:47
I hate seeing unmaintained lists of things...

**protolambda** 03:48
Maybe, Putting the list in an issue or doc on its own might be best. It's just a quick reference for users, not spec

**sky.cactus** 03:49
I'll submit a PR to redirect the Implementations section to that link.  I feel like that is iteratively better than the current out-of-date list.

**sky.cactus** 03:49
And leave it up to others to decide whether there is a better long term strategy.

**protolambda** 03:50
Linking to a copy of the updated table, placed in a specs issue that can be maintained live, is best I think.

**protolambda** 03:50
I'll do that now

**sky.cactus** 03:50
I agree that specs aren't the right place to maintain lists of implementations.

**sky.cactus** 03:50
In the EIPs repository I have been really striving to kill that pattern.

**sky.cactus** 03:51
K.  I won't touch anything then.  🙂

**protolambda** 03:52
You can review the PR/issue, credits to you for idea. But will try to keep updating that list in the issue, so I'll create it

**protolambda** 03:52
Back on topic though: Union with 1 byte selector? And then implement it everywhere?

**lightclient** 03:53
yes please

**sky.cactus** 03:53
I care more about implement everywhere ASAP than 1 byte selector.

**sky.cactus** 03:54
I do feel like if you have a union of more than 256 items you need a new data structure.

**sky.cactus** 03:54
But that is a pretty weak position and I'm very willing to concede on that one.

**protolambda** 03:55
What about a separate list for each tx? Is the order defined elsewhere already? And you already pay 4 bytes per offset if you use dynamic size transactions

**sky.cactus** 03:55
My primary goal right now is to facilitate getting typed transactions into Berlin, because I don't want to see EIP-2930 (access lists) get implemented without them.  Secondary (high priority still) goal is to have 2718 be future-compatible with recursive SSZ blocks.

**sky.cactus** 03:55
I *think* that secondary requirement requires Unions.

**lightclient** 03:56
technically, doesn't the tx type id the same as the union specifier?

**sky.cactus** 03:56
A separate list for each type of transaction is technically possible, but it would require much more substantial client changes that I worry won't be palatable for Berlin inclusion.

**lightclient** 03:56
once we have the union specifier, we should drop the tx type id?

**sky.cactus** 03:56
Specifically, transaction indexing is done by looking at list index right now.

**sky.cactus** 03:57
<@!543900561460822016> I believe they serve the same purpose, yes.  Is the union index the first item in the container?

**lightclient** 03:58
yes it is

**sky.cactus** 03:58
Ah nice.  That means the type byte still technically is the first byte (due to little endian encoding of a 4-byte value).

**sky.cactus** 03:58
Though, unwrapped legacy transactions will break things pretty horribly.  😢

**sky.cactus** 03:59
Unless we treat them as opaque vectors rather than containers.

**lightclient** 03:59
i think we should just wrap all transactions if we're going to go with ssz

**sky.cactus** 04:01
Based on discussions over the past few days, I think we want to eventually have recursive SSZ for transaction root and receipt root.  The Merge will take care of SSZifying the rest of the block.

**sky.cactus** 04:01
And we ideally want as many transactions/receipts in a block to be SSZ as possible.

**lightclient** 04:01
why would we have non-ssz txs?

**protolambda** 04:03
<@!301186049323958275> ssz implementations list: https://github.com/ethereum/eth2.0-specs/issues/2138
If you like you can make the PR to specs repo, replacing the original list with a link. I'll review the PR

**sky.cactus** 04:04
Legacy.

**sky.cactus** 04:05
<@!203220829473996800> Feature Request: Sort the list by Language.  🙂

**lightclient** 04:05
why not encode them in ssz and maintain the legacy signing hash format?

**protolambda** 04:06
<@!301186049323958275> It's sorted by status, then by language

**sky.cactus** 04:06
Ah.

**sky.cactus** 04:06
The hashes for the transactions will change, which causes problems.

**protolambda** 04:07
I'll remove the spec entry from implementations though. It made more sense when it lived outside of the spec repo

**sky.cactus** 04:12
Since I have you here, can we get a `#typed-transactions` channel in ETH1X-RESEARCH?  I have basically taken over this channel with discussion about it, which isn't really appropriate.

**protolambda** 04:13
sure

**sky.cactus** 04:13
We can delete it after Berlin (if all goes well).  🙂


### 2021-01-10

**pipermerriam** 18:43
<@!301186049323958275> any thoughts on archiving this channel?  Seems like this topic can easily be discussed in <#779922457631916064>

**lightclient** 21:46
i think the plan is for typed txs channel to be removed after berlin


### 2021-01-11

**sky.cactus** 00:15
I don't have a problem with this channel going away, but that is because I don't like meta transactions.  😄

**sky.cactus** 00:16
Also, typed-transactions may not be the best place to discuss specific types of transactions, like batched or sponsored.

**lightclient** 16:26
maybe rename this channel to `transactions` or `transactions-dev`?

**pipermerriam** 17:08
I'd rather co-locate the conversation in <#779922457631916064> and pull it apart later if there's a sub-topic that deserves it's own place for discussion.  I'll give this 72 hours to percolate before I archive this channel (speak now if you think this channel needs to be kept around)

**pipermerriam** 17:13
(I've pulled a text copy of the channel history that I'll save prior to achiving, not sure there's a better mechanism)

**protolambda** 18:43
<@364458974906548225> you can move the channel to the graveyard category. Easy to mute as a whole as user if you're not interested in any of it. Also nice to just move, since it can still be searched in the future.


### 2021-03-24

**timbeiko** 17:20
<@!543900561460822016> 👋

**lightclient** 19:15
<@!135612611923279872> <@!317706410680909834> <@!388751025789468672> thanks for coming to the call earlier! I'm working on getting some of the others added to the server so they can have access to this channel to further discuss EIP-3074 related things

**jinrummie** 20:41
👋 hey guys, it was nice meeting you on the call today


### 2021-03-25

**ansgar.eth** 14:11
Had a relatively elegant idea for gas estimation for `AUTHCALL`s. Basically, the user could one time sign a special dry-run `commit`. The invoker could then expose an alternative dry-run execution path that mirrors the behavior of the main one, but using the special `commit`. It would then crucially revert at the end of execution, returning gas consumption information as part of the revert message. That way it would be easy to iteratively find the required gas for each `AUTHCALL`, as well as the (approximate) overhead of the invoker execution, and only then have the user sign the actual `commit`.


### 2021-03-26

**samwilsn** 02:50
I'm still leaning towards providing an `auth` map to the `eth_estimateGas` so you get something that looks like:


```
{
    "jsonrpc":"2.0",
    "method":"eth_estimateGas",
    "id":1,
    "params":[{tx_object}, "pending", {
        "0xAfakeADDRESS" => "0xmyREALaddress"
    }]
}
```

And in the result, you have:

```
{
  "id":1,
  "jsonrpc": "2.0",
  "result": [
    "0x",
    {
      "0xAcommitHash" => "0xMAXgasFORthatCOMMIT",
      "0xAnotherCommitHash" => "0xDifferentMaxGasForThisCommit"
    }
  ]
}
```

**wolflo_** 21:08
The Gnosis Safe does something similar in having a designated reverting path for gas estimation. It sounds like the extra step would be allowing a dummy commit to approximate the same behavior as a future commit, but having at least an initial solution for this at the smart contract level does seem preferable. https://github.com/gnosis/safe-contracts/blob/39b69e21bb72a037341fe2ac799727d0ce00b011/contracts/GnosisSafe.sol#L284-L304


### 2021-03-30

**pipermerriam** 18:21
<@!689161464829050960> thinking a bit about the gas observability problem as it relates to meta transactions (specifically EIP-3074).

The "invoker" wants to guarantee they will be compensated for the overhead of invocation....  this seems to be satisfied "out-of-band".  Invoker contract can run whatever code it needs to enforce payment before executing the sponsored txn.

The "signer" wants to know that their transaction will be executed as specified, aka, all of `gas/calldata/value/...` are set to their appropriate values....  The majority of this verification under 3074 seems to be fulfilled by "a verified trusted invoker" meaning that the signer has verified that the invoker's code does indeed respect these values.  The **one** place this seems to fall short is the gas stipend for the subcall.  IIRC, `CALL` semantics are that the `gas` parameter to a `CALL` is not guaranteed to actually be the value passed into the opcode since we do *roughly* `gas = min(gas, gas - (gas // 64))`.  So if there is not enough gas left, the call gets less than whatever was specified. 

This inability to strictly require the `CALL` operation be executed with *at least X gas* is where gas observability seems to remain critically required for meta-transactions to not require trust, and subsequently, the sticking point for removing gas observability.

Stated differently, it looks like one blocker to removing gas observability would be the ability to strictly require a subcall be executed with `>= minimum_required_gas` which currently can only be done imperfectly by manually checking that `GAS (remaining_gas) > minimum_required_gas`

**pipermerriam** 18:21
here's the code from py-evm for how the gas value is determined: https://github.com/ethereum/py-evm/blob/7afe050f0849ed87a4282038d394212f6029d3b9/eth/vm/logic/call.py#L358-L382

**pipermerriam** 18:25
A naive solution would be to either modify `CALL` or maybe just `AUTHCALL` to fail in some way if there is not enough gas remaining, but the failure here either screws the signer because the invoker intentionally provided too little gas so the subcall fails, **or** the invoker gets screwed because the whole txn reverts due to insufficient gas and they are out their transaction fees.  

The situation with the invoker *could* be addressed by the invoker contract only allowing "trusted" parties to initiate execution...  this seems potentially workable, but it does eliminate the ability for a "generic" invoker that anyone can interact with and that nobody "owns"

**pipermerriam** 18:27
Now that I've got this out of my brain, I'm gonna migrate it over to ethresearch to document it in a findable way. https://ethresear.ch/t/removing-gas-observability-in-the-context-of-eip-3074-auth-authcall/9050

**wolflo_** 19:53
+ 1. In my mind it makes a lot of sense for `AUTHCALL` to have strict gas semantics rather than following EIP-150, and I think once you adopt EIP-150 for calculating the gas to send it's tough to then change it to be strict, because some contracts will still be using `GAS` to request the gas to send and relying on `all_but_one_64th` being sent.

It sounds like this is at least partially motivated by the magnitude of the client changes that would be needed to implement strict call gas?

**ansgar.eth** 20:16
Yes, one design goal was to mirror the behavior of `CALL` as closely as possible.
However, there are other reasons for why we did not go with strict call gas as well:
- for some use cases, you explicitly want to be able to pass in all available gas. Strict gas would not natively support that, so you would need another special case like "a value of 0 means pass in all gas", but that in turn makes the behavior even more complex and the diff to CALL even larger.
- opcodes very rarely actually throw (only e.g. for things like stack overflow). CALL does e.g. not throw if you want to send more value than the contract holds, but simply returns 0 as success. If AUTHCALL were to only return success 0 for insufficient gas as well, that would from the outside be indistinguishable from a failed tx, so the fault would not be clearly attributable. If AUTHCALL instead throws here, it should then really also throw for insufficient value, but then again we are more and more moving away from how opcodes behave normally.

**ansgar.eth** 20:19
I think <@!364458974906548225> is right that meta-transactions in general rely on gas observability at least to some extent - that is true for both 3074 and non-3074 meta-transactions. I think there would be ways to make UNGAS not break invokers, but the specifics would depend on both the way invokers end up being written and the way UNGAS would be implemented in general.

**pipermerriam** 20:45
<@!415548822983278593> with respect to indistinguishable faults and and what I am interpreting as resistance to adding strict gas semantics to AUTHCALL: If we can establish a scheme for strict gas that ensures that 1) a caller can distinguish between tx-revert/tx-success/insufficient-gas and 2) the scheme still allowed for a clean API for any of provide-all-remaining-gas/provide-exactly-this-much-gas-or-throw

Would you still have opposition to the opcode causing a revert in the insufficient-gas case?

**wolflo_** 20:46
That makes sense. It's quite a complicated collection of tradeoffs.

On throwing vs returning 0, I would agree that `AUTHCALL` would have to throw for insufficient gas. In my mind, throwing here but not for value make sense because in the case of insufficient gas, you are trying to execute an operation that consumes more gas than you have remaining (even if you _told_ it to consume that much gas). For insufficient value, this feels intuitively a bit more like the call itself being invalid to me.

On making things harder for contracts passing in all available gas, my thought is that with the EIP-150 gas semantics, contracts need to make significant assumptions about the gas cost for executing some opcodes (most notably the `CALL` opcode itself) if they are going to try to send a strict amount of gas. 
If the `AUTHCALL` opcode enforces a strict amount of gas, then it is on contracts that want to pass in all gas to make the gas cost assumptions (sending `GAS` - the cost of call). It seems logical to make the most common application of an opcode possible without assumptions about gas costs, and my guess is that for `AUTHCALL` metatransactions are the most common.

One caveat is that the assumptions about gas costs currently needed to send a strict amount of gas can just be over-estimated, but that's not the case for trying to send all remaining gas via an `AUTHCALL` that enforces stricted gas semantics.

**pipermerriam** 20:47
I think that it's easy to distinguish between `tx-revert/tx-success/insufficient-gas` because both `tx-revert/tx-success` put a value on the stack and let the invoker call frame continue executing.  If `insufficient-gas` caused it to REVERT, those are three distinctly different behaviors.

**pipermerriam** 20:47
> For insufficient value, this feels intuitively a bit more like the call itself being invalid to me.
I agree with this

**pipermerriam** 20:49
Worth noting that providing "too much gas" can also be a problem in some rare but valid cases.  Being able to control "exactly this much gas" seems important. (valid case is some imagined thing where the sub-call is actually taking advantage of gas schedules or something to hit some edge case where some deeper subcall fails intentionally due to running out of gas??? I'm making stuff up so no need to put too much weight towards this)

**ansgar.eth** 20:53
So I think the following changes to AUTHCALL would be feasible:
- calculate `avaliable_gas` according to EIP-150
- if `gas == 0`, pass in `available_gas`
- if `0 < gas <= available_gas`, pass in `gas`
- if `available_gas < gas`, throw.
- (optionally) if `available_value < value`, throw.

**ansgar.eth** 20:55
While I am generally on the fence about this, my main concern is that throwing as part of opcode logic is very rare today. Looking over it briefly, I can only find such behavior for `RETURNDATACOPY` (out of bounds) and `JUMP` and `JUMPI` (invalid target). I am not sure how big of a deal it would be to have an opcode do it so liberally now.

**ansgar.eth** 20:57
also, I assume we are talking about throwing here, not reverting. Because I think only `REVERT` itself can revert currently. (difference as far as I understand being that revert does not consume left over gas and is able to return a revert string)

**pipermerriam** 20:59
I've been saying "revert" .. I mean that generically, fine with either actual REVERT or OOG

**pipermerriam** 21:00
And obviously I don't see a problem with the opcode causing REVERT/OOG but others may feel different

**wolflo_** 21:04
It seems like using 0 as a special case to request `available_gas` could be a tough complexity to communicate since that's currently used in `CALL` for transfers with nonzero value that just want to send the 2300 gas stipend. I guess that's not super relevant, other than "dang, `CALL` gas is really complicated already"

**wolflo_** 21:04
What about an additional stack parameter, 0 for EIP-150 gas semantics and nonzero for strict gas?

**ansgar.eth** 21:05
wait, so what would `gas` be for then?

**ansgar.eth** 21:05
that is basically exactly what I wanted to use `gas` for

**pipermerriam** 21:05
Oh, we should not do 2300 stipend

**pipermerriam** 21:06
The stipend is one of the things we want to remove in general so better to not copy poverty those semantics

**ansgar.eth** 21:06
I think if we go down this path we are breaking symmetry with CALL anyway, so we might as well fully optimize for AUTHCALL

**ansgar.eth** 21:06
agree

**wolflo_** 21:07
Yeah I think I'm on the same page here. Just thinking about the possibility of adding a boolean parameter to indicate which gas semantics to use instead of adding a special case in the gas request.

**pipermerriam** 21:07
Yes. Let's do this!

**ansgar.eth** 21:07
seems like a lot of overhead though, given that we would get it for free for the `gas == 0` case, if that would not copy the gas stipend behavior anyway

**pipermerriam** 21:08
I'm not seeing a need for an extra stack parameter

**wolflo_** 21:09
That makes sense. The gas stipend behavior maybe doesn't really interfere anyway, since 0  isn't actually a special case in `CALL`, it's just how people use it. I think there should be some freedom to say that `AUTHCALL` is it's own opcode, so it shouldn't carry over the baggage of usage patterns with `CALL`

**wolflo_** 21:10
Even with the stipend, just request 1 gas and then the recipient gets 2301

**ansgar.eth** 21:10
wait, really?

**ansgar.eth** 21:10
but for 10000 you don't get 12300, do you?

**wolflo_** 21:11
I think you do if the value is nonzero

**ansgar.eth** 21:11
ah, oh wow is that ugly

**pipermerriam** 21:11
We should explore whether there are use cases for "make the call with at most X gas (or however much is left of there's less than X remaining)" which isn't possible under the proposed strict gas mechanics

**wolflo_** 21:13
https://github.com/ethereum/go-ethereum/blob/4a37ae510eb02bb7daf1fa5982f326e92a401c60/core/vm/instructions.go#L658-L661

**ansgar.eth** 21:14
huh, TIL

**ansgar.eth** 21:18
makes sense. I think it might be too complex to fully offer strict gas and 150 gas though

**samwilsn** 21:19
I like the simple approach of throwing if `gas_available_in_callee < gas_from_stack`, but otherwise keeping the call semantics.

**samwilsn** 21:19
Any further refinements can come later, and be applied to call and authcall together.

**pipermerriam** 21:20
I don't have any use cases that need this coming to mind, nor does it seem that important, just wanted to highlight that we should look at it

**pipermerriam** 21:20
Are you opposed to removing the stipend?

**ansgar.eth** 21:21
I think losing the ability to pass in all remaining gas would be very unfortunate, especially given that the EIP right now supports it and there isn't really a clear reason to change

**ansgar.eth** 21:21
and I would expect "pass in all gas" to be a major use case

**pipermerriam** 21:24
I think exact gas will be the dominant use case but that "pass all gas" will be common and needs to be supported

**ansgar.eth** 21:26
yes, and "maximum gas" seems more like a nice-to-have

**wolflo_** 21:28
I actually assumed almost every invoker would make the gas to send with the authcall a parameter of the signed commit, since the idea would be to give a user control over everything they can control when sending an EOA transaction. It sounds like you're imagining this being up to the sponsor of the transaction in most cases though?

**ansgar.eth** 21:32
I think the "untrusted" setting is the main one we are designing for, where indeed all of this is signed over. But I think the EIP has many other use cases with partial or full trust. Full trust e.g. for "one user, multiple addresses" situations, where an AUTHCALL is similar to a CALL you would have in a smart contract wallet. And whenever there is partial or full trust, there might be situations where you want to have other gas logic...

**ansgar.eth** 21:35
In the EIP as-is we have the stipend. I would suggest keeping it if we decide against the general move to throw-on-insufficient-gas, but removing it if we depart from CALL behavior anyway.

**samwilsn** 21:37
I would like to see this make it in London, so I guess I'd like to defer anything that makes the implementation or testing more difficult.

**samwilsn** 21:38
But not throwing on insufficient gas is a bit of a security problem

**pipermerriam** 21:39
I can see using this in a trusted setup.  I have my own invoker contract and a single funded EOA that i send all transactions from, but I use a bunch of different accounts through those two main accounts to send transactions from some arbitrary number of other addresses that are all also mine.

**ansgar.eth** 21:39
can you expand on that? I don't see any security concerns

**pipermerriam** 21:40
assuming tests don't already exist, I don't see any of the proposed changes making writing the tests harder, but <@!393119312350543872> might have more information on this front.

**samwilsn** 21:41
I guess I have a broad definition of security, but a malicious sponsor could burn a sponsee's nonce and still get repaid by sending insufficient gas.

You can prevent that in the contract by using `GAS` but that'll break if ungas ever happens.

Throwing is a reasonable thing to do, and doesn't depend on never ungassing.

**samwilsn** 21:42
It was pretty trivial to re-use the existing call implementation in OE. I think the whole diff for EIP-3074 is about ~130 lines.

**ansgar.eth** 21:42
I would not count UNGAS optimizations as security considerations tbh

**samwilsn** 21:42
Fair 😛

**pipermerriam** 21:42
<@!415548822983278593> it might be nice to have you summarize your thoughts in the ethresearch forum post at some point so that we can at least "try" to document this discussion in a discoverable manner.

**ansgar.eth** 21:44
ah, I only just now saw your link there (did you edit the comment?)

**pipermerriam** 21:44
Yes, edited with appended link, sneaky

**ansgar.eth** 21:45
haha I see

**ansgar.eth** 21:47
will try to do that then 🙂

**ansgar.eth** 21:48
I's actually a topic that I have wanted to bring up in the <#812719315136675850> channel for a while now.

**ansgar.eth** 21:51
Would be interested in <@!301186049323958275>'s opinion as well btw, I am still hesitant to go ahead with such a large change (well, more like mid-sized) without a clear necessity.

**wolflo_** 21:53
One reason I was thinking along the lines of an additional "strictgas?" stack parameter is that it would allow adding the strict gas semantics in the future. If you pick one or the other now, I doubt you would ever be able to change or even add the other option. But you could add an additional stack parameter without much work and just throw if it's ever nonzero

**ansgar.eth** 21:54
also btw, if we talk about future-proofing for ungas, we might as well talk about AUTHCALL returning the consumed gas, because any logic that does accounting for acutual consumed gas on the outside would also break there.

**ansgar.eth** 21:55
We already did something like that with `valueExt`. I worry though that in this case it would not help with existing invoker contracts? Unless all of them are written in a way to allow switching to strict gas in the future

**wolflo_** 21:55
I still agree adding a stack parameter for something that you can find another way to do is a big deal

**pipermerriam** 21:55
Yeah, that's ugly but worth looking at. I forgot about *accounting* for gas used (vs just gas provided).

**ansgar.eth** 21:56
yes, my general take is that ungas and meta-txs are just not a great match

**ansgar.eth** 21:56
both pre-3074 and post-3074

**dimitry8570** 21:56
Which eip?

**pipermerriam** 21:57
I am of the opposite view.  Enshrined meta-transactions seem to be the way that we get to UNGAS, because without them, gas observability is the only mechanism available for meta transactions.

**pipermerriam** 21:57
3074 AUTH and AUTHCALL

**pipermerriam** 21:58
Sam was able to answer my curiousity mostly (that they were able to reuse much of the existing CALL test suite)

**wolflo_** 21:58
The nice thing is, invokers are perhaps the easiest contracts in Ethereum to migrate. Migrating a multisig or meta-tx relayer is extremely difficult because so much is dependent on the existing address. With an invoker, it seems like it's as simple as deploying a new version

**wolflo_** 22:00
^ I think this may also be an argument for sticking with EIP-150 gas, since any assumptions made about the cost of `AUTHCALL` to implement stricter gas provisioning can just be updated with a slightly modified invoker when the cost of `AUTHCALL`  changes

**lightclient** 22:04
I’m working on tests this week, will have a PR by Thursday

**lightclient** 22:06
EIP-3074

**dimitry8570** 22:06
A new callcode. Thats gonna be a lot of tests. Calls create a sub context

**dimitry8570** 22:07
Need to check how this call acts under other calls and vice versa

**dimitry8570** 22:07
Need to check static flag

**dimitry8570** 22:08
Need to check call operands (like transaction origin caller, call data, return data)

**dimitry8570** 22:08
Need to see how it's reverted by oog, revert, and other exceptions

**dimitry8570** 22:09
Does it increase calldepth

**dimitry8570** 22:09
And so on. Many tests

**lightclient** 22:09
Thanks for this info! I’ll be sure to address these cases

**dimitry8570** 22:10
Do you use retesteth for the test exec?

**lightclient** 22:14
<@!393119312350543872> yes with t8n

**lightclient** 22:19
imo changing the gas accounting of authcall will just make the eip more complicated, the evm more complicated, and not get us any closer to removing the stipend

**pipermerriam** 22:20
isn't removing the stipend exactly what gets us REALLY close to removing the stipend 🤣

**lightclient** 22:21
it doesn't get us any closer to removing it for call et. al though

**lightclient** 22:21
i think the only way we remove the stipend is with evm versioning and at that point we can transition all call ops to the new schedule

**pipermerriam** 22:21
(I respect that this adds work that I won't be doing, so treat anything I'm saying here as gentle nudges and nothing firm)

**dimitry8570** 22:22
Yay. You can edit https://github.com/winsvega/solidity to have new opcode lllc support to generate the tests.

**lightclient** 22:22
i'm happy to do any work that needs to be done - if people want the stipend removed we can remove it

**pipermerriam** 22:22
I'm +0 on removing the stipend.  I think it's actually a simpler less complex opcode without the stipend and easier to reason about, but you are correct, that doing it for just this one opcode doesn't get us anywhere on the other ones...

**ansgar.eth** 22:23
I tend to agree. Basically go ahead with the current version, but with an "if you write an invoker that relies on manual gas accounting, be aware that ungas might break that in the future" disclaimer. Given that sub-calls from an invoker always come from the EOA address anyway, I would expect minimal invoker lock-in. and as long as we only ever change AUTHCALL behavior to be more strict, "making existing signatures do unexpected things" should also not be an issue.

**lightclient** 22:23
i think my perspective is that the eip-150 logic is already implemented in clients and easily extensible to other ops and devs are already used to the accounting

**lightclient** 22:24
a new mechanism would require a different code path and increase client complexity

**pipermerriam** 22:24
It also might be nice to just have 3074 fully self contained, rather than "Exactly like CALL with these exceptions...", which is subject to future ambiguity as people try to figure out "which" version of CALL it's "the same as".

**samwilsn** 22:25
It's the same as CALL, whatever the current CALL is 😉

**lightclient** 22:28
to be clear, these are all just tweak to get the "perfect" eip and i don't think we plan on dying on any of these hills - we're very happy with the core mechanics of the eip and more than willing to e.g. drop the stipend, throw on too little gas, use eip-191 signatures if that is the preferred path

**pipermerriam** 22:45
I like working with you guys

**lightclient** 22:45
the feeling is mutual 🙂 thanks for the feedback on the eip

**samwilsn** 22:56
I am going to die on each and every hill, thank you.

**lightclient** 22:56
sorry didn't mean to speak for you <:FeelsBadMan:740998004667973722>

**samwilsn** 22:57
We certainly aren't going with a two opcode design, even though it's clearly superior.


### 2021-03-31

**sky.cactus** 03:32
I believe DIV opcode throws if the divisor is `0`?

**atoulme** 03:33
no it doesn't, it returns 0

**atoulme** 03:34
https://github.com/apache/incubator-tuweni/pull/201/files#diff-30fa7cbb2234dbf889d57f61bd20a9fada4dc71276749411ae123f48b5ae470aR299

**sky.cactus** 03:36
We should remove the stipend.  I didn't realize it was there.  It is an blight on the EVM and I have been lobbying to remove it from all of the CALL opcodes for a while.  We definitely shouldn't port the bug forward.

**sky.cactus** 03:41
Wat?  That isn't how math works...

**atoulme** 03:42
It ain't math

**sky.cactus** 03:42
(your link is to a 2000 line diff, not sure if you meant to link to something more specific)

**atoulme** 03:44
https://github.com/apache/incubator-tuweni/blob/09a0ac9a8418d3bc7d3321c4d0c9db586fcccecf/evm/src/main/kotlin/org/apache/tuweni/evm/impl/frontier/OpCodes.kt#L299 is more specific

**lightclient** 04:27
i'm not opposed to removing the stipend, but i feel like that should be done all at once rather than piecewise

**sky.cactus** 04:28
Making one more opcode that we need to deprecate certainly doesn't *help* the situation.

**lightclient** 04:28
does it make it harder?

**lightclient** 04:28
i feel like the only reasonable path to removing the stipend is evm versioning

**sky.cactus** 04:29
Sure, but the less that changes between versions the more palatable versioning becomes.

**sky.cactus** 04:29
And the simpler it is to migrate contracts, less divergent code paths in tooling, etc.

**lightclient** 04:30
i don't know if that advantage is worth having a separate mechanism for calculating the cost of authcall

**lightclient** 04:31
everyone would need to update everything if evm versioning shipped with simplified *CALL accounting, it feels like it is simpler for everyone to do that shift altogether for every CALL op

**sky.cactus** 04:37
Even if we cannot remove the stipend everywhere, we should remove it anywhere we can.

**sky.cactus** 04:37
It has been hurting the ecosystem for a long time and causing problems, and removing it from one of the call types will help ween people off of it and discourage them from continuing to exercise bad practices.

**lightclient** 04:39
isn't relying on the stipend more of a tooling problem? or are people specifically exploiting it?

**sky.cactus** 04:53
Both.

**sky.cactus** 04:54
I have *separately* been working on trying to get tooling (Solidity) to stop providing a stipend, but it has been slow going.  I *suspect* it is partly because the EVM hasn't made a push to remove it so it makes it a harder sell.

**sky.cactus** 04:54
"Well, the EVM has it and doesn't show any indications of removing it so we might as well keep it too" sort of mentality (this is me guessing a bit as to motives, and this may be incorrect).

**pipermerriam** 13:04
I'm on full agreement with Micah on this.


### 2021-04-02

**samwilsn** 03:12
After a little more back and forth, I think we've settled on a pretty decent EIP!

 - No gas stipend
 - `authorized` is allowed to equal `tx.origin`
 - A handful of exceptional exits for bad behaviour.

Nothing super major implementation-wise, just a couple tweaks.

**sky.cactus** 03:16
> authorized is allowed to equal tx.origin
🎉

**samwilsn** 03:28
Blame <@!543900561460822016> for that one. He went through a lot of contracts and contacted a few projects.

**samwilsn** 05:31
We have three nodes on our EIP-3074 testnet!

If you wanna play around with it:

 - Genesis and configuration: https://github.com/quilt/alpine-testnet
 - Geth: https://github.com/quilt/go-ethereum/tree/eip-3074 (make sure you use the `eip-3074` branch)
 - Solidity: https://github.com/quilt/solidity/tree/eip-3074 (again, `eip-3074` branch)

Ping me, <@!543900561460822016> or <@!415548822983278593> for some alpine ETH.

It's still _super_ rough. Everything is pretty much untested at this point. YMMV

**trent_vanepps** 16:56
https://ethereum-magicians.org/t/eip-3074-auth-and-authcall-opcodes/4880/61?u=danfinlay

**trent_vanepps** 16:56
dan's response


### 2021-04-03

**sky.cactus** 02:45
I think the thing we need to do a better job explaining to people is that no wallet should be allowing users to sign arbitrary 3074 transactions.  When people say, "user can now sign a transaction that gives away all of their money" I believe that they are assuming that wallets will forward 3074 signing requests from dapps.

**sky.cactus** 02:47
For a batching invoker, the wallet will likely do something like prompt the user for each sub-transaction and ask them to "sign" them each individually and then the wallet will batch those and use an invoker it has been configured to use.

**sky.cactus** 02:48
Assuming the wallet does the right thing (security wise) the user is still having to "sign" per operation, same as today.

**sky.cactus** 02:49
Exceptions may be made for common patterns like "approve and call" or "router free Uniswap swap", where the wallet has native understanding of the pattern and asks the user for one consolidated transaction with a custom UI for the whole interaction.

**samwilsn** 06:05
Yes, exactly.

**samwilsn** 06:05
Every specialized invoker will probably need an ERC, and similarly specialized wallet support.

**sky.cactus** 06:14
I don't think an ERC is necessary for this (standardization doesn't provide value here since it isn't a many-to-many relationship).

**sky.cactus** 06:14
However, I agree that invokers need specialized wallet support.


### 2021-04-06

**sky.cactus** 04:56
Use case for 3074: https://discord.com/channels/595666850260713488/672059911034634243/828575537521623051

**lightclient** 16:54
fyi i'm going to reboot the testnet


### 2021-04-07

**trent_vanepps** 14:19
Forwarding this from <@!543900561460822016>. Please share to your networks and retweet to help broadcast the RFP

https://twitter.com/lightclients/status/1379793891033931776?s=20

https://notes.ethereum.org/@djrtwo/eip-3074-audit-rfp

**jochembrouwer** 14:37
RE: 3074

**jochembrouwer** 14:37
I have a bit of concerns about this `valueExt` thing. Even though it is a no-op currently, EIP states that in the future it can be used to transfer value from `authorized`. Why is this then not part of the message-to-sign? The simple attack here is; `authorized` gives other EOA a valid signature, thinking that they only transfer X eth, but the `valueExt` is actually changed at runtime and instead transfers all eth of the account. You could also create fancy stuff with CREATE2 re-instantiations (although EIP notes that implementer contract should **not** be upgradable)

**jochembrouwer** 14:37
Do I get it correctly that if a valid signature gets into mempool, then each EOA can submit this transaction? It only matters what target contract is used, right, not the actual sender (`ORIGIN`)?

**jochembrouwer** 14:37
I am also assuming the contract which executes `AUTH` is itself responsible to guard against re-entrancies?

**jochembrouwer** 14:39
I generally like that this EIP gives a lot of freedom regarding tx-security, like re-entrancy or other concerns, it is now enforced at EVM level and not at protocol level.

**lightclient** 14:40
<@!508125616940515329> i think this concern is the same as the general concern that `AUTH` doesn't explicitly verify any part of the signed message *except* the invoker value - everything else is shoved into `commit`

**lightclient** 14:40
e.g. place ether in your concern above with any erc20 token

**lightclient** 14:41
it's just that eth transfers shouldn't be specified with call data

**jochembrouwer** 14:41
Yeah, I think I just realized that it is basically a design choice of this EIP, and the the contract itself does these checks on `commit`. So for instance it takes `valueExt` from the commit

**lightclient** 14:42
i don't think any mempool changes will occur, it's likely that external networks will pop up (like GSN) to find a sponsor

**jochembrouwer** 14:43
Yeah I guess this concern can also be mitigated, you put the expected `ORIGIN` in `commit`

**jochembrouwer** 14:44
This will put a lot of security related work on contract developers, but I think this is fine, we will probably see OpenZeppelin or others create some standard patterns here

**lightclient** 14:45
i actually don't think this will put security related work on contract developers, i believe it is wallet developers that will bear this weight

**jochembrouwer** 14:46
Well, the smart contracts should enforce things like replay protection right?

**lightclient** 14:48
i'm making the distinction between "smart contracts" and "invoker contract". These contracts should be treated as a very special contract and should be implemented very carefully and audited / statically analyzed very heavily

**jochembrouwer** 14:50
Ah right, you would treat the invoker contract as a 'wallet' here? Yeah I agree, these things should be approached with extreme caution

**lightclient** 14:56
I anticipate that people will be so cautious of 3074 invokers that wallets will hard code certain trusted invokers and only allow signatures to those, avoiding any security issues of interacting with a malicious invoker

**pipermerriam** 15:08
I am currently of the opinion that most of the security "concerns" I've seen raised (including this one) are actually intentional design decisions or things that may not be able to be mitigated without imposing significant detrimental limitations on the functionality, and thus they must be addressed by providing very thorough educational material and implementers guides

**samwilsn** 18:47
+1 to a detailed implementer's guide. I tried to list some of the obvious concerns in the EIP itself, but there's gonna have to be a chunk of work to research what exactly is required to make a safe invoker.

**ryanleeschneider** 19:55
Have we ever enabled an EIP in a testnet fork before it's confirmed to be in an upcoming mainnet fork?  My thinking is if we got 3074 "finalized" (including client implementations) we could enable it on one or more testnets and then iterate on the invokers w/o requiring developers to interact with an ephemeral devnet.

**timbeiko** 20:03
We haven't, mostly because people use testnets to run real applications and it could get funky if we then remove the EIP


### 2021-04-09

**lightclient** 05:21
new 3074 testnet up (sorry for delay, decided to learn to use puppeth 🙂 )
config: https://github.com/quilt/baikal-testnet
stats: https://baikal.quilt.link

**timbeiko** 14:55
<@!543900561460822016> is baikal also a fault line 🙂 ?

**lightclient** 15:02
<@!552133098075193354>  yes 🙂 not sure if it makes sense to use a fault line now, i just am just anticipating the next testnet after aleut and will restart this one as we add more eips


### 2021-04-22

**samwilsn** 15:25
Quick implementation update: OpenEthereum can now sync to our 3074 testnet 🎉

You can get geth here: https://github.com/quilt/go-ethereum/tree/eip-3074
OpenEthereum here: https://github.com/quilt/openethereum/tree/eip-3074
Testnet Configs: https://github.com/quilt/baikal-testnet

We should have a fork of remix with AUTH/AUTHCALL support up relatively shortly to make playing around with it even easier.


### 2021-04-23

**ahmedalbalaghi** 11:12
Looking forward to the call on Monday guys


### 2021-04-26

**samwilsn** 14:48
Should be starting in ~1.25 hours.

**lightclient** 14:49
https://github.com/ethereum/pm/issues/303


### 2021-05-01

**samwilsn** 18:56
Tiny clarification PR for EIP-3074: https://github.com/ethereum/EIPs/pull/3545

The address in the signed bytes needs to be the active state address, not strictly the address of the current contract. This only occurs with `CALLCODE` and `DELEGATECALL`.

**samwilsn** 18:56
No action needed, just want to keep everyone up to date.


### 2021-05-07

**jc6763** 10:31
Is it possible to prepend 3074 (at least temporarily) to this channel’s name so new people can find easier?

**jc6763** 10:32
<@202146787966844928> this is supposed to be the channel

**jc6763** 10:37
Was already suggested before too https://discord.com/channels/595666850260713488/745077610685661265/829364190686740547


### 2021-05-14

**sky.cactus** 00:21
https://github.com/Mrtenz/transaction-invoker


### 2021-05-15

**morten** 15:56
What's the purpose of `valueExt`? If I understand correctly, anything other than `0` won't work. Is it for future proofing only (to eventually allow sending Ether from an EOA like the ERC mentions)?

**lightclient** 17:15
Yes exactly. There is a hope that in the future we can relax that restriction and since it is already a parameter we won’t need to introduce a new op


### 2021-05-23

**sky.cactus** 07:17
Idea for an invoker: Uniswap sequencer.  You submit your transaction to the sequencer and it will batch it with a bunch of other transactions and give you guarantees of ordering by time without sandwichers.  Maybe even limit orders where it gives you best possible price in next block or something.

**sky.cactus** 07:18
Sequencer would operate via Proof of Benevolence, meaning you can identify when they are cheating and stop using them if they ever cheat, and you can still put limits on the orders so even if they cheat their gains are limited.

**sky.cactus** 07:18
Essentially multi-user batch transactions.


### 2021-05-27

**samwilsn** 18:01
That's interesting! (Sorry just catching up on discord)

Couldn't you still sandwich the whole bundle?

**sky.cactus** 21:25
Whoever is running the sequencer can do things to avoid being sandwiched.  It isn't trivial, but it is possible.


### 2021-06-10

**lightclient** 12:38
eip-3074 🤝  state channels https://ethereum-magicians.org/t/eip-3074-auth-and-authcall-opcodes/4880/75?u=matt

**lightclient** 12:38
tldr; synthetic 3074 EOAs can replace per-channel adjudicator contracts


### 2021-06-11

**sky.cactus** 15:05
What was the feature that needs to be dropped?  My connection dropped out briefly.

**lightclient** 15:06
self-sponsored txs is optional

**lightclient** 15:06
but very nice

**sky.cactus** 15:07
Wasn't that already the plan?

**lightclient** 15:07
yes, i was just making this clear to ppl on acd

**lightclient** 15:17
Dedaub's audit: https://docs.google.com/document/d/1itvPn7BhZ9N8h27d1Ig5C86_FZpyG5_cdpsuPJYmb-o/edit


### 2021-06-16

**samwilsn** 15:23
https://ethereum-magicians.org/t/a-case-for-a-simpler-alternative-to-eip-3074/6493


### 2021-06-17

**sky.cactus** 09:02
<@689161464829050960> I think the attack being discussed basically boils down to "someone who can control the contract deployment contract can compromise the contract".

**sky.cactus** 09:03
Am I incorrect (haven't thought about it deeply) that the same attack exists without multiple chains involved?

**sky.cactus** 09:03
Deploy an invoker in a way that allows you to redeploy it, then once you have collected a bunch of signatures you redeploy a malicious invoker of the same address?

**sky.cactus** 09:05
I guess the difference is that the invoker in the same-chain scenario would need a self-destruct mechanism, while in the cross-chain attack you don't need a self-destruct mechanism.

**sky.cactus** 09:05
So I suppose that particular vector becomes a bit easier to integrate in the multi-chain scenario.

**lightclient** 14:57
I think it's mainly about the multi-chain scenario. Be able to redeploy an invoker is non-starter IMO. To me, that is a fully insecure invoker. But doing a multi-chain deployment is a little more sneaky because the mainnet deployment can look normal (except when you really dig into the deployment tx) and then they could deploy a different invoker to the same address on another chain


### 2021-06-18

**rimeissner** 09:02
Quick question: Where is currently most of the discussion around this eip happening? Eth magicians?

**lightclient** 15:07
seems to be eth magicians + twitter

**sky.cactus** 17:40
<@543900561460822016> didn't someone suggest a use for cross chain invokers yesterday?

**sky.cactus** 17:41
I'm struggling to remember what it was, I feel like it came up in a meeting somewhere...

**lightclient** 17:41
i don't recall unfortunately

**sky.cactus** 17:42
Can we solve the problem by requiring invokers be per-chain deployed somehow?

**sky.cactus** 17:42
Like create2 with salt of chainid or something?

**sky.cactus** 17:43
Probably adds too much complexity to be worth it, and effectively locks the signed data to one-per-chain anyway (since signatures are tied to invokers, and this would tie invokers to a chain).

**samwilsn** 19:21
Yes, I think if we had a strict policy of requiring `CREATE2` with non-funky initcode, we could still omit chainID


### 2021-06-19

**sky.cactus** 02:53
Social policy or consensus enforced?

**samwilsn** 02:53
Social policy

**samwilsn** 02:54
Like "wallets will only approve invokers which have been deployed using a particular standard CREATE2 deployer"

**samwilsn** 02:55
As long as the initcode is straightforward, checking chainID in the invoker would be sufficient.

**samwilsn** 02:55
I think it's getting pretty ridiculous though, and would prefer to just check chainid in-protocol.

**sky.cactus** 05:10
I just really dislike the idea of neutering EVM level features because a handful of armchair dapp developers couldn't think of a use case.

**sky.cactus** 05:10
The whole idea with an open and permissionless system is to create an environment where people can explore new novel ideas.

**sky.cactus** 05:11
This leads me to generally prefer higher layer solutions to security over EVM layer security.

**sky.cactus** 05:12
That being said, if I had to choose between cross-chain invokers and cross-chain messages, I would choose cross-chain invokers.

**sky.cactus** 05:12
Being able to deploy a particular invoker to the same address on every test network and mainnet is a *huge* boon to usability.

**lightclient** 05:13
you still can, your message just isn’t replayable across them

**sky.cactus** 05:13
No need to have the whole `{ mainnet: '0xbaadf00d...', ropsten: '0xdeadbeef...', goerli: '0xcafebabe...' }` stuff in every dapp.

**sky.cactus** 05:13
If we bake in chain ID checking to the authcall, yes.

**sky.cactus** 05:14
I'm saying that if those are the choices, I would choose baking in the chain ID check over neutering the ability to deploy an invoker to the same address on every chain.

**lightclient** 05:14
ah gotcha

**sky.cactus** 05:14
In fact, I would argue that invokers **should** be deployed in a way that is cross-chain friendly.

**sky.cactus** 05:14
An invoker that only works on one chain is a bad invoker IMO.

**sky.cactus** 05:15
🤔 What if we had a `DEPLOY_INVOKER` precompile and invokers were only valid if they were deployed via that precompile?

**sky.cactus** 05:15
That is, a contract is flagged as an invoker in some way, and such flagged contracts are the only ones that are able to have AUTHCALL delegated to them.


### 2021-06-24

**trent_vanepps** 18:00
https://twitter.com/matthewdif/status/1408087905885691913?s=20

**lightclient** 18:00
bad news <@!301186049323958275> ^

**lightclient** 18:01
smart contract wallets will never be safe

**sky.cactus** 18:05
Ugh.

**lightclient** 18:06
pretty impractical though to set the gas limit to the whole block

**sky.cactus** 18:06
Though, at least for that one it burns a non-trivial amount of gas to exploit.

**lightclient** 18:06
better hope your tx doesn't throw!


### 2021-06-25

**ricmoo** 15:08
Continuing from the ADC. My only concern is the non-revocability. My current least-worst idea for a nonce system, is to use the account storage of the EOA is used to store a mapping keccak256(0x0000…3074, invoker) to nonce. Only if that nonce matches what was signed with the auth payload is the auth still valid. I am nee to thinking about this, so I may very well be out of the loop of previous ideas that have come up.

**ricmoo** 15:14
(EIP-2803 could be used to tweak nonces, or a new EIP-2718 transaction type could be used for set-storage)

**axic3354** 18:19
If you have "rich transactions" and new transaction types (sponsored transactions) then you do not even need 3074. 3074 is supposed to replace all these.

**sky.cactus** 18:32
Eh, I think that is a subset of 3074.

**sky.cactus** 18:32
3074 adds a primitive that people can do a wide variety of things with, including rich transactions and sponsored transactions.

**axic3354** 18:33
Didn't I said that as a response to <@!358385024573243393> ? 🙂 Specifically to the proposal of having nonces at the account which can be changed via rich transactions or a new transaction type. If one needs to introduce new transaction types, then we're almost at the point of adding sponsored transactions.

**sky.cactus** 18:36
> you do not even need 3074
I was referring to that.

**axic3354** 18:38
However I kind of disagree on "replacing rich transactions" part. It only replaces it through steps: an instruction interpreter has to be provided (there are many such projects) and 3074 provides the authentication part. One can argue this is suboptimal compared to exposing the native EVM.

**ricmoo** 20:09
There is overlap. But a set-storage tx type is much lower surface area if preferred, if an account storage method for account abstraction was plausible. 50% thinking out loud, and just thinking of places we can access with changing as little as possible. Since the initial value of every slot is 0, signing an eip-3074 nonce of zero enables it, with the option of disabling it by changing the nonce and signing a new auth. You could also switch between two auths.

**ricmoo** 20:11
(signing a new auth to replace the old; allowing you to change permissions, not just add new permissions)

**ricmoo** 20:12
3074 enables a lot of new features. 2803 enables a lot of new features. I want them both. 🙂

**axic3354** 20:39
I was wondering about a blocklist/accesslist based on your nonce idea, i.e. one could add a target invoker to the blocklist (`state[EOA].storage[keccak256('3074blocklist' || invoker)] = 1`).

It is not great:
1. `AUTH` now needs to load another account
2. Wasting storage space on blocking out invokers
3. Similarly to the nonce problem, there needs to be some means to edit this (and also means likely EOAs need eth to manipulate it)

**axic3354** 20:39
And regarding the nonce idea, doesn't that has the prequisite of the commitment to have a known structure? Many people argued for that, but the authors seem to be on the opposite side of less structure is better.

**ricmoo** 20:47
I’ve been thinking of putting together a BIP-32-43-44 inspired purpose field for building slot structures. Something that won’t collide with any existing hash (mainly solidity mappings), but this is actually fairly simple.

**ricmoo** 20:47
For this, or otherwise, having an abstract way to “choose a slot” based on application is useful.

**ricmoo** 20:48
So, that I am less concerned with. An extra account+storageAccess is a concern, but it would be super deterministic to select the relevant accessList entry.

**ricmoo** 20:49
And a storage access is still cheaper than the 21k for a tx, which I think a lot of cool things we can do with 3074 would allow us to rollup/mitigate.

**ricmoo** 20:50
But this idea is only a few hours old in my head. I think as I mull it over more issues will come to mind. 🙂

**axic3354** 20:57
Interesting. Why would you need a purpose registry? As long as you have a unique prefix plus your payload hashed together, then it is unlikely to collide?

**ricmoo** 21:28
Not so much a registry. Just a “this is the standard way to hash stuff to claim a slot for a specific purpose so that you don’t collide with others”. Like EIP-191, how there is a prefix 0x19 but then the version byte to indicate the application/purpose, so that can define how the rest is used.

**ricmoo** 21:31
But that way every EIP under the sun can use the same EOA (or non-EOA) account storage for whatever purpose they happen to need it for, and there is a specific place for each value that won’t step on others toes. Like the purpose field in BIP-43. BIP-44 uses "44" as its BIP-43 purpose field, which he means nothing else ever conflicts with it. 🙂

**ricmoo** 21:33
Basically it’s the way we choose the “unique prefix”.

**ricmoo** 21:35
I’m thinking 3-bytes encoding if the purpose eip number and then 32 bytes for the purpose field (which would normally be the EIP number, like 3074), then the hash of the payload. This will always be 67 bytes, so it will never collide with a Solidity mapping.

**ricmoo** 21:36
But that’s orthogonal. I love the idea of eip-3074, and I think if we can make a generic way to revoke/enable arbitrary access, it will be safer and also quell anyone’s apprehensions. 🙂

**ricmoo** 21:37
And the EOA account storage seems like a good candidate.


### 2021-06-26

**sky.cactus** 03:54
You can revoke access my using an invoker with the ability to revoke access.

**sky.cactus** 03:54
I imagine that permanent access invokers will be fairly rare/esoteric, but useful when they make sense.

**ricmoo** 03:55
Right, but you are trusting the invoker, that version of the compiler that wrote the invoker, and a large chain of trust.

**sky.cactus** 03:55
Just like EVM doing allowing overflows is not used most of the time, but it is a useful feature to have none the less.

**ricmoo** 03:55
I expect the biggest attack surface to be malicious or buggy invoker s that aren’t known to be malicious or buggy.

**sky.cactus** 03:55
Just like you would have to trust client/evm code.  🤷

**sky.cactus** 03:56
You have to trust *someone*.

**ricmoo** 03:56
Which is why I don’t want to preclude the ability to do useful things. I just want the ability to cancel.

**sky.cactus** 03:56
The gist I get from most arguments lately seem to boil down to: I trust core devs, I don't trust anyone else.

**ricmoo** 03:57
Well, not really. If I give you my private key, I now have to trust you. If I give you a signed transaction, I have to teust you with what that transaction can do.

**sky.cactus** 03:57
While this isn't an unreasonable statement, it is *extremely* li dating and centralizing IMO.  If you hold that view, don't use invokers.

**sky.cactus** 03:58
You certainly shouldn't give your private key to a wallet you don't explicitly trust.
You certainly shouldn't give a signed transaction to an invoker you don't explicitly trust.

**ricmoo** 03:59
That’s not my argument. I trust the protocol and appreciate the restrictions I can currently impose.

**sky.cactus** 03:59
Being one's own bank is hard and requires not aping into things.  None the less, that is the ethos of Ethereum, that people are free to make their own decisions (good or bad).

**sky.cactus** 03:59
But you don't trust *any* invoker?

**ricmoo** 04:00
Exactly. So giving someone complete access to my bank account seems overpowered, but is sometimes useful (like an accountant). But it is also reversible.

**ricmoo** 04:00
I would feel more comfortable with an invoker which I could revoke.

**sky.cactus** 04:00
And if that is a model you want to follow, then you should only use invokers with that feature.

**ricmoo** 04:00
I don’t really understand why that is something people would argue against.

**sky.cactus** 04:00
Adding revocation to an invoker should be trivial.

**sky.cactus** 04:01
Because it is imposing a limitation on a system at the EVM level.  This reduces the set of things one could build.

**ricmoo** 04:01
Like adding `permit` to an ERC-20 is trivial. But adding `permit` to an existing ERC-20 is difficult.

**sky.cactus** 04:02
The goal is to move as much logic to the higher layers as possible, and have the EVM be the most simplistic primitives possible.

**ricmoo** 04:02
That’s really the difference. When it turns out something has gone awry, there is some possibility to recover. Many bugs may not be immediately exploitable, or take time. During which I can revoke and stop the issue.

**ricmoo** 04:03
Exactly! I am not against that at all.

**ricmoo** 04:03
But the nonce in a transaction is very useful feature. It seems sensible to replicate it.

**ricmoo** 04:04
I want it to be clear I want this EIP. I just want a small level of additional assurances on it.

**ricmoo** 04:05
And if added, it would be something that would silence most existing complaints. And bring it into the realm of something I would be comfortable using.

**ricmoo** 04:05
In its current state, I don’t know I would ever use it. And I want to use it.

**ricmoo** 04:07
You said it’s easy to revoke from a invoker. But if there is a bug, it isn’t. There is no way to unsign it. Once deployed, it’s hard.

**sky.cactus** 04:08
If you give your keys away to a bad wallet there is also no revocation.

**sky.cactus** 04:08
This doesn't mean we should constrain keys in a way that makes it impossible to give them to wallets (if we could).

**ricmoo** 04:08
I think <@425279588009246720> ‘s point of adding an extra account access is the only good argument I’ve heard against it so far. But I think the cost to benefit is worth while. So, why not add something that vastly improves the utility?

**sky.cactus** 04:08
I would like to understand why you feel it is impossible to trust an invoker?

**ricmoo** 04:09
Ah true. But isn’t it nice to have the option to it give them away? 🙂

**ricmoo** 04:09
You write smart contracts. You know sometimes you make a mistake.

**ricmoo** 04:12
I’m not saying it’s not possible to write an invoker that is trustworthy. What I’m saying is once possible, there will be a lot of invokers. And some will be bad. And many people will use them. We shouldn’t just resort to telling users “you should have read the bytecode, sorry not sorry”. If we can improve the experience, let’s. 🙂

**ricmoo** 04:13
I limit my approves. I like that feature. People have the option to set max_uint. That’s fine. But the choice is there.

**sky.cactus** 04:13
That same argument applies completely to contracts on Ethereum.

**sky.cactus** 04:13
People are free to write good and bad contracts.  Many are bad.  Prudent users don't use the bad ones.

**sky.cactus** 04:14
People develop trust networks that help them identify good/bad.

**ricmoo** 04:14
It’s true. And when I sign a tx to a contract, I understand that contract can do anything, within reason. The `to` heavily influences the scope.

**sky.cactus** 04:15
And when you give your private key to a wallet or script or library, you similarly trust it with full account access.

**ricmoo** 04:15
The difference is about scope. All or nothing is not very fine grained. All or nothing with the ability to withdraw the all is a huge step up.

**sky.cactus** 04:15
Yet people delegate this trust all the time.

**ricmoo** 04:15
I don’t understand your argument. People sometimes do dumb things, so we should try to protect people? :p

**sky.cactus** 04:15
I think we are going to keep coming back to that you trust the EVM and client code and wallet code, but not invoker code.  I don't understand why you hold this difference.

**ricmoo** 04:17
I agree. People can do bad things. All I’m suggesting is let’s implement a system with the ability to anything, but also add the ability to take that ability away, in protocol, so that bugs (beyond protocol bugs) can be mitigated.

**sky.cactus** 04:17
It requires constricting the system.

**ricmoo** 04:17
I will trust invoker code. But not forever.

**ricmoo** 04:17
It doesn’t. It’s optionally constricted.

**sky.cactus** 04:17
Same argument can be made against smart contracts.

**ricmoo** 04:17
The system would work identically to the current eip. Zero restrictions.

**ricmoo** 04:18
But. In the future, if desired I can then impose a restriction.

**sky.cactus** 04:18
It is adding complexity to the EVM that could be added at a higher layer then.

**sky.cactus** 04:19
Just like overflow protection.  You could do that in the EVM, or you could do it in Solidity.

**sky.cactus** 04:19
The EVM should be as simple as possible, as complexity leads to bugs and cost of iteration, and we need the EVM to be bug free and low cost to maintain.

**ricmoo** 04:20
This is already a fairly large change. I think this can be done in a way which fairly minimally impacts the EVM. And the impacts are features we are adding soon anyways.

**sky.cactus** 04:21
This creates a default behavior of "to add something to the EVM, you need to show that the feature cannot be added at a higher layer.  If it can be, then don't add it to the EVM."

**ricmoo** 04:21
I mean, within reason. By that logic we should get rid of the `add` opcode. Turing complete only needs a single operation. But sometimes it’s useful to have a little extra complexity. 🙂

**ricmoo** 04:21
It depends on the feature.

**ricmoo** 04:22
This feature. Is epic. And could in of itself represent account abstraction.

**sky.cactus** 04:22
Yes, it adds a lot of functionality.  The implementation itself is quite small though.

**sky.cactus** 04:23
It is basically a secp256k1 check, set a flag, and a CALL opcode that reads that flag.

**sky.cactus** 04:23
Maybe a few more assertions along the way in there, because we couldn't move them to a higher level.

**ricmoo** 04:23
Yes. I think in my EVM it would be 10 lines of code. I also think I could make my change for an additional 5 lines of code.

**sky.cactus** 04:23
The first iteration of 3074 had a lot more checks.

**sky.cactus** 04:24
Every line is sacred.  No one line should be wasted.  🎶

**ricmoo** 04:24
Then we should go back to my single opcode evm. 🙂

**ricmoo** 04:25
`subneq`

**sky.cactus** 04:26
The goal isn't to be Turing complete, it is to be useful.  In fact, I weakly argue against Turing completeness as I think that isn't useful.

**sky.cactus** 04:26
Being able to write a program that doesn't terminate in finite time is not useful.  😄

**ricmoo** 04:27
Which is why we added gas. 🙂

**ricmoo** 04:27
We crippled Turing completeness, but in a useful way.

**sky.cactus** 04:27
There are vast classes of things you cannot do with a one opcode EVM.

**ricmoo** 04:28
Sometime it’s useful to add restrictions. Like… (broken record alert) being able to add a restriction to previously authorized unrestricted access. 🙂

**ricmoo** 04:28
The opcode goes from ecrecover+checks+call to ecrecover+sload+checks+call.

**sky.cactus** 04:30
SLOAD is incredibly expensive.

**ricmoo** 04:31
Which is why I said that was the only valid argument I’ve heard thus far. 🙂

**ricmoo** 04:31
Although, come to think of it, it is an sload of the sload of the account being called as, so the node from the state true has to already be loaded.

**ricmoo** 04:32
It’s a primed sload. So, only needs the additional gas associated with additional access.

**ricmoo** 04:32
I need to make a note of that.

**sky.cactus** 04:32
Still another DB lookup I believe.

**ricmoo** 04:33
The storage will be. But the expensive part is done. Since auth will need access to the EOA’s balance, I would assume? Not sure about the insides.

**ricmoo** 04:33
Anyways. I just want to open a discussion about this as a possibility.

**ricmoo** 04:34
I’m excited for 3074 and the cool things it does. I just worry that signing a message potentially becomes the same as revealing a private key.

**sky.cactus** 04:35
YES!  It 100% is the same threat model!

**sky.cactus** 04:35
Don't sign any invoker you wouldn't give your private key to.

**ricmoo** 04:35
And sure, I could put my private key in MM and it could leak it. Or I could have a hardware wallet that doesn’t use RFC6979, revealing my private key on the second transaction I sign with it. But those being attack surfaces doesn’t mean we shouldn’t try to reduce other attack surfaces.

**sky.cactus** 04:36
3074 is the ability to give code 100% access to your account.  It is a delegation primitive and should be treated the same as wallets in terms of trust/threat modeling.

**ricmoo** 04:37
I can, at the end of the day, delete MM. or wood-chipper the computer. Or feed the ledger so some scary animal. I have ways to mitigate possible issues.

**ricmoo** 04:38
Nonces are your friend. 🙂

**ricmoo** 04:38
ChainID is your friend.

**ricmoo** 04:38
Adding restrictions so you can predict how things will go down can be your friend. 🙂

**ricmoo** 04:41
You could even have a system where depending on the payload signed it will conditionally sload. So you could choose, a) give unrestricted access to the end of time, but save 200 gas per call, b) give revocable access, but it’ll cost you 200 gas per call.

**ricmoo** 04:42
I’m not necessarily proposing that. It’s just an idea, if the thought of an sload is of concern.

**sky.cactus** 04:44
The damage is done, MM/Ledger already has your keys.

**ricmoo** 04:44
It depends though. That’s the key. In light of a bug, it depends.

**sky.cactus** 04:44
Same with an invoker.

**ricmoo** 04:45
If I’ve only signed one tx with the ledger and discover the issue, I can wood chipper it. 🙂

**madeof_tin7509** 04:45
no way to univoke an invoker?

**sky.cactus** 04:45
There is if the invoker was coded for it.

**ricmoo** 04:45
That my suggestion. Something protocol level.

**madeof_tin7509** 04:45
So that too is at the implementation layer

**sky.cactus** 04:46
Yes, everything that can be delegated to implementation has been.

**ricmoo** 04:46
Opposed to trusting the contract. I think that’s the only debate right now. 🙂

**sky.cactus** 04:46
The EVM change is the smallest possible set that can possibly be made without removing possible functionality.

**madeof_tin7509** 04:46
an uninvoker at the protocol level sounds pretty okay to me. I haven't followed the discussion enough to have an informed opinion about it though.

**sky.cactus** 04:47
It adds complexity and cost for a feature that could be handled exactly the same way at the contract level.

**madeof_tin7509** 04:47
Yeah, I can see that.

**madeof_tin7509** 04:47
The applications will hopefully do the extra work to make sure it does work

**madeof_tin7509** 04:48
the app devs I mean

**ricmoo** 04:48
It’s bytecode. It can’t. Halting problem goodness. 🙂

**ricmoo** 04:48
The application can provably not prove it is safe.

**ricmoo** 04:48
*provably not prove

**ricmoo** 04:49
(Oh right. I can edit messages)

**sky.cactus** 04:49
You can definitely formally verify/prove an invoker has some particular behavior.

**madeof_tin7509** 04:49
I mean, there is a gas limit, and I imagine you can prove that functionality exists. It is whether or not we would believe the "audit" or proof that it has the functionality

**ricmoo** 04:50
So, it may be possible for a human. But an application cannot.

**sky.cactus** 04:50
You would need the same trust in any EVM layer solution.

**sky.cactus** 04:50
The common argument seems to be that people trust core devs to write code and don't trust wallet/library/contract developers to write code.

**ricmoo** 04:50
A human could possibly reduce to halts, doesn’t halt or undecidable. But that doesn’t sound right.

**sky.cactus** 04:51
The same is true for an EVM solution.

**madeof_tin7509** 04:51
Why couldn't an onchain test runagainst the invoker and see if the behavior is as expected?

**ricmoo** 04:52
Because you can construct a contract that will change its behaviour, depending.

**sky.cactus** 04:52
Formal verification is hard/expensive.  I think <@358385024573243393> wants to do that once for the EVM implementation and rely on it for all invokers.

**madeof_tin7509** 04:52
hmmm...

**ricmoo** 04:52
It can act all innocent and then jump out and scare you. Simplest example, “do the right thing before block X, then be malicious”.

**sky.cactus** 04:52
Doing so forces a particular behavior on all invokers, thus limiting the set of things that can be built and sacrificing EVM complexity for that guarantee.

**madeof_tin7509** 04:53
would something like this help or also be fooled. https://docs.ante.finance/antev05/

**ricmoo** 04:53
It has zero impact on invokers. They can still implement their own mechanisms.

**sky.cactus** 04:53
You cannot build an irrevocable invoker.

**madeof_tin7509** 04:53
Ah, so it would need to be audited and have verifiable code, and then run a test

**madeof_tin7509** 04:54
And any one of those things could be off and fool you

**sky.cactus** 04:54
Writing secure code is hard, I don't think anyone on either side of the debate disagrees with this.

**ricmoo** 04:54
That looks like a bug bounty (ish) thing? You could bootstrap invokers with bug bounties, but we still see things get through the cracks.

**madeof_tin7509** 04:55
Yeah

**sky.cactus** 04:55
The disagreement is on whether we should increase EVM complexity, and decrease the set of things an invoker can do, in order to only have to write certain secure code once (in the EVM).

**ricmoo** 04:55
So, I like your explanation Micah. I want the hard part done once and verified really well.

**ricmoo** 04:55
This also becomes functionality each invoker can choose to add themselves, or not. If they don’t, it still exists. And if they do, the can provide additional criteria.

**sky.cactus** 04:56
How do you construct a schelling fence for this line of thinking?  Add revocation, add chain ID checks, add X...

**madeof_tin7509** 04:56
It seems like one of those things optimizing against the intentionally malicious code is really difficulty. But, Is there something simpler we can do for the "we did something wrong on accident so please revoke our invoker please" ?

**sky.cactus** 04:57
We can add any amount of security in exchange for liberty.  Why stop at this one feature.

**ricmoo** 04:57
Add nonce. I don’t need any expiration, etc. I just have the ability to change a nonce.

**ricmoo** 04:58
Because I agree, we are trying to minimize complexity. A nonce is a huge win for nearly no code.

**sky.cactus** 05:00
Adds cost.  Adds complexity.  Adds no new functionality.  Removes possible functionality.

**ricmoo** 05:00
Doesn’t remove possible functionality.

**sky.cactus** 05:00
Removes irrevocable invokers.

**ricmoo** 05:00
Adds cost. Adds minimal complexity. Adds in-protocol functionality.

**sky.cactus** 05:01
You may not find that feature useful, but it is a feature that exists without hard-coding revocability.

**ricmoo** 05:01
We don’t need any of the precompiles. That could be done in-contract. There is use to moving those up a level.

**ricmoo** 05:01
Down a level?

**sky.cactus** 05:01
Precompiles reduce cost.

**madeof_tin7509** 05:02
The time it will take to get it right this once forever does seem like a bummer. If left to invoker standards they can be improved upon overtime.

**ricmoo** 05:02
It is so little code though.

**sky.cactus** 05:02
Precompiles are a trade of complexity for cost, and reducing cost adds new possible features (not otherwise economically viable).

**ricmoo** 05:02
And doesn’t change any aspect of the vm.

**madeof_tin7509** 05:04
Not a productive conversation avenue, so I deleted messages and changed my mind. 🙂

**ricmoo** 05:05
I guess I would compare it to chainId. It added some complexity, something that could have been done in contract. Every contract could have a "require(chainId == 1)" at the top. Solidity could slide this in and deployment could do it automatically, sliding in the right chain Id.

**ricmoo** 05:06
But having a chainId in-protocol is useful and I’m glad they did.

**ricmoo** 05:06
Haha. No worries.

**sky.cactus** 05:06
Chain ID can be done in contract, but not for plain ETH transfers.

**ricmoo** 05:06
I do like the fact you can fix typos. 🙂

**ricmoo** 05:07
So you would be against chainId if not for eth send?

**sky.cactus** 05:07
I have argued against chain ID in many places.  😄

**ricmoo** 05:07
Aiya.

**sky.cactus** 05:07
Like new transaction types *requiring* a chain ID.  I'm not a fan of that.

**ricmoo** 05:08
There needs to be balance between practical and theoretical. 🙂

**sky.cactus** 05:08
Though, in that case it actually does reduce the complexity to always require chain ID rather than having it optional, so my arguments are pretty weak on that front.

**ricmoo** 05:08
Haha. 🙂

**ricmoo** 05:08
I am happy the signature format was the same order. Made abstracting it easier.

**ricmoo** 05:09
Although, I think I still want to push for EIP-2098 in the next envelope.

**ricmoo** 05:09
Save that 1.5 byes per tx.

**ricmoo** 05:10
Anyhoo. I got excited at the ADC today. But I still have 4 test cases failing I should attend to. Ethers fully supports EIP-1559, but Etherscan and alchemy don’t, so I need to detect and throw if you try using it with them until next week.

**ricmoo** 05:11
But I’ll come back in tomorrow and try spreading some gospel of account storage nonces to get more feedback. 🙂

**sky.cactus** 05:11
Is ethers.js meant to be general purpose or Ethereum specific?

**sky.cactus** 05:11
Is the intent that you can use it on EVM-like chains?

**ricmoo** 05:11
General purpose. It still handles non-EIP-1559 chains.

**ricmoo** 05:11
Which is going to start sucking.

**madeof_tin7509** 05:12
oof, wishing you luck good sir

**sky.cactus** 05:12
We *really* need a capabilities feature for JSON-RPC.

**ricmoo** 05:12
It means things like effectiveGasPrice on receipts is optional. It will always be present in Ethereum.

**sky.cactus** 05:12
But that conversation belongs not-in-this-channel.

**ricmoo** 05:13
Yeah. But the typing is the problem.

**ricmoo** 05:13
Agreed. Ttys, y’all. 🙂

**samwilsn** 05:28
`AUTHCALL` doesn't currently support transferring ETH out of the authorized account, so I don't think there's any DB lookup at the moment.


### 2021-07-23

**trent_vanepps** 15:25
RUNE tried to do 3074 the bad way..

https://twitter.com/THORmaximalist/status/1418578191027933189?s=20

**trent_vanepps** 15:25
https://twitter.com/bantg/status/1418586485725532165?s=20

**lightclient** 15:26
oof


### 2021-07-26

**peter.davies** 08:21
That is embarrassing! The comment mocking Ethereum standards makes it worse.

**peter.davies** 08:24
The solidity docs have a similar transferTo function as an example of what not to do.


### 2021-08-14

**atoulme** 19:22
Is there a problem if authcall targets a precompile somehow?
I would just state in authcall: targeting a precompile address gets you an exit right away
either it's not particularly useful or it's a security risk down the road or for enterprise.

**atoulme** 19:23
also, precompiles are part of gas costs for berlin to see if the account is warm
the spec says:
```
if addr not in accessed_addresses:
    dynamic_gas += 2500         # cold_account_access - warm_storage_read
```
in besu for calls today
`boolean accountIsWarm = frame.warmUpAddress(to) || isPrecompile(to)`

**lightclient** 19:24
i'm not sure i understand the issue with `accessed_addresses`?

**atoulme** 19:24
so either precompiles are part of `accessed_addresses` and are always warm, like for normal calls, or they should be considered not possible to call.

**atoulme** 19:24
Just seeking extra clarity

**lightclient** 19:24
precompiles are part of `accessed_addresses` per EIP-2929 - we use the same terminology

**atoulme** 19:25
gotcha

**atoulme** 19:25
ok np

**atoulme** 19:25
so 1. precompiles are fair game to target with authcall if that ever is possible and 2. they go by same rules as EIP-2929 to be considered warm. Thank you for clarifying.

**lightclient** 19:26
yes exactly 👍

**atoulme** 19:33
am I right to read here that the gas cost changes are:
```dynamic_gas += 6700         # NB: Not 9000, like in `CALL`
```
And the 64th check?

Sorry, I'll go read the geth impl in a sec as well.

**lightclient** 19:35
yep - i forget why we used 6700 i think <@!415548822983278593> was the proponent for that

**atoulme** 19:35
the 64th check is already done

**atoulme** 19:36
so just change that constant to keep it a bit cheaper

**atoulme** 19:36
prob to go well with the auth opcode cost so it's roughly the same as a call

**lightclient** 19:38
the one really weird thing about 3074 gas calc is that if `all_but_one_64th < gas` then it throws instead of just sending `all_but_one_64th`

**atoulme** 19:44
ah

**atoulme** 19:45
I look forward to testing this 😓 any reference tests for this quite yet?

**atoulme** 19:46
I can also sync to your chain, but that's not exactly the greatest way to debug.

**atoulme** 19:46
ok lunch.

**lightclient** 19:47
unfortunately no 😦

**atoulme** 19:48
I guess I can build one

**atoulme** 19:48
I can test the happy path

**lightclient** 20:45
puxi back online (chain nuked though, msg me for eth): https://puxi.quilt.link/

**atoulme** 21:01
Does puxi have authcalls in its blocks?

**atoulme** 21:08
(prob not heh)


### 2021-08-15

**atoulme** 03:47
I got something going, but I guess I could use your geth test if I reuse the same vectors.

**atoulme** 03:48
I like your test, since you capture the caller which is indeed special for authcall.

**atoulme** 07:20
the static-nodes.json file for the puxi testnet uses a bootnode with the `quilt.link` host, which is not accepted by besu. I have to use an IP instead. Is `144.91.103.6` the right IP? It doesn't seem to take.

**atoulme** 07:40
looks like it's down?
```2021-08-15 00:40:16.557-07:00 | nioEventLoopGroup-3-1 | DEBUG | HandshakeHandlerOutbound | Wrote initial crypto handshake message to /144.91.103.6:12001.
2021-08-15 00:40:19.114-07:00 | vert.x-eventloop-thread-1 | DEBUG | RecursivePeerRefreshState | Bonding round timed out
2021-08-15 00:40:19.115-07:00 | vert.x-eventloop-thread-1 | DEBUG | RecursivePeerRefreshState | Iterative peer search complete.  1 peers processed over 1 rounds.
2021-08-15 00:40:19.347-07:00 | vert.x-worker-thread-5 | DEBUG | PongPacketData | read PONG enr from scalar
2021-08-15 00:40:23.797-07:00 | vert.x-worker-thread-8 | DEBUG | PongPacketData | read PONG enr from scalar
2021-08-15 00:40:26.158-07:00 | nioEventLoopGroup-3-1 | DEBUG | RlpxAgent | Failed to connect to peer 0xbfa4e628f8d2bca88e971142e58efe9ecb1e21b9bd702915089872168751dddba8bc2c116021265c6f17c5707de7ac033197fbf9af9ae3785a04e74e34f69cc5: java.util.concurrent.TimeoutException: Timed out waiting to establish connection with peer: 0xbfa4e628f8d2bca88e971142e58efe9ecb1e21b9bd702915089872168751dddba8bc2c116021265c6f17c5707de7ac033197fbf9af9ae3785a04e74e34f69cc5
```

**atoulme** 07:44
https://github.com/hyperledger/besu/pull/2636 is open if y'all want to review.

**lightclient** 15:55
<@!500419996652929044> could you try this enode? `enode://066c3f145a18b039e038fc01716e7257fbb143c39900faac68a26ab94dddbeadd0582f6ae28900e8e4b2addb6f1805ac0af0c252e60a7116996169c35619086a@144.91.103.6:12001`

**atoulme** 15:55
I can’t

**atoulme** 15:55
Need an ip

**lightclient** 15:56
updated

**atoulme** 15:56
That’s the one I tried :/

**lightclient** 15:56
yes, but this is a new enode key

**atoulme** 15:56
Ooh

**atoulme** 15:56
Ok

**lightclient** 16:00
looks like i'm able to sync to the sealer with a local node

**lightclient** 16:00
(not saying much though since no txs have been submitted since the network was restarted 😬 )

**lightclient** 16:05
lmk an address and i can send you some eth

**atoulme** 16:06
oh wow

**atoulme** 16:06
```2021-08-15 09:05:46.067-07:00 | nioEventLoopGroup-3-1 | DEBUG | DeFramer | Disconnecting because no capabilities are shared: PeerInfo{version=5, clientId='Geth/v1.10.8-unstable-49c69630-20210814/linux-amd64/go1.16.3', capabilities=[eth/66, snap/1], port=0, nodeId=0x066c3f145a18b039e038fc01716e7257fbb143c39900faac68a26ab94dddbeadd0582f6ae28900e8e4b2addb6f1805ac0af0c252e60a7116996169c35619086a}
2021-08-15 09:05:46.068-07:00 | nioEventLoopGroup-3-1 | DEBUG | RlpxAgent | Failed to connect to peer 0x066c3f145a18b039e038fc01716e7257fbb143c39900faac68a26ab94dddbeadd0582f6ae28900e8e4b2addb6f1805ac0af0c252e60a7116996169c35619086a: org.hyperledger.besu.ethereum.p2p.network.exceptions.IncompatiblePeerException: No shared capabilities```

**atoulme** 16:06
rough man

**lightclient** 16:06
oof

**atoulme** 16:06
can you enable eth/65 for poor old me

**lightclient** 16:08
haha if i can figure out how, yes

**atoulme** 16:10
yeah this is new!

**lightclient** 16:13
it's not immediately clear to me how to enable eth/65

**lightclient** 16:13
let me keep looking... as far as i can tell so far it should be enabled

**lightclient** 16:14
(clearly not what you're seeing though)

**lightclient** 16:19
lol, they merged this 2 days ago https://github.com/ethereum/go-ethereum/pull/23120

**lightclient** 16:20
let me see if i can rebase our 3074 branch against v1.10.7

**atoulme** 16:21
😢 oh man oh man

**atoulme** 16:21
we have a draft pr support for eth/66

**atoulme** 16:21
it's not ready at all for us

**atoulme** 16:21
I get it though, eth/66 is cool

**lightclient** 16:22
give me 20-30 minutes and i will restart the node with eth/65

**atoulme** 16:31
take your time, I'll be gone by then, brunch plans

**lightclient** 16:31
already done!

**lightclient** 16:32
good to go, whenever you're back

**atoulme** 16:32
w00t

**atoulme** 16:32
```
2021-08-15 09:32:27.820-07:00 | nioEventLoopGroup-3-1 | DEBUG | EthProtocolManager | Peer 0x066c3f145a18b039e0... has matching network id (224525), but non-matching genesis hash: 0x71e564c70b4463607db71e2bf233090d8e494fde2f372e464b95050ab80464d5
2021-08-15 09:32:27.823-07:00 | nioEventLoopGroup-3-1 | DEBUG | EthProtocolManager | Disconnect - Outbound - 0x10 SUBPROTOCOL_TRIGGERED - PeerInfo{version=5, clientId='Geth/v1.10.7-stable-3f9c67b8/linux-amd64/go1.16.3', capabilities=[eth/65, eth/66, snap/1], port=0, nodeId=0x066c3f145a18b039e038fc01716e7257fbb143c39900faac68a26ab94dddbeadd0582f6ae28900e8e4b2addb6f1805ac0af0c252e60a7116996169c35619086a} - 0 peers left```

**atoulme** 16:33
fun times!

**atoulme** 16:33
did you change extradata or timestamp?

**atoulme** 16:33
or is it me

**lightclient** 16:33
i loaded this genesis into the sealer: https://github.com/quilt/puxi/blob/master/geth/genesis.json

**atoulme** 16:34
ok

**lightclient** 16:35
<@!500419996652929044> are you on London? I did add that recently

**atoulme** 16:36
yeah the puxi hard fork is after london hard fork

**atoulme** 16:36
that's the difference in the genesis file

**lightclient** 16:36
```
> eth.getBlockByNumber(0)
{
  baseFeePerGas: "0x3b9aca00",
  difficulty: "0x1",
  extraData: "0x0000000000000000000000000000000000000000000000000000000000000000c0ffee61108b46c8b84c63df14e3a607ac981e930000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  gasLimit: "0xa00000",
  gasUsed: "0x0",
  hash: "0x71e564c70b4463607db71e2bf233090d8e494fde2f372e464b95050ab80464d5",
  logsBloom: "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  miner: "0x0000000000000000000000000000000000000000",
  mixHash: "0x0000000000000000000000000000000000000000000000000000000000000000",
  nonce: "0x0000000000000000",
  number: "0x0",
  parentHash: "0x0000000000000000000000000000000000000000000000000000000000000000",
  receiptsRoot: "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
  sha3Uncles: "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347",
  size: "0x277",
  stateRoot: "0x14e0c69774378b4bc3ff8c599f033545e54c7a3c91b5861a293d076226bb4270",
  timestamp: "0x60663018",
  totalDifficulty: "0x1",
  transactions: [],
  transactionsRoot: "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
  uncles: []
}
```

**atoulme** 16:36
not sure that accounts for hash

**lightclient** 16:37
london vs. non-london would probably be an issue since a non-london genesis wouldn't have the base fee field

**lightclient** 16:37
if you're on london though, i'm not sure....

**atoulme** 16:45
Had to run but will look tonight

**lightclient** 16:45
👍 enjoy non computer things

**atoulme** 21:45
still getting an issue with the genesis block, looking

**atoulme** 21:48
```
{
  "jsonrpc" : "2.0",
  "id" : 1,
  "result" : {
    "number" : "0x0",
    "hash" : "0xfaa0e8b4e5fc6fd08614eaca891d0cf2bdafb347f2a45261a5cee0b5e7799ba4",
    "mixHash" : "0x0000000000000000000000000000000000000000000000000000000000000000",
    "parentHash" : "0x0000000000000000000000000000000000000000000000000000000000000000",
    "nonce" : "0x0000000000000000",
    "sha3Uncles" : "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347",
    "logsBloom" : "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
    "transactionsRoot" : "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
    "stateRoot" : "0x14e0c69774378b4bc3ff8c599f033545e54c7a3c91b5861a293d076226bb4270",
    "receiptsRoot" : "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
    "miner" : "0x0000000000000000000000000000000000000000",
    "difficulty" : "0x1",
    "totalDifficulty" : "0x1",
    "extraData" : "0x0000000000000000000000000000000000000000000000000000000000000000c0ffee61108b46c8b84c63df14e3a607ac981e930000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
    "size" : "0x272",
    "gasLimit" : "0xa00000",
    "gasUsed" : "0x0",
    "timestamp" : "0x60663018",
    "uncles" : [ ],
    "transactions" : [ ]
  }
}

```

**atoulme** 21:50
size is different: 0x272 vs 0x277

**atoulme** 21:51
besu block is smaller because `baseFeePerGas: "0x3b9aca00",` is not included.

**atoulme** 21:56
fixed. Syncing!

**atoulme** 21:56
and synced. block 6125.

**atoulme** 21:57
Please send money to 0xC82a6220398714f74e2D929309F4c5B1D4f7b0f6

**atoulme** 21:59
Please review my PR, and let me know if it makes sense? And please let's deploy your contracts you use in testing? Happy to try to with remix

**atoulme** 22:30
I would need to craft the abi… I am bad at this.

**atoulme** 22:31
Is this something you could augment with sponsored tx? https://twitter.com/bantg/status/1426868131784531968?s=21


### 2021-08-16

**lightclient** 16:57
funds send `0xc4508b398b7733286e26e8b8c2e2fa6b475c1b1b639b9324d4e8de7878f2bc1f`

**atoulme** 18:52
woohoo


### 2021-08-18

**atoulme** 04:03
did you folks find a way to deploy a contract? I am synced up to head with no problems.

**lightclient** 14:10
<@415548822983278593> did you deploy that contract?

**ansgar.eth** 14:52
Ah sorry, had some small problems connecting to the testnet, didn't get to it yet

**ansgar.eth** 14:52
should be good now though

**ansgar.eth** 14:52
so will send a 3074 tx likely within the next few min

**ansgar.eth** 15:34
chain now includes a 3074 tx

**ansgar.eth** 15:34
at height 21875

**ansgar.eth** 15:41
I am definitely curious now if we knocked you off the network, <@!500419996652929044> 😉

**atoulme** 15:41
you most likely did, but my laptop is closed...

**ansgar.eth** 15:46
well, sooner or later you (and we) will find out! Enjoying the suspense until then...

**ansgar.eth** 15:47
Schrödinger's node

**atoulme** 15:51
<@!415548822983278593> what time is it for you? Do you want me to go find out now? That can be arranged

**ansgar.eth** 16:16
Haha, it is 6pm for me. But no need to rush, this is just my curiosity speaking. Just report back whenever you happen to next look at your node!

**atoulme** 19:38
yep, it failed! Now on to fixing 🙂

**ansgar.eth** 19:58
I guess was to be expected. Good luck!

**ansgar.eth** 19:59
Also there is certainly a small chance our geth implementation is at fault, say in some non-obvious part like the gas calculation. we don't yet have great test coverage...

**ansgar.eth** 20:00
but I did have a look at the tx result, and at least the core signature verification + authcall worked as expected


### 2021-08-19

**atoulme** 04:07
and it's fixed

**atoulme** 04:07
the problem was besu not liking the tx had a brand new account never used before.

**atoulme** 04:23
If you want to try it out at home, it's fairly easy to assemble with my branch, and run with `--network=puxi`

**atoulme** 04:24
`./bin/besu --data-path=/tmp/foo --network puxi --fast-sync-min-peers=1 --sync-mode=fast --logging trace --rpc-http-enabled --rpc-http-cors-origins='*'` for a complete set

**atoulme** 04:25
Would you like me to continue running a besu node, or anything you'd like to do on puxi, let me know. I am going to stop the work there for a bit.

**atoulme** 04:45
let me explain again the problem I hit

**atoulme** 04:46
You used an account that was never in existence to send from. Usually, you'd expect the account to have received eth before it can send. Besu has a notion of non-existent account, which is a bit weird. Creating an account has to be explicit.

**ansgar.eth** 12:18
oh interesting, so not 3074-specific at all. wouldn't that be a problem with besu on all networks with genesis allocation then though?


### 2021-08-20

**atoulme** 13:16
no during genesis we create the initial accounts

**atoulme** 13:16
anyway it's a rather internal detail of Besu, and everything else worked

**atoulme** 13:16
<@!415548822983278593> interested in how you crafted your contract, because now I'd like to build a faucet based off EIP-3074

**atoulme** 13:16
so we can push it on the puxi network.

**atoulme** 13:17
Mind you I can get you a regular faucet going in general, and ethstats, and more. If you're interested.

**atoulme** 13:18
let me explain why I think a faucet is interesting here, but I guess you'd know already

**atoulme** 13:18
1. You can call in the faucet with your brand new account, and ask for money

**atoulme** 13:20
2. The faucet can now do its own job of keeping track of which addresses it sent money to, store a record on chain or send an event.

**atoulme** 13:21
3. ok, now that's a bit out there, but we could even have the signed message you send into auth be formed after a signed message that's taken after the private key of the wallet account, thereby having the ability to only allow calls if we are authorized by the faucet.


### 2021-11-08

**cbrzn** 18:50
hey guys noob question here: what's the difference between batched transactions and meta transactions? (sorry if this is not the right place to ask this)

**lightclient** 19:11
meta-txs are basically anything where there is a outer protocol tx that wraps some inner arbitrary behavior - typically authenticated with `ecrecover`

**lightclient** 19:12
batched txs are generally a subset of meta-txs, but it's possible that a protocol tx type could support batches


### 2022-01-14

**chaserxy** 15:07
a meta-question: with the Gas Station Network and `permit`-style methods in token contracts (https://github.com/makerdao/dss/blob/master/src/dai.sol#L122) already exiting for a long time, why are metatransactions still an unsolved problem?

**lightclient** 15:54
<@!451873750502342686> there are many more problems beyond just sending tokens without an approval

**lightclient** 15:55
even if there weren't, `permit` doesn't work with early ERC-20 tokens

**chaserxy** 16:09
<@!543900561460822016> that's for sure. but how about GSN?

**lightclient** 16:25
GSN requires either i) everyone deploy a smart contract wallet or ii) every contract supports GSN

**chaserxy** 16:33
I see. that's quite limiting. in i), does "everyone" mean every user?

**lightclient** 16:39
every current and future EOA user


### 2022-01-16

**Deleted User** 15:02
<@&595685821026271242>


### 2022-01-20

**samwilsn** 22:48
So some questions and avenues that need exploring for EIP-3074:

**samwilsn** 22:48
- Should we add an address field to `AUTH`? Would use a bit more memory, but would be way more compatible with a Smart Contract Wallet future.

**samwilsn** 22:49
- Does 3074 make sense at all in a smart contract wallet world?

**samwilsn** 22:50
- `AUTHUSURP` (https://twitter.com/_SamWilsn_/status/1482057405219364868)


### 2022-01-21

**sky.cactus** 07:01
Can you go into detail/give a very brief refresher for those of us who haven't been thinking about 3074 for months?

**sky.cactus** 07:03
This is interesting.  I generally like it.

**sky.cactus** 07:03
I don't think we need AUTHUSURP though?  We just need a mechanism for writing code to an EOA.

**sky.cactus** 07:05
```py
sender = ecrecover(transaction)
if transaction.to == sender && transaction.data.length != 0:
    sender.code = evm.execute(transaction.data)
```

**sky.cactus** 07:06
Wouldn't even need a new transaction type or anything, just change the behavior of what happens when you send-to-self with data provided (right now the data is essentially ignored I believe).

**sky.cactus** 07:07
In combination with EIP-3607, this would functionally convert your EOA into a contract.

**sky.cactus** 07:07
It is a one-way trip, so be sure to get it right!

**samwilsn** 07:20
As specified, `AUTH` recovers the address from the ECDSA signature.

If, instead, we pass the expected address into `AUTH`, we can support smart contract wallets pretty easily: if there's code, call into it; if there isn't, do a recover and assert.

**samwilsn** 07:21
True! `AUTHUSURP` is just an idea we were spitballing to accomplish exactly that.

**sky.cactus** 07:24
Hmm, post EIP-3607, what happens if you self destruct a contract?

**samwilsn** 14:23
Quoting from the rationale section:

> A contract can self desctruct, with the stated intention that ERC20s (or other tokens) in the contract would be burned. However, they can now be accessed by a key for that address.

☝️ is explicitly left as an attack vector, so I assume once self-destructed, code can be redeployed.

**axic3354** 14:25
I'd like to explore https://hackmd.io/@axic/HJKDHbUpF which depends on a working `valueExt` 😅

**axic3354** 14:27
With regards to https://ethereum-magicians.org/t/validation-focused-smart-contract-wallets/6603/3 back months ago I was thinking about a system contract ("precompile") which either can create this assumed account, or more interestingly just fill out storage slots of the EOA while the code is just assumed to be part of the EOA.

**axic3354** 14:29
An opcode to deploy to an EOA works just as well, but if it is fully generic that may or may not open up more questions how EOAs can change. Maybe too risky at milestone 1. Could also just have the generic opcode but initially restrict the codehash which can be deployed to a "standard known EOA contract" and open it up later.

**samwilsn** 15:01
I like that last option

**axic3354** 15:11
Hmm actually, in 3074 an EOA can behave both as an EOA and as a contract (if executed via auth). Was there any analysis about this duality or only about recipients checking for "is this an EOA"?

**sky.cactus** 15:12
My hope is that it breaks them all.

**sky.cactus** 15:13
Breaking "is this an EOA" checks is one of the reasons I'm a big fan of 3074.

**axic3354** 15:14
Yes, but with 3074 the same account can be both.

**lightclient** 15:17
The main analysis that was done was how this affected weak flash loan protection (`tx.origin == msg.sender`) checks - https://docs.google.com/document/d/1itvPn7BhZ9N8h27d1Ig5C86_FZpyG5_cdpsuPJYmb-o/edit


### 2022-01-22

**axic3354** 21:51
Here's a related comment regarding NFTs: https://ethereum-magicians.org/t/eip-721-vs-eip-3074-smart-contract-wallets-what-will-happen/8075

<@!301186049323958275> you'll be happy to comment here about the uselessness of EOA checks 🙂


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>


### 2022-04-13

**samwilsn** 20:56
https://ethresear.ch/t/a-brief-note-on-the-future-of-accounts/12395


### 2022-06-28

**.vbuterin** 10:28
Just realized this channel exists

**.vbuterin** 10:28
https://notes.ethereum.org/@vbuterin/account_abstraction_roadmap

**.vbuterin** 10:28
Should paste this here too for completeness


### 2022-08-25

**xinbenlv** 10:38
Maybe this is the channel to ask the question, is there any channel to discuss BLS12-381 for use case of EOA?

**ralexstokes** 14:52
i think if anything we want to move towards smart contract wallets / account abstraction features where we don't need to worry about extending EOAs with bespoke functionality

**ralexstokes** 14:52
do you have a particular use case for EOAs that requires BLS12-381?


### 2022-09-03

**.vbuterin** 20:31
right, the only EOA-focused EIPs that we need would be EIPs to help EOAs self-upgrade into smart contract wallets


### 2022-09-04

**alphavibes** 05:15
Guys, is anyone aware of EIP 3074? I'm looking for some help around authentication and bulk transactions.
 https://eips.ethereum.org/EIPS/eip-3074


### 2022-09-05

**lightclient** 00:23
I have heard of it


### 2022-09-12

**osas_enehizy** 20:12
Cant we make wallets more like mina protocols zkapps, where code leaves offchain and code is proven by a verifier contract onchain.. Maybe that makes smart wallets cheaper..


### 2022-09-13

**sky.cactus** 09:57
I have a hypothetical design (in my head) for a blockchain like this.

**sky.cactus** 09:57
You need to change the state model though.

**sky.cactus** 09:57
And things get complicated, but not impossible, with publicly shared state (like AMMs).

**sky.cactus** 09:58
For personal state, one can just have a "root" as their state and their personal state can be stored entirely off-chain.  One can then imagine tools (like tokens) being able to write to section of the user's personal state according to well defined rules.

**sky.cactus** 09:59
The token rules don't need to be available off-chain, only the root that allows proof verification, and the user's state (like their token balance) also doesn't have to be on-chain anywhere as the user could keep that private.

**sky.cactus** 09:59
For public state (like AMM liquidity pools) you would still need some mechanism for publicly shared storage.  However, I think you can clear a *lot* of state off-chain with this model.

**sky.cactus** 10:00
Your L1 needs to be a generalized proof verifier (like StarkWare's generalized proof verifier).

**sky.cactus** 10:01
When two people want to do something (like send a balance from A to B) you would only need to verify a proof of a well known ZK program that subtracts the balance from one user and adds to the other user.  This can be done with recursive proofs such that neither user needs to know the other user's balance.  They each independently prove that they adjusted their balance correctly, then the recursive proof proves that they both did this and on-chain that single recursive proof is what is validated.

**lapdo** 14:22
Hey everyone, I have recently started writing my MSc thesis on the Quantum Threat and Ethereum, but currently i am still writing my research proposal. I will be analysing the current cryptography methods that are used in Eth and see how one would be able to make the network quantum-safe by integrating the appropriate post-quantum cryptography methods (e.g. the four finalists announced by NIST and potential other ones that are relevant). After this, i will look at technological barriers for implementation (compatibility, trade-offs etc.), while also looking into organisational obstacles (soft/hard fork). Is there anyone in here that can give me some advice/guidance on this particular topic. Thank you very much!!


### 2022-09-24

**frozenfire.eth** 17:28
I'm thinking through how one would standardize efficient consumable recipient addresses for use in ZK account abstraction.

In my conception of this, one would provide a sender a predictable address, which forms a commitment for a contract whose init code acts as nothing more than a proof verifier that sends its balance to a specified address when a valid proof is provided.

So a recipient would take the standard init code for this contract, and would hash it with other predictable CREATE(/2) parameters in order to generate the address which such a contract *would* be deployed to, but doesn't deploy it.

They provide that address to a sender, who sends ETH/tokens to the uninitialized address. The recipient can then later execute (or have a third party execute) the CREATE op + consume call.

**frozenfire.eth** 17:30
The purpose of this would be to enable pooled contract wallets to have non-identifying recipient addresses, without requiring senders to conform to a non-standard/dynamic recipient address specification - maintaining backwards compatibility.

**frozenfire.eth** 20:40
Working on a proof of concept for this: https://github.com/TheFrozenFire/slurp


### 2024-01-23

**lightclient** 15:42
<@&595685821026271242>


### 2024-02-15

**timbeiko** 16:04
Who should we make sure is there at the EOA breakout? 
- 3074 champion (<@543900561460822016>?)
- 5806 champion (<@278099318647422977> ?)
- 7553 champion (<@415548822983278593> <@489256758989029405>?)
- 4337 champion (<@727296082484265073>?)
- A few wallet devs (<@689161464829050960>, suggestions?)
- A few contract devs ( <@695340005505106091>, suggestions?)

**hadriencroubois** 16:05
When is that happening ?

**timbeiko** 16:06
Ideally next week, and probably needs to happen before Feb 29th if we want a chance of including something in Prague 🙂

**timbeiko** 16:08
Some potential times without other protocol calls, please emoji-react on those that would work for you:

1️⃣ Feb 20 14 UTC
2️⃣ Feb 21 15 UTC
3️⃣ Feb 23 14 UTC
~~4️⃣ Feb 23 15 UTC~~
5️⃣ Feb 26 15 UTC
6️⃣ Feb 27 14 UTC
7️⃣ Feb 28 14 UTC (cutting it close...!)


### 2024-02-16

**yperbasis** 10:21
Could we also have someone (<@727296082484265073>?) champion the alternative EIP-3074? https://ethereum-magicians.org/t/a-case-for-a-simpler-alternative-to-eip-3074

**lightclient** 14:34
imo 5806 is a much more coherent version of this, i don't think it makes sense to make commits this structured within the evm

**justinleroux** 16:45
Will the link for the call just be shared here or do we need to opt in to get a link? A few people from our team would like to listen in depending on the time selected.

**timbeiko** 16:49
I'll share it here!

**timbeiko** 16:50
Seems like the 28th is the most popular option. Unless there are objections in the next couple hours, I'll update the Github issue with that time 🔜 !

**justinleroux** 16:51
Same day as Pragma Denver - I'll find a quiet spot to listen in though.  Thanks!

**_shemnon** 17:34
For EthDenver that equates to 7am local time, still on standard time.

**timbeiko** 19:32
Finalized the date here, and added the call to the Protocols calendar: https://github.com/ethereum/pm/issues/962


### 2024-02-17

**yoavw** 21:02
I agree.  imo there's no need to discuss my old proposal and I'd rather focus on 5806:
- It's cleaner than my old 3074-alternative proposal while providing the same benefits.
- It doesn't "change the rules" (unlike 3074).  The user remains in control, signs every transaction instead of a potentially-perpetual auth.
- Intuitive for users (https://en.wikipedia.org/wiki/Principle_of_least_astonishment) - like running a script in the EOA now, rather than authorizing a script to always have access to the EOA.
- Has the best UX for the most desired use case - batching:
  - No need to sign the batch twice.  Only sign the transaction (as opposed to signing both an EOA transaction and an AUTH to a batching invoker).
  - Smaller calldata. Only one signature (like any EOA transaction), and no "commit".  Cheaper on rollups.

Another thing I think we all agree on, is that some form of EOA batching is needed, sooner rather than later.  Our opinion may differ on whether the right way is 5806, 3074, or some other batching method, but clearly some method is needed.

**yoavw** 21:05
I'll be on a flight to EthDenver during that time, and so will the rest of my team, so none of us will be able to be there.  Any chance we could do one of the other slots?  I can do any of them.  Looks like Feb 26 is equally popular.


### 2024-02-18

**sky.cactus** 04:41
Why do you think that batching is the "most desired use case"?

**sky.cactus** 04:42
The big win of 3074 IMO is that it can essentially convert an EOA into a contract wallet of sorts.

**yoavw** 19:13
At least that's the indication I've seen on Twitter and other media, and the feedback from wallet devs.

**yoavw** 19:19
IMO it doesn't convert the EOA to a contract.  It lets you authorize a contract (or any number of contracts) to run in the context of the EOA, but it doesn't revoke the key, so the "contract" may still make arbitrary calls using an ECDSA key.  E.g. if you authorize a Gnosis Safe invoker and require 2/3 signers, the original ECDSA key can bypass it.  And in that sense, 5806 is similar.  It lets you execute any contract in the context of your EOA, while still keeping it an EOA.  The only difference is that in 5806 you explicitly sign an instruction to execute that contract (once), and in 3074 you authorize the contract to run in your EOA at any time in the future, any number of times.

**sky.cactus** 19:20
3074 is a more broad primitive that provides more opportunities for novel use cases than 5806, which is more constrained.

**yoavw** 19:22
Yes, that's intentional.  It attempts to preserve the principle of least surprise, not turn the EOA to a hybrid EOA+contract.

**sky.cactus** 19:22
I think that is the crux of this disagreement.  Should we build a narrowly targeted tool that solves one or more well defined problems, or should we build a new primitive that can solve a larger set of problems but comes with a larger attack surface to go with it.

**yoavw** 19:23
Right.  That's the crux of it.  IMO we can get most of the benefits with much less footgun, and in parallel move the ecosystem to smart contract accounts where they get the full benefit without the footguns.

**sky.cactus** 19:24
It is not clear we'll ever get real account abstraction.  People have been trying to solve it for almost a decade now.

**sky.cactus** 19:24
I think it is solvable, but maybe not on Ethereum.

**sky.cactus** 19:25
So I don't think we should treat AA like it is a thing that will definitely happen.

**yoavw** 19:25
With 3074 you can get some benefits that 5806 doesn't offer, but they'll still be inferior to an actual AA.  For example, consider social recovery.  5806 can't do it.  3074 can semi-do it.  You can have an invoker that transfers your assets, but you can't use it to regain access to the account and rotate the key.  With full AA, you get real social recovery

**sky.cactus** 19:25
I agree that full AA would be good to have.

**yoavw** 19:27
I think real AA is attainable.  Even erc-4337 with all the inefficiencies coming from not being a part of the protocol, gained enough tranction to have ~3M accounts (https://www.bundlebear.com/overview/all) and quite a lot of daily UserOps.  With a protocol level solution like RIP-7560 we could take it all the way.

**yoavw** 19:28
but this is not to say that we should wait for full AA and not support EOA features like batching in the meantime.  I do support solving the immediate use cases.  I just think that 5806 is a safer way to do it while we figure out full AA.

**yoavw** 19:31
And of course there's the decentralization / censorship-resistance angle.  With 3074 you can solve some use cases, but UX will only make sense when using a relay, and it's going to be a centralized relay due to inability to mitigate DoS vectors.  We'll get users accostumed to UX that is only attainable via centralization.  IMO we should offer the same functionality in a way that considers censorship resistance from the start.  So 5806 offers batching and delegation without requiring a relay, because the EOA is still the one performing the transaction.  With 3074, assuning you're not going to sign twice for each transaction, you're likely going to use a centralized relay to send batches.

**lightclient** 23:56
> but UX will only make sense when using a relay, and it's going to be a centralized relay due to inability to mitigate DoS vectors

I don’t think this is true at all. You can certainly build a 3074 invoker that looks like the entry point contract. I also don’t see why you can expand 3074 to support user ops from an EOA. It might even be possible today w some trickery


### 2024-02-19

**lightclient** 00:00
> For example, consider social recovery.  5806 can't do it.  3074 can semi-do it.  You can have an invoker that transfers your assets, but you can't use it to regain access to the account and rotate the key.  With full AA, you get real social recovery

What is “real” social recovery? You can definitely have an invoker which allows you to delegate full control of your EOA account to another signer. That can be gated by the recovery mechanism of your choice. They only difference is you can’t revoke the EOA key. But i think if you’re concerned about stolen keys instead of lost, you should just migrate (or maybe upgrade via 5003)

**yoavw** 01:12
Yes, you could implement 4337 accounts on top of 3074 and it would even be quite efficient.  https://notes.ethereum.org/@yoav/eip-3074-erc-4337-synergy
However, is that the way you see people using 3074 when they want batching, or will they just use a centralized relay?  Users are like water, they'll take the path of least resistance.  We should make the path of least resistance as safe and decentralized as possible.

**yoavw** 01:17
By real social recovery I mean being able to regain access to the account while revoking the lost/stolen key.  A basic feature that any smart contract account can offer, but an EOA can't.  You could make it not-EOA using 5003, but then you're no longer using 3074 or any EOA feature, and you need a separate EOA to use the account (or use something like 4337 to access it).
Social recovery minus key revocation, is something we can also do with MPC or even SSS. No need for a consensus change.  But I think key revocation is important.

**yoavw** 01:21
However, I think we're deviating from the current discussion.  We're not talking about enshrining 4337 in Prague.  We're talking about enshrining 3074 or 5806.  The point I was trying to make is that 5806 gives users most of the benefits with few of the risks/footguns.  It doesn't give full social recovery but neither does 3074.  Either way we'll still need something like 5003 to migrate accounts in order to do key rotation.

**sky.cactus** 09:49
If we implemented 3074 at the ethereum client level, and then some reputable group (maybe even the core devs) designed, tested, built, and deployed a specific invoker that was constrained to just the features of 5806, would that not be functionally the same as just enshrining 5806 at the client layer with the exception that someone in the future could use 3074 to do *additional* things later?

**sky.cactus** 09:50
For the vast majority of users, one could imagine just telling them "use this specific invoker only, never use any third party invokers".

**sky.cactus** 09:50
And wallets could, similarly, limit invokers to only that one core-dev-authored invoker.

**yoavw** 12:34
Yes, if we limited it to only an invoker that behaves like 5806, it would be *almost* equivalent to 5806, just more expensive due to having two signatures and a commit in each transaction.

**yoavw** 12:36
Yes, assuming the protocol or the wallet prevents them from using any other invoker, so they can't be tricked into signing an auth that will come back to bite them.

**yoavw** 12:38
The problem with doing it at the wallet level is that it'll de-facto limit innovation to the big wallets.  Suppose a popular wallet writes a couple of invokers, and a less popular one writes others.  Which ones will dapp developers make calls to?  Isn't it likely that they'll favor invokers used by the most popular wallet and ignore any other (since other invokers won't be usable by most users)?

**sky.cactus** 13:14
IIUC, the dapps wouldn't have anything to do with the invokers.

**sky.cactus** 13:15
Wallet A could use Invoker A and wallet B could use invoker B and the dapp would still just interact like normal without any changes from what they do today.

**sky.cactus** 13:17
For example, when the dapp connects the wallet will return an address.  The provided address may have an invoker approved for it, but the dapp would have no knowledge of this.  When the dapp submits a transaction the wallet *may* choose to not publish the transaction immediately and instead queue it up for batching (for example), or *may* choose to have the gas paid for by some fee payment network rather than the user directly.  The dapp would not be aware of any of this unless they inspected the chain after the transaction was mined.

**yoavw** 16:19
I thought the primary reason for both 3074 and 5806 is UX improvement.  If the dapp is not aware of it, will it really improve its UX?  The use case that 3074 advocates have been talking about on twitter is batching, e.g. approve+transferFrom.  If the dapp doesn't know that the EOA is capable of batching through an invoker, won't it send two transactions separately, one for approve and then one for transferFrom?  I thought the way it's supposed to work, is that the dapp will be aware of it and send a transaction that uses batching.  And batching is just one example.  Dapps may improve their UX in different ways by being able to run code in the account.  They can only do so if they're aware of the code that can run in the account.  How is it going to work otherwise?

**sky.cactus** 16:20
There can (and should) be a method like `wallet_submitBatch` that apps can call against the connected wallet.  This would sign and submit transactions as a bundle/group, using whatever mechanism makes sense for the particular wallet.  If it is a contract wallet that may look different from an EOA which may look different from something else.

**sky.cactus** 16:21
Generally speaking, 3074 invokers should **NOT** be added by random dapps.  It is an incredibly trusted operation, on the order of giving away your private key.  Only wallets should be instantiating invokers generally.

**yoavw** 16:23
I agree that we definitely need a `wallet_submitBatch` that is implementation-agnostic.  But batching is one UX improvement.  Are we going to add an RPC for each new UX improvement when one or more invoker enables it?

**fivedogit** 16:24
"EIP-2938 defines a very mature alternative approach to Account Abstraction. However, it does not translate well to the architecture of ERC-4337 that is being used in production without any protocol changes. Therefore, the implementation of EIP-2938 will not benefit as much from the production experience gained by using ERC-4337 and from maintaining backward compatibility with it."
I am definitely not as educated on this entire subject as others here but, philosophically, this seems like incorrect thinking.

**fivedogit** 16:25
If we're gonna enshrine AA in the protocol, make it as optimal as it can be without regards to some ERC consensus (4337) that very few used.

**yoavw** 16:25
Yes, that's a part of my concern.  It's a pretty massive footgun so I wonder if we can't get most of the benefits without something that powerful.  And if the way to mitigate it is for wallet devs to whitelist their invokers, I think it's going to limit some use cases since we're not goint to add an RPC for every new functionality.

**fivedogit** 16:25
Seems like redesigning the foundation of a huge construction project just because you slept in a tent on the construction site a few times.

**sky.cactus** 16:27
We *definitely* shouldn't be exposing invoker additions to dapps.  It is nearly like giving dapps private keys.

**sky.cactus** 16:28
3074 gives *wallets* the ability to give enhanced features to their users.  Some of these things may require new JSON-RPC methods that dapps can use to communicate additional information to wallets (like `wallet_batchSubmit`), and some enhancements will be entirely transparent to the dapp layer.

**sky.cactus** 16:29
3074 is just a foundational enabling technology, and the idea is to leave it to the wallet layer to figure out how best to deploy and leverage that technology.

**sky.cactus** 16:30
Even if we went with 5806, there would still need to be a mechanism for dapps to communicate the desire to batch to the wallet.  In that case, it would require a whole new transaction type which requires even more broad support to function correctly.

**yoavw** 16:32
1. By "very few" you refer to the ~3M deployed accounts and ~11M transactions?  I think it's a pretty good indication that we're in the right direction.
2. EIP-2938 was great but its validation restrictions were far harder to deal with, than 4337.  E.g. no access to 3rd party storage.  Therefore building a 4337 account is easier than 2938.
3. There were network-level DoS vectors not mitigated by it, which are mitigated by 4337 and 7560.
4. Not sure about the relevance of this comparison right now, since we're not talking about enshrining either 2938 or 7560 at the moment.  The discussion is about adding capabilities to EOA via 3074 or 5806.

**yoavw** 16:34
Aside from batching (for which 5806 offers better UX), what other UX improvements do you see 3074 bringing to dapps?

**fivedogit** 16:36
My point is simply "go big or go home". Whatever is chosen if anything should solve the problem thoroughly, elegantly and finally. Half-measures just create more tech debt down the road. I'm not in a position to advocate for/against any one solution over any other. Just making a philosophical point counter to the principle of least astonishment.
Anyway, I'll hush now.

**fivedogit** 16:37
BTW, what's the EIP that proposed smart contract drop-ins for every EOA? The wholesale conversion to smart contracts only?

**sky.cactus** 16:38
Recovery from loss is a pretty big one.

**yoavw** 16:39
Until recently I was of the same opinion - that we need to have one solution for everything.  But seeing the growing demand for EOA batching, and the need to eliminate the unsafe use of ERC-20 approvals, convinced me that we may need an intermediate solution for EOAs until we have full AA.  Would it make sense to shelve it for now until we figure out full AA?

**sky.cactus** 16:40
"Spenders" is another.  This is something that wallets may expose to dapps with something like `wallet_requestSpendingOf(token, amount)`.  This would give a particular contract the ability to "spend freely" within some well defined constraints, without having to give up your private key.

**yoavw** 16:40
You mean "assumed code"?  We've been discussing it but I don't think we have an EIP for it yet.  There are EIPs for adding code to the account, e.g. 5003, or SETCODE. or EIP-7377 migration transaction

**sky.cactus** 16:41
Very similar to approve, but with programmable constraints applied by the wallet.  An invoker, for example, may give contracts a way to spend that is constrained by time, or require sign-off by an independent (but automated) third party.

**lightclient** 16:42
I pretty much agree with everything Micah is saying here. And yes I think we will need new RPCs for any wallet functions we expect dapps to interact with for exactly the reason we don’t want to enshrine an invoker vs smart contract wallet, etc

**yoavw** 16:42
but we can't do full account recovery with 3074.  We can regain access in order to move the assets if the key is lost, but we can't revoke a stolen key.  Wouldn't it be better to have a complete solution, such as using keystores?

**lightclient** 16:43
If your key is stolen, you should already consider your funds gone. If you have time to transition the key, you have time to migrate the assets. Migration is worse in UX terms, sure, but it’s a weird line to draw in the sand “3074 can’t do full account recovery”

**yoavw** 16:44
Couldn't we implement that with approvals, for anything except native eth?

**sky.cactus** 16:44
You are correct, AA is superior but may never come.  3074 is about as close as we can get to AA without *actually* solving the problem of AA.

**yoavw** 16:45
If 3074 really adds a lot of use cases, will we have an explosion of new `wallet_` RPCs to support all of them in a non-invoker-specific way?

**sky.cactus** 16:45
The idea is that the wallet (something you trust much more than a dapp) would apply the constraints.  I you trust the dapp, then approve-all works fine today.

**lightclient** 16:45
we should already have this for smart contract wallets

**lightclient** 16:46
it’s really unrelated to 3074

**sky.cactus** 16:46
There are some hypothetical things that will require new `wallet_*` methods to be useful.  Others can be entirely wallet side.

**lightclient** 16:46
exactly, eg social recovery probably has direct wallet integration so no need for standard rpc

**sky.cactus** 16:47
As lightclient said though, many of these are necessary regardless of *how* we achieve them.  `wallet_batchSubmit` is a method that should be standardized today, even without 3074 or 5806.

**sky.cactus** 16:48
(you can do batch submissions via builder relays already, but dapps don't have a way of communicating such desire to the wallet at the moment)

**yoavw** 16:48
Yes, your *current* funds are gone if not locked somewhere.  But once you rotate the key, the account is safe again.  Sometimes you can't change the address because you're locked into some protocol.  E.g. the withdrawal address of your validators.  If your withdrawal account's key was stolen, no funds are stolen yet because the validators are still active.  But as soon as they exit, your funds are gone.  Whereas if you could rotate the key, you'd be safe.  How do you see 3074 solving that?

**sky.cactus** 16:48
It doesn't.  But neither do contract wallets.

**lightclient** 16:48
5003

**fivedogit** 16:48
Are you saying you think true AA is technically unsolvable or unsolvable due to tech debt, expectations, social reasons?

**sky.cactus** 16:49
Unless your contract wallet has a mechanism for hostile takeover of the account from the primary signer.

**sky.cactus** 16:49
A bit of all of the above.  It has been a while, but IIRC account abstraction requires address space extension, which is *incredibly* hard to do on a live chain like Ethereum.

**sky.cactus** 16:49
(I may be misremembering though)

**lightclient** 16:50
if you’re using 3074 you should bury your hardware wallet with the pk in the backyard and use a delegated signer day to day

**yoavw** 16:50
I meant the specific "spender" use case you described.  If you authorize a contract to spend up to a certain amount based on its logic, does it matter if it's done through an AUTH or through an approval?  Either way it'll only spend your funds according to its logic

**sky.cactus** 16:50
My wallet (whom I trust) would provide protections that the dapp (whom I don't trust) may not provide.

**sky.cactus** 16:50
e.g., "Allow this contract to spend my USDC for the next hour".  If the contract in question is upgradable behind a timelock, my wallet protects me from upgrades robbing me.

**sky.cactus** 16:51
(just as an example)

**yoavw** 16:52
Not necessarily.  Different dapps may bring their own code to improve their UX.  For example, an ERC-6900 account could let dapps add plugins with very limited permission (e.g. interact only with the dapp's contract).  No need for an RPC because the dapp knows the plugin is installed in the user's account.

**lightclient** 16:53
If you do this, you’re enshrining integration with a specific wallet. The wallet endpoints should be standardized so any wallet which understand the feature can benefit from the integration

**yoavw** 16:53
Agreed, social recovery is completely in the wallet and has nothing to do with dapps.  I'm just not sure how to implement it with 3074.  E.g. replace my stolen keys before exiting my validator.

**yoavw** 16:55
Why not?  Sure they do.  Suppose your withdrawal account is a Gnosis Safe.  What stops you from replacing your signer before exiting your validator?

**lightclient** 16:55
3074 isn’t better on every axis than smart contract wallets, we all agree on this. You’re focusing a lot on this point, but the fact is that key loss in a benign manner is still common and 3074 makes EOAs much better

**yoavw** 16:55
which stops being an EOA and using 3074 altogether, just switching to a smart account.

**yoavw** 16:56
That's what social recovery is for.  Your social group helps you revoke your old key and add a new one, before exiting your validator.  Your funds remain safe.

**lightclient** 16:56
this is ultimately what we want people to be able to do

**yoavw** 16:57
Why would it require address space extension?

**sky.cactus** 16:57
It depends on how you have your SAFE setup I suppose.  If you have it so the owner cannot change social recovery options, then you could recover the address.  As I said above though, I agree that contract accounts are superior.

**sky.cactus** 16:57
Unfortunately I don't remember, and I may be misremembering.

**lightclient** 16:57
I don’t think AA requires ASE

**yoavw** 16:57
Who signs the EOA transaction then?  Always a relay?

**sky.cactus** 16:57
It has been a long time since I looked into AA, but when I did I remember it being not as trivial of a problem as people like to think.

**lightclient** 16:58
You sign it with your own key you delegated to?

**lightclient** 16:58
just like you do with smart contract wallets and delegating different signers with different access controls

**lightclient** 16:58
it isn’t different

**sky.cactus** 16:58
If you *lose* your private key and it has an invoker setup, then the invoker can interact as that address via whatever mechanism you configured.

**yoavw** 16:59
I didn't mean that the dapp does this.  Think about it like an invoker, except that it doesn't use 3074 but an approval.  You approve this immutable contract and it handles this for you, just like an invoker would.

**sky.cactus** 16:59
Stolen private key is not a problem that 3074 solves.  You need contract wallets for that.

**sky.cactus** 17:00
It has to do with whom you trust.  Ideally, we want users to trust their wallet, but *not* have to trust the dapp they are interacting with.

**sky.cactus** 17:00
Ideally, you can browse the web like today with Firefox or Brave and be confident that no website you go to can screw you because your browser is protecting you.  We want wallets to be similar, where they are protecting you from malicious apps so you can browse freely without fear of losing all of your assets.

**yoavw** 17:00
Which specific wallet?  Any wallet that supports ERC-6900 would let you add the plugin, and then the dapp just calls the method added by the plugin.  It doesn't enshrine integration with anything other than the ERC itself.

**lightclient** 17:01
then it’s just an interface and 3074 can also support 6900

**yoavw** 17:02
Both 3074 and 5806 make the EOA better without making it as good as a smart account.  That's fine.  I'm just saying that the use cases that 3074 supports and 5806 doesn't, seem incomplete (e.g. social recovery).

**lightclient** 17:03
i disagree, but that’s okay

**yoavw** 17:03
While I also want every EOA user to switch to a smart account, I don't think converting an EOA is the optimal approach.  It has unmitigated risks: https://notes.ethereum.org/@yoav/erc-4337-vs-eip-3074-false-dichotomy#Caveat-EOA-migration-considered-harmful

**yoavw** 17:05
I definitely agree on that, after working on AA full time for over 3 years 😉

**yoavw** 17:07
but ultimately someone has to send a transaction and pay for the gas.  If you bury your HW wallet in your back yard and only sign with a key known to the invoker, someone has to sign the transaction itself with a funded EOA.  If it's not you, then it's somebody else.
All smart contract wallets have the same problem.  That's part of what 4337 solves.

**yoavw** 17:08
Right.  It just can't revoke the old key.  But I guess we discussed this use case enough 🙂

**lightclient** 17:10
3074 is not trying to solve this. You have done a lot of great work to sovle this problem and there is no reason for 3074 users to not use your technique for decentralized op inclusion.

**yoavw** 17:10
I agree.  The contract is *not* the dapp.  It's an invoker.  Just not necessarily a 3074 invoker.  An invoker that uses an approval to spend your funds according to certain logic.  It's exactly like a 3074 invoker

**yoavw** 17:12
Yes, 6900 uses 4337 and we already agreed that 4337 could use 3074.  But you couldn't use something like 6900 plugins directly since it's a like delegatecall - no way to limit what the plugin can do.  In ERC-6900 there's no delegatecall.  The account has callbacks protected by permissions.  Harder to do with 3074

**lightclient** 17:13
why is it harder with 3074?

**sky.cactus** 17:13
Except it cannot interact with other apps on your behalf.  If it actually holds your assets, then it is just a contract wallet (which is great and more people should use them).

**yoavw** 17:14
That's fine.  I'm just trying to see the list of benefits that 3074 brings and 5806 doesn't, to better understand if it's worth the extra risk.  If we can get 80% of the benefit without the added risk, are the additional 20% worth it?

**lightclient** 17:15
i dont think solo tx batch is 80% of the value

**yoavw** 17:16
You can't just write invokers that operate as these plugins.  You'd need an invoker that is actually the ERC-6900 account, which calls plugins.  It's possible, but it just means running 4337+6900 on top of 3074.  That's a fine use case for 3074.

**yoavw** 17:17
5806 is not solo tx batch.  It's a delegatecall.  It just runs once rather than forever.

**lightclient** 17:18
it is solo in the sense that you cannot batch with many other users

**lightclient** 17:18
why can you not write an invoker which operates the plugin? because it relies on 4337?

**yoavw** 17:19
Right.  It preserves the principle of one call == one user

**lightclient** 17:19
we already have invalidated that principle with 4337

**yoavw** 17:20
I didn't say you can't write an invoker that acts as your account and operates the plugins.  I wrote that the invoker itself can't be the plugin, so you need the extra layer that acts as your OS.

**yoavw** 17:21
We invalidated the principle of one-tx == one-user.  We didn't invalidate one-call == one-user.  But anyway I agree with you that any use case requiring calls from multiple users is not supported by 5806 and can be supported by 3074.  That's the category I mean with the 20%.

**lightclient** 17:22
how does 3074 invalidate one-call == one-user but 4337 doesn't?

**lightclient** 17:25
yeah i agree with that, but i don't see the point of the distinction. how is it "harder" like you claim?

**yoavw** 17:25
The call comes from the user's account.  Someone else's call can't come from the user's account.  With 3074 the invoker can make calls on behalf of multiple users.  That's a feature, not a bug, and it enables some cool use cases.  But also comes with a set of caveats.

**lightclient** 17:25
the call doesn't "come from" the invoker, the CALLER is explicitly set as the EOA

**yoavw** 17:26
It's harder in the sense that you can't do it with just 3074, allowing dapps to install their own limited-permission plugins to improve their UX.  You can do it with ERC-6900, whether you do it with or without 3074.

**yoavw** 17:27
I mean that the logic is the invoker's.  The same invoker can make multiple calls, switching to a different EOA each time.  Which, as I said, is actually a feature.

**lightclient** 17:27
why is that different from many people delegate calling the same wallet code?

**lightclient** 17:28
basically i don't see point of the distiction you're making of one-call == one-user

**yoavw** 17:28
It just happens in the same call.  But what are you trying to point out here?  I already agreed that this is one family of use cases that 3074 can do and 5806 can't.

**lightclient** 17:34
You are making claims like "it is harder to do 6900 with 3074" and "3074 invalidates this principle X". Your voice has a lot of credibility and when you make statements like this people accept them, because you are very smart and have done a lot of good work in the space of account abstraction. But these statements paint 3074 in a bad light without reason. Specifically here, I am asking why are you making this statement "3074 invalidates the principle of one-call == one-user". 

As I've stated, from the EVM perspective it is not possible to be aware of this. Yes, it does allow a single contract to make multiple calls as different apparent users. But what is the cost of adding this behavior? When you say something breaks a principle, it implies the principle is there for a reason. I would like to know what you feel the reason is. I personally don't see a technical concern with allowing a contract to invoke other accounts. Maybe you have concerns with the replayability it provides, but I think we can both agree that if the contract behaved like 5806 it would not be an issue.

**yoavw** 17:44
> you making this statement "3074 invalidates the principle of one-call == one-user".

Follow that part of the thread, see the context.  I did not say it as a downside but as a plus of 3074 compared to 5806.  You pointed out that 5806 is solo in that sense, and I acknowledged that it preserves this principle from regular transactions, which 3074 does not - and that's a strength of 3074 compared to 5806.  Here:

Yoav: 5806 is not solo tx batch.  It's a delegatecall.  It just runs once rather than forever.

Matt: it is solo in the sense that you cannot batch with many other users

Yoav: Right.  It preserves the principle of one call == one user

Matt: we already have invalidated that principle with 4337

...

Yoav: It just happens in the same call.  But what are you trying to point out here?  I already agreed that this is one family of use cases that 3074 can do and 5806 can't.

> But these statements paint 3074 in a bad light without reason

This statement was actually painting 3074 in a better light - see above.  I acknowledged that this is one class of 3074 use cases that we wouldn't be able to get with 5806 because it presernves the same principle as current transactions.  I don't see it as justifying the extra risk, but this statement was actually pro-3074.

**yoavw** 17:44
TL;DR: you explained what you meant by "solo" and I agreed that this is a 5806 limitation

**lightclient** 17:45
Okay I misunderstood then. The connotation I associate with "preserve" is that it is an attribute which should be protected

**yoavw** 17:46
Maybe "preserve" is not the right word if it has that connotation.  English is not my first language so I may be missing some nuance here.

**lightclient** 17:47
sure, text communication is very lossy

**yoavw** 17:47
Equally I'd say that EOA preserves the principle of one ECDSA key == one user, but that's not a good thing.  Hence we want AA.  So maybe I should use a different word for it.

**yoavw** 17:48
Maybe "perpetuates" 🙂

**lightclient** 17:48
yeah i think that communicates it more clearly as a negative attribute

**yoavw** 18:33
If I understand correctly, the three options on the table are:
1. Enshrine EIP-3074
2. Enshrine EIP-5806
3. Do nothing for now.

There's strong user demand to do *something* (primarily batching, from what I heard from users and devs), so a comparison may help us pick between 1 and 2, to avoid the default 3.

Since we're comparing 3074 and 5806 here and would like to enshrine one of them rather than waiting for full AA, I think it'll be useful to look at their pros and cons.

I wrote some points about the pros of 5806 above, e.g. the principle of least astonishment, cheaper batching, less risk and no lasting effect on the account.  The pros of 3074 would be use cases that 5806 can't support, such as combining calls from multiple users or recovering from a lost (but not stolen) key.

A list of such use cases and how 3074 supports them, would make the comparison more concrete.  It'll be easier for ACD to weigh the pros and cons when looking at a list and assessing how much user demand we have for them, and whether 3074 is the right way to provide them.

For the sake of this comparison, let's avoid features that require a smart account and cannot be supported by neither 3074 nor 5806, and stick to ones that one EIP has and the other doesn't.


### 2024-02-20

**fivedogit** 12:08
Again, I am a complete noob at this stuff compared to you guys. But this section of corner case carveouts for EIP-5806 sets off my tech-debt-creation spidey sense.
[attachment: Screenshot_from_2024-02-20_07-06-51.png]

**pedrouid** 13:19
Hey Tim, any chance we could include EIP-5003 and EIP-7212 in that list?

**yoavw** 14:59
What technical debt do we incur due to not being able to run these opcodes in the EOA?

**fivedogit** 15:01
I'm just pointing out that it's not full delegation. It's delegation, "but not this and not this". This necessarily means there are additional if/elses required throughout the codebases.

**fivedogit** 15:01
Whether that is something to be concerned about is beyond my knowledge. Like I said, just a spidey sense.

**yoavw** 15:06
Full delegation would have been nice but people pointed out some reasons not to allow storage in EOAs. 3074 also doesn't fully delegate the EOA. It changes msg.sender, but an SSTORE would land in the invoker, not in the EOA. And a CREATE would change the invoker's nonce afaik, not the EOA's.

**fivedogit** 15:09
3074 would have to adjust tx.origin, too, for full delegation. As currently written, tx.origin would be the invoker, not the remote-controlled EOA

**yoavw** 16:20
I agree that tx.origin should be included.  But in any case neither 5806 nor 3074 do full delegation in the DELEGATECALL sense.  As you pointed out above, things like SSTORE won't be delegated. I don't think it's a major issue with either EIPs.

**sky.cactus** 16:21
Your spidey senses align with mine.

**sky.cactus** 16:22
I personally think that the SSTORE exception should be removed.

**yoavw** 16:23
Me too, but others think differently

**sky.cactus** 16:23
Hmm, actually, where do you see the SSTORE exception?

**yoavw** 16:24
here

**sky.cactus** 16:24
Oh, in 5806, not 3074.

**yoavw** 16:24
Yes, in 3074 this restriction is implicit since it doesn't really delegatecall the EOA.  An SSTORE wouldn't happen in the EOA

**sky.cactus** 16:27
I feel like at one point I lobbied for just allowing EOAs to DELEGATECALL directly (e.g., `data` field would contain CALLDATA but instead of a CALLing the `to` with that `data` it would be DELEGATECALL).  I can't remember why it was shot down in favor of the much more complicated (IMO) 3074.

**yoavw** 16:28
I think it would have been good.  And 5806 is pretty close to a DELEGATECALL into the EOA, except for SSTORE,CREATE,SELFDESTRUCT.  My preference would be to SSTORE and CREATE in the EOA, so that any contract can be delegated.  I don't see a big risk there.  But it did bother some of the core devs.

**sky.cactus** 16:29
I guess 3074 solves a different problem, which is that you can give other addresses the ability to make calls from your account (essentially).

**yoavw** 16:29
Right, it doesn't try to be a DELEGATECALL

**sky.cactus** 16:30
I would like 5806 more if it dropped the constraints you mentioned.

**yoavw** 16:30
me too

**yoavw** 16:30
<@278099318647422977> do you remember who raised these objections that led to blocking the three opcodes?

**sky.cactus** 16:30
Should be incredibly low complexity in the clients compared to the version with exceptions, and least surprise for developers.

**sky.cactus** 16:32
By the way <@727296082484265073>, you should move the reasoning for the opcode restrictions into the `Rationale` section.  Leave the `Specification` section focused purely on the rules, not the "why" of the rules.

**lightclient** 16:32
i think the main debate we run into with 3074 vs delegatecall things is whether or not delegatecall things provides enough additional functionality that it is worth putting in a fork

**yoavw** 16:32
I'm not a co-author if this EIP.  <@278099318647422977> wrote it.

**lightclient** 16:33
3074 allows everything a smart contract wallet allows except key rotation. 5806 and others really only allow single user tx batching

**sky.cactus** 16:33
And user storage.

**lightclient** 16:33
user storage?

**sky.cactus** 16:34
You can delegatecall into a contract that does SSTORE, which would write to your account's state trie.

**sky.cactus** 16:34
(if 5806 didn't have the exception for that)

**lightclient** 16:34
the distinction is kinda irrelevant, in 3074 you can define a state scheme which allows you to prefix the slot with your address for the invoker

**yoavw** 16:34
Not just batching.  Anything that you could delegatecall into.  What it doesn't allow is replay.
But as I suggested above, it would be best to compare actual use cases that users ask for.

**lightclient** 16:35
what are the other use cases 5806 provides beyond batching?

**sky.cactus** 16:35
The selling point, IMO, of a pure EOA delegate call (without exceptions) far simpler to implement and test (I suspect) than something like 3704.  While 3074 may be more broadly useful, it is also far more complex.

**sky.cactus** 16:35
(again, assuming 5806 removed the opcode restrictions)

**lightclient** 16:36
i can say 3074 allows the following that 5806 doesn't which is many people request:
* lost key recovery
* multi-user tx bundle (cheaper)
* gas payment abstraction

**lightclient** 16:36
3074 is as simple to implement or simpler - the difference in complexity is not implementation but more in theory of ownership. 5608 is super simple. 3074 is powerful, but also harder to reason about security

**yoavw** 16:37
True.  It doesn't matter if the storage is in the EOA or in an invoker or other contract.  The only reason to include SSTORE is to be able to delegate to existing contracts that use storage, and not have to redeploy modified versions

**lightclient** 16:37
in fact adding new tx types is pretty laborious because of all the places we have to update to deal with the new tx, update rpc specs, testing infra, etc

**sky.cactus** 16:39
2718 didn't alleviate that burden by standardizing the way we do typed transactions?

**sky.cactus** 16:39
I assumed it would just be "fill in the extra case in a bunch of switches".

**sky.cactus** 16:39
And your compiler would tell you where all of those are.

**lightclient** 16:39
there are _a lot_ of extra switches

**lightclient** 16:40
i'm not saying adding new tx types is "complex", it is "laborious"

**sky.cactus** 16:40
Ah, I don't care about core dev labor.  😆

**sky.cactus** 16:40
I care a *lot* about client complexity.

**yoavw** 16:40
Anything that benefits from running code in the account.  Batching, atomicity, conditional operations, dapp-specific UX improvements, wallet security features such as enforcing a certain post-execution outcome and reverting on rugpulls, etc.
But making a list of use cases that both EIPs can support doesn't take us forward.  Let's focus on the use cases that *only* 3074 can support, so we can see if they have enough user demand to justify the added risk.

**yoavw** 16:42
I think most people don't make a distinction between lost key recovery and stolen key recovery.  Giving a half-solution that doesn't solve stolen keys doesn't seem like it's worth it.  We should provide a full solution.  Imagine that your Protocol Guild EOA key gets stolen.  Your funds are safe in the Splits contract since they're locked.  But if you can't rotate the key, you're going to lose them as soon as they vest.

**lightclient** 16:42
point is, i'm pretty sure 3074 is simpler in the client

you can see the two PRs

https://github.com/ethereum/go-ethereum/pull/28615
https://github.com/ethereum/go-ethereum/pull/28997

obviously neither is complete, but there is a lot more code to be added to deal with 5806 in the rpc that isn't added that won't need to be added for 3074

**lightclient** 16:43
this is just 5 different ways of saying tx batching

**yoavw** 16:44
The work on 1559 took care of most of that.  Adding another type is not as hard as adding the first one.

**sky.cactus** 16:44
With 3074 you could do a single transaction batch that sends the funds out of protocol guild in the same transaction as it moves the funds out of your EOA w/invoker.

**sky.cactus** 16:44
Requires cooperation from Protocol Guild of course.

**yoavw** 16:46
For users they are individual use cases, and seem to cover the needs of most EOA users.  Have you seen as much demand for recovery of lost-but-definitely-not-stolen keys, as for batching?

**lightclient** 16:47
yeah definitely, losing private key by user error is much more common than keys being stolen

**yoavw** 16:48
The funds are locked until a certain block number.  Neither the invoker nor the ECDSA key can get them until that block.  And when the block is reached, it's going to be a race between the ECDSA key and the AUTH.  You're quite likely to lose the funds when they become vested.

**lightclient** 16:48
not an issue if you lost your key, only an issue if your key is stolen

**yoavw** 16:50
Do you have stats on that?  I hear that compromised keys is a common problem.  But in any case, why sell users a solution for half of the problem and not help them use something that solves both?

**yoavw** 16:51
For your PG address or validators withdrawal address, would you rather use a Gnosis Safe, or an EOA with 3074?

**lightclient** 16:54
it's just anecdotal. do you have stats on compromised keys?

**yoavw** 16:55
No, it's just anecdotal.  But let's try to give users a complete solution for recovery.

**sky.cactus** 16:56
We all agree AA is better than both proposals.

**sky.cactus** 16:56
We don't have AA though, and we need a half-solution in the meantime.

**sky.cactus** 16:56
3074 is a bigger half than 5806.  😄

**yoavw** 16:57
We need a half-solution that doesn't introduce new risks.  3074 solves half of the problem while introducing new footguns.  As Hippocrates said, "First do no harm"

**yoavw** 16:58
5806 seems to solve the most requested use cases without introducing these risks.  Not nearly as good as AA but better than nothing and doesn't increase the risk that much.

**lightclient** 16:59
i think payment abstraction, cheaper txs via batching with many users, and key loss recovery are also highly requested features

**sky.cactus** 16:59
Where we disagree is on whether managing user risks is something the core protocol should do, or higher layers (like the wallet) should do.

**sky.cactus** 17:00
I am in the camp that the core protocol should be kept simple and highly capable.  Higher level layers like the language (Solidity) and the user interface (wallets) should be the places where risks are managed.

**yoavw** 17:04
All of which could be solved, either in a safer way or more complete way.  But I guess we'll agree to disagree on that.

**lightclient** 17:05
how do you mean safer or more complete? 3074 can use the same 4337 mechanism to achieve the first two and as i we agreed, 3074 solves the lost key case

**yoavw** 17:05
The lines start to blur when catastrophic security failures occur.  E.g. if many validators lose their funds due to some issue, there will be a strong push to save them via a fork, and we certainly don't want that.

**lightclient** 17:06
we have far bigger issues with respect to this on the consensus layer

**lightclient** 17:06
if validators set their withdrawal cred to an eoa and use a shady invoker that’s clearly on them

**yoavw** 17:07
By complete I mean solve key recovery rather than just lost-but-certainly-not-stolen-key recovery.  And the other use cases can be complete using 4337, but doing it with 3074 adds risks that we could avoid.  Unless we agree that as <@301186049323958275> said - it's not the role of the protocol to manage user risks.

**yoavw** 17:08
Agreed. It was just an example of a case where user security issues may become a systemic risk. We have plenty of others.

**yoavw** 17:12
I think both <@543900561460822016> and me have made our opinions clear about 3074 and 5806.  Would be great to hear from other core devs here.

**yoavw** 17:12
It feels like a private chat 🙂

**lightclient** 17:13
and this is really the crux of the debate. if we agree the protocol does not need to manage user risk, i don’t see much reason to not do 3074

**yoavw** 17:16
Yes, different philosophies.  I do see protecting users from obvious risks as part of our responsibility.  We're not doing it for the beauty of it.  Otherwise AUTH would indeed be a neat opcode to add.

**_shemnon** 17:42
Coming in on this late.  3074 is a hatchet when what is needed is a scalpel, or at least a paring knife.  Yes it enables lots of things, along with new unique risks that no other proposals bring in: eternal authorizations and malicious invokers being the top two.  I've asked for a revocation mechanism (as have many others) but such review requests have been rejected.  It may be "the bigger half" but in it's current form it brings in unwanted baggage that moves it to net-negative.

**lightclient** 17:50
3074 has revocation now

**lightclient** 17:51
users can decide whether they want to use it or not

**_shemnon** 17:59
The nonce has no limit, it can be set to max int.  That is insufficient revocation.

**_shemnon** 18:00
There are also supply chain attacks, compiler bugs, and buggy invokers that still expose the eternal authorization bug.

**_shemnon** 18:00
We haven't heard from any wallet developers.  That's a voice that's missing.

**lightclient** 18:01
you should be using a hardware wallet

**_shemnon** 18:01
The recent supply chain attack was against a hardware wallet.

**lightclient** 18:01
it wasn't it was for the js lib interacting with the wallet

**lightclient** 18:01
if you actually verify the data the wallet signs, it was correct


### 2024-02-21

**arik_g** 15:51
Joining this conversation at a bit of a delay, but hopefully not too late to provide some wallet angle on this.
The batch transaction capability is very important, but additional capabilities that are important and seem to receive less attention in this conversation are
1. gasless/sponsored transactions - which was a main driver in EIP-3074
2. multi user transactions - which is very useful not just for wallet providers but also for different companies offering B2C services.

I know both of these things were mentioned, but definitely think they are top level capabilities for us.

regarding the risk - while I understand the concerns with EIP-3074, it's important to remember that in a lot of situations wallets can provide a level of protection like allowing only specific invokers etc and we already have mutliple layers of protection that are additional to the blockchain level. 

A bottom line in the discussion of tradeoffs here from our side: A good wallet provider can solve some of the security concerns in EIP-3074, but it can't complete the functionality missing in EIP-5806.

**arik_g** 16:03
Also in the conversation of doing something vs waiting for AA, we should remember that the timeline is not between now and the day that AA is enshrined, it's also until people and companies trust it enough to use it. improving EOA accounts with these capabilities starts the clock on AA adoption in many ways, because companies start using a smart wallet capabilities and it normalizes smart contract wallets as trustworthy in the process on the road towards full AA adoption and not just full AA deployment. It's the difference between deploying the feature and actually getting the impact - I think this brings us faster to the actual goal of impact.


### 2024-02-22

**gregthegreek** 14:50
just heard about the breakout meeting, really excited!

**gregthegreek** 14:51
Is there a list of major concerns from ACD regarding any of the proposals? <@403707149043105803> seems you have some.

**_shemnon** 14:54
My concerns are not new - https://ethereum-magicians.org/t/a-case-for-a-simpler-alternative-to-eip-3074/6493/2 - and the recent nonce change is insufficient to address these, it is a half measure when a full measure was called for.  There was also concern on an ACD call a few meetings ago about the safety of invokers in general by a different voice on the call, saying the model needed more time to be analyzed by security researchers.

**lightclient** 14:57
i'm just curious, if 3074 auth msg is only valid for the nexts nonce for the EOA would that be sufficient for you <@403707149043105803> ?

**_shemnon** 14:57
Yes.  That is one of the full measures I called for.

**lightclient** 14:57
but is that on it's own enough?

**_shemnon** 14:58
That brings the "blast radius" in line with existing mechanisms

**_shemnon** 14:58
I can't speak for others, but the eternal authorizations was always my tripping point.

**lightclient** 14:59
is it okay for you if the nonce isn't incremented during 3074 use, so it can be reused if it is relayed on chain by someone else? imo this is still the same security model because anything you can do w multiple txs you can do in a single operation

**lightclient** 14:59
just need to send 1 tx from eoa to revoke

**_shemnon** 14:59
That is fine because revocation is a single transaction.

**_shemnon** 15:17
Also, it's important to note that the current spec has ChainID as a requirement.  I think that is also as critical as the invoker address, and chain+invoker should be considered the invoker identity being authorized.  It cuts out a lot of attack vectors.

**sky.cactus** 15:22
I think the root of the problem should be addressed/resolved, rather than trying to horse trade around it.
> Is the EVM the appropriate layer to be protecting users, or should the EVM instead be powerful and it is up to wallets/language (Solidity) to protect the user?

**sky.cactus** 15:23
Coming to rough consensus on this will address not just this disagreement, but many future disagreements as well.

**lightclient** 15:59
agree with you here, was just trying to confirm if i understood his concern correctly

**_shemnon** 16:17
I think that's the core issue, it appears to me there are many who think the answer is a solid no, and that EOAs should always be EOAs. Since their answer is no they don't participate in discussions about how to change it because all they have to add is "no, not that change" because categorically that's the answer.  They don't want to be a Negative-Nancy in design discussions, so they wait for the final proposal to drop their "no."  I don't think they are being entirely unreasonable either.

**_shemnon** 16:19
In essence "EOAs are ossified, if you need new features invent new addresses types or use mechanisms like Smart Contract Accounts"

**_shemnon** 16:19
I'm not that absolute about it, but those people exist.

**sky.cactus** 16:31
I'm certainly a huge fan of ossification!  If that is on the table then I'm in the "hard no" camp.  😄  However, if Ethereum is going to continue to make changes despite all of my efforts to stop it, then I would at least like those changes to be things I think are useful/valuable, which includes 3074.

**yoavw** 18:08
Right.  That's the main issue.

My sense is that we should take some responsibility for user safety if we want a real chance to bring the mythical next-billion-users.  The blockchain is notorious for how easy it is to get scammed, lose keys, or otherwise lose your money.  Ask almost anyone outside our community, they're afraid of it.  Self custody is a core value, and it comes with these risks.  We can't fully mitigate it without compromising on values like self custody, credible neutrality,  censorship resistance, etc, but we should at least help it where we can.

Having said that, I can totally relate to the other approach - making the protocol as powerful as it can be (without compromising said values), and just telling everyone "caveat emptor".  I'm just not sure it'll result in mainstream adoption.

**yoavw** 18:08
What's funny is that in some SEAL conversations I've been on the other side of that argument, opposing proposals to add mechanisms to protect users by introducing protocol level censorship methods to deal with stolen funds.  Interesting to see the difference in perspective between this group and that of DeFi projects and wallets.  Personally I draw the line at censorship resistance and credible neutrality.  Everyone has a different line.

**sky.cactus** 19:11
I don't think we should just make the protocol powerful and say caveat emptor, I think we should make the protocol powerful and build security in layers on top of it.  I would love to see significantly more effort devoted to improving the wallet <-> dapp and wallet <-> contract communication protocols and making them *far* more robust and harder for users to shoot themselves in the foot.

**sky.cactus** 19:11
The amount of effort put into improving user security at the wallet layer is absolutely dwarfed by the amount of effort put into the core protocol.  I don't think that means we should move end-user security concerns to the core protocol, but rather we should try to put more effort into the wallet layer.

**sky.cactus** 19:11
Tl;DR: We *should* care a lot about end-user security.  We should just put that effort into the wallet layer rather than the protocol layer.

**yoavw** 20:53
I definitely agree on investing more in wallet security and we're seeing a lot of improvements lately, on things like better simulation.  The protocol will also help, e.g. EOF can make simulation more reliable.  But for things like key rotation, either they bite the bullet and implement a smart account, or the protocol will have to do it for them.  EOA can only take us so far.


### 2024-02-23

**.vbuterin** 02:36
The problem that I have with a lot of this "let's empower EOAs instead" discourse is that in the long term, **it is indisputable that we have to dump EOAs**, for two reasons:

1. **Key rotation**. In the "trad cryptography world", expiring old keys is considered standard practice and if you don't do it you're considered unserious

https://www.piiano.com/blog/key-rotation

https://www.quora.com/Why-is-it-important-to-frequently-update-your-cryptographic-keys

And any kind of bolt-on to an EOA (3074 or MPC) that preserves the EOA part inherently does not expire keys - if a person or group of people had the power to access the EOA in the past, they have that power today.

2. **Quantum computers**. Eventually, N years down the line, ECDSA will be broken and we have to switch to something else.

And so the question by which I think any short term proposal should be evaluated is: **are they forward-compatible with a sensible vision that actually satisfies these two objectives?**

"Every account has a piece of validation code, which validates incoming txs, and approves an op to execute" is a clearly sensible vision that solves both of the above problems, as well as a lot more (eg. secp256r1 support, multisigs, daylimits...) in a very elegant and general purpose way that ensures that, once implemented, we never have a reason to touch this whole part of the EVM again (satisfying <@301186049323958275>'s ossification goal). EOAs-as-they-stand-today cannot be ossified, because they satisfy neither of the above goals, but general-purpose validation code obviously can.

And so ideally what we should all be working together on over the next 1-3 years is, a roadmap by which we give users incrementally better functionality, in a way that neatly brings us to such a long term vision in stages.

**sky.cactus** 05:00
If one holds a hard premise that AA **WILL** happen, then any of the current proposals are stopgaps and are probably not worth the added client complexity to implement.

**sky.cactus** 05:01
While I agree with you that AA is critical, I am not convinced that means it will happen.  Removing the supply limit on Bitcoin is critical for its security, yet it probably will never happen.  Being critical for long term health doesn't necessarily correlate with what will actually happen in the future.  I'm OK with this because I'm not a one-chain maximalist.  I'm OK with Ethereum being super useful for a while, and eventually being replaced by something else in the future.

**arik_g** 08:52
If we assume that AA must happen eventually, and it will be the right option for users to choose anyway, we should not feel the need to keep EOAs weaker to force a transition. And improving EOAs with smart contract capabilities actually makes sense because it drives the ecosystem to slowly adopt smarter accounts in their operation on the road towards full smart account abstraction alongside the ecosystem building that is happening in ERC-4337.

Since a lot of EOA accounts will not want to voluntarily move their assets to a different address we will likely only see full AA adoption with something like EIP-7377. The idea of an EOA account to do a EIP-7377 transaction and promote to a smart contract is much more reasonable if the EOA is already leveraging one or more trusted Invoker contracts at that point for a long period of time instead of having to do it from scratch on a regular current EOA setup. Building the AA approach on an entirely separate path from EOAs and never letting the two technologies meet will likely cause the entire process to be much longer. So I would think that EIP-3074 brings us close to full AA.

Also - I can say comfortably that today, the tradeoff between EOAs and sponsored/batched transactions is a meaningful pain point for a lot of different products - so once the option exists to combine them - it will be adopted and so the transition will accelerate as mentioned above.

**.vbuterin** 10:27
yeah I totally support EIP-7377

**.vbuterin** 10:30
I fully agree that it's bad for EOAs and AA to be separate tracks; they should be improving in lockstep, and ideally in the mid stage an EOA just becomes equivalent to an AA wallet but where the validation part of the code is an ECDSA verifier

**.vbuterin** 10:32
I think what I would like to see is, what is a clear roadmap that has the parts that you want in the short and medium term, and that goes to the right destination in the long term, where the parts feel like they are on a path to the destination

**.vbuterin** 10:33
The current 4337 roadmap has basically had that for a while now: (i) do 4337, (ii) 7560 on L2s, (iii) 7560 on L1, (iv) EIP-7377, and then everything is a contract

**.vbuterin** 10:33
Are there other paths for (i), (ii), (iii) that are not being explored?

**.vbuterin** 10:35
eg. one possible way to think about this might be: in addition to (i) account verification logic, 4337 is also handling (ii) run-evm-code-from-account, (iii) paymasters. And so a mid-term EOA strategy would be to give (ii) to (iii) to EOAs, in such a way that the code written for EOAs would be _exactly the same as_ the code written for 4337 accounts, so that we can be working on one ecosystem for (ii) and (iii), and then in the meantime whoever needs different account verification logic can make a smart contract wallet and use it

**ahmedalbalaghi** 11:55
One other aspect that is likley to encourage a shift is if a use case is too strong a use case to get people to use smart accounts. Problem is that use case is hard to come by. 

In what you're suggesting how would smart accounts themselves be seen as first class citizens if you decide to give more power to EOAs? Why would wallets want to change after that?

**.vbuterin** 12:38
Use cases of the "change the verification code" part of AA (aka, what "AA" was up until ~3 years ago) that I have noticed are particularly compelling include:

* Keys inside TPMs
* Multisigs
* Multisigs where each individual key is inside a TPM 😃 
* Cold / hot permissions separation

So those use cases exist. But I think the broader idea is, as AA infrastructure gets better, the cost of switching over goes down, and at some point years down the line we can just force-convert EOAs into smart contracts which implement equivalent logic.

**ahmedalbalaghi** 12:56
Sorry, I have to ask, what's a TPM 😅

**sky.cactus** 13:03
~~Transactions per Minute~~ Trusted Platform Module

**ahmedalbalaghi** 13:10
Thanks for the list - I still feel this use cases wont compel people to switch over or get dapps to build with Smart accounts in mind. 
As for multisig, its easy to use a Safe which is a standard.

One use case which is interesting, allowing users to use funds from same address across different chains. Be it a batch send or batch swap, allows users to move all the eth spread across their l2s. Simple things like this would be great, however, still needs users to have smart account across different chains. 

Im trying to think more around what are the low hanging experiences/UX needs of existing users that would make them want to switch

**yoavw** 14:41
We need to think about *future* users, not just current users.  We are often biased towards ourselves and the existing community but most future users are not current users.  Let's ask ourselves why, and focus on addressing that.

Some random examples:

Most people won't be able to manage keys.  Therefore:
- Using devices rather than keys, not having to know what a seed phrase is. (requires secp256r1, key rotation).
- Account recovery via simple web2 methods. E.g. zkEmail to prove ownership of a gmail address and an outlook address (2/2).
- Authorize specific operations to 3rd parties.  E.g. recurring payments.

Not all users will have ETH (or the native coin of whatever chains they use),.  Therefore:
- Pay gas with ERC-20, 
- Pay gas with fiat.
- Watch ads, transact for free.

Some people may not even know/care what chain they're using.  Therefore:
- Cross-layer keystores.  Manage your credentials in one place, transact everywhere.
- Chain abstraction. Transact across multiple chains, pay gas on your home chain.

Privacy. In the trad finance world people don't expect everyone to see their every transaction.  Therefore:
- Privacy preserving paymasters.  Ability to transact from multiple accounts without linking them.
- Ability to prove ownership of private accounts voluntarily, for KYC purposes.

In the corporate world, accounts have different spending policies for different people. There's seldom one person with "superuser" power. Therefore:
- Different roles in the account, different spending policies. E.g. Payroll can pay salaries once a month to a list of addresses approved by a controller. Controller can't spend but can veto payments. Legal can't move funds but can vote with tokens. Board can replace signers.

I'm sure we can come up with many more, once we think about the gaps between the blockchain and the trad world.

**ahmedalbalaghi** 18:21
Thanks <@727296082484265073> for the comments. 

Definitely agree we should focus on future users. One thing that we've seen time and again right now is that new users are generally hard to come by even for a web2 app. 

Maybe my question should be more towards the application side to get web2 users into web3, which will naturally utilise the above. 

However, its clear (at least for past couple of cycles) that what existing users do has always set a precedent for what future users will do. So even getting ourselves/our industry to dogfood smart accounts is going to be important.
Hence why use cases to get existing users to move to a smart account and get them to stick to it will get more dapps/ecosystem to support smart accounts from the get go. Privacy is always a interesting use case but any builder here probably has to be careful.

I'm sure we can come up with many more, once we think about the gaps between the blockchain and the trad world. << 100% agreed and this is where probably we need to find more and more dapp teams that can build these use cases with AA in mind

**arik_g** 19:48
I like the way you see to parallel progression on (ii) and (iii) on EOAs - that is a good direction. 

I am somewhat concerned that “exactly the same code” might be a restriction that is too heavy on this approach for the following reasons:
1. These are different technologies and so trying to solve for both with the same codebase will likely require a bunch of “if EOA then” making the solution that addresses both use cases cumbersome.
2. AA is a new technology that is still shifting a lot, so it will force a lot of changes on a more solid/stable technology of EOA. This might mean EOAs can’t really adopt the new capabilities because they will be hard to stabilize.
Which could eventually cause all the short-mid term solutions to only become viable in the long run - which missed on the goal of providing these capabilities earlier on the road to the full solution rather than at the same timeframe.

My gut feeling is that the same code base between the two technologies is not going to be on the lowest level of the protocol initially but rather on the slightly higher level of the smart contract or even smart contract modules. So it might be that the lower levels are different but the modules that provide the actual capability mature together. It will be up to the developer ecosystem to iron this out, but market powers should drive everyone towards the better solutions that are also future proof for full AA.

**arik_g** 19:48
I would also like to split (ii) and (iii) slightly differently and say that paymasters include 2 separate but related capabilities: a sponsored transaction by the sender and a sponsored transaction by a 3rd-party paymaster. Although technically the second capability includes also the first one - there is a lot of value in the first capability by itself as an intermediate step. Especially before there is a solid orchestration framework around the Entry point, basically a separating  sponsoring from decentralized sponsoring.

If I had to rank the order of introduced capabilities it would probably be: 
1. sponsored transactions 
2. run evm code from account (incl. batch transactions)
3/4. secp256r1 and other signature validation
3/4. paymaster (decentralized sponsoring) 

This is basically why I like 3074 - it advances the top 2 most urgent needs imho. Even the “single nonce” version mentioned above would be useful if it’s not price prohibitive but it's possibly better to leave that decision to the user/wallet.

**arik_g** 19:57
The example flows yoav mentioned make a lot of sense - we can definitely add more to the list.
I think a common things for new users comnig in is that they initially have no wallet and no Eth and someone (app/dapp) is usually there to help them onboard and we want to make sure that someone has all the capabilities they need to make the user's life easy in the first steps - being able to start operating without doing hard things without having to take control/ownership of the user's account.

**fivedogit** 20:51
Many of these EIPs (7377, 3074) have awkward carve-outs for how to deal with tx.origin, a tech debt relic that has been advised against since mid-2016, complained about by Solidity for nearly as long, and really shouldn't be used for a variety of reasons...
For the purpose of greasing the wheels of a strong AA solution down the road, does it make sense and is it feasible to phase tx.origin out completely like so:
1. EIP-X: Ban usage of ORIGIN as of Pectra. (Revert smart contract deployment if contains?)
(in the interim: social campaign to warn devs and users away from contracts that use tx.origin, wallet warnings, etc)
2. (months or years later, if deemed safe) EIP-X+1: Retroactively alias ORIGIN to SENDER, eliminating it entirely.
I'm not nearly knowledgeable enough to understand all the externalities of doing something like this. Looking for initial feedback. Is it even helpful to do this? Is it feasible? Is it worth the effort?

**_shemnon** 22:37
ORIGIN still gets use, more than REVERT, BASEFEE, GASPRICE, COINBASE, BLOCKHASH.  It's not like it would be banning a curiosity like CALLCODE.

**_shemnon** 22:39
It could have an escape hatch such as if a contract is in the access list of the transaction it behaves as normal.  And I wouldn't revert, I would have it return a well-known and easily recognizable bogus address like 0xFFFF....FFFF

**fivedogit** 22:48
It definitely still gets use. The question is whether it gets *legitimate* use. We've been advising against "if(tx.origin == msg.sender)" for many years now but people still do it. Hence, banning it outright.


### 2024-02-24

**.vbuterin** 00:06
would banning ORIGIN cause less damage, or making ORIGIN a clone of msg.sender?

**fivedogit** 01:42
The idea was to ban it first to make sure no further reliance on it occurs, then clone once we're sure it's not being relied on.

**.vbuterin** 01:55
right but wouldn't that break more existing applications?

**.vbuterin** 01:56
And if the opcode is banned, then why not just keep it banned?

**.vbuterin** 01:57
> Revert smart contract deployment if contains?

oooh I see, this type of ban

**.vbuterin** 01:57
That's not something that's been suggested before

**.vbuterin** 01:57
I think the main challenge with this is that there might be applications where usage of the application requires regularly creating new contracts

**yoavw** 04:27
ORIGIN has been a painpoint for AA for many years.  We can't revert deployment of contracts that have it, as pointed above.  Making it a msg.sender alias is one option for explicitly killing it.  Another is to just eliminate its bad use cases (which probably amount to ~100% anyway), by letting contracts become tx.origin via any of the AA or delegation proposals.  RIP-7560 as well as EIP-3074 can do this, or EIP-7377 could be modified not to manipulate tx.origin, having the same result.  The `require(tx.origin==msg.sender)` pattern becomes useless.

**.vbuterin** 06:04
yeah I think the whole "it's been anti-recommended since 2016" thing is a pretty good reason to be ok with killing it

**sky.cactus** 06:17
Converting `tx.origin` to `msg.sender` would break stuff.  That stuff is "already broken", but this would break it in a new way that could be more dangerous than the current brokenness.

**sky.cactus** 06:19
I think breaking existing contracts is a really bad idea.  Removing tx.origin seems like a great use case for contract versioning.  Newly versioned contracts can't use `tx.origin` opcode, but old versions can.  All new EVM features only get added to new contract versions (like transient storage) to encourage people to migrate to the new version.

**sky.cactus** 06:19
Or, as is always my suggestion, we ossify Ethereum and build a new blockchain that doesn't have a decade of baggage.  😬

**.vbuterin** 06:28
What would "build a new blockchain" even look like? Like, say that the consensus layer is the only thing that's L1, turn the existing execution layer into a ZK-rollup, and give the consensyus layer a feature where other people can also put up their own ZK-rollups (eg. by providing their own verification key)?

**sky.cactus** 06:33
I think Ethereum has enough historical baggage that there would be some big wins with a new blockchain.  Address space extension comes to mind since I spent a lot of time trying to make that work.

**sky.cactus** 06:33
That being said, if Ethereum ossified and all of the core devs just went and built *real* L2s I would not be unhappy in the slightest.

**sky.cactus** 06:35
Base layer privacy, ZK Provable chain, AA from the start, privatized data storage, are all things that would be incredibly hard to add to Ethereum now.  some you could just punt to L2s, but only if those L2s are truly censorship resistant (you can't punt privacy to L2s if the L2 can be censored and force you back to L1 where you have no privacy).

**sky.cactus** 06:38
State rent is another one that really should be on the base layer but would be very hard to add retroactively.  State expiry with proofs for bringing it back is a very interesting solution to the problem, but IMO it ends up being a huge hack (high technical debt) if done without address space extension, and ASE is hard to add.

**arik_g** 06:40
One of the main concerns to add here is that while L2s are mostly separate codebase - they are  trying to be EVM compatible. EVM compatibility has a lot of business value because of tooling integration - trying to get all the systems/vendors in the ecosystem to accept something new is very hard so there is a strong incentive of alignment with what is considered EVM compatible.

If Ethereum is helping L2s adopt new features by still giving those features the stamp of approval of EVM compatibility and not breaking change vs Ethereum itself - it's helpful because for the vendor it's clear that supporting this is "legit" and will be used by many alternatives.
So I think RIPs can be helpful in these kinds of improvements as part of the roadmap.

**fivedogit** 10:53
Agree. My plan was sort of an "ease into it" measure, but yes if people are going to ignore compiler warnings and yolo contracts with bad patterns, that's mostly on them. Seems dumb to let that "misbehavior" stand in the way of fixing something universally understood to need fixing (and real AA progress). Is there really anything out there employing tx.origin that can't be solved with social/wallet warnings and contract migration? Maybe we float this as a simple, standalone EIP to gauge the reaction?

**.vbuterin** 12:07
yeah I'd support that

**.vbuterin** 12:07
I doubt anyone would *lose money* from tx.origin being remapped to msg.sender

**.vbuterin** 12:08
A few people would be able to use smart contract wrappers to cheat royalties?

**sky.cactus** 12:16
There are contracts out there that hold assets from multiple people and the only thing preventing robbing them are origin checks.

**sky.cactus** 12:17
The ones that relied purely on origin checks *only* to protect against sequencing and conditional attacks have already been drained, but there are some that had more complex protections that break if you can call the contract from deep inside a call tree.

**sky.cactus** 12:18
For example, if you have `require(msg.sender == tx.origin)` you don't need a reentrancy guard.  If `tx.origin` always equals `msg.sender`, then such a contract is now susceptible to reentrancy exploits.

**sky.cactus** 12:19
This pattern is flagged by every auditor out there, and plastered all over docs, tutorials, etc.  None the less, people do stupid things when they are allowed, even when you tell them not to.

**sky.cactus** 12:19
[attachment: workflow.png]

**fivedogit** 12:31
<@301186049323958275> do you have any real examples you could share?

**sky.cactus** 12:32
Unfortunately no.  I gave up on trying to stop people from using `tx.origin` years ago when I stopped doing auditing work, and I don't remember who listened and who didn't.  😖

**sky.cactus** 12:33
The "good" stuff on Ethereum doesn't use `tx.origin` checks, but core devs shouldn't be opinionated about which uses of Ethereum are "good" and which are "bad" and they shouldn't pick winners by deprecating opcodes only used by "bad" stuff.

**sky.cactus** 12:34
Can probably do some analysis of on-chain contracts and find all of the ones that use tx.origin and read through them.

**fivedogit** 12:34
I'm happy to draw up an EIP for making tx.origin a clone of msg.sender... do we favor the 2 stage approach (ban first, clone later) or the single-step ripping off of the band-aid?

**fivedogit** 12:38
Didn't dedaub do this already?

**fivedogit** 12:38
As part of 3074 analysis?

**fivedogit** 12:39
https://dedaub.com/blog/eip-3074-impact

**sky.cactus** 12:44
I'm not a fan of them limiting to "contracts interacted with over the past months".  I have a cold storage contract wallet (custom, not a Gnosis SAFE) that hasn't been touched for a long time, because it is a cold wallet and touching it is hard/complicated.

**sky.cactus** 12:51
Something I disagree pretty strongly with this analysis is that they seem to care about likely percentage of impacted contracts.  I care about whether the number is 0 or >0.  If >0, then that is a hard stop for me as core devs should never be making changes that causes someone to lose money, even if it is just one person.

**sky.cactus** 12:53
The authors also (likely for the sake of time and sanity) trust the comments in source code.  Where a comment says "this is for X" they assume that the check doesn't *also* protect against reentrancy to some extent.  They do a reasonably good job of trying to do some validation that this is the case, but as someone who has had to find reentrancy bugs, anything short of a deep audit of the functionality can very easily miss obscure edge cases that are enabled when a reentrancy check is missing.

**fivedogit** 12:56
Unless we can point to a clear-cut example where someone does lose money, then I think the right course of action is to publish the EIP and see if that brings anyone out of the woodwork who can point to an example.

**fivedogit** 12:57
And if the answer is still "all clear" or "not all clear but we can live with it or work around it" then we can make the fix

**sky.cactus** 12:57
This position is why I argue so strongly for ossification.  A good financial system is one where I can put my money in it and I do not have to closely follow its change control process to make sure my money doesn't suddenly disappear.

**sky.cactus** 12:57
We should not be expecting every single person who has ever written a contract (and all of the downstream people who use those contracts) to follow Ethereum core dev process closely enough to notice when something they wrote 5 years ago is suddenly going to break.

**sky.cactus** 12:58
I eagerly await the day I can move my money out of Ethereum to some other ossified chain with sufficient features so I can stop following along so closely.  😆

**fivedogit** 13:00
Agree but the combination of warning against tx.origin for 7 years plus our inability to point to any concrete examples where it's a problem to get rid of it plus the strong community desire to make real progress towards account abstraction...

**fivedogit** 13:00
And I think "build a new blockchain" is *slightly* out of scope for this discussion 😂

**sky.cactus** 13:01
I don't think the solution to that set of problems is to YOLO and hope we don't accidentally wipe anyone out.  The solution *is* to ossify, or at least to be *incredibly* careful when making such changes and thoroughly audit all 1000 contracts that are using the opcode you are proposing to change.

**sky.cactus** 13:02
I know I have basically lost the ossification fight and Ethereum will never ossify, but even if we can't fully ossify, maybe we can still at least avoid rugging opcodes on the regular.

**sky.cactus** 13:03
To be clear, I hate tx.origin and historically I was one of the most outspoken opponents of anyone using it.  Same for self-destruct (to a lesser degree).  None the less, I think not changing the rules out from under people is more important than being feature rich.

**fivedogit** 13:03
Yeah I was going to say... wasn't this aliasing of origin to sender your idea originally?

**sky.cactus** 13:03
> I have made many mistakes in life.  All when I was younger.
>   -- man with bowtie, probably

**sky.cactus** 13:05
As I get older, I have learned to appreciate the value of stability more and more.  When people can rely on something, they can build on top of it confidently.  If the foundation has problems, but they are well known, they can be worked around and accounted for.  When the foundation is constantly changing, you cannot be confident in the things you build on top.

**sky.cactus** 13:08
More directly on topic, it appears multiple contracts were determined to be affected by the change in tx.origin semantics, but they are hand waved away as "things that can/will have to change to adapt to the new semantics".

**sky.cactus** 13:09
> However, since the contracts already have access lists for contract callers, they can adapt relatively easily.

> [...] has a likely reentrancy vulnerability under EIP-3074. However, GSN is a transaction relayer. It will certainly need to change to adapt to stay relevant

**sky.cactus** 13:11
So we do have concrete examples of affected contracts, but the authors believe that those contracts can just mutate/change to deal with it.  Even if we accept that these contracts either can adapt, or are already broken (e.g., GSN I think broke already with 1559) it serves as a case study that this change *can* break contracts and since we have not done an exhaustive audit I don't think it is safe to assume that no one will be affected.

**sky.cactus** 13:17
Done reading.  I also disagree with the author's conclusion.  They acknowledge that it is likely the case that a flashloan attack may be more devastating with a tx.origin change, but such an attack is theoretically possible today.  The problem is that there are often thresholds across which an attack goes from unprofitable to profitable.  For example, if you only have $1M that you can get in a multi-block loan, an attack may be non-profitable but if you could get $100M in a flashloan the attack is profitable.  You also must factor in the risk of failure such as block reorgs.  No one will give you a $100M flash loan to steal $100K because the risk of a block reorg stealing the $100M exceeds the 0.1% profit of such an attack (EV-).  However, with flashloan attacks there is no possibility for a malicious reorg, and thus the risk goes to epsilon.  This is part of why you can even get a $100M flashloan on-chain, because there is no risk for the lender, only profit.

**sky.cactus** 13:18
To evaluate whether new flashloan attacks would be introduced, one would have to fully audit/analyze the full DeFi lego stack to try to see if there are any attacks mitigated by tx.origin checks, even though such protection is currently not foolproof, but maybe is "good enough" at the moment.

**lightclient** 17:16
For 1) you can definitely have an authorized master key which is rotatable and store your EOA key is ultra cold storage (or burn it if you must). So key rotation is sort of possible with 3074.

For 2) I don’t really know what timeline we’re looking at, but considering how many things on chain (and in the world) use ECDSA i don’t see why it is a reason to block EOA improvements. There should probably be a much clearer vision for what to do in the scenario so people are aware what we plan to do when that becomes an issue.

Obviously smart contract wallets and true AA is where we’d like to go, but again, it’s not clear that will be a reality on mainnet. As I’ve said in other places, I (and others) do not think 7560 has a chance to be enshrined on mainnet in its current form. I think our best bet for native AA is on mainnet is something similar to 2938.

**yoavw** 18:34
> As I’ve said in other places, I (and others) do not think 7560 has a chance to be enshrined on mainnet in its current form. I think our best bet for native AA is on mainnet is something similar to 2938. 

We're not discussing RIP-7560 and EIP-2938 here at the moment, since they're not currently considered for L1.  But I think 2938 has an even lower chance, considering that it is vulnerable to builder DoS vectors that are mitigated by 7560 and 4337 but would be hard to mitigate in 2938 (or any similar proposal that doesn't mandate separation of validation and execution) without making validation much more restrictive than 4337.

I do acknowledge that as a geth team member you have de facto veto power at the moment and will use it to block certain RIPs, as you recently demonstrated, but that's just one manifestation of the problem with current client distribution.  Something the ecosystem will have to correct, but is out of scope for the current discussion.

**yoavw** 18:37
Is this approach consistent with supporting 3074, which will certainly break the assumptions of some existing contracts?  I don't think any of them is a good enough reason against 3074 or other new EIPs, but if we don't want to break people's assumptions, how can we do something like 3074?

**sky.cactus** 18:42
My strongest wish is for Ethereum to ossify.  If it doesn't ossify, I want to at least curb the changes in a positive direction.  This conversation has made me appreciate the risks of the tx.origin change more though, and it does put me a bit more uncertain on 3074.

**yoavw** 18:47
Seems we're switching roles on this one, as I find myself in the 3074 camp 🤣  I don't think protecting improper use of tx.origin is a sufficient reason to prevent an EIP.

The biggest example in the report is GSN.  As a GSN dev I can say with confidence that any such problem should be dealt with on the GSN side, not at the network level.


### 2024-02-25

**lightclient** 00:01
I’m was sort of responding to this messages from Vitalik where he is explicitly saying that the road map for accounts on ethereum is 7560 on L1 https://discord.com/channels/595666850260713488/718596092828057631/1210534850612957214

The issue is i don’t think ACD agrees this is a viable path. So I don’t think it should be used as evidence that “EOA and AA innovations are going down separate tracks”

**.vbuterin** 00:26
> Obviously smart contract wallets and true AA is where we’d like to go, but again, it’s not clear that will be a reality on mainnet

**.vbuterin** 00:26
OK this feels incredibly defeatist and I am honestly very disappointed to hear it from you.

**.vbuterin** 00:30
The biggest risk that has been worrying me more and more about ethereum for the last few years now is, the risk that people get into the mindset that "big changes are very hard", and so not worth doing, and then that alone turns into a self-fulfilling prophecy, and weaknesses of the current protocol get stuck forever, and ten years from now ethereum has to bow its head in shame and say "yeah, we _sort of_ have basic security features like key rotation, if every single user makes sure to first create their EOAs inside a magic trusted box, and then if they do that they have to add invokers and to actually make transactions they would need to use 4337-like methods anyway and not benefit from in-protocol inclusion lists"

**.vbuterin** 00:31
And so the most important thing is to have a strong collective agreement that a couple of really important changes, that we know are long-term necessary, are actually possible and we are actually doing them.

**.vbuterin** 00:33
There's a lot of room to adjust the roadmap in the long term; I actually don't see the difference between 2938 and 7560 as being that large, and if there is a hybrid path there that still ensures the key goal that accounts on L1 can have (i) arbitrary validation code, (ii) be able to batch, (iii) be able to benefit from in-protocol inclusion lists and (iv) support paymasters, then I think we should work together to find that path! I'm not attached to details of 7560 personally

**.vbuterin** 00:36
We've succeeded on replacing the entire consensus engine mid-flight, we're succeeding on adding blobs, we have shadow testnets of replacing the ethereum state tree mid-flight (!!!), I think we can afford ourselves some ambition! 😊

**timbeiko** 21:38
Definitely agree with the sentiment, but I think in a way the AA conversation is harder than either the merge or verkle because:

1. Neither of these two affects end users much 
2. Client devs have a better understanding of the tradeoffs of those vs. the subtleties of various AA proposals
3. POS and Statelessness feel like “must haves” for L1 to survive long term, while you can imagine AA never being live in L1 and “things being fine”. Or, at least, there is far less perceived urgency.

Not saying this to imply solving AA is impossible, but the hard parts are very different from other large protocol changes: it’s a mostly social process, not technical. Closer to changing the issuance curve than The Merge 😛 

Given that,  I think the most valuable way to spend this week’s call is probably to try and align on what we want long term + what is possible in the next fork, and ideally reduce the number of proposals all client teams need to think through. 

If we could get to, say, 2 with very clear tradeoffs that we’re happy with client teams making a call on, that’d be a great outcome. If we end with 4 different proposals that map to different future roadmaps with low consensus among them, the likely outcome is no AA EIP in Pectra

**.vbuterin** 23:53
Agree that would make sense! I would put more emphasis on "long term vision" than "next fork" (if that gets pushed back to the call after then that's fine), because I feel like long term vision doesn't get talked about enough and being more aligned on that is key to being able to come up with concrete proposals at all stages in the future.


### 2024-02-26

**timbeiko** 00:53
Agreed 👌

**yoavw** 02:27
That's a discussion I would very much like to join.  I hope it's not the one scheduled during my flight to Denver.

**.vbuterin** 11:40
It's 50 hours from now, right?

**yoavw** 13:10
This week's breakout is currently scheduled to Feb 28, 2024, 14:00-15:00 UTC but I hope it can be scheduled to one of the other slots that <@552133098075193354> proposed.  I'll be on a flight to Denver during that time.

**timbeiko** 16:02
The breakout is currently set for Wednesday Feb 28 at 14 UTC

**timbeiko** 16:03
<@278099318647422977> was the one person who couldn't make it on the 27th, although people's availabilities may have changed since it's been scheduled.

**timbeiko** 16:04
<@727296082484265073> can you make ACDE on Thursday 14 UTC? If so, then I'd suggest keeping the same breakout time, and having a shorter recap during ACD the day after where you could also chime in? I'm a bit weary of changing the breakout last minute and loosing people 😅

**timbeiko** 16:10
But, let's see how people respond...! <@278099318647422977> <@292230513177919488> <@516571617686716426> <@695340005505106091> <@543900561460822016> <@583892532644151312> <@689161464829050960> <@273808422753796097> <@301186049323958275>  can you: 

1️⃣ join the call at a new time: 14 UTC tomorrow (Feb 27)
2️⃣ join at the currently scheduled time (14 UTC Feb 28)
3️⃣ join ACDE this Thursday Feb 29 14 UTC

**fivedogit** 16:16
<@552133098075193354> there's no EIP for it yet, but can we discuss the alias-origin-to-sender topic as well? Maybe that's something small and digestible that can make it into Pectra? First AA baby step.

**timbeiko** 16:17
if we have the time, then I imagine that would fall in the "other alternatives/proposals" bucket, but I think it's worth making sure we get the first point right and spend as much time as needed on it before going into specifics
[attachment: Screenshot_2024-02-26_at_8.17.09_AM.png]

**samwilsn** 17:52
> 2938 has an even lower chance, considering that it is vulnerable to builder DoS vectors that are mitigated by 7560 and 4337 but would be hard to mitigate in 2938

Could you (or anyone) refresh my memory on this DoS? It's been a long time since I've thought about AA 😅 

IIRC, 2938 had similar mempool rules to those proposed in 7562 and does separate execution into pre- and post-`PAYGAS` sections.

**drortirosh** 20:21
The main issue is that validation and execution are a single transaction. This means that if you accepted 10 transactions into the mempool, the first might invalidate the rest, so you must re-evaluate each transaction after each transaction inclusion.
In addition, the validation logic restrictions (before the PAYGAS opcode) are much more restrictive than 7562, and prevent most use-cases supported by it (storage rules, and paymasters)

**samwilsn** 20:27
Ah, I see. The suggested mempool rules in 2938 only keep one transaction per account for exactly that reason, which is quite limiting.

**drortirosh** 20:30
its not even one transaction per account - one account's code might invalidate the validation of the next account...

**samwilsn** 20:32
Hm, even with:

> If the execution hits [...] an external call/create that changes the callee to anything but the target or a precompile [exit with failure]

?

**samwilsn** 20:32
I don't mean to argue though, the rules in 2938 are _extremely_ strict.

**drortirosh** 20:35
tx1 validates itself, but its execution (which is unrestricted) modifies the validation of tx2.
so tx1 and tx2 are valid (separately), but once tx1 is executed, tx2 can't be put into the same block.
The major thing we've done in erc7562 with erc4337 is that all validation (under their restrictions) are done before all executions. This way, the unrestricted execution code of all transaction can't invalidate (can cause reverts, of course, but the transactions are all already pre-paid)

**samwilsn** 20:37
How would tx2 "see" the modifications of tx1 without the balance or call/ext families of instructions?

**samwilsn** 20:39
Keep in mind that 2938 has the `AA_PREFIX` that prevents normal calls

**timbeiko** 22:03
Given the high number of responses here for Wed + Thur, and low-ish for tomorrow, let's keep the breakout on Wednesday and allocate some time on ACDE Thursday to recap + hear from people who can't make it on Wed (cc: <@727296082484265073>)


### 2024-02-27

**yoavw** 02:10
OK, Thanks for trying.  If there's a good enough internet connection on the flight I'll try to join, but most likely I'll only join ACD the next day.  I hope it'll also be recorded.

**yoavw** 02:28
I don't remember all the details of 2938 right now, but IIRC making it a special contract type with the AA_PREFIX and preventing calls to it from anything other than an AA transaction is the only way to prevent tx1's post-PAYGAS code from invalidating tx2.  But doesn't it also break many of the AA use cases that are already widely used, which do require calls to the account from other contracts? Recurring payments, intents & COW swaps, verifying erc-1271 signatures, etc.  In addition, the restrictive pre-PAYGAS rules make it impossible to develop modular accounts (I think most 4337 accounts are modular now), or any other use case that requires accessing other contracts and other contracts' storage.  I'm not even sure how use cases like gas payment with ERC-20 tokens could work, since it'll be impossible to call a paymaster to precharge the ERC-20 tokens and pay the gas.  Separating validation from execution results in better UX by enabling all these use cases.

**.vbuterin** 03:13
and the other thing that separated validation is good for is aggregation, which I continue to think is a long-term necessity

**.vbuterin** 03:15
The notion of a smart contract wallet having a "home" on one chain, and then proving its status every time it needs to make a tx on another chain, is a really attractive workflow in the long term when we can actually get the tech done to do this, but that really heavily depends on SNARKs and recursive SNARKs, and then post-QC on recursive STARKs, so ultimately that whole vision can only work if we do proof recursion for aggregation off-chain

**zengjiajun** 13:35
Hi Tim. I can invite some of our devs to come and give feedback. Which zoom link should we use? I couldn’t find it through chat history.

**timbeiko** 16:37
Here is all the info for tomorrow's call: 

**Agenda:** https://github.com/ethereum/pm/issues/962
**Stream:** https://youtube.com/live/FfEZdTFAz4E
**Zoom:** https://ethereumfoundation.zoom.us/j/86591733022?pwd=mndmHYkxBbibTYHjaNZAXEgXG1RPaM.1
**Cal invite:** https://calendar.google.com/calendar/event?action=TEMPLATE&tmeid=M2xoMGtiZHVzczg3czRoMGltYWIyOWc1Z2ogY191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bn&tmsrc=c_upaofong8mgrmrkegn7ic7hk5s%40group.calendar.google.com

**kevaundray** 17:04
what are SNARKs/recursive SNARKs missing in order to make this a reality?

**kevaundray** 17:07
Agreed that it makes sense to do the proof recursion off-chain, given the "home" chain is not able to verify SNARKs *extremely* cheaply


### 2024-02-28

**.vbuterin** 02:25
Mainly just easy tools for doing it quickly (ie. doing an entire aggregation tree of SNARKs in like 1-4 seconds)

**timbeiko** 13:52
Call in 7 minutes!

**samwilsn** 15:08
Reading list from today's call:

https://eips.ethereum.org/EIPS/eip-4337 - ERC-4337 Account Abstraction Using Alt Mempool
https://eips.ethereum.org/EIPS/eip-7562 - ERC-7562 Account Abstraction Validation Scope Rules
https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7560.md - RIP-7560 Native Account Abstraction

https://eips.ethereum.org/EIPS/eip-3074 - EIP-3074 AUTH and AUTHCALL opcodes
https://eips.ethereum.org/EIPS/eip-5003 - EIP-5003 Insert Code into EOAs with AUTHUSURP

https://eips.ethereum.org/EIPS/eip-5806 - EIP-5806 Delegate transaction

https://eips.ethereum.org/EIPS/eip-7377 - EIP-7377 Migration Transaction

https://github.com/ethereum/EIPs/pull/7949 - EIP-7553 Separated Payer Transaction

**lightclient** 15:14
One question on 7560, are the mempool rules listed in erc-7562 supposed to be required by core clients? https://github.com/ethereum/ercs/blob/master/ERCS/erc-7562.md

**samwilsn** 15:23
<@703292811969036399> <@727296082484265073>

**lightclient** 15:24
in other words, what is the minimal thing core clients can do w.r.t. the mempool

**Deleted User** 16:38
I synthesized my notes from the call into this document, open to feedback on things like format for future call notes going forward
https://notes.ethereum.org/QT9e9r6NRdSOjWRBzA3JLA


### 2024-02-29

**drortirosh** 04:28
The rules apply only to nodes that participate in the mempool: they protect the node and the mempool from malicious transactions.
They are not relevant to the consensus.

**lightclient** 07:18
of course, this is always true for mempool rules.. but also pretty much all nodes run the current mempool rules, so does 7560 also insist all nodes run 7562?

**arik_g** 13:22
We had some conversations in the team around how it might be possible to make EIP-3074 and ERC-4337 work better together and solve some of the problems raised yesterday - it's very last minute but still thought that it might be useful to send here.
Given the rush to showcase this before the meeting - there is definitely a chance that we are missing something important (but I hope we are not), we would have definitely taken more time to review this in any other circumstances.
https://hackmd.io/ChB8t4lvR6q13suW0e_5RQ?view

**.vbuterin** 14:49
As I briefly mentioned in the call, I think we would actually want the opposite direction! ie. if the AUTH opcode gets called with the `authority` being a smart contract wallet, that should expect and verify a smart contract signature.

The idea being that if the invoker workflow exists, it should be available to both EOAs and SCAs, so that we don't have separate ecosystems of EOA functionality and SCA functionality.

(probably reasonable to add this one in a fork soon after 3074)

**arik_g** 15:13
That could be a good improvement for EIP-3074 to make sure SCA are not excluded from this new flow. 

We were trying to focus on a different concern that Yoav had that an EOA would require a centralized relayer to use 3074 capabilities - our proposal would allow all EOAs to leverage the relayer decentralization capabilities of 4337.


### 2024-03-01

**yoavw** 06:28
7562 is an ERC that protects the mempool (for both 4337 and 7560). It is not a part of the consensus.  Only validation/execution separation is mandatory.  You can implement a 7560 account that is not compatible with 7562 and blocks can still include its transactions.  The builder just needs to figure out a different way to protect itself against DoS in that case.  We shouldn't enshrine the 7562 rules, and if someone comes up with a different set of rules that also enables a DoS resistant mempool, this new mempool can use 7560 transactions and live alongside the 7562 based mempool.  But of course nodes that want to participate in the 7562 based mempool do need to implement the rules.

In fact I'm pretty sure we'll see 7560 accounts that don't conform to 7562, as part of intent systems.  Intent validation is hard to do within the rules.  7560 is meant to serve such use cases as well.

**_shemnon** 16:07
Unless we are going to have a small short list of how a transaction is going to be initiated (right now it is just ECDSA checks against 4 tx types) we will need to have "on-chain" authorization, where the auth is encoded in EVM or some similar VM code.  I see the market asking for more kinds of auth types faster than the core devs are able to ship within our current forking mechanism.  7560 is directionally correct in that regard.  Clients can always provide equivalent code in their client's language to do well known and frequently used auths.

**lightclient** 16:36
Yeah that makes sense. The main thing is there needs to be a super minimal mempool spec for all core clients to implement which supports the basic functions a censored account needs (otherwise will be hard to fill the IL)

**yoavw** 17:18
Right. That's the core focus of 7560 (and 4337).  Abstracting transaction validation (without introducing DoS vectors, which turned out to be a deep rabbit hole that we spent 3 years exploring).

**yoavw** 17:22
Yes.  IL with AA is still an unsolved problem.  We can't just add IL and say we're done.  Combining AA+IL introduces more DoS vectors that we'll need to address.  AA validation cost is higher by definition, and IL filling is currently altruistic.  Low power nodes have no incentive to increase their capacity to handle the extra load of IL+AA.  We have a lot to figure out around that.

**lightclient** 17:41
updated 3074 with "auth valid iff nonce matches account's current nonce"


### 2024-03-11

**Deleted User** 02:27
I added a comment to the PR of the draft EIP7949 (tx type for separation of sender/payer), would like to get some feedback on if there's big glaring issues with my idea  https://github.com/ethereum/EIPs/pull/7949

**lightclient** 16:01
fyi we usually try to avoid technical discussion on eip PRs as it can be harder to outside readers to follow along later. i think it's better to post on eth mag or here

**Deleted User** 16:02
aint no eth mag post for this one yet 😭

**lightclient** 16:02
Re: your comment- an opcode would definitely be useful, but it still doesn't really address the fact that a standard tx doesn't have the ability to both perform a user operation _and_ send gas payment to a sponsor. This EIP would need some "execute code in EOA context" function, like 5806

**lightclient** 16:03
should probably be banging on the authors' doors then 😉

**Deleted User** 16:04
i did hit up ansgar on telegram lol

**Deleted User** 16:04
<@415548822983278593> why u ghosting

**yoavw** 22:33
Since both 5806 and 7949 are transaction types, they're mutually exclusive during a transaction.  It might make sense to merge them into a single transaction that does both delegation and gas sponsorship.


### 2024-03-12

**arik_g** 11:18
a combined 5806+7949 is a much better candidate for inclusion than any of them by themselves imho.
Is anyone working on it?

**Deleted User** 12:08
Here's a lil document trying to distill the options around AA that we have and theirs pros/cons, basically summarizing this whole channel's history and aggregating links
I'll be maintaining it progressively as the discussion evolves, so feedback welcome! (as in feel free to dump your AA bookmarked links on me 😅 )

https://notes.ethereum.org/@domothy/accountabstraction

**lightclient** 15:05
thanks i left some comments


### 2024-03-14

**draganrakita** 15:11
for eip-3074 why dont we include authorized msg inside transaction. This would allow checking and bumping both authorized and sender nonces from just looking at tx?

**lightclient** 15:12
there is no "authorized" nonce though? it's just the account nonce?

**draganrakita** 15:13
There is nonce over msg that gets signed: `keccak256(MAGIC || chainId || nonce || invokerAddress || commit)` https://github.com/ethereum/EIPs/blob/master/EIPS/eip-3074.md#behavior

**lightclient** 15:14
yeah that is the EOA's nonce

**lightclient** 15:14
this allows the user to "revoke" outstanding AUTHs by sending a tx (bumping the nonce)

**draganrakita** 15:14
if that msg with additional sig is included in tx, than it can be checked easily and bumped when that tx gets executed

**draganrakita** 15:15
bumping two nonces one for caller second from authorization account

**lightclient** 15:15
do you mean bumped in the account state or bumped in the tx (to avoid becoming invalid) ?

**lightclient** 15:15
I don't really follow, sorry

**draganrakita** 15:16
bumping in account (to make authorization msg more precise)

**lightclient** 15:16
AUTH/AUTHCALL do not bump the accounts nonce at all, this is partially by design because if the AUTH message is relayed to the chain it can be reused many times

**lightclient** 15:16
which allows EOAs to delegate to a different hot key with stricter access controls

**draganrakita** 15:16
yeah i know, but my q is should those be bumped?

**lightclient** 15:17
i don't think they should. is there a reason to bump them?

**lightclient** 15:17
bumping the nonce nerfs 3074 quite a bit i think

**draganrakita** 15:17
so that they can't be reused over mutliple transactions

**lightclient** 15:17
this is a major use case

**draganrakita** 15:18
This sounds scary, but will need to familiarize myself more with it

**lightclient** 15:19
it was a lot scarier before when the nonce wasn't in it at all 😉

**draganrakita** 15:19
that is true

**fivedogit** 15:34
Just want to respond to some of the chat comments for 7645: making ORIGIN more gas-expensive doesn't really solve any problems

**fivedogit** 15:34
And I would be thoroughly opposed to that.


### 2024-03-16

**big_tech_sux** 15:36
ok so maybe i am wandering into a minefield here 🙂 but why would eip-5806 new txn type be more technical debt than opcodes? https://twitter.com/0xfoobar/status/1769017748829385178

**big_tech_sux** 15:39
i think another nice thing about eip-5806 is that other "AA features" can be added piecemeal. like it doesn't preclude gas sponsorship from being added later

**lightclient** 15:40
There is far more code facilitating tx types than opcodes. Tests, txpool, and RPC especially

**big_tech_sux** 15:41
how about calling a precompile (i think https://eips.ethereum.org/EIPS/eip-2803 is along these lines), or adding some bytes in the top 12 bytes of addresses to indicate the type of transaction?

**big_tech_sux** 15:43
and also, in a "many transaction types" world, shouldn't adding txn types be easy?

**lightclient** 15:44
Precompiles today are pure functions and I think it should stay like that. Not sure what you mean about using the top 12 bytes, but we might eventually want to increase the address size so we shouldn't complicate that process further

**lightclient** 15:44
It isn't hard from a techincal perspecitve, but it is a lot more code. It's something to consider

**big_tech_sux** 15:44
something hacky like `0xFF...<20 bytes address>` means "delegatecall this address" 🙂

**lightclient** 15:45
In the transaction `to`?

**big_tech_sux** 15:45
yea

**big_tech_sux** 15:45
or provide 33 bytes, idk

**lightclient** 15:45
all the data types for `to` are 20 byte arrays, i think adding a new tx type would actually be far easier

**lightclient** 15:46
it really just comes down to the question: should ethereum be making bespoke solutions for every problem or should we create a general framework to let developers create solutions

**lightclient** 15:47
5806 is a (good) bespoke solution. but 3074 is a framework

**big_tech_sux** 15:49
i don't really understand the difference between a solution and a framework

**lightclient** 15:50
ethereum was built on the principle that instead of having bespoke apps for every use case (colored coins, name coins, dex, etc) it would have a vm for developers to create applications. extension of the protocol essentially. i don't see why we treat accounts differently. it's the whole point of AA!

**lightclient** 15:50
https://blog.ethereum.org/2015/07/05/on-abstraction

**big_tech_sux** 15:51
well to me at least, allowing eoas to execute code seems like the more general solution, because it gives them the same status as contracts

**lightclient** 15:52
but it's not more general than 3074

**lightclient** 15:52
and i wouldn't say it gives them the same status as contracts, because you can't even deploy code to eoa address

**lightclient** 15:53
this is the problem with a bespoke solution. we already know there are more things we want to do, such as tx sponsorship. we want account recovery. all possible with 3074, none with 5806.

**lightclient** 15:53
there are still things that we haven't even thought of yet, which will be possible 3074. 5806 doesn't provide that flexibility

**big_tech_sux** 15:54
hmm. with 5806, these features can be added later though

**big_tech_sux** 15:54
i am not convinced account abstraction is a "bespoke app" on the same level as colored coins or dexes really. it's something that should be in the protocol no?

**lightclient** 15:55
there will always be "the next thing" which the tx type should be able to do. the flavor of the month. things like this should not live at the prtocol level. we can't assume the protocol will be able to add new features forever

**lightclient** 15:56
4337 is not in the protocol and seems like a good solution to account abstraction

**big_tech_sux** 15:56
why not!

**lightclient** 16:00
upgrading the network comes with risk.. it isn't free to do. and proving things are useful beyond a doubt is already getting increasingly difficult. this will be especially true if ethereum continues to be successful. even something which seems unambiguously good like scaling data potentially benefits certain types of rollups more than others.

if there are competing smart account standards, it can easily reach a stalemate where both/many factions want different modifications to the core protocol so their flavor is better. but possibly at the expensive of a competing approach

**lightclient** 16:01
the protocol should do the absolute minimal thing to unlock the next layer of developers. i'm surprised to see this as such a controversial statement

**big_tech_sux** 16:04
i don't find the statement particularly controversial

**big_tech_sux** 16:04
i think the controversy is around what constitutes "absolute minimal" 😀

**lightclient** 16:07
5806 is not a complete solution to the problem set. if you bolt on what’s necessary to make 5806 comparable it will be much more complicated than 3074

**lightclient** 16:08
i tried to design a tx type that did this a while ago. it ends up being rather complicated and inflexible https://eips.ethereum.org/EIPS/eip-2733


### 2024-03-17

**daniellehrner** 11:45
For me the biggest down side of 5806 is that it requires the EVM to be aware of transaction types, because of its exceptions with SSTORE for example. Further the concepts that smart contracts will behave differently depending on the transaction type is not very intuitive and makes DX worse.

**lightclient** 13:50
that's a good point too

**big_tech_sux** 14:33
what if the EVM were not aware of the transaction type? like 5806-type transaction just executes the code, exactly the same as if it were a smart contract


### 2024-03-18

**daniellehrner** 09:00
I would argue that this is even worse. Because the users can make delegate calls to any number of smart contracts, so you will eventually have storage collisions. E.g. smart contract A is writing to slot 0 and smart contract B is reading from it, but is expecting a completely different value. It could also be a problem in the future, because should we eventually have a way of upgrading a EOA to a smart contract wallet the storage of the EOA might contain random values from previous delegate calls, which might cause problems.

I like that 5806 is simple and would solve some of the UX issues like batching. But I think the tradeoffs in DX and inconsistencies how smart contracts are executed are too big.

**robocopsgonemad** 19:45
is there an updated diagram showing the flow of a 3074 use case through the EVM? the only diagrams I am finding are pretty out of date since we've introduced nonce limiting.

**lightclient** 19:46
are you talking about the ones in the EIP? or something else?

**robocopsgonemad** 19:47
something more like this:  https://miro.medium.com/v2/resize:fit:720/format:webp/0*-gKONaduS5uNvxYD

**robocopsgonemad** 19:47
<@841775421024239688> and I are gonna be explaining 3074 at a meeting tomorrow

**lightclient** 19:48
oh interesting, i haven't seen that one before

**robocopsgonemad** 19:48
yeah, some sort of interaction diagram or flowchart, at least covering the happy path and then maybe revocation

**robocopsgonemad** 19:49
specifically the differences between auth and authcall, and when it needs to reference the tx frame, stuff like that.

**lightclient** 20:29
fyi i'm also planning to merge this modification to 3074 https://github.com/ethereum/EIPs/pull/8329
we've been discussing for a bit and i think it is not an issue + makes the ux of the op quite a bit better

**lightclient** 20:29
let me see what i can come up with

**lightclient** 20:55
okay nvm i can’t really think of a much better way to visualize w the nonce

**lightclient** 20:56
it’s basically the same flow except the user needs to lookup their nonce value

**matt.nelson** 21:04
how does the `value` mechanic work with a sponsored TX in this case? The value could be set to 0 in the `authcall` and the invoker pays gas based on commitment/contract logic?

**lightclient** 21:14
So the invoker is always paying for the gas. `value` really just unlocks ether which might be sitting in the EOAs account. There are a lot of reasons an EOA might want to send ether via an invoker i) they have setup specific access controls which allows them to spend a small amt of ether from a hot wallet ii) they are doing a multi-tx operation which requires sending value iiI) they lost their key and want to recover their ether, and on.


### 2024-03-19

**big_tech_sux** 12:58
yea idk. i mean this is always possible in an AA world, EOAs delegatecall to some contract which tramples storage

**big_tech_sux** 12:58
🤷‍♂️

**big_tech_sux** 12:58
i think if we really want account abstraction, we really have to embrace it -- and that means treating eoas on the same footing as contracts


### 2024-03-29

**potuz** 04:18
<@543900561460822016> why wouldn't <@388751025789468672>'s suggestion of including the AUTH addresses in the tx envelope and make auth fail if the address wasn't included work for the problem that <@727296082484265073> is raising? Actually I don't understand even why the list of addresses is not included always up front and the AUTH opcode takes just an index as parameter instead of an address

**ryanleeschneider** 14:37
New tx type for 3074


### 2024-04-25

**shifuda** 05:26
regarding 3074, I have some confusion if nonce checking is handled at protocol level (as part of AUTH opcode execution) or it is something delegated to the invoker contract. I was under the impression that it is upto the invoker contract, until I read the section **In-Protocol Revocation** which says "For this reason, AUTH requires the nonce in the message to be equal to the signer’s current nonce. This way, a single tx from the EOA will cause the nonce to increase, invalidating all outstanding authorizations." which only makes sense if AUTH checks the nonce (otherwise malicious invoker contract might bypass the nonce check and there's no revocation).

**lightclient** 12:58
There are multiple types of replay protection. 3074 does not directly modify the user's nonce, so it's possible to replay the same AUTH sig multiple times for the same account (so long as they don't originate a tx, bumping their nonce). This is useful because it can allow an EOA to delegate control to their account to a more ephemeral hot key. E.g. imagine you want to allow the hot wallet on your phone to spend 50 DAI a day. You can do that with a single AUTH message. The nonce was added to AUTH message to allow users to revoke all outstanding AUTH messages for the current nonce. The thought is maybe you AUTH some insecure invokers in the beginning and there is no way to unAUTH or maybe an invoker you use becomes compromised. As I've stated, I'm against the change.

Beyond this, the invoker still needs replay protection as part of the commit to ensure the internal messages are not replayed. From the phone hot wallet example, although the AUTH has delegated 50 DAI spending allowance to the phone, you still don't want those individual messages replayed.

**thogard** 22:14
Hey - I tried to scroll through to see if this question was answered but didn’t see it addressed recently.

I highlighted the portion that makes me hesitant.  

I’m not convinced that the network impact of invalidating an unminable (queued because tx nonce > account nonce) transaction is equivalent to invalidating a minable transaction (bc 3074).

In the first situation, the only thing that can make a tx with nonce n+1 invalid is a tx with nonce n from the same account. 

In the second situation, any tx from any account could potentially invalidate another tx from another account. I think this could be particularly problematic during reorgs.
[attachment: IMG_1763.png]

**thogard** 22:21
Importantly, 3074 dramatically decreases the cost of spam. A bot looking to clog up the p2p stack - a pvp strategy we see often on polygon, solana, and other L2s - could spam txs from multiple EOAs to the same contract and have whichever one lands first invalidate the others by using 3074 to transfer the funds from the other EOAs to the contract. 

It would be very similar to 4337’s  eth_sendRawTransactionConditional, which I opposed for the same reason (you can see my post and a longer explanation of how it could be abused here: https://forum.polygon.technology/t/pip-15-adding-support-for-eip-4337-bundled-transactions/12679/2 )

**thogard** 22:32
I went through geth and it looks like there are only two times the balance check is done; upon receipt and during actual block construction. An infinite number of txs could potentially be invalidated in flight each time a tx is added to the block.  This seems like it would have the potential to drastically slow down validators not connected to MEV boost.

**thogard** 22:42
(Especially because most of the invalidated txs from spam bots will have a high gas price)


### 2024-05-27

**timbeiko** 20:46
FYI we'll have another Future of EOA/AA Breakout this Wednesday 14 UTC, agenda here: https://github.com/ethereum/pm/issues/1053


### 2024-05-29

**timbeiko** 14:58
Call recap:
- We'll be merging the PR here pretty much as-is as a v1 for 7702 which L1 teams can consider for Pectra/devnet-1: https://github.com/ethereum/EIPs/pull/8561
- In next week, same time, we'll have another breakout call to follow up on (1) potential spec changes, (2) an ERC-standardized version of the proxy contract and (3) best practices for wallets to adopt 7702

**timbeiko** 15:21
Recording: https://youtu.be/0vHHhZgrJ58


### 2024-05-30

**abcoathup** 02:52
Created a topic in EthMagicians for breakout room #3 (as an example based on **ACD Proposal 2: Breakout Room Templates**)
https://ethereum-magicians.org/t/future-of-eoa-aa-breakout-room-3/20164


### 2024-06-10

**frangio_** 15:53
i put together a proposal for an alternative revocation mechanism for EIP-7702. would love to know what people think. i think something in this direction would be a lot better than overloading nonces for signature revocation

https://github.com/ethereum/EIPs/pull/8631


### 2024-06-12

**pdobacz** 08:34
Hi, I have a question about 7702. I think it is implied, but I want to make sure: if an 7702 authority address is a target of an EXTCODESIZE/HASH/COPY instruction, during the 7702 tx execution, it responds as if the code was there (same result as if `code_address` was target), correct?


### 2024-06-25

**niard.eth** 15:09
Hello, 
**AA breakout tomorrow 14:00 UTC**
Reminder that tomorrow we will have the future of EOA/AA Breakout Room #5 to discuss the last 7702 update about delegation designation have a look at the diff 👀  https://github.com/ethereum/EIPs/pull/8677/files

June 26 2024, 14:00-15:00 UTC
Agenda: https://github.com/ethereum/pm/issues/1081
Zoom: https://ethereumfoundation.zoom.us/j/88308204431?pwd=4BvUnZxoH5a15lVcF41EXxArRwDnuF.1


### 2024-07-01

**poojaranjan** 16:01
Recording: https://youtu.be/_S01TtA3lao

**poojaranjan** 16:02
For past and future meetings recordings, here is the link to [EOA/AA Breakout Room Meetings Playlist](https://www.youtube.com/playlist?list=PLJqWcTqh_zKGfdynwDwDJ9YNNbjrnGHVc)


### 2024-07-05

**rimeissner** 09:39
<@415548822983278593> regarding your alternative approach of persisting the authorization, but only activating it if you explicitly set it in the transaction type, do you have anything documentated already or any place where you collect notes? We were thinking about it internally and this approach actually could allow more flexible approaches. This could be done by persisting the code_hash that has been authorized (instead of an address). The address then has to be provided in the transaction. This would for example allow that you can create a trustless approach for a singleton factory (https://eips.ethereum.org/EIPS/eip-2470) that can be reused across chains without having to trust that the code was deployed to the same address. This would also improve security that the code changes in an unexpected way (i.e. metamorphosis of contracts).


### 2024-07-11

**ypenghui6** 09:40
Hi, <@543900561460822016> Whether  EIP-4377 Bundler and UserOperation  have been implemented?

**ypenghui6** 09:43
Or any information related to ERC-4337 can be shared below


### 2024-07-16

**ankitchiplunkar** 21:45
Hey everyone,

We did an EIP7702 whiteboarding session at ETHCC, and want to propose some changes to the current spec. 
Writeup: https://hackmd.io/@S9AwbucvTS6GYodLz-G1SQ/S102UtTwA
The proposed changes, reduce work required to manage DOS, enables new use-cases and  supports ephemeral SCAs.

comments welcome


### 2024-07-17

**lightclient** 01:08
imo this just reopens the questions about how to actually do EOA migration (e.g. what to do with ecrecover considering the EOA pk can still spend even after it's locked up)

**lightclient** 01:09
we decided to not go down this route because there were no good solutions - until we can resolve those questions i think the EOA key needs to always be active

**_shemnon** 01:42
That's unfortionatly an argument for not migrating EOAs.  The pk always maps to the address and any contract that uses ecrecover can this side-step the SCA validation routine unless explicitly aware that it could be a contract.

**ypenghui6** 02:44
Hi, <@543900561460822016> Whether  ERC-4377 Bundler and UserOperation  have been implemented?
I consulted lighthouse and other consensus side, and they replied that this piece is implemented at the execution side.

**ypenghui6** 02:45
Do you know anything about this?

**ypenghui6** 03:15
Hi @RyanSchneider, Do you know anything about ERC-4337?

**lightclient** 03:53
right that’s why 7702 doesn’t replace the eoa key as the master key for the account - so the user is never confused about its importance

**julrach** 06:37
We think Matt's latest proposal represents a safe implementation of 7702 while leaving the design space open for innovation.

This proposal adds significant complexity and seems to serve a few vendors' use cases only. This proposal's solution to the shared storage problem has concerns of their own. Nonces are predicable and a malicious delegation can still target the entire storage space. The ability to brick an EOA seems like a non-starter.

7702 was originally proposed in a way that did not require new opcodes, this proposal is doing the thing we wanted to avoid.

**ypenghui6** 06:48
<@543900561460822016> ERC-4337 is not discussed on this channel, or on other channels?

**ypenghui6** 06:48
Hi @RyanSchneider, Do you know anything about ERC-4337?

**rimeissner** 14:25
there is also a separate discord for 4337: discord.gg/fbDyENb6Y9

**rimeissner** 14:26
are you planning on discussing this proposal in the ACD call tomorrow? or what is your current approach?

**ankitchiplunkar** 14:35
yes requested for it to be in the agenda: https://github.com/ethereum/pm/issues/1098#issuecomment-2233352140


### 2024-07-18

**yoavw** 15:37
<@411317441688371202> <@317706410680909834> the frontrunning attack I was talking about:
1. User broadcasts a 7702 transaction that sets the implementation to Safe, and calls `setup()`.
2. Frontrunner grabs the 7702 signature that sets the account implementation to Safe, and sends a frontrun 7702 transaction with the same signature but a call to `setup()` with different signers.

If the frontrun succeeds, the attacker now has control of the account.

The proposed mitigation is to add `calldata` that must be called atomically when setting the code, or to just have `initcode`.

The other option, as <@543900561460822016> suggested, is that Safe will have a version that removes `setup()` and has **only** `setupWithSignature()` which the user must sign separately from the 7702 auth.  You can't just add this function to the existing Safe because the frontrunner could replace the `setupWithSignature()` call with a regular `setup()`.  This mitigation also works, but means that every account dev has to maintain a version for 7702 and audit to ensure that it can't be set up without signing the setup data.  And users must take care not to use non-7702 accounts (i.e. any existing smart account) with 7702.

**yoavw** 15:39
And the DoS attack:
1. Set the implementation of `N` EOAs to a contract that has a `withdrawAllEth()`. Each of them can withdraw from any of the others.
2. Propagate `N/2` txns from `N/2` EOAs.  Each txn pulls the eth from all these EOAs and sends it to the other half of the EOAs.  These txns are mutually exclusive because each txn makes the others unable to pay gas.
3. For each of these EOAs, immediately propagate 62 pending txns (geth default max is 63 IIRC). Make some of them big 4844 blobs for extra effect.
4. As soon as one of the txns is included (and the others are dropped due to lack of eth), repeat with the other `N/2` which are now funded.
5. Rinse and repeat.

Effect on the mempool: for each included txn, the mempool had to process and drop `63*N/2-1` transactions, many of which are blobs. The mempool would be saturated.

Effect on block builders: assuming the DoS txns are the highest paying ones, builder includes one and processes and drops many others. For big N, it might miss slots.

Three mitigations have been proposed for this.  All would be effective, we just need to pick one and add it to 7702.

**lightclient** 15:42
for 7702 we'd obviously limit to the number of pending txs so worst case you could cause 1 tx per delegated account to be dropped

**frangio_** 15:43
thanks. yeah i imagine this will affect any smart contract account code. just the fact that no constructor runs can already cause issues so it's hard to imagine that 100% code reuse will be posisble. ideally the signer is taken as `address(this)` rather than reading from storage since it's not necessary

**yoavw** 15:46
That's fine.  If that's the mitigation we choose, let's add it to the EIP so we don't forget to do it later.  But I think <@415548822983278593> had a different mitigation to consider.

**yoavw** 15:48
Yes, all current smart accounts would be unsafe for use with 7702.  They'll need to `ecrecover` a signature over the config data and compare it to `address(this)`.  My worry is that users will mistakenly try to use existing smart account implementations, or that account maintainers won't realize this issue and will leave a normal setup function lurking.  Adding `calldata` fully mitigates it but adds complexity.

**frangio_** 16:05
could/should the setup() function check if it's executing in the context of a 7702 delegation using codecopy?

**rimeissner** 16:07
There is the way of writing an intermediate contract too, right? I.e. a proxy that checks on interaction if it is initialized. This will result in additional gas costs (like 3k or so) but should fix this.

**rimeissner** 16:12
Don't get me wrong, having calldata is for me the cleaner/ easier approach. It is just that this will be the same/ similar discussion that we had around init code.

**rimeissner** 16:13
Is that even possible. I thought 7702 will mask all calls, so for onchain actions the address would look fully like a smart contract

**rimeissner** 16:14
How much the protocol should protect the user was also a discussion we had before, it feels like we are opening up discussions again. Which is ok, but we should make sure to make clear what has changed since the last time we discussed it.

**lightclient** 16:20
correct

**lightclient** 16:21
EOAs still need a whitelist over which account to sign so i don’t think this is an issue

**yoavw** 16:26
It's indistinguishable on-chain, deliberately.

**yoavw** 16:28
How would that proxy work?  In both a normal SafeProxy and a 7702 "proxy" the account appears uninitialized.

**yoavw** 16:30
In this case it's not just about protecting users (from signing a normal smart account that isn't 7702-ready and has a `setup()`).  It's also protecting devs from having to maintain a 7702-specific version and ensuring that it doesn't inherit any unsigned setup flows from their normal implementation.  Seems like a footgun but technically it can be mitigated by account devs and wallets so I think the input should come from them (aka you 🙂

**yoavw** 16:32
That's true in any case and with any implementation.  Not having calldata just puts more burden on wallet devs, and our job would be to ensure they're aware of the issue

**yoavw** 16:33
To be clear, I support the current version of 7702 (after adding any of the three DoS mitigations), with or without the additional changes.  I think it would be better with these changes but it's good enough either way.

**lightclient** 16:36
why do you think 7702 has a dos problem if we can ensure only one tx per delegated account may be invalidated?

**yoavw** 20:11
This change is one of the three mitigations we discussed.  If you add it, there's no dos problem afaik.  But right now it's not in the EIP.

**lightclient** 21:11
tx pool rules are not core changes and usually not included in the EIP. 4844 was an outlier in this sense

**lightclient** 21:13
when we get to impl and clients want to include this language im open to adding it


### 2024-07-19

**ankitchiplunkar** 12:12
can you explain why EOA pk should be the master key due to this? Is it because:
1. If the user leaks their private keys by mistake their funds are at risk, or
2. The user can bypass on-chain policies for specific contracts so it makes sense to bypass all onchain policies?

**lightclient** 14:52
1. if the user leaks their private key, the funds are still at risk due to permit signatures. the reason we retain the pk as the master is to avoid the user becoming complacent with their pk
2. i don't really understand this

**ankitchiplunkar** 21:26
so between the two designs 
design 1: EIP 3607 is disabled i.e. current spec in main where EOA private key is master key, and
design 2: EIP 3607 is active i.e. EOA private key cannot generate transactions
the security trade-off is:
design 1: user is not complacent, by mistake leaks their private key and all funds of a multi-sig are at risk (since multi-sig can be bypassed), or
design 2: user becomes complacent leaks their private key and tokens which have permit signatures are at risk

do you agree?


### 2024-07-20

**lightclient** 03:02
it's not even complacency, it's difficult to communicate to a user that even though they have "upgraded" their EOA to a scw their original pk is still toxic

**yoavw** 12:58
Clients might not even realize there's a DoS vector if they don't do it.  At the very least, mention it in the security considerations so they're aware of the need to apply some strategy (e.g. limit to 1 pending transaction)

**yoavw** 13:02
True for any form of EOA migration, even if we could solve ecrecover somehow.  The key remains valid on other chains, including ones launched in the future.  If this is the deciding factor, let's be consistent about it and avoid EOA migration proposals in the future.  We already had 5 proposals IIRC, and they all had this problem.


### 2024-07-23

**gumb00** 18:45
some 7702 questions

**gumb00** 18:45
is transaction with empty `authorization_list` valid?

**gumb00** 18:45
is setting the code rolled back if transaction fails?

**gumb00** 18:47
I guess set code transaction can also be creation transaction with empty `destination`. What happens if both the `authorization_list` and initcode execution result set code of the same address, I guess initcode wins?

**lightclient** 20:07
empty list is valid and setting code is not rolled back if the tx reverts. should probably just ban creation txs via 7702

**_shemnon** 20:11
If setting code is permanent perhaps just ban all calls not just creation transactions.  The next TX will get it. It does close a one-time mev-proof window however.

**lightclient** 21:07
sorry not sure i understand this?

**_shemnon** 21:12
Banning creation transactions to prevent some corner case because of them reverting or address collision won't cover all the cases.  The same collisionons can happen by calling create in a normal tx call, or have the normal call revert for any number of reasons.  I don't understand why create transactions create a different issue.

**lightclient** 21:13
I don't think create transactions cause an issue per se, I just think there is no need for create so we should make `destination` required like 4844 and keep it simple

**_shemnon** 22:07
It's better to ban and relax then to allow and ban, but I think there are useful cases where a contract creation could depend on a proxy being set (or a creation of a contract based on a blob being present, such as genesis of an L2). But the practicality of banning for ease of testing is compelling.


### 2024-07-24

**pdobacz** 09:27
Some more questions about 7702:

Has implications to ASE (Address Space Extension) been analyzed?
Are there any restrictions or logic related to the length of `address` being sent via a Set Code Tx and stored in the `0xef01 ++ address` format? I.e. what happens if that `address` is 19 or 32 bytes long

If so, this would be good to include in the rationale of the EIP.

**gumb00** 12:27
empty blob list is not valid in 4844, so maybe makes sense to not allow it here too

**gumb00** 13:27
For code accessing opcodes, I guess both direct target and delegate become warm?

**_shemnon** 13:27
I think the cleanest approach would be to require in the transaction that the address field in each authorization_list tuple to have exactly 20 bytes, which is what the destination field requires in types 0-3.  This should be spelled out in the EIP.

**pdobacz** 14:13
And then in post-ASE (and potentially post-Verkle) world you switch the requirement to be 32 bytes and rely on `codesize` to discriminate between 20- and 32-byte designations? If this works then what you wrote seems enough (and indeed cleanest) for now.


### 2024-07-25

**julrach** 01:16
gm all! after spending a ton of work on 7702, we wanted to put together a writeup that nails down what needs to be done in order to rubber stamp the spec up to this point. we took into consideration all of the open threads being discussed and boiled things down to this.

https://hackmd.io/@otim/BkUQJ5RdA

we hope that this helps us all realign on 7702's mission and bring us closer to the "rubber stamp-ening"!

**.vshvsh** 14:39
[EIP-7702] The Rubber Stamp-ening - Hack...

**ankitchiplunkar** 17:15
hey <@543900561460822016> <@552133098075193354> , I have been talking to several wallet teams and they are backing the proposed changes in this doc. https://hackmd.io/@S9AwbucvTS6GYodLz-G1SQ/S102UtTwA

Given that the latest change is still fresh (is 2 weeks old). I think it would be beneficial to schedule a breakout session between the wallet and client teams to understand why these teams prefer to make different trade-offs with the EIP

Teams who support the above proposal are: Argent, Chainsafe, Fireblocks, Metamask, OneBalance, Rabby, Safe, Trustwallet, Walletconnect, Zerion, 4337 team

**ankitchiplunkar** 17:15
Note, wallet teams want 7702 in Pectra. But they want emphasize that these changes will be very very nice to have and increase the UX feature set.

**lightclient** 17:18
As I've said again and again, this change is not safe due to the fact that once an account is migrated fully to a smart contract wallet, the EOA private key can still spend funds using permit and potentially other mechanisms. Not to mention, the account may still be an EOA on other chains. It's not reasonable to ask that users understand that despite upgrading their account, their private key is still toxic

**lightclient** 17:20
Continuing to push this is only harming our ability to ship any EOA improvement in Prague

**drortirosh.** 17:48
Unfortunately, the alternative is to have a new hybrid account, with an unpredictable security model, as it can be used both as 7702 authority as an EOA.

**lightclient** 17:49
What is unpredictable about the security model ?

**drortirosh.** 17:50
There was one DoS attack we described that may fill the mempool with a huge # of txs, all invalidating each other, and thus very hard to build a block (had to validate and drop most of them). Under such an attack, only large block builders can succeed (eg MEV searchers)

**drortirosh.** 17:51
Yes, it is possible to mitigate (partially) this attack, bit were not sure if that's the only possible one

**lightclient** 17:53
It's perfectly predictable, you can see by looking at the account code if it has delegated via 7702. Unless you have another attack, the original DoS issue already has a several solutions

**lightclient** 17:53
But this is orthogonal to CODERESET, which is itself unsafe and wouldn't be suitable to deal with the DoS in the first place

**ankitchiplunkar** 18:33
Agree that with any migration scheme the EOA private key if leaked can be used to withdraw funds, all EOA migration proposals will have this issue  (https://discord.com/channels/595666850260713488/718596092828057631/1264205801858400366):
1. with the current 7702 proposal if EOA key leaks all user assets are at risk
2. with the proposed change if EOA key leaks assets which have permit or accounts on chains which have not migrated will be at risk (which is a smaller surface area)

If the issue is educating the user about EOAs private key toxicity then it can also be done at the wallet level. Making  the EOA private key a root user comes at the cost of new mempool DOS issues or sacrificing features such as granular onchain permissions and cross-chain locks.

**lightclient** 18:35
you already said this last week

**lightclient** 18:35
I'm not sure how to say it more clearly - it's not reasonable to expect users to understand that their private key is still toxic after migrating their account

**pedrouid** 19:46
<@543900561460822016> would you say that you don’t believe the new proposal is solving the problem completely because of the private key can still be used with permit??

But wouldn’t you agree that reduces the surface that the private key can be used??

**.vshvsh** 19:47
I don't think current 7702 is more safe though, in a sense it won't lead to less exploits/scams. It doesn't change wallet security model, true, but that's not the same as more safe. I think on balance it will lead to worse user security than CODERESET or similar "full migration with limited fallback".

**.vshvsh** 19:47
all advanced security features of SCA are locked behind limiting the private keys power

**lightclient** 19:47
The private key can replace the implementation so there is no confusion about how much power the private key has

**lightclient** 19:48
7702 isn't meant to migrate users away from private keys - it's to help bootstrap the smart contract wallet ecosystem so more dapps will support contract wallets as an interface

**pedrouid** 19:49
But both the existing or the new proposal are not migrating users completely away from private keys

**lightclient** 19:49
CODERESET allows users to completely migrate to a smart contract wallet without a way to revert

**.vshvsh** 19:50
to put it different "you private key continues to be full admin" is easier to understand than "there's a weird edge case with some tokens and maybe something else" but not necessarily more secure

**pedrouid** 19:50
It’s allowing them to migrate completely but also to revert it

**lightclient** 19:50
only if their wallet implements the revert functionality

**lightclient** 19:50
correct

**pedrouid** 19:52
But the ability to revert wouldn’t be siloed for each wallet

**pedrouid** 19:52
A use can still migrate between wallets and call CODERESET

**lightclient** 19:53
I didn't say they couldn't. But they *can* migrate fully to a smart contract w/o ability to revert if the contract they delegate to does not use `CODERESET`

**pedrouid** 19:54
Well the new proposal had 3 parts actually

**pedrouid** 19:54
One of them was to bring back the initCode approach

**lightclient** 19:56
it doesn't really matter once the code is set

**rimeissner** 22:42
Imo it would be helpful to outline the dos vector clearly in the doc to make sure that everyone has the same understanding (or link a resource where this is explained). It currently just says: "DoS vectors were mentioned in the past".

**rimeissner** 22:44
Only if the smart contract supports the codereset opcode or delegatecall, right? If I write a smart account that supports neither then this would be a permanent migration. Or am I misunderstanding something?

**rimeissner** 22:47
Would love to see initCode. There have been previous discussion where the outcome was not to support it (Yoav was one of the people that voiced concerns). Would be helpful to summarize these discussions and say what changed.

**rimeissner** 22:56
Personally I would also be interested in why the different teams would like to see these changes. For some teams this is already clear (4337 - DoS considerations for Bundlers, Safe - initCode makes it easier to initialize a 7702 account, OneBalance - full control to smart account to make them credible). But for other teams it is not as clear (at least for me). Would love to hear that from MM, FB, Trust, Zerion, and others, as this would make it easier to understand what this would concretely enable for these teams (and also if these use cases are impossible with the current 7702, like credible accounts)


### 2024-07-26

**arik_g** 04:35
I totally agree that different teams are looking at different aspects of the proposal here as favorable and I had this discussion with ankit.

For me the value in this proposition is the ability to have a single transaction delegation. I believe that it will allow much faster adoption of smart account code with reduced risk and maybe reduced cost (as you don't persist the code). The different between single transaction delegation and long term delegation is the kind of thing that allows for very quick experimentation and adoption. Although it's not an easy tradeoff against the risk fo bricking accounts once you do long term delegation - so it's not an easy clear-cut choice.

The real optimal solution imho would be the existing merged version with the ability to CODERESET at the end to cancel long term delegation. I did not yet see a strong argument against it that is anything more than "I don't understand the value, I don't like opcodes and its too many options". The reality is there is value, the value is that it will bring better UX to users by providing safer options to use new capabilities.

**.vshvsh** 07:47
I think it's 100% true for the original one (ephemeral  single-tx code) but the current one is making half a leap to full migration and stopping at the point that's not enough to deliver real sca migration: security features and credible commitment not possible. I don't like scope creep as much as the other guy but I think it already sorta happened

**draganrakita** 10:04
Interested in this too. Would like to get a explanation on DDOS. <@177224966398279680> in your post you are mentioning mempool ddos attack

**ankitchiplunkar** 10:08
here is an example from <@727296082484265073>  https://discord.com/channels/595666850260713488/718596092828057631/1263520648290893835

The DOS vector comes from the fact that this is a new type of account (SCA & EOA both at the same time), the vector can be mitigated but will require changes on the network layer. 
I think ansgar and matt both have proposed changes to tackle this vector, enabling 3607 for migrated accounts is the third type of mitigation.

**rimeissner** 11:44
So the DoS vector is not 4337 related, but a general DoS vector, right?

**rimeissner** 12:42
Just to fully understand, would a "do not persist" flag also cover your use case?

**lightclient** 13:31
this isn’t true at all, the current 7702 proposal gives us the same ability to bootstrap the smart contract wallet ecosystem as all the previous iterations

**arik_g** 14:14
yes, "do not persist" flag would be a good addition and solve this issue without adding the new opcode

**lightclient** 14:20
I don't think any of you actually care about DOS vectors on the protocol, so let's not pretend and use them as rationale for allowing full EOA migration. there are several fine mitigations that retain the current security profile of 7702

**pedrouid** 15:00
We are basically proposing 7702 to allow:
- EOAs to fully migrate/upgrade to SCAs
- EOAs to revert back from SCAs
- EOAs to support SCA features in a single transaction

**pedrouid** 15:01
It’s essentially both full migration and original 7702 scope in a single proposal

**pedrouid** 15:01
But most importantly it creates a clear distinction between EOA and SCA

**lightclient** 15:01
I get what you're proposing. I don't agree with it for the reasons I outlined, which have not been addressed

**draganrakita** 15:01
Just exploring this, what would happen if  we just ban transaction of accounts that got delegated?

**lightclient** 15:02
in the txpool or in consensus?

**draganrakita** 15:02
both 🙂

**draganrakita** 15:02
was exploring as consensus, but for txpool can be valuable

**lightclient** 15:05
then you can’t self relay txs to your smart contract wallet or change your wallet implementation / deactivate

**draganrakita** 15:06
But your signature for changing smart contract comes from eip7702 tx (AuthList), not from ordinary transaction.

**draganrakita** 15:07
You will disable to directly call from that account (with no eip7702 tx), not sure how painful is that.

**julrach** 15:59
we proposed that the dos attack can be mitigated by lowering the maximum number of pending 7702 transactions in the mempool to 1. this would guarantee that hybrid eoas could have at most 1 transaction invalidated per block

**julrach** 16:01
i actually wrote about this in my codereset response hackmd, people seem to like the suggestion
[attachment: image.png]

**lightclient** 16:05
I'm talking about self-relaying. Yes you can still modify your 7702 delegation, but you'd need to get that included through a relayer. I don't see any point in doing this

**jochembrouwer** 16:07
I have a proposal for 7702 to ensure that only one EOA can send the 7702 tx (this is an optional feature) https://github.com/ethereum/EIPs/pull/8763

**lightclient** 16:08
what does this do? ties your auth to a specific relayer?

**jochembrouwer** 16:22
It ensures that only one EOA can send a 7702 tx to delegate the account. In the current signature encoding every EOA can send the 7702 delegation. I can't think of an example but I'm rather sure that if we don't do this we could get MEV stuff going on with 7702 delegations

**g11tech** 16:31
I think above is very useful to narrow security scope for those who might want to

**g11tech** 16:32
another PR: https://github.com/ethereum/EIPs/pull/8762 which Matt has already seen but brining up here to get more opinions

**draganrakita** 16:40
While we are talking about PRs. https://github.com/ethereum/EIPs/pull/8746 it is related to decoding clarification.

**jochembrouwer** 16:50
Left a comment 🙂

**draganrakita** 17:25
Invalid should be correct term here

**lightclient** 17:26
unless you have an example, I don't think it makes sense to preemptively add complexity to the EIP

**lightclient** 17:29
how are you dealing with 2930 access lists? my understanding is there is also no limit to those

**draganrakita** 17:30
If any item in list is not correct size tx is invalid, right?

**draganrakita** 17:31
This is about having 100bytes nonce inside AuthList, to make it invalid

**lightclient** 17:31
sorry i see, this is about elements in the list

**jochembrouwer** 18:25
Ex EOA signs a sponsor transaction to ensure that EOA gets pointed to contract A, and as sponsor will give `tx.origin` X eth. Once this signature gets submitted, one could imagine that there will be a "battle" for any EOA to get this sponsorship bonus (thus net paying a gas price which in the end will lead to near-zero profit). (Or it will get MEVd out). Same situation as accounts which private key got leaked and ETH gets deposited into the account. This is up for grabs so a massive amount of txs are submitted which in the end will yield the minimal amount to be sent to the "winner" (or, as for now get MEVd out)

**lightclient** 18:34
what's the issue with this? this type of mev event is already possible today in different scenarios

**lightclient** 18:34
the example you gave is rather contrived and can be avoided by just sending the ether to a fixed address instead of `origin`

**rjected** 19:06
Sorry, hard to follow the dos discussion. For the record I do not believe there is a dos problem with 7702, because I'm convinced of the pending tx mitigation.

I will be scoping, and possibly implementing, the mempool changes for reth to hopefully put the dos discussion to rest. People are mentioning 3 mitigations:
* IIUC one is limiting pending txs s.t. only one 7702 tx can be invalidated.
What are the other two?

**lightclient** 19:09
* <@415548822983278593> proposed that we extend the authorization list to include a list of "active addresses" which can be used to reason about statically if an account may sweep its balance, causing pending txs to be invalidated. if the account isn't included in the list then the delegation designation will not do anything
* don't allow 7702-upgraded accounts to originate txs - obv i don't really think this is the right solution as has many problems which we're discussed previously

**lightclient** 19:09
probably some others

**rjected** 19:20
I see, that makes sense, thanks!

**gregthegreek** 21:01
I did sign off on the original proposal, and still stand that current 7702 needs a lot of work. 

<@792822129019584562> has added some good steps but we’re still far from perfect 

Frankly considering that under the current structure of how the account model works in Ethereum there will never be a perfect solution for EOAs to match 4337 capabilities. In that same vein, I don’t think we should force an upgrade for any user to any implementation version. 

If we want to enable the simplest improvement to the protocol, and baby step our way to something meaningful we should seriously reconsider something similar to 3074 + authsurp. 

Why?
1. Most L2s are on-boarding a ridiculous amount users via SCW
2. The existing user base will shrink in size comparatively, as in more will start with scw rather than EOAs
3. The simplest migration path is a batched 3074 call to move all assets to a scw and be done with it. 

I’m not sure if V has been chatting with anyone lately, but considering he made 7702 it would be nice to hear some thoughts on the subject.. he swung so hard and now we’re in a huge stalemate. That I will argue, is tough to get out of.

**lightclient** 21:13
I think 7702 is in a good place and there is no need to go back to 3074. Some groups feel 7702 doesn't perfectly fit their desired use case, but by and large, 7702 addresses the goals we set out to solve for users: improve execution abstraction (like batching), allow tx sponsorship, and support privilege de-escalation -- all the while allowing users to use smart contract wallet impls that are virtually identical to non-EOA scw accounts

**lightclient** 22:48
a few (hopefully not controversial) spec updates: https://github.com/ethereum/EIPs/pull/8766

**lightclient** 22:48
```

    disallows contract creation via 7702 tx, like the restriction on 4844 txs
    bans zero length authorization lists in 7702 tx
    charges the regular 25k gas in case an account doesn't exist before placing the delegation designator
    charges an additional COLD_ACCOUNT_READ gas during delegate resolution if the account hasn't been warmed yet
```

**.vbuterin** 22:48
Yeah it feels like we're in a place which is actually pretty good, we have a few different versions that are all "good enough for a lot of use cases" and are quibbling on details

**.vbuterin** 22:49
Maybe we need another breakout call, and agree that that's the last call for changes?

**.vbuterin** 22:49
And after that just disagree-and-commit even if the proposal is imperfect

**.vbuterin** 22:52
I propose Aug 1 or Aug 2? Want to let people rest a bit after the research workshops and edcon

**.vbuterin** 22:57
Some also want Jul 31

**.vbuterin** 22:58
And for the time, either eth o'clock or one hour earlier if there's a conflict?


### 2024-07-27

**gregthegreek** 06:44
Eth o’clock 🤔?

**arik_g** 07:01
My guess is 10 AM EST - wonder if that's correct... I was thinking everyone gets it except me 😄

**smartprogrammer** 23:15
for the first point, i was worried it would disallow all contract creation, but i see only in the context of the tx, and create and create2 opcodes can still be used so we all good.
for the last point, arent the designated address all automatically warm since they are mentioned explicitly?

**smartprogrammer** 23:25
I get it now. i forgot that you can designate in a tx and then access your designation in another. All those points make sense in my view.


### 2024-07-28

**.vbuterin** 01:07
1400 UTC

**.vbuterin** 01:25
I guess 1400 UTC on the 31st it is!

**gregthegreek** 02:58
Is that acd normal time lol? Where is eth time derived from ?  😅

**.vbuterin** 05:28
yeah it's the normal time for acd and also lots of various other ethereum calls

**.vbuterin** 05:28
it's the only timezone that's sort-of-ok for everyone from san francisco to east asia

**lightclient** 13:37
post agenda topics here pls

https://github.com/ethereum/pm/issues/1118


### 2024-07-29

**gumb00** 10:46
Is this intended that `BALANCE` is not affected by delegation?

**lightclient** 12:45
i think so - since it doesn't have anything to do with code loading, it should always just return the balance of the requested address

**gumb00** 13:04
BALANCE of delegated address may produce result different from CALL into this address returning SELFBALANCE... I don't know if this can be an issue

**lightclient** 13:05
they should return the same value? SELFBALANCE would be executing in the context of the called address, not where the code lives

**gumb00** 13:06
oh I see, I missed that


### 2024-07-30

**gumb00** 12:16
some observations about

> 5. Charge the sender PER_EMPTY_ACCOUNT_COST if authority does not exist in the trie. Abort immediately if the sender balance is less than this value.

1. I think you meant `PER_EMPTY_ACCOUNT_COST * effective_gas_price` 

2. Authorizations are not rolled back for aborted transaction, so abort in this case also wouldn't roll back previous authorizations in the list (I guess it's fine or at least consistent)

3. This changes the guarantee that valid transactions will not fail with not enough sender balance - i.e. extra balance check is required when transferring value

**gumb00** 12:53
> If a code reading instruction accesses a cold account during the resolution of delegated code, assess an additional [EIP-2929](eip-2929.md) `COLD_ACCOUNT_READ` cost of `2600` gas to the normal cost.

I think it should be extra `100` if delegated code was warm, `2600` if cold


### 2024-07-31

**ankitchiplunkar** 08:02
where does the storage (key value store) for the current 7702 lie? at the EOA address or the delegation contract?

**daniellehrner** 09:07
At the EOA

**gregthegreek** 09:20
Are there any outstanding draft PRs that would change 7702 or can I assume what’s currently merged is most up to date?

I ask because myself and others keep gaslighting one another over what’s latest and what isn’t

**daniellehrner** 09:54
There's a breakout call today to talk about the EIP. After that it might change again: https://github.com/ethereum/pm/issues/1118

**lightclient** 13:07
> I think you meant PER_EMPTY_ACCOUNT_COST * effective_gas_price
It seems common for EIPs to drop `effective_gas_price` multiplier when discussing gas costs as it is implied when discussing that unit. I can make it clearer we're discussing gas though

> Authorizations are not rolled back for aborted transaction, so abort in this case also wouldn't roll back previous authorizations in the list (I guess it's fine or at least consistent)
This makes sense to me since there is nothing conditional about an authorization. If it is included, it's included. Only the execution can be conditional

> This changes the guarantee that valid transactions will not fail with not enough sender balance - i.e. extra balance check is required when transferring value
could you expand on this? i don't think i understand

**lightclient** 13:22
this might address some of your concerns https://github.com/ethereum/EIPs/pull/8775

**gumb00** 14:24
thanks, charging it as intrinsic cost and refunding is less awkward way, yes

**lightclient** 14:25
cool thx for the feedback

**gumb00** 14:26
this still needs to be changed/clarified I think

**lightclient** 14:26
100 gas is for storage no? i think the warm account read is rolled into CALL* family?

**gumb00** 14:33
account access too

EXTCODESIZE, EXTCODECOPY, EXTCODEHASH and CALLs  all charge 100 if warm, 2600 if cold

in 7702 they should be 100 or 2600 [+ 100 or 2600]

**lightclient** 14:38
ah you're right, i will update it

**gregthegreek** 16:48
dumb Q: how does current 7702 support sponsorship if the EOA needs to actually deploy the tx type?

**daniellehrner** 19:44
The EOA only needs to sign the autorization, not the tx. The tx sponsor includes the signed authorization into a 7702 transaction and sends it.


### 2024-08-01

**gumb00** 09:44
Does external transaction into delegated account also follows delegation and executes the code? EIP only mentions instructions

**gumb00** 10:00
I guess so, otherwise every transfer would just fail

**gumb00** 10:01
And another nitpick:
> 4. Verify the nonce of authority is equal to nonce.

I assume this includes checking that nonce = 0 for authority that doesn't exist yet. Better also to explicitly clarify in spec.


### 2024-08-05

**nordbjerg** 14:39
Hey guys, there seems to be a lot of PRs open for EIP-7702 and I was just wondering if we have a general feel for what is most likely going to be merged for devnet-3?

**lightclient** 16:25
no substantial changes to 7702 are currently planned, just sorting out some of the finer details


### 2024-08-06

**nordbjerg** 12:56
Thanks, so no new fields or behavior planned, just minor adjustments?

**lightclient** 12:56
correct

**nordbjerg** 12:57
great, thanks!


### 2024-08-08

**draganrakita** 10:37
Was wondering if refund means just reducing spend gas (erasing cost. First call has more gas), or incrementing gas refund (and doing min 1/5 of spent gas at the end)?

**draganrakita** 10:37
Would assume first case, but refund word made me thing about second case.

**daniellehrner** 14:27
I am a bit uncertain about the gas refund. In the 7702 spec is says:
> If any of the above steps fail, immediately stop processing that tuple and continue to the next tuple in the list. It will in the case of multiple tuples for the same authority, set the code using the address in the last occurrence.

Step 5 for example is `Verify the nonce of authority is equal to nonce.` and step 6 is `Refund the sender PER_EMPTY_ACCOUNT_COST - PER_AUTH_BASE_COST gas if authority exists in the trie.`

Does stop processing mean here that for example the nonce validation fails we don't refund the sender even though if the authority is already in the trie?

**lightclient** 14:28
correct

**draganrakita** 14:38
<@543900561460822016> can you clarify this for me, does refund in this sense means adding gas back?

**lightclient** 14:39
I think it should behave like other refunds, credit the account after the tx?

**draganrakita** 14:42
That would be common flow. Ty

**draganrakita** 15:16
<@543900561460822016> this should be good to go: https://github.com/ethereum/EIPs/pull/8746


### 2024-08-09

**daniellehrner** 13:22
Is the list of the op codes affected by 7702 complete? `EXT_CALL`, `EXT_DELEGATECALL` & `EXTSTATICCALL` aren't in the list, but should be affected as well, shouldn't they?

**lightclient** 15:26
these ops are in the eip?

**lightclient** 15:26
[attachment: Screenshot_2024-08-09_at_09.26.11.png]

**lightclient** 15:26
(there is no "EXT_CALL", that's just CALL)

**daniellehrner** 15:27
Ok, thanks than I misunderstood that

**draganrakita** 23:55
Are there any state tests for latest EIP-7702?


### 2024-08-10

**gakonst** 21:24
Echoing this -- we really need this so would be a high priority for the authors to share some to ensure we can test it out amazingly well


### 2024-08-11

**jochembrouwer** 16:11
I have a question regarding 7702

https://eips.ethereum.org/EIPS/eip-7702#behavior

Rule (3) adds `authority` to `accessed_addresses`. What if a verification fails (e.g. 4 or 5), does this keep authority in the accessed addresses or does it remove it? (I assume keep it in?)

**draganrakita** 17:59
It should keep it as both steps 4. and 5. require loaded account from db.

**jochembrouwer** 18:20
Yes, makes sense, was also my line of thought, thanks 🙂


### 2024-08-12

**draganrakita** 07:54
Order of steps were switched to  make this more obvious: https://github.com/ethereum/EIPs/pull/8790

**parithosh** 09:38
Note, we decided on ACD last week that the focus of the next devnet would be 7702 + all existing EIPs in devnet-2. I think most of our testing on devnet-1 has completed, so once 7702 is ready we're ready to launch devnet-3. 

What PRs need to go in before 7702 is considered "ready" for devnet-3?

**jochembrouwer** 14:55
This is not mentioned explicitly in the EIP, but I assume the designated address pointed to by the 7702'd address should become warm, right?

**lightclient** 21:25
yes, i will make it explicit in the EIP

**jochembrouwer** 21:26
Cool 😄

Could you also fix this mini typo? `For example, EXTCODESIZE would return the size of the code pointed to by address instead of 24 which would represent the delegation` (24 -> 23)

**lightclient** 21:29
yes, thank you


### 2024-08-15

**draganrakita** 10:19
On CALL action if execution reverts, should delegated account stay as warm loaded (target account stays warm)?  Would assume yes.

**draganrakita** 11:08
And would need one clarification, if tx to is pointing to eip7702 bytecode do we charge additional gas for delegated bytecode load?

**lightclient** 12:32
it should follow the same behavior as CALL does today for a normal target, which i assume is keep it warm

**lightclient** 12:39
i'm inclined to leave it as-is and just consider it paid for out of the general 21000 cost of originating the transaction

**draganrakita** 12:53
Awesome, thanks


### 2024-08-19

**parithosh** 09:15
I guess all the clarification EIPs for 7702 are merged in?

Could we have a status update on client team readiness? 
Spec for devnet: https://notes.ethereum.org/@ethpandaops/pectra-devnet-3
afaik the exec-specs-tests team would need a ready client to fill the tests and release it (?)

**jochembrouwer** 11:46
Yes, I am working on it 🙂 https://github.com/ethereumjs/ethereumjs-monorepo/pull/3581

**jochembrouwer** 12:15
Filling the tests has found bugs on our side, but also likely bugs on the testing side, I can post them if you want to take a look to see if I am correct regarding those tests?

**nordbjerg** 12:56
I guess all the clarification EIPs for

**gumb00** 16:50
Hm why is setting the delegates happening *after* bumping tx sender nonce?

I find it would be much less weird if it was before.

**gumb00** 17:01
If transaction reverts, bumping the nonce is rolled back together with the rest of execution side effects.

Setting delegates is not reverted, so it's like "system"-level operation that happens outside of execution, something on the same level as warming up accounts from access list and charging for blobs (the latter is not rolled back either)

**lightclient** 18:15
if a tx reverts, the sender nonce bump is not rolled back?

**nordbjerg** 20:25
EIP-7702 says all code loading operations should return the bytecode the EOA delegates to, not the delegation designator. Does this also apply to `eth_getCode`?

**jochembrouwer** 20:29
I asked this a few days back 🙂 https://discord.com/channels/595666850260713488/804019759934078987/1274335544058576916

**nordbjerg** 20:29
ah, great! tysm


### 2024-08-20

**gumb00** 09:44
ah that's right

**jochembrouwer** 14:12
Ok, now I am confused. If the tx reverts, then any nonce/delegation changes are not rolled back?

**jochembrouwer** 14:13
So if in tx account A delegates account B, but the tx itself OOGs, then B still is delegated?

**lightclient** 14:33
yes, there are no rollbacks except as defined in the EVM

**jochembrouwer** 14:38
Ok, interesting. I know that it is not mentioned in the EIP, but I actually assumed that the delegations were rolled back if the tx went OOG

**gumb00** 14:55
yeah definitely worth to mention in EIP

**gumb00** 14:58
(I found some way to make this work)

**jochembrouwer** 15:57
I have another edge case. What if I delegate account A to account B, where account B SELFDESTRUCTs. In the same tx as delegation, I call account A, so this will call selfdestruct on itself. Since this technically creates a ""contract"" in the same tx, should it be deleted?

**jochembrouwer** 16:00
Wait nvm we dont want to delete EOAs from state. But I think this should also be clarified in the eip


### 2024-08-21

**pdobacz** 07:31
One can also further complicate this scenario, where in the tx I call account C, which calls CREATE/CREATE2, which creates the B, and only afterwards C calls A, causing the selfdestruct. I suppose the end result should be the same, but this crosses paths with eip-6780 even more

**jochembrouwer** 10:02
Yeah we definitely should not selfdestruct the EOA otherwise you get the weird situation that you can also start to replay txs 😅


### 2024-08-23

**gumb00** 17:07
What happens if delegating to a precompile, the call to an address that delegates to precompile, executes the precompile or not?


### 2024-08-24

**lightclient** 03:13
if you delegate to a precompile it would look up the code store stored at the precompile address and see it’s empty

**jochembrouwer** 08:41
Does it execute the code? So will it execute the precompile?

**_shemnon** 13:45
There should be an EEST asserting this

**jochembrouwer** 13:58
There is one, but this asserts the precompile runs IIRC. EDIT: this is not the case, it asserts the RETURNDATASIZE is 0

**jochembrouwer** 13:59
At least JS is currently executing the precompile (at least, this is how I coded it, not sure if it actually does it 😅 )

**jochembrouwer** 14:00
I am not sure if it should run the code, I actually assumed it should run the precompile

**jochembrouwer** 14:01
Let me check what happens 😅

**jochembrouwer** 14:10
~~ <wrong ping to `@marioevz` here>  the tests are wrong for the precompiles. It does not call into the precompile, it calls to `0xa94f5374fce5edbc8e2a8697c15331677e6ebf0b` ~~

**jochembrouwer** 14:10
<@543900561460822016> it is still not clear to me if one delegates to the precompile, if it should run the code or not. If it should not run the precompile, then I think this should be added to the EIP as a clarification

**jochembrouwer** 14:13
Ok, I just checked if I fix the test, then EthJS fails. EDIT test was right

**lightclient** 14:19
it should not run the precompile

**lightclient** 14:20
there is no “code” in the precompile, so you can’t delegate to it

**jochembrouwer** 14:21
Ok, interesting

**jochembrouwer** 14:22
Will directly fix our code 😅

**jochembrouwer** 14:25
Nvm Im dumb

**jochembrouwer** 14:25
The test is correct actually 😅


### 2024-08-29

**pdobacz** 11:10
The case of ERC-721 `safeTransfer` vs EIP-7702.

ERC-721 (similar for ERC-1155) standard tokens have a `safeTransfer` functionality, which provides a safe guard against sending tokens to an account which cannot interact with them. For recipients with code (`EXTCODESIZE != 0`) `safeTransfer` calls back to the recipient with `onERC721Received` and expects a certain magic value to be returned, otherwise reverts the transfer. Code size is checked because EOAs are assumed to always be able to interact with the token.

EIP-7702 introduces a case of recipients with EXTCODESIZE != 0, which do not respond to `onERC721Received`, but are valid because they are an EOA. Is this a concern?

**lightclient** 12:53
I don’t think so, users should delegate to wallets that respond to onERC721Recieved


### 2024-08-30

**lightclient** 07:53
I made a different proposal to describe the bound checks on 7702 https://github.com/ethereum/EIPs/pull/8840


### 2024-09-02

**gurukamath** 15:45
Yes. Some clarity on this in the EIP document is required. So, if I understand it correctly, we don't allow delegations to pre-compiles in the first place.

**jochembrouwer** 15:46
These are valid i.e. not rejected, however if you try to run the delegated account it wont run any code (just like if you point a 7702 address to an empty account / account with no code)

**gumb00** 15:48
yeah it allows them, the address just will have leading 0s

**lightclient** 16:35
exactly, it isn’t prohibited, it just returns empty code


### 2024-09-03

**gumb00** 12:42
<@543900561460822016> Another condition when either authorization or entire transaction should be invalid is nonce == 2^64 - 1 

this is similar to condition for transaction nonce from https://eips.ethereum.org/EIPS/eip-2681

**lightclient** 12:44
true, i can add that


### 2024-09-05

**pdobacz** 09:55
<@727296082484265073> Hi, I think it was you who on recent ACDE posted a message about not being in favour of ISCONTRACT opcode [proposed in EIP-7761](https://github.com/ethereum/EIPs/pull/8838), from a general AA standpoint. We're trying to gather arguments in the discussion about having it (and when). Would you have a moment to expand on this argument (we can then put it into the EIP's Rationale), please?

**chfast** 10:18
So from the comments from the implementation of 7702, it looks it adds a new EVM execution mode (next to "normal" and "static") where some instructions behave differently as in other modes. Is this expected in the implementation?

**lightclient** 10:29
it doesn't really create a new mode, it completely modifies all code accessing ops in all situations

**gumb00** 14:06
The new mode is like "execute the code of account A in the context of account B; if A is a precompile execute empty code"

It's very similar to the mode in which DELEGATECALL executes, except the precompile part is different

**gumb00** 14:09
But I think it's a bit of EVMC API perspective specifics, other implementations might not see it like this

**chfast** 14:19
This kinda makes it different from `DELEGATECALL`. Does it make sense?

**gumb00** 14:56
at least for evmone it definitely would be fewer special cases, if precompiles were executed

**lightclient** 21:17
i don't have much of a preference. if it is creating complexity we can just execute the precompiles


### 2024-09-14

**yoavw** 19:28
Indeed, I'm not in favor of this opcode.  EOF removes code introspection and I don't think we should add it back.  From AA standpoint the rationale is that code checks are often used to discriminate between EOA and AA, preventing smart contract accounts from calling certain contracts.  As long as this is common, AA remains a 2nd class citizen on Ethereum.  AA is a part of the Ethereum roadmap so I don't think we should add opcodes that preclude it.  If I understand correctly the rationale for this opcode is to support standards that perform callbacks when the caller is a contract.  If that's the use case then maybe it could be fixed in the standards instead.  E.g. call a different function when callback is expected, or call `supportsInterface(<callback>)` in a `try/catch` block to check if the account is a contract that supports that callback.  Checking for code rather than a specific interface seems like a layering violation.

**_shemnon** 22:13
If there's a trick that 721 could use to divine a contract is an account or not outside of code size length, what is to preclude contracts from discriminating between AA and EOA that way?  Alternately, they could call the AA with a well known AA function (like authorize) and discriminate based on the presence of that.

**_shemnon** 22:14
The presence or absence of HASCODE I don't see changing the ability of contracts to detect they are being called by an AA and behaving differently, perhaps it's more difficult as you have to update your detection libs when new AAs drop.


### 2024-09-15

**yoavw** 14:04
These contracts don't *try* to discriminate against AA. It's just collateral damage to what they do try to achieve. They don't want to be called by contracts, any contracts. Common examples:
1. DeFi protocols that are not designed with flashloans in mind and try to prevent flashloans by only accepting calls from eoa. It also breaks their compostability and they'd be better off implementing the protocol with flashloans in mind. But as collateral damage they discriminate against AA.
2. NFTs with on chain royalties, trying to prevent wrapping (to evade royalties) by preventing transfer to contracts. They can probably be tricked by constructor code, I never checked.

We can't really prevent this, but I hope we can at least not encourage it by adding an opcode for it in EOF.

For the use case this opcode tries to support, doesn't it make more sense to use a standard check (supportInterface) rather than checking for a contract and making assumptions about its code?


### 2024-09-16

**chfast** 11:02
They try to solve different problem: calling "supportInterface" on an EOA returns nothing yet they still want to support EOA.

**pdobacz** 14:24
Aaah, I think now I understand what is the argument being made there. It's not that the 721's pattern is problematic for AA per se. It is rather that we're fixing it with HASCODE, which will also be used in other patterns (as Yoav listed), which are problematic for AA. So I'm guessing "These contracts" wasn't about 721 specifically (correct me if I'm wrong).

**pdobacz** 14:25
That being said, `supportInterface` is not an option for 721


### 2024-09-17

**yoavw** 00:22
Indeed I wasn't talking about 721 but about contracts that try to prevent calls from contracts,   Why is `supportsInterface` not an option for 721?  The contract has to call `onERC721Received` when available, but also support EOA that doesn't have it.  The contract could distinguish between three cases:
1. EOA - the call to `onERC721Received` does not revert but also doesn't return the required magic (or anything else).
2. Contract that has `onERC721Received` - returns the magic.
3. Contract that doesn't have `onERC721Received` and doesn't have a non-reverting fallback() - reverts.

The one case it doesn't identify is contracts with a non-reverting fallback() which doesn't return anything.  But if the contract supports ERC-165 (supportsInterface), it could be identified as well.  If it doesn't then indeed it is indistinguishable from EOA, but how common is this problem?

**pdobacz** 12:48
Right, thank you for spelling this out. "Not an option" was too strong, ERC-165 just doesn't solve for all edge cases. Also one would need to upgrade ERC-721 to something new, or treat it with some leeway (substituting the code.size > 0 check for the ERC-165 check). 

> how common is this problem?
If EIP-7761 gains momentum, this will need to be investigated, good point.

Thanks for all the answers, I'll distill them into Rationale sections in 7761 at one point.

EDIT: ERC-721 from OpenZeppelin seems to support ERC-165, so it would cover the I guess most common error case of sending something to the token address.

**frangio_** 14:23
IMO, it's absolutely *not* the case that AA is held back by contracts attempting to discriminate against accounts with code...

the main obstacle for AA adoption is the assumption that accounts can produce ECDSA signatures, and the lack of adoption of ERC-1271 (and ERC-6492!)

in this sense, i would even say that HASCODE is an _enabler_ for AA, in particular for the migration of EOAs. because it provides a way to override the assumption that an account's ECDSA signatures are legitimate. i.e., a contract can implement the logic that if the account has code then only its ERC-1271 signatures should be considered authentic

**frangio_** 14:37
<@727296082484265073> can you provide examples of code in the wild to support the idea that HASCODE will hold AA back?

the only things i can think of have been NFT drops that try to prevent accounts from claiming more than one token or whatever

we have been saying that this is a terrible idea for years. extensive notes explaining that this check is gameable have been in openzeppelin's documentation since 2019, and we were explaining it to people even before that

these people do not care, and if they don't have HASCODE in EOF, they will either:
a) not use EOF
b) use EOF and implement some other deranged check like requiring an ECDSA signature to prove an account is an EOA

so i really don't think this is a good motivation to block the addition of an opcode with legitimate use cases, which only provides an extremely limited form of code introspection (if it does at all, i would argue it doesn't) that otherwise doesn't seem to conflict with EOF's objectives

**frangio_** 14:44
Right, thank you for spelling this out


### 2024-09-23

**daniellehrner** 16:24
As we are preparing devnet-4 already. Do any wallet providers or other testers have any feedback on 7702 and want to change something in the spec?


### 2024-09-26

**ahmedalbalaghi** 13:25
how many dapps have been active/testing/being a part of the 7702 spec and discussions?

**lightclient** 13:28
7702 isn't really a change that dapps need to engage with. we've had a fair number of wallets active during the spec discussions

**frangio_** 15:26
there is an old note about 7702 enabling universal cross chain deployments that is no longer valid. i've opened a PR to remove it

however, without any solution for cross chain deployments, it feels like chain-agnostic 7702 signatures (chainId = 0) are not really able to fulfil their purpose? i'd love to hear people's thoughts on this...

https://github.com/ethereum/EIPs/pull/8909

**lightclient** 15:27
i feel like chain agnostic sigs are still useful for deploying a smart contract wallet everywhere? even on chains that don't yet exist

**frangio_** 15:28
there is no strong guarantee that the code pointer will be valid on new chains afaik

**lightclient** 15:28
that's fair

**frangio_** 15:30
there is a potential change to 7702 that would make it good for cross chain deployments that was proposed at one point. i just added it to the PR description as an alternative. not sure if there are any significant issues with it


### 2024-09-30

**ak4222** 13:44
Regarding 7702 and tx propagation


### 2024-10-10

**jochembrouwer** 02:12
Hey all, I integrating the latest devnet-4 changes to 7702. There is one thing I noticed:

This PR https://github.com/ethereum/EIPs/pull/8845  changes tx-validity by simply constraining the variables to a fixed byte size (this is fine). However, it removes the check on `"s": unsigned 256-bit integer and value less or equal than "secp256k1n/2", specified in [EIP-2](./eip-2.md).`, which (if we want to keep this) should likely be moved to a runtime check (i.e. when trying to run this in the EVM, thus costs gas in case if this condition is violated).

Am I correct that this is removed, because trying to "flip" the signature here would change the entire message, so that would also require signing a different txhash from the EOA which sends this tx? So flipping the signature here is practically not possible, unless you let an EOA sign a completely new message? 

( CC <@543900561460822016> )

**lightclient** 02:31
i can add it back in as a runtime check

**jochembrouwer** 02:33
Yes I'm actually not sure here, for txs in general this s check makes sense, because if you thus sign a tx you now essentially sign two txs (the one you signed, and the "flipped" one), but for these authority lists you would have to sign it again. So I'm not really sure if it is necessary (although the check of course is super simple)

**jochembrouwer** 02:33
No strong opinion but just wanted to raise the point that the check itself got removed 🙂

**daniellehrner** 08:11
If a delegation points to a precompile we return empty code. But what about the gas costs for resolution? Do we still follow EIP-2929 and charge `WARM_STORAGE_READ_COST` in that case?

**jochembrouwer** 08:15
I think you are thinking about this from a different perspective. (And maybe the text in the EIP could be made even more explicit to avoid this). There is not a check that the delegated address is in the "precompile addresses". The behavior what should happen is this: if you perform an operation like CALL / EXTCODE* on a delegated account, then read the code from the delegation and run the opcode in that context. Since precompiles have no evm code, it thus runs nothing. However, some clients (at least EthereumJS) assumed that the precompile code should be ran. The text regarding those precompiles should be interpreted as such.

**jochembrouwer** 08:15
(So, in the situation of a delegation to a precompile it would behave exactly the same as if you would point it to an account with no code, such as a non-delegated EOA)

**daniellehrner** 08:16
Makes sense, I just wanted to double check.

**daniellehrner** 08:17
Another things about gas costs. The EIP says:
> Additionally, if a transaction's `destination` has a delegation designation, add the target of the delegation to `accessed_addresses`.

Which makes sense, but shouldn't we also charge for the resolution in this case? Right now it seems we don't.

**jochembrouwer** 08:30
You mean extra costs if you call into a delegated account to load the code? I see where you are coming from, but I would argue that this is part of the 21k upfront cost of a tx. Note that the gas cost for this could be comparable to a cold EXTCODECOPY, which is 2600 gas, slightly less than 1/8 of the 21k upfront costs

**daniellehrner** 11:10
Yes, exactly. It's an extra cost that we don't have for non-delegated accounts. In the latest spec it's even possible to remove the the delegation completely, so it wouldn't affect accounts that try out delegating code but afterwards remove it.

If we want to encourage accounts to use delegation and don't charge this fee to make it a bit cheaper, it's fine for me. I just wanted to make sure that this is a conscious choice and not something that is missing in the specs.

**lightclient** 14:22
fix is out https://github.com/ethereum/EIPs/pull/8950

**jochembrouwer** 14:31
Will check

**jochembrouwer** 14:34
Approved 🙂


### 2024-10-16

**frangio_** 16:53
Update EIP-7702: Remove old note about u...

**frangio_** 18:56
opened a PR with the proposal to change interaction of EXTCODE* with delegations

https://github.com/ethereum/EIPs/pull/8969

**frangio_** 18:58
there is an even more conservative option which is for those opcodes to observe the delegation designator prefix only, similar to EOF contracts. this may be in line with removing avenues for "introspection"


### 2024-10-17

**gurukamath** 09:54
<@508125616940515329> <@543900561460822016> What is the latest on https://discord.com/channels/595666850260713488/753271902520213625/1277584002236284988
?

Unless I'm missing something, the current 7702 spec suggests a cap on 7702 authority gas refund (20% of the execution gas), which is the normal refund flow.

However, if the original idea was to charge the empty account gas for all the auth tuples and then provide refund for all non-empty authority accounts, a cap on this refund seems a bit odd.

**jochembrouwer** 10:43
It is not part of the refund cap IIRC, so just apply the refund 🙂

**jochembrouwer** 10:43
Let me check though

**jochembrouwer** 10:44
Nvm, it is part of the global refund (in our code). However now I am confused, I thought it should actually not be capped by this 20% refund maximum


### 2024-10-18

**gumb00** 13:04
EIP states that global refund is used
> 7. Add PER_EMPTY_ACCOUNT_COST - PER_AUTH_BASE_COST gas to the global refund counter if authority exists in the trie.

and I think there're tests for that

**jochembrouwer** 13:05
Yes so its subject to the 20% refund cap of total tx gas used right? This is how EthJS implemented it (and this should be covered by tests)

**daniellehrner** 13:17
I have a doubt regarding the emptiness check for accounts with delegation (again):

For `EXTCODEHASH` we check the emptiness of the target of the delegation. But what about the emptiness check when sending ETH via `CALL` operations? When we send any amount greater than 0 ETH with a `CALL` we charge extra gas for the account creation if the recipient is empty.

So in the following scenario:
Account A: sends ETH via CALL -> Account B
Account B: has set a 7702 authorization to account C
Account C: has no code and is empty

Which account do other clients check for emptiness? Is it B or C? In Besu it's currently C, the same as for `EXTCODEHASH`, but this means we are effectively charging too much gas, because we charge gas for creating an account when account B already exists.


### 2024-10-22

**ak4222** 11:04
I have a doubt regarding the emptiness


### 2024-10-24

**yoavw** 13:58
Sorry I missed this.

> IMO, it's absolutely not the case that AA is held back by contracts attempting to discriminate against accounts with code...
> 
> can you provide examples of code in the wild to support the idea that HASCODE will hold AA back?

I don't have a comprehensive list but AA wallet devs complain about it a lot and showed me such projects before.  A quick search for modifiers like `noContractAllowed` and other common variations yields many results. Here's one: https://etherscan.io/address/0xc21D353FF4ee73C572425697f4F5aaD2109fe35b#code (many functions protected by `noContractAllowed` which is implemented like this: `require(!address(msg.sender).isContract() && msg.sender == tx.origin, "Sorry we do not accept contract!");`, and `isContract` is `assembly { size := extcodesize(account) }`.  If you want more examples we can ask AA wallets to make a list.

> the main obstacle for AA adoption is the assumption that accounts can produce ECDSA signatures, and the lack of adoption of ERC-1271 (and ERC-6492!)

The input we got from AA wallets is that the two biggest obstacles are code checks (extcodesize, tx.origin) and ERC-1271 support.  The latter has been improving a lot since https://eip1271.io/ started shaming projects into supporting it.  The "red list" used to be much longer than the green. Now it's much shorter. But code checks remain a problem.

> the only things i can think of have been NFT drops that try to prevent accounts from claiming more than one token or whatever

I think the real reason many NFT projects do this is not to prevent double-claiming but to prevent wrapping as a way to bypass royalties.  You can transfer ownership of a contract that owns an NFT but you can't do it with an EOA because the original owner will still have the key.  That's a practice we should discourage, as it goes against any form of AA.  Key rotation is a core feature.

**frangio_** 18:11
thanks <@727296082484265073> i'll take a look at this example and look for similar ones


### 2024-12-13

**jared.flatow** 15:57
forgive me for asking the same question in a 7702 telegram group (and also discussing on the eth magicians forum), but I'm not sure where people are most active or might be open to discuss: it seems to me there's a relatively tiny change to the spec that would support single signature use cases. as I go through/discover past discussions, I do see there was previously quite some interest in ephemeral transactions (which I think is basically the same thing): I'd be very curious if anyone can (a) explain to me what changed their mind to believe these aren't desirable anymore OR (b) explain why the proposed modification would not actually work?

**sky.cactus** 16:12
Best place to ask is probably on the discussion thread in the forums.  Should be linked from the EIP.

**jared.flatow** 16:19
thanks! I posted on this thread https://ethereum-magicians.org/t/eip-7702-set-eoa-account-code/19923/327, though the discussion got a little philosophical and I haven't gotten any feedback as to the efficacy of the proposed change or from people who wanted this feature previously but were convinced its no longer desirable, which is the type of feedback I'd be most interested in. thanks to matt for discussing there at all, though


### 2024-12-14

**frangio_** 17:20
i'd like to add a security consideration for wallet devs to EIP-7702. <@543900561460822016> could you review?

https://github.com/ethereum/EIPs/pull/9136


### 2024-12-15

**lightclient** 15:26
<@411317441688371202> thanks for this, I’m happy to accept it. A hack to get the erc to work is to rename it eip-xxxx

**frangio_** 16:05
ok the trick was to keep the label ERC- but use the eip- file path

**frangio_** 16:06
should be good now


### 2024-12-19

**smartprogrammer** 15:15
<@194432762315407360>  why are we closing https://github.com/ethereum/EIPs/pull/9152 ? I find the arguments against it not strong enough and it makes sense. My understanding is that it is still up for discussion

**smartprogrammer** 15:16
even if we dont want to include it for devnet-5 that doesnt meant the suggestion is to be disregarded

**.fjl** 15:22
it's kind of what I meant on the call as well, that I'd be back about this

**.fjl** 15:22
most people were OK with my proposal, but reth had an objection

**.fjl** 15:23
postponing to devnet-6 also gives us time to think about it

**smartprogrammer** 15:23
im not sure there will be devnet-6

**smartprogrammer** 15:24
but would love to hear from <@&1070471163219824730> more

**.fjl** 15:33
I retracted my proposal on ACD because I don't want to hold up the devnet-5 process

**.fjl** 15:34
but also didn't fully understand the concern with 'authorization routing'

**lightclient** 15:34
is this mentioned somewhere?

**.fjl** 15:36
it was mentioned by Roman on the call

**.fjl** 15:36
like, they want the chainID in the object because it helps with some internal routing thing

**closer__** 16:45
thanks for tagging. basically, the argument is that we are introducing a new primitive in the protocol and it provides 0 benefit to make it context dependent. authorizations can be generated and exchanged on their own, before they are ever bundled into one transaction. the closest analogy to this would be removing chain id from transaction object everywhere because the "blockchain" knows which chain id it has

**smartprogrammer** 16:54
But when those tuples are exchanged, the chainId can be exchanged along side them, maybe, the block size cost saving is worth it?

**rjected** 17:00
There are no savings on mainnet?

**smartprogrammer** 17:48
byte vs u256 ? there is for sure savings

**lightclient** 17:50
these end up looking the same for `0x01` on mainnet

**smartprogrammer** 17:52
ah, true. if we are talking strictly on mainnet. was thinking about all chains.

**closer__** 22:24
imo this is strictly a client storage implementation detail. if you want, you can encode the transactions that way


### 2024-12-21

**frangio_** 15:34
is the DoS attack described in this post new in any way?

https://ethereum-magicians.org/t/eip-7702-set-eoa-account-code/19923/337

**lightclient** 15:47
no it’s well known - same issue in 4337

**frangio_** 16:29
iiuc 4337 mitigates this in the userop mempool by separating validation and execution and imposing a bunch of state access restrictions during validation, while also limiting to 1 userop per account in the mempool. i guess i don't understand why the latter is enough for 7702


### 2024-12-26

**yoavw** 15:32
4337 works as you described. The reason we need the validation restrictions (erc-7562) is that 4337 fully abstracts validation so we need to ensure that a single state change can't invalidate many transactions at once.  We try to keep the invariant that N invalidations cost the attacker O(n) state changes.  By restricting storage access to slots associated with the account, and limiting the number of pending UserOps per account, we satisfy this requirement.  But in 7702 it can be satisfied without the 7562 rules because 7702 doesn't abstract validation.  The only way to invalidate one account's transaction from another is to withdraw the eth.  The eth balance is associated with the account so the attack requires a state change per account, keeping the O(n) requirement.  Therefore it's enough to ensure that there's only one such transaction in the mempool for each EOA that has 7702 code.

**frangio_** 19:18
very helpful, thanks


### 2025-02-10

**chfast** 22:41
What is the idea behind the gas refund in 7702?


### 2025-02-11

**lightclient** 02:44
we charge the maximum up front for the auth (e.g. it has to create a new account in the trie) and refund the difference once we actually look up the account to see if it exists

**lightclient** 02:44
this avoids the situation where a tx validity could depend on many state look ups

**chfast** 09:37
I think this deserves at least a rationale entry. Was a part of the original design? I'm thinking if this is worth the trouble.

**chfast** 10:51
Having the authorization list:
1. (A, nonce=1)
2. (A, nonce=0)
3. (A, nonce=1)

We have:

1. no refund because fails but creates the account.
2. refund although A exists.
3. no refund because A exists.

**lightclient** 13:39
https://github.com/ethereum/EIPs/pull/9355

**chfast** 13:45
Nice, thank you.


### 2025-03-07

**fivedogit** 21:03
<@273808422753796097> Is there a way I can DM you?


### 2025-03-14

**chfast** 10:04
<@543900561460822016> can you answer to this PR? https://github.com/ethereum/execution-spec-tests/pull/1224

**lightclient** 14:47
responded 👍


### 2025-04-28

**fivedogit** 15:28
Question about 7702 and quantum: sooner or later all EOAs will need to either voluntarily or forcibly upgrade for quantum resistance. Won't EOAs set with code via 7702 get left behind and eventually cracked due to an inability to upgrade/rotate?

**fivedogit** 15:29
I think maybe that's what VB was saying here: https://discord.com/channels/595666850260713488/718596092828057631/1210414924375924796

**fivedogit** 15:29
Sorry I'm not as deep in this stuff as everyone else here, so I apologize if this has been addressed.

**lightclient** 15:50
7702 allows users to more easily migrate all assets to a smart contract wallet if neccessary, but in a PQ world we almost certainly need a solution for turning off the EC crypto for accounts in which case that would avoid users from being cracked

**fivedogit** 16:11
I'm trying to use 7702 to give many users access to do certain actions from a shared EOA (public private key) and lock down all other actions. In this odd case, we don't care if it's never upgradeable and cracked bc the key is already open.

**fivedogit** 16:11
If there were ever a mass force-upgrade, the solution would be broken

**fivedogit** 16:13
So how would this work with 7702?

**lightclient** 16:14
likely there would be a window of time where you can elect to upgrade to a PQ key pair and after that window EC crypto would be turned off

**lightclient** 16:15
so you wouldn’t need to do anything

**fivedogit** 16:16
So that's confirmed that it would brick the EOA? That's no good

**fivedogit** 16:27
How exactly would this work?

**fivedogit** 21:28
What I need to know is: can the upgrade to a PQ key pair be disabled? 
That is, 7702 allows you to set up an EOA so that it can do X Y and Z but not A B and C. 
Is upgrading from EC to PQ crypto a "thing" 7702 can (or by default already does?) disallow?
Or will upgrading *always* be available to someone with the private key?

Simplified:
(a) upgrading to PQ crypto will *never* be possible from a 7702 EOA
(b) upgrading to PQ crypto will *always* be possible from a 7702 EOA
(c) developer's choice. Upgrading to PQ crypto depends on the code set in the EOA by 7702
Which is the correct answer? (edit: assume all of these are before the old EC crypto is globally shut off)

**lightclient** 21:50
> can the upgrade to PQ key pair be disabled
yes, just deploy a smart contract using normal methods 🙂 for EOAs, it does not seem likely that will be disabled

i assume the answer will be b) before old EC crypto is turned off, but this has not been fully determined yet

**fivedogit** 22:56
Do we have a sense for the flow of upgrading an EOA to PQ crypto? How will it actually work, in practice?

**lightclient** 22:58
my mental model is
1) there is a fork that allows EOA to add a PQ public key via a tx or possibly and opcode for 7702 accounts - this may or may not disable the EC key
2) a later fork will disable txs originating from accounts using an EC key


### 2025-04-30

**fivedogit** 17:35
What would be the point of #2?
* Failing to migrate = pk cracked = loss of everything
* Failing to migrate + fork disabling old EC = everything stuck
* BUT failing to migrate + EOA never sent a tx... EOA still has a chance to move stuff away as the pubkey hasn't been revealed

**fivedogit** 17:36
So if there are stealth EOAs out there that have never sent a tx but contain assets, they should be left alone.

**fivedogit** 17:37
Regardless, for the first two bullets, the result is the same: loss of funds, no? Bullet 1, someone bad gets your ETH, but is that neither here nor there compared to Bullet 2 where funds get stuck? Do we care if crackers get the stuff?


### 2025-05-08

**yoavw** 14:17
Not via 7702 since this requires publishing an ECDSA sig.  Hopefully by the time we need PQ we'll have full AA (EIP-7701) and users will be able to migrate their account to use a quantum-safe sig through a precompile that replaces ecrecover.


### 2025-05-19

**fivedogit** 22:38
Subject change: how feasible would it be to add a property to addresses called something like  lastTouched, lastUsed or lastSent that would return a block number the last time a tx was successfully sent by the address?

**fivedogit** 22:40
In voting systems, it would be nice to be able to exclude or otherwise handle differently accounts that appear dead (haven't had any activity in X blocks)

**fivedogit** 22:41
Currently it's difficult to know what a quorum is in a group bc of the possibility of dead accounts. Maybe there are other good use cases for such information being available inside smart contracts?

**fivedogit** 22:41
Is this a total non-starter? If so, why?


### 2025-08-11

**fivedogit** 16:18
I don't know if anybody cares, but tx.origin is being repeatedly exploited in the wild now on Etheria v1.1 and v1.2.

**fivedogit** 16:19
Here's the sob story: 
In August 2015, when the chain had just launched and documentation was sparse, I started experimenting with what Ethereum could do, creating coin flip contracts and stuff like that.

**fivedogit** 16:21
Eventually, this experimentation led me to create Etheria, a map of hexagonal tiles that people could buy and customize with LEGO-like bricks which turned into the first NFT project. 
Many of the early contracts I deployed while experimenting (or iterating) for this project were broken in one way or another such as no transfer function or no ownership check (i.e. ability to steal tiles, etc). Gas was literally pennies, so I just did it all on chain. That is, these weren't bugs so much as tests.

**fivedogit** 16:22
But on October 19th, I deployed the last test contract for Etheria (now called v0.9) and it was actually viable. It had some sort of minor issue, I guess, so I deployed one more (now called v1.0) which is also viable. Both of these versions are now wrapped and available on OpenSea. I announced Etheria (v1.0) on Reddit back in 2015 and users actually bought up some tiles then...

**fivedogit** 16:23
Unfortunately, v1.0 had a bug where if you tried to buy a tile that was already owned, the contract would eat your money. There was no "revert" function back then, I believe.

**fivedogit** 16:23
So I asked Christian Reitweissner how to handle this and we had a miscommunication

**fivedogit** 16:23
[attachment: chriseth.png]

**fivedogit** 16:24
He mentioned (although didn't explicitly suggest using) tx.origin.

**fivedogit** 16:25
This was before people started to realize how bad tx.origin was and how it should have never been exposed in Solidity in the first place. (This realization and widespread warnings against tx.origin didn't start to percolate until mid 2016. https://github.com/ethereum/solidity/issues/683)

**fivedogit** 16:25
Anyway, in an effort to fix the money-swallowing bug, I deployed v1.1 and v1.2 Etherias using tx.origin instead of msg.sender.

**fivedogit** 16:25
Womp womp.

**fivedogit** 16:27
In 2021, when NFTs took off, people bought up all the tiles on all 4 versions of Etheria and these tiles have a typical floor price of ~4 ETH for the wrapped versions and ~1.5 ETH for the versions using tx.origin

**fivedogit** 16:27
For the tx.origin versions, we just advised people not to interact with smart contracts they didn't trust in order to prevent tx.origin hijacking from stealing their Etheria v1.1+ tiles.

**fivedogit** 16:28
Unfortunately, over the past week, an exploiter has been successful in tricking people into interacting with bad contracts that steal tiles, primarily through OpenSea Seaport 1.6 which features hooks that can call arbitrary code.

**fivedogit** 16:29
So now, people think they're interacting with a 'trusted' opensea contract, but the listings and collections have hooks that steal Etheria tiles.

**fivedogit** 16:30
Anyway, that's the story of how legacy tx.origin is being exploited for tens of thousands of USD in the present day. If anyone has insight into what is going to happen to tx.origin (if anything) in the future of full AA, I'd be interested in your thoughts.

**fivedogit** 16:33
(PS, with <@415548822983278593>  help, we did design a workable "wrapper" for these v1.1+ tiles using synthetic, single-use "pocket" EOAs with pre-made, publicly published unwrap transactions but unfortunately it's not quantum-proof.)

**fivedogit** 16:33
Anyway, very interested in any insight people have re: what's going to happen with tx.origin if we get to the promised land of full AA.

**fivedogit** 16:34
(I support an aliasing of tx.origin to msg.sender but not sure where everyone lands on that. And I'm not EVM-educated enough to fully understand all the consequences of that.)


### 2025-08-14

**.fjl** 22:34
Thanks for the context!


### 2026-06-30

