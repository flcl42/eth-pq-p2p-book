# #evm-pricing

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2024-12-20

**timbeiko** 17:51
<@86976728848687104> could you please link this with the Telegram channel when you have a chance? Thank you 🙏 !


### 2024-12-24

**paulj** 18:06
bridge is up


### 2025-01-06

**bridge-bot** 18:49
<davidecrapis> hi all and happy new year!

**bridge-bot** 18:49
<davidecrapis> i created issue for first breakout
https://github.com/ethereum/pm/issues/1239

**bridge-bot** 18:50
<davidecrapis> we still need to confirm if we want to do it this Thursday as previously discussed or, given the short notice move to next week

**bridge-bot** 18:50
<davidecrapis> let me poll:

**bridge-bot** 21:13
<notnotstorm_p> hi. 50/50 chance I can make it next week. 100% chance I can make it this thursday

**bridge-bot** 22:40
<davidecrapis> looks like this week is leading slightly. i will give it until tomorrow to collect votes from everyone interested


### 2025-01-07

**bridge-bot** 16:51
<davidecrapis> we are exactly tied between this and next week. i will break the tie in favor of next week, since marek and shouqiao both wanted to give a short presentation of their ongoing work and expressed that preference

**bridge-bot** 16:53
<davidecrapis> @adietrichs and i will share a more detailed agenda closer to the date. please comment on the issue or here if there is anything specific that you care about presenting on or discuss more in depth

**bridge-bot** 16:55
<davidecrapis> <@552133098075193354> updated date. can you help us with scheduling when you get the chance? (re @davidecrapis: i created issue for first breakout
https://github.com/ethereum/pm/issues/1239)


### 2025-01-08

**bridge-bot** 00:30
<timbeiko> It seems that @CarlBeek added it to the calendar. Let me know if you need me to set up a zoom link 😊


### 2025-01-14

**bridge-bot** 23:10
<davidecrapis> hey all, excited to kickoff with the first breakout tomorrow

**bridge-bot** 23:13
<davidecrapis> we'll start with benchmarking efforts, with two short presentations from @MarekM25 and @jacekglen on their recent work

then @adietrichs will lead a group discussion on short-term pricing changes

then @shouqiao2001 will present some research related to multidimensional fees


### 2025-01-15

**bridge-bot** 15:50
<casparschwa> Reminder: EVM Resource Pricing Breakout happening in ~10m
Agenda: see msg above
Zoom: https://ethereumfoundation.zoom.us/j/85021391717?pwd=MiER1yGx5jzrbGbPHMraITXzw98Lyr.1

**bridge-bot** 17:09
<sophiagold0> Didn’t want to make the call go over further, but wrt the opcode repricing I’d like to point out that there is an element of timeliness to get to an EIP if we’d like it to be considered for Fusaka — ideally within the next month or two. 

It seems the next steps would be to get a finalized schedule from imapp and analyze historical data to determine the increase in average throughput. Does everyone agree with this?

**bridge-bot** 17:10
<raxhvl> @adietrichs could you share the link to  analysis done by reth on multi block warm storage?

**bridge-bot** 17:10
<barnabemonnot> thanks for the call! just posted what was mentioned in the chat, it was lingering in draft for a while and getting heavier with each round of reviews so probably best to do that on the thread at this point 🙂 https://ethresear.ch/t/block-level-fee-markets-four-easy-pieces/21448

**bridge-bot** 17:12
<adietrichs> ah, I just had a look, it was just a part of a larger analysis done last year: (re @raxhvl: @adietrichs could you share the link to  analysis done by reth on multi block warm storage?)

**bridge-bot** 17:12
<adietrichs> https://x.com/notnotstorm/status/1877063686529102179

**bridge-bot** 17:26
<nero_eth> I'm still working on it right now but will publish tomorrow (re @raxhvl: @adietrichs could you share the link to  analysis done by reth on multi block warm storage?)

**bridge-bot** 17:31
<kevaundray> For the action items, does this seem correct?

- @jacekglen to share the updated rsults for Gas Cost Estimator

- (unassigned) to explore the impact of different repricing approaches on mainnet transaction throughput

- (unassigned) to prepare a EIP proposal for adjusting the pricing of one or more operations based on the benchmark results

- Possibly @MarekM25 / @ben_a_adams to investigate the feasibility and implications of using gas smuggling to decouple gas refunds from block gas usage

- Possibly @davidecrapis to schedule follow-up call to discuss medium-term gas pricing roadmap

- @nero_eth to share his work on block-level state warming

**bridge-bot** 17:33
<kevaundray> I think one implicit item is deciding on which benchmarking tool to use, or if both are to be used, how the data is normalized to suggest new gas numbers that are consistent with both tools

**bridge-bot** 17:35
<rjected> One q wrt @jacekglen 's benchmarker, how client agnostic is it / is there a repo and instructions I can check out? I know the nethermind benchmarker is engine api bound, but concretely how does this one work?

**bridge-bot** 18:02
<kevaundray> The repository is here: https://github.com/imapp-pl/gas-cost-estimator


I've not looked into how it works though (re @rjected: One q wrt @jacekglen 's benchmarker, how client agnostic is it / is there a repo and instructions I can check out? I know the nethermind benchmarker is engine api bound, but concretely how does this one work?)

**bridge-bot** 18:30
<kevaundray> Skimming it, here is how it looks like it works:

- A CLI tool is added to the client code
- This CLI takes in two inputs; bytecode and sample size(ie number of iterations to benchmark)
- The CLI then:
   - Sets up a fresh EVM instance
   - Sets up the calldata
   - Benchmarks the bytecode plus calldata using the languages native benchmarking tool. For Geth this would be the go testing framework
- The benchmark results is printed to stdout and the gas-cost estimator will extract this data

**bridge-bot** 18:35
<kevaundray> So I guess in terms of client agnosticity, its not much compared to the nethermind tool which uses a standardized interface, but it seems most of the complexity is in the gas-cost estimator tool as it needs to parse the output from a specific client's language benchmarking tool. 

See here: https://github.com/imapp-pl/gas-cost-estimator/blob/29b0139371f2436e4d53a2efad292b47c5c5e5fc/src/instrumentation_measurement/measurements.py#L113


### 2025-01-16

**bridge-bot** 08:36
<nero_eth> I've just published the block-warming proposal + analysis:
https://ethresear.ch/t/block-level-warming/21452

The tldr is:
* block-level is "easy"
* multi-block is much more complex
* no refunds makes it less complex and, in the long run we might end up at the same.

**bridge-bot** 15:54
<sophiagold0> @jacekglen I believe you mentioned yesterday that it takes a very long time for your benchmarks with the gas cost estimator to run. How far along are they currently?

**bridge-bot** 16:14
<jacekglen> The full suite of benchmarks has complete, now I need to analyse the data and generate reports based on it. (re @sophiagold0: @jacekglen I believe you mentioned yesterday that it takes a very long time for your benchmarks with the gas cost estimator to run. How far along are they currently?)

**bridge-bot** 18:08
<davidecrapis> Hi all, thanks for a productive call yesterday! We will follow up early next week to schedule the next one

**bridge-bot** 18:09
<davidecrapis> Someone added an AI notetaker. Could you share the notes here?

**bridge-bot** 18:32
<rjected> yes pls, also thinking it would be helpful for a notetaker / transcript to be an official thing for future calls (re @davidecrapis: Someone added an AI notetaker. Could you share the notes here?)

**bridge-bot** 19:14
<siladu> Hi from Australia. Notes would be great. Was the call recorded? If not, can future ones be 🙏?

**bridge-bot** 19:22
<kevaundray> That was me -- I need about 30 minutes to proof read them again and add relevant links (re @davidecrapis: Someone added an AI notetaker. Could you share the notes here?)

**bridge-bot** 19:24
<casparschwa> Recording is being uploaded, will share in here when ready (re @siladu: Hi from Australia. Notes would be great. Was the call recorded? If not, can future ones be 🙏?)

**bridge-bot** 19:44
<kevaundray> Notes: https://hackmd.io/@kevaundray/Bk79ICIv1e

(Added the above action items) (re @kevaundray: That was me -- I need about 30 minutes to proof read them again and add relevant links)

**bridge-bot** 20:33
<casparschwa> https://www.youtube.com/watch?v=WVk6PLpLAa4

**bridge-bot** 22:36
<jochembrouwer> Hey all, listening to the call, wanted to join yesterday but messed up my agenda. Super interesting! Regarding backwards compatibility in context of gas pricing, would an initial idea be (1) track down contracts which have hardcoded gas and (2) figure out how "popular" these are? Solidity by default will `GAS CALL` and thus "just" put current available gas on stack, and programmers have to explicitly set a gas param on the call to override this (I am not sure how much this is used in practice)

**bridge-bot** 22:36
<jochembrouwer> As a side note, but this is somewhat theoretical: these analysis might also get "trolled" by people by just creating abusive contracts which break once we update the gas schedule.

**bridge-bot** 22:50
<jochembrouwer> @adietrichs at the end of you call you mention tooling to see the throughput impact on mainnet on a gas schedule change, do you mean specific output diffs in terms of state (not taking into account the different cost of the tx)?


### 2025-01-20

**bridge-bot** 19:33
<MarekM25> Sorry for delayed answer.

I think block gas smuggling is a great topic to cover in the next breakout (cc: @ben_a_adams )

Together with @marcin_d_s, we’ll prepare an EIP for ModExp.

At the moment, I’m personally super busy finalizing Pectra! :) (re @kevaundray: For the action items, does this seem correct?

- @jacekglen to share the updated rsults for Gas Cost Estimator

- (unassigned) to explore the impact of different repricing approaches on mainnet transaction throughput

- (unassigned) to prepare a EIP proposal for adjusting the pricing of one or more operations based on the benchmark results

- Possibly @MarekM25 / @ben_a_adams to investigate the feasibility and implications of using gas smuggling to decouple gas refunds from block gas usage

- Possibly @davidecrapis to schedule follow-up call to discuss medium-term gas pricing roadmap

- @nero_eth to share his work on block-level state warming)

**bridge-bot** 20:16
<zhengxun_wu> Wow something really changed? the first ever time eth insider open their exclusive discussion to some outsiders wow it was privilege of the same couple known names to even able to participate such discussion and make any change or proposal to eth lol

**bridge-bot** 20:28
<sophiagold0> ACD and breakout calls like this have always been open. We just haven’t done a great job of publicizing them (re @zhengxun_wu: Wow something really changed? the first ever time eth insider open their exclusive discussion to some outsiders wow it was privilege of the same couple known names to even able to participate such discussion and make any change or proposal to eth lol)

**bridge-bot** 20:31
<raxhvl> https://m.youtube.com/@EthereumProtocol/playlists (re @sophiagold0: ACD and breakout calls like this have always been open. We just haven’t done a great job of publicizing them)

**bridge-bot** 20:37
<zhengxun_wu> never knew it's something joinable thought it's internal dev call or something (actually somehow didn't even know what's ACD lol), but seem to be a good place (re @sophiagold0: ACD and breakout calls like this have always been open. We just haven’t done a great job of publicizing them)


### 2025-01-21

**bridge-bot** 01:58
<Jackfight8> https://youtu.be/VjEJUimMxvk?si=g1RQVoDo72bYckko

**bridge-bot** 02:01
<Isabella_eth_facet> Ethereum has made huge strides in scaling.（facet v2）

**bridge-bot** 08:50
<Isabella_eth_facet> https://ethresear.ch/t/native-rollups-superpowers-from-l1-execution/21517

This is a slam dunk idea by @drakefjustin to extend Zk proof verification from L1 to rollups using native verification. 

This extends L1 security to any rollup without having to depend on random multisigs.

**bridge-bot** 08:51
<Isabella_eth_facet> Typical representative of the facet v2 protocol!

https://x.com/0xfacet/status/1879274416326250988?s=46


### 2025-01-23

**ajsutton** 03:20
note: I think I may have deleted the wrong message from bridge bot while cleaning up spam (we get spam for L2s now??? sigh). If it looks like there's a valid message missing here that's my bad, sorry.

**bridge-bot** 03:49
<shemnon> @Isabella_ethfacet unless this is related to EVM resource pricing, please stop.

**bridge-bot** 03:51
<Isabella_ethfacet> Ok，thank you (re @shemnon: @Isabella_ethfacet unless this is related to EVM resource pricing, please stop.)

**bridge-bot** 04:31
<thogard> Is there any research / articles on resource pricing for the p2p layer? Currently the calldata cost somewhat correlates to the p2p load of the transaction but I'm wondering if there's something more targeted that anyone is working on


### 2025-01-24

**bridge-bot** 11:18
<jacekglen> Hi All! I have updated the Gas Cost Estimator project, you can see it here: https://github.com/imapp-pl/gas-cost-estimator
I guess most of you would be interested in seeing our proposal, head straight to https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/gas-schedule-proposal.md#radical-gas-schedule-proposal

Please review and any feedback is welcome!

**bridge-bot** 13:47
<ben_a_adams> Is decreasing Tx being considered? Is 21000 gas the right amount?

**bridge-bot** 14:50
<jacekglen> I am very much in favour of drastically reducing Tx gas cost. But what is the correct value? What kind of analysis can we use to figure it out?

**bridge-bot** 15:47
<raxhvl> What is the origin of 21000? (re @jacekglen: I am very much in favour of drastically reducing Tx gas cost. But what is the correct value? What kind of analysis can we use to figure it out?)

**bridge-bot** 15:49
<raxhvl> Related: https://ethereum-magicians.org/t/some-medium-term-dust-cleanup-ideas/6287 (re @jacekglen: I am very much in favour of drastically reducing Tx gas cost. But what is the correct value? What kind of analysis can we use to figure it out?)

**lightclient** 16:21
it's a rough calculation of the costs that go into initiating the tx:

3000 ECDSA recover
5000 * 2 state updates
2600 * 2 warming accounts
rest, p2p costs and some computation around the tx

**bridge-bot** 16:23
<ben_a_adams> 🤔 why 2*state updates? Is only if sending eth to To? (re @evm_pricing_bot: <lightclient> [reply]: it's a rough calculation of the costs that go into initiating the tx:

3000 ECDSA recover
5000 * 2 state updates
2600 * 2 warming accounts
rest, p2p costs and some computation around the tx)

**bridge-bot** 16:24
<raxhvl> Think state update for the sender and recipient. Sender.balance-= value. Recipient.balance+=value. (re @ben_a_adams: 🤔 why 2*state updates? Is only if sending eth to To?)

**bridge-bot** 16:25
<shemnon> Writing the new updated account nodes to the trie.  2600 just covers the read.

**bridge-bot** 16:38
<ben_a_adams> Could argue that From/To addresses shouldn't be more expensive than access list address; though that would only save 200 which isn't much 😅

**bridge-bot** 16:43
<chfast> If you we are at this, it would be nice to express costs of complex operations as a sum of basic ones. As in this base transaction cost example.

**bridge-bot** 17:11
<ben_a_adams> 3000 ECDSA recover
2400 * 2 accesslistaddress
4500 account update (nonce+balance = callvalue/2)
—-
9900; round to 10000 for tx additionals

4500 if value transfer (callvalue/2, as first half already included)
Extra if account create as normal 
—-
14500

Maybe 10k and 14.5k where Eth sent? (re @evm_pricing_bot: <lightclient> [reply]: it's a rough calculation of the costs that go into initiating the tx:

3000 ECDSA recover
5000 * 2 state updates
2600 * 2 warming accounts
rest, p2p costs and some computation around the tx)

**bridge-bot** 17:12
<fradamt> There should be another few 1000s for the p2p load, no? E.g. charging at 7623 price per byte, the non-calldata part of a tx would cost about 4000 gas? (~100 bytes or something)

**bridge-bot** 17:17
<ben_a_adams> probably should ignore it. Get p2p'd with 10s of thousands of tx each block and see txs again and again (if low fee); not charging them by how many times they circle around the mempool? Or giving private orderflow a discount because they don't p2p (re @fradamt: There should be another few 1000s for the p2p load, no? E.g. charging at 7623 price per byte, the non-calldata part of a tx would cost about 4000 gas? (~100 bytes or something))

**bridge-bot** 17:26
<fradamt> A tx in the mempool is different that a tx onchain, that we are going to have consensus over, that it's going to be sent out in a block, that we are always going to have in the chain's history

**bridge-bot** 17:27
<fradamt> why should the non-calldata bytes be treated differently than calldata bytes?

**bridge-bot** 17:28
<fradamt> You also verify a bunch of signatures in the mempool. Doesn't mean we should drop the signature verification cost from txs that end up onchain

**bridge-bot** 17:34
<ben_a_adams> Do the whole tx as calldata cost? 

EIP-7623:
 4 gas per byte if use execution
10 gas if don't
For 100 byte transfer tx, would be ~1000 extra; so 11000; less if you do something in the tx

Seems ok; still less than now (re @fradamt: why should the non-calldata bytes be treated differently than calldata bytes?)

**bridge-bot** 17:35
<fradamt> It's 40 per non-zero byte

**bridge-bot** 17:43
<ben_a_adams> Ah so it is; so 4000 extra. Mempool ECDSA (3000) is also a valid question; as is that just a sunk cost of being a validator and shouldn't be included for a tx? (Get tx level one for free; is a network security check/cost)

The ~150k tx in the mempool aren't really paying it; and is done for them block after block (re @fradamt: It's 40 per non-zero byte)

**bridge-bot** 19:21
<sophiagold0> Instead of rescaling these, do we want to consider either particle gas or increasing storage opcodes and raising the limit? Maybe something to discuss on the next call (re @jacekglen: Hi All! I have updated the Gas Cost Estimator project, you can see it here: https://github.com/imapp-pl/gas-cost-estimator
I guess most of you would be interested in seeing our proposal, head straight to https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/gas-schedule-proposal.md#radical-gas-schedule-proposal

Please review and any feedback is welcome!)

**bridge-bot** 20:32
<jacekglen> As a rule of thumb we aim to avoid any price increase. Let's consider a simple scenario: a contract with some funds locked in. Imagine that the release function makes a call to another contract and it assigns hardcoded amount of gas for this purpose. If the price increase causes the call to exceed the allocated gas, then the transaction fails and the funds are locked permanently.
- Is this a real issue? Possibly 
- How many contracts are affected? I don't know 
- Can we run some analysis on mainnet? Not easily

**bridge-bot** 20:34
<timbeiko> What would be the blocker to running the mainnet analysis? (re @jacekglen: As a rule of thumb we aim to avoid any price increase. Let's consider a simple scenario: a contract with some funds locked in. Imagine that the release function makes a call to another contract and it assigns hardcoded amount of gas for this purpose. If the price increase causes the call to exceed the allocated gas, then the transaction fails and the funds are locked permanently.
- Is this a real issue? Possibly 
- How many contracts are affected? I don't know 
- Can we run some analysis on mainnet? Not easily)

**bridge-bot** 20:36
<sophiagold0> I think it is inevitable that we increase the price of some opcodes so we will need to know this

**bridge-bot** 20:37
<kevaundray> Perhaps the issue is that a contract may only conditionally use X amount of gas, so its not possible to be completely sure that all contracts are safe (re @timbeiko: What would be the blocker to running the mainnet analysis?)

**bridge-bot** 20:37
<shemnon> Locking in gas prices for calls has been an auditor red-flag since 2016 when EIP-150 increased sload 4x for chain stability reasons.  I don't think behavior that was known to be a bad practice at the time the contract was written should hold us back.  It's been 8 years.

**bridge-bot** 20:38
<shemnon> This entire line of discussion is why we removed the GAS opcode and put in new CALL opcodes to EOF.

**bridge-bot** 20:38
<jochembrouwer> Does solidity still allow for hardcoded gas to be forwarded? Or is this also flagged when compiled now?

**bridge-bot** 20:44
<shemnon> Not a warning, but in the docs - https://docs.soliditylang.org/en/latest/control-structures.html#external-function-calls

>  Note that it is discouraged to specify gas values explicitly, since the gas costs of opcodes can change in the future.

**bridge-bot** 20:47
<jochembrouwer> Hmm ok interesting. I actually wonder how much this gas feature in solidity is being used. What is the actual use case for it? I know in EOF "all" gas is forwarded, so the ability to not "send all gas" is being removed, which signals to me there is no (?) practical use case of not sending all gas forward? (The called contract could spent all available gas, but that should still yield 1/64 of the original gas left for the caller, so in practice if you just send enough gas you will likely have enough gas left after that call?)

**bridge-bot** 20:51
<shemnon> 4337 entrypoint contract is the only legitimate use I found without a valid substitute.  And what makes 4337 not a problem is the gas value comes from outside the contract and is not hard coded.

**bridge-bot** 20:53
<zhengxun_wu> It's commonly used in mev contract (re @jochembrouwer: Hmm ok interesting. I actually wonder how much this gas feature in solidity is being used. What is the actual use case for it? I know in EOF "all" gas is forwarded, so the ability to not "send all gas" is being removed, which signals to me there is no (?) practical use case of not sending all gas forward? (The called contract could spent all available gas, but that should still yield 1/64 of the original gas left for the caller, so in practice if you just send enough gas you will likely have enough gas left after that call?))

**bridge-bot** 20:53
<jochembrouwer> Can you send an example? (re @zhengxun_wu: It's commonly used in mev contract)

**bridge-bot** 20:53
<shemnon> People who write and operate MEV are fully aware of the risk.

**bridge-bot** 20:54
<zhengxun_wu> Arb across different dex in one tx (re @jochembrouwer: Can you send an example?)

**bridge-bot** 20:54
<jochembrouwer> I don't directly see how that would need non-standard forward all gas though

**bridge-bot** 20:58
<jacekglen> One approach is to re-execute all mainnet transactions with the repriced gas cost schedule and see if any of them fails. 
But that does not guarantee that future transactions would be successful. So you can run some static analysis on all deployed code. It is quite a task, but still no guarantee that all circumstances will be considered. 
Then we have to accept that any price increase *might* break something. (re @timbeiko: What would be the blocker to running the mainnet analysis?)

**bridge-bot** 21:03
<rodiazet> Ipsilon did something like that recently to check what inputs goes to modexp precompile. But we only reexecuted main net

**bridge-bot** 21:03
<timbeiko> Right my intuition was to do something like static analysis. I guess I’m trying to to understand if there are any “non linear” complexities between checking what breaks when we change the cost of 1 thing vs N (re @jacekglen: One approach is to re-execute all mainnet transactions with the repriced gas cost schedule and see if any of them fails. 
But that does not guarantee that future transactions would be successful. So you can run some static analysis on all deployed code. It is quite a task, but still no guarantee that all circumstances will be considered. 
Then we have to accept that any price increase *might* break something.)

**bridge-bot** 21:09
<jacekglen> What client did you use? (re @rodiazet: Ipsilon did something like that recently to check what inputs goes to modexp precompile. But we only reexecuted main net)

**bridge-bot** 21:10
<rodiazet> Erigon. Afaik. But have to confirm with Hugo from ipsilon.

**bridge-bot** 21:11
<jacekglen> Hmm... great question 😁 (re @timbeiko: Right my intuition was to do something like static analysis. I guess I’m trying to to understand if there are any “non linear” complexities between checking what breaks when we change the cost of 1 thing vs N)

**bridge-bot** 21:11
<rodiazet> Maybe it can be good first step in this case too. (re @rodiazet: Erigon. Afaik. But have to confirm with Hugo from ipsilon.)


### 2025-01-27

**bridge-bot** 08:35
<chfast> I have a lot of comments. Not sure telegram is good for this, but here we go.

**bridge-bot** 08:43
<chfast> How do we verify the new numbers are secure?

In my opinion, this should be a combination of:
1. Pick a benchmark baseline. The same as in the imapp's report? By ECRECOVERY? Just a number, e.g. 100 Mgas/s?
2. Specify the benchmarking env. E.g. use the minimal CPU rating from https://github.com/ethereum/EIPs/pull/9270.
3. Produce worst case benchmarks. Something like Nethermind's approach is good. But they should contribute these to EEST (it has multiple backends including execution via Engine API). I'm happy to contribute my current and future benchmarks.

**bridge-bot** 08:47
<chfast> In general, we should slip instructions into categories. E.g. does it modify state, is it revertable, have other dependencies. For some categories we may want to assign higher costs than the pure CPU cost.

**bridge-bot** 08:50
<chfast> For the arithmetic instructions, the new numbers further disincentivize strength reduction. The most obvious example is that there is no incentive to replace DIV with SHR where DIV has ~10x more  complex implementation than SHR.

**bridge-bot** 11:16
<jacekglen> Telegram is probably not the best place for these discussions. I've added a topic to ethresearch: https://ethresear.ch/t/gas-fee-schedule-update-proposal/21603. Can you put your comments there so we have traceability? (re @chfast: I have a lot of comments. Not sure telegram is good for this, but here we go.)

**bridge-bot** 11:25
<jacekglen> Fun fact: most EVM clients are terrible with SHL/SHR/SAR. For example the average measured cost for DIV is 0.9 and SDIV is 1.4. And then SHL is 1.2 and SHR is 0.9 - much more that you would expect!  I have added a related comment in the report: https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/report_stage_iv.md#arithmetic-and-logical-operations.

Mind you, even if your implementation is ~10x more complex, it does not necessary transforms to the opcode execution time. As this contains common elements like stack operations, program counter, etc, the actual difference is blurred. (re @chfast: For the arithmetic instructions, the new numbers further disincentivize strength reduction. The most obvious example is that there is no incentive to replace DIV with SHR where DIV has ~10x more  complex implementation than SHR.)

**bridge-bot** 14:47
<frangio> shouldn't we expect that overhead to come down with EOF?

**bridge-bot** 15:01
<chfast> Overhead of what? (re @frangio: shouldn't we expect that overhead to come down with EOF?)

**bridge-bot** 15:12
<frangio> the "stack operations, program counter, etc" that reduce the impact of the implementation of an opcode on its actual cost. this is what i understood from @jacekglen (re @chfast: Overhead of what?)

**bridge-bot** 15:16
<shemnon> The biggest overhead EOF contracts can eliminate is stack checking.  But as long as legacy co-exists then it needs to be activatable for legacy frames.


### 2025-01-29

**bridge-bot** 17:54
<chfast> I've done some work for verify the old/new numbers. I created a benchmark for `MOD` instruction because I'm guessing `MOD` is one of the weakest points.

https://github.com/ethereum/execution-spec-tests/pull/1151

This is in essence a sequence of `DUPx` + `MOD` instructions. And all the arguments to the `MOD` are in the ranges ~256 mod 192-128 bits because this is the worst case in evmone/intx.

In evmone, where ECRECOVER runs at 110 Mgas/s:
- `MOD` benchmark gives 220 Mgas/s with old numbers,
- `SMOD` benchmark gives 200 Mgas/s with old numbers.

With new numbers we should get:
- `MOD`: 55 Mgas/s
- `SMOD`: 50 Mgas/s


### 2025-02-02

**bridge-bot** 22:29
<davidecrapis> hi all, just created issue for the breakout #2
https://github.com/ethereum/pm/issues/1274

**bridge-bot** 22:37
<davidecrapis> let's complete the agenda over the next few days...

for now we have 
- the medium term changes/analysis that we didn't have time to discuss in the first call
- a discussion on gas fee schedule updates from @jacekglen and related works

also, i know there is some progress on relevant issues, such as
- block level warming from @nero_eth 
- EL roadmap from @sophiagold0 
- modexp proposasl from @MarekM25 & co
please comment in the issue if you would like to give an update and we'll add to the agenda


### 2025-02-03

**bridge-bot** 15:39
<soispoke> ^ (re @shemnon: @Isabella_ethfacet unless this is related to EVM resource pricing, please stop.)


### 2025-02-04

**bridge-bot** 19:28
<MarekM25> @marcin_d_s will present ModExp ;) (re @davidecrapis: let's complete the agenda over the next few days...

for now we have 
- the medium term changes/analysis that we didn't have time to discuss in the first call
- a discussion on gas fee schedule updates from @jacekglen and related works

also, i know there is some progress on relevant issues, such as
- block level warming from @nero_eth 
- EL roadmap from @sophiagold0 
- modexp proposasl from @MarekM25 & co
please comment in the issue if you would like to give an update and we'll add to the agenda)

**bridge-bot** 19:37
<rodiazet> May I ask for adding this event to ef calendar? I cannot find it.


### 2025-02-05

**bridge-bot** 14:03
<davidecrapis> @CarlBeek can you help add to calendar (see time in issue above)? (re @rodiazet: May I ask for adding this event to ef calendar? I cannot find it.)

**bridge-bot** 14:04
<davidecrapis> will add @marcin_d_s and @nero_eth to agenda. can you share any useful links/pre-reads in the github issue?


### 2025-02-10

**bridge-bot** 16:46
<sophiagold0> Added this to the calendar

**bridge-bot** 16:47
<davidecrapis> Thanks! Will update agenda today (re @sophiagold0: Added this to the calendar)

**bridge-bot** 22:40
<davidecrapis>
[attachment: file_4.jpg]

**bridge-bot** 22:42
<davidecrapis> updated agenda 

@shouqiao2001 
@jacekglen 
@marcin_d_s 
@nero_eth 
reminder that you're presenting and aim is to keep it within 7-8 minutes


### 2025-02-11

**bridge-bot** 18:15
<marcin_d_s> From my side it will be presentation of EIP for ModExp Gas Cost Increase. EIP draft is here: https://github.com/marcindsobczak/EIPs/blob/master/EIPS/eip-modexp-gas-cost-increase.md

**bridge-bot** 19:27
<davidecrapis> reminder that the breakout call is tomorrow (Wednesday) at 16:00 UTC! (re @davidecrapis: hi all, just created issue for the breakout #2
https://github.com/ethereum/pm/issues/1274)


### 2025-02-12

**bridge-bot** 13:03
<jacekglen> I have compared the worst case scenarios found in your PR to the MOD cases with the worst times in our benchmarks. The results are pretty much the same (see attached files). 

But I am confused by some other numbers. Computational complexity of ECRECOVER is much higher than MOD, which is reflected in our results as well. But in your example ECRECOVER is 110 Mgas/s and MOD is 220 Mgas/s, quite the same order of magnitude. Can you share the program you used to benchmark ECRECOVER? I'd like to run it through our tests and compare (re @chfast: I've done some work for verify the old/new numbers. I created a benchmark for MOD instruction because I'm guessing MOD is one of the weakest points.

https://github.com/ethereum/execution-spec-tests/pull/1151

This is in essence a sequence of DUPx + MOD instructions. And all the arguments to the MOD are in the ranges ~256 mod 192-128 bits because this is the worst case in evmone/intx.

In evmone, where ECRECOVER runs at 110 Mgas/s:
- MOD benchmark gives 220 Mgas/s with old numbers,
- SMOD benchmark gives 200 Mgas/s with old numbers.

With new numbers we should get:
- MOD: 55 Mgas/s
- SMOD: 50 Mgas/s)

**bridge-bot** 13:04
<jacekglen>
[attachment: pg_arguments_pb.csv]

**bridge-bot** 13:04
<jacekglen>
[attachment: results_arguments_pb_evmone.csv]

**bridge-bot** 15:02
<chfast> If consistent that's great.

I don't have a program for ECRECOVER, I just run the underlying function. But we can definitely make a benchmark program... (re @jacekglen: I have compared the worst case scenarios found in your PR to the MOD cases with the worst times in our benchmarks. The results are pretty much the same (see attached files). 

But I am confused by some other numbers. Computational complexity of ECRECOVER is much higher than MOD, which is reflected in our results as well. But in your example ECRECOVER is 110 Mgas/s and MOD is 220 Mgas/s, quite the same order of magnitude. Can you share the program you used to benchmark ECRECOVER? I'd like to run it through our tests and compare)

**bridge-bot** 15:51
<davidecrapis> call starting in 10min

**bridge-bot** 15:52
<davidecrapis> https://ethereumfoundation.zoom.us/j/82871415163?pwd=iRl44pmXZdTHjgv6aqzb4Cgv5syJyE.1

**bridge-bot** 16:03
<casparschwa> https://ethereumfoundation.zoom.us/j/83291824799?pwd=4LazacaFwqmXYGNAKTn2XxfT2l2WEa.1

**bridge-bot** 16:03
<casparschwa> ^this is the cal invite link

**bridge-bot** 17:05
<sophiagold0> We should have this call more frequently given the amount of things there were to discuss

**bridge-bot** 17:07
<davidecrapis> yes, i waited one more week to reschedule #2 intentionally to have enough critical mass of content to make the discussion compelling

**bridge-bot** 17:07
<davidecrapis> we can schedule earlier #3 if we think is needed

**bridge-bot** 17:08
<davidecrapis> will share follow ups from today

**bridge-bot** 17:43
<davidecrapis> https://docs.google.com/document/d/1q-y5Exmx-ynZw66Quxfj_FQKsokZG7b9hBoChyVjHqI/edit?usp=sharing

**bridge-bot** 17:47
<davidecrapis> AI notetaker notes from today with action items (slightly edited)

**bridge-bot** 17:48
<davidecrapis> here are the action items:

Shouqiao and Davide Crapis
Continue empirical analysis on multidimensional fees

Jacek Glen
Finalize and share EIP for repricing proposal

Toni
Address comments, including block-level warming proposal from AA team (https://github.com/ethereum/EIPs/pull/7968), and incorporate in EIP-7863

Marek/Jacek
Compare precompile cost estimates with their respective tools

**bridge-bot** 17:49
<davidecrapis> thanks again for a productive call. please post here when you have progress or anything you'd like to discuss in next one

**bridge-bot** 19:51
<marcin_d_s> I published today's presentation as a thread on X. If anyone missed EIP-7883 explanation, here it is: https://x.com/marcin_d_s/status/1889748795618984034


### 2025-02-13

**bridge-bot** 14:25
<MarekM25> The main question I have is: how do you feel about the ModExp EIP?

Long-term, the best approach is to follow Vitalik’s suggestion and replace ModExp with a Solidity contract version. However, in the short term, it might make sense to simply reprice it.

Do you generally agree with this?

**bridge-bot** 15:02
<sophiagold0> I think the best approach would be to reprice it along with opcode repricing and then remove it when EVMMAX is ready

**bridge-bot** 15:06
<MarekM25> I think repricing so many opcodes will be a much bigger effort than repricing just the most problematic precompile. There is a chance that we will include ModExp in Fusaka, but I don’t see bigger (all opcodes/precompiles) repricing for Fusaka. (re @sophiagold0: I think the best approach would be to reprice it along with opcode repricing and then remove it when EVMMAX is ready)

**bridge-bot** 15:09
<sophiagold0> Yeah I think this would mean doing it in Glamsterdam. My assumption is combining repricing would mean less splitting of focus

**bridge-bot** 15:19
<amezianehamlat> I agree with @MarekM25, I think there is some emergency to ship modexp in Fusaka because currently modexp  is the slowest execution (precompile) in most of the clients, if not all.

**bridge-bot** 15:38
<rodiazet> Ideally we want to have evmmax shipped in Amsterdam. 
Some news about how Poseidon hash can work there can be found here https://github.com/ethereum/evmone/pull/1126 (re @sophiagold0: I think the best approach would be to reprice it along with opcode repricing and then remove it when EVMMAX is ready)

**bridge-bot** 15:38
<rodiazet> Should I try to implement expmod the same way too? ;)

**bridge-bot** 15:55
<MarekM25> that would be awesome! :) (re @rodiazet: Should I try to implement expmod the same way too? ;))

**bridge-bot** 15:57
<rodiazet> TODO added


### 2025-02-21

**bridge-bot** 17:41
<draganrakita> Should repricing be focused on EOF opcodes as reprice will not break contracts?

**bridge-bot** 17:43
<shemnon> I think that would be a large burden to existing implementations.  While I like the idea of ossifying legacy, when it comes to shared environment issues like the gas schedule I think we should keep them in sync.

**bridge-bot** 17:45
<draganrakita> Would focus only on opcodes that EOF supports and to make things easier change overlapping opcodes in legacy

**bridge-bot** 17:45
<shemnon> It may, but I don't think we should take special effort to exclude opcodes.


### 2025-02-26

**bridge-bot** 11:22
<casparschwa> Forwarded from casparschwa: https://www.youtube.com/watch?v=Rpq2E0l2nz4

**bridge-bot** 15:10
<shemnon> Did we set a time for meeting #3?

**bridge-bot** 16:22
<davidecrapis> Not yet. I was thinking to target the week after next to share updates on the research side (re @shemnon: Did we set a time for meeting #3?)

**bridge-bot** 16:23
<davidecrapis> Does anyone have more short term dev related topic that would like to discuss?


### 2025-03-08

**bridge-bot** 01:11
<aelowsson> Be alert to new joiners in this group sending vague recruit messages, not engaging.

**bridge-bot** 01:15
<lepsoe> Yes, I just got one from Kato above, if anyone else got that, I suggest we ban them

**bridge-bot** 01:16
<aelowsson> Yes please

**bridge-bot** 01:17
<aelowsson> 3ilzix specifically

**bridge-bot** 01:35
<alexanderlhicks> Same here

**bridge-bot** 01:39
<aseoconnor> same. (re @lepsoe: Yes, I just got one from Kato above, if anyone else got that, I suggest we ban them)

**bridge-bot** 04:22
<davidecrapis> Banned

**bridge-bot** 04:22
<davidecrapis> Thanks for flagging


### 2025-03-18

**bridge-bot** 11:51
<ivokub> Hi all - I just saw this working group. I'm with Linea and we're interested in aligning EVM gas costs with actual proving costs. I finished yesterday a summary on the hash proving cost overhead compared to "average-block" proving cost. The writeup is available at https://hackmd.io/@ivokub/H1t9SIg2kl.

**bridge-bot** 17:52
<davidecrapis> this is very interesting and concrete analysis ivo, do you want to give a brief presentation of it (5-7min) in the next breakout? (re @ivokub: Hi all - I just saw this working group. I'm with Linea and we're interested in aligning EVM gas costs with actual proving costs. I finished yesterday a summary on the hash proving cost overhead compared to "average-block" proving cost. The writeup is available at https://hackmd.io/@ivokub/H1t9SIg2kl.)

**bridge-bot** 17:53
<davidecrapis> just scheduled next breakout for next Wed Mar 26, 2025, 16:00 UTC

https://github.com/ethereum/pm/issues/1391

**bridge-bot** 17:54
<davidecrapis> pls comment to the issue or here with any topic you would like to discuss, we will finalize the agenda in the coming days

**bridge-bot** 19:28
<thogard> Do you foresee zk rollup opcode costs diverging from L1 opcode costs to account for this? (re @ivokub: Hi all - I just saw this working group. I'm with Linea and we're interested in aligning EVM gas costs with actual proving costs. I finished yesterday a summary on the hash proving cost overhead compared to "average-block" proving cost. The writeup is available at https://hackmd.io/@ivokub/H1t9SIg2kl.)

**bridge-bot** 19:35
<chfast> This report suggest that blake2bf is unused, but this is actually not true (https://etherscan.io/address/0x0000000000000000000000000000000000000009/advanced#internaltx). So either your sample of transactions is too small, or you collected the data incorrectly, or etherscan is wrong. (re @ivokub: Hi all - I just saw this working group. I'm with Linea and we're interested in aligning EVM gas costs with actual proving costs. I finished yesterday a summary on the hash proving cost overhead compared to "average-block" proving cost. The writeup is available at https://hackmd.io/@ivokub/H1t9SIg2kl.)

**bridge-bot** 20:19
<ivokub> That would be great - I'll comment on the issue. (re @davidecrapis: this is very interesting and concrete analysis ivo, do you want to give a brief presentation of it (5-7min) in the next breakout?)

**bridge-bot** 20:22
<ivokub> This may happen - there are a few rollup improvement proposals for unifying the different discrepancies rollups have (for example L1SLOAD seems to get a bit of traction https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7728.md). But with proposed `EXECUTE` precompile it may become important that the proving cost corresponds to the hash cost, so I think there could be interest both for L1 and zk-L2s (re @thogard: Do you foresee zk rollup opcode costs diverging from L1 opcode costs to account for this?)

**bridge-bot** 20:26
<thogard> Hmm. I think it would be very unfortunate if Ethereum L1 apps had to subsidize the gas cost of zk L2s by paying zk-proof-based gas costs for hashing functions that don’t need to be proved.

**bridge-bot** 20:26
<thogard> Maybe the cost difference could be altered only inside of the execute precompile?

**bridge-bot** 20:27
<thogard> Although I may be misunderstanding how that’s used.

**bridge-bot** 20:27
<ivokub> Yup, I sampled 670 blocks 21733089-21733759 which contain a bit more than 100k transactions. The goal was to prove all the blocks and having significantly more blocks would have increased the proving time. When I'm looking at the linked list then it seems the sender seems to be 0x71518580f36FeCEFfE0721F06bA4703218cD7F63, this sender has only a single transaction within the sampled range 0x31b5c97fcea72cab8c87c447ef86d8ccf53eab90a704721d36f5eb4aa37208cd which doesn't contain blake2f precompile call. So I guess it just wasn't in my sample (re @chfast: This report suggest that blake2bf is unused, but this is actually not true (https://etherscan.io/address/0x0000000000000000000000000000000000000009/advanced#internaltx). So either your sample of transactions is too small, or you collected the data incorrectly, or etherscan is wrong.)

**bridge-bot** 20:30
<ivokub> Indeed - I also tried to trace all the transactions to see how much gas is actually spent in the transactions. For keccak hash it is about 0.59% of total gas used (on average), so repricing the hash function gas wouldn't affect total gas usage that much considering the proposed 3x increase. (re @thogard: Hmm. I think it would be very unfortunate if Ethereum L1 apps had to subsidize the gas cost of zk L2s by paying zk-proof-based gas costs for hashing functions that don’t need to be proved.)

**bridge-bot** 20:31
<thogard> I’d caution against using a smoothed-out average

**bridge-bot** 20:31
<ivokub> This could be an option - but would mean that the precompile pricing would become a lot more difficult. Currently it is proposed as `gas_used*gas_price` (re @thogard: Maybe the cost difference could be altered only inside of the execute precompile?)

**bridge-bot** 20:31
<thogard> Things like verifying a merkle proof would get hit hard. Many other apps wouldn’t be affected at all

**bridge-bot** 20:32
<ivokub> Completely agree! I also looked at transactions, senders and receivers which use the most gas. The maximum hash function gas usage was at 6% for total transaction gas usage. (re @thogard: I’d caution against using a smoothed-out average)

**bridge-bot** 20:34
<thogard> Hmm. Thats actually not too bad - I was expecting higher. I guess Sstore remains king since you wouldn’t really ever hash something without reading or writing to storage (re @ivokub: Completely agree! I also looked at transactions, senders and receivers which use the most gas. The maximum hash function gas usage was at 6% for total transaction gas usage.)

**bridge-bot** 20:34
<ivokub> Indeed - for this the possible mitigation would be to redefine the dynamic gas computation mechanism - keccak internally works on 136byte rounds (keccak permutation rate), but we price them according to 32-byte word lengths. Proving wise it doesn't make a difference if we run keccak-f permutation on 64-byte or 128-byte input, so the applications can potentially use wider Merkle trees, requiring less keccak calls (re @thogard: Things like verifying a merkle proof would get hit hard. Many other apps wouldn’t be affected at all)

**bridge-bot** 20:37
<ivokub> I need to leave now, it is already late here, but the questions are spot on. I'd love to explain further at the next call and also in the chat


### 2025-03-19

**bridge-bot** 08:20
<chfast> I think we are moving two different things at a time.

The gas reprising will decrease gas cost for EVM computation by ~3x (because this is heavily overpriced currently).

The proposal for hash functions also wants to increase the gas cost by ~3x. So it's enough to just do the first thing.
[attachment: file_7.jpg]

**bridge-bot** 08:20
<chfast> I think we are moving two different things at the same time.

The gas reprising will decrease gas cost for EVM computation by ~3x (because this is heavily overpriced currently).

The proposal for hash functions also wants to increase the gas cost by ~3x. So it's enough to just do the first thing.
[attachment: file_7.jpg]

**bridge-bot** 10:17
<ivokub> Indeed it would be somewhat equivalent for Keccak if we would cheapen primitive opcodes instead. But for example in https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/gas-schedule-proposal.md in the "radical gas schedule" proposal Keccak dynamic cost would stay the same, but not SHA2 and RipeMD. Shouldn't they stay the same as well or is there also some other proposal? (re @chfast: I think we are moving two different things at the same time.

The gas reprising will decrease gas cost for EVM computation by ~3x (because this is heavily overpriced currently).

The proposal for hash functions also wants to increase the gas cost by ~3x. So it's enough to just do the first thing.)

**bridge-bot** 10:42
<chfast> They follow a very specific method of figuring out optimal costs. And this is great. But we can add other criteria. E.g. I'm in favor of keeping ripemd costs unchanged or even higher (re @ivokub: Indeed it would be somewhat equivalent for Keccak if we would cheapen primitive opcodes instead. But for example in https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/gas-schedule-proposal.md in the "radical gas schedule" proposal Keccak dynamic cost would stay the same, but not SHA2 and RipeMD. Shouldn't they stay the same as well or is there also some other proposal?)

**bridge-bot** 17:18
<davidecrapis> this is a good observation. it can be beneficial to make specifying gas costs more flexible so that an optimistic rollup in the future can potentially change it to align more with the actual costs.

going through the repricing exercise proposed by @jacekglen will require some work but will set us up to make changes more agile if we do it right (re @thogard: Hmm. I think it would be very unfortunate if Ethereum L1 apps had to subsidize the gas cost of zk L2s by paying zk-proof-based gas costs for hashing functions that don’t need to be proved.)

**bridge-bot** 17:18
<davidecrapis> fyi this is the latest version of the repricing eip (to be merged)
https://github.com/ethereum/EIPs/blob/064ea88887f0c5893df4bfc81aee5128ebf7dcd0/EIPS/eip-7904.md (re @ivokub: Indeed it would be somewhat equivalent for Keccak if we would cheapen primitive opcodes instead. But for example in https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/gas-schedule-proposal.md in the "radical gas schedule" proposal Keccak dynamic cost would stay the same, but not SHA2 and RipeMD. Shouldn't they stay the same as well or is there also some other proposal?)

**bridge-bot** 18:56
<shemnon> Can we get the old parameter values in the table side by side so we can compare?  As well as the forumulas, or an in-eip notation that these did not change and are present for comprehension. Also, a calculated post-change cost in the opcodes table would help increase comprehension.  leaving data_word_size and memory_expansion_cost are fine, but I think address_access_cost should be expanded pre and post?

**bridge-bot** 18:57
<shemnon> Also, I think there needs to be some more discussion in the rationale about the relative ratio of compute cost to storage cost, as a counter to "why not just raise the gas limit?"

**bridge-bot** 19:04
<notnotstorm_p> I looked at this recently using state read and state diff traces. for ethereum block range from 20M to 21M came to rough estimates of:
- contract storage writes = 31% of all gas
- contract storage reads = 15% of all gas
- balance reads and writes = 8% of all gas
- base tx gas (21000 per) = 22% of all gas
- calldata bytes = 2% of all gas
- new account creation = 2% of all gas

^ most of these are all lower bounds because you can look at cold reads easily, but there are also warm reads/writes that dont show up in the various state traces. there are also some gas refunds not accounted for because those are more complicated

100% minus those values would thus be a rough ceiling on "computation". I would file most of those line items as "storage" except for calldata and base tx gas. so 20% ish for computation and 56% ish for storage. the separation between storage and computation is also not entirely clean when you consider things like needing to merklize using disk+cpu and the base 21000 tx cost consuming a bit of every hardware resource. this was also a rough estimate, happy to share the methodology for replication if we want to use these numbers for making actual important decisions (re @shemnon: Also, I think there needs to be some more discussion in the rationale about the relative ratio of compute cost to storage cost, as a counter to "why not just raise the gas limit?")

**bridge-bot** 19:35
<shemnon> The multiple calls to memory at 60M block number is actaully very concerning, that's 5 GiB of memory in an attack scenario (assuming 32 byte words).  can you link to the opcodes that created that table? Is it time to go to a liniar model for memory?

**bridge-bot** 20:34
<ben_a_adams> https://eips.ethereum.org/EIPS/eip-7825 (re @shemnon: The multiple calls to memory at 60M block number is actaully very concerning, that's 5 GiB of memory in an attack scenario (assuming 32 byte words).  can you link to the opcodes that created that table? Is it time to go to a liniar model for memory?)

**bridge-bot** 20:35
<ben_a_adams> Maybe bring it down in line with repricing also

**bridge-bot** 20:37
<chfast> I never commented, but this idea is good to me as the way to limit the worst cases. (re @ben_a_adams: https://eips.ethereum.org/EIPS/eip-7825)

**bridge-bot** 20:39
<ben_a_adams> Even whole block txs don't seem good; but we allow it currently. So guess would need to analyse history to go lower (re @chfast: I never commented, but this idea is good to me as the way to limit the worst cases.)

**bridge-bot** 21:21
<shemnon> Sill 2 GiB at 30M gas.  We can't give the first half KiB of memory out that cheaply (1 gas)


### 2025-03-24

**bridge-bot** 09:24
<misilva73> Hi all! 
I am working on an empirical analysis related to the multidimensional gas model. A part of it involves breaking down the gas cost of each opcode into the corresponding resources, i.e., compute, history growth, state growth, address access, block size, bloom topics, and memory. Some opcodes are straightforward; e.g., the ADD opcode only uses compute, so we can assign its full cost of 3 gas units to the compute resource. However, some opcodes use multiple resources, and it is unclear from their gas cost formula how the total cost is distributed among the various resources. I assume these formulas came from summing the estimated costs among the various resources, but I have not found such an analysis.
I summarized the information I gathered in this spreadsheet: https://docs.google.com/spreadsheets/d/17sL4mPbDZEtDAH2i0eG0YlzT8x4k88Jq3YhyE379m1w/edit?usp=sharing. The yellow rows are my guesses, and the red rows are the ones I am not sure how to split. Does anyone know how to fill in the red rows? Or can you point to the person most likely to know?
Thanks for the help!

**bridge-bot** 12:28
<chfast> It simply isn't. These are just arbitrary constants assigned 10 years ago. There is no any deeper meaning to them, no hidden dimensions, etc.

Also the assumption that the current values are fair or correct is wrong. (re @misilva73: Hi all! 
I am working on an empirical analysis related to the multidimensional gas model. A part of it involves breaking down the gas cost of each opcode into the corresponding resources, i.e., compute, history growth, state growth, address access, block size, bloom topics, and memory. Some opcodes are straightforward; e.g., the ADD opcode only uses compute, so we can assign its full cost of 3 gas units to the compute resource. However, some opcodes use multiple resources, and it is unclear from their gas cost formula how the total cost is distributed among the various resources. I assume these formulas came from summing the estimated costs among the various resources, but I have not found such an analysis.
I summarized the information I gathered in this spreadsheet: https://docs.google.com/spreadsheets/d/17sL4mPbDZEtDAH2i0eG0YlzT8x4k88Jq3YhyE379m1w/edit?usp=sharing. The yellow rows are my guesses, and the red rows are the ones I am not sure how to split. Does anyone know how to fill in the red rows? Or can you point to the person most likely to know?
Thanks for the help!)

**bridge-bot** 13:23
<Relyt29> Hi,

I've been working on this exact same problem and I have a doc very similar to this on Offchain Labs's private document platform, I'll dm you separately about how to get you access to what I have written down for the opcodes that use multiple resources, maybe we can collaborate (re @misilva73: Hi all! 
I am working on an empirical analysis related to the multidimensional gas model. A part of it involves breaking down the gas cost of each opcode into the corresponding resources, i.e., compute, history growth, state growth, address access, block size, bloom topics, and memory. Some opcodes are straightforward; e.g., the ADD opcode only uses compute, so we can assign its full cost of 3 gas units to the compute resource. However, some opcodes use multiple resources, and it is unclear from their gas cost formula how the total cost is distributed among the various resources. I assume these formulas came from summing the estimated costs among the various resources, but I have not found such an analysis.
I summarized the information I gathered in this spreadsheet: https://docs.google.com/spreadsheets/d/17sL4mPbDZEtDAH2i0eG0YlzT8x4k88Jq3YhyE379m1w/edit?usp=sharing. The yellow rows are my guesses, and the red rows are the ones I am not sure how to split. Does anyone know how to fill in the red rows? Or can you point to the person most likely to know?
Thanks for the help!)

**bridge-bot** 20:42
<davidecrapis>
[attachment: file_8.jpg]

**bridge-bot** 20:42
<davidecrapis> updated agenda for Wednesday

**bridge-bot** 20:42
<davidecrapis> we have room for 1-2 more topics. pls comment in the issue or here if you'd like to be added


### 2025-03-25

**bridge-bot** 15:24
<shemnon> I'd like to get a tempurature check on the call for a gas model for memory that is paged instead of linear.

**bridge-bot** 15:48
<raxhvl> One use case is that this makes garbage collection in high level language easier, one strategy could be to write ephemeral variables to a specific page that can be periodically cleaned up (re @shemnon: I'd like to get a tempurature check on the call for a gas model for memory that is paged instead of linear.)

**bridge-bot** 19:04
<davidecrapis> added to agenda

**bridge-bot** 19:05
<davidecrapis> also here is the zoom link for tomorrow's call, starting at 16 UTC:
https://ethereumfoundation.zoom.us/j/85416504410?pwd=dN7brorXcG393JfYHsRrfVUyZK972k.1


### 2025-03-26

**bridge-bot** 15:30
<shemnon> quick notes on a possible paged memory costing model - https://hackmd.io/@shemnon/paged-gas-costing

**bridge-bot** 15:41
<davidecrapis> ty! (re @shemnon: quick notes on a possible paged memory costing model - https://hackmd.io/@shemnon/paged-gas-costing)

**bridge-bot** 15:41
<davidecrapis> reminder that the call will start in 20min (re @davidecrapis: also here is the zoom link for tomorrow's call, starting at 16 UTC:
https://ethereumfoundation.zoom.us/j/85416504410?pwd=dN7brorXcG393JfYHsRrfVUyZK972k.1)


### 2025-03-27

**bridge-bot** 09:30
<ben_a_adams> One feedback on memory costs and why limiting is important, is it not just Blocks, but opens up a DoS attack on JsonRpc; as would potentially be running many eth_calls concurrently (doesn't mean it has to start expensive tho) (re @shemnon: quick notes on a possible paged memory costing model - https://hackmd.io/@shemnon/paged-gas-costing)

**bridge-bot** 09:31
<casparschwa> The recording is up: https://youtube.com/live/vV2UlSMlr6E

**big_tech_sux** 14:12
https://github.com/ethereum/EIPs/pull/9556 since danno said this could take some months for him to get time to investigate, i wanted to get moving on this so i've gone ahead opened an EIP for improving memory costs (paging <@403707149043105803> btw and lmk if you'd like to be added as a co-author)


### 2025-04-04

**big_tech_sux** 16:10
https://ethereum-magicians.org/t/eip-linear-page-based-memory-costing/23290/4 can i get a bit of feedback here? do people prefer 1 or 4?


### 2025-04-15

**bridge-bot** 12:59
<shemnon> Is there a next meeting scheduled?  Is this meeting on a 4 week cadence?

**bridge-bot** 14:19
<davidecrapis> re: **@shemnon**
> Is there a next meeting scheduled?  Is this meeting on a 4 week cadence?
We don’t have the next meeting scheduled yet. Let me find a time that works

Would you like to add memory cost discussion to the agenda?

**bridge-bot** 14:20
<shemnon> That needs discussion, yes.  But is it the only topic that would be ready?  If there is no progress on other subjects we should probably wait.

**bridge-bot** 14:26
<davidecrapis> Another potential topic would be discussing the two min blob price eips,  7762 and 7918

I know we said last time that this is not strictly EVM pricing but Ethereum resource pricing more broadly. How do you feel about including these topics?

**bridge-bot** 14:28
<davidecrapis> Will also do a check on other potential topics

For the group: please post here if there’s anything you’d like to discuss in the next call

**bridge-bot** 14:33
<shemnon> blob pricing feels a bit like scope creep, but I'm not sure what other group they would land in.  My main concern is that it involves more economics than engineering, and that we may not have the right experts on the call.


### 2025-04-25

**bridge-bot** 03:33
<davidecrapis> hi all, i'd like to propose to do the next call on

Monday May 5, at 4pm UTC

**bridge-bot** 03:34
<davidecrapis> as the current agenda we can have
- danno on memory cost
- ansgar on upcoming EL changes (he will also give a longer presentation on this at the research call later that week)

**bridge-bot** 03:36
<davidecrapis> and i was also thinking that it could be interesting to have a discussion on the risc-v proposal from vitalik shared earlier this week

https://ethereum-magicians.org/t/long-term-l1-execution-layer-proposal-replace-the-evm-with-risc-v/23617

**bridge-bot** 03:38
<davidecrapis> especially dive into potential benefits as it relates to resource prices for both proving and execution

**bridge-bot** 03:38
<davidecrapis> lmk your thoughts, will create the issue in the next few days if that sounds good

**bridge-bot** 04:02
<timbeiko> re: **@davidecrapis**
> hi all, i'd like to propose to do the next call on

Monday Mar 5, at 4pm UTC
May 5 😄?


### 2025-04-27

**bridge-bot** 18:45
<davidecrapis> https://github.com/ethereum/pm/issues/1504

**bridge-bot** 18:46
<davidecrapis> re: **@davidecrapis**
> as the current agenda we can have
- danno on memory cost
- ansgar on upcoming EL changes (he will also give a longer presentation on this at the research call later that week)
sheduled w/ these initial topics. pls comment here or in issue with anything else you'd like to discuss!


### 2025-05-01

**jacek.glen** 11:18
Ahead of our meeting on Monday, I've added some thoughts and analysis on the effects of EIP-7904 (General Repricing): https://ethereum-magicians.org/t/eip-7904-gas-cost-repricing-to-reflect-computational-complexity/23067/4
Please have a read and let me know your thoughts

**bridge-bot** 11:41
<gakonst> Haven't been able to engage with this group yet but wanted to share I am deeply appreciative of this workstream and Reth wants to support this / go ham


### 2025-05-02

**bridge-bot** 03:15
<davidecrapis> re: **@gakonst**
> Haven't been able to engage with this group yet but wanted to share I am deeply appreciative of this workstream and Reth wants to support this / go ham
Thanks! We’ve been mainly focusing on two things

- trying to move forward changes in the short term, such as gas repricings for example 

- have some early discussions on bigger changes, such as multidimensional pricing, how things change if we account for proving costs. This is the more researchy part


### 2025-05-04

**bridge-bot** 17:00
<shemnon> Meeting isn't on Ethereum's main calendar

**bridge-bot** 21:19
<sophiagold0> re: **@shemnon**
> Meeting isn't on Ethereum's main calendar
I tried bringing up before that the bot missed it for some reason. Just added it manually because I personally keep forgetting and scheduling things over it. No zoom link yet

**bridge-bot** 21:27
<NicolasCsgy> Ah sorry the bot was down when the topic was created. I ran the script manually

**bridge-bot** 21:27
<NicolasCsgy> Forwarded from ACD_ethereum: *EVM Resource Pricing Breakout #4, May 5, 2025*

*Links:*
• Discourse Topic (https://ethereum-magicians.org/t/24040)
• GitHub Issue (https://github.com/ethereum/pm/issues/1504)
• Google Calendar (https://www.google.com/calendar/event?eid=Z2JjNXRnZzk4OWU5Z280ZWg4bG4zamhzZGcgY191cGFvZm9uZzhtZ3JtcmtlZ243aWM3aGs1c0Bn)

**bridge-bot** 21:30
<NicolasCsgy> re: **@sophiagold0**
> I tried bringing up before that the bot missed it for some reason. Just added it manually because I personally keep forgetting and scheduling things over it. No zoom link yet
Should be good I forwarded you the details and the zoom link is on the calendar invite

**bridge-bot** 21:32
<sophiagold0> Thank you!


### 2025-05-05

**bridge-bot** 00:54
<gakonst> IMO multi dim pricing is premature optimization atm, esp given mempool ordering rules becoming harder to optimize over N vs 1

I'd focus all resources on proposing a few gas schedules and benchmarking their cputime/gas, ideally building up to a tool similar To Daniel's work in this paper: https://arxiv.org/abs/1909.07220

**bridge-bot** 00:55
<shemnon> Have you read the presentations from previous sessions?

**bridge-bot** 00:59
<gakonst> re: **@shemnon**
> Have you read the presentations from previous sessions?
Just this deck https://docs.google.com/presentation/d/1dSNP_P2S_sekAp10G0AOyLkOnnQayE3i4nEfagOWxPs/mobilepresent?slide=id.g343b43592af_0_110 and this https://docs.google.com/presentation/d/1hYzQsDu7cZpsZ6od31nG4vOaGYPjThEFCH5Z4TWRGJA/mobilepresent?slide=id.g343b43592af_0_110

**bridge-bot** 00:59
<gakonst> re: **@gakonst**
> Just this deck https://docs.google.com/presentation/d/1dSNP_P2S_sekAp10G0AOyLkOnnQayE3i4nEfagOWxPs/mobilepresent?slide=id.g343b43592af_0_110 and this https://docs.google.com/presentation/d/1hYzQsDu7cZpsZ6od31nG4vOaGYPjThEFCH5Z4TWRGJA/mobilepresent?slide=id.g343b43592af_0_110
What else should I read?

**bridge-bot** 01:00
<gakonst> I think the mem repricing is also impt but know less about it atm

**bridge-bot** 01:01
<shemnon> That's the same presentation twice, but it is the outcome of such a cputime/gas benchmarking.

**bridge-bot** 01:02
<shemnon> Here's code as well - https://github.com/NethermindEth/gas-benchmarks

**bridge-bot** 01:04
<shemnon> Most of the multi-dim discussions have been in calldata repricing and block-level access list, via refunds.  Variable gas prices in the EVM haven't had serious discussion, so most of the dimensions won't impact block building as the tx evals will be stable or result in eth refunds rathter than gas refunds inside the TX.

**bridge-bot** 01:06
<shemnon> We've only got summary notes for call 1, shoujld throw an AI agsint the rest.

**bridge-bot** 01:10
<gakonst> Roger awesome stuff. Will revert! Thx.

**bridge-bot** 03:32
<thogard> re: **@gakonst**
> IMO multi dim pricing is premature optimization atm, esp given mempool ordering rules becoming harder to optimize over N vs 1

I'd focus all resources on proposing a few gas schedules and benchmarking their cputime/gas, ideally building up to a tool similar To Daniel's work in this paper: https://arxiv.org/abs/1909.07220
Can you elaborate on what you mean by 'mempool ordering rules becoming harder to optimize over N vs 1'? Are you referring to the resource usage of having to sort all the txs in the local mempool (resource usage being superlinear with number of txs), DDoS mitigations (spam reduction / deduplication), or something else?

**bridge-bot** 03:37
<shemnon> I may miss the meeting tomorrow.  High school graduation for my child means there are things I have to do in-person tomorow in preperation, and the meeting is right in the middile of the school morning here.

My notes on paged memory, so those on the call can discuss in case I am absent - https://notes.ethereum.org/@shemnon/paged-memory

**_shemnon** 03:39
A couple of other discussion points:
* what are we targeting for Glamsterdam?
* Should we get a standard "gas schedule" configuration, containing config params, values, algorithm switches, etc. that clients should use.
  * This may be useful for native rollup around fork transitions for when the proven block is on the old fork

**funnygiulio** 11:01
I think dim calldata pricing for glamsterdam is premature

**funnygiulio** 11:04
I think at Glamsterdam the main focus will (just talking about scaling because I assume this channel still optimizes for it) be full EIP-4444 (1-year window or less) and just simple re-repricings of potentially overpriced opcodes like we are doing for calldata pricing and modexp in fusaka

**funnygiulio** 11:05
Personally, I am not exactly a fan of dim pricing because I think it gives really diminishing returns that migth be relevant in rare exoteric situations and adds significant complexity for very little reward, cool on paper but it is not a great UX-leap. happy to be proven wrong here btw

**bridge-bot** 11:06
<FunnyGiulio> ah this has a tg

**bridge-bot** 14:19
<notnotstorm_p> re: **@evm_pricing_bot**
> <funnygiulio> [reply]: I think dim calldata pricing for glamsterdam is premature
I think this depends on how much we are bottlenecked on bandwidth

- scenario 1: the max block bytesize is small enough relative to the gas limit that it frequently gets reached
- scenario 2: the max block bytesize is large enough relative to the gas limit that it almost never gets reached

vitalik raised a good point that fee markets revert to first price auctions in scenario 1. this harms ux for landing txs onchain

so whether we'll want calldata dim depends on the ratio (max block bytesize):(gas limit). max block bytesize is also a pretty inflexible constraint based on validator bandwidth

**bridge-bot** 14:26
<pgarimidi> if multidim pricing is implemented I think you want the user ux to look the same as today in terms of just bidding a max willingness to pay and a priority fee. you just change the priority fee to always be pay as bid instead of metered by gas usage, there’s pretty little reason to make the user submit an n-dimensional bid

**sky.cactus** 14:29
I wonder if it would be possible to have upcoming block builders commit to a min priority fee they will accept in some way.  Since most blocks aren't full, builders include any transaction that meets their min priority fee requirement.

**sky.cactus** 14:30
I guess one problem here is that the min priority fee *shouldn't* actually be static, it should be a function of block fullness (the fuller the block, the higher the min priority fee to account for the risk of loss due to block not propagating fast enough).

**sky.cactus** 14:30
If there was a way to telegraph though, then we wouldn't even have to ask users for priority fees, and they could be multidimensional and automatically handled by the client based on upcoming builder telegraphs.

**bridge-bot** 15:40
<FunnyGiulio> re: **@notnotstorm_p**
> I think this depends on how much we are bottlenecked on bandwidth

- scenario 1: the max block bytesize is small enough relative to the gas limit that it frequently gets reached
- scenario 2: the max block bytesize is large enough relative to the gas limit that it almost never gets reached

vitalik raised a good point that fee markets revert to first price auctions in scenario 1. this harms ux for landing txs onchain

so whether we'll want calldata dim depends on the ratio (max block bytesize):(gas limit). max block bytesize is also a pretty inflexible constraint based on validator bandwidth
premature != should never happen.

I am saying I do not see an immediate need for it

**bridge-bot** 15:43
<davidecrapis> re: **@shemnon**
> I may miss the meeting tomorrow.  High school graduation for my child means there are things I have to do in-person tomorow in preperation, and the meeting is right in the middile of the school morning here.

My notes on paged memory, so those on the call can discuss in case I am absent - https://notes.ethereum.org/@shemnon/paged-memory
@shemnon any update on whether you’ll make it? Any volunteer to guide the discussion on mem gas costs otherwise?

**bridge-bot** 15:45
<shemnon> I'll be out.  Also, I don't want school admins see me using a phone on campus, so I will be offline.  My school district's mobile phone policies when class is in session are very Luddite.

**bridge-bot** 15:46
<notnotstorm_p> re: **@FunnyGiulio**
> premature != should never happen.

I am saying I do not see an immediate need for it
it might or might not be premature, depending on how high the gas limit is at glamsterdam. if the gas limit is really high at that point then we might want it in glamsterdam

**bridge-bot** 15:51
<davidecrapis> call will start in 10min https://ethereumfoundation.zoom.us/j/89586034677?pwd=xYobnxGJ48BG1naeYZUFP4DyxYxTEA.1

**bridge-bot** 15:52
<davidecrapis> we may have a shorter discussion than usual today, but ansgar wanted to give some thoughts on EL roadmap, so there could be interesting discussion


### 2025-05-07

**bridge-bot** 09:20
<chfast> Have we considered bumping all gas costs 10x up front to have more leg room for adjusting costs for the cheapest instructions. It worries me that we will completely disable strength reduction incentives for compilers if every instruction cost 1. It may have negative impact of the actual throughput of the network.

https://en.wikipedia.org/wiki/Strength_reduction

**bridge-bot** 19:02
<sophiagold0> re: **@chfast**
> Have we considered bumping all gas costs 10x up front to have more leg room for adjusting costs for the cheapest instructions. It worries me that we will completely disable strength reduction incentives for compilers if every instruction cost 1. It may have negative impact of the actual throughput of the network.

https://en.wikipedia.org/wiki/Strength_reduction
I think that was mentioned initially, but the only point would be if the variance between the opcodes rounded to 1 was high enough to justify it. Is strength reduction really possible with the compute opcodes priced correctly?

**bridge-bot** 21:20
<chfast> re: **@sophiagold0**
> I think that was mentioned initially, but the only point would be if the variance between the opcodes rounded to 1 was high enough to justify it. Is strength reduction really possible with the compute opcodes priced correctly?
It is done already following the current gas costs, e.g. `div(x, 2)` is replaced with `shr(1, x)` by solidity.

**bridge-bot** 21:22
<chfast> And `mul(x, 2)` is replaced with `shl(1, x)`. Kinda incorrectly because it should do `add(x, x)` instead 🤷‍♂


### 2025-05-14

**robocopsgonemad** 18:26
are the slides shown on the research call this morning available?

**robocopsgonemad** 18:26
curious about the current proposed gas repricings

**bridge-bot** 18:55
<notnotstorm_p> re: **@evm_pricing_bot**
> <Justin Florentine> curious about the current proposed gas repricings
https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/gas-schedule-proposal.md


### 2025-05-17

**bridge-bot** 21:28
<gakonst> BTW where are people on keeping warm reads priced at the single block vs TX level?

**bridge-bot** 21:29
<gakonst> Saw the awesome deck from the research call

**bridge-bot** 21:30
<gakonst> Wasn't sure if this improvement took that into account as a possible further improvement
[attachment: file_9.jpg]

**bridge-bot** 21:30
<gakonst> Wasn't sure if this table took that into account as a possible further improvement
[attachment: file_9.jpg]

**bridge-bot** 21:32
<shemnon> The main sticking point is whether the first reference has a penalty or if all get the same discount.  Same discount is better for parallel eval.  

Then it could only reliably be done as an end of block rebate.  Changing the price in-vm requires foreknowledge of all executions, and could have some unstable states with gas introspection allowed.

**bridge-bot** 21:32
<shemnon> Possible, but block level access lists has most of the mental space occupied.

**bridge-bot** 21:35
<gakonst> re: **@shemnon**
> Possible, but block level access lists has most of the mental space occupied.
Dumb Q if we do block level access lists, are all reads to users charged as warm?

**bridge-bot** 21:35
<shemnon> No.  It just speeds up execution.

**bridge-bot** 21:36
<shemnon> We would still need to know how many contracts access which slots.  Fairly low overhead if the end of block rebate mechanism is used.

**bridge-bot** 21:36
<gakonst> I guess I have similar Q for writes/SSTOREs, given in practice it's done with a write-through cache, during live sync the data goes to memory and gets batch flushed to disk periodically -- the idea of making the same block SSTORE much cheaper a la TSTORE if it's not allocating new storage (I know Ben A has talked about it too)

**bridge-bot** 21:37
<gakonst> re: **@shemnon**
> The main sticking point is whether the first reference has a penalty or if all get the same discount.  Same discount is better for parallel eval.  

Then it could only reliably be done as an end of block rebate.  Changing the price in-vm requires foreknowledge of all executions, and could have some unstable states with gas introspection allowed.
Gotcha, yep makes sense. Seems fine to me if you penalize the first one, given it's probably the one with the most MEV? And  the parallel eval I think might be solvable with smart engineering but I see the point you're making.

**bridge-bot** 21:37
<shemnon> That's what the cold cost coveres: the first read, then all of the trie branches, then the write.  The warm read/write should reflect the in-memory nature.

**bridge-bot** 21:38
<shemnon> How do we know who the first one is without in-order exeution?  Encoding the tx number is one option, bu introduces new ways to make blocks invalid by the assembler.

**bridge-bot** 21:39
<gakonst> re: **@shemnon**
> How do we know who the first one is without in-order exeution?  Encoding the tx number is one option, bu introduces new ways to make blocks invalid by the assembler.
You parallel execute, but you commit ordered!

**bridge-bot** 21:39
<shemnon> Plus it complicaed MEV if you are not sure if you will get the cold read penalty. Rebates make order more malliable and supports better mev.

**bridge-bot** 21:42
<shemnon> If the solution is rebates, then we can play games as to who plays how much. But I don't see a compelling technical reason to do anything but the simplest solution: equal reabates.

**bridge-bot** 21:45
<FunnyGiulio> I think that the effects on performance by pre-warming should justify a decrease in cost regardless. then if you want to apply a discount on warm reads then be it but a decrease in cost seems due at least

**bridge-bot** 21:55
<shemnon> Warm SLOADs were excluded from Jacek Glen's analysis (https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/report_stage_iii.md#recommendations), but I think it's this level of rigour that would be needed to pitch a lower cost for warm SLOAD and SSTOREs, not just vibes.

**bridge-bot** 21:55
<shemnon> And what we would be looking at I expect is "how much lower that 100 gas"

**bridge-bot** 21:56
<FunnyGiulio> re: **@shemnon**
> Warm SLOADs were excluded from Jacek Glen's analysis (https://github.com/imapp-pl/gas-cost-estimator/blob/master/docs/report_stage_iii.md#recommendations), but I think it's this level of rigour that would be needed to pitch a lower cost for warm SLOAD and SSTOREs, not just vibes.
yeah i agree. I am just saying that is likely we might look into repricing it as a 2nd order of effect of BALs

**bridge-bot** 21:56
<FunnyGiulio> not 100 though because although is a bit more amortized, it is not the best case anyway

**bridge-bot** 21:57
<shemnon> if twice a year forks are a thing, then that would likely put warm storage into the 26H2 fork once BAL is "in the wild" and we can validate assumptions.


### 2025-05-18

**bridge-bot** 00:15
<notnotstorm_p> re: **@shemnon**
> if twice a year forks are a thing, then that would likely put warm storage into the 26H2 fork once BAL is "in the wild" and we can validate assumptions.
what assumptions need to be validated here?

**bridge-bot** 00:16
<shemnon> That the wall-clock to gas ratios stay the same and don't show any explitable charateristics.

**bridge-bot** 00:16
<shemnon> The key assumption is what is measured will stay the same when we adjust the gas schedule.  Feels safe, but so did the gas schedule pre-broken-metere.  We need to see it in action with real data.  BAL changes things a bit.

**bridge-bot** 00:17
<shemnon> But for Jacek

**bridge-bot** 00:17
<shemnon> But for Jacek's proposals, a simple shadow fork with clients running the new schedule would suffice.

**bridge-bot** 00:18
<shemnon> Gas-per-second will change. but tps should be stable.  It's the TPS number we really need to keep an eye on.

**bridge-bot** 00:21
<notnotstorm_p> youre talking about block-level-warming or jacek's proposal or both?

how might block-level-warming lead to the issues you list?

**bridge-bot** 00:21
<shemnon> The rebates will change gas per second, just like jacek.  We need to make sure tps is constant after the repricing.

**bridge-bot** 00:22
<shemnon> Tps may improve, but I'm presuming a perf net style shakedown.

**bridge-bot** 00:24
<shemnon> Operation count is probably too much overhead and the workload is too variable.

**bridge-bot** 00:24
<notnotstorm_p> re: **@shemnon**
> The rebates will change gas per second, just like jacek.  We need to make sure tps is constant after the repricing.
it seems likely that tps will increase if you make a large portion of SLOAD's cheaper. this is the desired outcome

you're just saying, validate that the network can handle the performance levels, because it's in same ways similar to a gas limit increase?

**bridge-bot** 00:25
<shemnon> Gas schedule changes have burned in the past. Such validation runs should be standard practice.

**bridge-bot** 00:41
<notnotstorm_p> re: **@shemnon**
> Gas schedule changes have burned in the past. Such validation runs should be standard practice.
for block level warming can you think of any unique risks emerging beyond the concerns that normally show up in a typical gas limit increase?

afaict, block level warming would increase the amount that each opcode gets used per block. but the size of these increases will be bounded by gas limit and gas prices. so if we are already running a realistic perfnet that is X% faster than mainnet, that should alleviate most of the performance-related concerns

I'm a strong advocate of perfnets, just not sure what the unique risk is for block level warming is

**bridge-bot** 01:40
<shemnon> Each client now has a differnt approach to parallel execution, those will need to be re-tooled for block level warming (or ignoreing block level warming).  That's where the main performance risk is for BAL.

**bridge-bot** 01:41
<shemnon> A bulk pre-fetch is something the protocol has not really made easy before BAL. So that is new and potentially unique.

**bridge-bot** 01:41
<shemnon> I'm optimistic, but if there's issues that's a prime place to see it.

**bridge-bot** 01:58
<notnotstorm_p> ok I see. so there are also parallelism concerns. makes sense

**bridge-bot** 02:01
<notnotstorm_p> on a related note, is there a recent estimate of how much parallelism can help execuion speed for each client?

on last weeks research call it was mentioned that geth speeds 50% of time on evm execution rather than e.g. IO. I dont think reth is quite the same at least
[attachment: file_10.jpg]

**bridge-bot** 03:09
<shemnon> https://youtu.be/NAAybEFOSMs?si=_vbLotYKaBZtJ-04

**bridge-bot** 03:10
<shemnon> Gary's ethdenver talk on besu's parallelism.  It should have some numbers

**bridge-bot** 03:19
<siladu> https://github.com/hyperledger/besu/pull/7923#issuecomment-2500289265

> This new conflict detection improved the number of parallelized transactions from ~40% to ~60%.

**bridge-bot** 03:19
<siladu> https://x.com/Sei_FND/status/1872703032431133023

**bridge-bot** 08:12
<nero_eth> re: **@shemnon**
> Each client now has a differnt approach to parallel execution, those will need to be re-tooled for block level warming (or ignoreing block level warming).  That's where the main performance risk is for BAL.
Another benefit of BALs is that they allow you to statically determine who will pay the warming cost and who won’t. This makes it possible for the protocol to fairly distribute these costs before execution, whereas currently, we could only do so after execution.

**bridge-bot** 11:21
<shemnon> Ah.. I see the EIP is out, and contains a lot of differences from when i last saw it.  There is much more data than I anticipated and could be done in parallel while not amortizing the warming cost and sticking it with the first accessory.  Not what I anticipated based on prior discussions.  I would encourage everyone to read the EIP.

https://eips.ethereum.org/EIPS/eip-7928#specification

**bridge-bot** 11:45
<nero_eth> re: **@shemnon**
> Ah.. I see the EIP is out, and contains a lot of differences from when i last saw it.  There is much more data than I anticipated and could be done in parallel while not amortizing the warming cost and sticking it with the first accessory.  Not what I anticipated based on prior discussions.  I would encourage everyone to read the EIP.

https://eips.ethereum.org/EIPS/eip-7928#specification
This was the post exploring the design space:
https://ethresear.ch/t/block-level-access-lists-bals/22331

If we find out that adding pre-tx values would still make sense, we could still do so but the current desgin is "storage locations + post tx values + minimal state diff".

**bridge-bot** 11:52
<shemnon> And to be clear, the current EIP has zero impact on warm or cold storage access costs, correct?  It's all about the data structure and thus parallelization and pre-fetching of data?

**bridge-bot** 14:17
<ben_a_adams> re: **@gakonst**
> BTW where are people on keeping warm reads priced at the single block vs TX level?
block based warm reads (gas refunds) don't have any link to behaviour, is a luck of draw thing (based on what proposer does), so not great?

e.g. as a user of the chain, you aren't going to do anything different if pricing was changed that way (what a user does has no link to the outcome; so no user agency with them)

And makes sequencing txs harder; as order effects gas prices

implementation work > user reward

**bridge-bot** 17:12
<notnotstorm_p> re: **@nero_eth**
> Another benefit of BALs is that they allow you to statically determine who will pay the warming cost and who won’t. This makes it possible for the protocol to fairly distribute these costs before execution, whereas currently, we could only do so after execution.
do you have approximate #'s for how much these BAL's will increase bandwidth usage?

**bridge-bot** 18:32
<nero_eth> re: **@notnotstorm_p**
> do you have approximate #'s for how much these BAL's will increase bandwidth usage?
30-40 kib on avg. 
Worst-case block size remains the same though (block full of calldata).
There's a table at the bottom of the post comparing all the BAL variant and there sizes. We could make them even more efficient/smaller since then.

**bridge-bot** 19:19
<notnotstorm_p> nice!

it would be helpful to see the mean+worstcast SSZ encoded block size alongside, to show the % increase
[attachment: file_11.jpg]

**bridge-bot** 19:19
<nero_eth> re: **@notnotstorm_p**
> nice!

it would be helpful to see the mean+worstcast SSZ encoded block size alongside, to show the % increase
Good point yeah! Will add it


### 2025-05-19

**bridge-bot** 07:40
<nero_eth> For those interested in block-level access lists (BALs), there's a discord channel for further discussions:
https://discord.com/channels/595666850260713488/1364000387195076608/1364179021859913778

**daniellehrner** 09:13
For Besu, with optimistic parallel execution, it looks like this
[attachment: Screenshot_2025-05-19_at_11.12.20.png]

**daniellehrner** 09:13
https://hackmd.io/@8AY4P2cSSJaZliiRSkWAgw/r1TT4UUC1e


### 2025-06-04

**bridge-bot** 17:27
<thogard> For block-level warming, how would that even be feasible from an adversarial standpoint? This might have already been covered but my hunch is that the only way it’d workis if you gave all of the gas refunds  at the very end of the block - otherwise I could write two txs that lead to an impossibility result by having
- tx1 (if a!=warm, call b)
- tx2 (if b!=warm, call a)
(I’m oversimplifying the attack but you get the idea)

But storing all of the balance refunds and then doing them all the at the end of the block seems suboptimal from an engineering perspective…. A whole bunch of extra state writes.


### 2025-06-12

**bridge-bot** 07:13
<davidecrapis> hey all, we're having an informal gathering today at the berlin interop venue for those who are there. let's meet at 2:30pm by the food area on the 4th floor. intention is to say hi in person and share relevant things we're working on

**bridge-bot** 07:13
<davidecrapis> there is a lot of parallel progress in the past few days

**bridge-bot** 07:13
<davidecrapis> i will also schedule the June breakout soon, current target date is June 24th

**bridge-bot** 08:32
<ben_a_adams> re: **@thogard**
> For block-level warming, how would that even be feasible from an adversarial standpoint? This might have already been covered but my hunch is that the only way it’d workis if you gave all of the gas refunds  at the very end of the block - otherwise I could write two txs that lead to an impossibility result by having
- tx1 (if a!=warm, call b)
- tx2 (if b!=warm, call a)
(I’m oversimplifying the attack but you get the idea)

But storing all of the balance refunds and then doing them all the at the end of the block seems suboptimal from an engineering perspective…. A whole bunch of extra state writes.
For BALs there are no refunds; or do you mean the other proposal?

**bridge-bot** 18:38
<shemnon> I think this was in reference to https://eips.ethereum.org/EIPS/eip-7557, which is distinct but related to BAL.

**bridge-bot** 18:41
<shemnon> > But storing all of the balance refunds and then doing them all the at the end of the block seems suboptimal from an engineering perspective…. A whole bunch of extra state writes.

You don't calculate the MPT nor store to disk until after the post TX duties are done.  So no extra state writes as it's all in memory.  Around constantinople we stopped caring about sub-block MPT roots. There is no visibility in the code and the visibility in receipts was taken out as a performance improvement.

**bridge-bot** 19:07
<brianbland> re: **@shemnon**
> > But storing all of the balance refunds and then doing them all the at the end of the block seems suboptimal from an engineering perspective…. A whole bunch of extra state writes.

You don't calculate the MPT nor store to disk until after the post TX duties are done.  So no extra state writes as it's all in memory.  Around constantinople we stopped caring about sub-block MPT roots. There is no visibility in the code and the visibility in receipts was taken out as a performance improvement.
Even if the extra state writes aren't actually committed to disk until the end of the block, this still prevents optimistic calculation of the MPT intermediate hashes, as most account balances will once again change at the very end.

**bridge-bot** 19:14
<thogard> re: **@shemnon**
> > But storing all of the balance refunds and then doing them all the at the end of the block seems suboptimal from an engineering perspective…. A whole bunch of extra state writes.

You don't calculate the MPT nor store to disk until after the post TX duties are done.  So no extra state writes as it's all in memory.  Around constantinople we stopped caring about sub-block MPT roots. There is no visibility in the code and the visibility in receipts was taken out as a performance improvement.
that makes sense to me

**bridge-bot** 19:18
<shemnon> Adding in BAL makes it fully parallel as the full post state is known a priori, including projected balance changes.  At least for validation.  Block construction not so much.

**bridge-bot** 19:21
<thogard> could definitely mess with block builders - they'll have to add in extra safety measures. but i think it's a solvable problem

**bridge-bot** 19:22
<shemnon> Nothing 32 cores can't solve

**bridge-bot** 19:22
<shemnon>
[attachment: file_12.webp]


### 2025-06-17

**bridge-bot** 17:23
<davidecrapis> https://github.com/ethereum/pm/issues/1577

**bridge-bot** 17:24
<davidecrapis> pls comment there or here with anything else you'd like to add to agenda


### 2025-06-20

**bridge-bot** 16:33
<davidecrapis> re: **@davidecrapis**
> https://github.com/ethereum/pm/issues/1577
PSA: we moved the breakout to the following week — July 2 at the same time, as updated in the issue.

@adietrichs and I will introduce a few areas of focus for the glamsterdam fork, and then we'll have discussions on drafts & proposals for each of them.

Please comment with anything relevant, we will finalize the schedule by end of next week.


### 2025-06-26

**bridge-bot** 18:10
<davidecrapis> one topic on the agenda for next Wed is to present the proposal that @misilva73 and i just shared:

- https://ethresear.ch/t/a-practical-proposal-for-multidimensional-gas-metering/22668

- https://x.com/DavideCrapis/status/1938276714817458232

**bridge-bot** 18:11
<davidecrapis> is there anyone that wants to give a status update on the progress on testnets for fusaka after the interop related to resource mgmt/limits/opcodes?

**bridge-bot** 18:12
<davidecrapis> there was quite some work around performance and benchmarks that are relevant to this group

**bridge-bot** 18:13
<davidecrapis> plus it would be helpful as we try to consolidate the process of how we can coordinate similar work for glamsterdam in advance, as the focus there will be L1 scaling


### 2025-06-30

**bridge-bot** 08:14
<jacekglen> re: **@davidecrapis**
> is there anyone that wants to give a status update on the progress on testnets for fusaka after the interop related to resource mgmt/limits/opcodes?
I'd like to present the update on EIP-7904 General Repricing:
- BLS12-381 curve operations price 
- ECPAIRING precompile 
- client comparison and MGas/s calculations

**bridge-bot** 16:29
<davidecrapis> re: **@jacekglen**
> I'd like to present the update on EIP-7904 General Repricing:
- BLS12-381 curve operations price 
- ECPAIRING precompile 
- client comparison and MGas/s calculations
sounds great. we can also have a discussion on what is the best path to get this upgrade into the glamsterdam fork after your presentation

**bridge-bot** 19:19
<MarekM25> re: **@jacekglen**
> I'd like to present the update on EIP-7904 General Repricing:
- BLS12-381 curve operations price 
- ECPAIRING precompile 
- client comparison and MGas/s calculations
@marcin_d_s will provide a quick perfnet update :)


### 2025-07-01

**bridge-bot** 15:37
<davidecrapis> https://x.com/DavideCrapis/status/1940071906222424281

**bridge-bot** 15:37
<davidecrapis> looking forward to tomorrow

**bridge-bot** 15:37
<davidecrapis> we'll also have ansgar lead a discussion on priorities for glamsterdam

**bridge-bot** 15:39
<big_tech_sux> i have several EIPs i'd like to bring up for discussion, but i'm not sure if i can make it tmr due to being at ethcc

**bridge-bot** 16:27
<davidecrapis> re: **@big_tech_sux**
> i have several EIPs i'd like to bring up for discussion, but i'm not sure if i can make it tmr due to being at ethcc
no worries. we'll schedule call #6 in a couple of weeks


### 2025-07-02

**bridge-bot** 15:31
<davidecrapis> Start in 30 mins!

Zoom Link: https://ethereumfoundation.zoom.us/j/88317101307?pwd=WbCOpbxVv8a9jVdvpE5aqosgTUBNqZ.1

**bridge-bot** 16:29
<davidecrapis> xposting from the chat on modexp and ec* performance — thanks @ivokub 
—
https://docs.google.com/spreadsheets/d/10iBd4PUv0KeSrkbHlCggG8N1XGhdhEloMobeyQtiVEc/edit?gid=0#gid=0  for benchmarks if we would change bn254 elliptic curve implementation to gnark-crypto from cloudflare library

**bridge-bot** 17:04
<sophiagold0> Since I haven’t been paying close enough attention lately — did @adietrichs say 7934 is SFIed for Fusaka?

**bridge-bot** 17:05
<adietrichs> yes, that was part of the decisions from acde two weeks ago
[attachment: file_13.jpg]

**bridge-bot** 17:05
<casparschwa> yes: https://discord.com/channels/595666850260713488/745077610685661265/1385277629363650672

**bridge-bot** 17:06
<adietrichs> realizing just now that the Fusaka Meta EIP doesn't yet reflect that though

**bridge-bot** 17:06
<adietrichs> will check in with Tim about that

**bridge-bot** 17:08
<notnotstorm_p> re: **@davidecrapis**
> xposting from the chat on modexp and ec* performance — thanks @ivokub 
—
https://docs.google.com/spreadsheets/d/10iBd4PUv0KeSrkbHlCggG8N1XGhdhEloMobeyQtiVEc/edit?gid=0#gid=0  for benchmarks if we would change bn254 elliptic curve implementation to gnark-crypto from cloudflare library
could you give brief context on what this spreadsheet is showing? (I wasnt able to make the meeting today)

**bridge-bot** 17:10
<davidecrapis> re: **@notnotstorm_p**
> could you give brief context on what this spreadsheet is showing? (I wasnt able to make the meeting today)
benchmarks if we would change bn254 elliptic curve implementation to gnark-crypto from cloudflare library

**bridge-bot** 17:10
<davidecrapis> Let me also share notes in a bit

**bridge-bot** 17:11
<davidecrapis> @marcin_d_s & @adietrichs can you share your slides links

**bridge-bot** 17:13
<adietrichs> https://docs.google.com/presentation/d/1X_BWlEP1UnQsd2oTWewHjiybB8xPf-vuMFTuGtv02pQ/edit?usp=drivesdk

**bridge-bot** 17:14
<notnotstorm_p> was the meeting recorded?

**bridge-bot** 17:19
<marcin_d_s> My slides: https://docs.google.com/presentation/d/1mpW32f8xEWoxQBtatPdx06AFJCbOJRXC4-f26Zlk_s8/edit?usp=sharing

**bridge-bot** 19:09
<amezianehamlat> re: **@notnotstorm_p**
> was the meeting recorded?
Interested as well if someone can share a link


### 2025-07-03

**bridge-bot** 04:38
<davidecrapis> https://notes.ethereum.org/@RMFhKOrSSEWxmqjZMOT1Ag/Hyi3XY7Bll

**bridge-bot** 04:39
<davidecrapis> re: **@notnotstorm_p**
> was the meeting recorded?
will get it uploaded and share, in the meantime here are the notes

**bridge-bot** 04:42
<davidecrapis>
[attachment: file_14.jpg]

**bridge-bot** 04:42
<davidecrapis> and here are the action items with owners/coordinators

**bridge-bot** 04:44
<davidecrapis> this was a very productive call. love to see the collaboration and the concrete proposals we're pushing together for glamsterdam

we'll target July 16 at the same time for the next call

**bridge-bot** 10:19
<amezianehamlat> re: **@davidecrapis**
> will get it uploaded and share, in the meantime here are the notes
It would be nice if we can have it before ACDE 🙏


### 2025-07-08

**bridge-bot** 15:38
<davidecrapis> re: **@amezianehamlat**
> It would be nice if we can have it before ACDE 🙏
recording just got uploaded (there was a technical issue). but notes and slides have all the info too

https://youtu.be/RVsvjZTIvAo

**bridge-bot** 15:42
<davidecrapis> next call will be next Wed, July 16, at usual time

https://github.com/ethereum/pm/issues/1607

**bridge-bot** 15:42
<davidecrapis> we'll discuss the multidimensional gas metering proposal and share some progress there

**bridge-bot** 15:43
<davidecrapis> also <@408154589494247424> had some eip drafts that he wanted to present, please confirm

**bridge-bot** 15:43
<davidecrapis> as usual comment here or in the issue with any topic of interest


### 2025-07-16

**bridge-bot** 02:43
<davidecrapis>
[attachment: file_15.jpg]

**bridge-bot** 02:43
<davidecrapis> call tomorrow at usual time, 16 utc

**bridge-bot** 02:44
<davidecrapis> presentation from @misilva73 on multidim metering which is quite exciting and is gaining traction with some initial tests

**bridge-bot** 02:45
<davidecrapis> then <@408154589494247424> on various costing updates

**bridge-bot** 02:45
<davidecrapis> then @niranb / @francisli000  on some initial exploration and discussion on better pricing configurability

**bridge-bot** 02:46
<davidecrapis> see you there!

**bridge-bot** 15:30
<davidecrapis> call starts in 30min:

https://ethereumfoundation.zoom.us/j/85307266640?pwd=9RbUqWjCNePLIRlGYaRUgoAoBGR9MB.1

**poojaranjan** 16:01
Stream: https://youtube.com/live/ezgj5tb8wRg?feature=share

**bridge-bot** 17:05
<big_tech_sux> https://github.com/ethereum/EIPs/pull/9894/files

**bridge-bot** 17:06
<big_tech_sux> https://github.com/ethereum/EIPs/pull/9900/files

**bridge-bot** 17:24
<shemnon> So my substantial concerns are low memory usage cost and zk ergonomics, the rest of my points are style and taste (I.e. non-blocking)


### 2025-07-22

**bridge-bot** 11:00
<big_tech_sux> re: **@shemnon**
> So my substantial concerns are low memory usage cost and zk ergonomics, the rest of my points are style and taste (I.e. non-blocking)
Who is the best person to talk to re. zk ergonomics?

**bridge-bot** 14:55
<shemnon> I'd say @kevaundray, if he doesn't know the answer he will know what telegram groups to point you to.

**bridge-bot** 14:57
<sophiagold0> Which EIP is this about and what are the concerns specifically?

**bridge-bot** 15:02
<shemnon> https://eips.ethereum.org/EIPS/eip-7923

**bridge-bot** 15:03
<shemnon> Is it better for zks to allocate transient memory one byte/word at a time or 4k at a time?

**bridge-bot** 15:06
<sophiagold0> My intuition is it doesn’t matter. I can ask zkVM teams, but would not expect definitive answers

**bridge-bot** 15:08
<sophiagold0> If we’re changing the cost, is there interest in adding a limit per sub-call as in EIP-7686?

**bridge-bot** 15:21
<shemnon> I'm also concerned about apps that use MSIZE to "append" - will they be doing this in 4KiB increments now?

**bridge-bot** 15:58
<big_tech_sux> re: **@shemnon**
> I'm also concerned about apps that use MSIZE to "append" - will they be doing this in 4KiB increments now?
I think msize maintains the same semantics

**bridge-bot** 16:01
<shemnon> My reading of the EIP it isnt clear.  Soliditys starter pushing a number to zero... Is msize 32 or 4096?  In current clients that is handled just by checking the size of the vector (even if it's overallocated).  Would the whole page count or still the extent of the highest write?

**bridge-bot** 16:01
<big_tech_sux> re: **@shemnon**
> My reading of the EIP it isnt clear.  Soliditys starter pushing a number to zero... Is msize 32 or 4096?  In current clients that is handled just by checking the size of the vector (even if it's overallocated).  Would the whole page count or still the extent of the highest write?
32- extent of the highest write


### 2025-07-23

**bridge-bot** 14:40
<kevaundray> re: **@shemnon**
> Is it better for zks to allocate transient memory one byte/word at a time or 4k at a time?
I think it would depend on the zkVM and how they've implemented the allocator.

- If you have a reth program with the EIP changes, we can benchmark it to find out (this is easier than going through each of their code)

- We also have this channel where you can ask your question: https://t.me/+qf2YcESRJdQ3NjBk

**bridge-bot** 14:42
<kevaundray> Heres an example of where the default (bump) allocator is implemented for one of the zkEVMs: https://github.com/succinctlabs/sp1/blob/229aa01388b509d4a534033fa239c576398e4317/crates/zkvm/entrypoint/src/allocators/bump.rs#L9


### 2025-08-15

**bridge-bot** 11:04
<jochembrouwer> Does someone have a join URL of this group? (Or how do I add members? 😅)


### 2025-08-19

**potuz** 00:03
this is bridged on R&D, you could just point people to the <#1319723678933713039> channel on R&D.


### 2026-02-17

**butta** 20:19
https://x.com/EFprotocol/status/2023756291756453961?s=20


### 2026-02-19

**mathisgd** 14:10
hey all, do we know already approximately what will be the new values in https://eips.ethereum.org/EIPS/eip-8038 ? thanks in advance (and sorry if it's not the right channel)

**misilva73** 14:17
This is the right place to ask, <@581801987495165962> . We still don't have number unfortunately. We are still working through benchmarking and data collection. You can follow the progress [here](https://github.com/misilva73/evm-gas-repricings/blob/main/reports/gas_repricings_todo.md)

**mathisgd** 14:22
thanks! do you have an idea of the timeline for all this to be settled?

**misilva73** 16:01
The goal is to have them ready by the end of the month

**mathisgd** 17:06
alright, thanks!


### 2026-03-09

**joshklop** 16:59
(1) Should the [EIP 7825](https://eips.ethereum.org/EIPS/eip-7825) ~16M tx gas limit cap be increased in Amsterdam (e.g., in proportion to anticipated gas limit increases)? It may be difficult to build forward-compatible L1 contracts if repricings change the amount of a given resource that can fit inside the 16M limit, especially if repricings happen regularly in the future. cc <@968526635735326741> 
This is somewhat of a strawman question--I may be missing something basic.

(2) Are there rough timelines for the Sepolia Glamsterdam activation time? Protocols may need time to upgrade their Sepolia contracts after the final repricing numbers are available. I know we (OP Labs) likely will.

**nero_eth** 18:11
Hey Josh, fair concerns.
To add some context: the 7825 gas cap was introduced in anticipation of Amsterdam. With block-level access lists (BALs, EIP-7928) Ethereum gets parallel block validation, which only works well if blocks contain multiple transactions that can be processed in parallel. Very large transactions are therefore the worst case bc they can't be parallelized.
With EIP-7870, we can assume nodes have at least 16 threads available. To make good use of that parallelism, worst-case blocks should contain at least ~16 transactions. With a per-tx cap of `2**24` and a block gas limit above ~268M, that property holds (this might be overly simplified now but you get the idea).
If we raised the cap together with Amsterdam, we would reduce some of the parallelization benefits. How much depends on where the block gas limit ultimately lands.
EIP-7825 shipped earlier mainly to avoid a scenario where the block gas limit increases (e.g. toward 60M) and devs start building contracts that require larger tx gas limits.
In practice this is rarely necessary. Contracts can usually be designed modularly and split across multiple transactions. So it’s a trade-off: allowing extremely large transactions vs enabling better scaling. Given how rare those large transactions are, they shouldn’t hold back scaling improvements.
With regards to EIP-8037, this was accounted for by using a clever trick that allows you to exceed the limit without harming parallelization.

**joshklop** 19:33
Thanks Toni, makes sense to me; I really appreciate the thorough explanation. Two follow-ups:
1. For EIP-8037, is the "clever trick" the state gas reservoir concept?
2. Do you have any thoughts on the the second question above--the one about Sepolia timelines?


### 2026-03-10

**nero_eth** 06:50
Yeah exaclty, in 8037, state gas is an economic mechanism, not a computational one. The reservoir lets you pay more for state growth without consuming more parallelizable resources, because regular gas already covers the execution cost of state-creating operations.
So, regular gas meters all resources that benefit from parallelization while state gas only meters the long-term cost of growing the state.

Regarding 2, hard to tell right now. The goal is to have the fork done in summer, which would imply that the sepolia forks would happen in early/mid summer. This will depend a lot on when the CL-side is ready - we might be finished earlier on the EL, which is great because this would mean we have the final numbers for repricings earlier and more time for the ecosystem to learn what it concretely means for their apps and adopt.
cc <@467031582146822144>


### 2026-03-11

**maurelian** 14:36
Hey <@792404665068158998> thanks for the details here. I just wanted to respond to this quickly: 
> Contracts can usually be designed modularly and split across multiple transactions.
For context, our largest transaction is when we deploy a new L2 system, which requires something like 10 new proxies on the L1, and it costs roughly 11MM gas pre-amsterdam. Post-amsterdam is TBD of course, and we will test as soon as we have an EVM we can run against. 

We recently invested a good amount of effort to reduce the cost of deploying a new system by ensuring all contracts are proxied instead of requiring a full blown implementation deployment, which got us more safety margin against the Fusaka limit. So yes, if Amsterdam repricing brings us to the Fusaka limit again then we will have to break the deployent process up into smaller chunks, but it would be frustrating if we find ourselves on a treadmill of reacting to shifting limits and gas prices. Do you anticipate more repricing in future hard forks?

**nero_eth** 14:45
It’s very likely that repricings will continue to happen in the future. As the protocol evolves and we learn more about new bottlenecks, adjusting gas costs is one of the main tools we have to keep the system balanced while scalable.
Because of that, it’s generally safest to design contracts (and contract deployments) such that individual transactions don’t rely on exceeding the ~16.78M gas limit (or even getting to close). In practice this usually means structuring deployments or operations so they can be split across multiple transactions if needed. Ofc, the 16.78M limit could also be raised at some point in the future too if it became too much of a constrain for apps.
E.g. the 10 newly deployed proxies, do they need an atomic deployment or could they technically be deployed independently (even if this would mean one would need to stich them together afterwards)?

**maurelian** 14:47
they can technically be deployed independently, though it would be an onerous refactoring.

**nero_eth** 14:52
For cases like this, there should be sufficient lead time. Repricing changes are not introduced without giving the ecosystem time to adapt. In practice, teams can usually keep things as they are, track upcoming forks, and only refactor if an issue actually appears on a testnet ahead of the fork.
And feedback like yours is valuable and absolutely taken into account when considering future repricings.


### 2026-04-01

**dionysuzx** 16:23
https://forkcast.org/calls/price/005


### 2026-04-13

**mathisgd** 07:31
Hey <@968526635735326741>, I see [here](https://github.com/misilva73/evm-gas-repricings/blob/main/reports/gas_repricings_todo.md) that the timelines moved a bit. Are the current numbers close to the final ones, or should we expect big changes?

**misilva73** 07:38
Hi, <@581801987495165962>!
Yes, the timelines changed to due delays in benchmarking, specially the state access benchmarks (which will be needed for 8038 and 2780). For those EIPs, we still expect changes. 8038's numbers are all still TBD and 2780 uses current EVM costs and thus will have changes to the state access components. As for the rest of the EIP, 7904 will have some changes after we get the results from BAL-optimized clients, but I don't think the numbers will change a lot. Then, the data EIPs will very likely not change.


### 2026-04-15

**dionysuzx** 17:09
https://forkcast.org/calls/price/006


### 2026-04-16

**bridge-bot** 17:06
<Chanderprakashsharma> Hi
Every One 
I have done one paper anyone interested as coauthor in it


### 2026-05-11

**peyha** 08:12
Gm, do you have any update on the final numbers for 7976 <@968526635735326741> ?

**misilva73** 11:30
Working on it still. Should have an update next week.

**peyha** 11:53
great thank you


### 2026-05-12

**dgusakov** 12:03
<@968526635735326741> We have faced an issue deploying contracts on the recent Gloas devnet. Is there an example of TX params for the TX that deploys a contract that requires more than 16M gas?


### 2026-05-13

**dionysuzx** 17:14
Repricings call up on Forkcast: https://forkcast.org/calls/price/007


### 2026-06-30

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-08-26

**bridge-bot** 14:51
<milonite> Is there any discussion ongoing re refills for selfdestruct? 

As long as same-tx `SELFDESTRUCT` stays in the EVM (and there’s no alternative for ephemeral contracts), the account charge should be refilled when no state was created, in the current setup, there will be a x5 increase in gas costs for this type of transactions

**bridge-bot** 14:54
<shemnon> I think this cost is intentional. The only reason same tx self destruct was kept for backwards compatibility.  So the 5x cost was viewed as a feature to discourage use.

We should keep in mind some things are overcosted to discourage use, and that is a lever we should keep ready as a tool for things we need to get rid of.

**bridge-bot** 17:57
<milonite> re: **@shemnon**
> I think this cost is intentional. The only reason same tx self destruct was kept for backwards compatibility.  So the 5x cost was viewed as a feature to discourage use.

We should keep in mind some things are overcosted to discourage use, and that is a lever we should keep ready as a tool for things we need to get rid of.
Not sure if I follow why this would discourage the usage, would almost do the opposite as you are not encouraged to destroy the contract. 

Also, we are discouraging a legit use case.
If it's actually intentionally doing so, it'd be good to pair it with a discussion of what ephemeral contracts should use instead

**bridge-bot** 18:47
<chfast> <@372317178906542081> there is a thread in ACD. https://discord.com/channels/595666850260713488/1540737956929736766

**bridge-bot** 18:48
<chfast> For me this is fixable, you just need to gather a big enough complaining group.

**bridge-bot** 18:56
<milonite> cool, llm are not good at finding discord discussions yet


## Thread: @Maria Silva We have faced an issue


### 2026-05-12

**dgusakov** 12:04
Our nodes refuse gas limit above 16M and TX fails

**dgusakov** 12:05
We have used this client EL: `ethpandaops/geth:bal-devnet-6` (per spec for devnet-3)

**misilva73** 12:08
This is strange. `bal-devnet-6` spec should already allow for higher gas limits. You shouldn't have to change anything, only increase the gas_limit by the correct amount.

**misilva73** 12:08
Can you share more details on the transaction and failure error?

**dgusakov** 12:10
ProviderError: transaction gas limit too high (cap: 16777216, tx: 30000000)

**dgusakov** 12:11
We are unable to set gas limit higher

**dgusakov** 12:11
Maybe it is about geth?

**dgusakov** 12:13
Note: We are working with gloas-devnet-3 but the code should be simillar for geth

**dgusakov** 12:14
Also, would there be a limit for gas_limit on the node level now or will the TX fail later if we specify the gas_limit above 16M for non contract creation TX?

**alexmovn** 13:23
<@968526635735326741> here's the deep dive on our case:

**Setup**
- EL: ethpandaops/geth:bal-devnet-6-73944e3 (latest, 2026-05-07)
- CL: ethpandaops/prysm-beacon-chain:glamsterdam-devnet-3
- Synced to public glamsterdam-devnet-3
- Deploying Aragon Agent template (~15,803 bytes runtime, 16,891 bytes initcode) via Lido `lido-core` scratch deploy
- geth runs with `--rpc.gascap=100000000`, `--rpc.txfeecap=0`

**Two-stage failure observed**

Attempt A — try `tx.gas = 30000000`:
`ProviderError: transaction gas limit too high (cap: 16777216, tx: 30000000)`
TX never lands on-chain. cap=2^24 looks exactly like **EIP-7825**.

Attempt B — drop `tx.gas` to 16,777,215 (just under the cap):
TX is accepted and mined in block 26444 of public glamsterdam-devnet-3, but reverts inside EVM:
`Error: transaction execution reverted, gasUsed: 16777215n, status: 0`

debug_traceTransaction:
  - 198 opcodes total, single CREATE, no internal CALL/CREATE
  - constructor consumes only ~47K gas, reaches RETURN cleanly with the full 15,803-byte runtime
  - failure on implicit code deposit: `contract creation code storage out of gas`
  - geth applies consume-all-gas penalty → `gasUsed = 16,777,215`

For the deposit to fit, `CodeDepositGas × 15803 < 16,330,346 (gas left after RETURN)` so `CodeDepositGas` must be **< 1033 gas/byte** (pre-EIP-8037 is 200). Looks like **EIP-8037 raised CodeDepositGas to ~1033+ gas/byte**, and **EIP-7825** prevents us from giving more gas to compensate.

Failing TX: 0xfa4fd03ad73be222a0a8a862a7d8966fa882944a054da92f9ab0741cf7ecb9ff
Contract address: 0xcA6dE8643112100cE527fD5cBF447B2DcD2D3a11

**alexmovn** 13:26
**Cross-client divergence (bonus finding)**
We tried `ethpandaops/reth:glamsterdam-devnet-0` as the EL. Sync fails on **bad_block=5492** (our previous failed Agent deploy from May 7):

Stage encountered a validation error: block gas used mismatch:
    got 47618676, expected 47656244;
    bad_block=5492

Reth thinks the tx used ~15,962,432 gas (no consume-all-gas penalty on code-storage OOG), while the geth-produced chain has it as 16,777,215. The block doesn't validate → reth unwinds → crashloop.

So **bal-devnet-geth and reth disagree on the gas accounting for `CodeStoreOutOfGas` under post-Glamsterdam pricing**. Geth applies the classic consume-all-gas penalty, reth charges actual consumed. If this is intended, would be great to lock down which one is canonical in the spec.

**misilva73** 13:32
Thanks for added context! There was a lot of changes in both spec and client implementations between bal-devnet-3 and bal-devnet-6. Also, bal-devnet-6 (which is the spec used for glamsterdam-devnet-3) still had clients disagreeing on some gas accounting edge cases, so the issues could be from there.

We are currently working to launch bal-devnet-7, which should be much more stable regarding 8037. I think it may be more productive to resume test there, whenever the network is available. Would that be ok?

**misilva73** 13:35
per the current spec, during transaction validation, we only check that the transaction fits within the block's regular and state gas budget, so not cap is considered here. Then, during execution, we set gas_left to a max of 16M and give the remaining gas_limit to the state_reservoir. If the transaction tries to use more than 16M gas in regular gas, it goes OOG

**dgusakov** 13:41
It can be an option for sure. We just try to test the protocol ASAP since the amount of changes in Glamsterdam is mindblowing for a staking protocols

**dgusakov** 13:43
Thanks for the answers <@968526635735326741>! We will wait for more sable node versions

**alexmovn** 13:55
Thanks for the answers. Any expectations for timeline of bal-devnet-7?

**misilva73** 14:10
We have a spec release since Monday. clients are now working on their implementations and we expect to launch the devnet early next week


### 2026-05-20

**alexmovn** 13:43
Hello <@968526635735326741>, any updates regarding bal-devnet-7?

**misilva73** 13:48
We are starting to run benchmarks this week. Will have more info by EOW and can update here.

