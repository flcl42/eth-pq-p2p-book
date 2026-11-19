# #attack-vectors

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2021-05-31

**m.kalinin** 09:49
<@456226577798135808> is this the right channel to continue speaking about execution bombs?

**Deleted User** 10:36
Yes, that's the right channel

**m.kalinin** 11:02
Cool. I have mentioned that we will be operating in a time restricted environment after the Merge. And resource exhaustion attacks may shift beacon block propagation time and thus impact on consensus. If we assume the attack scenario leading to 24 seconds block propagation delay (2 slots) due to high execution time then we'd miss `2/3` of blocks worth of slots. Though, this might look severe but recent accident with deposit data voting caused `~3/4` blocks missed in epoch (https://beaconcha.in/epoch/32304) without preventing finality showed that the beacon chain is pretty resilient to this kind of attacks. But anyway attacks leading to 50 seconds execution delays can start breaking finality and should be taken in account in the analysis.

I am curious about potential attack vectors that could be exploited to increase execution time significantly. Obviously, there are precompiles (some edge cases) and mostly state access. But since we have snapshots providing `O(1)` state access time during the execution, I suppose that the worst case for any state access including contract code reads should be computed out of reading and writing to storage slot or contract's code that doesn't exist; this is the worst case for DB engines as it doesn't hit any cached value (probably some bloom filters can handle it, idk). How do you think attack vectors look like with snapshots?

**Deleted User** 11:05
First of all, there is no O(1) access time usually, unless you keep the entire state in a very large hash map - which is impractical, because you cannot easily iterate over it, and it is hard to persist. So I would say it is more like O(log S), where S - size of the state. The coefficient there depends on whether State fits in RAM or not, for example. Currently, it can still fit in RAM on 64 Gb machines

**Deleted User** 11:06
Yes, bloom filters (or cuckoo filters because they allow deletions)  can efficiently protect against attacks based on querying mostly non-existent data

**Deleted User** 11:07
the attacks they are not protecting against are based on querying existing data. Yes, these attacks are much less potent, because such transaction has to essentially list all the accessed state locations in its input

**Deleted User** 11:08
you might consider it not to be an attack, but nevertheless, it is one of the things that determine the "safe" gas limit

**Deleted User** 11:08
luckily, such transactions will mostly likely be easily detectable

**.vbuterin** 11:09
Is it worth standardizing other safeguards? eg. when a block proposer is making a block, time out execution at 4 seconds; if execution takes longer then just throw everything out and make an empty proposal (or a proposal with all transactions up to but not including what took 4 seconds)

**Deleted User** 11:14
The thing I am mostly looking for input currently is something that we have disagreed with <@!211091239112671234> on the call - Whether miners (block proposers) have an incentive to "bomb" other miners/block proposers. I have not done a lot of analysis on that, but in my initial thinking, block proposers can adopt the strategy under which there is no incentive to bomb each other

**m.kalinin** 11:14
This would decrease block space supply. And seems like until malicious transactions are floating around in the mempool there will be no possibility to produce a payload. Mempool will need to self-recover somehow in this case

**m.kalinin** 11:15
I thought that the snapshot database gives an ability to access state in `O(1)` during the execution which turns into `O(logN)` to compute state root thereafter.

**.vbuterin** 11:16
It's O(1) leveldb requests

**.vbuterin** 11:16
Instead of O(log(n)) leveldb requests as was the pre-snapshot status quo

**m.kalinin** 11:16
right, this is what I am referring to

**.vbuterin** 11:16
But each leveldb request is still O(log(n)) disk accesses

**Deleted User** 11:16
flattening the state gets you from O(log^2) to O(log)

**m.kalinin** 11:17
I get it now

**.vbuterin** 11:17
btw <@456226577798135808> do you happen to know what is the size of the in-memory cache for leveldb?

**Deleted User** 11:18
I don't know for LevelDB, but in our representation in Erigon, current size of plain state is about 32Gb

**Deleted User** 11:18
we haven't used LevelDB for years 🙂

**.vbuterin** 11:18
Ah I mean specifically the portion cached in RAM (so the portion of tree descent that does not require disk accesses)

**Deleted User** 11:20
LevelDB is an LSM store, it works pretty well for the items that have been recently added/modified, but if an item has not changed for a while, it gets merged into lower levels and its access latency increases

**Deleted User** 11:20
I do not know specifics about caches

**Deleted User** 11:21
in our database, which is B-tree based, the most efficiently access parts are those that were "read" recently, not "modified" recently

**Deleted User** 11:21
and we can use all the available RAM on the computer without changing any settings

**Deleted User** 11:21
I believe with LevelDB this can be tweaked

**m.kalinin** 11:22
Taking in account that producing empty payload will lower supply, IMHO, producing a block even with a chance of it to be orphaned would be better for the network, depending on how long it takes to execute though, there is a trade-off. If we have `1/3` blocks with payloads that have been attested it might be better than if we have no skipped slots but all blocks with empty payloads.

**.vbuterin** 11:23
Or having a block with just consensus messages but no execution messages

**m.kalinin** 11:23
<@456226577798135808> do you have thoughts on what would be the worst case scenario for the state access? Or there is no general case and each would highly depend on the underlying database engine?

**.vbuterin** 11:23
But letting at least a few execution transactions go in definitely seems ideal

**holiman** 11:25
One funky type of bomb is a delete-bomb. On ropsten, there was a gigantic deletion (I cc:ed you <@456226577798135808> on a PR), which we totally didn't even notice when running in trie-mode. When we ran it in snapshot-mode, however, the selfdestruct of a massive account caused massive immediate db deletes, which were further problematic because of batching (memory blowup) and simultaneous iteration (iteration + deletion didn't mix well). 

So even the direct access model comes with problems.

**m.kalinin** 11:25
It would be great if we have an ability to evict malicious transactions that takes say `> 3s` of execution time. I am wondering whether this kind of protection would have any adverse effects.

**Deleted User** 11:25
Yes, worst cases depend on lots of things, DB implementation, hardware, etc. Therefore I cannot see gas pricing being able to keep up with the shifting landscape of possible attacks. Therefore I wanted to create an extra layer of protection

**.vbuterin** 11:26
heh, reminds me of the need to #BanSelfDestruct at some point

**Deleted User** 11:26
We are handing these delete bombs pretty well, because we had to handle self-destruct unwinding anyway 🙂

**.vbuterin** 11:26
I don't think it's that bad! With EIP 2929 we have a hard limit of ~7000 state accesses per block (except selfdestruct)

**m.kalinin** 11:27
I was thinking about it as a subjective kind of protection. The simplest rule would look like "drop any transactions from my pool that take more than N seconds to be executed". Still propagated them but do not include in a block

**Deleted User** 11:27
The idea is not to propagate them, so that the bomb does not reach the destination

**holiman** 11:27
But my point in general on the ACD was more that sure: we can try to remove 'malicious' transaction. But from a miner perspective, 
a) If you've already spent 10s processing a tx, why not just include it? 
b) If you can construct a malicious tx which will take _you_ zero seconds to evaluate, but will take others `10s`, what's the downside of constructing such a block? The other miners will have to import it before they know it was malicious.

**Deleted User** 11:28
there is no point of checking the bomb and letting it go further

**Deleted User** 11:28
If, as a miner, you know that your slow transaction that you included, will lead to your block getting likely orphaned, you won't include it

**.vbuterin** 11:29
Right, I think this is all defense-in-depth protection. Change the security model from "there are no DoS vulnerabilities" to "there are no DoS vulnerabilities OR there are very few malicious proposers"

**m.kalinin** 11:29
Right, but I am thinking of potential adverse effects that we could have by introducing no propagation rule. Probably, somebody wants to include this one transaction. So, less intrusive way would be still propagate but have an option for validators to sort out potentially malicious transactions that could result in the block they produce to be orphaned

**m.kalinin** 11:30
After the Merge these blocks will likely be orphaned. And there is motivation to avoid producing them

**holiman** 11:30
Yes, that makes sense. So my point was more that it doesn't _change_ the need for having constraints on gas. Defense in depth means that sure, we can  add  more perimeter stuff, but we still keep the same protections we had previously.

**.vbuterin** 11:31
agree fully there!

**holiman** 11:31
So maybe we're not disagreeing, <@456226577798135808> . I think it's a cool approach and all, just not a replacement

**Deleted User** 11:31
Yes, it does not remove the need to gas rebalancing

**Deleted User** 11:31
it just makes this gas rebalancing more systematic

**Deleted User** 11:32
you clearly identify the disbalance and work on fixing it, while perimeter keeps protecting you from it

**Deleted User** 11:32
in many cases, it lets you not to have "open secrets", which would also accelerate the adoption of gas rebalancing changes

**Deleted User** 11:33
because you will clearly state - this fixes gas imbalance, and we are not vulnerable yet, because of perimeter, but the pressure will increase if we don't fix it

**Deleted User** 11:34
for miners/block proposers, if they change their block choice strategy, they can eliminate incentive for bombing each other

**Deleted User** 11:34
when they try to import a block, and it is too slow, they keep mining on top of the previous block

**Deleted User** 11:35
essentially marking that new block a bomb and refusing to build on top of it

**Deleted User** 11:35
this strategy, adopted collectively, should remove the incentive

**Deleted User** 11:38
I also posit that most naive DOS attacking transactions can be identified by abstract interpretation (i.e. without access to the state)

**Deleted User** 11:39
I will be writing on that topic soon

**Deleted User** 11:39
how to make next-generation of EVM that supports abstract interpretation out-of-the-box

**m.kalinin** 12:02
Block proposers strictly follows the fork choice and they build on top of a block that is the head of the chain according to attestations received from the network. IMO, a self-protection excluding potentially malicious transactions from the payload that is being produced to allow for the block to be propagated in time and thus having chances to be included onchain should be sufficiently enough for block proposers. Even though such transactions are propagated in the network.

**Deleted User** 12:05
Are the attestations given once the validators have fully executed the block, or before it?

**holiman** 12:05
They already do this. I mean, until they've constructed a new block on top of `X`(where `X` is the malicious new potential head that just arrived), the backend-workers are still mining the old one

**m.kalinin** 12:08
They are made at a strict boundary which is 4 seconds throughout a slot. So, if a block produced in this slot hadn't been imported before this boundary attesters would vote for the current head e.g. a block produced in the previous slot.

**Deleted User** 12:09
Which makes block producers "bombing" others even less of a problem than for the miners

**Deleted User** 12:10
bombing blocks simple not going make it 🙂

**Deleted User** 12:11
so if the block producers have txpool protective perimeter, they have all the incentive to actually use it and not place bombs into the block

**m.kalinin** 12:12
This is how I am currently understanding it. Though, the beacon chain fork choice is not that trivial and this question needs further analysis and modelling to say for sure. There could be edge cases

**Deleted User** 12:13
I think in general, miner/block producers only have incentive to produce "bomb blocks", if they know for sure that other miners don't have detection/defuse mechanisms. If, however, everyone use those mechanisms, making bomb becomes counter-productive

**m.kalinin** 12:17
I think that for the beacon chain making malicious blocks on purpose is less of a problem than bombing network with malicious transactions and make everyone produce such blocks. This is why I see value in defending perimeter. And make it as less intrusive as possible, i.e. a self-protection mechanism preventing inclusion of potentially malicious transactions, would work. At the first glance I don't see any adverse effect of not propagating this kind of transactions but we would need to monitor these transactions in the network and having them propagated could also have positive effect.

**protolambda** 12:22
https://hackernoon.com/bitcoin-core-bug-cve-2018-17144-an-analysis-f80d9d373362
Classic example, in Bitcoin, what could go wrong if transaction (pool or other sources) validation does so much that you start making bad assumptions about block validation. I think the gas-bomb research is very useful, but it shouldn't replace/optimize core consensus rules without thorough review.

**timbeiko** 17:15
This is perhaps a dumb question, but how do incentives from miners & stakers differ here? Post-merge, if we have better ways to identify "gas bombs", is there a way we could create explicit penalties for block proposers who propose those, and slash them if they do?

**timbeiko** 17:16
We obviously can't stop miners from mining in PoW, but with stakers maybe we have more flexibility

**Deleted User** 17:16
proving that something is an execution bomb "on chain" (to do slashing) is probably very hard

**Deleted User** 17:17
because you probably have to let it explode to prove it 🙂

**timbeiko** 17:17
Yeah, and I guess the challenge is that you can at best delete a 32 ETH stake

**timbeiko** 17:17
so if I'm an attacker with 100,000 ETH, that's a lot of execution bombs I can pay for

**timbeiko** 17:18
even there, though, I wonder if we had better ways of detecting (and defining!) an "execution bomb", we could actually raise the gas limit to a point where the network can handle a small number of very expensive bombs where we can slash the validators.

**timbeiko** 17:20
I can also see how that makes block construction become even more complicated though and lead block proposers to be overly conservative 😅

**sky.cactus** 18:44
The value of an execution bomb could easily be worth more than 32 ETH.


### 2021-06-01

**m.kalinin** 07:08
If miners keep mining and releasing a new block disregarding from what was received from the wire this behaviour could orphan blocks with execution bombs. So, it depends on the miners' strategy; though, optimal strategy might be the one which would orphan blocks with an oddly high execution time. In the beacon chain if validator is honest and follows the spec these blocks would be orphaned due to the fork choice. Actually, it depends on how much time it takes to execute a block; if propagation time including execution is less than a slot then the next proposer will likely build its block on top of the previous one.

**m.kalinin** 07:23
I don't think that it would be correct to make block proposals with execution bombs a slashable offence. Existence of such blocks would mean that gas cost of particular operation is irrelevant to resources consumed by this operation. And we should rather fix this discrepancy.

**sky.cactus** 08:23
If 51% of validators attest to block `n`, and the next block proposer proposes a block built on top of `n-1` rather than `n`, what happens?

**sky.cactus** 08:23
Same question if 49% of validators attest to block `n` and if 65%/67% of validators attest to block `n` (or any other magic thresholds).

**m.kalinin** 08:28
Then `51%` block wins and the other one will be orphaned. If `49%` is voted for `A` and there is no `51%` votes for `A'` then `A` wins. There is a majority rule in the spec:
```
        # Sort by latest attesting balance with ties broken lexicographically
        head = max(children, key=lambda root: (get_latest_attesting_balance(store, root), root))
```

**sky.cactus** 09:14
Is it a slashing condition to vote for a block that excludes another block you voted for?

**sky.cactus** 09:15
Or is it just the fork choice rule that all current clients implement?

**sky.cactus** 09:15
Also, will a client refuse to accept/follow any block that doesn't build on top of a 51% attested block?

**ajsutton** 09:27
Being wrong is never slashable - you can only get slashed for attesting differently twice in the same epoch, a surround attestation or creating two different blocks for the same slot.
It's fine if in one epoch you attest to one fork and then in the next one you attest to a different fork, that just means your view of the network changed (maybe you first received the other fork or maybe you just got more attestations that made you switch forks).

**ajsutton** 09:31
There's nothing that makes a block which is not currently canonical invalid until finalization is reached for that epoch. So all forks are imported and tracked just like with eth1 and the canonical fork is the one with the greatest attesting balances.

**ajsutton** 09:34
If we have block X with two descendants A and A', and block A has 51% then it would be canonical.  However, in the next epoch all validators attest again and could, theoretically, change which fork they voted for and now attest to the chain descending from A'.  That would cause a reorg and A' would become canonical.

It would be quite unusual for a block that has 51% of the active validator balances attesting to it to wind up not being canonical but it's theoretically possible - I'm not sure if it could happen in normal operation, but potentially if all validators crashed and had to resync their view of the chain might change and then in later epochs they'd attest to a different fork.

**sky.cactus** 10:23
Or a 51% of active stake is maliciously trying to cause reorgs at finality boundaries?

**sky.cactus** 10:24
IIUC, the voting within an epoch is basically weak consenus building, and under the assumption of honest majority that will affirm the highest voted chain when it comes time for finality?

**sky.cactus** 10:25
It isn't until finality though that the votes actually have meaning for the sake of permanence or consenus based fork choice rules?

**m.kalinin** 10:35
Finality requires `>=2/3` of active stake voting for the same root. It means that potentially justified and then finalized checkpoint requires at least `2/3` of active stake to get their fork choice converged around this checkpoint.

**sky.cactus** 10:39
Finality can only happen on epoch boundaries, right?

**sky.cactus** 10:39
You can't get finality by just having 2/3 attest to a particular slot?

**sky.cactus** 10:40
Purely theoretical, you could have 100% attest to a particular block/slot, and then attest to a different chain that doesn't include that block in that slot come the end of the epoch?

**m.kalinin** 10:42
If these pair of blocks are from the same epoch then you can't do that without being slashed. Cause you're voting twice for the same epoch

**m.kalinin** 10:43
But if these blocks are from different epochs, e.g. subsequent ones, then this is theoretically possible

**sky.cactus** 10:52
Oh, I thought you attested to a block each slot?

**sky.cactus** 10:52
Maybe I should set aside the time to actually read the spec.  😖

**m.kalinin** 11:03
Each validator attests once per epoch

**sky.cactus** 11:40
What is the thing that happens 4 seconds into each slot?

**m.kalinin** 11:44
Validators from committees that are assigned to a slot are producing and firing their attestations to the network


### 2021-07-12

**timbeiko** 14:04
Any oppositions to renaming this channel to #attack-vectors so that it can be used to discuss a broad set of risks to the protocol (e.g. the MEV conversations from last week)?

**m.kalinin** 14:44
Makes sense to me 👍

**timbeiko** 15:23
Changed! Also, <@!301186049323958275> you had a question about opening a proper MEV channel last week. After discussing with mods, we agreed that this channel can probably contain most of it, and if people get too "in the weeds" re: MEV, we can just point them to the flashbots discord 🙂

**sky.cactus** 15:57
To be clear, I wasn't advocating for a new channel for it, just "somewhere consistent to point people".

**timbeiko** 16:08
Yep! This is the place 🙂 "Lite MEV" -> here, "In the weeds MEV" -> Flashbots 🙂


### 2021-07-13

**boop3247** 01:53
Sorry for the noob question, is there a difference between the type of MEV being enabled by running the Flashbots fork of geth and the MEV that's prevalent in the wild?

**sky.cactus** 03:58
There is no new extractable value enabled by flashbots, it is just that more people have the ability to extract that value than previously.

**sky.cactus** 03:59
Previously, only miners were in a position where they could extract certain classes of value (like sandwiches or conditional execution), but now anyone can.


### 2021-07-14

**boop3247** 01:45
But does flashbots enable _all_ the known types of MEV? Or is it just a small subset? Also, I saw it mention on their docs that "80% of hash power currently support flashbots"... Does that mean 80% of hashing power is using the flashbots geth fork? I was honestly under the impression miners didn't actually use geth at all 😄


### 2021-07-22

**nicexe** 14:04
I just found out 2 smart contracts on 2 different chains with the same address

**nicexe** 14:04
I thought the chance of collision was almost 0

**sky.cactus** 14:05
It is possible to deploy a contract at a fixed address to multiple EVM chains that support certain functionality.

**nicexe** 14:05
I'm talking specifically about rinkeby and goerli

**nicexe** 14:06
I know about create2 but I don't think this applies here

**ssh4098** 23:37
and why do you think it does not apply?


### 2021-07-24

**jinxvivander** 20:01
Is the Ethereum PoS chain vulnerable to a 51% attack or is it more complex than that?

**timbeiko** 20:09
<@!105137469036474368> it's more complex 🙂 this is a good overview: https://notes.ethereum.org/@vbuterin/rkhCgQteN?type=view#Security-models

**jinxvivander** 20:18
In the table, they show the x axis in terms of network delay. What causes the network delay to go up or down?

**timbeiko** 20:20
It's been a while since I read the whole thing, but I think it's basically a proxy for the stability of the network

**timbeiko** 20:20
if for whatever reason, malicious or not, the network ends up being delayed by X amount, the table shows what happens

**jinxvivander** 20:21
I see thanks. This doc has so many answers to questions I have queued up in my head 🙂

**timbeiko** 20:22
Same! It answered a ton of questions I had when I was diving into the Eth2 spec 🙂


### 2021-07-29

**jordan16452** 15:16
you may want to fix the two networks on the same networkID glitch, they share blocks, but have different genesis files, thus different algos. rn I am using it to update my ethereum-like cryptocurrency cause I forgot to schedule a hard fork XD... but I need it fixed, so do you, so plz fix it so that there is no longer a massive vulnerability in the Ethereum Protocol

**jordan16452** 15:17
btw I would like the fix, so that after the update that I use the glitch to push through on my network, I can patch it


### 2021-08-21

**0xalizk** 18:04
https://twitter.com/peter_szilagyi/status/1428965654959468545?s=20

**0xalizk** 18:05
maybe it's time to hardcode the max gaslimit in consensus

**nullfield.eth** 18:19
why was it dropped from 1559?

**timbeiko** 18:21
People were, at the time, happy with how miners had handled it so far

**timbeiko** 18:21
And there is value in being able to lower the gas limit quicker than via a hard fork, so perhaps hard coding a ceiling but leaving control to miners to lower could work.

**vorot93** 19:27
As you understand, we will vote against such an EIP

**ghosts_in_the_code** 19:30
Then why not also vote on lots of other parameters that can solve a breaking issue on the fly?

What specific issues can be solved by having fast control of gaslimit?

**ghosts_in_the_code** 19:32
And even if fast control is needed, maybe core devs are better actors to weild that power? Idk how people feel about hard-coding developer keys into the protocol to vote instead. (If at all there's voting)

**timbeiko** 19:33
I'm more in favor of bringing in additional parameters as part of consensus, yes

**timbeiko** 19:33
I think random tokens aiming to tune them are basically "economic attacks" on Ethereum

**vorot93** 19:33
lol

**nullfield.eth** 19:34
but not unexpected, right? the alignment of miners to the health of the network is diminishing with each day closer to the merge.

**timbeiko** 19:35
Yeah, it is "expected" in that when the incentive grows, it's more likely for them to show up. When we were discussing capping the block limit post-1559, people mostly argued against based on the historical behavior of miners, and perhaps the case should have been centered around the future incentives.

**ghosts_in_the_code** 19:36
^if we really want fast control and if we really want in-protocol voting to wield that fast control, imo core devs should be the vote

**timbeiko** 19:36
To be clear, I'm personally against "in protocol voting"

**timbeiko** 19:37
I think we can just make some constants part of consensus, and update them via hard forks like we do for any other in-consensus rule (e.g. gas prices). Clearly, some core devs disagree with this, as per Artem's message above

**ghosts_in_the_code** 19:37
Valid :)

**ghosts_in_the_code** 19:38
But you brought up this

**ghosts_in_the_code** 19:38
Hence wondering

**vorot93** 19:38
You know that I attend every ACD and will veto this - why bring this up?

**timbeiko** 19:40
I don't think having it in consensus is quite the same as a "vote". We need consensus amongst core devs, but it's not quite the same as saying "we add a voting key in protocol which sets the gas limit"

**timbeiko** 19:41
It was discussed by a few people yesterday after the call in the voice  <#823588372743323658> room and given the conversation around EGL, I think it's a pretty relevant topic to bring up

**ghosts_in_the_code** 19:41
Yep valid, I'm wondering specifically the case where there's a breaking change and you want parameters changed faster than you can hard fork

**ghosts_in_the_code** 19:42
Would core devs be a better actor to vote on such fast changes than miners/validators

**ghosts_in_the_code** 19:42
(if at all we want such fast changes)

**timbeiko** 19:42
I can't think of a case where we want to **raise** it quicker than we do HFs, but lowering it is fine, and we can leave that to miners. So we could do somethign like " the max is 30m, miners are free to raise/lower it"

**nullfield.eth** 19:43
in the current scenario that would probably set it to 30m permanently 😉

**ghosts_in_the_code** 19:43
^

**timbeiko** 19:43
Relatedly, I'm all in favor of finding solutions to allow us to raise the block gas limit, <@!329594653097721856> ! As I mentioned on twitter, I think if we did have a way to "protect" the txn pool as you suggest, we should do it

**ghosts_in_the_code** 19:43
Any scenario where lowering it is useful?

**timbeiko** 19:44
But I don't think it's safe to raise it _before_ such a feature is live on the network and used extensively. And I think the risk of miners being the attackers is something that gets resolved with the merge.

**timbeiko** 19:44
In case of some attacks, I believe

**vorot93** 19:44
I'm happy it's not for ACD to decide

**vorot93** 19:44
And bringing this under consensus requires consensus on ACD

**vorot93** 19:44
Which ain't gonna happen

**nullfield.eth** 19:44
are you considering the implications of taking a basically decentralized mechanism and bring it directly under dev control?

**ghosts_in_the_code** 19:44
In practice ACD decides everything in today's state of the network

**ghosts_in_the_code** 19:45
Miners / validators have no real power, even if they have on paper

**vorot93** 19:45
The consequence is to freeze and never change

**vorot93** 19:45
That's what's going to happen basically

**ghosts_in_the_code** 19:46
Any powers they do have are granted (and can be taken away) by the benevolence of ACD

**vorot93** 19:46
If there's still a protocol parameter that's outside soul-eating ACD calls, it should stay so

**vorot93** 19:46
Requires consensus on ACD which you ain't gotta get

**nullfield.eth** 19:47
the question being if this is indeed a temporary problem because the incentives will re-align post merge

**nullfield.eth** 19:47
(as far as i understand the problem)

**ghosts_in_the_code** 19:47
Core devs fighting with each other, core devs versus validators voting, fast upgrades etc etc will still be relevant

**ghosts_in_the_code** 19:50
Consensus here doesn't mean 100% consensus though, it is entirely possible for a change to go through and community to accept it against wishes of one client team

**ghosts_in_the_code** 19:50
(although wanna avoid ofc)

**timbeiko** 19:52
I think the block gas limit encapsulates multiple concerns, some of which stay post-merge, i.e.:
- long term cost of running a node (w/o massive DB improvements) vs. short term costs of using Ethereum
- risk of DoS transactions stalling the network (perhaps can be mitigated, but pre-merge miners could be paid out of band to do this and we can't stop them)
- possible performance degradation based on the state size, again, w/o DB improvements

**vorot93** 19:52
Given that Erigon has more users than Besu and Nethermind combined that would be interesting

**vorot93** 19:53
Bold of you to call that "consensus".

**ghosts_in_the_code** 19:54
I'm not sure if raw node count creates legitimacy (esp if there's threat of hard fork). Folks like Vitalik will have outsized say. Most people just wanna protect their ETH bags and remain within a system that has sufficient research activity and contributors to it so it can run

**ghosts_in_the_code** 19:54
I'm sure diff ppl have diff opinions on what such a situation will look like

**ghosts_in_the_code** 19:58
Imo any 3 of these teams will likely be able to override the 4th one (depends on situation but in general)

**vorot93** 20:00
Er, no. Otherwise the whole process falls apart with bad consequences.

**ghosts_in_the_code** 20:03
I'm describing those bad consequences :)


### 2021-08-25

**gcolvin** 19:35
"Rough consensus and running code."  Unlike the blockchain, human consensus doesn't have to be 100%.  It's best when it is, but most people can go along with decisions they disagree with when necessary.  What's really bad is when a developer or team is so much in disagreement they would prefer to leave.  Everyone would need to be very sure of their position to let that happen.  So far it hasn't.

**gcolvin** 19:39
<@!552133098075193354>
> long term cost of running a node (w/o massive DB improvements) 
How massive?  So as I know nobody is using DBs designed to purpose - they are tweaking general-purpose DBs to more-or-less do the job.

**timbeiko** 19:58
<@!683653554631868440> I meant erigon-style flat DB architecture, not improvements to actual DB providers

**gcolvin** 20:01
Yes.  I meant actually designing the DB code to best fit the architecture.


### 2022-03-12

**Deleted User** 05:47
Anyone can help me get into smart contract hacking?

**sky.cactus** 05:55
Step 1. Do software engineering for 10+ years to master it so you become familiar with the intricacies of software, learn to intuitively identify patterns that often lead to bugs/failures, and gain an understanding of how to quickly analyze source code written by others.
Step 2. Profit.

**Deleted User** 07:10
Cant be


### 2022-04-21

**randomishwalk** 14:57
What attack vectors does liquid staking introduce that haven’t been explored fully yet? Or is out of the public consciousness?


### 2022-04-22

**sky.cactus** 04:53
What do you mean by liquid staking?

**potuz** 05:26
Many staking services provide tokens that represent the staked ETH. Users can trade these and they sell for a very minimal discount today. There are many arguments around analyzing the risks this poses

**sky.cactus** 05:41
Ah.  I don't see a problem.  At the end of the day someone has 32 ETH on the line that they will lose if they do something bad.  How they acquired those 32 ETH doesn't matter so much.

**sky.cactus** 05:42
The one way this can cause problems is if people can stake other people's ETH, like via RocketPool.  In this case, the decision maker isn't the person with ETH on the line.

**sky.cactus** 05:43
One could argue that centralized staking institutions also are staking other people's ETH, and while that is also bad I think it is *worse* when there is no reputation on the line (such as anonymous rocket pool validators).

**sky.cactus** 05:45
I think we (developers) should make it very clear to everyone that if you are caught censoring (or otherwise attacking the network) we *will* develop and push a hard fork that slashes you for it.  We should further wake it as clear as possible to end users that if the person they delegate decision making to with their ETH misbehaves for *any reason* (including government coercion), the user will lose all of their ETH.

**potuz** 06:47
Most of the dangers are not for the network but for the users of these tokens. I find it surprising that you will see a problem with the Eth 2.0 moniker, in that it may trick users into buying an inexistent token, and not a problem here which digs deeper into the false security guarantees of a tokenized staked eth

**0x2e** 07:18
To make things a bit clearer, with Rocket Pool 1) node operators have to own half of the created validator (16 ETH) 2) only the rETH stakers side becomes liquid, so 50%/16 ETH 3) if they get slashed, their ETH gets used first, meaning they have double the slashing penalty but get a slightly larger reward per ETH 4) they can at most double their effective voting power using it (2 validators with 32 ETH instead of one)

**sky.cactus** 07:20
I definitely think we should do our best to communicate to users how terrible of an idea it is to give their money to someone else to stake.

**sky.cactus** 07:21
Draining operator ETH first is definitely good, but the class of attacks I'm worried about here are of the kind where the validator doesn't expect to get any ETH back, they make their money directly from the attack or they are coerced into attacking or they are hacked.  In these cases, the attacker gets to execute at half price.

**sky.cactus** 07:22
I *do* think it is a problem for users here, and I actively advocate for anything that breaks centralized/custodial pools (sadly, not much does).  I also tell everyone who will listen that they shouldn't stake with a centralized service.  Unfortunately, I can't think of anything else to do beyond that.  😢

**0x2e** 07:26
I'm such a scenario it would make more sense to abuse something like lido, which allows node operators to create validators for 0 ETH (basically getting free voting power, though they have a screening process). Or getting access to validators from a large staking service through exploits/similar
Edit: though one scenario i can think of where abusing rp makes sense is if you aquire a large sum of ether through scams/exploits and want to attack the beacon chain. In that case you do get 2x the voting power, assuming there is enough rETH demand to handle you

**randomishwalk** 13:10
Staking derivatives


### 2022-04-27

**__climber__** 17:00
Do you think the risks around decentralized staking like RP are actually greater than the centralization risk from large exchanges? Or just for these specific kind of attacks?

**sky.cactus** 17:03
I think the risks are different, and it is really hard to identify which is worse.  I think what matters most is maximizing the number of people who operate validators and stake with their own money.

**__climber__** 17:13
It worries me if running a validator is the only solution. 32 Eth is prohibitive for most people and if anything that will probably get worse.

**__climber__** 17:15
16 Eth casts a much wider net. I do understand the risk there though


### 2022-05-04

**chris2_2_2** 03:13
I could see people issuing a 1+5% staked eth token and lock it so it can’t be redeemed and crash the market. Then they can rapidly accumulate eth and gain a large majority?

Logically all someone would have to do to gain the network is offer 100% the reward +1%

**timbeiko** 17:39
> can rapidly accumulate eth 
you are assuming people will send them ETH at scale, which is probably not true

**timbeiko** 17:39
> Logically all someone would have to do to gain the network is offer 100% the reward +1%
You also need to convince depositors that their capital is safe (while actually planning to do something malicious), which is hard.


### 2022-05-27

**tokey1475** 15:42
Given the ropsten shenanigans should we be concerned about gas limits being used as an attack vector on mainnet?  Very low is obviously bad for users and very high sounds like it could cause issues for the CL per <@755590043632140352>

**timbeiko** 15:43
I personally would like us to have an in-protocol cap like <@543900561460822016> proposed a while back. On mainnet, it's not really economical for validators to reduce the gas limit given they get less txn fees.

**potuz** 15:51
I don't think this is a big issue in itself, I just would want to have realistic, as close as mainnet as possible, testing before shipping the merge.

**tokey1475** 15:52
I wonder if miners might do ok with quite low gas limits, since users who wanted to get included would have to pay large priority fees

**tokey1475** 15:54
that makes sense.  I'm just concerned that there may be a (hopefully small) contingent of miners that will look to push us into whatever edge cases they can find that haven't been tested or prevented

**potuz** 15:55
To be honest, I'm more worried about validators than miners on that regard 😅

**timbeiko** 18:24
this isn't necessarily the case: if at a given block limit miners make a given $ in priority fees, if you reduce the gas limit, users may pay more, but the total to miners should be roughly the same (more $ per gas * less gas)


### 2022-06-04

**killari.** 15:42
Is there some kind of social consensus among core devs that an attack would be made against bad behaving validators? Has there been some historical talk about this scenario that I could read about?

**killari.** 15:42
I could see that kind of modifications are highly controversial

**killari.** 15:44
eg, a government could order that a validator (eg, Coinbase) are not allowed to process transactions by those that are on US sanctioned list. Would core devs deploy a fork that would slash all Coinbases validators?

**sky.cactus** 16:12
It has been discussed, and some of us have been trying to get a bit of an unofficial commitment from the core devs about whether they would write code against and/or support a fork that wiped out censors after the fact.

**killari.** 16:18
It sounds like a bit slippery slope on what is defined as censoring and what is not

**sky.cactus** 17:00
Yes, but the alternative is worse (allowing censorship to go unchecked).

**sky.cactus** 17:01
<@415548822983278593> had what I thought was a relatively bright line, which was "a group of validators that intentionally reorgs the chain or refuses to sign over valid blocks".

**killari.** 17:04
well, if there are still enough non censoring validators, things should be fine

**killari.** 17:04
ah, right if they do reorging too


### 2022-06-06

**dcposch** 05:19
do crLists help here? in <@137094067015122944> 's scenario, a banned transaction makes it onto crList > next block must include it > validators that refuse to accept are inactivity leaked

**sky.cactus** 08:02
I believe crLists are the current top proposal for dealing with transaction censorship by block builders.

**jgm** 08:21
Never been convinced by them.  The details I have seen to date suggest that the crList should be broadcast at the beginning of the slot, which means that block building cannot start until the crList has been built, broadcast, and received.  That could add up to a significant additional delay, and we're already proposing blocks too late in many cases to be comfortable.

**sky.cactus** 08:30
I like the *general* idea of cr lists, and I think we can work around problems like you have proposed here.  For an extreme examples, the crList could be generated in parallel and separate to blocks, and agreed on for future block inclusion.

**sky.cactus** 08:31
We don't need the crList to be incredibly responsive, we just need to ensure that items on the list are *eventually* included.

**sky.cactus** 08:31
e.g., propose a crList and those transactions need to be included (if still valid) within the next 5 blocks.  We don't need to get them included in next block.

**jgm** 08:41
Committing future blocks to have to include certain transactions becomes very ugly.  What if, for example, someone wants to cancel the transaction and sends a perfectly valid updated transaction with the same nonce?  Now the crList information needs to be re-evaluated, and one execution node may consider the updated tx to be valid where another considers the original tx to be valid (there are no protocol rules for replacement transactions so it's client-dependent).

I agree that the general idea of crLists is an interesting one, and it would be nice to have something like it, but not sure that it will be practically possible to pull off without some significant compromises elsewhere.

Ultimately, I think that the issue is that PBS has created a non-protocol actor (the builder) and there is no simple way of punishing them, as they have no locked funds.  I do wonder if forcing any builder to also be a validator would allow for more robust systems.

**sky.cactus** 09:21
> What if, for example, someone wants to cancel the transaction and sends a perfectly valid updated transaction with the same nonce?
If this transaction is included within 5 blocks then it means at the 5th block when the crList is evaluated the transaction in question will no longer be valid thus the crList wasn't violated.

**sky.cactus** 09:22
My general point being though, I think the set of problems with crList are "solvable" problems.  I haven't seen/heard of any that my gut says are "incredibly hard problems".  They just need further iteration on the idea.

**jgm** 09:23
As I say, though, the question of it a replacement tx supersedes the tx it is attempting to replace is a down to the client rather than the protocol.  So one implementation may consider the tx in the crList valid and another not.

**sky.cactus** 09:24
In my mind the crList is evaluated at the end of a particular block.  At that point in time each transaction is evaluated to determine if it could be included after the end of the block.  If it could be, then the block is invalid.  If it couldn't be, then the block is valid.

**sky.cactus** 09:25
This would be a well defined process and it wouldn't care at all about replacement transactions.  Either you can include transaction X after the block or you can't.  Very cut and dry.

**jgm** 09:25
I'm more on the "perhaps solvable", but committing anything to be included in future blocks seems like it could easily fall in to the realm of "attack vector".  No proof of it, of course, but it seems like an area where we would need to tread incredibly carefully to not cause bigger problems.

**jgm** 09:26
Again, though, we're in to the question of who "you" is, and punishing a validator (one you) for not including transactions in a block provided blind by a builder (a different you).

**sky.cactus** 09:27
My general position is:
1. Builder centralization is going to happen no matter what we do.
2. PBS forces builder centralization into the light, which is better than it happening in the dark.
3. Builder centralization comes with unaccountable censorship risks (whether the centralization is in the light or in the dark).
4. crLists provides a solution for builder censorship if we go with PBS.

**jgm** 09:27
I agree with the first three 😆

**sky.cactus** 09:27
Ah, I see what you are saying.  ~~We could require that builders provide a proof of inclusion with their block proposals?~~

**sky.cactus** 09:28
Regardless of whether (4) actually works or not, I still think that given the first 3 points that PBS is good because the alternative is darknet builder centralization, which I believe to be strictly worse.

**jgm** 09:28
Yep, definitely.

**jgm** 09:30
But we're also in a world directly post-merge where PBS doesn't exist in protocol, and realistically is at least a year away.  Guess that's one of the hits we have to take in return for achieving a minimal viable merge, but it still freaks me out somewhat.


### 2022-06-07

**ralexstokes** 22:03
i definitely want builders to be bonded entities on the consensus chain (like validators) w/ enshrined PBS so that we can start to design slashings for the accountable bad behaviors

**ralexstokes** 22:03
in the mean time, we can "self-police" and do a lot of what we would like off-chain

**ralexstokes** 22:04
e.g. i intend to write some mev tooling soon(tm) to essentially be a watch tower that can verify builders/relays follow the `builder-specs` and then as first pass can just raise a loud tweet to get some attention to the foul play


### 2022-06-16

**demelew** 14:56
anyone have that blog which talks about reentrancy in eth2 with "address.transfer" ?


### 2022-06-17

**sky.cactus** 14:59
Are you referring to consensus layer stake withdraws?  Otherwise nothing is changing with The Merge regarding transfers.  Also: There is no ETH2.


### 2023-04-16

**Deleted User** 17:57
What happen if a validator create a lot of transaction in each blocks and sent it to heself how a private transaction? Is it a possibles gas ddos or not?

**pietjepuk** 20:52
Why would that be a ddos? As long abide by the rules of the protocol (i.e. you pay for used gas), you can do whatever you want in the blocks you build.

**Deleted User** 21:15
If it can cause a high gas fees coul turn the network less attractive to users

**pietjepuk** 21:16
But why is this limited to your own blocks? You can just spam the network with transactions now, and pump up the gas price

**pietjepuk** 21:17
it'll cost you though, so you can't keep it up for long

**Deleted User** 21:19
I dont do tests with private transactions

**Deleted User** 21:21
If the gas spent is to validator i believe that it is valid vector atack

**pietjepuk** 21:23
I think you're misunderstanding the rules of transaction inclusion. Ever since EIP-1559, you can't include your own transactions for free [0]. You _have_ to pay the base fee (which is burned). 

[0] Note that including your own transactions was never really "free" even before EIP-1559, because it came at the cost of _not_ including some other transaction that paid you.

**Deleted User** 21:27
I will deep a bit more

**Deleted User** 21:29
Thank you for explain it to me


### 2023-07-01

**zhangkai.** 22:03
Hi guys, where can I find the eth's attack history ?


### 2023-07-02

**jwasinger** 10:54
this is a bit dated (2019) but is a good talk: https://www.youtube.com/watch?v=wLcyIgblIxE


### 2024-06-01

**cobra2048** 05:54
Hi guyes, is anybody knows how to fetch the histroical internal transactions through automated program. I have found a thrid party provide a API, but it is so slow and also request rate limit.

**cobra2048** 05:56
I want utilize the internal transactions to build up a sample data to train a model  to catch scam activity

**cobra2048** 05:58
Or is there any existed dataset that i can used directly


### 2024-09-17

**yeluacam** 09:33
Hi,
I'm looking into the research paper Speculative Denial-of-Service Attacks In Ethereum (https://www.usenix.org/system/files/usenixsecurity24-yaish.pdf) presented in August.

> We evaluate our attacks on an Ethereum testnet and find that by combining ConditionalExhaust and MemPurge, adversaries can simultaneously burden victims’ computational resources and clog their mempools to the point where victims are unable to include transactions in blocks. Thus, victims create  empty blocks, thereby hurting the system’s liveness.
> 
> The attack’s expected cost is $376, but becomes cheaper if adversaries are validators.

Has anyone done an analysis of this attack vector? How concerning is this?

There's a brief Q&A style summary from Blockworks: https://mail.blockworks.com/p/thursday-attacking-mailbag

**yeluacam** 09:35
See also Aviv Yaish's github: https://github.com/AvivYaish/SpeculativeDoS


### 2024-09-20

**fredrik** 23:39
hi! 🙂 this is something the geth team looked into in 2023 when it was brought to the attention of the security team (https://www.researchgate.net/publication/371641235_Speculative_Denial-of-Service_Attacks_in_Ethereum), so it's been on the radar and evaluated.


### 2024-09-29

**yeluacam** 08:23
And what was the conclusion of the evaluation?


### 2024-10-02

**fredrik** 14:54
Most have been known attack vectors which are hard to fix, one was to be looked at by the geth team for a potential improvement


### 2024-10-09

**amit0617** 16:49
[attachment: message.txt]

**amit0617** 17:05
With shaking hands I started typing on terminal
```sh
forge test --match-test testClaimNull -vvvv
```
It succeeded! Test passed! That's it? *I asked myself*
I have both arguments required to deploy a contract at null address. I was thinking, what can be the consequences of so much money to come into existence from thin air? What would I do with that? Would I be asked to burn that money again? With all those questions I chose arbitrum as my first chain for testing(obviously, didn't wanted to lose money in gas fee in the dream of becoming millionaire).
Step 1: Deployed Deployer contract. Succeeded!
Step 2: Call `deployWithdrawer(salt,endowment)` with generated arguments. That too Succeeded!
Step 3: Now what? looked at arbiscan.io searching if there is any contract on null address. *Confused* there wasn't any.
...
But I know how withdrawer contract behave let's ask it for 1 ether 
Step 4: called `withdraw(amount)`. Succeeded! really? 
*Checks balance*
*Crickets*

**amit0617** 17:06
[attachment: screenshot.png]

**amit0617** 17:08
Nothing happened. Curious to know what exactly was going on? I feel I was kept in delusion that I am succeeding but nothing was happening actually. What wrong assumptions did I made? Why it is not a possibility?

**sky.cactus** 17:22
You can't (realistically) farm a specific address.

**sky.cactus** 17:22
It would take you something like until the end of the universe.  2^256 is an extremely large number.

**sky.cactus** 17:23
As for your code, I'm not sure create2 returns the created address.  It may return nothing or a boolean.

**amit0617** 17:35
create2 does return address. It was created for the purposes of pre-computing address deterministically given a salt.

**jochembrouwer** 17:40
CREATE2 + CREATE returns an address (this is put on stack once you've ran into CREATE[2] into EVM). If the contract creation failed, then 0 is put on stack.

(If this was not to case, one has to manually calculate the address which was created in the EVM)

**amit0617** 17:43
> If the contract creation failed, then 0 is put on stack.

That's probably what made the `vm.assume` succeed. Thanks!

**amit0617** 17:47
Also why does `deployWithdrawer()` succeeds? Shouldn't it be failing, if contract didn't got created?


### 2025-01-01

**killari.** 20:21
you just send a transaction to 0x with input data. There's no contract on 0x0 so its a valid transaction to send to an EOA, it doesn't do anything. You can use that feature to send a message with your data


### 2025-05-24


### 2025-07-17

**quillaudits** 12:26
Gm folks 

The first half of 2025 has been an absolute shitshow for hacks – way worse than all of 2024 combined. 

Our team just dropped a full report on every single exploit from January to June 2025, breaking down the vulnerabilities and, more importantly, how to avoid getting rekt.

https://www.quillaudits.com/reports/crypto-exploits-h1-report-2025

We're already gearing up for the next half's report. If you're a fellow security researcher and want to collab with the QuillAudits team, hit us up!


### 2025-07-19

**long_hodl_flight** 11:42
Hello, I'm new here. I saw this proposal that seems quite important. Has this had any attention within the core devs for future inclusion?
https://ethereum-magicians.org/t/eip-7804-withdrawal-credential-update-request/21514

**long_hodl_flight** 11:44
I think that not many stakers have withdrawn their stack, but I'm sure there are many that will find themselves with all the eth stolen after withdrawing. This is why this hasn't been prioritised, but since it's security it could be benefitial to include it before it becomes necessary. Just getting ahead of the curve.

