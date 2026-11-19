mvicari | 2026-03-04 10:25:46 UTC | #1

# Achieving Quantum Safety Through Ephemeral Key Pairs and Account Abstraction

*Thanks to @abaiocchi for his contributions and to @asanso for his feedback*



## Abstract

We propose a quantum-safe wallet design that requires no changes to Ethereum's signature schemes or protocol rules. By leveraging account abstraction, we make each ECDSA key pair single-use: every transaction rotates the signer while the smart contract wallet address remains constant. This eliminates long-term public key exposure, the core vulnerability that Shor's algorithm would exploit, using only today's infrastructure. This aims to solve, at least in the short term, quantum security on the execution layer.



## Introduction

The quantum threat to elliptic curve cryptography is no longer a distant concern. Shor's algorithm efficiently solves the discrete logarithm problem and, as a result, ECDSA. While a cryptographically relevant quantum computer doesn't exist yet, the timeline is shrinking. The Ethereum Foundation has established dedicated post-quantum research efforts, and Vitalik has recently outlined a [broader PQ roadmap](https://x.com/VitalikButerin/status/2027075026378543132).

On Ethereum, an EOA that has never transacted is effectively quantum-safe, since its public key is hidden behind a hash. But the moment it signs a transaction, the public key is permanently exposed onchain, making that address effectively burned from a quantum-resistance standpoint.

Significant work is being done to bring post-quantum signature schemes directly to the EVM, most notably Falcon ([1](https://ethresear.ch/t/so-you-wanna-post-quantum-ethereum-transaction-signature/21291), [2](https://ethresear.ch/t/falcon-as-an-ethereum-transaction-signature-the-good-the-bad-and-the-gnarly/21512), [3](https://ethresear.ch/t/the-road-to-post-quantum-ethereum-transaction-is-paved-with-account-abstraction-aa/21783), [ETHFALCON](https://github.com/ZKNoxHQ/ETHFALCON)) and [Poqeth](https://ethresear.ch/t/poqeth-efficient-post-quantum-signature-verification-on-ethereum/21554/1). These efforts are essential for the long term, but onchain verification still costs upwards of 1M gas for Falcon, while hash-based signatures are currently in the ~200k gas range. These costs could be further reduced by [EIP-8051](https://eips.ethereum.org/EIPS/eip-8051) and [EIP-8052](https://eips.ethereum.org/EIPS/eip-8052), once they get added to the EVM.

Gas cost is not the only challenge in the way of post-quantum signatures: standardization, hardware wallet compatibility and proven resistance to classical attacks are significant obstacles that a new standard for ETH signatures will need to overcome. Even if such a signature was ready, standardization needs time, and fully replacing ECDSA requires protocol-level changes ([EIP-7701](https://eips.ethereum.org/EIPS/eip-7701), [RIP-7560](https://github.com/ethereum/RIPs/blob/eedf04cdeeb4feb141a271cede23260eb66d03b8/RIPS/rip-7560.md)). Our approach is complementary: rather than replacing ECDSA, we make it disposable.



## Proposed Design

We can leverage Account Abstraction to maintain a static identity towards the rest of the blockchain (the smart account), while switching the signer's identity after every transaction. This does not prevent quantum computers from recovering the user's private key, rather makes the private key that was used to sign the previous transaction useless to sign any future transaction.

The scheme is really simple:

1. User appends an address to the calldata of his userOp
2. The Smart Contract Wallet validates the transaction
3. The userOp is executed
4. The authorized signer on the Smart Contract Wallet is changed to the new address

After the transaction is executed, the old private key, even if recovered, is completely useless. Only the address has been communicated to the Smart Contract Wallet, so only part of the hash of the public key has been revealed, making the new private key quantum-safe until the next transaction.

A few practical considerations can be done to ease the process: for instance the user, instead of choosing an arbitrary new address, can generate the addresses to send following a BIP44 derivation path, which is also widely available on currently employed wallets.

![scheme|690x335, 100%](upload://uJrqRzG6FxGOItvlU0eiAotCEvf.png)


## Practical Implementation

This design can be implemented by making some minor tweaks to the base [SimpleWallet](https://github.com/asanso/account-abstraction/blob/95d36a70162e48612dd25e2e28f77a95cf627e7f/contracts/samples/SimpleAccount.sol). All we need is a way to extract the next caller from the calldata and change the owner of the Smart Contract Wallet. We implemented a proof of concept at this [repo](https://github.com/RivaLabsTeam/NiceTry/blob/ba0ad5d5c3a0b02ba44c0cf5ce4a34fa4a14f72d/src/SimpleAccount.sol).

This implementation also aims to solve a key issue we identified: we need to rotate the signer even if the userOp reverts. Otherwise a failed transaction would mean that the current signer of the Smart Contract Wallet is currently exposed. We instead emit an event if a userOp fails, but we still finalize the transaction and execute the rotation part.

With this implementation we recorded some transactions ([example](https://sepolia.basescan.org/tx/0x90a7626224823d5b9bc4eeab95c66ee93d3ff06d5303d65a941af1687d885d54)) and we measured ~136k gas units for an ERC20 transfer, a gas overhead of less than 100k with respect to the same token transfer on the same chain ([example](https://sepolia.basescan.org/tx/0x9e9128d6ce1e23108b0b7738c21a51f6512e23e4a3e8173e69b569bdf6712b83)). This overhead, which is already significantly lower than post quantum signature verifications as of today, comes with the added benefits of Account Abstraction. The gas cost of the user rotation itself, if added to a pre-existing Account Abstraction based wallet is even lower and almost negligible in the greater picture.

### Social Recovery Repurposing 
Another way of achieving the same procedure is by exploiting existing social recovery features of Smart Contract Wallets. Unless some ad-hoc limitation forbids this, we can set the recovery guardian for our account to our own address, requesting an identity recovery after every transaction. This comes with a slightly higher gas cost, since we're abusing a feature meant for a different purpose, but has the upside of being able to start using this quantum-safe wallet design without deploying custom architectures onchain.

Our experiments with this method show that the gas cost overhead that can be expected for this operation is ~30k, while the whole gas overhead of the architecture we were using (without recovery) was around ~110k.[^1]



## Known Vulnerabilities

There is a vulnerability to this design that we are aware of: the **mempool waiting period**. In this period the user's public key is visible and a quantum-capable attacker could retrieve his private key and frontrun him.

This issue is not that deeply concerning at the moment, given that the restricted timeframe the attacker would have to recover the private key would make this exploit extremely harder to exploit if not impossible. If one wants to be completely safe though, the use of **private mempools** can completely eliminate the issue. Furthermore, the vulnerability would be mitigated in the context of L2s due to shorter waiting periods.



## Conclusion

We presented a scheme that achieves quantum safety on the execution layer by rotating ECDSA key pairs after every transaction, using account abstraction to preserve a stable on-chain identity. The approach requires no protocol changes and introduces minimal gas overhead (~100k over a standard transfer). It does not replace post-quantum signature schemes, which remain necessary for a complete long-term solution, but it eliminates long-term public key exposure using only current infrastructure. The main open question is mempool-level exposure: while a transaction is pending, the current signer's public key is visible, and private mempools are the most immediate mitigation.



[^1]: ERC20 transfer [from EOA](https://sepolia.lineascan.build/tx/0xea188f09cee4a9e6d9b79c2a2f92716fb902c6526861dbd20b75141dddd0d6ce), [with simple AA](https://sepolia.lineascan.build/tx/0x25fdc2ad52ff7cc9fad3749e1b9dd3326989319eb1cc94ed52879515fc06862a), [with AA and rotation](https://sepolia.lineascan.build/tx/0x6c4a0f2a31ee206fad11adc80020335eaf9ed0263535aff0f351f473c1980bbd).

-------------------------

mvicari | 2026-05-20 13:00:21 UTC | #2

An update from our side. Since posting this we've shifted the core of the design away from rotating **ECDSA** and toward proper post-quantum signature schemes.
 
The architectural idea is the same: a stable **ERC-4337** account address with per-transaction signer rotation. What rotates is now a hash-based keypair rather than a disposable **ECDSA** one. The primary motivation is the mempool exposure we flagged in the original write-up.
 
We presented the original design at *EthCC* and across the PQ call series, and feedback converged on the same point: the construction was elegant but the residual mempool window made it hard to recommend as a standalone defense. Hash-based one-time and few-time signatures remove that window entirely, at a gas cost that is not dramatically out of line with the overhead we measured for the *ECDSA-rotation* scheme.
 
What we experimented with, considering **NIST Level 1** security:
 
* *Winternitz one-time* (**WOTS+C**) as the signature primitive. Onchain verifier __[available here](https://github.com/RivaLabs-Core/NiceTry/blob/40a1286d18dee2a92631da82a52e484fa9a3628c/other-implementations/wots/WotsCVerifier.sol)__. Signature size 468 bytes in the current encoding and verify gas ~73k example tx on sepolia
* **FORS+C** as a few-time signature. Verifier __[available here](https://github.com/RivaLabs-Core/NiceTry/blob/40a1286d18dee2a92631da82a52e484fa9a3628c/src/Verifiers/ForsVerifier.sol)__. signature size 2448 bytes in the current encoding  and verify gas ~35k example __[tx on sepolia](https://sepolia.etherscan.io/tx/0x46315b6a8e94ec36e69e7d497cfb4bd5f3ba72885293e3e27c8336d4ae700c04)__
These values depend on parameters that can be tuned while maintaining NIST Level 1 security, trading off a larger signature for cheaper verification and vice-versa.
 
Signing cost (hash calls to build the keypair): ~830 for WOTS+C, ~2.4k for our standalone FORS+C, vs. ~35k for full SPHINCS. Fewer hashes also means faster signing, which matters a lot on devices that are slow at hashing such as hardware wallets, where signing time is dominated by hash throughput.
 
We're currently treating FORS+C as the primary scheme. The deciding factor is the failure mode under key reuse, which causes WOTS+C to break catastrophically the moment two messages are signed under the same key. FORS+C degrades gracefully under bounded reuse, which we judged more important than WOTS+C's advantage in signature size and verification cost, at least for certain use cases.
![PqUXChart|512x401](upload://4YmiE3gsHFiMtIouBr9dj9u5PX0.png)

 
Testing FORS, WOTS, SPHINCS, and *Protating ECDSA* exposed how much signature size, signing time, gas overhead, and key reuse risk each shape the protocol in practice. The qualitative chart below maps each scheme across these four axes. A smaller area indicates better overall user experience.
 
The full spec is available __[on Github](https://github.com/RivaLabs-Core/Ephemeral-Keys-Protocol)__, alongside the __[reference implementation](https://github.com/RivaLabs-Core/NiceTry)__. Issues, PRs, and pushback all welcome.

-------------------------

