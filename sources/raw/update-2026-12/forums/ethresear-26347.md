bernalli | 2026-12-05 22:08:19 UTC | #1

`GlauxSlhVerifier` has a **[2,058-byte runtime](https://github.com/bernalli/glaux/blob/be3e928928a849cc0bb67c262fbd21151a486602/codehash.lock#L61-L66)** and verifies Pure `SLH-DSA-SHA2-128s` signatures under FIPS 205. A public key is 32 bytes and a signature is 7,856 bytes. The verifier is stateless, uses the EVM SHA-256 precompile for hashing, and is compiled without `viaIR`. The release test suite checks it against vectors from NIST’s Automated Cryptographic Validation Protocol (ACVP) ([`SlhAcvp.t.sol`](https://github.com/bernalli/glaux/blob/be3e928928a849cc0bb67c262fbd21151a486602/test/slh/SlhAcvp.t.sol)).

The verifier is part of [glaux v0.1.1](https://github.com/bernalli/glaux/releases/tag/v0.1.1) (identical `src/` contract tree to `v0.1.0`), an MIT-licensed, unaudited reference implementation that runs in the **local test bench only** (`COLD_HASH` and `CHECKS_HASH` constructor literals bind local test-world addresses, so no canonical deployment, published salts, or qualified network exist yet). Do not use it to hold real funds. There is no bug bounty. Independent-client fixtures and integrated checks are part of this release. A multi-testnet demonstration and external audit are planned, subject to funding.

The account design uses the verifier for a dormant post-quantum reserve committed to the account’s CREATE2 address at creation. Two reserve keys can later authorize a chain-agnostic operation called `MIGRA`, permanently switching an account copy to post-quantum authorization without changing its address. Until that operation lands on a network, the account remains exposed to a break of its classical signing scheme.

## The verifier

SLH-DSA is a stateless, hash-based signature scheme. Its security assumptions do not depend on elliptic curves such as secp256k1 or P-256, or on the structured lattices used by ML-DSA. That makes it useful as a distinct cryptographic basis for an escape path, although the implementation and its surrounding protocol still require their own security analysis.

`GlauxSlhVerifier` has no storage, administrator, or mutable configuration. Its public `verifyPure` interface accepts a 32-byte public key, a context of up to 255 bytes, a message of arbitrary length, and a 7,856-byte signature. It constructs the Pure SLH-DSA domain encoding without an external prehash. glaux passes an **empty context** and an exact 32-byte digest as the message.

Other contracts and accounts can call the verifier independently of the glaux account. Callers must treat a revert or failed verification call as failure, not as a valid signature. The locked build uses Solidity 0.8.28 and the legacy compiler pipeline.

The small runtime does not make verification or calldata cheap. SLH-DSA signatures are large, and verification requires substantial SHA-256 work. The design therefore keeps this cost out of ordinary classical spending.

## Reserve at birth and migration

At creation, a glaux account commits **zero to four distinct SLH-DSA public-key fingerprints** into the configuration that determines its CREATE2 address. Each fingerprint is the `keccak256` hash of a public key. Creation verifies a possession proof for every installed fingerprint.

The account stores the full 256-bit post-quantum root separately from its classical commitment. With at least two fingerprints installed, changing the reserve requires signatures from two distinct current reserve keys; classical keys alone cannot replace or remove them.

Before `MIGRA`, an ordinary classical spend verifies two classical votes without reading the post-quantum reserve root or verifying a post-quantum signature. The Ethereum Foundation’s [Kohaku `pq-account`](https://github.com/ethereum/kohaku/tree/master/packages/pq-account) checks both a classical and a post-quantum signature on each ERC-4337 user operation. Freedom Factory’s [PQ1 wallet contract](https://github.com/EthereumPhone/PQ1/blob/f2a6081414377f8056480b7e6f0abb0edee62504/contracts/smart-wallet/src/PQSmartWallet.sol) uses SPHINCS+C10 as its sole signing scheme.

`MIGRA` requires two distinct reserve keys to sign the account address, the reserve root, and the optional initial module’s address and code hash. If the submission includes up to four leading signed reserve updates, the signers and root are those in effect after the last update. Standalone `pqCert` accepts one to four certificates before or after migration; a later reserve-root change supersedes an earlier migration authorization on an updated copy. The authorization has no `chainId` or expiry. Anyone holding it can submit it on an eligible network. Verification uses neither `ecrecover` nor the P-256 precompile at `0x100`.

On success, `MIGRA` sets the irreversible `MODE_PQ` state for that network copy. All classical signature paths (ordinary spends, configuration changes, ERC-4337, and ERC-1271) are disabled there, while the account address remains unchanged. A signed migration must still be delivered on each network, and each copy must have the required reserve state. A classical key rotation does not by itself invalidate `MIGRA`, because migration checks the post-quantum root rather than opening the classical commitment.

After migration, a built-in spending path (`pqSpend`, binding `pqRoot`, `chainId`, nonce, expiry, and calls hash) requires two current SLH-DSA reserve signatures. An optional module slot allows another post-quantum spending scheme. The account checks code presence and the expected `EXTCODEHASH` before forwarding unknown zero-value calls to the module (`v0.1.1` performs no on-chain `0xef0100` prefix check for EIP-7702 designators, so clients must reject designators when authorizing modules). A future module could use ML-DSA if network support makes verification practical; no such everyday module is qualified or shipped, and the separate §8 code-update channel is future design not implemented in `v0.1.1`.

A module executes with `DELEGATECALL` and has full access to account storage. Code-hash checking identifies the code being called; it does not make that code safe. A faulty or malicious module can corrupt the reserve root and disable the built-in fallback, so module qualification is a substantive security requirement.

## Boundaries and open work

The reserve is an escape mechanism, not protection for classical spending before migration. An attacker who breaks the classical keys before `MIGRA` lands on a network can spend there. There is no automatic quantum canary: migration is a user decision and a separate delivery race on each network.

A reserve with zero or one fingerprint cannot authorize `MIGRA`. While the count is below two, two classical signers can add fingerprints in empty positions by providing proof of possession for each new key. Compromising both signers therefore lets an attacker add keys they control. With exactly two reserve keys, losing either prevents the holder from signing a new migration or reserve update. Three keys tolerate one loss, and four tolerate two. Hardware-wallet compatibility for holding and signing with SLH-DSA keys remains unverified; until consumer hardware widely holds FIPS 205 keys, software or paper reserve storage reintroduces software/paper secret custody and requires isolated or offline storage.

ERC-4337 transport is another constraint. Each compact entry contains a one-byte index, a 32-byte public key, and a 7,856-byte signature. Two entries occupy **15,778 bytes**, already above the **8,192-byte** limit for an entire packed and ABI-encoded user operation. In the historical reference corpus, a single `verifyPure` call consumed at least 812,127 gas, above the 500,000 verification-gas limit even for one fingerprint. In `v0.1.1`, creation with any reserve fingerprints uses the native `GlauxEntry` path. See [ERC-7562](https://eips.ethereum.org/EIPS/eip-7562#limitations).

ACVP vectors test implementation correctness, while [required CI](https://github.com/bernalli/glaux/blob/be3e928928a849cc0bb67c262fbd21151a486602/.github/workflows/ci.yml#L128-L152) currently excludes `543` Solidity test methods on Prague and `618` on Osaka (including [`132` `PqbProps` negative mutation tests / `3,262` cases](https://github.com/bernalli/glaux/blob/be3e928928a849cc0bb67c262fbd21151a486602/test/pq/README.md#L72-L85) blocked by a local fixture-address collision, `13` `-vvv` trace tests, and the parity writer). Open research questions include analysis in the quantum random oracle model, security bounds for the lifetime signing workload, and whether the signed messages for adding and replacing reserve keys are adequately separated. For classical keys, possession proofs alone cannot establish that correlated or third-party-supplied keys have independent signers. Canonical deployment tooling fixes, unblocked mutation campaigns, network qualification, real testnet inclusion measurements, extended recovery testing, and independent audit are still needed. Release fee measurements against an ordinary single-key account baseline (with a multisig control) are pending publication.

## Questions for researchers and wallet teams

1. Would the standalone `verifyPure` interface be useful to other contracts as it stands? What interface, failure handling, or test evidence would make reuse easier to assess?
2. Should a future release adopt a non-empty FIPS 205 context (`ctx`), domain-tagged `keyId` hashing, and stricter client/contract separation for `P256_RAW` vs `P256_WEBAUTHN` reuse?
3. How should wallets present the trade-off between a dormant reserve and hybrid verification on every operation, especially the per-network race before `MIGRA`?
4. What hardware signing interfaces and recovery flows could support two independent SLH-DSA keys, signing-budget accounting, and safe reserve replacement?
5. What ERC-4337 or alternative transport designs could accommodate large post-quantum proofs while preserving useful validation and mempool constraints?

[Implementation](https://github.com/bernalli/glaux/tree/v0.1.1) · [Evidence & benchmarks](https://github.com/bernalli/glaux/blob/843ddd89d8bbfa2952d85cf7250e06f923b99632/docs/evidence.md) · [Issue tracker](https://github.com/bernalli/glaux/issues)

-------------------------

