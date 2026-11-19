# #3298-reservoir

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-08

**gaxanh** 01:58
<@508125616940515329> 

In summary, I think we need a reservoir with semantics similar to EIP-8037.

The reasoning is as follows.

The final refund today effectively comes from deleting a storage slot that no longer exists. All other refund operations are adjustments to the accounting, so they should be treated more like a refill mechanism, similar to the one in EIP-8037.

State-access fee accounting is also not as simple as charging for an update and refunding the cost when the original value is restored. There are more complicated cases, such as creating an account with `CREATE` and then transferring Ether to it. In such cases, the accounting becomes significantly more complicated.

From a gas-quality perspective, the current refund counter has the drawback of locking the refunded gas until the end of the transaction. During the transaction, this gas cannot be reused: you cannot take gas that has just been refunded and use it for another state-access operation. A reservoir does not have this limitation.

State-access fees currently account for a large portion of execution costs, and this will become even more significant after EIP-8038. Separating state-access costs into a distinct fee dimension could free up a significant amount of execution capacity and would also be a better fit for a future multidimensional fee market.

More importantly, this provides a sustainable solution to the problem of contracts running out of gas due to cold-access costs. Existing contracts that hardcode gas amounts can break after repricing cold accesses. The current workaround is EIP-2930, but EIP-2930 itself becomes increasingly obsolete and more expensive after EIP-7981. Putting state-access gas into a separate reservoir and drawing from that reservoir would address this problem directly, without requiring EIP-2930.

In summary, the existing refund counter should be removed and replaced with a counter/reservoir with semantics similar to EIP-8037.

**gurukamath** 12:27
Removing the refund counter mechanism would be nice since that will simplify the post transaction settlement. Plus EIP-3298 already gets rid of the gnarly case of `STORAGE_CLEAR_REFUND`. Worth considering if there are any security implications to refilling the execution gas refund like this though.

**gaxanh** 13:12
I don’t see any security issues with applying the mechanism specified in EIP-8037 and EIP-8038. A valid SSTORE continues to prevent writes below the stipend, while the refill cannot give a frame more gas than the amount it was originally allocated. If I’m missing anything, please let me know.

