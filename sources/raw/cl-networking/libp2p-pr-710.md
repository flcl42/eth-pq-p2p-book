# PR #710: RFC-0004: ML-DSA Key Support for libp2p Peer Identities

- URL: https://github.com/libp2p/specs/pull/710
- Author: dozyio
- State: OPEN
- Created: 2026-04-11T21:27:04Z
- Merged: -
- Closed: -
- Updated: 2026-04-15T19:33:37Z
- Files: RFC/0004-mldsa-peer-ids.md, peer-ids/peer-ids.md

## Body

RFC to kick of some discussion around a post quantum strategy for libp2p

## Comments

### paschal533 (2026-04-12T10:18:07Z)

Hi @dozyio , great to see this as a formal RFC. I have been working on the handshake side of the PQC picture (XXhfs + X-Wing KEM,  https://github.com/ChainSafe/js-libp2p-noise/pull/665)
From my implementation and benchmarks, the combined overhead when XXhfs + ML-DSA-65 identity are both enabled on both sides is roughly:
 | Scenario                           | Approx. wire size |
 |------------------------------------|-------------------|
 | Classical XX + Ed25519             | ~500 B            |
 | XXhfs + Ed25519 (KEM upgrade only) | ~2,852 B          |
 | XXhfs + ML-DSA-65 both sides       | ~9,400 B          |
 
 The ML-DSA-65 identity cost (~6,600 B across both sides: 1,952 B public key + 3,309 B signature + overhead, per side) is 2.7x larger than the KEM overhead (~2,352 B). Worth factoring in when discussing whether to require hybrid signatures or allow a phased migration.

One argument for deferring hybrid signatures: the threat timelines are different. For the KEM, XXhfs hybrid makes sense today because of store-now-decrypt-later... someone recording traffic now can decrypt it later. For identity signatures, the threat only materialises once quantum computers actually exist, so a clean migration from Ed25519 to ML-DSA could be reasonable rather than carrying both indefinitely. That said, downgrade resistance is a real concern your security considerations section mentions
I have working test vectors from the JS XXhfs implementation that cover ML-DSA-65 signing and verification. Happy to contribute those if it helps progress

### MarcoPolo (2026-04-13T21:44:54Z)

A different tact would be to add a PKIX key type, and the data is the PKIX key encoding. Then we would get ML-DSA for free with https://www.rfc-editor.org/rfc/rfc9881.html#name-ml-dsa-public-keys-in-pkix

### MarcoPolo (2026-04-13T22:45:11Z)

> A different tact would be to add a PKIX key type, and the data is the PKIX key encoding. Then we would get ML-DSA for free with https://www.rfc-editor.org/rfc/rfc9881.html#name-ml-dsa-public-keys-in-pkix

To be concrete: https://github.com/libp2p/specs/pull/711


## Reviews




---

## Spec text at PR head: spec-710-RFC_0004-mldsa-peer-ids.md

````
- Start Date: 2026-04-11
- Related PRs: [js-libp2p/pull/3432](https://github.com/libp2p/js-libp2p/pull/3432)
- Related Spec: [peer-ids/peer-ids.md](../peer-ids/peer-ids.md)

# RFC 0004: ML-DSA Key Support for libp2p Peer Identities

## Abstract

This RFC proposes adding support for post-quantum ML-DSA identity keys to
libp2p.

It defines a new `KeyType` value for ML-DSA in libp2p key protobufs, a wire
format for serializing ML-DSA public/private keys, and how peer IDs are derived
from ML-DSA public keys.

## Motivation

libp2p peer identities are currently based on classical signature schemes (RSA,
Ed25519, secp256k1, ECDSA).

To prepare libp2p identity and signature systems for post-quantum migration, we
need an interoperable encoding and verification story for ML-DSA keys.

Without a shared specification:

- Implementations may choose incompatible key encodings.
- Cross-implementation interoperability is not guaranteed.
- Future migration to hybrid or fully post-quantum deployments becomes harder.

## Design

### 1. `KeyType` extension

The key protobuf enum in the peer-id spec is extended with:

```protobuf
enum KeyType {
  RSA = 0;
  Ed25519 = 1;
  Secp256k1 = 2;
  ECDSA = 3;
  MLDSA = 4;
}
```

### 2. ML-DSA parameter sets

This RFC supports the three standardized ML-DSA parameter sets:

- `ML-DSA-44`
- `ML-DSA-65`
- `ML-DSA-87`

Parameter names and sizes are defined by [FIPS 204](#references).

### 3. Key serialization in protobuf `Data`

For `PublicKey` and `PrivateKey` messages where `Type = MLDSA`, the `Data`
field is:

```
<variant-prefix><raw-key-bytes>
```

Where `variant-prefix` is one byte:

- `0x01` = `ML-DSA-44`
- `0x02` = `ML-DSA-65`
- `0x03` = `ML-DSA-87`

Raw key and signature lengths are fixed per ML-DSA variant:

| Variant | Public key (bytes) | Expanded private key (bytes) | Signature (bytes) |
| --- | ---: | ---: | ---: |
| `ML-DSA-44` | 1312 | 2560 | 2420 |
| `ML-DSA-65` | 1952 | 4032 | 3309 |
| `ML-DSA-87` | 2592 | 4896 | 4627 |

Implementations MUST reject malformed key payloads, including unknown
`variant-prefix`, missing prefix, or length mismatch against the table above.

### 4. Signature semantics

ML-DSA signatures are generated and verified using the standard ML-DSA
algorithm for the corresponding parameter set.

- Implementations MUST sign the exact message bytes.
- Implementations MUST NOT apply an additional pre-hash at the libp2p key API
  boundary.
- Implementations MUST verify signatures over the exact same message bytes and
  ML-DSA parameter set.

### 5. Peer ID derivation

Peer ID derivation remains unchanged:

1. Protobuf-encode `PublicKey` with `Type = MLDSA` and `Data` as specified
  above.
2. Compute peer ID multihash according to the existing rule:
   - identity multihash if encoded key is `<= 42` bytes
   - SHA-256 multihash otherwise

Because all ML-DSA public key encodings are much larger than 42 bytes, ML-DSA
peer IDs always use SHA-256 multihash.

## Backward Compatibility

- Existing peers and key types are unaffected.
- Implementations that do not support `KeyType = MLDSA` will reject those keys
  as unsupported.
- Text and CID peer ID formats are unchanged.

## Security Considerations

- This RFC only defines identity key representation and signature verification
  semantics.
- It does not by itself provide hybrid authentication or downgrade resistance
  between classical and post-quantum identities.
- Deployments should continue evaluating algorithm maturity, implementation
  quality, and runtime support in their target environments.

## Implementation Status (Non-Normative)

Current language support for ML-DSA is still evolving:

- Node.js runtime support is experimental.
- Browser WebCrypto support is unavailable.
- Go has an internal implementation for ML-DSA but no public API as of Go 1.26.
  - Worth noting: `crypto/mlkem` went public in Go 1.24, `crypto/mldsa` is in
    proposal phase [golang/go#77626](https://github.com/golang/go/issues/77626).
    For now, `github.com/cloudflare/circl/sign/mldsa` is available.

This RFC specifies interoperability behavior independent of implementation
maturity.
Production deployments SHOULD evaluate runtime support, performance, and audit
status before enabling ML-DSA identities.

## Open Questions

The following questions should be resolved before promoting this to a candidate
recommendation:

1. Default variant selection for new key generation (`ML-DSA-44`, `-65`, or
  `-87`).
2. Whether any libp2p subsystem should require dual-signature or hybrid
   identity strategies.
3. Whether to define mandatory test vectors in the peer-id spec for ML-DSA
   encodings.
4. Canonical private key format: should it be FIPS 204 expanded form
   [multiformats/multicodec#399](https://github.com/multiformats/multicodec/pull/399),
   W3C DI Quantum-Safe Cryptosuite)?

## References

- [FIPS 204] NIST, *Module-Lattice-Based Digital Signature Standard* (ML-DSA),
  https://csrc.nist.gov/pubs/fips/204/final
````
