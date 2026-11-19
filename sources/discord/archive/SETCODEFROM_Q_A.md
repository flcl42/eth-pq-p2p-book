# #SETCODEFROM_Q_A

Eth R&D Discord, category: general. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-07

**gaxanh** 00:17
I will reiterate this just one more time: SETCODEFROM does not help reduce costs for duplicate contracts that do not utilize it, whereas EIP-8058 does. I believe it would be better to adopt both of these proposals.

**cperezz.eth** 07:26
"does not help reduce costs for duplicate contracts that do not utilize it"

WDYM here?

**gaxanh** 09:29
What I mean is that declaring it via the access list allows the discount to apply to any contract that is eligible for the discount, whereas the SETCODEFROM opcode needs to be installed inside the contract itself, such as Uniswap pools.

Right after Glamsterdam was deployed to Sepolia, the cost of creating a UniswapV3 contract increased by 34M gas, roughly 6x the previous cost, even though deduplication could have saved a significant amount. And of course, it cannot install SETCODEFROM.

https://sepolia.etherscan.io/tx/0x601a35e7173edcc1e3e5a46e24dc938ba5eec95c11b74ec2efb312636c55459a

**cperezz.eth** 09:54
Doesn't every pool have different bytecode due to constants hardcoded in the contract? I might be wrong. But if this is true, both SETCODEFROM and 8058 fail here.

I agree that for already-existing factories or deployers, SETCODEFROM doesn't work. WOuld have needed to be added earlier. They can't opt in

But for the use-case you describe, I'm not sure how 8058 would work

**gaxanh** 10:40
> Doesn't every pool have different bytecode due to constants hardcoded in the contract? I might be wrong. But if this is true, both SETCODEFROM and 8058 fail here.

You're right. Uniswap Pool contracts use immutable parameters at initialization, which is probably the biggest missed optimization here.

> But for the use-case you describe, I'm not sure how 8058 would work

Under the EIP-8058 spec, you add the address you want to receive the discount for to the EIP-2930 access list — in this case, the address where the contract is intended to be deployed. This mechanism is global by design, so it can be applied to any contract.

**cperezz.eth** 10:48
> in this case, the address where the contract is intended to be deployed
No, IIRC (wrote this EIP some months ago already), the AL contains the codehash of the EXISTING BYTECODE and the address of an account holding it. 

Not where you want to deploy it.

**cperezz.eth** 10:48
So your second sentence isn't correct

**cperezz.eth** 10:49
This is why I was opposed to 8058 after SETCODEFROM existed.

It basically can do almost the same (except non-hardcoded-constant factory deployments), and allows you to do alot more things

**gaxanh** 10:58
<@703742742135570499> 
You're right, I made a small mistake here. More precisely, you would first deploy a template contract and pay the full code deposit cost. In subsequent transactions, that address can be added to the access list to receive the discount. As mentioned above, the access-list approach is clearly much more flexible than an opcode-based approach

**cperezz.eth** 11:52
I don't think is "THAT MUCH FLEXIBLE".

Notice that the fact that you have to deploy this first contract, makes the SETCODEFROM already possible to setup too.
I think the issue is mostly to tell Solidity devs to not hardcode into constants stuff such that they can make code reusable.

**cperezz.eth** 11:53
Anyways, just wanted to make sure we understand the real reach of 8058 vs, 8298. I think the latter is a better deal considering they do almost the same. And 8298 solves a lot more other problems like PQ migration and smart-account transition as well as smart-account updates

**gaxanh** 12:25
<@703742742135570499> 
Each has its own strengths, and they are not mutually exclusive. In short, both can be included in the same upgrade.

SETCODEFROM has a clear advantage when it comes to post-quantum contracts; that much is undeniable. But when it comes to optimizing duplicate bytecode, 8058 does a better job in both reach and backward compatibility.

The reason is straightforward: SETCODEFROM is a new opcode, so it cannot be easily integrated into existing contracts. Even for new contracts, adopting it requires deploying a new contract, which makes testing more complex than simply deploying the original contract and adding a line of client-side code to integrate the access list. There is no new execution flow involved—just integration—and it remains compatible with any contract deployed with duplicate bytecode.

This is not a design flaw. It is simply a consequence of SETCODEFROM carrying too many expectations on its shoulders: it is expected to help accounts migrate to post-quantum security while also providing a mechanism for bytecode deduplication discounts.

In short: 8298 specializes in post-quantum migration, with deduplication as an additional benefit. 8058, however, is the one that is truly purpose-built for deduplication discounts.

