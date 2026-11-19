# #account-abstraction

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-04-15

**madeof_tin7509** 17:04
Hello 👋

**will7466** 17:09
Thanks James!

**will7466** 17:10
Current account abstraction implementation/rationale is here - https://hackmd.io/y7uhNbeuSziYn1bbSXt4ww?both This intersects with eth1.x and eth2 work but best to have a channel in here to begin discussing it


### 2020-04-21

**.vbuterin** 16:05
Where's that github thread where I responded to peter? I can't find it

**timbeiko** 16:33
<@!273808422753796097> AllCoreDevs agenda: https://github.com/ethereum/pm/issues/164#issuecomment-615310076

Probably not the best place to keep the archive 😅


### 2020-04-29

**lightclient** 19:34
<@&602872761743835146> was there a decision on whether to allow custom nonce schemes or to continue using a standard protocol-defined nonce?

**ansgar.eth** 19:35
Well, protocol-defined nonces limit the functionality (you have to re-send your tx every time someone else interacts with the AA contract before you, using "your" nonce)

**lightclient** 19:38
Agreed, but I'm afraid that it will be difficult to differentiate between free "nonce calculations" and free "dapp-specific" calculations. The latter of which is definitely unacceptable as you could design a smart contract which runs at no cost by executing in the prologue of the tx.

**samwilsn** 19:38
Why would they be free?

**ansgar.eth** 19:39
yes, I also don't see why that would be free

**samwilsn** 19:39
The abstracted account still has to pay for gas before `PAYGAS`

**lightclient** 19:39
Oh disregard then, I was thinking that the SSTOREs before `PAYGAS` wouldn't be reverted

**ansgar.eth** 19:39
it counts both towards the gas limit before tx validation is aborted and for the gas consumption you have to pay for if your tx makes it into a block

**samwilsn** 19:40
They wouldn't be reverted, but they also get paid for.

**lightclient** 19:40
But they would be reverted in the case of an invalid tx

**ansgar.eth** 19:40
in that case it never even makes it into a block

**lightclient** 19:41
true, okay I'm on the same page now

**samwilsn** 19:41
So either you pay for the `SSTORE` or it has no observable effects.

**ansgar.eth** 19:42
The question of protocol-defined nonce vs contract-defined nonce is still relevant in the context of tx hash uniqueness, as a protocol-defined nonce would be the primary way to enforce unique hashes

**ansgar.eth** 19:43
But I think we agreed to only deal with that question after we have a first working AA prototype.

**lightclient** 19:44
👍

**lightclient** 19:47
<@!689161464829050960> what are the inputs to `PAYGAS`?

**samwilsn** 19:47
The gas price, I believe

**lightclient** 19:48
if a tx is determined invalid, should it issue a `STOP` or `REVERT`?

**samwilsn** 19:49
I think `REVERT` would be more appropriate

**samwilsn** 19:49
But I don't think it matters since the tx doesn't end up in a block either way.

**ansgar.eth** 19:53
ah, you mean which ones AA contracts should use if they want to reject a tx? We might want to have a canonical way to do that, but in the end anything that does not call `PAYGAS` has that effect it seems.

**samwilsn** 19:53
```
00: JUMPDEST
01: JUMP 00
```

**samwilsn** 19:54
Definitely the canonical way to revert.

**ansgar.eth** 19:54
haha

**ansgar.eth** 19:54
see, that raises a question: is there any way to incentivize AA contracts to reject invalid txs as quickly as possible?

**samwilsn** 19:55
That's a scary question. Unask it immediately.

**ansgar.eth** 19:55
because for the node potentially being DOSed with invalid txs that can make quite a difference

**ansgar.eth** 19:56
even though of course in the worst case contracts might always use up all the validation gas, that's what the limit is for...

**samwilsn** 19:56
You could add a tiny fee per instruction before `PAYGAS` that doesn't get reverted? :/

**samwilsn** 19:56
No, actually, you can't.

**ansgar.eth** 19:56
haha, I assume that is a joke?

**ansgar.eth** 19:56
ah

**ansgar.eth** 19:56
😉

**samwilsn** 19:56
Nope, just me being dumb.

**ansgar.eth** 19:57
btw, feels like we could use a hackmd where we collect open questions (and thoughts around them)

**lightclient** 20:00
how about `0x3373ffffffffffffffffffffffffffffffffffffffff14601e57600080fd5b60003515602a57600080fd5baa1` for a minimal AA bytecode?

**ansgar.eth** 20:01
hm?

**lightclient** 20:02
wait hold on

**samwilsn** 20:02
I think that's a bit more than minimal

**ansgar.eth** 20:02
I think we should clearly distinguish between the "canonical AA bytecode" at the beginning of every AA contract and the bytecode for a minimal example AA contract

**lightclient** 20:03
okay `0x3373ffffffffffffffffffffffffffffffffffffffff14601e57600080fd5b60003515602a57600080fd5b60008055aa`

**lightclient** 20:03
wouldn't we include the prelude mentioned in vitalik's post?

**ansgar.eth** 20:03
wait, so I think we should take a step back and give some context for non-quilt members

**ansgar.eth** 20:04
we have designed a prototype of this prefix

**ansgar.eth** 20:05
which is
`0x3373ffffffffffffffffffffffffffffffffffffffff14601e57600080fd5b`

**ansgar.eth** 20:06
here an illustration of what that means in opcodes
[attachment: Screenshot_2020-04-29_at_22.05.51.png]

**ansgar.eth** 20:06
basically check if the contract is called from the AA entrypoint, revert if that is not the case

**lightclient** 20:07
> I that's a bit more than minimal
imo this includes the 3 things we care about i) verifying it is an AA tx via the prelude ii) validity relying on the user `calldata[0..32] == 0` and iii) performing a state change (updating a nonce) that should be discarded from the state if the transaction does not pay gas

**will7466** 20:23
"that should be discarded from the state if the transaction does not pay gas" - does this need to be defined if the tx wouldn't be included anyways?

**will7466** 20:28
> <@&602872761743835146> was there a decision on whether to allow custom nonce schemes or to continue using a standard protocol-defined nonce?
<@!543900561460822016> - fyi custom nonce gives us the cron support defined in the planning doc - https://hackmd.io/y7uhNbeuSziYn1bbSXt4ww?both.  I think we prefer this direction, but lets just get the data and see.


### 2020-04-30

**ansgar.eth** 00:27
As I mentioned it earlier, it might be worth briefly talking about separately: The current plan at least for our AA MVP is to have AA contracts be normal contracts with a fixed code prefix that asserts the contract was called from a special `ENTRY_POINT` address.

**ansgar.eth** 00:28
We are for now working with the prefix mentioned above:
> which is
> `0x3373ffffffffffffffffffffffffffffffffffffffff14601e57600080fd5b`

**ansgar.eth** 00:30
I have also written a little tool to inject that prefix into any contract creation bytecode, which effectively turns the deployed contract into an AA test contract:

**ansgar.eth** 00:30
https://github.com/adietrichs/aa-tools

**ansgar.eth** 00:32
The tool basically injects the prefix at the beginning of the contract code and fixes all resulting `JUMPDEST` offset problems. It is obviously purely for testing purposes - before AA ever reaches mainnet we would have proper support for it directly in Solidity.

**ansgar.eth** 00:33
But if you replace the `ENTRY_POINT` address with one you control, you can already play around with the tool and see it working on-chain 🙂

**ansgar.eth** 00:35
Besides that I have just written up a short list of some of the open questions around AA that we as Quilt have been discussing internally:

**ansgar.eth** 00:35
https://hackmd.io/@KuiKHwIPT4e8_VWfnKLHvw/Byd91DvKI

**ansgar.eth** 00:35
Always happy about feedback!

**ansgar.eth** 00:38
I think we will probably start sharing more of our progress here in this channel as our MVP implementation in geth is coming along.

**samwilsn** 01:22
I propose something like:

```
CALLER
GETPC
ADD
PUSH1 0x1e  ; Needs to be updated
JUMPI
```

Instead of the current AA check.

**samwilsn** 01:22
_laughs in codegolf._

**ansgar.eth** 01:23
interesting, probably something we would do for production, "find the shortest / cheapest bytecode sequence with the same effect"

**samwilsn** 01:24
Hm, nope.

**ansgar.eth** 01:24
obv. the second part (revert if no jump and then the jumpdest) is missing, and you would have to adjust the jump target - but apart from that it should work

**samwilsn** 01:24
Address is 160 bits, wraps at 256

**ansgar.eth** 01:24
ah, good point

**ansgar.eth** 01:24
well, nice try then 😉

**ansgar.eth** 01:28
We might have to change the prefix anyway though, to allow for incoming ETH transfers

**ansgar.eth** 01:29
> https://hackmd.io/@KuiKHwIPT4e8_VWfnKLHvw/Byd91DvKI
I think I mention that in here. Also still not sure if the prefix is even the way to go, but of course for the MVP we will stick to it.

**.vbuterin** 20:26
> which is
> `0x3373ffffffffffffffffffffffffffffffffffffffff14601e57600080fd5b`
<@415548822983278593> Why not `PUSH1 2 PUSH1 160 EXP PUSH1 1 SUB`? Fewer bytes

**.vbuterin** 20:27
Or I think `PUSH1 2 PUSH1 160 EXP NEG NOT` works too and is a byte shorter

**.vbuterin** 20:28
Oh oh `PUSH1 32 DUP EXP NEG NOT`

**.vbuterin** 20:28
🤣

**axic3354** 20:31
cheapest for 160bits of ones: `0 NOT 12 SHR` (maybe took the wrong SHR operand order)

**.vbuterin** 20:31
Aah right SHR got included

**.vbuterin** 20:32
OK you win

**.vbuterin** 20:32
And NEG doesn't exist it turns out so mine is 1 longer than youurs 😩

**.vbuterin** 20:33
Though `2**160 = 32**32` is a fun coincidence

**axic3354** 20:35
> OK you win

:celebrating:

**.vbuterin** 20:36
If the arg order of SHR was the reverse `PUSH1 12 DUP NOT SHR` would win but it's not 😢

**.vbuterin** 20:38
Oh oh `PC NOT PUSH1 12 SHR` OK finally 5 bytes

**axic3354** 20:39
oh its starting at PC=0

**axic3354** 20:40
(Had no idea what the code is about just jumped in arguing)

**.vbuterin** 20:40
Any PC under `2**96` would give a correct answer 🤣

**axic3354** 20:41
Could also use `MSIZE` (just for the fact I'm toying with the idea proposing to remove `PC` opcode)

**axic3354** 20:49
> Any PC under 2**96 would give a correct answer 🤣

Fair point 🙂


### 2020-05-01

**ansgar.eth** 00:17
Haha, all of these are great, and it will definitely make sense to go with something like that for the eventual canonical prefix! For now it is probably easier though to stick with the more verbose one, as that is easier to modify and play around with (e.g. for replacing the entry point address)

**lightclient** 16:53
I put together a small tool (still a WIP) which will let us define some attack scenarios that an honest node may face when maintaining a mempool of AA transactions: https://github.com/lightclient/bazooka

We can feed the victim these attack sequences over the wire and use built in metrics (in geth, pegasys, et al) to gather empirical performance results

**lightclient** 16:57
I'm curious if there are already tools similar to this. Nothing immediately jumped out at me when i looked originally

**samwilsn** 23:17
<@!543900561460822016> You might want to ask in the geth discord, since the client devs probably have more intimate knowledge of testing tools.


### 2020-05-04

**will7466** 13:49
A discussion that we all had recently and worth posting in here:
Should the gas limit for a transaction be defined by the "gas" field in the transaction or should it be a parameter passed in via the PAYGAS opcode - thereby being contract controlled.

**will7466** 13:51
There are good arguments in both directions. In favor of PAYGAS taking a limit:
1. Since the contract has funds, there's a strong argument for it having control over the total gas limit, especially when there are Calls to other contracts.  It may be less than ideal to let the user set this value.

**will7466** 13:52
Against PAYGAS taking a limit:
1. The validation phase **could** calculate the gas price it is willing to accept based on gas left as a workaround.
2. EVM does pass a gas limit with the various Call opcodes - solidity can just add this feature or contract developers can add this manually to their contracts to protect against external calls.
3. Possibly simplifies implementation by just going with the existing transaction field.

**ansgar.eth** 15:03
> which is
> `0x3373ffffffffffffffffffffffffffffffffffffffff14601e57600080fd5b`
I have updated the prefix to allow for incoming ETH transfers from non-`ENTRY_POINT` addresses:

**ansgar.eth** 15:04
the new bytecode prefix is `0x337304d867459000b8371b7d88c2de900f6a4c074a001460245736601f57005b600080fd5b`

**ansgar.eth** 15:05
visual disassembly
[attachment: Screenshot_2020-05-04_at_17.04.34.png]

**ansgar.eth** 15:05
Again with the understanding that for a final mainnet version the code would be optimized, e.g.
> Oh oh `PC NOT PUSH1 12 SHR` OK finally 5 bytes
<@!273808422753796097>

**ansgar.eth** 15:06
> the new bytecode prefix is `0x337304d867459000b8371b7d88c2de900f6a4c074a001460245736601f57005b600080fd5b`
For now that also includes a check for empty calldata, not sure if we would want to keep that for a final version.

**ansgar.eth** 15:12
> https://hackmd.io/@KuiKHwIPT4e8_VWfnKLHvw/Byd91DvKI
I have been thinking about these questions some more, it seems to me that splitting verification into a first pure part and a second state-dependent part would make a lot of sense. Clients could just cache the result of the pure part for pending mempool txs. It seems to me that for most applications the state-dependent part should be able to operate with a quite low gas limit, with demanding processing like verification of a ZKP pushed to the pure part.

**ansgar.eth** 15:14
E.g. for Tornado Cash: verification of the ZKP as the pure part, checking that the nullifier has not yet been spent as the state-dependent part, which in essence is only a single mapping lookup.

**ansgar.eth** 15:19
> Again with the understanding that for a final mainnet version the code would be optimized, e.g.
> <@!273808422753796097>
(sorry for the ping; new to discord, forgot to remove the mention from the quote)


### 2020-05-05

**.vbuterin** 18:38
Ooh PAYGAS setting the gaslimit *and* the gasprice is interesting


### 2020-05-20

**will7466** 17:00
We had our biweekly sprint reflection/planning today and here are some updates to share:
- Work is progressing on a minimal implementation, for load testing and discussion.
- We've began plugging into graphana, prometheus and expanded/set up monitoring to begin measuring DOS impact and overall performance https://github.com/quilt/go-ethereum/pull/2
- DOS tool and transaction generator is in a beta format https://github.com/lightclient/bazooka
- We introduced a PAYGAS opcode
- Restricting transactions before the PAYGAS opcode is mostly done
- We're working on research/writeups around expanding towards more than one tx per AA account. We'll test these assertions after the initial MVP is done and we have our initial data on it
- We have a method to inject the AA marker into EVM bytecode which rejects non-aa transactions - https://github.com/adietrichs/aa-tools - this is a temporary way to achieve this for testing and has much room for optimization
- TX pool, transaction models have been adjusted/changed in a beta form to support basic MVP with many optimizations/improvements needed down the road


### 2020-05-21

**.vbuterin** 12:35
👍

**.vbuterin** 12:35
Do you have example bytecode for an abstracted account yet?

**lightclient** 15:44
Besides the AA prelude we talked about earlier, we don't yet. We're planning to build a contract that will do `N` loops before `PAYGAS` first, to see what the load looks like, then we'll try to build some more useful examples.


### 2020-05-24

**rimeissner** 20:17
concerning `Before calling PAYGAS, AA transactions cannot access external state or contracts (other than precompiles).` (in https://hackmd.io/y7uhNbeuSziYn1bbSXt4ww?view) does this include bytecode from other contracts? E.g. could I perform a delegate call before I call PAYGAS?

**ansgar.eth** 20:38
For our MVP implementation `DELEGATECALL` is indeed among the restricted opcodes (i.e. couldn't be called before `PAYGAS`), as the validity of an AA transaction could otherwise depend on external state (delegate call target has not yet been created / has been created / has been selfdestructed). We do plan to look into that use case specifically though to see if we can come up with a way around that.

**rimeissner** 20:41
yeah I understand that. Didn't think about it in detail, but the delegatecall checks might be easier to enforce than normal storage access, but totally makes sense to not include that in a first version.

**rimeissner** 20:44
but yeah ... the more I think about it the more edge cases come to my mind ....

**rimeissner** 20:45
😄

**ansgar.eth** 20:45
Yes exactly, that was our thinking as well. Basically, `SELFDESTRUCT` seems like the main problem, where one `SELFDESTRUCT` of a library contract could potentially invalidate an arbitrary amount of pending transactions...

**rimeissner** 20:46
yeah, and then you also need to check that there is not another delegate call that allows you do "load" the `SELFDESTRUCT` into the library

**rimeissner** 20:48
basically I was hoping that it would be possible to reuse existing proxies to convert an existing smart contract account to use account abstract by pointing it to a new master copy

**rimeissner** 20:48
but that seems a little bit too early to do 😛

**ansgar.eth** 20:49
ah, interesting

**ansgar.eth** 20:52
I am not all that familiar with proxy patterns, but I assume you would still want to use the existing "entry point contracts" and only point them to a new master copy that uses AA? I think that would be tricky to support in either case, as we right now only allow AA transactions that start at special AA contracts (with the bytecode prefix), so you couldn't start such a transaction at an existing proxy contract.

**rimeissner** 20:55
Actually that would be fine with me. I just would push that check (bytecode prefix) into the mastercopy. Most of the proxy pattern load the mastercopy address from storage and perform a delegatecall to that address. Assuming that this new address is then a template for AA (with the bytecode prefix) it would perform the check and decide to either revert or call PAYGAS (same limits apply, e.g. 40k gas)

**rimeissner** 20:56
but again, not super important right now, as there are many things to get ready before

**rimeissner** 20:58
thinking further ahead, I can speak out of experience, that users don't like to migrate their funds, so adding support for this might make migration for users easier in the future

**ansgar.eth** 21:02
That makes sense. I think once we are past the "figuring out if / how AA can work at all" phase, these will be important questions.

**rimeissner** 21:02
Also on a different topic regarding the "read-only from other contract", I think this make sense if it is expected that AA is used to write "wallet accounts" that hold tokens. As ERC721 and ERC1155 make use of contract callbacks.

**rimeissner** 21:02
>  "figuring out if / how AA can work at all" phase, these will be important questions.
For sure ... should these questions be noted down somewhere?

**rimeissner** 21:03
or do we just leave them here for now

**ansgar.eth** 21:04
Btw, I think I have seen you around here in Berlin in the past? If you are still around, I'd be happy to talk about some of these topics in person some time!

**rimeissner** 21:05
I am part of the Safe team and am working from Fullnode 😉

**ansgar.eth** 21:05
> For sure ... should these questions be noted down somewhere?
But for now I was just going to write those down in one of our hackmd documents so it won't get lost

**rimeissner** 21:05
sounds good 🙂

**ansgar.eth** 21:08
> I am part of the Safe team and am working from Fullnode 😉
Ah, that explains that! Is Gnosis already back at the office? Would be happy to come by some time (even had a floating desk there pre-Corona 🙂 )

**rimeissner** 21:09
some of the Gnosis people are back (at least a couple days per week). There is quite a lot of space so normally it is easy to get around even when keeping 2m distance 😉

**rimeissner** 21:10
maybe little bit off topic for this channel 😬

**rimeissner** 21:10
sorry

**ansgar.eth** 21:10
True. I think getting some thoughts from people who might actually end up using AA would be really helpful though. If you want to ping me on telegram, I'm adietrichs there as well.

**.vbuterin** 21:11
In the long run, banning SELFDESTRUCT may be the right thing to do

**.vbuterin** 21:11
That one opcode just breaks waaaaay too many invariants

**.vbuterin** 21:12
First, that the code of a contract is immutable

**.vbuterin** 21:12
Second, that there is a cap on the amount of storage that can be changed with N gas

**.vbuterin** 21:12
As a SELFDESTRUCT can destroy an unbounded number of storage slots

**.vbuterin** 21:13
So it makes even eg. single layer state schemes harder to implement

**ansgar.eth** 21:39
Makes sense. In the context of AA I assume this would be one of these things then though where one would first bring a more restrictive version of AA to mainnet and then later on potentially remove `DELEGATECALL` from the restricted opcode list if we ever got rid of `SELFDESTRUCT`

**ansgar.eth** 21:41
(of course here under the assumption that `DELEGATECALL` would be fine before `PAYGAS` if and only if there was no `SELFDESTRUCT`)

**.vbuterin** 23:33
yeah, that makes sense


### 2020-06-04

**lightclient** 15:32
btw i put together an account abstraction link tree: https://hackmd.io/@matt/r1neQ_B38

**lightclient** 15:32
let me know if there are other resources i should add!


### 2020-06-15

**will7466** 23:00
An update on our progress (we shared this in the core dev calls a few days ago):
- MVP implementation just finished in geth, passing tests & we have an internal AA testnet to the spec Vitalik proposed here: https://ethereum-magicians.org/t/implementing-account-abstraction-as-part-of-eth1-x/4020. 
The current diff is here: https://github.com/quilt/go-ethereum/pull/13. We need to expand tests further and do some cleanup (WIP) but it is working at this point.
- We are collecting data, performance metrics right now and will share results in due time. We are using https://github.com/lightclient/bazooka to stress test and send transactions across the wire.
- We are currently creating AA transactions which use calldata to determine the # of loops (each 26 gas), whether the validation calls the `PAYGAS` opcode, and what gas price is called via  `PAYGAS`
- We are now starting brainstorming sessions to begin discussion on expanding beyond the initial MVP to support multiple txs per account, proxy patterns, and other improvements

**.vbuterin** 23:00
Yay!

**will7466** 23:01
The contract for these AA transactions is here: https://github.com/quilt/go-ethereum/pull/13/files#diff-2ebab6769b19eeb122463079d8c9db24R35 - we'll start working on more practical contracts/usecases soon.


### 2020-07-07

**owocki** 14:28
hey <@!386690701343326219> how goes?

moving our slack convo over here... is this the right channel?

**lightclient** 15:40
this is the one

**will7466** 19:27
💯


### 2020-07-08

**ansgar.eth** 19:29
Hey all, another update: We have built an AA testnet playground that includes the MVP AA implementation in geth and a forked version of solidity with basic support for writing AA contracts. We walk through the geth and solidity setup and two example contracts: a simple hello world white board dapp and a more interesting smart contract wallet using the `ecrecover` precompile. We show how to deploy these example contracts and create your first AA transactions for them.

**ansgar.eth** 19:29
https://github.com/quilt/account-abstraction-playground

**will7466** 19:45
The AA smart contract wallet is here - https://github.com/quilt/account-abstraction-playground/blob/master/contracts/Wallet.sol


### 2020-07-14

**owocki** 15:35
Hey all,

I saw the AMA that the ETH2 team did on reddit last week, and thought it was a super informative update on ETH2.  Very useful for dispelling myths + articulating the designs of ETH2.

I'm wondering if this group would consider coming on the Gitcoin livestream sometime and doing a roundtable with a couple gitcoin community leaders who will be peppering in questions about your work.

In the past we've taken content like this and spliced it up into digestible youtube clips, which then were a pretty big hit on twitter/reddit - driving thousands of views.  Here is an example https://gitcoin.co/blog/eth-2-0-qa-with-key-developers/

I think its very important that the community is able to understand the design, implementation, and importance of the future of ETH.  So we'd be happy to be of service by giving you a platform to talk about these things!

Time investment would be an hour per person, we'd need 3-4 of you to make the show work.  We typically do livestreams every Friday at 2pm EST.  
Does any of the following work for you?
- July 17
- July 24
- July 31
- August 7


### 2020-07-20

**owocki** 15:43
herp derp, ok.  well let me know if you all decide you want to do this.  we'd be happy to have ya


### 2020-07-23

**will7466** 17:58
Hey <@!672065483930992651> - thanks for this! In our situation we're focused on account abstraction right now and its feasibility for eth1 (possible for eth2 instead depending on results which we're collecting). This serves as a precursor for some improved execution patterns for the future and leads us into research related to stateless mining, SSA and other pieces. We're happy to talk about what is on our mind. There are 3 big categories I'd say right now:
1. Eth2 and its direction towards phase 1.5 then phase 2
2. Eth1.x statelessness which has a very active community
3. Updates to the execution engine of eth1 and eth2 (which we continue to explore)

We are knowledgable on 1, 2 and 3, but if you want to cover all of these there are strong ppl from each category. The 3rd we could have a lot to talk about. So my Q for you would be around what do you want the focus to mostly be around?


### 2020-07-29

**owocki** 23:34
I think our community would be super interested in knowing about (1) + diving in there.

im already in touch with piper + the eth1 community. they did a livestream with us a couple months ago.

does that work <@!386690701343326219>


### 2020-07-31

**owocki** 19:43
<@!386690701343326219> any fridays in August work for you?


### 2020-08-15

**.vbuterin** 00:22
Relevant to account abstraction:

**.vbuterin** 00:22
https://ethresear.ch/t/adding-cross-transaction-bls-signature-aggregation-to-ethereum/7844

**.vbuterin** 00:22
BTW should we have a call at some point to discuss progress?


### 2020-08-16

**ansgar.eth** 10:03
> https://ethresear.ch/t/adding-cross-transaction-bls-signature-aggregation-to-ethereum/7844
Oh, interesting! That would indeed fit in really well with account abstraction.

**ansgar.eth** 10:09
One improvement to AA that we discussed internally was to split the validation phase for AA txs into three parts:
pure computation, state reads, state writes
with `PAYGAS` after the state reads part, but the special state writes part also irreversible by failing txs (e.g. for nonce updates).
the `EXPECT_BLS_SIGNATURE` would fit in well with the pure computation part, so nodes would only have to execute it once for an incoming tx (and then do the aggregate `expected_signatures` check for the tx at the end of the pure part) and then not have to run it again while the tx is pending and the state of the underlying AA contract changes.

**.vbuterin** 10:10
interesting!

**ansgar.eth** 10:11
> BTW should we have a call at some point to discuss progress?
I think that would be really helpful! We are currently writing up all our ideas around AA and aiming at publishing those in the first week of September. Might make sense to have a call e.g. a week before to walk through those ideas? At this point it has basically just been the four of us discussing them internally over and over, would be great to get external feedback...

**ansgar.eth** 10:18
I think at this point we are reasonably confident that AA would indeed be feasible, with the only (slight) technical concern being around transaction propagation efficiency. And of course the general risk that with all the recent focus on network stability and the 1559 and statelessness changes on the horizon, people might be sceptical about the additional rather substantial change that would be AA (even in its minimal form).

**.vbuterin** 10:23
yeah, that's fair

**.vbuterin** 10:23
I think the important thing is to make sure there are as few interdependencies between AA and these other things as possible

**.vbuterin** 10:24
eg. one challenge would be, if AA comes before 1559, then 1559 changes the way gasprice works, which in turn changes what PAYGAS needs to do

**.vbuterin** 10:24
and what inputs is needs to take in

**.vbuterin** 10:25
1559 requires tx senders to set both a tip and a total gasprice cap

**ansgar.eth** 10:26
yes, that is a good example. Also I would expect 1559 to come before AA anyway, that way AA could use a 1559-compatible `PAYGAS` version from the beginning

**ansgar.eth** 10:29
a potential interdependence with eth1x might be around the topic of gas observability. AA probably needs access to it, at least before `PAYGAS`, as it either has to set its own gas limit or decide if it wants to pay for a tx with a user set one (where the gas limit chosen by the user would obviously also be important to know for the decision)

**.vbuterin** 11:04
hmm, not sure I see this

**.vbuterin** 11:04
I guess it's network layer miners that would set the max amount of gas they are willing to execute before they expect a PAYGAS

**.vbuterin** 11:04
and that cap would be changeable if the in-protocol gas costs change

**.vbuterin** 11:05
although..... we do need massive gas cost increases to SLOAD asap then

**ansgar.eth** 11:28
Oh, I think I worded that poorly. I agree, the validation gas limit should purely be a client config parameter (although it would make sense to have a network-wide default). I was thinking about the "normal" gas limit, basically: If an AA contract wants to decide whether to pay for a tx, it should be able to understand the relation between gas price and maximum total transaction cost it would have to pay, so presumably needs to know (or set) the overall transaction gas limit. This seems to go against the general trend of not letting contracts access gas related information.

**ansgar.eth** 11:33
> although..... we do need massive gas cost increases to SLOAD asap then
I assume you mean because of the state-dependent validation step that has to be re-executed every time the contract state changes? We are expecting to have a separate (also client-side) gas limit for that, per default considerably lower (say 10x) than the one for the pure part.


### 2020-08-17

**sky.cactus** 01:41
> 1559 requires tx senders to set both a tip and a total gasprice cap
If 1559 lands with or after 2711 then different signers will likely be able to set premium and base fee.

**samwilsn** 16:16
_seconds the concerns about gas observability and account abstraction..._


### 2020-08-18

**will7466** 21:03
> 
> hmm, not sure I see this
> <@!273808422753796097> 
Some usecases such as calls to contracts provided by calldata (after Paygas) would be limited here (unless the contract sets a limit) which fits into a number of previous discussions on oil, etc.. However, that could be introduced at a later date.

For a quick update, we are releasing a feasibility study based on metrics we collected for the minimal implementation. As Ansgar mentioned, we're also publishing multiple discussions on expanding AA's capabilities. A catchup call would be helpful - (thinking early next week when we'll have our drafts completed) and we'll send them ahead of time.


### 2020-08-20

**.vbuterin** 01:53
wait, why would anything after PAYGAS be limited?

**will7466** 05:05
I just mean contract writers would likely avoid calls to external contracts addressed by calldata to limit gas spent for the tx if the user is in charge of the gas limit and without gas observability.

**ansgar.eth** 11:36
To give an example: Say we have an AA contract with multiple users with in-contract balances. The contract wants to charge a user internally for an AA transaction. In our MVP, the user sets the gas limit (for the full tx, not the validation) and the contract the gas price. As there currently is no observability of the (transaction) gas limit from inside the EVM (and with the discussions around removing observability of remaining gas as well), the contract would not be able to charge the user with the exact "gas limit * gas price". As Will mentioned, some workarounds might include the AA contract limiting external calls to have guaranteed upper bounds on gas consumption - although that obviously also goes against the idea of "contracts should not understand gas".

**ansgar.eth** 11:38
So this is not connected to validation itself, but to the use case of AA contracts internally charging users for txs, which we would expect to be a common design element for AA.

**ansgar.eth** 11:45
This is similar to the issues meta-transactions would have regarding the potential removal of gas observability. I am not sure if there is an ideal solution, ideally you would want to keep gas observability for use cases that are similar to "the user sets the overall gas limit of a transaction", but remove it for "the contract has a hard coded gas amount to send with a sub-call to allow for two `SSTORE` and one `LOG`"...


### 2020-08-26

**pipermerriam** 00:35
Quick check.  You guys are familiar with EIP2718 aka typed transaction envelope? (https://eips.ethereum.org/EIPS/eip-2718)

I'm curious how (if at all) it could benefit/simplify/improve/worsen account abstraction and if there is any reading I can do on the combined subject.

**.vbuterin** 00:36
Some form of transaction versioning is definitely needed for AA

**.vbuterin** 00:36
It's needed for lots of things

**sky.cactus** 01:21
I still *very weakly* argue that we can achieve many of the benefits of account abstraction with just 2718 (Typed Transactions), 2711 (Sponsored, expiring and batch transactions), and 2803 (Rich Transactions).

**sky.cactus** 01:21
And with, I believe, significantly less R&D work.

**sky.cactus** 01:22
If/when we have all 3 of those implemented, the benefits of account abstraction are pretty significantly reduced, just because we would already have many of the benefits.

**sky.cactus** 01:23
To the point where AA may not really make sense for ETH1x (extra time/complexity).

**.vbuterin** 01:54
How do any of those solutions let us do smart contract wallets without wasting an extra ECDSA signature on some intermediary?

**sky.cactus** 01:55
They don't let you have smart contract wallets *per say*, but they allow you to reap some of the benefits that smart wallets provide.

**sky.cactus** 01:55
For example, 2718 lets you do transaction batching, meaning you can do multiple calls in sequence from an EOA.

**sky.cactus** 01:56
And 2803 lets you execute arbitrary code from the context of an EOA (so you can do some on-chain logic prior to calling a dapp).

**.vbuterin** 01:56
right, I guess for me enabling smart contract wallets as a proper first-class default, with use cases like multisig, social recovery and the like, is really important. This "default pressure" toward wallets having single-key authorization policies is my #1 enemy

**.vbuterin** 01:57
I'm increasingly seeing the wisdom in EOS having protocol-layer smart wallets 😆 😆

**sky.cactus** 01:57
All of my assets are in a Recoverable Wallet, and it is very frustrating when I cannot interact with a dapp because they have some stupid `isHuman` check, so I definitely get the argument.  🙂

**sky.cactus** 01:58
One minor argument is that the above 3 combined make `isHuman` checks basically pointless because they don't give the guarantees that people are striving for with `isHuman` checks, so maybe we would see them go away?

**.vbuterin** 01:58
The isHuman checks are there to enforce non-transferability, right?

**.vbuterin** 01:58
(I just had a friend come close to losing $100,000 last week..... I had to do some digging and figure out how to manually derive a totally different BIP32 path from their seed 😢 )

**.vbuterin** 01:59
so fortunate that the problem was resolvable, still a big scare

**sky.cactus** 01:59
`isHuman` checks are usually there to prevent bots from bypassing really poorly designed gaming mechanisms.

**sky.cactus** 02:00
For example, using previous blockhash as a random number generator for a dice game, you don't want someone betting only if they will win.

**sky.cactus** 02:00
(trivial example, but I think it gets the point across)

**sky.cactus** 02:00
2803 makes it so you can do that from an EOA with no way for the callee to know.

**.vbuterin** 02:00
right.... there's better solutions for that sort of stuff (basically any amount of asynchrony)

**sky.cactus** 02:01
Yeah, we have been telling people for a while that "if you have an isHuman check, then you probably are vulnerable" but they don't listen. 😖

**sky.cactus** 02:02
I want to be clear, I *do* think AA is useful even with the above 3 EIPs implemented.  I just think it may not be useful *enough* to put in the dev effort on ETH1x if we have the above 3 EIPs implemented (all of which are far simpler than AA I think).

**sky.cactus** 02:02
I think for ETH2 AA is definitely useful and I would almost argue should be a requirement.

**sky.cactus** 02:05
> right, I guess for me enabling smart contract wallets as a proper first-class default, with use cases like multisig, social recovery and the like, is really important. This "default pressure" toward wallets having single-key authorization policies is my #1 enemy
<@!273808422753796097> Do you feel the issue here is that the ecosystem isn't supporting smart wallets on their own, so core devs need to "force it"?  Or is there something about AA that makes smart wallets easier or more possible to be supported by the ecosystem?

**sky.cactus** 02:06
MetaMask, for example, only supports EOAs right now, but it certainly *could* support a wide variety of smart wallets I believe.

**sky.cactus** 02:06
(in fact, I *do* have a browser plugin that lets me use a smart wallet with dapps, it just doesn't have a UI that anyone other than I can use)

**.vbuterin** 02:37
I think the problem is that smart contract wallets are difficult to support right now, and so lazy wallet providers won't do it. There's a lot of "moving parts" involved: managing balances of the smart contract wallet and whatever EOA holds ETH for txfees, what if that EOA doesn't have enough funds, figuring out the interface , etc. We could yell at metamask and make them do it, but that would also further entrench metamask, which .... as *certain recently published news makes clear* has risks too

**sky.cactus** 02:39
Ah, EOA having to pay transaction fees is a really compelling argument.

**sky.cactus** 02:39
It *is* annoying that my signer has to have ETH.

**sky.cactus** 02:40
And when it comes to asset security wallets (multisig, recoverable, social recovery, etc.) none of the aforementioned EIPs would address the problem of them being able to pay fees.

**.vbuterin** 02:40
there's weird edge cases too, like what if you budgeted your EOA to have $1, but then the gasprice goes up to 200 gwei and the tx costs $1.50 and [insert Carlos Matos whatamigonnado emoji here]

**sky.cactus** 02:40
At best you can use sponsored transactions to have *someone else* pay your fees, but not the smart wallet.

**sky.cactus** 02:43
Yeah.  I have ETH for gas sitting on a hardware wallet that has no recovery seed.  😬   It is currently the cost/risk of securing my assets.

**sky.cactus** 02:43
Too little and I can't pay for transactions, too much and I lose more if my hardware wallet breaks or is lost.

**lightclient** 04:30
> Quick check.  You guys are familiar with EIP2718 aka typed transaction envelope? (https://eips.ethereum.org/EIPS/eip-2718)
> I'm curious how (if at all) it could benefit/simplify/improve/worsen account abstraction and if there is any reading I can do on the combined subject.
Yes, we're aware and are planning to utilize it. Like <@!301186049323958275> said, I think that EIP-2711 allows for a lot of functionality with very little R&D, but it still doesn't solve the root issues that AA tries to address (e.g. abstracting tx validity requirements from the protocol)


### 2020-08-27

**__lithp__** 00:26
<@!543900561460822016> could you give me access to https://hackmd.io/Ruh8XxYFRiyAb0DtdAl4sg pretty please? I'm "<@!296630428754771968>" on hackmd, and I'm currently looking into how we could support metatransactions, this doc seems relevant!

**__lithp__** 00:34
I found it from your lovely collection of AA links: https://hackmd.io/@matt/r1neQ_B38

**lightclient** 00:53
hmm it seems like I’m getting 403 for that link?

**lightclient** 00:54
let me see if I can find it

**lightclient** 00:56
nvm, i was trying to load on my phone and wasn't logged into hackmd! here's the link: https://hackmd.io/@matt/S1Jg85588

**__lithp__** 01:36
Amazing, thank you!


### 2020-09-04

**will7466** 05:37
DoS study and EIP on AA is published

**will7466** 05:37
https://ethresear.ch/t/dos-vectors-in-account-abstraction-aa-or-validation-generalization-a-case-study-in-geth/7937 - DOS study

**will7466** 05:37
https://github.com/ethereum/EIPs/pull/2938 - EIP


### 2020-09-10

**kumavis** 03:18
hello/

**kumavis** 03:18
happy to see progress in account abstraction recently

**.vbuterin** 03:19
Hi kumavis! Good to see you here 😋

**.vbuterin** 03:19
Would love to have your more detailed feedback on the proposal btw

**kumavis** 03:22
yeah, i should take the time to review in detail and respond

**kumavis** 03:28
trying to steal time to put together an EIP that abstracts over sendTransaction so dapps just suggest "actions" and wallets put them into txs however makes sense. e.g. problem: increasing gasPrice causing a new tx hash, dapps get confused. also covers some batching use cases that have gotten gnosis peeps to build custom interfaces to popular dapps.

**kumavis** 03:29
want to make sure this proposal covers all the account abstraction corners as well

**sky.cactus** 03:35
<@!188137169905254401> Have you seen <https://github.com/Zoltu/ethereum-browser-sdk/blob/master/ethereum-browser-sdk/library/source/shared.ts#L165-L197>?  I had basically the same idea, abstract the whole concept of blocks and inclusion from dapps (along with using a better channel for web than an injected object, but that part is tangential to this particular discussion).

**kumavis** 03:38
<@!301186049323958275> interesting, can you help me understand how it differs

**sky.cactus** 03:41
<@!188137169905254401> Differs from what?  Current ethereum.provider interface?

**sky.cactus** 03:43
Contract calls are by far the most common transactions that dapps create, so the interface with the wallet is "call this method signature, on this contract, with these parameters".  The wallet then deals with turning that into a transaction.  The response to the dapp is then a confidence value and an update channel they can subscribe to for confidence updates for this particular transaction.

**sky.cactus** 03:44
Confidence is meant to be an abstraction of "number of block confirmations" where `0` means transaction isn't sent yet, maybe `10` is "pending transaction" and 1 block confirmation is perhaps `80` and 10 confirmations is maybe `99` or something.

**sky.cactus** 03:45
The exact algorithm for confidence (scale of 0-100 or 0-1, haven't decided yet) would be up to the individual wallets and may vary by chain, future Ethereum updates (e.g., PoS), etc.

**sky.cactus** 03:47
The gist sounds like what you were kind of getting at, where the dapp says, "this is the contract call I want to make" or "this is the set of contract calls I want to make" and instead of getting back a transaction hash, they would get back some mechanism for tracking progress with the wallet that will follow re-pricing, batching, sponsorship, whatever.

**sky.cactus** 03:48
The goal is to make it so only wallet developers have to solve a bunch of the hard problems instead of every dapp having to solve the hard problems.

**kumavis** 03:55
<@!301186049323958275> that makes sense, thanks

**kumavis** 03:56
your proposal maps very closely to mine

**sky.cactus** 03:56
That suggests we are both on a reasonable path.  🙂

**kumavis** 03:57
you included some parameters that are part of transactions and not calls (eg nonce, gasPrice)

**sky.cactus** 03:57
Yeah, they are optional but I included them in case some dapps need them for some reason.

**sky.cactus** 03:57
For example, a dapp that is designed specifically to do transaction cancellation (which would be terribly useful) would need to be able to set the nonce.

**sky.cactus** 03:58
Gas price and limit I really wish dapps wouldn't set, but there are a bunch of dapps that annoyingly have hard dependencies on those (which I think are an abomination).

**sky.cactus** 03:59
Oh, my naming is a bit different from traditional naming.  I have `SubmitContractCall` and `LocalContractCall`.

**sky.cactus** 04:00
Where the former would result in a transaction on the chain, while the latter would be an off-chain call.

**sky.cactus** 04:00
Alos, gas price and limit *are* part of the `eth_call` interface, and some apps need to set them because their contracts have code that branches on `msg.gas` (or whatever the Solidity variable is).

**kumavis** 04:02
my thinking was to separate rpc methods for dealing with txs and dealing with actions

**kumavis** 04:02
as in, we already have things for txs so lets make new ones for "actions"

**sky.cactus** 04:03
Ah, in my thing I have `LegacyJsonRpc`, but that is really only for backward compatibility reasons and shouldn't be used.

**sky.cactus** 04:03
My *hope* is that people would only use the "actions", and not be generating custom transactions.

**sky.cactus** 04:04
I wouldn't be opposed to dropping gas and nonce stuff from the actions and basically telling people "stop being terrible".

**sky.cactus** 04:04
Which would mean the payload for a contract call would be something like:
```ts
contract_address
method_signature
method_parameters
value
presentation_dsls
```

**sky.cactus** 04:04
And *maybe* `chainId`.

**kumavis** 04:05
well i also like how you can do things like use mycrypto with your metamask keys. so i dont mind if wallets choose to support tx based methods

**kumavis** 04:06
for `chainId` we're trying to find a good backwards compatible way for dapps to connect explicitly to a network (and maybe more than one)

**kumavis** 04:06
and that would include info like slip44 code and chainId as needed

**sky.cactus** 04:06
That problem I solve by getting rid of the whole "extension injects into the page" thing.

**sky.cactus** 04:07
And instead going with an event based system (recommended by browsers for browser-extension communication).

**sky.cactus** 04:07
This means we no longer have to have a single provider.

**sky.cactus** 04:08
So you could have MetaMask and Brave Crypto Wallets installed at the same time, and MetaMask could publish a provider for each network it was connected to and Brave Crypto Wallets could do the same.

**sky.cactus** 04:08
The dapp would then be able to choose from a list of providers they want to communicate with (or multiple).

**sky.cactus** 04:08
I have a little demo of this... let me find it.

**kumavis** 04:09
neat, curious how you approached some of the details

**kumavis** 04:09
i was also in favor of removing the injection, but was overruled by dapp sympathizers 😛

**sky.cactus** 04:10
My solution to that problem was to provide a little extension that injects a provider and then converts injected provider calls into the new event system.

**sky.cactus** 04:11
So the wallet can use the new mechanisms, while still supporting dapps built on the legacy provider system.

**kumavis** 04:11
practical

**kumavis** 04:12
the other part of the original discussion of injection was a privacy stance, that dapps shouldnt even know if the system was web3 capable or not unless the user opted in. the push back was that dapp devs would have a hard time communicating to the user what to do (install a web3 browser, or press allow, or what)

**sky.cactus** 04:13
That is a problem for the wallets to solve IMO.

**sky.cactus** 04:13
If the wallet wants to broadcast its existence to dapps, that is its choice.  I don't think the protocol needs to prescribe that.

**kumavis** 04:13
yeah i wasnt really sold but i wasnt actively working on that stuff either so i withdrew from that part

**sky.cactus** 04:15
I wish I had more time to finish this.  I have the whole thing coded and I actually use it for myself (dog food).  But it has effectively no UI (I'm terrible at user interfaces).

**sky.cactus** 04:15
But it works with Uniswap, Augur, ENS, OpenSea via the legacy wrapper.

**sky.cactus** 04:15
And I have little wallet tool that works with the new stuff only.

**kumavis** 04:15
yeah, ui often seems trivial but can be quite complex in practice

**sky.cactus** 04:15
I just get stuck trying to build anything other than a programmer UI.  😬

**kumavis** 04:16
same 😆

**kumavis** 04:17
ill look more at ethereum-browser-sdk

**kumavis** 04:18
mist is dead, long live mist

**kumavis** 04:20
<@!301186049323958275> oh but if you could surface some more info on your event subscription approach, im very curious

**sky.cactus** 04:21
It uses `window.postMessage`, which is the officially supported/recommended means of communicating between site and extension.

**kumavis** 04:21
we're doing a plugin system "metamask snaps" and supporting other networks/chains, and are trying to figure out how to expose those networks to dapps

**kumavis** 04:21
right

**sky.cactus** 04:22
When the page is loaded and the user clicks on the extension, the extension will publish an event to the `window` of the page that announces itself and what capabilities it has.

**sky.cactus** 04:22
It also includes in that announcement a channel (event name essentially) that the app can talk to if it wants to communicate with that particular provider.

**sky.cactus** 04:23
The extension could announce multiple providers, and the dapp can present them to the user or choose on behalf of the user.

**sky.cactus** 04:23
And multiple extensions or perhaps an iframe host could announce as well.

**sky.cactus** 04:23
So the user could get a list of a bunch of options if they have multiple wallets setup (unlikely, but supported).  And this works great for multiple networks.

**sky.cactus** 04:23
```ts
/** used to allow the application to communicate with a specific provider in the case when there are many available providers */
readonly provider_id: string
/** the client must communicate with this provider using one of the protocols listed here */
readonly supported_protocols: ReadonlyArray<Protocol>
/** the friendly name of this provider to present to the user */
readonly friendly_name: string
/** base64 encoded png for an icon to present to the user */
readonly friendly_icon: string
/** the name of the blockchain that this provider is connected to; cribbed from https://chainid.network/ */
readonly chain_name: 'Ethereum Mainnet' | 'xDAI Chain' | 'EtherInc' | 'ThunderCore Mainnet' | 'Metadium Mainnet' | 'IPOS Network' | 'Metadium Testnet' | 'Ether-1' | 'Xerom' | 'PepChain Churchill' | 'Lightstreams Testnet' | 'Atheios' | 'Lightstreams Mainnet' | 'ThunderCore Testnet' | 'IOLite' | 'Teslafunds' | 'EtherGem' | 'Expanse Network' | 'Akaroma' | 'Webchain' | 'ARTIS sigma1' | 'ARTIS tau1' | 'High Performance Blockchain' | 'Auxilium Network Mainnet' | 'Ethereum Testnet Ropsten' | 'RSK Mainnet' | 'RSK Testnet' | 'Ethersocial Network' | 'Pirl' | 'Lisinski' | 'Ethereum Testnet Rinkeby' | 'Ethereum Testnet Kovan' | 'Athereum' | 'Ethereum Testnet Görli' | 'Ethereum Classic Testnet Kotti' | 'GoChain' | 'Ethereum Classic Mainnet' | 'Aquachain' | 'Ethereum Classic Testnet' | 'Ellaism' | 'Mix' | 'POA Network Sokol' | 'Musicoin' | 'Ubiq Network Mainnet' | 'Callisto Mainnet' | 'Callisto Testnet' | 'TomoChain' | 'Ubiq Network Testnet' | 'Nepal Blockchain Network' | 'POA Network Core' | 'Private'
```
That is the announcement payload description.

**sky.cactus** 04:25
Also, the client can publish a request for all providers to re-announce, which is useful if there was a timing issue such as the app wasn't listening yet when the provider announced.

**sky.cactus** 04:26
The SDK I wrote has the client request announcements from all providers when it is initialized, and the provider announces itself to the app when the user interacts with the extension.  So there shouldn't be any race/timing issues like injection has.

**sky.cactus** 04:32
Found a screenshot of the terrible provider chooser:
[attachment: unknown.png]

**kumavis** 04:34
seems very practical

**sky.cactus** 04:35
In that example, I have both a browser extension and I load the page in a wallet iframe (something that isn't possible with injection).  Both publish as being a provider with different capabilities and accounts setup, and switching between them will let the dapp UI easily switch.


### 2020-09-14

**sky.cactus** 06:52
<@!425279588009246720> Re: <https://notes.ethereum.org/@axic/Hyrc1i7ED#Ether-transfer>
I strongly believe the gas stipend is terrible and we should definitely not be limiting gas in this example.  Not being able to send ETH to contracts should be the hard path, and being able to send ETH to contracts (with a payable function) should be the easy path.

**sky.cactus** 06:53
I also would advocate for `CREATE2` for contract creation only, there has been a very weak desire to stop using CREATE as the nonce bumping it does is a bit annoying for some proposals, so the more we can move away from it the easier some kind of future deprecation will be.

**sky.cactus** 06:54
Looks like you have a CREATE2 example, I would just recommend dropping the contract creation one (other than as an illustrative example, but not as something that we make available to users in any kind of final list).


### 2020-09-15

**.vbuterin** 08:17
I'm happy banning CREATE from AA accounts..... what's the simplest one-line EIP change to accomplish that?


### 2020-09-17

**samwilsn** 23:40
We put together an explainer for EIP-2938, before the ACD call tomorrow:

https://hackmd.io/@SamWilsn/ryhxoGp4D

Comments welcome!


### 2020-09-22

**.vbuterin** 11:05
Any feedback from core devs or anyone else yet?

**sky.cactus** 14:17
I'm still uncertain whether the complexity/risk of AA is worth it over Rich Transactions.

**sky.cactus** 14:18
I do like the benefits (such as contract pays gas), even with the latest proposal I'm still concerned that there are a whole lot more risks with that (DoS vectors and whatnot that have to be accounted for) than with Rich Transactions (where gas and nonce are handled outside the rich transaction).

**sky.cactus** 14:19
I don't have anything concrete though, just FUD, so it is reasonable to ignore my fears.

**sky.cactus** 15:05
Is there any reason to not just ban CREATE from AA?  I feel like the multi-increment nonces causes problems and we don't really gain anything from CREATE vs CREATE2 that I know of.  If you really want CREATE semantics you can have an internal nonce storage variable.

**sky.cactus** 15:06
Would be nice to get more rationale about why nonce are still enshrined.  What is it about clients today that makes it a challenge to move the nonces into the AA call?

**sky.cactus** 15:08
I suppose it makes transaction replacement a *little* easier, but you still have to execute up to paygas to determine which transaction pays more so it is of minimal benefit I think.

**lightclient** 15:09
The difficult part about moving the nonce into the AA calldata is then it would be possible for the AA contract to accept a non-unique transaction (creating a duplicate tx hash). This is a current invariant in the protocol that we wanted to uphold to avoid breakage in downstream infrastructure.

**lightclient** 15:12
I'm not aware of a strong reason for allowing `CREATE` within an AA contract

**lightclient** 15:20
<@!301186049323958275> I know something you've been interested in is finding ways to stop including reverted "noop" txs within blocks. Do you feel like AA helps on that front?

**sky.cactus** 15:43
Not with the current restrictions on not being able to access any external contract state.

**sky.cactus** 15:45
You can't even access timestamp, so can't do expiring transactions.

**sky.cactus** 15:46
Also, since the client can't differentiate between "always failing" and "transiently failing", there is no way to have a transaction that becomes valid in the future.

**sky.cactus** 15:47
Hmm, a potential attack vector is to have a transaction that is valid initially, but then a change in the contract's storage from some other transaction causes the transaction to no longer be valid.

**sky.cactus** 15:48
The only way to learn about this change in validity from valid to invalid is to re-run the transaction again up to paygas.  Are clients expected to constantly be re-running all transactions?

**sky.cactus** 15:50
```typescript
contract Apple {
    bool flag;
    owner;
    function transact(uint8 v, bytes32 r, bytes32 s) {
        // TODO: validate signature
        require(flag);
    }
    function other() {
        flag = !flag;
    }
}
```

**sky.cactus** 15:52
Does the AA contract's nonce only update when it is the tx.origin, or does it also update on internal calls?  If the latter, that means it introduces a DoS vector to have any externally accessible functions, which really limits usability.  If the former, that means then the above is possible because someone can internal-call `other` to flip the flag while an AA transaction to `transact` is pending.

**pipermerriam** 17:02
The restrictions disallowing access to environment information like timestamp or block number feel like the illusion of security for the reasons <@301186049323958275> just mentioned. Are there other reasons for restricting use of these opcodes?

**sky.cactus** 17:03
I *think* the idea is so we don't have to think about them for initial rollout.

**sky.cactus** 17:04
I think in theory we could actually get rid of SLOAD as well.  You can still do single/multisig, but it would require hard-coding the signers, which makes it significantly less useful.  Also, you couldn't do anything with social recovery or fallback recovery, etc.

**sky.cactus** 17:07
The lack of access to timestamp does mean that my time-delay recoverable wallet can't be ported fully.  The recovery mechanism requires being able to access `timestamp`: <https://github.com/Zoltu/recoverable-wallet/blob/master/contracts/source/recoverable-wallet.sol#L225>

**samwilsn** 18:06
The restriction on timestamp and block number is specifically to prevent the invalidation of a large number of pending transactions.

**samwilsn** 18:08
Right now we have the rough assurance that any transaction that is propagated will eventually have to pay gas, meaning an attacker has to actually pay _something_ to _someone_ to flood the network with transactions.

Without the environment restrictions (like `COINBASE`, external state, etc), an attacker can pay for a single transaction (or even no transaction) and flood the network with useless transactions.

**pipermerriam** 18:09
That makes sense O(1) cost of invalidating with timestamp vs O(n) is a cost for SLOAD

**samwilsn** 18:13
<@!301186049323958275> 

> Hmm, a potential attack vector is to have a transaction that is valid initially, but then a change in the contract's storage from some other transaction causes the transaction to no longer be valid.

That's the entire reason the EIP prohibits any external information from leaking into the validation logic (code before `PAYGAS`.) Once an EIP-2938 transaction is valid, it stays valid unless a transaction targetting the same AA contract arrives in a block.

**samwilsn** 18:14
> Also, since the client can't differentiate between "always failing" and "transiently failing", there is no way to have a transaction that becomes valid in the future.

This is true. Propagating invalid transactions seems like a denial of service vector.

**samwilsn** 18:17
> The only way to learn about this change in validity from valid to invalid is to re-run the transaction again up to paygas.  Are clients expected to constantly be re-running all transactions?

Not in the single-tenant version (EIP-2938). If you have two pending transactions to the same AA contract, they'd both have the same nonce. If one of them is mined, the other becomes invalid because of the nonce change.

**samwilsn** 18:18
We're calling EIP-2938 single-tenant AA because the nonce and pending transaction rules really limit use cases to just smart contract wallets and other low traffic applications where you can be reasonably confidant the nonce won't change out from under you.

**samwilsn** 18:20
We do have a plan to expand EIP-2938 to support multi-tenant use cases like mixers and exchanges, which I'm writing a follow-up article about.

**ansgar.eth** 18:43
Just to clarify: There are two parts to EIP-2938: The consensus changes and the additional mempool restrictions. On the consensus level, AA transactions are pretty much as unrestricted as normal txs, can access external state, use environment opcodes and everything. The mempool restrictions are the ones preventing all of that.

**ansgar.eth** 18:43
> We put together an explainer for EIP-2938, before the ACD call tomorrow:
> 
> https://hackmd.io/@SamWilsn/ryhxoGp4D
> 
> Comments welcome!
I think this explainer post does a good job talking about that difference

**ansgar.eth** 18:45
The nice thing about that is that you would not necessarily need further consensus changes to later on extend AA to multi-tenant use cases. You only need to adjust these mempool rules. The main mechanism is what we call AA prefixes, which determine what kinds of contracts a mempool accepts pending AA transactions for

**ansgar.eth** 18:46
> ```typescript
> contract Apple {
>     bool flag;
>     owner;
>     function transact(uint8 v, bytes32 r, bytes32 s) {
>         // TODO: validate signature
>         require(flag);
>     }
>     function other() {
>         flag = !flag;
>     }
> }
> ```
so in the first version, mempools would simply not keep pending transactions to a contract like this, precisely because that would necessitate this constant re-validation.

**ansgar.eth** 18:48
but later versions of AA will indeed make re-validation logic necessary. this is a solvable problem though, as you can basically make sure that triggering re-validation is costly (you only need to re-validate txs for a contract whose storage was touched in the latest block).

**ansgar.eth** 18:50
the version of AA we implemented in geth was actually already capable of re-validations, so we have metrics on that. Will's ethresearch piece from a few weeks ago goes into quite a bit of detail on that:

**ansgar.eth** 18:50
https://ethresear.ch/t/dos-vectors-in-account-abstraction-aa-or-validation-generalization-a-case-study-in-geth/7937


### 2020-09-23

**sky.cactus** 02:26
> so in the first version, mempools would simply not keep pending transactions to a contract like this, precisely because that would necessitate this constant re-validation.
<@!415548822983278593> What about this contract makes in ineligible for the mempool?

**sky.cactus** 03:56
<@!415548822983278593> Hmm, thinking on this more I think that maybe all of the stuff not about consensus should be moved to ## Security Considerations.

**sky.cactus** 03:57
This would make the spec much simpler I believe, and there doesn't need to be any consensus on the pending pool stuff really it is just a "hey, when implementing this be careful of these things".

**sky.cactus** 05:13
> I have a smart wallet that I personally think everyone with large amounts of money should use (or use something with a similar feature set).  It currently won't work with AA due to the lack of access to timestamp, and the inability to call it from another contract castrates some of its usefulness, and it won't be able to do things like Uniswap flash loans, nor receive ERC-223 tokens.
Moving conversation from https://discordapp.com/channels/595666850260713488/746566142700814426/758194014079549461

**samwilsn** 05:13
How does your wallet use timestamp now?

**sky.cactus** 05:14
Wallet has time-delayed recovery from owner to backup address.

**sky.cactus** 05:16
The idea is if you lose the primary signer, you can initiate a recovery that uses block.timestamp to enforce a time-delay on recovery.

**samwilsn** 05:16
Hm... Can you sign a message from the backup address? If so, you could check the signature before paygas and check the timestamp after.

**sky.cactus** 05:17
Start Recovery: <https://github.com/Zoltu/recoverable-wallet/blob/master/contracts/source/recoverable-wallet.sol#L204>
End Recovery: <https://github.com/Zoltu/recoverable-wallet/blob/master/contracts/source/recoverable-wallet.sol#L225>

**samwilsn** 05:17
The wallet would have to pay gas though, so maybe destroy the backup if the expiry hasn't been tripped though

**sky.cactus** 05:17
🤔

**sky.cactus** 05:18
I have to assume that anything done prior to checking that timestamp is an *attack*.

**sky.cactus** 05:18
That may not be a problem...

**sky.cactus** 05:18
Well, it would mean that an attacker could burn all of my ETH via gas spends though.  😢

**sky.cactus** 05:19
Since the contract pays gas, if an attacker acquires one of my backup keys they could then just spam the network with insane gas price transactions (perhaps they run a miner and benefit from that).

**samwilsn** 05:19
Yeah, that's why I said `maybe destroy the backup if the expiry hasn't been tripped though`

**samwilsn** 05:20
I don't think I understand the recovery flow though ^^;;

**sky.cactus** 05:20
I don't think I want that because one can imagine a legitimate mistake where you called finish recovery too early.

**sky.cactus** 05:20
And burning the recovery key could render the account unrecoverable.

**sky.cactus** 05:21
Readme here has a high level description of the wallet, a bit verbose but not too bad if you want to understand it better: <https://github.com/Zoltu/recoverable-wallet>

**samwilsn** 05:21
Yeah, okay, I get it now.

**sky.cactus** 05:21
I could put the backup key on cooldown, but again I would need a way of releasing that cooldown (which again would require access to timestamp).

**samwilsn** 05:22
So if attacker starts the recovery process using a backup key, and the original key cancels the recovery and provides a new backup key, removing the compromised one?

**sky.cactus** 05:22
Yeah.

**sky.cactus** 05:23
But the primary may not notice the recovery was started for hours/days/weeks/months (plenty of time to drain ETH to gas fees).

**samwilsn** 05:23
You can mark the recovery as in-progress before paygas

**samwilsn** 05:23
And check it too

**sky.cactus** 05:23
That one transaction to initiate recovery could set gas price to a billion.

**sky.cactus** 05:24
🤔 Actually, I guess this is a general problem with this mechanism.

**sky.cactus** 05:24
I think I *need* someone else to pay for gas for recovery initiation.

**sky.cactus** 05:25
Currently, that falls out naturally due to how contract wallets work.  With a switch to AA, I would need to ensure that recovery gas is paid for by *someone else*.

**sky.cactus** 05:25
Which means I need recovery to be an internal transaction, not a root AA transaction.

**sky.cactus** 05:25
Which brings us back to the block on all internal transactions being problematic for me.  🙂

**sky.cactus** 05:26
The more I think on this, I think I actually don't need `TIMESTAMP` but I do need internal transactions allowed.

**samwilsn** 05:26
We _do_ have a plan for internal transactions, but it's more complicated.

**sky.cactus** 05:27
I think something that would help sell me personally on AA v1 is providing a list of real world use cases that we think are enabled.  A multisig is one example, but I'm not convinced that it alone is worth the effort of AA.

**samwilsn** 05:28
I'll think about that a bit. The time based recovery is a problem for sure.

**sky.cactus** 05:31
I understand that my personal preferred strategy may not be supported in v1 of AA.  I'm just concerned that with callbacks and such (e.g., ERC-223) we aren't really gaining much.

**sky.cactus** 05:31
That is, someone can have a multisig, but they'll need to still have a *separate* contract that stores at least some of their assets.

**sky.cactus** 05:31
At which point I feel like we aren't making much ground with AA in that case.

**sky.cactus** 05:32
And you wouldn't be able to do stuff like flash loans directly with your contract, you would again need a *separate* contract for that.

**sky.cactus** 05:45
Another factor in my bearish stance on AA is that it is semi-competing with Rich Transactions.  Rich transactions solves most of the same problems that full AA solves, *except* for contract pays gas and alternative signature types.  I am concerned that AA may never get past phase 1 (single tenant, heavily restricted) and if that is the case then I think Rich Transactions are generally a better solution to most of those problems at which point I'm not convinced AA is worth it for contract-pays-gas and alternative signature types on a very small subset of use cases.

**sky.cactus** 05:48
Perhaps someone could convince me that there is a clear path to relieving the restrictions on AA?  At the moment I feel like AA only works *because of* those restrictions, and removing them is an as-of-yet unsolved problem which means in my mind AA is still an unsolved problem and this initial release doesn't really get us meaningfully closer to having that problem solved.

**.vbuterin** 05:57
> Wallet has time-delayed recovery from owner to backup address.

**.vbuterin** 05:57
You can still use TIMESTAMP in contract wallets!

**.vbuterin** 05:57
You just need to have it be after PAYGAS

**.vbuterin** 05:58
If we want to make it be before PAYGAS, there *are* ways of doing it, eg. a `EXPECT_TIMESTAMP_AT_LEAST` opcode that throws if the timestamp is below some value would be secure

**.vbuterin** 06:00
(so basically the same as CLTV in bitcoin 😛 )

**.vbuterin** 06:04
BTW another option we could take is to try to stick AA into RT. Basically, allow two transactions where the second depends on the first, the first does the signature verification, and the second does the operations (perhaps the output of the first could feed into the second, so the signature would only authorize a specific operation)

**.vbuterin** 06:05
though even with that approach, you'd need the same guards to prevent dos issues, ok so nvm I doubt that would be a net simplification

**.vbuterin** 06:06
> If we want to make it be before PAYGAS, there *are* ways of doing it, eg. a `EXPECT_TIMESTAMP_AT_LEAST` opcode that throws if the timestamp is below some value would be secure
<@!273808422753796097> Expanding further on this, any opcode of the form "unless some environmental condition that once satisfied never becomes un-satisfied is true, throw" is safe

**.vbuterin** 06:06
Because once a transaction has been verified, it stays valid

**.vbuterin** 06:06
This is basically the bitcoin philosophy

**.vbuterin** 06:12
btw I do think that we are going to end up grafting some aspects of bitcoin-ism onto ethereum over time; there really are efficiencies that you can get from a dependency-satisfaction coding model

**.vbuterin** 06:12
https://ethresear.ch/t/adding-cross-transaction-bls-signature-aggregation-to-ethereum/7844

**.vbuterin** 06:12
^ is the other big example of this

**sky.cactus** 07:50
The "once valid, cannot become invalid" is the bit that I think is problematically restricting.

**sky.cactus** 07:51
I am eager to be proven wrong and that there are useful contract wallets one could build that can work with that restriction.

**sky.cactus** 07:52
Though I really do think there needs to be a way to accept callbacks.  Maybe a flag on storage slots that are "only mutable when tx.origin == this" or something?

**.vbuterin** 08:58
What do you mean by callbacks?

**rimeissner** 09:00
e.g. the ERC1155TokenReceiver (https://eips.ethereum.org/EIPS/eip-1155)

**rimeissner** 09:00
the same exists for ERC721 (but there you have the alternative to go around it by using an "unsafe" method)

**rimeissner** 09:02
the safe for example had issues with this in the beginning when using the ENS manager, as the interface uses the `safeTransfer`  method of ERC721 and that requires the callback implementation on the receiver. The safe contracts did not implement this in the beginning and therefore could not receive the ens token.

**sky.cactus** 09:05
Anything that does `msg.sender.call(...)` essentially (which is a surprisingly common pattern).

**sky.cactus** 09:06
Or anything that does `destination.call(...)`.

**.vbuterin** 09:06
Ah, so self-calling

**sky.cactus** 09:06
In the latter case, it happens when you are the recipient of some token.

**.vbuterin** 09:06
hmm, that's easy to make an exception for

**sky.cactus** 09:06
The *token contract* tries to call into the receiver before executing the transfer.

**.vbuterin** 09:06
> The *token contract* tries to call into the receiver before executing the transfer.
<@!301186049323958275> Oh I definitely think that's a bad pattern

**.vbuterin** 09:07
Feels like a re-entrancy minefield at the least

**sky.cactus** 09:07
I think the `msg.sender.call(...)` pattern can be worked around.  I'm less confident there is a clean workaround for the receiver callback.

**sky.cactus** 09:07
> Feels like a re-entrancy minefield at the least
<@!273808422753796097> It was designed so token semantics matched ETH semantics.  🙂

**sky.cactus** 09:07
So if you believe ETH transfers are a minefield for re-entrancy, then yes.  😁

**.vbuterin** 09:07
Oh I certainly wish the whole "2300 gas upon receiving ETH" thing could crash and burn 😆

**.vbuterin** 09:08
We should have just made an automated log for receiving ETH...

**sky.cactus** 09:08
We *could* add an opcode for that.

**sky.cactus** 09:08
"Send ETH to account X without calling account X".

**.vbuterin** 09:08
`SELFDESTRUCT` 😛

**.vbuterin** 09:08
But yeah, a real one would be nice

**sky.cactus** 09:08
Ugh... you mean that thing everyone wants to delete?  😛

**.vbuterin** 09:08
Or just a rule that a zero-gas call does that

**sky.cactus** 09:09
I don't think we can do that without breaking a bunch of stuff (0-gas means X).  Lots of stuff uses 0 gas I believe because that is what triggers the EVM stipend IIRC?

**sky.cactus** 09:11
Back to AA, so I was troubleshooting a user transaction just now and realized that you can already have a transaction that was valid and no longer is valid (ETH balance change).  Is the idea that this is fine right now because it is so cheap to deal with, but with AA it will no longer be cheap to deal with?

**.vbuterin** 09:11
the idea is that a transaction from an account can only be invalidated by other transactions from that account

**.vbuterin** 09:11
Aaah, you mean like if you send some account 1 gwei and could that interfere with future transactions if they have weird code?

**.vbuterin** 09:12
That's why the AA EIP bans the BALANCE opcode pre-PAYGAS 😆

**sky.cactus** 09:21
Ah, so we want clear conditions on when a transaction needs to be rerun.  Can't we trigger on "any changes to this account's storage"?

**sky.cactus** 09:22
That would allow us to open up everything except timestamp and external calls I think?

**sky.cactus** 09:23
Er, timestamp, external calls, blockhash?

**.vbuterin** 09:23
the problem is that changes to an account's storage are too cheap

**.vbuterin** 09:23
only 5k gas

**sky.cactus** 09:23
But it would allow internal calls to the contract.

**.vbuterin** 09:23
Hence why the proposal for how to extend AA this way requires accounts to have a "burn-and-refund 25k gas" pre-clause in them

**sky.cactus** 09:24
Hmm, and you are concerned that you can cheaply trigger reruns as a DoS vector?

**.vbuterin** 09:24
right

**.vbuterin** 09:24
My goal is to maintain a 6:1 ratio, where forcing nodes to re-run 6 gas requires <= 1 gas to be spent on chain

**.vbuterin** 09:25
Thereby bounding per-block recomputation to 6x the gas limit (the recomputation is not mandatory; if you can't do it in time you're just a potentially suboptimal proposer, but we still want it bounded)

**sky.cactus** 09:26
And what is the tentative pre-paygas limit?

**.vbuterin** 09:31
The "phase 1" proposal is 90000, but the long term idea is "whatever X you want, as long as the contract precommits to spending at least X/6 gas in any incoming non-static call"

**.vbuterin** 09:32
Which is really cool because it simultaneously (i) allows flexibility in the gas limit and gets rid of an ugly fixed number, and (ii) it solves the problem of how to safely allow state-changing calls coming in from the outside

**sky.cactus** 09:42
If a client receives a new transaction, how long does it execute it before giving up (in the "ideal future" model)?

**.vbuterin** 09:51
6x whatever the min gas consumption is that the target commits to

**sky.cactus** 09:53
How is the target commit conveyed?

**sky.cactus** 09:53
Oh, future transaction types would include that in the transaction?

**.vbuterin** 09:54
It would be in the target's prefix

**.vbuterin** 09:54
The prefix would have code that says, like in my proposal, "burn X gas and add X gas to the refund counter" (which would be a new opcode), which implicitly commits to spending at least X/2 gas

**sky.cactus** 09:57
And if the transaction *doesn't* spend at least X/2 gas then the transaction is invalid and the peer that sent it gets blacklisted?

**.vbuterin** 09:57
ah no

**sky.cactus** 09:58
Hmm, you can't blacklist directly from that, but maybe gets a negative mark?

**.vbuterin** 09:58
so basically the first opcode in the contract says "burn X gas and add X gas to the refund counter"

**.vbuterin** 09:58
If the contract doesn't do that, then it's not an accepted AA target

**sky.cactus** 09:58
Right, but the transaction may end up never making it to PAYGAS (signature isn't valid).

**.vbuterin** 09:58
So any incoming call is guaranteed to correspond to at least X/2 gas being spent

**.vbuterin** 09:58
> Right, but the transaction may end up never making it to PAYGAS (signature isn't valid).

**.vbuterin** 09:58
But if that happens then it's not valid to be included in the block

**.vbuterin** 09:59
(according to latest rules, I think)

**sky.cactus** 09:59
I'm struggling to understand how in AA Phase N we can open up `TIMESTAMP`, external calls, etc.

**sky.cactus** 10:00
Or even just allow internal transactions to the contract (with the caveat of constrained gas spending during validity re-checks).

**ansgar.eth** 10:02
so I think it is really important to clearly distinguish the two mechanisms our AA proposal uses to restrict what AA txs to allow into the mempool

**ansgar.eth** 10:03
because again, the AA tx type itself would allow all of this, the question is: can the mempool safely accept those transactions / transactions to such accounts

**ansgar.eth** 10:04
first, we have the contract bytecode prefix, that ensures the mempool only accepts pending AA txs to contracts where it understands under which circumstances its storage changes

**ansgar.eth** 10:05
so in the beginning, you would only allow pending AA txs to contracts that start with `if(msg.sender != shr(-1, 12)) { LOG1(msg.sender, msg.value); return };`

**ansgar.eth** 10:06
meaning, for contracts like that "internal transactions" (we previously called those external calls) are only allowed to transfer in ETH and create a log, but never to change storage

**ansgar.eth** 10:07
and the second part of the mempool restrictions is restrictions on "safe" opcodes during verification of an AA transaction

**ansgar.eth** 10:08
again, in the very first version, that would only be internal opcodes, so things like `TIMESTAMP` would be banned

**ansgar.eth** 10:09
combining these restrictions, the first version would give you "if a tx to a contract with the known prefix passed validation, it remains valid as long as no other AA tx originating at the same contract makes it into the chain"

**ansgar.eth** 10:09
which is nice

**ansgar.eth** 10:09
but you can then start to think about how you want to relax these restrictions. the only question always is "what invariants does that leave the mempool with?"

**.vbuterin** 10:11
> Or even just allow internal transactions to the contract (with the caveat of constrained gas spending during validity re-checks).

The "prefix must contain burn-and-refund X" proposal does allow this for all transactions

**.vbuterin** 10:11
> but you can then start to think about how you want to relax these restrictions. the only question always is "what invariants does that leave the mempool with?"
<@!415548822983278593>  Right, this is a good point, and it's the core of the thinking here. As I mentioned above, my thinking is the invariant should be "you must spend 1 gas on-chain to cause 6 gas of txpool recomputation"

**ansgar.eth** 10:12
yes. I mean, the first relaxation step would even be to introduce re-computation at all. but then after that, I agree this is the core invariant you want to keep

**ansgar.eth** 10:15
> 6x whatever the min gas consumption is that the target commits to
(quick side note: I think the mempool would still have a hard overall gas limit for verification of a single incoming tx, to protect agains DoS attacks. This 6x rule would be for the allowable total verification gas consumption of all txs to the same AA contract, if the mempool starts to allow multiple pending txs)

**ansgar.eth** 10:16
you could have advanced dynamic rules for this DoS per-tx limit as well though, where it effectively becomes a per-peer limit (maybe even higher for more trusted peers that have a history of only sending valid txs)

**.vbuterin** 10:17
right, that's fair, it would have to be capped

**ansgar.eth** 10:19
> again, in the very first version, that would only be internal opcodes, so things like `TIMESTAMP` would be banned
But just to illustrate the `TIMESTAMP` example a bit further, because it is a simple one: A relatively easy relaxation on the "banned opcode" side would be to allow access to things like `TIMESTAMP` or `BALANCE`, if the returned value is immediately consumed for simple "greater or equal to" checks

**sky.cactus** 10:19
I'm still confused about something, but I'm not sure what I'm missing.  When you first get an AA transaction you don't know if it is valid or not.  You read that first pre-condition which makes some promise that you don't yet know whether it will be upheld or not.

**ansgar.eth** 10:20
you mean the prefix?

**ansgar.eth** 10:21
that is part of the contract, not the transaction, so you know it has to be upheld (by all transaction ever touching that contract). but indeed, for the transaction you do not yet know its validity, before you run it up to `PAYGAS`.

**sky.cactus** 10:22
Right, so it seems like we *need* some constraint on how much code can execute before PAYGAS and I don't see a path away from that in the future.

**sky.cactus** 10:22
I do think you are right that my brain keeps confusing "re-execution conditions" and "first execution constraints".

**ansgar.eth** 10:24
yes, unfortunately I still find the whole topic to be rather confusing myself 😉

**ansgar.eth** 10:25
> Right, so it seems like we *need* some constraint on how much code can execute before PAYGAS and I don't see a path away from that in the future.
but I agree. there will always be some gas limit to reach `PAYGAS`, both for first validation and for potential re-validations

**ansgar.eth** 10:26
I think that is just in the nature of transactions though - you have to be able to determine their validity within some limits

**sky.cactus** 10:27
Right, and that limit is *incredibly* low with current transactions, check nonce, check balance, check ECDSA signature.

**sky.cactus** 10:29
Even the simplest AA transactions I believe blow way over that limit, just due to the need to do everything in the EVM rather than native.

**.vbuterin** 10:29
it's actually not!

**sky.cactus** 10:29
So even if you are still just validating nonce, checking a single signature, and checking ETH you are already costing way more I would imagine.

**.vbuterin** 10:29
checking a signature is 3000 gas

**.vbuterin** 10:30
nonce checking is baked in

**.vbuterin** 10:30
as is balance checking

**sky.cactus** 10:30
Signature checks currently are validated on receipt and *never* rechecked.

**sky.cactus** 10:30
With AA we cannot avoid rechecking the signature every time things change I don't think.

**.vbuterin** 10:30
aah I see you're talking about effort

**.vbuterin** 10:30
> With AA we cannot avoid rechecking the signature I don't think.

**.vbuterin** 10:31
potentially we can

**.vbuterin** 10:31
if we cache pure calls

**sky.cactus** 10:31
Yeah, sorry.  Talking about actual effort, not "gas".

**.vbuterin** 10:31
this can also be done as an extension

**ansgar.eth** 10:31
> if we cache pure calls
good point, and again, in the first version there would be no re-validations at all

**ansgar.eth** 10:33
one idea we had around pure calls was to modify the prefix to allow `STATICCALL` to self as the first verification step, you could then save the result of that staticcall together with the pending tx and skip the staticcall (directly set the cached result) on re-validation.

**ansgar.eth** 10:34
the main thing missing for that currently was a `IS_STATIC` opcode I think, not sure if I am forgetting anything right now though

**ansgar.eth** 10:35
hm, not sure you even need `IS_STATIC`, could do the prefix branching via msg.sender. I do think there was something else though

**ansgar.eth** 10:37
but basically the idea is: identify a use case that the current iteration of AA does not support, make sure it would be safe to support, relax the mempool restrictions to add support while keeping the important invariants.

**ansgar.eth** 10:38
we were planning to have a followup post to our explainer doc where we highlight a few of these possible "extensions"

**sky.cactus** 10:38
Caching pure calls would increase the size-in-memory of each transaction in the pending pool, which potentially creates a new attack vector (blowing up the pending pool size, rather than processing time).

**ansgar.eth** 10:39
agreed. so there would be a tradeoff there, but it would be bounded via the general pending txs limit.

**ansgar.eth** 10:40
the mempool could also have specific parameters for that, e.g. a per-tx and/or total cache size limit

**sky.cactus** 10:40
Bounded only by any hard caps on gas limits up to paygas though, right?

**sky.cactus** 10:40
We would need to calculate how much cached data one can generate within that gas limit.

**sky.cactus** 10:41
And these transactions can totally be valid.  There is *huge* value in being able to flush the global pending queue.

**sky.cactus** 10:41
People will pay a lot of money to achieve that, and if one way to achieve that is to spend $10,000 of gas on pending transactions designed expressly to blow up the pending pool then someone will definitely do it.

**ansgar.eth** 10:42
sure, but you could always just not cache return data if its size is above some limit

**sky.cactus** 10:43
Then you end up with the problem of re-processing being expensive.

**ansgar.eth** 10:43
in general, the idea often is "it is the contract's responsibility to be compliant if it wants to profit from the advanced functionality"

**sky.cactus** 10:43
We can choose which attack vector we want to allow, but I don't see an option for "no attack vector".

**sky.cactus** 10:44
Hmm, perhaps you are saying that there is an upper bound on how much each transaction can cache, and we operate under the assumption that all transactions use that limit (e.g., when deciding transaction pool size).

**sky.cactus** 10:44
And if we can set that limit to "small" then we are OK?

**ansgar.eth** 10:44
basically

**ansgar.eth** 10:45
and if the tx does not adhere to it, it defaults back to having all of its execution counted against the re-validation gas limit

**ansgar.eth** 10:46
which is not an issue for the mempool, just means you can have fewer/smaller txs to that contract, which is the contract's responsibility

**ansgar.eth** 10:48
> Another factor in my bearish stance on AA is that it is semi-competing with Rich Transactions.  Rich transactions solves most of the same problems that full AA solves, *except* for contract pays gas and alternative signature types.  I am concerned that AA may never get past phase 1 (single tenant, heavily restricted) and if that is the case then I think Rich Transactions are generally a better solution to most of those problems at which point I'm not convinced AA is worth it for contract-pays-gas and alternative signature types on a very small subset of use cases.
btw, I think this is a fair point. I personally think AA does provide quite a bit more flexibility, but rich transactions definitely bring some of the AA benefits in a simpler form.

**ansgar.eth** 10:50
that is why I think it is important to point out how easy it is to extend AA to further use cases with these simple mempool adjustments, because if it would indeed stay in its simplest version forever, I think it would be unclear if it would be worth it.

**ansgar.eth** 10:51
but I wanted to look into rich transactions a bit more anyway, to better understand synergy / competing functionality

**sky.cactus** 10:51
Rich Transactions are *way* simpler IMO, and I see a very clear path to getting them included as early as the HF after Berlin with full feature set (if we were to push for it).

**sky.cactus** 10:52
AA on the other hand I see as being much more complex to implement, much harder to understand, and even if it made it into the HF after Berlin it would be with an *extremely* limited featureset and there isn't a super clear path to extend that featureset over time.

**ansgar.eth** 10:53
I think that overstates the complexity of AA, but overall I agree, I think it is our responsibility to demonstrate how such a clear path could look like.

**sky.cactus** 10:53
I do agree that *if* we can fully solve the AA problem and unlock everything, then AA is better.  I just struggle to see that happening on a reasonable timescale.

**sky.cactus** 10:53
> I think that overstates the complexity of AA, but overall I agree, I think it is our responsibility to demonstrate how such a clear path could look like.
<@!415548822983278593> This is why I am pressing on "what does Phase 2+ look like", because that is where my holdup is.

**ansgar.eth** 10:54
sure, but I think most of the pieces are already there

**sky.cactus** 10:54
I see phase 1 as *almost* useless (definitely no use cases I care about), and I'm trying to weigh whether I should help with AA, or continue pushing Rich Transactions through *instead*.

**sky.cactus** 10:54
I dislike the idea of having both Rich Transactions and full AA since they overlap almost entirely, and want to avoid backing both horses.

**ansgar.eth** 10:57
> sure, but I think most of the pieces are already there
- allowing delegatecall
- caching pure functions
- allowing arbitrary static internal transactions
- allowing re-validations
- allowing non-static internal transactions via prepay
- allowing multiple pending txs

**ansgar.eth** 10:57
I think that already brings us close to "full AA"

**ansgar.eth** 10:58
to be fair, some of these points do require some further research, mainly multiple pending txs

**ansgar.eth** 10:58
but there is a clear and simple path for all of them

**ansgar.eth** 10:58
I would even be confident that by the time of the hardfork after Berlin most of these could already be in place

**ansgar.eth** 11:01
> I dislike the idea of having both Rich Transactions and full AA since they overlap almost entirely, and want to avoid backing both horses.
fair. I very much appreciate your feedback btw, I think these are indeed the questions we have to convincingly answer for AA to move forward. I am not yet convinced AA and rich transactions are not reconcilable, but as I said haven't looked into it much so far.

**sky.cactus** 11:03
Is arbitrary CALL into the account in that list?

**sky.cactus** 11:03
Also, is there a path to integrating "someone else pays gas" with AA?

**ansgar.eth** 11:04
> Is arbitrary CALL into the account in that list?
that is what I was referring to as "allowing non-static internal transactions via prepay", I did word that one poorly though 😉

**ansgar.eth** 11:05
> Also, is there a path to integrating "someone else pays gas" with AA?
This is an interesting one. I am not sure, in some sense of course AA does exactly that. but I could even see this being something that rich transactions could do, where it could then be combined with AA

**ansgar.eth** 11:05
again, not yet convinced there is no synergy there

**sky.cactus** 11:16
How does AA do that?

**sky.cactus** 11:16
Doesn't AA explicitly *not* do that?

**sky.cactus** 11:16
Unless external calls are allowed before paygas, so an AA transaction could go elsewhere to get gas money and then refund at the end.

**sky.cactus** 11:17
For example, if I have an AA account that only has ABC tokens, and I need ETH for gas (e.g., 1559 base fee), I need to be able to make an external call to acquire the ETH from somewhere to cover gas and that has to be done before PAYGAS.

**sky.cactus** 11:18
Ideally, it would be done in a way that doesn't leave me with ETH at the end.

**ansgar.eth** 11:45
I was thinking in multi-tenant AA the contract would basically be the entity sponsoring user transactions. But of course that is not the same.

**ansgar.eth** 11:51
btw, how would the mempool deal with sponsored transactions? I assume it would only keep one transaction per sponsor? Otherwise you run into the same problems of "flooding the mempool with sponsored txs, only one of which can ever be paid for"?

**ansgar.eth** 11:53
I guess it could have a per-sponsor limit above 1 (but still small)

**sky.cactus** 12:03
You can see https://eips.ethereum.org/EIPS/eip-2711 for an example.  Ignore the transaction array, as that will probably be dropped.

**sky.cactus** 12:04
Flow also solves this problem (plus multisigs and multiple signature schemes) in a similar way with enveloping.

**samwilsn** 14:23
> Also, is there a path to integrating "someone else pays gas" with AA?
<@!301186049323958275> Would allowing "non-static internal transactions via prepay" also allow EOA transactions into AA contracts?

**sky.cactus** 14:25
<@!689161464829050960> What do you mean?

**samwilsn** 14:58
<@!301186049323958275> if some other contract is calling into an AA contract, doesn't that usually mean an EOA is paying for the transaction? If that's allowed, I don't see why an EOA couldn't call directly into an AA contract and pay for its own gas.

**sky.cactus** 15:04
🤔  assuming anyone can call AA contract entrypoints I suppose so.

**sky.cactus** 15:04
But then you want the nonce to be part of the contract, not part of the signature.

**ansgar.eth** 15:05
I think in this case the EOA's nonce would be used for replay protection

**ansgar.eth** 15:07
> 🤔  assuming anyone can call AA contract entrypoints I suppose so.
Of course again with the little caveat that this is one of the "advanced" AA features, not available in the most simple version.

**sky.cactus** 15:08
> I think in this case the EOA's nonce would be used for replay protection
<@!415548822983278593> That won't work for sponsored transactions.

**sky.cactus** 15:15
The signer of the transaction that does work needs to have a nonce that is controlled by the signer of that nonce.

**sky.cactus** 15:16
It can't be signed by the person paying gas (who isn't the person signing the transaction action details).


### 2020-09-24

**samwilsn** 01:13
<@!301186049323958275> 

If you make an AA-typed transaction and target an AA contract, the contract decides validity and chooses the gas limit/price. This uses the EOA's nonce.

If you send a normal untyped transaction to an AA contract, you'd use the EOA's nonce, and the EOA would pay for gas.

**sky.cactus** 02:14
<@!689161464829050960> Hmm, I thought external calls into AA contracts isn't allowed in phase 0?

**sky.cactus** 02:14
It is possible I'm getting phases mixed up.

**sky.cactus** 02:16
> If you send a normal untyped transaction to an AA contract, you'd use the EOA's nonce, and the EOA would pay for gas.
Would this just be like any other contract call?

**sky.cactus** 02:16
So the contract would need to have an entrypoint that accepted a signature I guess, but that isn't so bad.

**samwilsn** 02:16
You are correct, not in phase 0, but _if_ we allow external calls (possible with `RESERVE_GAS` and/or access lists) you can get the behaviour you want, I think.

**sky.cactus** 02:17
> So the contract would need to have an entrypoint that accepted a signature I guess, but that isn't so bad.
And that entrypoint would need to have its own replay protection.

**samwilsn** 02:19
I'm not sure I follow. If `msg.sender == shr(-1, 12)`, it's an AA transaction and the contract needs to check the signature in the calldata, and that signature _should_ sign over the nonce.

If `msg.sender != shr(-1, 12)`, it's a normal transaction, and the contract doesn't need to do any signature checking.

**sky.cactus** 02:20
What is `msg.sender` in the context of a root AA call?

**samwilsn** 02:20
`0xffff...`

**sky.cactus** 02:21
And why do you `shr(-1, 12)`?

**sky.cactus** 02:21
Oh, I see.

**samwilsn** 02:21
That's what's in the EIP, and I can never remember exactly how many f's that is ^^;;

**sky.cactus** 02:21
Just a confusing way to see if `msg.sender` is `0xfff...`.

**sky.cactus** 02:22
> If `msg.sender != shr(-1, 12)`, it's a normal transaction, and the contract doesn't need to do any signature checking.
If the goal is sponsored transactions this doesn't work.

**sky.cactus** 02:22
The owner of the AA account needs to provide a signature authorizing the call, and that signature needs to be not replayable.

**samwilsn** 02:27
In your terminology, is a sponsored transaction one that is paid for by the contract itself, but `msg.sender` or `tx.origin` is set to an EOA?

**sky.cactus** 02:28
Sponsored Transaction: Action is authorized by user A, but gas is paid for by user B.

**samwilsn** 02:28
Right, but specifically is `msg.sender` or `tx.origin` set to A or B?

**sky.cactus** 02:28
User A.

**sky.cactus** 02:29
B *only* pays for gas.  They otherwise don't show up in the transaction at all and have no control over anything and should be assumed to be malicious.

**samwilsn** 02:29
Yep. I knew that as meta-transaction, and yeah, it isn't supported by our EIP.

**sky.cactus** 02:29
Ah, we have been trying to rename "meta transactions" to "sponsored transactions" to be more clear about what they are/do.

**samwilsn** 02:30
"Sponsored transactions" is a much better name.

**sky.cactus** 02:30
So my concern is that sponsored transactions is a pretty desirable feature, and we want it to be *compatible* with AA I think.

**sky.cactus** 02:30
It is pretty easy (IMO) to get sponsored transactions at layer 1 without AA, but it is unclear to me how we could make sponsored transactions work with AA.

**samwilsn** 02:30
Yeah... You could do it as an ERC (if I understand the terminology) with AA pretty easily.

**sky.cactus** 02:31
Hmm, how would you make it work via a standardized contract interface with AA?

**samwilsn** 02:36
You'd need some agreed upon proxy contract (or a precompile) at some known address.

The AA sponsor contract would get the transaction, do whatever checks it wants before `paygas` to decide if it's willing to pay, then call the proxy contract passing the inner calldata and signature.

The proxy contract would check the signature and calldata, then call the real target of the inner transaction, passing the sponsee's address and the calldata.

Finally the real target would check that `msg.sender` is equal to the proxy's address.

**samwilsn** 02:37
Wouldn't work for existing contracts, obviously.

**samwilsn** 02:37
We explicitly didn't want to touch sponsored transactions with EIP-2938, but we'd be happy to explore that road if AA sans-sponsored-transactions isn't desirable enough.

**sky.cactus** 02:43
What is `ORIGIN` for AA contracts in all call frames other than the first?

**sky.cactus** 02:48
Bleh, I found the answer and I'm very sad.  Surprised <@!273808422753796097> was OK with this given their previous comments on the matter.
> If `ORIGIN (0x32)` is invoked in any frame of execution of an AA transaction it must return `AA_ENTRY_POINT`.
This means that contracts can discriminate on AA transactions vs EOA transactions, which historically has been quite problematic for contract wallet adoption.  I would much rather see `ORIGIN` equal the AA account address.  However, to maintain `ORIGIN` semantics, we would need `AA_ENTRY_POINT` to also equal `tx.target`.

**sky.cactus** 02:49
What is the argument against having `ORIGIN` and first call frame `CALLER` being `tx.target`?  We would still be able to do the prefix check with `if (CALLER == this)` I believe.

**.vbuterin** 02:49
I think we wanted AA and EOA to be distinguishable?

**.vbuterin** 02:49
Basically because existing apps that are EOA-only do that to prevent transferability

**.vbuterin** 02:50
whereas anything in an AA is transferable because the AA itself could be transferable

**sky.cactus** 02:50
That just results in people doing:
```
// don't allow any contracts to participate
require(tx.origin != 0xfff...);
```

**.vbuterin** 02:50
but yeah, in the long run things that demand untransferability will require a different approach....

**.vbuterin** 02:51
right but the point is that being AA-friendly means you can't have any non-transferability

**sky.cactus** 02:51
I don't have a problem with breaking all of those things... 😬

**.vbuterin** 02:51
heh 😛

**sky.cactus** 02:51
That pattern totally against the ethos of "your keys, your assets".

**sky.cactus** 02:53
I feel like if we allow people to differentiate between AA and EOA we are going to end up with significant problems with adoption because a lot of apps are going to openly disallow AA accounts.

**sky.cactus** 02:54
For example, USDC will likely disallow AA because it breaks their ability to censor.  Same with all of the apps that have really terrible security practices where they think that EOA only means that the callers cannot game the system by running some code first.

**sky.cactus** 02:54
And if we have a whole segment of contracts disallowing AA, then I worry we'll see the same adoption problems we see today with contract wallets.

**.vbuterin** 02:55
right, that's fair

**samwilsn** 03:00
I'm all for supporting more features in the first hardfork containing AA. I think we (Quilt) were afraid of proposing something too large and scaring off the coredevs.

**sky.cactus** 03:12
Yeah, I totally get that.  The problem is that the current proposal may not implement enough to get core devs excited enough about it to want to implement it.

**samwilsn** 03:20
We have the EIPs up for `IS_STATIC` (enables `STATICCALL` into AA contracts) and `SET_INDESTRUCTIBLE` (enables `DELEGATECALL` out of AA contracts.)

Is a sponsored transactions EIP on top of EIP-2938 where we want to go next?

**sky.cactus** 03:47
For AA to win my vote (over Rich Transactions) I would like to see/understand a clear path to:
1. Inability for contracts to discriminate on AA vs EOA (this sounds like it is political rather than technical)
2. Support for stealth sponsored transactions (someone else pays for gas, but ORIGIN/CALLER is AA account).
3. Ability to do external static calls before `PAYGAS` (sounds like this is already partially solved, I need to look into the solution still)
4. Maybe more I can't think of at the moment.  😬

**.vbuterin** 05:11
> 1. Inability for contracts to discriminate on AA vs EOA (this sounds like it is political rather than technical)

**.vbuterin** 05:12
I think making EOA-only contract *by default* accept AAs could solve ~75% of this; at least prevent the current problem where there's already-existing applications that won't accept AAs

**.vbuterin** 05:12
> 3. Ability to do external static calls before PAYGAS (sounds like this is already partially solved, I need to look into the solution still)

**.vbuterin** 05:13
this is definitely a tougher one. The thing that's partially solved is the ability for external contracts to call _into_ an AA contract. What you're asking for seems to be an AA contract being able to call an _external_ contract before PAYGAS, which is tougher

**.vbuterin** 05:13
(what is your usecase for that btw? Is it just libraries, or something else too?)

**sky.cactus** 05:17
> I think making EOA-only contract *by default* accept AAs could solve ~75% of this; at least prevent the current problem where there's already-existing applications that won't accept AAs
<@!273808422753796097> What do you mean by this?

**sky.cactus** 05:17
You mean making it so new accounts are all AA unless you go way out of your way to make not-EOA?

**.vbuterin** 05:17
Oh I mean the ORIGIN = target change for example

**.vbuterin** 05:17
(which I think you proposed above)

**.vbuterin** 05:17
That would make _existing_ EOA checks accept AAs

**.vbuterin** 05:18
But you would still be able to check for EOA-ness by checking `extcodesize(caller) == 0`

**sky.cactus** 05:18
Eh, I think as long as it is possible to discriminate people *will* discriminate.

**sky.cactus** 05:18
> But you would still be able to check for EOA-ness by checking `extcodesize(caller) == 0`
Bleh.

**.vbuterin** 05:19
One fun thing we could do is force-convert all the EOAs into AA contracts which have a "change my own key" function

**sky.cactus** 05:19
Can we do that live?

**.vbuterin** 05:19
So users would have to jump through hoops to prove their account's nontransferability

**.vbuterin** 05:19
sure why not

**.vbuterin** 05:19
One poke at a time, like the state clearing in 2016

**sky.cactus** 05:21
We would need legacy transactions to still work with the AA accounts I think.

**sky.cactus** 05:21
Else pre-signed transactions from a while back would cease to work.

**sky.cactus** 05:22
What is the legitimate (non-discriminatory) use case for extcodesize?

**.vbuterin** 05:32
> What is the legitimate (non-discriminatory) use case for extcodesize?

**.vbuterin** 05:33
Solidity uses it to check to verify that what you're calling actually is a contract, I think?

**sky.cactus** 05:38
I like the idea of converting everyone's account to AA automatically and removing the ability to have non-AA accounts.

**sky.cactus** 05:38
Then I would be fine with ORIGIN being `0xffff...` as there would be nothing to discriminate on.

**sky.cactus** 05:39
In full AA, is there a legitimate use case for legacy EOA support?  Is it possible to make it so transactions signed and saved a year ago will continue to work with an account that was migrated to AA?

**sky.cactus** 05:39
Perhaps something that will convert legacy transactions to an AA transaction under the assumption that they are using the default AA contract (that we auto-migrated everyone to).

**sky.cactus** 05:40
Is it possible to *change* the contract code for an AA account?  Or is the code at it permanent?

**sky.cactus** 05:54
Hmm, everyone being migrated to AA *would* break some contracts.  There are some standards out there for tokens that support both EOA and contract, and the behavior is different.  I believe this is fine, but only if we allow users to *change* their AA contract code.  That way, a user could add support for certain callbacks later (like checking to see if a particular contract supports X).

**samwilsn** 06:22
How much trouble would we cause if, for AA transactions, the ext code family of opcodes, pointed at the AA contract, return what they would for an EOA?

**.vbuterin** 06:23
then we would need to have an explicit AA contract type

**.vbuterin** 06:23
which we currently do not

**samwilsn** 14:24
<@!273808422753796097> Why would we need to know if the contract is AA? Return zero from `EXTCODESIZE` if `addr == tx.target`.


### 2020-09-25

**.vbuterin** 01:05
ah true

**.vbuterin** 01:06
that feels very very hacky

**samwilsn** 03:27
It's about as hacky as you can get! Just threw it out as an alternative to converting every EOA to an AA contract.


### 2020-09-28

**jc6763** 09:49
> Hey all,
> 
> I saw the AMA that the ETH2 team did on reddit last week, and thought it was a super informative update on ETH2.  Very useful for dispelling myths + articulating the designs of ETH2.
> 
> I'm wondering if this group would consider coming on the Gitcoin livestream sometime and doing a roundtable with a couple gitcoin community leaders who will be peppering in questions about your work.
> 
> In the past we've taken content like this and spliced it up into digestible youtube clips, which then were a pretty big hit on twitter/reddit - driving thousands of views.  Here is an example https://gitcoin.co/blog/eth-2-0-qa-with-key-developers/
> 
> I think its very important that the community is able to understand the design, implementation, and importance of the future of ETH.  So we'd be happy to be of service by giving you a platform to talk about these things!
> 
> Time investment would be an hour per person, we'd need 3-4 of you to make the show work.  We typically do livestreams every Friday at 2pm EST.  
> Does any of the following work for you?
> - July 17
> - July 24
> - July 31
> - August 7
Hi Quilt and all, <@378595508748550145>  has offered Fri Oct 9 at 2pm Eastern. How does that sound?  (Invite could be about “call for dapp, core, infra/exchange devs to learn about Account Abstraction and provide feedback on eip 2938”)

**samwilsn** 14:21
Oct 7 is a Wednesday, isn't it? Just wanted to check that.


### 2020-09-29

**jc6763** 01:15
> Oct 7 is a Wednesday, isn't it? Just wanted to check that.
<@689161464829050960>  sorry i meant oct 9

**samwilsn** 01:57
<@527027407228502037> Works for me I think!

**owocki** 02:59
Will pencil you in for Oct 9th at 12pm MST.  does that work?

if so can u all DM me your emails for an invite?


### 2020-09-30

**owocki** 13:15
ok, sent an invite to <@!527027407228502037> and <@!689161464829050960>

**owocki** 13:15
<@!386690701343326219> whats your email? also happy "post-consensys" day?  i see ur deactivated there 🙂

**owocki** 13:16
also - how can i promote the shit out of Quilt ? yall have a website or any marketing collateral i can use to promote this?


### 2020-10-05

**owocki** 02:51
ok gents, we down to do Oct 9th at 12pm MST?  i sent invites to everyone i know who can join!

**lightclient** 14:57
Works for me. <@689161464829050960> <@415548822983278593> that date still okay?

**samwilsn** 15:00
Yep!

**ansgar.eth** 15:01
Ah sorry. Works for me as well.

**ansgar.eth** 15:02
> also - how can i promote the shit out of Quilt ? yall have a website or any marketing collateral i can use to promote this?
I unfortunately don't really think so. Our only public interactions tend to be our writeups and github presence...

**owocki** 15:28
okie dokie; thx yall

**owocki** 15:29
pls DM me any other emails to add to invite on friday


### 2020-10-06

**_drinkcoffee** 06:35
Account Abstraction: <@!273808422753796097>  will give a talk at the Ethereum Engineering Group Meet-up on Wednesday October 14 at 12:30pm (Brisbane, Australia time zone - this will be Tuesday October 13 if you live in Europe / Americas). To register: https://www.meetup.com/ethereum-engineering/events/273374927/

**owocki** 18:57
> pls DM me any other emails to add to invite on friday
<@!378595508748550145> just sent out a fresh invite

**samwilsn** 21:58
Thanks!


### 2020-10-08

**samwilsn** 16:55
So the focus for tomorrow's call is mostly on L2? Should we still have our AA slidedeck ready?

**samwilsn** 16:55
<@!378595508748550145> ^^

**owocki** 17:14
<@!689161464829050960> its gonna be on the rollup centric roadmap that vitalik share on ethresarch + ETH2

**owocki** 17:15
would love to do another one on account abstraction tho sometime; if ud come back another week in october?

**ansgar.eth** 17:16
I think we would be okay with that. Seems like rollups really is a hot topic right now, so probably a sensible pivot for tomorrow.

**ansgar.eth** 17:19
Does it still make sense for us to join the call tomorrow then? I guess we could briefly talk about how future advanced mainnet features like AA would fit into the L2 vision (does it still make sense to bring those to mainnet?)... Or should we just say we completely move it and leave you to the rollup people tomorrow? 😉


### 2020-10-09

**owocki** 13:41
<@!415548822983278593> id defer to you (fridays calls can be a fun hangout too 😛 ) but if you decide to just do next week thats fine by me too

**owocki** 14:44
i ended up pushing bc of timezone issues. sorry for the whiplash everone

**lightclient** 15:02
<@!378595508748550145> no gitcoin call today?

**owocki** 15:40
<@!543900561460822016> i pushed it due to timezone issues :/

**owocki** 15:40
sorry for the whiplash!

**lightclient** 15:44
to clarify, you pushed to different date though not different time

**owocki** 18:31
Different time and different date. Did you get the new invite?

**owocki** 18:31
It’s on Tuesday, 3 hours earlier

**lightclient** 19:00
okay yes, see the invite now thx


### 2020-10-12

**owocki** 14:12
hey all; the new invite is out. its for 24 hours and 45 minutes from now https://bits.owocki.com/8LurPAW5

**owocki** 14:12
hopefully i got everyones emails; but if not let me know and ill add you


### 2020-10-13

**owocki** 13:45
hey all  - this is in 75 minutes. hope to see you all there

**owocki** 15:06
We are live!  Join us => https://www.youtube.com/watch?v=UV9rNKExjn0&feature=youtu.be

**owocki** 17:05
thanks for coming all 🙂 it was fun. well distribute the marketing collateral coming out of it (mostly a youtube playlist with bite size chunks) tomorrow

**samwilsn** 18:53
Just published our thoughts on where account abstraction can go after EIP-2938: https://hackmd.io/@SamWilsn/S1UQDOzBv


### 2020-10-14

**sky.cactus** 02:48
I think I'm misunderstanding `RESERVE_GAS`.  If I have 10000 AA contracts that all do a `STATICCALL` into some contract `0xbaadf00d...` and read a variable (prior to `PAYGAS`), someone can set that variable such that all 10000 of those AA contracts are invalidated with a single external call.  How would you determine how much `RESERVE_GAS` is needed (in this case, we need to ensure it is 10,000 * minimum)?

**samwilsn** 03:15
`RESERVE_GAS` is for the other way around, when a non-AA transaction writes into an AA contract.

**samwilsn** 03:17
<@!301186049323958275> I updated the wording to make that more clear; thanks!

**sky.cactus** 03:20
<@!689161464829050960> With AA contracts able to do `STATIC_CALL` prior to `PAYGAS` though, you don't have to touch the AA contract in order to invalidate it.

**samwilsn** 03:23
AA contracts would still only be able to `DELEGATECALL` out. The changes here only permit static/limited non-static calls _into_ AA contracts.

**m.kalinin** 03:36
I am wondering how an ability to write to the state of target account in verification part of Tx can be used?

**sky.cactus** 03:37
Oh, so there is still no plan for allowing AA contracts to call out?

**samwilsn** 03:42
Not before `PAYGAS`, no

**samwilsn** 03:43
> I am wondering how an ability to write to the state of target account in verification part of Tx can be used?
<@!425572898787426305> Like an example use case? If your AA contract maintains a balance for each user, you could deduct gas price * gas limit before PAYGAS.

**m.kalinin** 03:45
You mean a fee for the verification part?

**m.kalinin** 03:47
oh, I see now, just a regular fee and do a refund at the end

**samwilsn** 03:47
Yep!

**m.kalinin** 03:47
that makes a lot of sense to me now, thx

**sky.cactus** 04:00
I think that my problem with AA may be that I keep thinking about it from the standpoint of being able to do a bunch of interesting stuff before PAYGAS.  Really, I should be thinking about them just as normal contract with likely a single owner where the contract can pay for gas.

**sky.cactus** 04:00
I think that leaves me in a place where the only real change I would like to see is some kind of support for sponsored transactions.

**samwilsn** 04:43
I don't think it's fair to say you can't do a bunch of interesting stuff before `PAYGAS`. Using zk proofs, multisig schemes, and all that are certainly interesting :P

All the restrictions are to ensure that once a transaction is valid, the only thing that can invalidate it is another transaction to the same contract.

**sky.cactus** 04:45
All of the things I think I have in my head for AA are really things that should happen *after* PAYGAS.

**sky.cactus** 04:45
The only requirement *prior* to PAYGAS is verifying that the transaction is valid *enough* to have the contract deduct gas fees.

**sky.cactus** 04:46
And in most cases that just means checking "is this data signed by a valid signer", which is unlikely to need to be looked up externally.

**owocki** 14:10
https://twitter.com/owocki/status/1316380501347762177

spliced up the videos from yesterday into bite sized chunks for yall 🙂

**samwilsn** 22:51
Recording of the Ethereum Engineering Group session on account abstraction: https://www.youtube.com/watch?v=_DUHTJEoaX0


### 2020-10-19

**hykeemwells4386** 10:12
The science of this venture  is amazing .


### 2020-10-21

**samwilsn** 02:21
Finally got around to drafting an EIP for sponsored transactions that works with AA: https://hackmd.io/@SamWilsn/rkmD5l8Pw

**samwilsn** 02:22
Pretty similar to the proposal anydot had posted back in July

**sky.cactus** 02:28
<@689161464829050960> Abstract should be a human readable version of the specification, with edge cases and minutia left out.  What you have in there right now is content more appropriate for the Motivation section.

**sky.cactus** 02:29
Also, your simple summary is too long.  Imagineemail subject line or the last row in a table, or a GitHub pull request title line.

**sky.cactus** 02:30
Think of the abstract like a gist of the specification.  It isn't fully detailed, but ideally someone reading it can quickly get an idea of what is involved and/or what the solution is.

**sky.cactus** 02:31
I bring this up because I'm currently trying to get the gist of the solution and failing, looks like I'll have to read and grok the full spec.  😢

**samwilsn** 02:33
I appreciate the feedback!

**sky.cactus** 02:33
I am a bit concerned that this solution will require maintaining transaction processing code in two places every time we change valid transactions (e.g., introduce new transaction types).

**sky.cactus** 02:34
Though, bsmaybe I'm thinking about this wrong...

**samwilsn** 02:34
I think this approach is more akin to a `CALL` than a transaction

**sky.cactus** 02:34
Yeah, I'm starting to get that...

**sky.cactus** 02:35
Basically just a CALL with a different msg.sender.

**samwilsn** 02:35
Yep!

**sky.cactus** 02:35
And the signature and nonce are present to ensure the sender allows it.

**samwilsn** 02:35
Exactly

**sky.cactus** 02:35
Why `gas_limit`?

**sky.cactus** 02:37
> A transaction package can only be invalidated if both the relayer and sponsee cooperate, which is nice for EOA sponsors, and necessary for AA contracts.
I think this is a bad thing, not a good thing.  I feel like end users **should** be able to cancel their transactions without needing agreement from a third party.

**samwilsn** 02:37
If the relayer is able to choose the gas limit, they could pick a tiny limit, causing the inner transaction to rollback. Essentially a relayer could DoS a sponsee.

**samwilsn** 02:39
So a well written relayer contract would allow users to cancel

**sky.cactus** 02:39
> Use sponsee nonce: the sponsee could attack the sponsor by submitting another transaction with a conflicting nonce at a higher gas price.
Can you describe the specific attack here in more detail?

**sky.cactus** 02:39
> So a well written relayer contract would allow users to cancel
<@689161464829050960> requires trust though I believe?

**samwilsn** 02:42
> Can you describe the specific attack here in more detail?
<@!301186049323958275> An attacker could frontrun a sponsored transaction, but only provide 2300ish gas. The sponsee's nonce would get bumped, and they'd have to resubmit their transaction.

**samwilsn** 02:43
It's from https://ethereum-magicians.org/t/eip-callwithsigner-as-a-potential-fix-for-the-msg-sender-problem/4340/3?u=samwilsn

**sky.cactus** 02:43
Why is that a problem?

**sky.cactus** 02:44
Is the concern that the sponsor will still have to pay for *some* gas?

**sky.cactus** 02:44
With AA, can we not verify the nonce is valid prior to PAYGAS?

**samwilsn** 02:44
It's not that the sponsor pays for gas, it's that the sponsor can censor a sponsee

**sky.cactus** 02:45
> The sponsee's nonce would get bumped
Perhaps I'm misunderstanding.  You are saying that someone *else* (besides the sponsee) can bump a sponsee nonce?

**sky.cactus** 02:49
Oh, I think we are talking about two different things.

**sky.cactus** 02:49
I'm convinced on min_gas_limit being necessary.

**sky.cactus** 02:50
I'm now talking only about the nonce issue.  If the sponsee provides and signs over a nonce (as part of the signed call details), what is the attack vector that creates?

**samwilsn** 02:56
> I'm now talking only about the nonce issue.  If the sponsee provides and signs over a nonce (as part of the signed call details), what is the attack vector that creates?
<@!301186049323958275> It's only an issue if the sponsee's transaction never completes, because of the gaslimit

**samwilsn** 02:57
Or do you mean why we have to use relayer-sponsee nonces, instead of just sponsee nonce?

**samwilsn** 03:04
Ah, yes, I think I see what you were asking now.

If an AA contract sponsors a transaction, it wants to be absolutely sure the transaction will succeed before committing to pay with `PAYGAS`. If a malicious sponsee is allowed to invalidate a transaction-like package, they could drain an AA contract with transactions that'll never be valid.

**sky.cactus** 03:28
If we can check the nonce validity prior to PAYGAS, then it seems like the sponsor can't be screwed out of their gas by front-running the sponsor with a nonce-burning transaction.  Also, I'm not terribly concerned about attacks where the attacker has to pay more in gas to burn the victim's gas than the victim has to pay, and it feels like we could ensure this is the case?

**sky.cactus** 03:28
<@!689161464829050960> Is there a reason we cannot validate the nonce prior to PAYGAS?

**sky.cactus** 03:30
Thinking more on this subject, it is very unfortunate that AA sponsors can only sponsor private-key signed transactions.  I kinda feel like we have failed to achieve AA if we still have restrictions like that.

**samwilsn** 03:31
> If we can check the nonce validity prior to PAYGAS, then it seems like the sponsor can't be screwed out of their gas by front-running the sponsor with a nonce-burning transaction. 
<@!301186049323958275> Allowing an AA contract to read another contract's nonce before `PAYGAS` is a whole can of worms with transaction propagation. You could stack a ton of pending transactions and invalidate them all with a cheap transaction from the sponsee account.

**samwilsn** 03:33
> Thinking more on this subject, it is very unfortunate that AA sponsors can only sponsor private-key signed transactions.  I kinda feel like we have failed to achieve AA if we still have restrictions like that.
<@!301186049323958275> If AA contracts don't need a signature to sponsor a transaction, couldn't they just steal every token from any account?

**sky.cactus** 03:34
I don't have a solution to the problem, just lamenting that this particular solution doesn't feel like it fits the AA ethos.

**samwilsn** 03:34
An AA smart contract wallet wouldn't need signatures, but to sponsor a transaction for an EOA, they absolutely need a signature

**sky.cactus** 03:34
Can we make it so only AA accounts can be sponsees?

**sky.cactus** 03:35
🤔

**samwilsn** 03:35
sponsees or sponsers?

**sky.cactus** 03:35
The argument here is that an AA account doesn't need a sponsor at all?

**samwilsn** 03:35
Correct

**sky.cactus** 03:35
That is, you can just call it and it can decide (based on call data) whether the transaction is valid or not.

**sky.cactus** 03:36
Wasn't there some rule against calling an AA account from another contract?

**sky.cactus** 03:36
Maybe that was in an older iteration?

**samwilsn** 03:38
Anyone can craft a transaction targetting an AA contract, and the AA contract decides validity. That is true for all versions.

Calls (`CALL` & `STATICCALL`) into an AA contract require a bit more work, and are only supported by the stuff in the "beyond eip-2938..." document.

**samwilsn** 03:38
Oh, lol, just saw your edit.

**sky.cactus** 03:39
Heh, sorry.  Realized my word choice was terrible the first time around.  🙂

**sky.cactus** 03:39
So to sponsor an AA's transaction, we would need "beyond 2938" stuff.

**samwilsn** 03:39
I haven't thought of any use cases for an AA contract being a sponsee. I've been focused on AA contracts as sponsors, since generally AA contracts will pay for their own transactions.

**samwilsn** 03:40
Why would you want to sponsor an AA contract?

**sky.cactus** 03:40
I actually care relatively little about supporting sponsorship of non-AA transactions in a post-AA world.

**sky.cactus** 03:40
AA contract only has tokens, no ETH.

**samwilsn** 03:41
How would you end up in that state?

**sky.cactus** 03:41
Or AA contract is redeeming a Tornado note as its first input and the user doesn't want to connect their accounts.

**sky.cactus** 03:41
Someone transfers some TOK to an AA account.

**sky.cactus** 03:42
🤔 Does deploying an AA account require gas?  Can that deployment not be sponsored?

**sky.cactus** 03:42
Presumably yes to the first (deploying an AA contract requires gas).

**samwilsn** 03:42
> Or AA contract is redeeming a Tornado note as its first input and the user doesn't want to connect their accounts.
<@!301186049323958275> I think, in this case, tornado would be the AA contract and would pay for the fees from the funds being claimed

**samwilsn** 03:42
Deploying an AA contract requires gas, because there's no difference between an AA contract and a non-AA contract, consensus-wise

**sky.cactus** 03:43
But anyone can pay *that* gas right?

**samwilsn** 03:43
But, for the same reason, the creation could be sponsored 😛

**samwilsn** 03:43
Yep!

**sky.cactus** 03:43
So lets say I want to set my grandma up with an AA account that holds DAI.  I don't want her to have to understand ETH.  I create the contract for her and deposit some DAI into it.  She now has an AA account with DAI in it and no ETH.

**samwilsn** 03:44
Ah, wait

**sky.cactus** 03:44
I want her to be able to transact, but I don't want to have to give her ETH to do so.

**sky.cactus** 03:44
Assume I am building tools for her to use (e.g., MetaMask like thing).

**sky.cactus** 03:45
But I don't want her to have to trust me, or me to trust her, because I don't want to have to interact with her every time she transacts.  I want to help get her setup and then be able to walk away.

**samwilsn** 03:45
So you wouldn't set your grandma up with an AA contract. You'd set her up with an EOA, and that EOA would hold Dai.

Then, some general AA contract would exist that would sponsor transactions given Dai.

**sky.cactus** 03:45
> So you wouldn't set your grandma up with an AA contract. You'd set her up with an EOA, and that EOA would hold Dai.
This feels like a failure of AA?

**sky.cactus** 03:46
I thought the whole idea with AA was that we can move away from EOAs?

**sky.cactus** 03:46
Like what if I want to set her up with a BLS signature instead of an ECDSA signature (for reasons)?

**samwilsn** 03:47
Hm, that's a good point.

**samwilsn** 03:47
So you'd want a BLS signature based AA contract to hold no ETH, to be sponsored by another AA contract that handles Dai<->ETH conversions?

**samwilsn** 03:48
Or rather you'd like a system that can support that construction.

**sky.cactus** 03:48
Yeah.

**sky.cactus** 03:49
The ability for an AA account (which may utilize any validation technique including BLS, multisig, etc.) to be able to be sponsored so that gas payments can be come from somewhere else (be it secondary gas sponsorship networks or whatever).

**samwilsn** 03:50
Well you could get _close_ to that by adding different signature options for the precompile... but it isn't full account abstraction plus full sender abstraction.

**samwilsn** 03:52
Soooo.... technically with the way EIP-2938 (and even with all of its extensions), it's _really_ difficult to use Dai to pay for transactions.

You have to deposit your Dai into the AA contract (because the contract can't read external state before `PAYGAS`), and then you need some sort of conservative price oracle... it gets pretty messy.

**sky.cactus** 03:53
Just as a refresher, the two wins we want from AA are the following right?
1. Gas paid by contract.
2. Expanded signing options.

**samwilsn** 03:53
Yep

**sky.cactus** 03:53
And ideally have those two features work with all of the other things we have/want.

**sky.cactus** 03:53
(like sponsorship, 1559, etc.)

**samwilsn** 03:53
Agreed

**sky.cactus** 03:54
For some reason, my brain really is struggling to keep properly scoped/focused when talking about AA.  😢

**sky.cactus** 03:54
I find my brain constantly leading me down incorrect paths where I think AA contracts are more than they are designed to be.

**sky.cactus** 03:55
I *think* the "AA account with only DAI still makes sense in an AA world, but maybe not?

**samwilsn** 03:55
There's a lot they _could_ be, but because of various constraints, EIP-2938 _isn't_.

**samwilsn** 03:55
That scenario totally makes sense!

**samwilsn** 03:56
Why couldn't you have a smart contract wallet that only holds Dai, and uses a relayer to pay gas?

**sky.cactus** 04:00
If my grandma has the DAI holding contract, how would she do stuff like use a dapp where the calls have `msg.sender` as her DAI holding AA account?

**sky.cactus** 04:00
FWIW, meta transactions try to solve this at layer 2 today but we are realizing that it is kind of hell for UX, which is why we want a layer 1 solution for sponsorship.

**sky.cactus** 04:00
So it is *possible* to do all that without layer 1 sponsorship, the question is how do we achieve it via layer 1 sponsorship?

**samwilsn** 04:13
You've convinced me that one missing piece is having an AA contract as a sponsee. I don't know exactly how necessary that piece is, but the hole certainly exists.

I'm going to have to think about this some more and get back to you!

My thoughts so far are that with EIP-2938 and this sponsored transaction precompile, your grandma could keep the Dai in an AA exchange/relayer contract and have `msg.sender` be an EOA **or** keep some ETH with her Dai in an AA smart contract wallet, but not both.


### 2020-10-22

**samwilsn** 17:52
After some discussion with <@!415548822983278593>, you can support grandma having an AA smart contract wallet which holds Dai and no ETH!

Grandma signs sub-TX
Grandma sends AA TX targetting AA relayer to transfer Dai to relayer
Relayer does the exchange
Relayer calls into Grandma's wallet, passing signed sub-TX
Grandma's wallet performs sub-TX


### 2020-10-23

**sky.cactus** 01:59
<@689161464829050960>  What is step 2 there?

**sky.cactus** 02:02
Grandma's wallet would have a contract caller entry point that looks like the AA entry point but without PAYGAS?

**samwilsn** 02:07
Yeah, it'd have an entry point for AA transactions that calls `PAYGAS` and an entry point for normal calls that uses `COMMIT_GAS`. Both could verify a BLS signature or whatever else you want.

**sky.cactus** 02:11
What is commit gas again?

**.vbuterin** 02:11
Guarantee that you will spend at least N gas within that call context

**sky.cactus** 02:12
Why is that necessary here?

**sky.cactus** 02:13
In this specific context I mean.

**.vbuterin** 02:13
To maintain the invariant that there's a lower bound on the cost of changing the state of an account that's an AA target

**sky.cactus** 02:13
Oh, right.  Since you'll be calling into an AA contract, you have to commit to a certain amount of gas used so it is costly to change state for that account.

**sky.cactus** 02:14
Is there any way to make it so AA contracts don't have to duplicate all of their entry points like that?

**sky.cactus** 02:15
It is mildly annoying that every AA contract will probably have two copies of every entry point, one for self pays gas and one for sponsor pays gas.

**sky.cactus** 02:16
The validation code for both will be the same, and the execution code too.

**samwilsn** 02:21
That could be a calling convention that solidity takes care of

**sky.cactus** 02:25
Where Solidity would duplicate the functions for you?

**samwilsn** 04:09
Solidity wouldn't duplicate the functions, not really. It would set up the environment so that the calldata is in the same place for AA transactions and external calls before passing control to the validation function.

**sky.cactus** 04:11
And the code would branch on whether or not this was the first call frame in a transaction?

**sky.cactus** 04:11
Or would you still need two different entrypoints?

**samwilsn** 04:14
Ah, like whether or not it would call `PAYGAS`?

**samwilsn** 04:15
That would certainly be tricky, since you have different revert behaviour depending on what context you're in.

**samwilsn** 04:15
You can always tell, by checking `tx.origin`, but it'll take some thought to make it ergonomic in solidity.

**sky.cactus** 04:16
IIUC, the gist here is that if Grandma wants to submit a transaction they would sign a transaction that does multiple operations in a row, where the first operation is the transaction Grandma actually wants to do and the second operation is to pay the relayer (msg.sender)?

**samwilsn** 04:17
She'd sign a sub-transaction that actually does the work, and the main transaction would pay the relayer.

**sky.cactus** 04:18
For a simple dapp, the transaction may be `kitty.buy()`, and the wallet would turn that into a 2-part execution transaction that does `kitty.buy()` followed by `token.transfer(msg.sender, gasFeeInToken)`

**samwilsn** 04:18
Yeah, something like that

**sky.cactus** 04:18
And what do you mean by "sub transaction"?

**sky.cactus** 04:18
I was imagining a single signed transaction that executes two CALLs internally.

**samwilsn** 04:23
Yeah, you'd have one EIP-2938 transaction with two signed packages inside:

1) Deduct some amount of Dai from grandma, so the relayer can convert it into ETH.
2) Whatever action grandma wants her wallet to perform.

**samwilsn** 04:24
The relayer would check (1), exchange the Dai, then `CALL` into grandma's wallet with (2)

**samwilsn** 04:25
It's important to note that grandma's Dai has to actually be owned by the relayer

**sky.cactus** 04:25
What prevents the relayer from only executing (1)?

**samwilsn** 04:26
Auditing the contract, I suppose.

**sky.cactus** 04:26
Wait, why would Grandma's DAI need to be owned by the relayer?

**samwilsn** 04:26
To comply with the rules for the transaction propagation

**samwilsn** 04:26
No external state.

**sky.cactus** 04:26
The whole idea here is to make it so Grandma's account has DAI in it, not that she has rights to someone else's DAI.  Without that, all tools would show Grandma as having no DAI.

**sky.cactus** 04:27
And we want Grandama's account to work with tools (e.g., show token balances correctly).

**samwilsn** 04:29
Tools will need to be updated, for sure.

**samwilsn** 04:30
You can't really get around needing the ETH to pay for gas when you call `PAYGAS`, and you can't do the exchange until after you `PAYGAS`.

**samwilsn** 04:31
Let me rephrase that. **I** can't think of a way around it at 12:30 am ;3

**samwilsn** 04:31
Someone else might be able to.

**samwilsn** 04:32
But EIP-2938+ does let you transact without ETH, if the infrastructure is in place.

**sky.cactus** 04:43
I think what we end up with is just layer 2 meta transactions again essentially, which is unfortunate.

**sky.cactus** 04:44
In this case, a contract (which may or may not be AA) can receive a signed multi-call and validate the signature then execute each part of the multicall in sequence.

**sky.cactus** 04:44
Where the signature may be BLS or m of n multisig or whatever.

**jc6763** 08:30
Today friday at 13:30 EDT <@689161464829050960> and <@415548822983278593> will be presenting developer’s guide to account abstraction https://ethglobal.online/future/

**trent_vanepps** 15:47
thanks for linking <@!527027407228502037> , was just coming to remind folks

**trent_vanepps** 15:47
hope to see people there!

**ansgar.eth** 18:14
I hope that was a somewhat useful overview of our current thinking on AA
You can find the slides at https://tinyurl.com/eth-global-aa

**djrtwo** 18:14
great talk!!

**ansgar.eth** 18:15
thanks!

**ansgar.eth** 18:16
I also very much recommend the talk Vitalik gave a week ago, that gives a bit more context for AA in general, where we today focussed on the specifics of the EIP
https://youtu.be/_DUHTJEoaX0

**.vbuterin** 23:31
BTW you can add two more use cases:

**.vbuterin** 23:31
* Merkle tree airdrops

**.vbuterin** 23:31
* Withdrawals from eth2


### 2020-10-26

**ansgar.eth** 12:47
Ah, interesting. So an airdrop contract with a merkle root of eligible accounts, that would pay for users to claim their airdrop if they can provide a corresponding inclusion proof? That's a nice example of the "dapps paying for eligible user interactions" pattern AA would enable natively...

**zkfloof** 15:56
Was UNI distribution a merkle tree airdrop?

**lightclient** 15:56
yes

**3esmit.stateofus.eth** 20:58
Status want's to implement support for their own wallet contracts. Account abstraction is something that could improve a lot what we can do right now. 
What are the current blockers preventing account abstraction? Maybe we can have a testnet implement an experimental fork for start experimenting some possible implementations? 

https://eips.ethereum.org/EIPS/eip-2474. 2474 would enable account abstraction be developed at EVM level,  because it allows contract calls to be included directly by the block creator, without a signed transaction, however this coinbase calls wold basically just lack msg.sender and gasPrice would be zero, so the contract could have it's own signing methods using multisig, ecrecover or even zk-proofs, transferring the duties of gas relayers directly to block creators. As a protocol change should be simple, and block creators would need to be able to estimate USD gains of executing certain coinbase calls.


### 2020-10-27

**samwilsn** 02:12
2474 is an interesting approach. Is there any reason you prefer it over 2938? Just the simplicity?

**3esmit.stateofus.eth** 11:11
I don't have a preference, anything that enables account abstraction I would be happy with, but 2474 I'm the author, so I am just defending it, basically yes, over simplicity.

**lightclient** 12:21
if we accept the cost of verifying an ecdsa signature and a couple state look ups, is there an advantage of 2474 over just including a tx with gas price = 0?

**3esmit.stateofus.eth** 18:31
<@!543900561460822016> no, that's the only advantage at EVM perspective (i.e. ecrecover cost of wrapper tranasction with gas price 0). However the transaction pool/validation/replay also would have to be changed, making it possible for developers to create a contract that accepts to be called only by coinbase.  The changes in the transaction pool are better explained in this soft fork proposal (Gas Abstraction) https://github.com/ethereum/EIPs/blob/7dbd4d0e94f35826e6c6e2390715c4e62e614539/EIPS/eip-2473.md

**3esmit.stateofus.eth** 23:19
For 2938, I like this solution, and I am looking forwards it, if it gets implmented I will abandon EIP 2474 because `AA_TX_TYPE` is equivalent to Coinbase calls. I also like `PAYGAS` opcode, I wonder how that's going to fit on Solidity.

**3esmit.stateofus.eth** 23:33
When is the next HF? Will AA be ready to be implemented in this HF?

**timbeiko** 23:44
> When is the next HF? Will AA be ready to be implemented in this HF?
The next HF , Berlin, is 🔜 . We're pretty much at capacity for that one already, so AAs would be a candidate for the one after, likely Q2/Q3 next year.

**timbeiko** 23:45
On another note,  this maybe a dumb question, but one thing I don't understand about a lot of the AA use cases (e.g. a smart contract paying for its own gas) is how does the transaction get triggered? What "pings" the multisig to say "execute this", and how can that ping happen without gas?


### 2020-10-28

**sky.cactus** 02:35
<@552133098075193354> anyone can ping an AA contract to execute.

**sky.cactus** 02:35
If the AA determines that "ping" is valid, then the transaction will propagate, if not then it will get dropped.

**sky.cactus** 02:36
Just like how if you submit a transaction with an invalid secp256k1 signature right now it will get dropped.

**sky.cactus** 04:40
Are there any plans to turn *all* accounts into AA accounts?

**sky.cactus** 04:41
One of the nice things about Rich Transactions is that someone with an AA account can do transaction sequencing (approve then call in one transaction).  With AA, I think the person would need to first convert their account to AA, and then introduce a mechanism into their specific AA contract that supports sequencing (e.g., `executeSequence(address[], bytes4[], bytes[])`).

**sky.cactus** 04:42
This means that dapps are very unlikely to switch over to sequencing since the vast majority of existing accounts don't support sequencing natively, and we'll really only see bots leverage it.

**sky.cactus** 04:43
If AA forced all existing accounts over to AA with some standard contract that supports sequencing, then dapps could depend pretty strongly on that functionality and build around it, and signers could have integration with it (e.g., show sequence of calls being made in the transaction).

**sky.cactus** 04:43
If there is no plan for such a thing, then I think Rich Transactions still have a place side-by-side with AA, which is a bit unfortunate due to the functionality overlap that still exists.

**timbeiko** 13:44
> <@!552133098075193354> anyone can ping an AA contract to execute.
What is "anyone" (EOAs? Accounts?) and what does "ping" mean? For example, if I use AA-Tornado-Cash, who "pings it" to withdraw and what does that entail?

**lightclient** 13:58
<@!552133098075193354> it's the same as EOAs. If you want to "ping" the account to do something, you construct a transaction and share it with a node. That node validates it. For EOAs, this check is predefined -- ensure nonce is valid and balance is sufficient. For AA the check is arbitrary. One the node determines the tx is valid, it shares with the network. You can imagine AA works the exact same way as EOA txs, except when a node validates it, it reads the code from the contract to get the validation logic, rather than using the predefined setup.

**timbeiko** 13:59
TY this is exactly what I was looking for 🙂

**3esmit.stateofus.eth** 16:14
So gaspay is automatically called after the AA_TX finishes executing the call and the validation?

**3esmit.stateofus.eth** 16:15
What happens first, is the call or the validation?

**3esmit.stateofus.eth** 16:19
For example, if a call ends up causing a validator to have balance, it would be valid?
In EOAs, it has to contain some gas, because when it signs the transaction nodes check for validity against account.balance > gas.price * gas.limit. Is this check still valid for AA?

**samwilsn** 16:56
The contract itself needs to call `PAYGAS`, though solidity might hide the specifics. We haven't thought too much about how that'll look.

The "validation" and "execution" phases aren't part of the protocol really, they're just human names for the parts of execution that happns before `PAYGAS` and after `PAYGAS`, respectively.

**samwilsn** 16:57
The AA contract's balance is checked when `PAYGAS` is called.

**samwilsn** 16:58
If you want to do something fancy, like exchange a token for ETH to pay for gas, you have to get enough ETH to cover the entire gas limit, then refund at the end.

**3esmit.stateofus.eth** 17:16
So it looks like it can just convert to ETH (as in uniswap), but cant pay directly an ERC20... I would prefer that a block creator could accept directly other tokens

**samwilsn** 17:17
That would certainly be ideal, but I think that requires working out the specifics with miners

**3esmit.stateofus.eth** 17:17
I guess it would be just using gas price zero and giving a payment in a token to coinbase?

**samwilsn** 17:17
Yep

**3esmit.stateofus.eth** 17:19
Seems that this could be considered in the proposal, as this could be used to allow a block creator simply select what tokens they want to accept? 
Maybe it could be a option of the block creator, to or accept as ERC20 or convert it to ETH and receive in ETH

**3esmit.stateofus.eth** 17:22
Another thing to consider is that, paygas could, instead of sending ETH from one account to other, verify the delta of coinbase balance (since the start of the transcation), meaning that the gas could be paid from a regular value transfer.

**3esmit.stateofus.eth** 17:23
This could allow better optimization on how gas is paid, and also would allow to extend to support custom "delta coinbase balance" function, that check ERC20 instead of ETH.

**3esmit.stateofus.eth** 17:31
I am unsure what is better for interoperability, specially for low liquidity tokens, to be directly paid in ERC20 (with low chance of having miners), or having to find an order/pool to fulfill the exchange? 
For high liquidity tokens, I think that either would work fine, maybe directly ERC20 would work better, specially when a case where "user have DAI" and wants to pay gas, swaps to ETH, coinbase wants to keep DAI, swaps back to DAI.

**samwilsn** 18:05
Thinking about it a bit more, it isn't as simple as setting a zero gas price. Every node, not just miners, would have to decide whether to propagate a transaction to other nodes, based on what the coinbase receives. To figure out which transactions to evict when the mempool fills up, you'd need an ordering between transactions paying in different tokens... That seems pretty complex?

> Another thing to consider is that, paygas could, instead of sending ETH from one account to other [...]

`PAYGAS` just sets the gas price and limit. The rest of the fee payment machinery from normal transactions is still used.

Allowing subcalls to pay the coinbase (I assume that's what you mean?) would be neat, but as specified, AA contracts can't even call out to other contracts before `PAYGAS`.

**3esmit.stateofus.eth** 19:15
> AA contracts can't even call out to other contracts before PAYGAS.
Unless "Uniswap (or alike)" could use indestructible?

**samwilsn** 20:05
While indestructible allows delegate calls, any external state access runs the risk of a mempool wipe.

Imagine if there were thousands of AA transactions to different contracts that all get invalidated by a token price change.

**trent_vanepps** 20:11
here is the recording from <@!689161464829050960> and <@!415548822983278593>'s talk last friday!

https://www.youtube.com/watch?v=tKPo-Y74ces


### 2020-10-29

**m.kalinin** 09:21
great talk guys! 👍


### 2020-11-13

**owocki** 15:51
excited for this today <@!689161464829050960> <@!145608803394650112> https://twitter.com/owocki/status/1327277553460002816

**samwilsn** 15:52
That's <@!415548822983278593> I think

**owocki** 19:09
https://twitter.com/gitcoin/status/1327326761948831750

we are live!


### 2020-11-16

**poojaranjan** 19:45
A *Peep an EIP* episode on EIP-2938: Account Abstraction with <@!689161464829050960> & <@!415548822983278593>  https://youtu.be/HvZd6z2YdZs


### 2020-11-19

**samwilsn** 16:45
@here

🅰️🅰️  Community Call Tomorrow 📣 🌟 

**November 20th @ Noon ET // 17:00 UTC**

Details: https://medium.com/ethereum-cat-herders/account-abstraction-community-call-4744ff0f56d9

Livestream link: https://www.youtube.com/watch?v=0hAIjLFe38Y

Curious about AA? Building something that might use AA? Despise AA with every fibre of your being? Join us for our first community call and let us know!


### 2020-11-20

**poojaranjan** 16:33
AA community call in less than 30 mins. Livestream link: https://www.youtube.com/watch?v=0hAIjLFe38Y

**poojaranjan** 16:37
For those who would like to join the zoom meeting

**poojaranjan** 16:37
Join Zoom Meeting
https://us02web.zoom.us/j/89132312275?pwd=aTA1ZlUrelhoOEhuVlFTTWdLVnhKUT09

Meeting ID: 891 3231 2275
Passcode: 342464


### 2020-11-21

**sky.cactus** 08:04
Can someone working on Account Abstraction keep track of a list of what AA *cannot* solve and/or what its limits are?

**sky.cactus** 08:05
Also, isn't there a newer writeup than what is pinned to this channel?

**lightclient** 08:10
here is a post <@!689161464829050960> recently wrote: https://hackmd.io/@SamWilsn/S1UQDOzBv

**sky.cactus** 08:44
Things I want, not sure which are solved by AA and which are not:
**Contract pays gas**.  Contract wallet that doesn't require signer have gas money.
**Sponsored Transactions**.  Totally unrelated address pays for gas than is `CALLER`.  `CALLER` can be a contract wallet
**Multi-action transactions**.  Example: Approve then Call atomically, both with `msg.sender` of owner.
**EOA == Contract**.  `isHuman` and `isContract` should not be possible.  Contracts should not be able to discriminate against people securing their assets smartly!
**Arbitrary Executions**.  A contract wallet should be able to do arbitrary things, not only what it was programmed to do (e.g., caller passes an array of contracts and calldatas to call in order).
**Third Party Callers**. A contract wallet should be able to receive incoming calls from other contracts.
**Account Storage**. A contract wallet should be able to store data, and that data should be publicly visible.

**sky.cactus** 09:07
Could a contract have two different types of storage slots, one that has no limits, but cannot be referenced prior to PAYGAS, and another that can be referenced prior to PAYGAS, but is limited in the ways currently proposed?

**sky.cactus** 09:08
I am thinking of a multisig, where you probably aren't wanting to allow write operations to the signer list from random callers, but your multisig may want to have some additional features where it makes sense for third parties to be able to update state (like maybe it has a message box where people can leave the multisig a message).


### 2020-11-23

**samwilsn** 17:56
> Contract pays gas.  Contract wallet that doesn't require signer have gas money.

✅  Base EIP-2938 supports this.

> Sponsored Transactions.  Totally unrelated address pays for gas than is CALLER.  CALLER can be a contract wallet

✅  EIP-3074 handles this and works with AA

> Multi-action transactions.  Example: Approve then Call atomically, both with msg.sender of owner.

✅  Base EIP-2938 supports this.

> EOA == Contract.  isHuman and isContract should not be possible.  Contracts should not be able to discriminate against people securing their assets smartly!

❌ `EXTCODESIZE` makes this impossible without some sweeping changes.

> Arbitrary Executions.  A contract wallet should be able to do arbitrary things, not only what it was programmed to do (e.g., caller passes an array of contracts and calldatas to call in order).

✅  Base EIP-2938 supports this

> Third Party Callers. A contract wallet should be able to receive incoming calls from other contracts.

✅  Supported with `COMMIT_GAS`: https://hackmd.io/@SamWilsn/S1UQDOzBv#Read-write-Calls

> Account Storage. A contract wallet should be able to store data, and that data should be publicly visible.(edited)

✅  Supported with base EIP-2938

**samwilsn** 17:58
Accessing your own state is always allowed before `PAYGAS`, and the contract can choose what limits to apply, just like a regular contract.

**sky.cactus** 18:07
If all EOAs were converted to AA accounts, wouldn't that break extcodesize?

**samwilsn** 18:08
Yep, though you could do an `EXTCODECOPY` and check it against some whitelist.

**sky.cactus** 18:11
I feel like as long as contracts can discriminate on human vs contract caller, they will discriminate.  And as long as contracts discriminate on that, people will not switch to using contract accounts.

**sky.cactus** 18:11
It is one of my fears with going down the AA path rather than something like rich transactions.

**samwilsn** 18:12
How often is `EXTCODECOPY` even used?

**sky.cactus** 18:12
For anything other than isHuman checks?

**samwilsn** 18:12
Yeah

**sky.cactus** 18:12
My guess is never, but I can't prove it.

**sky.cactus** 18:13
Oh, it is used by bots for gas savings.

**samwilsn** 18:13
Using a contract as a constant?

**sky.cactus** 18:13
It is cheaper to write contracts when storing large amounts of data.

**samwilsn** 18:13
lol!

**sky.cactus** 18:14
There are good reasons though, and it isn't an exploit, even if it is dumb.

**sky.cactus** 18:14
Contracts are contiguous storage, while every 32 bytes in storage is a merkle node.

**samwilsn** 18:14
_Very_ expensive writes, and cheap reads

**sky.cactus** 18:14
Or something along those lines.

**sky.cactus** 18:15
Ah, is it expensive to write, cheap to read?

**samwilsn** 18:15
Yep

**samwilsn** 18:15
Makes sense

**samwilsn** 18:15
You'd need to do a self-destruct then deploy to write

**sky.cactus** 18:15
I'm not too worried about those people.

**samwilsn** 18:15
But `EXTCODECOPY` to read.

**samwilsn** 18:16
Maybe an EIP to remove them, or make them always return a zero length?

**sky.cactus** 18:16
I support pretty much all extreme measures to stop the isContract behavior.

**samwilsn** 18:16
That's about the only way to actually make isHuman checks impossible to implement.

**sky.cactus** 18:17
My concern is that if we implement AA without those extreme measures we may not reap the benefits of AA.

**samwilsn** 18:17
Ah, well... `tx.origin` will always be `ENTRY_POINT` I think?

**sky.cactus** 18:17
However, I also worry we won't be able to convince the core devs to implement extreme measures.

**samwilsn** 18:17
I'll have to check the EIP to be sure.

**sky.cactus** 18:17
I would rather tx.origin be the AA account, for basically the same reason.

**samwilsn** 18:18
> If ORIGIN (0x32) is invoked in any frame of execution of an AA transaction it must return AA_ENTRY_POINT.

**sky.cactus** 18:18
Yeah, I don't like that because it provides a discriminant.

**sky.cactus** 18:19
`require(tx.origin == msg.sender)`

**samwilsn** 18:20
Yep

**samwilsn** 18:20
I think it should return the target contract as well.


### 2020-12-05

**0xrajeev** 05:00
I recently wrote about AA here: https://our.status.im/account-abstraction-eip-2938/


### 2020-12-12

**howd2333** 17:14
EIP-1559 implementation pull request created.

https://github.com/ethereum/go-ethereum/pull/21971


### 2020-12-16

**sky.cactus** 08:50
Are there any solutions to contract owned anonymous transfers/transactions?

**sky.cactus** 08:50
Something where a contract wallet could have rights to something like a Tornado note, and whoever controls the contract can withdraw.

**sky.cactus** 08:52
As a user, one of the scariest parts of something like Tornado is that I cannot use something like Gnosis Social Recovery, Multisig, Recoverable Wallet, etc.  I have to secure all of my notes with no mechanism for recovery in the case of loss.

**sky.cactus** 09:02
Asking here because there didn't seem to be an obviously better channel and with account abstraction the hope is that everyone moves their funds to wallets with more enhanced security and recovery options.


### 2020-12-21

**samwilsn** 02:44
I'm not super familiar with tornado's innards, but I don't see why it would be a problem for a contract to control the withdrawals. Can they be claimed by arbitrary addresses?

**sky.cactus** 02:54
The problem I'm trying to solve for is note storage.

**sky.cactus** 02:55
Tornado can accept a deposit from a contract, and it can withdraw to a contract.  However, as part of the deposit process you receive a secret that you have to secure.

**sky.cactus** 02:57
The problem here is that the secret cannot be recovered in any way if lost, cannot be secured behind multiple keyholders, cannot be transferred, cannot be rolled, etc.  All of the things we like about contract wallets are unavailable to someone using something like Tornado or ZCash.


### 2020-12-23

**samwilsn** 16:09
Ah, I see. I feel like storing anything secret must be done off-chain?

**sky.cactus** 16:18
Generally yes.  The conclusion I came to was that there needs to be an anonymity system where the assets can be bound to a withdraw address at secret generation time.  That way, you don't have to be *quite* so careful with securing your secrets against theft.

**sky.cactus** 16:18
You can instead focus on securing them against loss, which is significantly easier when you don't have to worry as much about theft.

**sky.cactus** 16:18
That way you can set the withdraw address to a contract that has features like recovery, key rotation, spending limits, etc.

**sky.cactus** 16:18
(i.e., a contract)

**samwilsn** 16:20
Yeah, that makes sense. Is there a way to set a withdrawal address at deposit time that doesn't link the deposit and withdrawal addresses? Assuming tornado can do that safely, it would probably just work with AA natively.

**sky.cactus** 16:21
It is possible, but not currently built into Tornado.

**sky.cactus** 16:21
Maybe Tornado vNext or Aztec 2 will support something like that.

**samwilsn** 16:22
How would that work? My 10 seconds of thought was that once the withdrawal address claims the funds, you could iterate through the deposits and see which had the correct hash

**samwilsn** 16:22
But I assume there's some cryptocraphic tomfoolery that lets you hide it more completely?

**sky.cactus** 17:10
The withdraw address can be part of the data associated with the note as I understand it.

**sky.cactus** 17:11
A note is just "proof that I deposited X ETH".  You can attach other data to the note as well at note generation time, such as a valid withdraw address or something.


### 2021-02-26

**ciphergarden** 22:58
I am getting ready to play around with the AA sandbox but before I do I wanted to ask: do those of you who know far more about this than I do see any reason a contract wallet that supports nft ownership/transfers such as erc721 tokens couldn't be implemented using eip2938?
Thanks very much to those of you who have been working on this!

**samwilsn** 23:08
Fair warning, the AA sandbox is out of date with the spec. It's a reasonable approximation, but if you're planning a detailed exploration, let us know, and we can see about getting it to spec.

**samwilsn** 23:10
If I understand ERC-721, and there's a good chance I don't, the `onERC721Received` callback would make it impossible to use with `safeTransfer`, at least until some of the Beyond 2938 extensions are implemented.

**ciphergarden** 23:22
ok, thank you. I will just play around a bit first I think.

**ciphergarden** 23:31
not sure I understand. For my case, I think at a minimum the contract wallet would just need to implement the `onERC721Received` callback. a separate non AA contract will act as an operator and move the tokens between AA accounts based on some logic/predicates the operator implements.

**samwilsn** 23:34
Implementing `onERC721Received` is actually the issue. In plain EIP-2938, contracts cannot call into an AA contract.

**ciphergarden** 23:34
hmm, i see

**samwilsn** 23:35
Well, more specifically, the mandatory prefix for 2938 contracts will return immediately, and not include the special return value ERC-721 specifies.

**samwilsn** 23:36
https://hackmd.io/@SamWilsn/S1UQDOzBv#Read-write-Calls has a bit more detail on exactly what we'd need to enable that feature.

**ciphergarden** 23:47
ok, thank you


### 2021-02-27

**sky.cactus** 05:00
There is a very clear path to enabling this though, right?  It is just part of a separate EIP is all?

**samwilsn** 05:09
For some definition of clear, yes. We need a way to set a minimum amount of gas a call will use (`RESERVE_GAS`)

**sky.cactus** 05:30
Hmm, can you provide a definition of "clear" that doesn't apply?

**sky.cactus** 05:31
As always, my fear with AA is that phase 1 feels incomplete to the point of not being particularly useful at achieving the goals I want AA to be able to achieve, and while I'm a huge fan of an iterative release process I would like confidence that there is *definitely* a path to something useful.

**samwilsn** 05:58
I'm being fairly conservative. There is probably a clear path.

**samwilsn** 05:59
I think there's some underspecified bits (abusing the refund counter vs. making a reserve counter) but it should be doable.

**sky.cactus** 05:59
Refund counter is going away 🤞

**samwilsn** 06:00
Well it'd come back with a vengeance with the reserve counter 😛

**samwilsn** 06:00
Reserve counter is probably easier though.


### 2021-03-26

**wolflo_** 20:57
<@!689161464829050960> has a 3074 breakout channel popped up yet?

**timbeiko** 20:59
We are using <#718596092828057631> <@!593095168379453443>

**wolflo_** 20:59
Thanks!


### 2021-04-05

**tombrandstarkware** 13:07
Hi! What is the latest research on Account Abstraction? We are now considering including account abstraction in StarkNet and are looking for the best place to understand the most updated proposal for Ethereum

**lightclient** 13:08
Hi <@!529548692714422276>, the latest on account abstraction is EIP-2938

**lightclient** 13:09
also a lot of auxiliary docs/discussions in this thread: https://ethereum-magicians.org/t/eip-2938-account-abstraction/4630

**lightclient** 13:09
atm, it is not schedule for mainnet and I don't expect it to be seriously considered in the next 18 months

**tombrandstarkware** 13:12
Thanks 🙏  Why is it not considered currently?

**lightclient** 13:12
it's a very busy time to be adding things to ethereum 🙂 1559, merge, etc

**tombrandstarkware** 13:13
got it - is this a good place to post questions as we go deeper into the research?

**lightclient** 13:13
yes, please do

**tombrandstarkware** 13:16
What do you see as the biggest motivation for account abstraction in Ethereum?
I think it is easy to see why signature abstraction is a desired property, but the other use cases are still vague for mee

**lightclient** 13:17
permissionless innovation is desirable, there are lots of smart people out there who will take AA and do things we can't imagine

**tombrandstarkware** 13:18
This is indeed a good reason

**lightclient** 13:18
practically, AA can help reduce the amount of "failed" txs on-chain but that pass the protocol validity checks (e.g. failed uniswap tx)

**lightclient** 13:19
additionally, it can help remove intermediaries that forming around ethereum like tx relayers (this is particularly useful for privacy preserving applications like tornado cash)

**tombrandstarkware** 13:19
Could you elaborate on it - why is that?

**lightclient** 13:22
AA abstraction provides "validity abstraction" for txs - this means you can write arbitrary code to determine if a tx is valid, no longer relying only on sig + nonce + balance. This means an AA account could check that txs to it are "successful" on uniswap and if so consider them valid. Consider invalid in all other cases. If the tx is considered invalid by the AA contract the tx *cannot* be included in a block, it's equivalent to including a tx in a block without enough balance for gas - it makes the full block invalid

**tombrandstarkware** 13:25
I see.. so it allows a user to save gas (and Ethereum block space) by invalidating txs based on arbitrary logic.


### 2021-04-18

**sky.cactus** 04:51
Did you all intentionally let this go stale?  https://github.com/ethereum/EIPs/pull/3262

**samwilsn** 04:53
Not intentionally 😦

There were a couple issues with it that I apparently never commented on...


### 2021-06-09

**.vbuterin** 19:45
Hey all!

**.vbuterin** 19:45
I have a new account abstraction proposal:

**.vbuterin** 19:45
https://notes.ethereum.org/@vbuterin/alt_abstraction

**.vbuterin** 19:45
The key difference here is that this does NOT propose any changes to the existing ethereum consensus protocol

**.vbuterin** 19:46
Instead, it proposes the creation of a new alternate mempool that miners (or just flashbots relayers) could opt into

**.vbuterin** 19:46
Where that mempool, instead of propagating transactions, just propagates `UserOperation` objects that represent calls

**.vbuterin** 19:57
I feel like the template needs to be refined and improved a lot, but imo it doesn't have to be perfect; we could start just by whitelisting a few multisig and/or social recovery wallets


### 2021-06-10

**sky.cactus** 08:16
This *seems* like meta tranasctions at a glance?

**.vbuterin** 13:16
right, it's definitely in that area of design space

**.vbuterin** 13:16
I think one important idea is that we don't need one wrapper per metatransaction; we can just have one wrapper per block that contains _all_ the metatransactions


### 2021-06-11

**sky.cactus** 02:29
I think batching is is available in many metatransaction proposals.  It keeps causing us problems when we try to remove gas observability.


### 2021-07-07

**foxis86** 00:32
wouldn't be simpler approach to allow smart contract to pay gas fees on behalf of transaction sender (e.g. sponsor a tx) ? I think this creates more opportunities for other applications in addition to social recovery & multisig wallet


### 2021-07-14

**peter.davies** 08:55
Address space extension is going to break the ECRECOVER precompile to the point that we will need to introduce a ECRECOVER2 precompile. Do account abstraction people have any opinions about the future of ECRECOVER? I assume AA will break it again and it would be nice if we weren't forced to introduce a ECRECOVER3 precompile.

**peter.davies** 08:56
The ASE problem is we need to introduce an epoch number argument so the precompile knows which address to recover to.

**sky.cactus** 09:52
I think the persona idea could make it so we don't actually need to break ECRECOVER?

**peter.davies** 10:24
The problem is contracts need to be able to recover other people's signatures, regardless of whether their addresses are Legacy, Epoch 0, Epoch 1, etc...

**sky.cactus** 11:16
Yeah, you would just specify which persona you will recover to with the transaction.

**sky.cactus** 11:18
Ecrecover is provided a signature, and the transaction is bundled with a signed bit of data that says "when ecrecover recovers my public key, have it return this one of my addresses".


### 2021-08-11

**li6526** 10:49
Hey all, just a general Qs and apologies if this has been discussed ad infinitum before but I couldn't see much using the search tool ... why for EIP-1559 is there a requirement that the base fee has to come from msg.sender ? Couldn't we just get rid of that condition and make it such that there needs to be some tx that burns the required amount of ETH but not necessarily make it come from the sum of all the burned eth from each tx in the block?

**li6526** 10:49
This would allow for account abstraction post EIP1559 again in an easy way and i'm not sure what issues re: eip1559 this would introduce?


### 2021-10-25

**sky.cactus** 06:42
<#692078615269212180>


### 2021-11-18

**perama** 20:52
If anyone is interested, there is currently an effort to outline the standards of practice for signing by wallets for abstract accounts. Specifically on StarkNet L2, which has native account abstraction. 

https://github.com/argentlabs/argent-x/discussions/14


### 2021-12-22

**.vbuterin** 23:38
Isn't this what https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1271.md is for?


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>

