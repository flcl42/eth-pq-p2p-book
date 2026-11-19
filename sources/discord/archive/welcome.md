# #welcome

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2020-08-18

**djrtwo** 00:27
🚨  PLEASE READ THE FOLLOWING BEFORE GETTING STARTED  🚨 
                      (failure to do so may result in a kick / ban)

👋  Welcome to the Eth R&D server! We're excited to have you join us in exciting, technical conversations about all things core Ethereum. Your account does not become active until 10 minutes after joining, so please take a moment to read the following.

Getting Started Resources
+ Channel Guidebook: https://github.com/tvanepps/EthereumDiscordGuidebook
+  EthResearch: for deeper research posts & async dialogue http://ethresear.ch/

This server is dedicated to:
✅  Items actively affecting Ethereum mainnet ( <#745077610685661265> )
✅  R&D aimed toward enhancing Ethereum mainnet ( <#688075293562503241> )
✅  R&D pushing toward a major upgrade to Ethereum's core consensus ( <#598292067260825641> )

This server is not for:
❌  Solidity education / feedback. check out the CryptoDevs discord: https://discord.gg/5W5tVb3
❌  Basic support / technical questions. There are many resources to get you up to speed:  https://ethereum.org/en/learn/
❌  Governance discussions. While the line can get blurry, try to err on the side of technical debate.
❌  Promoting one's business, proprietary solution, or token: we have a zero tolerance policy on this.

If you are just getting started, please lurk and get a feel for how things work. Just watching conversations and following threads can be incredibly enlightening! Please be civil and respectful. If you'd feel uncomfortable saying something in person, that's a sign you shouldn't say it here.

Thank you for joining! Do your part to keep our corner of the internet awesome <:eth2:595693639913570305>


### 2025-02-21

**mohammadarabnejad** 08:05
Mohammad


### 2026-06-06

**gaxanh** 07:39
8038-access-gas


### 2026-06-15

**cryptowolf0346** 23:38
Cryptowolf


## Thread: 8038-access-gas


### 2026-06-06

**gaxanh** 07:39
After reviewing 8038, I noticed that gas reimbursements for state access/update operations were not being allocated properly. All costs except STORAGE_CLEAR_REFUND are created within the same transaction, so we need to rearrange them in a logical way.  My proposal is to add a separate reservoir, with all refunds added to this reservoir, and all state access operations using this reservoir before using gas_left. This model is similar to the 8037's state_gas_reservoir. Would this significantly complicate the implementation? What do you think? <@968526635735326741>


### 2026-06-08

**misilva73** 08:36
I think it will complicate things significantly - I think it is too late in the fork. Also, it only covers refunds for slots created in previous transactions, which is a case that we will likely want to tackle for holistically in the future - state clearing incentives.

**misilva73** 08:40
Maybe somehting to consider for the next fork?


## Thread: Cryptowolf


### 2026-06-16

**mariusvanderwijden** 07:02
Lol

