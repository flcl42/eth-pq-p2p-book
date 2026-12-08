ManuNLP | 2026-11-25 11:21:22 UTC | #1

This ERC defines how an Ethereum validator or builder derives its post-quantum seeds from a BIP-39 mnemonic.

-------------------------

Zealynx | 2026-11-25 19:42:46 UTC | #2

Two of the rules in Security Considerations depend on every tool picking the right account. A leanXMSS key shared by a validator and a builder, or by the same validator on mainnet and on a testnet, signs different messages at the same leaves, and today the keys differ only when each tool is given a different account. Two tools fed the same mnemonic both start at account 0 unless told otherwise. With BLS that habit was harmless across chains because the signing domain separates them, and with leanXMSS it becomes a forgery.

Putting the role and the chain into the derivation would make both hold by construction, for example a role level where ERC-2334 had use, and the chain in the HKDF info: xmss_seed = HKDF-Expand(validator_seed, XMSS_SEED_INFO || role || genesis_validators_root, 32), and the same for the VRF seed. Then the same mnemonic and account in two roles or on two chains give unrelated keys, and the account rule only has to prevent reuse inside one role on one chain.

-------------------------

ManuNLP | 2026-11-26 16:43:04 UTC | #3

Thanks, both are now in the derivation. Validators and builders get separate subtrees through a `role` level, and networks through a `chain_id` level: `m/5326/3600/<chain_id>/<role>/<account>`.

The same mnemonic and account therefore give unrelated keys in two roles or on two networks.

For more information:

* https://github.com/ethereum/ERCs/pull/2214#discussion_r4701117279
* https://github.com/ethereum/ERCs/pull/2214#discussion_r4701141499

-------------------------

MconnectDAO | 2026-11-26 16:58:31 UTC | #4

nice to security improvement. Adding role and chain ID to seed derivation should help prevent key reuse across validators, builders, and networks. Clear and useful for post quantum readiness.

-------------------------

Zealynx | 2026-11-26 22:47:37 UTC | #5

@ManuNLP I ran test cases 0 to 4 through my own implementation of the spec, written from the text and not from the reference code, and they all match, the 2^31 - 1 chain and account in case 4 included.

The keystore draft in #2215 is still on the old tree. Its path example is m/5326/3600/0, it calls the secret the validator seed, and both test keystores encrypt 657768d4..., which is m/5326/3600/0 of the TREZOR mnemonic, a path 8517 no longer defines. Test case 0 is now 78897286... at m/5326/3600/1/0/0.

The rationale here says a keystore holds the secret of one network and loading it on another can't reuse its keys. Once the seed is in a keystore, though, the path is the only record of its network and role, and 8519's Loading section only checks pubkey, with path allowed to be "". So today that rests on the key not being registered on the other network. A rule in 8519 that a signer refuses a keystore whose path names another chain_id or role would make the keystore enforce it.

chain_id leaves shadow forks open, since they keep their parent's ID. ethereum-genesis-generator treats a CHAIN_ID of 1, 11155111, 17000 or 560048 as a shadow fork of that network and writes it as DEPOSIT_CHAIN_ID, so a mainnet seed run on a mainnet shadow fork derives the mainnet keys. The keys differ per chain ID rather than per network, and a line on shadow forks in Security Considerations would cover that.

-------------------------

johba | 2026-11-27 20:04:32 UTC | #6

Hi Manu, 

I'm adding a [short paragraph on this to ERC-8499,](https://github.com/ethereum/ERCs/pull/2231) with a link to 8517. just explaining that one mnemonics works for both.

-------------------------

