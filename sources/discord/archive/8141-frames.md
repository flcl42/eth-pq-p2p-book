# #8141-frames

Eth R&D Discord, category: EIP-development. Source: github.com/ethereum/eth-rnd-archive.


### 2026-05-22

**sky.cactus** 09:12
Posting first message so the "New" indicator goes away (I believe it goes away sometime after the first message is posted).  😬


### 2026-05-27

**robocopsgonemad** 00:29
"new" indicator can only be banished by the posting of execution-spec tests


### 2026-06-01

**robocopsgonemad** 20:25
<@403707149043105803> did you ever elaborate more on the post-quantum designs that can be used with 8141? last i saw was a twitter post.

**_shemnon** 21:06
No (a) I've been pulled into government contracting with my daytime work 🤢 but the paychecks keep rolling and the health insurance is in force, so I got that going for me.
(b) for MAYO specifically, I was waiting first for the publication of the NIST "PQC on-ramp" round three results (two weeks ago) and now for the changes deadline before I start structuring a notional precompile and smart contract side, I also have some other day-job distractions.

But to manage expectations, MAYO, if it does get standardized, won't be standardized until 2029 or 2030 or so.  So adding an Ethereum mainnet precompile for it is a bad idea at the moment.

This, however, strengths my mental model for 8141 being the better solution. While MAYO may be wrong for mainnet, it may be perfect for an L2 or Alt-L1 that wants to expose it. But what about the smart contract address or the algorithm number registration that's essential to schemed or CATX transactions?  The only piece of code that needs to care about it is the smart contract code for the SCA address.  The wallet needs to know the signature format and the account address, but it doesn't need to care if it was deployed in a 0x840001 precompile address or in a hashed address.  

i.e. we don't need al algorithm registry if the smart contracts do the routing for us. They know what chain they are set on, and they know the quirks.  CELO's BLS contracts are a great example, they had early version in alternate addresses for years before mainnet finally shipped it.  The wallets don't care, the smart contract papers over the rough edges.

Eliminating the cross-chain algorithm registry table is what really caused me to flip on 8141.  The less required coordination, the better.


### 2026-06-02

**lightclient** 16:08
Btw I did move signatures to the outer of the transaction as you suggested. I think it is the right thing to do. We also discussed making them a sidecar so they are totally separate. I think we are open to that idea still, but it the benefits felt a little too abstract at this stage. I also worked on a mechanism to reference pubkeys from state and wrote a brief spec about it in the rationale (if we have a key type to use it with, happy to promote to actual spec or make needed changes) which was inspired by your MAYO post: https://eips.sh/eip/8141#public-key-aliases

**lightclient** 16:08
would be happy to hear any further feedback you have

**_shemnon** 17:46
I think we should consider having second and later sigs also sign over the prior signatures (I think I saw that in EIP-8175 from <@429719902363058177> ) - the premise being latter sigantures are dependant on who signed the first signatures, like a paymaster over a specific payor.

**lightclient** 17:48
is this different than the transaction sender signing over all sigs in the transaction? my worry of allowing other types of "second sigs" is that the required mallebility can create annoying issues for the user including tx hash changing and at worst, maybe griefing?

**_shemnon** 18:31
Sig malliability is a big concern for multiple sigs. Having the sig in position one sign the tx, the sign in position two sign the tx and the first sig, etc prevents swapping sigs as the hash being signed changes per position.  Otherwise if we just added a "payor" sig to existing TXes with the same hash and the sig in position two is the paymaster, then we could just swap sig one and sig two, or duplicate sig two into sig one, and the TX does stuff it was never intended to do.  Multiple sigs does require sone way to lock in context, and signing over prior sigs privides that.  But it also prevents parallel construction of auth.  Arguably a good thing.


### 2026-06-03

**lightclient** 17:18
Not sure if i fully grok this. The sig list as currently proposed allows a sig to either be 1) over the canonical sig hash of the tx or 2) over a specified message value. 

The entries in the signature list include signature metadata like who the expected signer is. So it isn't really possible to move the signature around. The canonical signature hash is defined as the serialized value of the tx, just with the actual type 1) sig bytes elided. So the address to recover is locked into a certain position and the type 1) sigs are over the type 2) sig data

**_shemnon** 21:23
This is because the frame tx does something important: it extracts no data from the sig other than the validity over the data. All prior tx formats extract the execution address and use that as data, for frames the relevant address is part of the tx body (which is essential for account abstraction, and separating the signatre algorithm from the address). i.e. each frame has an address and the EVM execution is from that TX provided address, whereas all others to date extract the address from pubkey extraction from the signature.  Change the signature you change the address in 0x02 TXes, not so with 8141.

So as long as this holds (tx sig only provides valid/invaid signal) the signature substitution attacks are mitigated. Signing over different values is defense in depth in this case, but still leaves open some validation griefing that can be done. i.e. if the mempool validates the sig against the hash w/o the because it recognizes the frame is a Falcon signature, and pubkey and sig are in the sig data already, it may pass the mempool but the EVM execution may reject it because the pubkey hash doesn't match or some other data dependant reason.  In this case frame sigs can be swapped or duplicated, get past the mempool, and fail in EVM evaluation. Making each frame position sign a different hash ends this griefing.

**_shemnon** 21:26
I've also flipped on addresses, I used to think they needed to be a hash of the pubkey, but full account abstraction needs to sever that tie too. It's a good place to start and is useful for counterfactual addresses, but there are other counterfactual methods that can ensure only a specific key can be used at an address, mostly involving the hash fed into the CREATE2 when the account is created is created. This is another advantage frame tx has over other proposals.


### 2026-06-30


### 2026-07-28

**gurukamath** 14:25
How does the frame transaction proposal interact with the state gas reservoir introduced in EIP-8037? I could not find any specification of this in the EIP text.

Are frame transactions mandated to have a zero reservoir? If not, how is the reservoir seeded and distributed among the frames?

**lightclient** 15:53
Yeah that's a good point, i need to specify this. I think the correct thing to do is to treat each frame separately with respect to the state gas? thoughts on that?

**lightclient** 16:05
cc <@1345762296873619456> <@&1498675099480363029>  how did y'all implement this?

**edgl_dev** 16:15
per frame is what we ended up doing in ethrex

**svlachakis** 16:37
Same as ethrex, per frame. Each frame runs as its own call with its own `gas_limit`, and the state reservoir just starts at zero for that frame. We don't seed a transaction-level reservoir or split one across frames, a frame's state gas simply comes out of its own `gas_limit`.

Only thing worth writing into the spec explicitly is that each frame's reservoir starts at zero and nothing is seeded or shared, that's the bit that's ambiguous today, so pinning it could keep implementations from drifting I think.


### 2026-07-29

**gurukamath** 06:55
Yup. This sounds reasonable to me


### 2026-08-04

**ankushindaniil** 14:42
<@119818938845495298> <@543900561460822016> any appetite for restarting the Native Account Abstraction call on a regular cadence? There has only been the one back in April.

There is enough implementation work across the proposals now that a standing slot would beat pulling it into ACD. I am happy to facilitate if you would rather not, or to share it.

Bi-weekly seems about right, but no strong opinion.

**lightclient** 14:42
yeah i think we're at the point where that would be useful

**wolovim** 14:55
@wolovim @lightclient any appetite


### 2026-08-05

**ankushindaniil** 12:14
Two EIP-8141 PRs are open and could use eyes from the authors 🙏 

https://github.com/ethereum/EIPs/pull/12091 writes down block inclusion, which the spec only implies today: a transaction reserves max_gas against the block limit, and inclusion eligibility is a property of payer, so it is only known after the validation prefix has run.

https://github.com/ethereum/EIPs/pull/12061 derives the JSON-RPC receipt status from the frame receipts, and https://github.com/ethereum/EIPs/pull/12066 bans SLOTNUM during prefix execution.

Also left a review on https://github.com/ethereum/EIPs/pull/12086, main point is that the new check is capped per transaction but not per block.


### 2026-08-06

**marchhill** 20:07
A couple more 8141 PRs, please review 🙏🏾  
Ban APPROVE in atomic batches https://github.com/ethereum/EIPs/pull/12109
Specify warm / cold addresses https://github.com/ethereum/EIPs/pull/12113


### 2026-08-07

**ankushindaniil** 18:04
Hey guys, could you review these PRs if you have a chance? 🙏 

https://github.com/ethereum/EIPs/pull/12121 links the first reference to each cited proposal
https://github.com/ethereum/EIPs/pull/12091 specifies block inclusion gating and the payer
https://github.com/ethereum/EIPs/pull/12066 bans SLOTNUM during validation prefix execution
https://github.com/ethereum/EIPs/pull/12061 notes that a frame receipt carries no transaction level fields
https://github.com/ethereum/EIPs/pull/12026 clarifies floor repricing and signature validation

Tests for the introspection instructions are open against the execution-specs prototype: https://github.com/SamWilsn/eth1.0-specs/pull/11. 

Receipt fields are also open in execution-apis: https://github.com/ethereum/execution-apis/pull/860


### 2026-08-09

**ankushindaniil** 10:12
One more since that list: https://github.com/ethereum/EIPs/pull/12131 specifies the RECENT_ROOT_CODE body


### 2026-08-11

**lightclient** 21:01
still seeking feedback on this one also: https://github.com/ethereum/EIPs/pull/12062


### 2026-08-12

**lightclient** 17:02
proposing to lump fee related attributes into "fees" list and gas limit attributes into "limits" list: https://github.com/ethereum/EIPs/pull/12062/changes/c658d4ec85aa749cbb699279b7a8ff3fd6abf0d5


### 2026-08-13

**gaxanh** 03:57
In my opinion, frames should be treated as first-class transactions and have their own gas limits, rather than sharing a single EIP-7825 limit for all of them.

**lightclient** 14:01
a primary goal of 7825 is to limit dos attacks. since a transaction is fully settled upon completion, there are many less knobs to turn to pull of a dos and you will likely need to pay dearly.

frames are not fully settled upon completion and future frames can cancel out storage usage (0 -> 1 -> 0 pattern) so it very much increases the surface area for dos. i think the only way we could support full 7825 limits per frame is to settle each frame after completion fully. but that remove the ability to handle batches nicely. so i think we should keep 7825 per-tx

**gaxanh** 16:15
I don't see any conflict here

EIP-8037 separated state gas into a distinct gas dimension; this dimension does not affect execution capacity—since state changes have long-term implications—and state gas is constrained solely by block size, regardless of the transaction mix.

I believe that frame completeness and atomicity can certainly be reconciled in this context. I recall a proposal to group atomic transactions together to enforce their collective completion; frames are essentially just another approach to this—they are clearly delineated to allow for static analysis as a complete transaction, so the execution behavior is effectively the same.

**lightclient** 22:02
explicit 2d gas merged: https://github.com/ethereum/EIPs/pull/12062

i think we want to target this for devnet-0?


### 2026-08-16

**kevaundray** 12:02
I saw that 7645 was PFId also in H*, has there been any thought around whether we want it with 8141?

Heres my understanding:

For sender frames/legacy txs, it seems that 8141 and 7645 take different stances:

- 8141 tries to be maximally compatibly with legacy transactions, so origin is the initial caller and does not change within nested calls, while caller is the immediate frame initiator
- 7645 as you know, makes origin == caller, so origin always returns the immediate caller of the evm call frame

If we were to want 7645, then 8141's semantics would likely change I believe, but as you know, this would be a breaking change for existing contracts that rely on this distinction between origin and caller to check if the caller is an EOA. I haven't checked to see what the blast radius of this is

**kevaundray** 12:04
I guess (as noted) default frames are already not backwards compatible in a similar sense, but less breaking; ie contracts that follow the usual EOA interpretation of origin may not work similarly since origin == caller == entrypoint at the top level call

**gaxanh** 16:40
This issue has been discussed since before the launch of EIP-7702, and we can now see its immediate impact. At the time, EIP-7645 was merely a step toward formally addressing existing technical debt within the protocol; the anticipated EVM-level effects are expected to automate all transaction types, not just frames.

**ankushindaniil** 21:09
Two small spec PRs up if anyone has a moment https://github.com/ethereum/EIPs/pull/12160 https://github.com/ethereum/EIPs/pull/12162


### 2026-08-17

**lightclient** 21:23
Okay I finally merged or replied to all open EIP prs for 8141 😅

**lightclient** 21:49
also pushed up this PR to remove the dynamic stack use in SIGPARAM: https://github.com/ethereum/EIPs/pull/12187


### 2026-08-18

**ivanlitteri** 17:31
Some updates on frames from our side:
- I fixed all the tests we were failing and pushed the fixes to `frames-devnet-0` 
- I put our implementation up-to-date with the spec (given the [recent additions to the  spec](https://discord.com/channels/595666850260713488/1504671062410137671/1539021848178860172)). No existing test failed, so I added some based on these new additions https://github.com/ethereum/execution-specs/pull/3393

**ivanlitteri** 17:46
cc <@830368514225340436>


### 2026-08-19

**gurukamath** 09:29
Thanks. Merged
I am working on the updating the spec implementation to the latest (2d gas, sigparam dynamic stack removal etc.) and adding a few more tests.
EELS PR and a new devnet 0 test fixture release coming soon

**ankushindaniil** 12:47
Hey, we also have a branch ready
<@830368514225340436> please let us know about updates 🙏

**gurukamath** 12:59
Have pushed the changes here https://github.com/ethereum/execution-specs/pull/3396

**ivanlitteri** 16:00
Opened a follow-up https://github.com/ethereum/execution-specs/pull/3398

**ivanlitteri** 20:49
Added a minor fix to the spec that the tests in 3396 are already taking into account https://github.com/ethereum/EIPs/pull/12209

**wolovim** 20:55
📢 friendly reminder that the breakout call resumes next tuesday. comment to add to the agenda: https://github.com/ethereum/pm/issues/2191


### 2026-08-20

**gurukamath** 09:27
I have created a couple of PRs to the spec. 
1. Just a fix for inconsistent wording (no-op for implementation in most cases) https://github.com/ethereum/EIPs/pull/12212
2. A slight behavior change for charging frame target access on first touch (needs implementation update) https://github.com/ethereum/EIPs/pull/12211


### 2026-08-25

**wolovim** 13:25
call at top of the hour: https://github.com/ethereum/pm/issues/2191

**wolovim** 16:59
Frame / Native AA #2


### 2026-08-26

**spencer_tb** 11:41
Are there any threads following the call yesterday?

**spencer_tb** 11:42
I see this movement on the EIPs repo:
- https://github.com/ethereum/EIPs/pull/12244
- https://github.com/ethereum/EIPs/pull/12240

**gurukamath** 12:06
🧪  `frames-devnet@v0.1.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-frames-devnet@v0.1.0

We are using this EELS branch for reference: [`devnets/frames/0`](https://github.com/ethereum/execution-specs/tree/devnets/frames/0)

PTAL at the release notes & the test [release tracker](https://github.com/ethereum/execution-specs/issues/3415) for the full scope.
Spec updates only, re-frozen at [`EIPs@3ceef8d`](https://github.com/ethereum/EIPs/blob/3ceef8d37092c5b13a614746dbce5b1fc3c2dfab/EIPS/eip-8141.md).

**New in v0.1.0:**
- EIP-8141: two-dimensional frame gas, `SIGDATACOPY`, and a relaxed banned-opcode list [EIPs#12062](https://github.com/ethereum/EIPs/pull/12062) & [EIPs#12187](https://github.com/ethereum/EIPs/pull/12187).
- EIP-8141: frame target access charged at frame entry [EIPs#12211](https://github.com/ethereum/EIPs/pull/12211).
- EIP-8141: precompiles dispatch in `VERIFY` frames [EIPs#12157](https://github.com/ethereum/EIPs/pull/12157).
- EIP-8141: approval scope statically banned on atomic batches [EIPs#12109](https://github.com/ethereum/EIPs/pull/12109).


### 2026-08-28

**donnoh** 08:48
would it be possible to allow emptying EOAs with no dust in the mempool? A has 1 eth and B has 0, A sends all to B and B pays for gas

**pintuuss** 08:50
Naa, not possible

**donnoh** 08:50
why?

**donnoh** 08:51
sounds easy to check statically no?

**pintuuss** 08:51
Because B has nothing in it

**donnoh** 08:51
after it receives funds it has them to pay for gas

**pintuuss** 08:52
Yeah

**lightclient** 13:32
i think you'd have to know exactly the amount gas the tx will spend to transfer the remaining amount to B

**sky.cactus** 13:48
https://discord.com/channels/595666850260713488/688075293562503241/1403015813363011686

**lightclient** 13:52
what is the reason it is hard to sweep accounts today? you don't know the exact price you'll be paying for gas? with 8141 is this solved since you can introspect from the smart account about the current gas price and available funds?

**sky.cactus** 13:53
The problem today is that at transaction construction time, you do not know how much gas will cost when your transaction is mined so you cannot set the `amount` field precisely.

**lightclient** 13:54
that makes sense

**sky.cactus** 13:54
I haven't been following 8141, so I'm not sure if it will solve this problem cleanly or not.  Will it allow sweeping with a single transaction and no overpayment?  Is there additional user friction (e.g., a signature as well as the transaction, needing a second account to pay for gas, etc.)?

**lightclient** 13:55
yeah i guess the issue is still the same since the delta between the effective gas price and the max price will still get returned to the account

**donnoh** 14:00
but if B pays then it is returned to B no? which is what we want

**donnoh** 14:01
the gas is one transfer

**donnoh** 14:02
main problem is that this ofc needs B's signature as well, so it's weaker than what <@301186049323958275> proposed here

**donnoh** 14:02
but main use case is to rotate keys

**sky.cactus** 14:03
I have often wanted to sweep an account to a donation address for a third party anonymously.  Especially after using a Tornado note and having leftover dust.  Anything that requires mutual agreement between sender and receiver would make that not an option.

**donnoh** 14:05
on another note (trying to move discussions here...), <@543900561460822016> what do you think about this: https://x.com/_chunter/status/2093249862393364738 ? i.e. that with 8130 it is possible to re-use existing smart contract accounts but not with 8141

**lightclient** 18:30
i think the 8141-style solution here would be an opcode SWEEP, which would be a special type of APPROVE that takes a destination address and sends all eth value of the approving account to _and_ sets the address for any gas overrage refunds to be that destination address

**sky.cactus** 18:32
Does that align with how execution clients do gas accounting?

**sky.cactus** 18:32
Do they first deduct gas, and then at the end of the transaction "refund" it, and it isn't too big of a change to redirect this refund (or perhaps already a planned change)?

**lightclient** 18:33
yeah we deduct the full gas limit at the beginning of tx. in 8141 there is a "payer" actor, so in the case of SWEEP we can just set payer to be the sweep account after the full account value is deducted from the real payer

**lightclient** 18:34
or we keep the "payer" account the same and add a "sweep" account which when set, receives the refund. that's probably a bit better since we can retain the real payer in the tx receipt

**lightclient** 18:34
either way, seems pretty simple

**donnoh** 18:39
i wrote a poc on how to bypass the timelock of a timelocked smart wallet with 8130 https://github.com/lucadonnoh/eip-8130-wallet-lock-poc

**sky.cactus** 19:14
Then you would have to deal with someone trying to sweep less ETH than gas cost?

**sky.cactus** 19:14
I guess some sort of check at the start to ensure `source.balance >= gasLimit * maxFeePerGas`, then transfer `source.balance` to `destination`, and the payer is `destination`?

**sky.cactus** 19:15
And this will somehow work out even if `destination.balance < gasLimit * maxFeePerGas`?

**lightclient** 19:18
what i'm thinking is suppose you want to sweep A -> B. first SWEEP would execute the APPROVE semantics, which deduct the gas payment from A. then it would sweep remaining funds in A to the destination account B and set "payer" or "sweep" to B. at the end of tx execution, remaining any overage would go to B

**lightclient** 19:19
so technically B is not the payer, which is why the "sweep" context variable is probably a better choice

**lightclient** 19:19
implementation diff is probably minimal


### 2026-08-31

**gurukamath** 10:09
A complete sweep of an account should be doable even today. If you set `tx.max_priority_fee_per_gas = tx.max_fee_per_gas`, the `effective_gas_price` will be exactly `tx.max_fee_per_gas` irrespective of the `base_fee_per_gas`. And since the exact gas required can be deterministic, we just need to set `tx.value` to  `balance - tx.gas_limit * tx.max_fee_per_gas`

Essentially, instead of settling the dust back to the sender, you give it out as a tip to the coinbase.

**sky.cactus** 10:10
Yes, it is possible, but it requires donating a bunch of money to proposer or running a specialized bot (with access to private key), and it breaks EIP-1559 pricing system (the user has to try to guess the gas price their transaction will land in, they cannot just sit it high and trust it'll land ASAP).

**donnoh** 22:01
8130 x 1271 vulnerability


### 2026-09-01

**wolovim** 12:22
frame / native AA #3 <t:1788271200:R>
https://github.com/ethereum/pm/issues/2206

**ivanlitteri** 13:39
https://x.com/ethrex_client/status/2094781529817768050?s=20

**wolovim** 17:01
Frame / Native AA #3


### 2026-09-03

**wolovim** 13:22
agenda for next week, when youre ready to add to it cc/ <@276430601085517835>, <@281967554572976128>, <@543900561460822016>

https://github.com/ethereum/pm/issues/2212

**gurukamath** 20:32
🧪  `frames-devnet@v0.2.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-frames-devnet@v0.2.0

We are using this EELS branch for reference: [`devnets/frames/0`](https://github.com/ethereum/execution-specs/tree/devnets/frames/0)

PTAL at the release notes & the test [release tracker](https://github.com/ethereum/execution-specs/issues/3521) for the full scope.
Spec update plus new coverage, re-frozen at [`EIPs@b75cbe6`](https://github.com/ethereum/EIPs/blob/b75cbe61150f09a44c38843be916417283d5b7bf/EIPS/eip-8141.md), rebased onto the current `forks/amsterdam`.

**New in v0.2.0:**
- Frame-transaction variants of the convertible legacy state tests: ~5.2k extra cases at `Bogota`, look for the `_frame_tx` fixture-format suffix.
- EIP-8141: block execution gas accounted before refunds per EIP-7778, payer and receipt stay post-refund [EIPs#12226](https://github.com/ethereum/EIPs/pull/12226).
- EIP-8141: redundant frame state-gas-limit check removed [EIPs#12276](https://github.com/ethereum/EIPs/pull/12276).
- EIP-8141: spent gas pinned across refill rollbacks (batch unroll & frame revert).


### 2026-09-04

**ivanlitteri** 02:57
I found that v8.1.4 and v0.2.0 disagree on some tests while bringing ethrex up to `tests-frames-devnet@v0.2.0`  opened a PR to port #3478 https://github.com/ethereum/execution-specs/pull/3523

**gurukamath** 17:13
Have tagged a new release for frames. The decision to update the EIP-8037 child frame reservoir semantics was made in ACDC yesterday and it was not included in the previous release. This does not affect the frames specific tests but does make everything fully consistent with the latest glamsterdam spec.

**gurukamath** 17:14
🧪  `frames-devnet@v0.3.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-frames-devnet@v0.3.0

We are using this EELS branch for reference: [`devnets/frames/0`](https://github.com/ethereum/execution-specs/tree/devnets/frames/0)

PTAL at the release notes & the test [release tracker](https://github.com/ethereum/execution-specs/issues/3532) for the full scope.
Mainline sync, EIP-8141 spec unchanged at [`EIPs@b75cbe6`](https://github.com/ethereum/EIPs/blob/b75cbe61150f09a44c38843be916417283d5b7bf/EIPS/eip-8141.md).

**New in v0.3.0:**
- EIP-8037: a successful child merge now repays spilled state gas from the reservoir, fixing `gas_left` after cross-frame refunds (#3478). **This is the change to re-run against.**
- EIP-8037: more cross-frame refund coverage; `CALL_VALUE` derived from `ACCOUNT_WRITE + CALL_STIPEND`.
- EIP-7778: block gas accounting and admission coverage across all transaction types.


### 2026-09-07

**ivanlitteri** 13:44
Hey! I opened https://github.com/ethereum/execution-specs/pull/3539 against `devnets/frames/0` to test fork-transition coverage for the EIP-8141 expiry verifier install


### 2026-09-08

**wolovim** 13:21
📢 frame breakout #4 <t:1788876000:R>
https://github.com/ethereum/pm/issues/2212

zoom:
https://ethereumfoundation.zoom.us/j/82474738131?pwd=GZPZ2YoOaPrLRuu4gArwtci5UqODub.1

**ivanlitteri** 16:26
Thanks Guru for the feedback! Already addressed it.

**wolovim** 17:30
Frame / Native AA #4


### 2026-09-09

**gurukamath** 08:45
Thanks for closing this test gap. Merged!


### 2026-09-13

**ankushindaniil** 09:05
https://github.com/ethereum/EIPs/pull/12328


### 2026-09-14

**milonite** 10:24
Not a technical question, but is the foundation working alongside wallets on this? To not risk the same fate as 7702

**wolovim** 13:04
gm native aa enjoyoors. no call tmrw; we're scaling the breakout call back down to bi-weekly. keep the async updates coming though, including frames-devnet-0 status 🫡

next call: https://github.com/ethereum/pm/issues/2221


### 2026-09-21

**coolbky5166** 08:20
<@276430601085517835> ?

**ankushindaniil** 08:24
I was trying to send a list of PRs and ask for a review ):

**wolovim** 16:45
frames breakout #5 tmrw ✨ 
seeded an agenda, but add a comment if you got somethin to cover


### 2026-09-22

**wolovim** 13:08
👉 call starts <t:1790085600:R>
zoom: https://ethereumfoundation.zoom.us/j/82474738131?pwd=GZPZ2YoOaPrLRuu4gArwtci5UqODub.1

some good feedback from <@168615819612389376> (viem maintainer) in case anyone has a few minutes to form any opinions ahead of the call:
> I won't be able to attend due to timezones, but my main feedback as I am implementing this into Viem:
> 
> JSON-RPC on frame txs feels under specified on both the EIP and execution-apis spec. Main friction we are having right now is that tools need:
> - a way to estimate gas for frames: `eth_estimateGas` or other
> - support for gas estimation/fill in `eth_fillTransaction` 
> - support for frame txs in simulation: `eth_simulateV1` or @ilitteri's proposal above

re: ilitteri's proposal, ivan's got a PR up to suggest an `eth_simulateFrameTransaction` method:
https://github.com/ethereum/execution-apis/pull/894

**wolovim** 16:27
Frame Breakout #5


### 2026-09-23

**ankushindaniil** 06:02
account model: unifying 8130 / 8141 / 8403


### 2026-09-27

**ankushindaniil** 23:13
spec for frame tx traces https://github.com/ethereum/execution-apis/pull/909
also geth https://github.com/ethereum/go-ethereum/pull/35812 and ethrex https://github.com/lambdaclass/ethrex/pull/7121. would appreciate reviews


### 2026-09-28

**ankushindaniil** 01:32
a few more for geth frames, against frames-devnet-0
 mempool https://github.com/ethereum/go-ethereum/pull/35814
 p2p receipts https://github.com/ethereum/go-ethereum/pull/35815 and https://github.com/ethereum/devp2p/pull/283
 blob frame txs https://github.com/ethereum/go-ethereum/pull/35816


### 2026-09-29

**ivanlitteri** 13:26
Hey <@&1416139337179074590>! I think it'd be a good idea to scope 8250 and 8272 for `frames-devnet-1`. The sooner we do this, the better, since all efforts on specifying FOCIL + Frames take them into account. It'd be ideal to have them as part of the next devnet

**barnabasbusa** 13:38
sgtm

**wolovim** 13:52
added to next week's agenda: https://github.com/ethereum/pm/issues/2241

**barnabasbusa** 13:55
updated: https://notes.ethereum.org/@ethpandaops/frames-devnet-1

Whats the time frame we want to launch this?

**ivanlitteri** 15:16
IMO it’d be either next week or the week after the next frames breakout (two weeks from now).

If we have 3 clients ready then we can target next week, but if not, we can announce the devnet-1 intent next breakout so clients have enough time to implement it, aiming to launch the week after next breakout call. 

If we can go with 2 clients, then AFAIK nethermind and us should be ready. There’s still an important spec change under review in the EIPs repo, but one week should be enough for that PR to get merged and us implementing that change

Edit: just realized that we’d need execution spec tests for them, so maybe we have some more delay there


### 2026-10-02

**wolovim** 16:37
PSA: next breakout will start 30 mins later, so as not to overlap with Glamsterdam Sepolia activation (14:30 UTC on tuesday the 6th. calendar event has been updated.)


### 2026-10-05

**ankushindaniil** 07:44
pr for one-tx onboarding of an existing codeless eoa: a sender frame to self sets the delegation when there's no code yet https://github.com/ethereum/EIPs/pull/12421. would appreciate reviews

**ankushindaniil** 09:07
pr for 8250: optional nonce_account so keys are checked and consumed under the payer, so a pool that only pays gets a spent-once mark https://github.com/ethereum/EIPs/pull/12422. would appreciate reviews


### 2026-10-06

**wolovim** 14:18
Frames Breakout #6 <t:1791297000:R> ✨

https://ethereumfoundation.zoom.us/j/82474738131?pwd=GZPZ2YoOaPrLRuu4gArwtci5UqODub.1

**ivanlitteri** 14:35
Hey! Sorry I couldn't attend, we are ensuring everything remains safe and sound in Sepolia 🙏

**ivanlitteri** 14:50
Please let me know if there's any actionable from our side (I'll what the recording, though)

**wolovim** 15:27
front-running forkcast: 

- frames-devnet-1 targeting thursday next week
   - spec team targeting early next week for a test release
   - adding 8250, 8272, 7906 to scope
   - 500k gas limit
- matt to merge the "deploy frames expiry verifier as standard contract" PR
- barnabas to add an item to ACDE agenda this week to discuss strategy/timeline for merging frames & focil devnets
- couple other items that need feedback, incl. a max_fee PR from matt, motivated by anders' presentation last week. daniil has some open PRs looking for feedback too.

**spencer_tb** 16:43
For these keyed nonce PRs re. `frames-devnet-1`:
- This looks required: https://github.com/ethereum/EIPs/pull/12406
- Should be deferred I think: https://github.com/ethereum/EIPs/pull/12352
- Also I added a PR for some clarifications, to align on what clients do: https://github.com/ethereum/EIPs/pull/12440

**dhanush0512** 17:14
Frames Breakout #6

**spencer_tb** 18:43
For recent roots it looks like we are missing the `RECENT_ROOT_CODE` from the EIP, I'm assuming its this: https://github.com/ethereum/sys-asm/pull/53

**spencer_tb** 18:50
Started a tracker for `frames-devnet-1`: https://github.com/ethereum/execution-specs/issues/3727

PTAL, in case there is anything missed!


### 2026-10-07

**spencer_tb** 21:03
Can we use a standard contract for keyed nonces (https://github.com/ethereum/EIPs/pull/12440)  in devnet-1? cc <@725415098331430932> <@792404665068158998> for the review comments on the PR. 

If so can we do the same for recent roots? Then https://github.com/ethereum/EIPs/pull/12406 isn't needed at all, and we end up with 3 contracts deployed, one for each EIP.

cc <@543900561460822016> <@276430601085517835> <@281967554572976128> <@830368514225340436> 

Would be good to align on what to do for these so we can still get a test release out for Monday!


### 2026-10-08

**ankushindaniil** 03:15
+1 to both. closed #12406 https://github.com/ethereum/EIPs/pull/12443 would be great to get it merged before monday

**soispoke** 10:06
merged

**ivanlitteri** 12:32
Let's put https://notes.ethereum.org/@ethpandaops/frames-devnet-1 up-to-date with these merges!

**ivanlitteri** 12:32
+1

**soispoke** 13:16
also merged this one for visibility https://github.com/ethereum/EIPs/pull/12457

**ivanlitteri** 13:27
I think this also misses 7906

**spencer_tb** 16:12
on 7906 for `frames-devnet-1`:
- defer: https://github.com/ethereum/EIPs/pull/12304
- include (approved, needs merge): https://github.com/ethereum/EIPs/pull/12438
- include but needs review: https://github.com/ethereum/EIPs/pull/12461


### 2026-10-09

**ankushindaniil** 05:59
12438 is on auto-merge now, should land once ci is green. the frames-devnet@v1.0.0 release run from yesterday failed on the amsterdam fill (engine x execution drift, 58 fixtures) and bogota got cancelled. could you rerun it after 12438 is in?

**danceratopz** 07:41
Thanks, we need better monitoring here. Just pushed a candidate fix and triggered a release build on it to verify. Once that is in forks/bogota we can go for another frames-devnet release.

**danceratopz** 08:15
7906:
- <@755913785620824175> Re-reviewed https://github.com/ethereum/execution-specs/pull/3730, looks good, Mario also added a review!
- <@276430601085517835> Small editorial suggestions here https://github.com/ethereum/EIPs/pull/12466

**abcoathup** 08:46
https://forkcast.org/networks/frames-devnet-1/ doesn't show 7906 in the spec

**ivanlitteri** 11:57
Sorry, missed this. Yes 7906 for frames-devnet-1

**danceratopz** 12:24
So the release build problems have been fixed and merged; we're ready to build from that side; thanks for the quick review Spencer!

> could you rerun it after 12438 is in?
We'll need the whole current batch of execution-specs PRs to land in `devnets/frames/1` first, I'm sure <@755913785620824175> or <@830368514225340436> will ping when there's a release! 😄

**spencer_tb** 12:25
Yeah that was a "secret" tag to see if there were any underlying issues (testing full cross eip interactions), just waiting to merge some PRs now 🙂

**wolovim** 12:27
Automated scrape from the panda hackmd, nudge to <@412614104222531604> or <@577788234810130432> to update 🙏

**barnabasbusa** 12:57
updated

**spencer_tb** 16:34
🧪  `frames-devnet@v1.0.0`: https://github.com/ethereum/execution-specs/releases/tag/tests-frames-devnet@v1.0.0

EELS branch: [`devnets/frames/1`](https://github.com/ethereum/execution-specs/tree/devnets/frames/1)
Test release tracker: https://github.com/ethereum/execution-specs/issues/3727

**New in v1.0.0:**
- EIP-8141: expiry verifier deployed as an ordinary contract at `0x81413f0cF12e9b6a49B1D0439E081c577D57FfFf`, approval context rollback on revert above `APPROVE` [EIPs#12387](https://github.com/ethereum/EIPs/pull/12387), [EIPs#12458](https://github.com/ethereum/EIPs/pull/12458).
- EIP-8250: keyed nonces, nonce manager at `0x8250968C12e01A19d6F667b9B2F3b3A4d0e51cB7` with a static `nonce_seq` bound [EIPs#12440](https://github.com/ethereum/EIPs/pull/12440).
- EIP-8272: recent roots, recent root contract at `0x8272D9679689Ea2f307140CdF9002D27dC00Ffff` [EIPs#12443](https://github.com/ethereum/EIPs/pull/12443).
- EIP-7906: transaction assertions, `TXTRACE`/`TXDIFF`/`EVENTDATACOPY` at `0xb6`-`0xb8` and `POST_TX` assigned in the EIP [EIPs#12454](https://github.com/ethereum/EIPs/pull/12454), [EIPs#12461](https://github.com/ethereum/EIPs/pull/12461).

Thanks to <@830368514225340436>!

**spencer_tb** 16:43
Please create a `frames-denvet-1` as soon as it suits! Hive (https://hive.ethpandaops.io/#/group/frames) will pick it up automatically 😄


## Thread: 8130 x 1271 vulnerability


### 2026-08-31

**donnoh** 22:01
base has addressed this by removing the erc-1271 path completely meaning that already deployed wallets cannot change authorization, same as 8141 https://github.com/base/eip-8130/pull/100


## Thread: @wolovim @lightclient any appetite


### 2026-08-04

**wolovim** 14:55
thanks for the nudge and offer 🙂 i suggested to <@543900561460822016> that he start (or resume the native aa series as - same difference) a frame breakout call. will pick a calendar slot and get it set up. im sure help building agendas, etc. will be welcome.


### 2026-08-05

**ankushindaniil** 08:59
Please let me know when and where the call is resumed 🙏


### 2026-08-13

**wolovim** 16:15
ready for agenda building: https://github.com/ethereum/pm/issues/2191

big question we left off on in todays acde was "what remaining tweaks to 8141 would be the difference maker for L2s?"


## Thread: Frame Breakout #5


### 2026-09-22

**wolovim** 16:27
https://forkcast.org/calls/aa/005/


## Thread: Frame _ Native AA #2


### 2026-08-25

**wolovim** 16:59
https://forkcast.org/calls/aa/002


## Thread: Frame _ Native AA #3


### 2026-09-01

**wolovim** 17:01
https://forkcast.org/calls/aa/003/


## Thread: Frame _ Native AA #4


### 2026-09-08

**wolovim** 17:30
https://forkcast.org/calls/aa/004/


## Thread: account model_ unifying 8130 _ 8141 _ 8403


### 2026-09-23

**ankushindaniil** 06:02
opening this to group the account-model PRs in one place, since they're really one direction and easier to review together than scattered.

the way i read it, 8130 is the clean profile of 8141 (same validation rule, one reads the authority as data, the other stops on an empty record), and 8403 is the authority-lifecycle layer on top. if that holds, an 8130-first l2 reaches full 8141 as a superset with no user migration. this is how i've come to see it, not settled, so push back where it breaks.

the three PRs in this direction:
- EIP-8141 sender-keyed authority read, so frames can read a shared authorization step / keystore: https://github.com/ethereum/EIPs/pull/12340
- EIP-8130 optional model-neutral change digest for portable actor changes: https://github.com/ethereum/EIPs/pull/12341
- ERC-8403 Account Authority Lifecycle: https://github.com/ethereum/ERCs/pull/1979

normative discussion stays on the magicians threads (8141 https://ethereum-magicians.org/t/27617, 8130 https://ethereum-magicians.org/t/25952, 8403 https://ethereum-magicians.org/t/29570), this thread is for coordination and review pointers.


## Thread: on another note (trying to move


### 2026-08-28

**lightclient** 14:06
for 8130, you have to register your authenticators with they keystore. for 8141 you need to update your wallet code. IMO those are pretty similar operations

**donnoh** 14:07
but are they? what if a smart wallet is not upgradable but allows arbitrary calls. works with 8130 but not 8141

**lightclient** 14:09
if a smart wallet isn't upgradable yes, they wouldn't be able to use 8141 as written. that is a very small percentage of all accounts though

**donnoh** 14:09
one argument could be that if a smart wallet is not upgradable then it was intended not to have different authentication methods

**lightclient** 14:10
^ yeah this is mostly my mental model

**lightclient** 14:10
if it is a problem we need to solve we could potentially modify the semantics of APPROVE

**lightclient** 14:11
i think it would be good to allow accounts to delegate to the default account also. which would address part of the concern above

**donnoh** 14:18
im not sure i get this. you mean a contract uses a 7702 (-like) delegation to a default account?

**lightclient** 14:20
yeah if you're EOA you can use 7702, if you're a smart account you'll (hopefully) be able to use eip-8298 setcodefrom soon

**donnoh** 14:38
an existing contract cannot call setcodefrom tho

**lightclient** 14:39
yeah they have to update their proxy impl

**donnoh** 14:41
now that i think about this more, allowing this sounds like a vulnerability. i know of a few contracts that are msig that by design can do whatever but are not allowed to change their own signers set and threshold for example

**lightclient** 15:07
wait also they can just DELEGATECALL to something the does SETCODEFROM

