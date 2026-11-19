# Hybrid post-quantum Noise handshake (X25519 + ML-KEM-768)
by royzah 2026-06-14T14:55:35Z

### Why
`/noise` is classical X25519, so recorded sessions are open to harvest-now-decrypt-later. A hybrid KEM closes that, and stays secure if either primitive holds.

### Proposal
A new, separately negotiated handshake (not a change to `/noise`), keeping the spec's "one id, one fixed suite" design:

- id: `/noise-mlkem768-hfs/0.1.0` (provisional)
- suite: `Noise_XXhfs_25519+ML-KEM-768_ChaChaPoly_SHA256`. XX with [Hybrid Forward Secrecy](https://github.com/noiseprotocol/noise_wiki/wiki/Hybrid-Forward-Secrecy); ML-KEM-768 (FIPS 203) mixed into the chain alongside the X25519 DHs.

Identity payload and signature are unchanged. Authentication stays classical (it cannot be broken retroactively); only confidentiality is HNDL-sensitive.

Implementations advertise the hybrid id ahead of `/noise`, so a mixed fleet falls back with no flag day.

### Reference impl
Working in Rust: libp2p/rust-libp2p#6481 over mcginty/snow#210. Revives #2168.

### To pin for interop
1. Protocol id string.
2. Exact HFS token placement and KDF mixing order, with KATs, so go/js/rust agree byte for byte.
3. ML-KEM-768 only, or the 512/768/1024 family?


## Comments
### royzah 2026-06-21T15:43:02Z
Bumping this for some outside eyes before any stack ships bytes, since the wire format needs to be agreed cross-impl.

Two things I'd love a read on:

1. **hfs vs full PQNoise-hybrid.** Since libp2p auth lives in the identity-key signature over the Noise static key (not the static key itself), the handshake only needs PQ for forward secrecy, which `Noise_XXhfs_25519+ML-KEM-768` covers. A full hybrid (PQ static-key auth too) seems redundant here. Does that hold, or is there a case for PQ on the static key?

2. **What to pin for interop:** the exact protocol id, HFS token placement + KDF mixing order (with KATs so go/js/rust match byte for byte), and ML-KEM-768-only vs the 512/768/1024 family.

Rust reference impl is up (libp2p/rust-libp2p#6481). Would like go/js folks in early so we don't converge on different names.

cc @thomaseizinger @mxinden @MarcoPolo @achingbrain - thoughts?


### royzah 2026-07-06T17:30:01Z
Turned this into a concrete draft to react to: #727. Pins the id and suite, defers token/KDF order to Noise HFS, and lists the three open interop questions. Reviews welcome there.

