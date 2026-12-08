z0r0z | 2026-12-05 10:34:07 UTC | #1

Accounts commit to a post-quantum key now, while secp256k1 is still safe. The first entry is final against ECDSA: a later break of the key can't replace, append to or revoke it. Corrections use a hash secret (sealed, then revealed seven days later), never the key.

It's live on mainnet: [`0x0000000000002128fD14004c9f5EA831e93f2022`](https://etherscan.io/address/0x0000000000002128fD14004c9f5EA831e93f2022#code), verified, no owner, no upgrade path, no fees.

**Where it fits**

The plan for PQ accounts is clear: EIP-8141 frames, a way to set code permanently, and a standard PQ smart account that users switch to. If you switch in time, you don't need this registry. It's for everyone who hasn't switched when an emergency comes. One storage write today commits you to the key your future account will use, and a fork can honor it if it ever has to freeze ECDSA.

* [EIP-7932](https://eips.ethereum.org/EIPS/eip-7932): `alg` is a 7932 algorithm type and `commitment = keccak256(alg || pk)`, so an entry names the native PQ address its key would control. Any non-zero type works, so it covers whichever scheme your future account uses.
* [EIP-8288](https://eips.ethereum.org/EIPS/eip-8288) makes PQ signatures cheap to verify. The registry says which key an account committed to before the break. They complement each other.
* [EIP-8425](https://eips.ethereum.org/EIPS/eip-8425) keeps its core simple by leaving pre-freeze commitments out, which makes sense at the protocol level. The objection raised there is that a commitment could have been registered after a private break. That's true for late registrations, not for early ones, as long as ECDSA can't touch the entry afterwards. This leaves 8425 as is and covers owners without a seed (raw keys, exchanges, HSM, MPC). If a consumer also accepts seed proofs, a valid seed proof should prevail.
* It's the account-side counterpart of [EIP-8483](https://eips.ethereum.org/EIPS/eip-8483) for validators.

**How**

* `register` from the account itself, or `registerFor` with its EIP-712 signature so anyone can pay the gas (ERC-1271 for smart accounts).
* Each entry records `registeredAt` (never changes), `keyAuthorized` (the account's own key wrote it, not a delegate or module), and `contestedAt` (a later different registration is recorded as a dispute, never applied).
* The registry records facts and leaves policy to the reader: a fork picks its cutoff, whether to require `keyAuthorized`, and its dispute rule (first wins, order-independent, or a hybrid with a safe date). The storage layout is part of the spec, so a fork can read entries straight from state.
* `rotate` needs the preimage of a stored secret hash, sealed and revealed after seven days, so a reveal copied from the mempool is useless. A spent hash can never be reused. A zero hash makes the entry permanent.
* Solidity 0.8.39, four separate security reviews, fuzz and invariant tests.

**Prior work this builds on**

* [Quantum disaster recovery](https://ethresear.ch/t/quantum-disaster-recovery/4042) (2018).
* @iAmMichaelConnor's [recovery registry](https://ethereum-magicians.org/t/post-quantum-account-recovery-registry/22256) (2024).
* The earlier 8425 drafts and their thread.
* 10102's [append-only registry](https://github.com/10102-io/computing-sc/blob/main/contracts/common/QuantumRecoveryRegistry.sol). Ours swaps append-only for "earliest wins, rotate by secret".
* [ACE-GF](https://ethresear.ch/t/separating-identity-from-algorithm-ace-gf-and-cryptographic-agility-for-the-post-quantum-era/26330), which asks whether these commitments should be standardized.

PR: https://github.com/ethereum/ERCs/pull/2313

Feedback wanted from fork designers on the policy options, from wallet teams on registering users' future PQ keys, and on precedence between seed proofs and entries.

-------------------------

z0r0z | 2026-12-05 12:19:56 UTC | #2

A reference page for registering a backup is now live: https://tacit.finance/pq/

It follows the recipe in the ERC exactly:

* 32 random bytes, shown as 24 BIP-39 words
* an ML-DSA-44 key (FIPS 204) derived from those bytes and the account
* commitment = keccak(0xD1 ‖ pk)
* a secret derived the same way, which gives the rotation hash

Everything is computed in the browser. The phrase, the private key and the full public key never leave it. Only the commitment and the rotation hash go on chain.

A plain EOA calls `register`. An EIP-7702 account signs the EIP-712 message and calls `registerFor`, so it still gets `keyAuthorized`.

The page can also look up any account's entry and check a phrase against it without sending anything. Its tests use the seed vector in the ERC, so other wallets can check they derive the same key from the same words.

Registry (mainnet, verified on Etherscan and Sourcify): `0x0000000000002128fD14004c9f5EA831e93f2022`

-------------------------

Philogy | 2026-12-05 12:55:21 UTC | #3

IMO this should be a much simpler contract, seems unnecessarily complicated in its current form. Something akin to (maybe you wanted to add just the one function)

```
push0
calldataload
caller
sstore
```

You just wanted people to record a public key and then ignore registrations after a cut off

-------------------------

z0r0z | 2026-12-05 13:55:54 UTC | #4

@Philogy Appreciate the push. The core is tiny, but it has to keep the first write, not the latest: with `sstore(caller, …)`, whoever breaks a key can replace that account's backup before anyone sets a cutoff. First-write costs one `SLOAD`, and a backup made before a break stays in place however late the break is found. Key changes use a hash secret, never ECDSA, and are opt-out (`rotationHash = 0` is plain write-once).

It records hashes and holds no funds, so I'd rather ship a Schelling point now than a perfect contract after the break. It's live at one address on mainnet, Base, Arbitrum and OP. Let's go.

-------------------------

Zealynx | 2026-12-05 21:40:04 UTC | #5

@z0r0z one ordering case for 7702 accounts. `register` from a delegated EOA records keyAuthorized false, which is right, but it still takes the slot. If the delegate writes first (a module, a session key allowed general calls, or a wallet that registers a key it manages for the user), the owner's later `registerFor` signed with its own key lands in the `registeredAt != 0` branch of `_register` and only sets `contestedAt`. Its commitment and its keyAuthorized true stay in the `Contested` event and never reach storage. A fork that requires keyAuthorized, or excludes contested entries, then has nothing usable for that account, and a fork using first wins follows the delegate's key.

The mainnet registry can't change, so the cheap fix is in the ERC and the wallets: a 7702 delegate MUST NOT call `register` for its EOA, and a wallet that finds a keyAuthorized false entry on an EOA should tell the user, since their own key can no longer write one. For a later version, storing a key signed commitment next to a non key entry, with its own timestamp for the cutoff, would let the owner's key fill that gap without letting it replace anything the key already wrote.

-------------------------

Philogy | 2026-12-06 01:53:31 UTC | #6

You have to snapshot the state anyhow to prevent fresh registrations from forged keys once ECDSA is broken so I don't really get your "preserve first write" point.

On the rotation, it's cool functionality don't get me wrong but it seems to essentially be solving the problem of post quantum authentication/signing which I feel is unnecessary. Such a contract should focus on registration.

-------------------------

johba | 2026-12-06 09:48:48 UTC | #7

A point from the wallet side, on where the seed E comes from.

The Rationale says a wallet can derive the secret from its seed, "so there is no extra backup". But the Values section leaves the source of E open, and the reference page creates 24 new words, which is a second backup next to the phrase the user already has.

ERC-8499 ( https://eips.ethereum.org/EIPS/eip-8499 , I am its author) defines a hash-only derivation from an existing BIP-39 phrase, apart from the BIP-32 tree: seeds for stateless keys under a named key type, and application secrets under a label. ML-DSA-44 could be a key type that this ERC names, for example erc-8810/ml-dsa-44, and the rotation secrets could come from an application secret. The same words would then restore the account, its committed key and its rotation secrets in any wallet.

Would you take that as the recommended source for a wallet that already has a phrase?

-------------------------

siriusthemaster | 2026-12-06 10:10:32 UTC | #8

question on stealth outputs

erc-5564 and erc-8441 payments land on one-time eoas that did not exist when the recipient could have registered, so they can't hold an entry here before an emergency. with erc-8441 scheme 3 the stealth pubkey is also not derivable from public data, since the shared secret sits behind ml-kem-768, so an unspent output has never exposed a key.

if a fork ever freezes ecdsa and honors this registry, is there room for a rule where the entry belongs to the recipient account (the one that registered the meta-address in erc-6538) and a stealth eoa is claimed with a proof that links it to that recipient? i sketched one version of a recovery statement for erc-8441 outputs here: https://ethresear.ch/t/stealth-addresses-after-secp256k1-falls-payer-clawback-signature-derived-keys-and-a-recovery-statement-for-erc-8441-outputs/26305

happy to write test vectors for that case if it's in scope. 

disclosure: i maintain an independent erc-8441 implementation.

-------------------------

siriusthemaster | 2026-12-07 14:13:09 UTC | #9

\*update: 

just shipped an ERC-8810 backup module in erc8441-ts 0.2.0, and I wanted to report how it lines up with the draft and ask two things.

The module takes one 24-word backup seed and derives two things from it: the ERC-8810 recovery entry (ML-DSA-44, commitment, rotation and seal) and the ERC-8441 scheme 3 keys (hybrid ML-KEM-768 plus secp256k1). Recipients can then keep one backup for both the recovery path and the stealth receive path. The package builds the register calldata only; it does not send a transaction.

What I checked:

* Every ERC-8810 test case vendored from ethereum/ERCs PR 2313 (tags, commitment, rotation hash, seal, EIP-712 digest and signature, and the 24-word seed vector with its ML-DSA-44 key) matches in the TypeScript tests.
* The scheme 3 keys pinned from the same seed also match.
* A read-only mainnet check of the ERC-8810 addresses used in the draft was run on 6 December 2026 and returned 6/6 ok.

Two questions for the authors:

1. Is the "one seed for recovery and scheme 3 keys" split the intended backup story, or should the recovery seed stay independent of the stealth keygen seed so a leaked backup cannot also reconstruct the viewing and spending keys?
2. For rotation: wallets that cache a scheme 3 meta-address need a way to notice that the ERC-6538 entry moved. I added a sender-side stale-cache check against a fresh registry read, and a recipient-side key history scan so a payment to an old meta-address is still found and flagged. Does that match what you want wallets to do after a rotation, or should late payments to a rotated-away address be treated as unrecoverable instead?

Links, for anyone implementing:

* Library and tests: https://github.com/siriusthemaster/erc8441-ts/releases/tag/v0.2.0
* Vectors: tests/vectors/erc8810-backup.json in that repository

I am happy to adjust the module if the draft answers those two points differently.

-------------------------

