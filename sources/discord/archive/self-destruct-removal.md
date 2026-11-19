# #self-destruct-removal

Eth R&D Discord, category: Execution R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2023-04-04

**wjmelements** 19:26
The in-place upgrade functionality I am using SELFDESTRUCT for can be achieved with a SETCODE opcode. I already started a spec for it a couple years ago. If SETCODE is added in the same upgrade that SELFDESTRUCT is broken, that would be ideal for me.


### 2023-04-05

**ricmoo** 04:27
Poke. Just putting my two-cents in. I like self-destruct. (But at fine getting rid of the refund counter ;)) 🙂

**daniellehrner** 08:26
Is there already an EIP for SETCODE?

**rudolf6** 22:19
Hey all, here's a quick intro summary for those that might not have context on why we are discussing changes to SELFDESTRUCT.. Will try to add more info there as conversations happen. (The goal is to organize more discussion here in channel in the coming weeks.) 

https://efdn.notion.site/efdn/Selfdestruct-Verkle-4873f2946fd54911aaf64ea802becb39


### 2023-04-07

**ricmoo** 15:49
I added a few links to some of my projects that use self-destruct here: https://twitter.com/ricmoo/status/1644366362419032065?s=46&t=4AO0rTqq96dYfzxweu6_8Q

**.austingriffith** 16:01
hope I explained the SD situation correctly. So <@358385024573243393> how do you feel about EIP 6780 and still allowing Create2+SD but just in the same transaction?

**ricmoo** 16:08
I feel that doesn’t really help contract upgradability.

**ricmoo** 16:09
It works for emulating rich transactions via wisps.

**ricmoo** 16:09
But I’d rather have rich transactions. 🙂

**ricmoo** 16:09
Is the main issue with SD the refund counter? I’m fine nixing that. 🙂

**sky.cactus** 16:18
I don't believe so.  The main issue is having mutable code IIRC.

**sky.cactus** 16:18
That is, the code at some address can change after it has been set.

**.austingriffith** 16:18
https://eips.ethereum.org/EIPS/eip-6780 nicely sums it up as "The SELFDESTRUCT opcode requires large changes to the state of an account, in particular removing all code and storage. This will not be possible in the future with Verkle trees: Each account will be stored in many different account keys, which will not be obviously connected to the root account."

**sky.cactus** 16:18
Been a while since I was involved in this though, so I may be mis-remembering.


### 2023-04-08

**_shemnon** 17:52
Both mutable code and state deletion are bad for different reasons, but state deletion presents the bigger more widespread problem with no real way to mitigate the impact.


### 2023-04-10

**wjmelements** 19:40
Yes, the reason it is removed is that it clears an unbounded amount of state. Mutable code should be fine.

**wjmelements** 19:42
Refund abuse was previously patched for London.


### 2023-04-19

**wjmelements** 23:03
Created EIP: https://github.com/ethereum/EIPs/pull/6913/files


### 2023-05-24

**rudolf6** 18:53
Re-sharing for visibility:

https://discord.com/channels/595666850260713488/745077610685661265/1110939201324728400

**rudolf6** 18:55
For tomorrow's ACD: 
> we'll be going over Dedaub's impact analysis of SELFDESTRUCT removal, which you can read here: https://docs.google.com/document/d/1HDbym5YOoYj63xswMAwvt5Psh4JaI0biY06b6ZvYV2s

**rudolf6** 18:56
cc <@358385024573243393> <@418000431814279181> (and others!) would be great for you to join tomorrow if possible

**wjmelements** 21:02
This is what I will say in the meeting regarding SELFDESTRUCT and SETCODE https://docs.google.com/document/d/16Gk5KjqLrDC65hEFDu28DgEQLpIOfWcYFdFdv61f9Jk/edit?usp=sharing


### 2023-05-25

**yoavw** 03:07
I have some concerns about SETCODE.  I won't be able to join the call tomorrow so I'll paste them here:
https://notes.ethereum.org/@yoav/SETCODE-security-considerations

As for the reasoning that certain sophisticated trading strategies become too expensive if they can't mutate their code and have to implement an upgrade mechanism, I'd argue that they abuse a current unintended consequence (SELFDESTRUCT+CREATE2 allowing metamorphic contracts).  IMHO breaking many other things (as I detailed in the note above: user expectations of existing contracts, account abstraction, storage pricing...) in order to preserve that oversight, may not be the best trade off.

When Intel released 386, I recall arguments against the use of MMU features (memory protection) in operating systems because it broke self-modifying code which was used by some optimized games (but mostly by viruses for anti-debugging tricks).  Eliminating self-modifying code was a good call then and improved security and stability.  Eliminating it in Ethereum now makes equal sense.

**wjmelements** 03:56
x86 has self-modifying code. That's how JITs work.

**wjmelements** 04:09
> Code read is cheap, storage is expensive, for a good reason.
Code is stored sequentially; storage is random-access.

**yoavw** 04:09
Of course it does. But it requires mprotect to make it writable so it broke legacy games.

**yoavw** 04:10
Btw, platforms like iOS prevent it altogether. Only safari has the jit entitlement. Other apps can't self modify

**yoavw** 04:11
In many cases it's still cheaper to read sequentially from code and then access it in memory. The cost of memory expansion is lower than sload

**wjmelements** 04:13
This reflects how it is actually cheaper to read sequentially than random-access

**yoavw** 04:13
I should have also started, I think setcode is a really elegant way to preserve the functionality. I'm just concerned that preserving that functionality in any way will have negative implications

**yoavw** 04:16
Sequential access is indeed cheaper, but is it so much cheaper that we should price it at 3 gas while random access costs 2100 per word?

**wjmelements** 04:16
It's actually 100 if you're comparing warm to warm

**wjmelements** 04:16
100 for warm SLOAD is probably too high but that's another discussion

**yoavw** 04:17
100:3 is still quite a ratio. But I don't have the tools to calculate the true cost difference. With mechanical drives it probably made sense. With flash, not as much

**yoavw** 04:18
But my bigger concerns are not about the price. It's about breaking immutability for non proxy contacts, and about breaking account abstraction

**wjmelements** 04:18
I don't understand your DoS argument regarding account abstraction. How is code changing fundamentally different than storage changing in the static analysis? The supposed library can branch on storage.

**yoavw** 04:21
See the storage rules in ERC 4337. During validation, nodes only allow access to the account's own storage, and to 3rd party contracts if the slot is a keccak of the account (the way mapping works). So a single slot can invalidate a single account's transaction. We don't have an equivalent with contracts

**yoavw** 04:22
Btw, to continue the self modifying code, Ethereum will also still have self modifying code after 6780. You'll be able to generate code, execute it and selfdestruct within the same transaction. It just won't work across transactions.

**wjmelements** 04:27
So, to restate this point, ERC4337 only allows accessing a subset of account's storage so that transactions are guaranteed to be independent. This might explain why ERC4337 is not adopted, since you would only be able to do actions that do not interact with other accounts. You could not, for example, do any kind of DEX trade. Perhaps I am not understanding correctly though.

**yoavw** 04:31
I guess you're not familiar with the ERC, nor with the current level of its ecosystem. So:
1. The limitations are only during validation. It's where you're supposed to validate the signature. During execution you can do whatever you like. Rollups like zksync also adopted it and apply the same rules for the same reason.
2. Re adoption, you're welcome to join the "4337 mafia" group with over 900 active developers or watch the entrypoint contract on networks like polygon (over 10k transactions in the past month)

**yoavw** 04:31
Aside from security, at the intent level, weren't smart contacts meant to be immutable by design?

**yoavw** 04:35
4337 aside, I'd argue that it is impossible to have a decentralized mempool for account abstraction with code mutability. Previous AA proposals also applied such validation rules

**wjmelements** 04:36
That people are using mutable code even when it requires some downtime between transactions signals its value. The advantage of not having to migrate your entire identity between addresses is substantial.

**yoavw** 04:36
Can you suggest a way to prevent mass invalidation without giving up on code mutability?

**wjmelements** 04:36
I'm playing DnD rn but I'll read up on AA before ACD

**yoavw** 04:37
Any proxy achieves that

**wjmelements** 04:37
Not if the proxy must be competitive at DEX trading

**wjmelements** 04:38
If we want regular users to use smart contract wallets and be competitive at DEX trading we want mutable code

**yoavw** 04:38
Hence my point about the trade off. If we have to give up on account abstraction, security guarantees, etc. in order to make some trading strategies cheaper, is it a good trade off?

**wjmelements** 04:39
Not cheaper, available really. If you're not cheap enough to compete you're not trading at all.

**yoavw** 04:40
The playing field is level. Others also have to play by the same rules

**wjmelements** 05:34
I think I understand the issue now. Mutable code makes static analysis more difficult for account abstraction by making code like storage. ERC-4337 bundling prevents overlapping mutable accesses, so mutable code would prevent accounts in the same bundle from interacting with the same code, not just the same storage.

Static analysis could trivially detect mutable code by finding SETCODE if not for DELEGATECALL. So the presence of either DELEGATECALL or SETCODE in a contract should mean the contract is treated as mutable storage for the purpose of determining exclusivity. Other contracts can be treated as immutable and be accessed by all senders in the bundle.

**yoavw** 05:37
No, the issue is a change in code between the first simulation (when the op is added to mempool) and the 2nd simulation (at the time of inclusion). The setcode could happen in some block in between.

Excluding any contract that has delegatecall will render AA useless. Almost all accounts are proxies so they always delegatecall. And static analysis at the time of 1st simulation doesn't help if the code can change between the simulations

**yoavw** 05:38
It's not just about overlap inside the current bundle. It's about overlap in the entire mempool.

**wjmelements** 05:40
Can they not overlap with the mempool with respect to storage?

**yoavw** 05:41
Think about it like the flashbots relay, but without the include-in-block-N-or-never. The relay spends CPU simulating many transactions and guarantees non revert (like flashbots protect). But the state can change, and invalidate a large number of transactions already simulated by the relay.

So something like this, but decentralized.

**yoavw** 05:42
Not during validation. They can overlap in execution though

**wjmelements** 05:43
I guess I don't understand this distinction.

**yoavw** 05:45
Flashbots relay can defend itself against DoS (where someone sends valid transactions and then frontruns them to invalidate them) because it's centralized. So it can throttle by IP, use an API key, etc. But a mempool can't do that. So it needs to protect itself against mass invalidation without throttling specific senders.

**wjmelements** 05:46
(Flashbots uses a reputation system)

**yoavw** 05:47
Consider how an eoa works. You have a validation stage, where the ecdsa signature is checked, the nonce is verified, and the balance is checked to ensure that the eoa can pay. Then there's the actual execution of calldata.

Account abstraction moves validation to evm. So there's a validation stage where a function in the account is called to check if the op should be accepted, and then there's the execution.

The rules only apply during validation. In execution you can do anything

**yoavw** 05:48
I know. But in the mempool, accounts are ephemeral. No reputation.

**yoavw** 05:49
4337 borrowed the notion of reputation for staked entities like paymasters or factories. These contracts are allowed to break the rules and access shared storage but they are throttled by reputation. 

For accounts there is no stake so no Sybil resistance and therefore no reputation

**yoavw** 05:50
https://notes.ethereum.org/@yoav/unified-erc-4337-mempool

**yoavw** 05:50
This would be an easier read than the EIP, and explains the rationale

**wjmelements** 05:56
Ok I think I understand validate-execution separation in ERC-4337 now.

**wjmelements** 06:00
I think you may be misunderstanding my usage of exclusive; I don't want to exclude it for all but I want to prevent overlap similar to storage.

**wjmelements** 06:01
I think it presents the same issue as storage though.

**yoavw** 06:02
But accounts legitimately delegatecall the same contract. For example gnosis safe is a proxy. They all delegatecall the same implementation. And this implementation itself has delegatecall in its bytecode because it supports modules. If we banned delegatecall to shared contracts, we would have to ban Safe.

**yoavw** 06:03
Accounts seldom need to access shared storage during validation (where they typically just check a signature or some internal configuration). But they often access a common implementation, a library, etc.

**yoavw** 06:12
I need to get some sleep. It's already morning and I've been up for 24h. I'll be back later.

**wjmelements** 06:30
I see how the change causes static analysis for ERC-4337 to be more complicated, because storage is less-likely to overlap in the validation step than proxy code. The recursive nature of delegatecall can make it expensive to prove immutable execution. My proposed solution is not acceptable to you because validation would limit the ability to delegatecall within shared libraries. I expected this impact of this limitation to be minimal because those shared libraries would have to be themselves delegatecalling within validation for the overlap to count for exclusivity. But you cite Gnosis which has this behavior. I am surprised that Gnosis could be part of the validation step but if such recursive delegatecall were penalized in validation it would likely be replaced by another mechanism.

Thanks for your patience.

**yoavw** 11:16
The behavior of Safe is actually quite a common pattern in smart accounts. A proxy pointing to an implementation, and the implementation supports modules or uses diamond storage.

**yoavw** 11:17
But thinking about the problem some more, I'd like to explore a solution that might satisfy the seemingly conflicting goals.

**yoavw** 11:29
I do like the idea of cheap explicit upgradability and I agree it has good use cases. Account abstraction actually being one of them. What scares me is implicit upgradability.

If we modify setcode to revert when called in a delegatecall context? It would then only be able to operate on the contract that has this opcode.

1. It seems to solve the use case you're concerned about. The trading contract could use this opcode.
2. It solves the issue of breaking user expectations because static analysis can easily find out if a contract is upgradable. Etherscan, for example, could show a clear indication that it's a mutable contract.
3. It doesn't conflict with account abstraction. The mempool nodes can check mutability for all the contracts involved in validation. Schemes like 4337 could add a rule: no calls to mutable contracts, but the account itself may be mutable since it can only invalidate its own ops this way.
4. It can't affect existing contracts in unforeseen ways because they don't have this opcode.

The only thing it doesn't solve is the pricing difference between storage and code. On that issue I'd like to hear the opinion of client devs. Is sequential access that much cheaper than random access?

**yoavw** 11:29
If the pricing issue is something clients can live with, would such compromise make sense?

**wjmelements** 12:26
Forbidding setcode within delegatecall would be okay with me. I was hoping current delegatecall proxies would be able to switch patterns but since it simplifies the static analysis so much I agree with the change.

**yoavw** 13:41
So the remaining issue is storage, but I don't have enough information about the actual cost of sequential access vs. random access so let's defer this to core devs.

**lightclient** 14:02
sequential vs random access of storage slots? pricing scheme is the same for both

**wjmelements** 14:06
No, we were comparing codecopy vs sload

**wjmelements** 14:08
(Codecopy of one word is 6 while sload is 100)

**wjmelements** 15:35
Made this change https://github.com/ethereum/EIPs/pull/7071


### 2023-09-01

**.vbuterin** 06:52
Is SETCODE useful when pretty much every wallet will have to be a delegatecall forwarder anyway for gas savings reasons?

**.vbuterin** 06:53
(btw, I wonder if at some point we should just enshrine delegatecall forwarding; like, give each address a "my code lives here" address, and an opcode to change it)

**_shemnon** 17:12
Would a "precompile" serve that better?  Create a canonical EVM bytecode then clients can identify the codehash and optimize the dispatch?  

But this illustrates the complexities of forwarders: who has the authority to update the target address?  The EOA of the address (in context of EIP-7377)?  An EOA set at deploy time? Any contract? Can that updater be updated?  and if so by who?  Which starts the whole loop over again (who can update the updater updater) and we have to settle on a base case.

One and done enshrinement (like 7377 does for EOAs) is easier to assess for security, but standards and practices for who can update smart contracts will continually evolve, so I feel leaving it in the EVM layer is ultimately safer than enshrining one practice in the protocol layer.


### 2023-09-02

**.vbuterin** 10:46
The idea would be that a contract itself can call a `SET_CODE_ADDRESS` opcode that changes which code calls get read from


### 2023-09-10

**.vbuterin** 04:01
Quick check:

**.vbuterin** 04:02
Does the current SELFDESTRUCT EIP mean that SELFDESTRUCT can no longer "burn" ETH in the sense of literally removing it from circulation?

**.vbuterin** 04:04
ooh taking a quick look, it seems like it's still possible to use it to burn

**.vbuterin** 04:04
ideally we would find a way to remove this option; maintain a hard "execution layer does not just destroy eth" invariant

**sky.cactus** 04:52
What benefit does this bring?  You can "provably" still burn ETH by sending to a chosen address (e.g., address 0).

**.vbuterin** 10:17
having more invariants is good, by default

**.vbuterin** 10:17
eg. having an easy-to-instrument way to compute the "current total ETH supply" would be nice

**.vbuterin** 10:18
you can obviously do that now if you jerry-rig the execution client, but if we get rid of the selfdestruct burn then you would only need to jerry-rig the consensus client

**sky.cactus** 12:28
The amount of error produced by self destructed ETH is insignificant compared to the amount of error introduced by sending to address `0`, `0xdead...` and such.

**sky.cactus** 12:28
All change creates risk, and this one doesn't appear to add value that offsets that risk.


### 2023-09-11

**draganrakita** 11:17
Looking at EIP-6780. I got confused by this 
`Note that when verkle tries are implemented on Ethereum, the cleared storage will be marked as having been written before but empty. This leads to no observable differences in EVM execution, but a contract having been created and deleted will lead to different state roots compared to the action not happening.` 

If we create the account inside tx, we can assume that we will not touch database storage (merkle or verkle) as we know it is in memory.

So should Crate -> Selfdestruct be just in memory things and not effect the tries?

**sky.cactus** 11:37
You mean have a special case for create and self destruct within a single transaction?

**sky.cactus** 11:38
Hmm, I guess not a special case if self destruct is removed/neutered.

**draganrakita** 11:52
This, it is now noop operation, if storages needs to be saved it becomes different thing from before

**sky.cactus** 11:53
It may add complexity if a client does in-memory tree updates perhaps?  That is, your proposal is simple if we assume that treeification isn't done until *after* the transaction is completed.  If you are doing them as you go though, then perhaps it is harder?

**draganrakita** 13:16
You would still need to go thought all of them to mark them as "empty" (not sure if this means every storage slot or storage in general).

**draganrakita** 13:19
Maybe I need clarification on what does it mean for "storage to be written empty"

**_shemnon** 16:18
This was left in because Optimisim uses it in their L2 intentionally. As far as I know that's the only existing use case that depends on it, and it was instituted prior to the deprecation notice.  

My instinct is that we should leave this in place until we do the final change to migrate SELFDESTRUCT to a SENDALL operation. (as part of the verkle migration?)  That should give optimism enough time to craft another solution.


### 2023-09-13

**wjmelements** 22:48
I imagine SETCODE as the best way to update code for EOAs. I don't like that the current version of eip7377 does not allow updates. Contracts like UniswapV3 require callbacks and supporting potential future contracts that utilize such callbacks without having to migrate all of your assets to a new address should be a goal of AA.


### 2023-12-29

**.vbuterin** 23:58
in theory, changeable code is what delegatecall forwarders are for

**.vbuterin** 23:58
that said, if we think delegatecall forwarders are too cumbersome, then it could make sense to enshrine a feature to replace them

**.vbuterin** 23:59
I actually think SETCODE is not the right idea, because delegatecall forwarders also server another function, which is to reduce per-contract deployment costs

**.vbuterin** 23:59
The right thing is probably to add a `CODE_ADDRESS` field to the account header

**.vbuterin** 23:59
so then "account code" becomes a store of immutable big blobs, and contracts point to which one they want to use


### 2024-01-01

**wjmelements** 20:29
Yes this is a good design and could be used to make common deployments much cheaper.

Solidity introduces the concept of `immutable` fields that are parameterizations of code for deployment configuration. I suspect each tweak would still require a separate code-address deployment though most of the rest is the same. They use `immutable` fields instead of `SLOAD` because the runtime gas is lower. Perhaps these `immutable` fields could be supported with immutable configuration parameters also in the account header, or perhaps `SLOAD` could be made to require less gas by asserting the expected storage value in transaction access lists.

**wjmelements** 21:04
A similar `immutable` concern was raised with the `CREATE2COPY` EIP https://ethereum-magicians.org/t/eip-5478-create2copy-opcode/10419/10 which was similar to my `CREATELINK` EIP which preceeded it.


### 2024-02-24

**.vbuterin** 00:17
Anyone want to push forward on an EIP for `CODE_ADDRESS`?


### 2024-02-26

**wjmelements** 21:11
I presented the design to core developers in January and there wasn't much interest in it.


### 2024-02-27

**wjmelements** 15:01
A CODE_ADDRESS EIP should also have an opcode for reading the code address, and needs to determine the behavior of the extcode opcodes.


### 2024-02-28

**.vbuterin** 02:47
what were the arguments against?

**wjmelements** 17:16
Nobody addressed it at all. The purpose of my presentation was to get feedback on the alternative specifications, but they only discussed motivation, which was not the topic I had prepared. I don’t think this means they have no preference on the specification. I think it means they have no interest in CODE_ADDRESS or any other variant.

**wjmelements** 18:10
Their main concern with the motivation is that proxies can delegatecall. But this method will always lose gas auctions to non-proxies because of the base fee. The result is centralization of trading into top firms that can afford to relocate all of their assets each upgrade due to economies of scale. ACDE got confused when I said this though; they think I am proposing a carve-out for MEV bots. But everyone has to participate in auctions in DeFi, and only the most-successful bots can afford to migrate their assets between addresses during an upgrade.

I suspect there are other reasons to prefer SETCODE over DELEGATECALL but this is the impact for me. Selfdestruct removal is about to make my upgrades much more expensive so I have to focus on developing smart contracts for the next two weeks.

**wjmelements** 18:54
https://www.youtube.com/live/FhMBatolkOM?si=rZ6HpW_ur0wCGs24&t=3226
Presentation starts at 53:53
ACD Response begins at 59:29


### 2024-03-28

**.vbuterin** 23:57
Can someone explain the disadvantage of delegatecall forwarders in gas auctions?

**.vbuterin** 23:58
ah is it just a gas overhead thing?


### 2024-04-29

**wjmelements** 05:39
Yes, and only because the base fee is burned


### 2024-12-20

**timbeiko** 17:58
Given we've removed SELFDESTRUCT, I'll move this channel to the graveyard 🪦

