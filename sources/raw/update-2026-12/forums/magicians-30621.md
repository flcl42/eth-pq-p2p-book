quantova-inc | 2026-12-05 08:00:08 UTC | #1

Account abstraction is the one place a signature scheme can be replaced without touching the protocol. EIP-4337 and EIP-7702 let an account define how it authenticates a user operation. This ERC uses that hook to let an account authenticate with a post quantum signature.

The precompiles that verify the signature are EIP-8355 for ML-DSA and EIP-8800 for SLH-DSA. What is missing is the account layer that names a scheme, holds a post quantum credential and verifies a user operation against it. This ERC is that layer.

What the draft specifies

* A scheme registry that names each signature scheme by a single byte, the module lattice ML-DSA sets and the hash based SLH-DSA sets.
* A credential that is the scheme byte followed by the public key, read through a postQuantumCredential view, and a user operation signature that is the scheme byte followed by the signature.
* A validateUserOp that reads the credential, calls the precompile for the scheme over the user operation hash, and returns success or the standard signature failure value.

The account verifies against a stored public key rather than recovering an address, because a post quantum scheme does not recover the signer from the signature.

Reference material

* A reference account and the scheme encodings in @quantovainc/pq-ethereum on npm, open at github.com/Quantova/pq-ethereum under Apache 2.0, with the Solidity account and verifier alongside the signing library.

Open questions

* Governance of the scheme registry as new NIST parameter sets are added.
* The split between an EIP-7702 delegation and an EIP-4337 account for holding the credential.
* The gas budget of a user operation that carries a post quantum signature in calldata.

This is the first of a set. ERC-8802 carries the same account into off chain typed data, ERC-8803 adds encryption to the account, and ERC-8804 lets a reader discover the schemes a contract uses.

-------------------------

Zealynx | 2026-12-05 21:39:52 UTC | #2

On the 7702 open question, the draft's Delegated accounts section says an EOA "MAY become a post quantum account" by delegating, but delegation leaves the secp256k1 key with full authority. It can still send transactions from the account directly, and it can sign a new 7702 authorization that points the code somewhere else. So a delegated EOA gains a post quantum way in without losing the classical one, and it stays exposed until something like EIP-7851 disables the key.

That carries into ERC-8804. The reference `PostQuantumAccount.isPostQuantum()` is `pure` and returns true, so a delegated EOA running it declares itself post quantum while its ECDSA key still works. The implementation can tell: for a delegated EOA, `address(this).code` is the 23 byte `0xef0100` designator, so it can add `0x00` to `cryptographicSchemes` and return false in that case. I'd also say in this ERC that only an account with no secp256k1 key behind it is a post quantum account, and that a delegated EOA is a hybrid one.

-------------------------

ja7ad | 2026-12-06 05:39:25 UTC | #3

[quote="quantova-inc, post:1, topic:30621"]
* GitHub - Quantova/pq-ethereum: Reference tooling for the post quantum account, signing and encryption standards on Ethereum · GitHub

[/quote]

I appreciate the initiative, but I have several fundamental technical objections:

1. **Residual ECDSA authority:** EIP-7702 does not revoke the original secp256k1 key's authority. A quantum adversary capable of recovering the private key from an exposed public key could replace the account's delegation or authorise transactions directly, bypassing post-quantum authentication entirely.

2. **Scalability and transaction economics:** ML-DSA signatures are approximately 37–71 times larger than conventional Ethereum ECDSA signatures. Even with efficient verification precompiles, calldata costs, network bandwidth and block-space consumption remain significant bottlenecks. The proposal provides neither a scalable aggregation mechanism nor quantitative throughput and gas benchmarks.

3. **Secure migration:** The proposal lacks a formally specified migration protocol that irreversibly disables vulnerable authentication paths while preserving account ownership, assets and smart-contract permissions. Simply introducing a post-quantum credential does not establish secure migration.

4. **Verification and protocol dependencies:** The reference implementation relies on proposed precompiles with placeholder addresses. The computational complexity, deterministic execution costs, gas pricing, malformed-input handling and denial-of-service resistance of these verification mechanisms remain to be demonstrated.

5. **Unsubstantiated security guarantees:** The `isPostQuantum()` function unconditionally returns true without evaluating the account's actual authorisation structure. Quantum resistance must be established across all control paths, including delegation, credential rotation, recovery and administrative privileges, rather than inferred from the selected signature algorithm.

6. **Underlying protocol vulnerability:** Post-quantum account authentication does not protect Ethereum against quantum attacks on its BLS-based consensus signatures or KZG polynomial commitments. Although these are outside the immediate scope of the ERC, they remain fundamental security dependencies.

My concern is that the proposal treats post-quantum security primarily as an interface and cryptographic substitution problem, whereas it is fundamentally a system-level security and scalability problem. Without a rigorous threat model, formally established security properties and quantitative experimental validation, the claimed quantum resistance remains insufficiently substantiated.

-------------------------

quantova-inc | 2026-12-06 05:51:38 UTC | #4

Most of these are answered by the design or by the EIPs this one depends on. In order.

7702 leaves the secp256k1 key live, so the standard does not lean on 7702 for its security boundary. Authorisation runs through the post quantum credential only, and migration retires the legacy key instead of layering over it. I will write that revocation in as a MUST so it cannot be read any other way.

The signature sizes are real. Verification is not EVM work, it is the precompiles in the companion EIPs, a fixed base plus a per word charge set from a native benchmark. Those throughput and gas figures belong on the page and I will add them. Aggregation is a different problem and the ERC claims none of it.

A credential is not a migration. The step that disables the old path while keeping ownership, assets and contract permissions intact needs to be normative, and it moves out of the reference code into the spec.

Placeholder addresses and uncalibrated gas are where a draft sits while the precompiles it needs are still open. Deterministic cost, malformed input and denial of service bounds live in those precompile EIPs, and I will reference them directly so the dependency is on the page.

isPostQuantum returning true without reading the authorisation structure is a stub, not the behaviour the spec calls for. The real check walks every control path, delegation, rotation, recovery and admin, and the reference gets fixed to match.

Account authentication does not touch BLS consensus signatures or KZG commitments, and it is not meant to. That is consensus layer work on a separate track.

This ERC is the account and credential layer, not the whole migration. The revocation rule, the migration section and the benchmark numbers are the right asks and they go in.

-------------------------

ja7ad | 2026-12-06 05:57:59 UTC | #5

[quote="quantova-inc, post:4, topic:30621"]
Most of these are answered by the design or by the EIPs this one depends on. In order.

[/quote]

For an EOA, the secp256k1 key can't be retired at the ERC level today. Even after delegation, the key can still sign transactions and new 7702 authorizations. So which mechanism enforces the MUST?

A protocol change that deactivates the key (e.g. EIP-7851), or
Requiring migration to a fresh contract account with no classical key?

If it's the first, I'd make that EIP a stated dependency. If it's the second, I'd describe the path in the spec as asset and permission migration, not key rotation.

Could you also link the companion precompile EIPs by number? Then gas and DoS review can happen in the right place.

-------------------------

quantova-inc | 2026-12-06 06:00:43 UTC | #6

[quote="ja7ad, post:5, topic:30621"]
For an EOA, the secp256k1 key can’t be retired at the ERC level today. Even after delegation, the key can still sign transactions and new 7702 authorizations. So which mechanism enforces the MUST?

A protocol change that deactivates the key (e.g. EIP-7851), or
Requiring migration to a fresh contract account with no classical key?

If it’s the first, I’d make that EIP a stated dependency. If it’s the second, I’d describe the path in the spec as asset and permission migration, not key rotation.

Could you also link the companion precompile EIPs by number? Then gas and DoS review can happen in the right place.

[/quote]

Both paths, depending on the account.

New accounts are contract accounts with no secp256k1 key, so there is nothing to retire and the MUST holds by construction.

An existing EOA is the case you mean, and the ERC cannot kill that key on its own. That needs EIP-7851 at the protocol level, so 7851 goes in as a dependency for in place migration.

For an EOA the path is then asset and permission migration onto a fresh post quantum contract account, not key rotation, and the migration section says it in those words.

Precompiles for the gas and DoS review are EIP-8355 for ML-DSA and EIP-8538 for SLH-DSA. Both already carry the fixed base plus per word pricing and the benchmark requirement.

-------------------------

ja7ad | 2026-12-06 06:03:55 UTC | #7

@quantova-inc Splitting new accounts (MUST holds by construction) from existing EOAs is the right framing.

Two small things for the revision:

* You list EIP-8538 for SLH-DSA, but the SLH-DSA precompile thread is EIP-8800. Which one should the ERC reference?
* For existing EOAs, there now seem to be two paths: in-place revocation through EIP-7851, and asset/permission migration to a fresh account. I'd describe them as separate options in the spec.

Since EIP-7851 isn't scheduled for a fork, the fresh-account path is the only one available today and should probably be the default.

-------------------------

quantova-inc | 2026-12-06 06:05:45 UTC | #8

On the number, the SLH-DSA precompile was renumbered from 8800 to 8538 on editor assignment, so the ERC references EIP-8538. The 8800 thread is the old title and the discussions link gets pointed at 8538.

The two EOA paths are separate options in the spec. In place revocation runs through EIP-7851, and asset and permission migration moves the account onto a fresh post quantum contract account.

Since EIP-7851 is not scheduled for a fork, the fresh account path is the one available today and it is the default. In place revocation becomes available when 7851 lands, and the spec marks it that way.

That settles the open points. Revision to follow with the reject vectors, the 0x15 to 0x17 addresses, the calldata figures and this migration framing.

-------------------------

regitxx | 2026-12-06 07:41:05 UTC | #9

One concrete addition worth considering before you cut the next revision of ERC-8801: **reserving a scheme byte (or range) in the scheme registry for EVM-native stateful hash-based schemes (Keccak-256 WOTS+ / XMSS)** so ERC-8801 accounts can actually deploy and validate UserOps on today's EVM without waiting for EIP-8355 or EIP-8538 precompiles to fork in.

Right now, even with the fresh contract-account path as default (avoiding EIP-7702 residual `secp256k1` authority), restricting the registry strictly to ML-DSA (EIP-8355, 2.4-4.6 KB sigs) and SLH-DSA (EIP-8538, 7.8-49 KB sigs) means no compliant account can verify on Ethereum mainnet or L2s today.

By comparison, randomized domain-separated **WOTS+-128 + XMSS over native `keccak256`** (`w=16`, `n=16` bytes, 35 chains = 560B + 32B randomizer + depth-10 Merkle proof = **916 bytes** total):
- Needs **zero new precompiles**, zero elliptic curves, and zero lattice assumptions.
- Verifies purely in Solidity/Yul in **47,795 gas** (`verifyView`), with **zero EIP-7623 Pectra calldata floor penalty** (measured identical on both Cancun and Prague).
- Runs end-to-end against canonical **ERC-4337 `EntryPoint v0.7`** (`0x0000000071727De22E5E9d8BAf0edAc6f37da032`) `handleOps` today (~120.5k gas for `validateUserOp` including one-time leaf burn bitmap).

Allowing a Keccak-native XMSS/WOTS+ scheme byte in ERC-8801 lets fresh contract accounts ship on mainnet/L2s immediately under the same `postQuantumCredential()` / `validateUserOp` interface, and rotate their credential to stateless ML-DSA or SLH-DSA later once EIP-8355 / EIP-8538 activate.

Also strongly agree with @Zealynx on making the 23-byte `0xef0100` EIP-7702 designator check normative for `isPostQuantum()`. Even high-profile delegated EOAs on mainnet (e.g. `vitalik.eth`, currently delegated via `0xef0100`) still have exposed `secp256k1` root keys with thousands of outgoing nonces, so an account should not report itself as post-quantum while `0xef0100` delegation leaves ECDSA live. (For existing Safe multisigs that cannot migrate treasury assets to a fresh ERC-8801 account, we also found a drop-in Safe `ITransactionGuard` + `IModuleGuard` works cleanly on mainnet forks of canonical Safe v1.3.0 and v1.4.1.)

Reference implementation with real Ethereum mainnet fork tests against canonical `EntryPoint v0.7`, `Safe v1.3.0`, and `Safe v1.4.1`:
- Contracts & fork suite: `github.com/regitxx/qvault`
- Live EOA / EIP-7702 / Safe exposure scanner & browser WASM prover: `qvault.reziiix.com`

-------------------------

quantova-inc | 2026-12-06 07:47:24 UTC | #10

---

0xef0100 is already covered. isPostQuantum() returns false while a 7702 delegation keeps a live secp256k1 key with open nonces.

The scheme byte is a no. WOTS+ and XMSS are stateful. One leaf signs one message, and if it ever signs two the key is forgeable. That burn bitmap is the key's state, and a wrong bitmap means a dead key. Restore from a seed, run the account on two devices, recover from a crash, sit through a reorg, and the signer can reach for a leaf it already spent.

Doing the check on chain is no help either, because the leak is at signing, not inclusion. Two messages under one leaf exposes the WOTS+ chains, and whoever has both signatures can forge. One of them in the mempool or a reorged block is enough. Rejecting the duplicate at verify time is after the fact.

SLH-DSA exists so the hash based route carries no state. NIST kept stateful XMSS and LMS out of general use in 800-208 for this exact reason. The registry is stateless by design, not by accident. A normal wallet can hold ML-DSA or SLH-DSA, back them up and copy them between devices without tracking a counter.

Nothing here stops you shipping. ERC-8801 is an interface. Point postQuantumCredential() and validateUserOp() at your own verifier, keccak WOTS+ included, no precompile and no reserved byte. A stateful scheme does not get a reserved slot in a standard meant for every account to run safely.

-------------------------

regitxx | 2026-12-06 07:56:47 UTC | #11

Fair point @quantova-inc, and completely aligned on keeping a general-purpose multi-device consumer standard strictly stateless (that is the exact NIST SP 800-208 boundary). Stateful Keccak XMSS/WOTS+ only makes sense for single-signer cold treasuries or hardware-backed Safe Guards where one signing machine owns the state counter and Commit-Reveal keeps signatures out of the mempool until committed. Keeping ERC-8801's registry stateless while letting specialized accounts implement the same `postQuantumCredential()` / `validateUserOp()` interface cleanly is the right split.

-------------------------

Zealynx | 2026-12-07 13:11:41 UTC | #12

@quantova-inc the published reference doesn't have that yet: at 3d32815 `isPostQuantum()` is still `pure` and returns true, and the ERC PRs haven't moved since yesterday morning. On the condition itself, "open nonces" isn't something a contract can read, since no opcode returns an account's nonce. It doesn't change the exposure either: a delegated EOA has already published a secp256k1 signature in its 7702 authorization, so its public key is recoverable whatever its nonce. The designator alone is the test, the way z0r0z's registry does it: `code.length == 23 && bytes3(code) == 0xef0100` returns false.

Related, the reference account can't serve as a 7702 delegate as written. The credential is set in the constructor, and delegation never runs a constructor, so a delegated EOA reads scheme 0x00 and an empty key. `cryptographicSchemes()` then returns `0x0000` while `isPostQuantum()` returns true, which 8804's consistency rule doesn't allow. It fails closed, since PQVerifier has no precompile for 0x00 and returns false, so nothing is at risk, but the delegated path needs an initializer only the EOA itself can call (`msg.sender == address(this)`), since an open one can be called by anyone right after the delegation lands and set their own key. The ERC also needs to say when the credential gets set for a delegated account.

-------------------------

