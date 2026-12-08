ilitteri | 2026-11-25 17:59:00 UTC | #1

This thread is for discussing a new draft EIP:

https://github.com/ethereum/EIPs/pull/12672

## Summary

The EIP gives [EIP-8141](https://eips.ethereum.org/EIPS/eip-8141) frame transactions native leanSPHINCS signatures through a proof frame, the interface [EIP-8288](https://eips.ethereum.org/EIPS/eip-8288) aggregates.

* A transaction declares the signatures it depends on in a proof frame. The frame executes no code. Its data is a list of `(scheme, data_hash, verification_key_hash)` triples, and leanSPHINCS is the only scheme.
* The signature is not part of the transaction. It travels beside it in the mempool and in the block, and every node verifies it natively, outside the EVM.
* Accounts read their dependencies with `FRAMEPARAM` and `FRAMEDATACOPY` and base their approval on them.

## Why

A leanSPHINCS signature is 7,740 bytes. The lasting answer to that size is aggregation: one proof per block in place of each signature. Proving is not ready for every block yet, but post-quantum accounts need the interface aggregation will keep from the start, because an account's validation code fixes where it looks for a signature.

This EIP fixes that interface. A later upgrade replaces the block's signatures with one aggregate proof, as EIP-8288 does, and adds other dependency kinds, such as proofs, without changing transactions or accounts. The frame is the only declaration of a signature, so nothing is stated twice.

## Status

The proposal has been assigned EIP-8504. The draft now specifies the whole proposal:

* The proof frame's encoding, validity constraints, execution behavior, and receipt.
* How transaction and block dependencies are derived, including the zero `data_hash` convention, ordering, and deduplication.
* How accounts inspect dependency declarations through the existing frame introspection instructions.
* The leanSPHINCS verification interface, with references to the current EthLib specification and a matching Rust implementation.
* How signatures travel in the mempool: the wrapper, the submission form, propagation by announcement and request, and admission to the public mempool.
* How a block carries them: the list of dependency witnesses in the block body, the header commitment to it, block validity, and the Engine API and consensus-layer fields.
* Gas accounting for witness verification and witness size.
* The Rationale, Backwards Compatibility, and Security Considerations sections.

Two things remain open:

* The `eth` protocol messages that carry wrappers between peers. They are not specified yet, although an implementation exists in the `pq-el-devnet-0` branch of
  ethrex.
* The provisional values: the leanSPHINCS parameter set, the signature size, the gas costs, the limits on dependencies per frame and per transaction, and the
  consensus-layer limits. They will be finalized before the EIP is schede.

The scope remains direct leanSPHINCS verification without aggregationency interface for a later upgrade toward EIP-8288.

## Implementations

* ethrex, execution client: [`pq-el-devnet-0`](https://github.com/laml-devnet-0).
* ethlambda, consensus client: [`pq-el-devnet-0`](https://github.com/lambdaclass/ethlambda/tree/pq-el-devnet-0).
* Execution specs (EELS) with a first set of tests: \[\`eips/bogota/eipm/lambdaclass/execution-specs/tree/eips/bogota/eip-8504).

-------------------------

AnkushinDaniil | 2026-11-20 14:10:21 UTC | #2

@ilitteri thanks for writing this up. Two things for when the Specification lands:

1. Will the dependency verification frame reuse EIP-8288's `DEP_VERIFY_FRAME_MODE` and its `(scheme, data_hash, verification_key_hash)` layout, and take the same leanSPHINCS scheme id as the EIP-8141 `signatures` entry (https://github.com/ethereum/EIPs/pull/12616 / https://github.com/ethereum/EIPs/pull/12657)? The "keys created under this EIP stay usable once signatures are aggregated" line depends on that.
2. Could `scheme` stay a field the frame carries, rather than leanSPHINCS being the only scheme? A new native scheme still needs a fork either way, but then it is one new scheme id, with no change to the frame or tx format, and accounts keep EVM verification in VERIFY as the no-fork path. That keeps frames scheme-agnostic, as raised on ACDE.

-------------------------

ilitteri | 2026-11-20 15:17:28 UTC | #3

Thanks, both are how the draft is being written.

1. Yes. The frame uses EIP-8288's `DEP_VERIFY_FRAME_MODE` value, its 96-byte `(scheme, data_hash, verification_key_hash)` layout, the zero `data_hash` convention and the same static rules. The goal is that a frame valid under this EIP is byte-identical under 8288. On the scheme id: this draft adds no `signatures` entry, since the signature travels beside the transaction, so the triple's scheme byte is the only id it carries. It mirrors 8288's `LEANSPHINCS_SCHEME` and will follow it if it changes, including the value in https://github.com/ethereum/EIPs/pull/12657 if that lands. The "keys stay usable" line also depends on the key layout (`PK.seed || PK.root`, as in 8288), and on pinning the same leanSPHINCS definition, the aggregator verifies. The Specification will state both.

2. It does stay a field. Every triple carries its scheme, and "the only scheme" means this EIP makes one value valid. A transaction with any other value is invalid, so a later scheme is one new id enabled by a fork, with no change to the frame or the transaction format. Accounts keep EVM verification in `VERIFY` as the no-fork path; this EIP does not touch it. I'll reword the abstract so it does not read as if the frame were leanSPHINCS-only.

-------------------------

ilitteri | 2026-11-25 21:11:17 UTC | #4

Specification has landed by the way :slight_smile:

-------------------------

