# PR #727: noise: hybrid post-quantum handshake (X25519 + ML-KEM-768)

- URL: https://github.com/libp2p/specs/pull/727
- Author: royzah
- State: OPEN
- Created: 2026-07-06T17:29:51Z
- Merged: -
- Closed: -
- Updated: 2026-10-25T07:45:39Z
- Files: noise/pq-mlkem768-hfs.md

## Body

Concrete draft for #723, so we have something byte-level to react to instead of an open question.

Additive, separately negotiated handshake that mixes ML-KEM-768 into the `XX` pattern via Noise HFS. Advertised ahead of `/noise`, falls back with no flag day. Auth stays classical (identity key signs the static key), only secrecy is hybridized.

Pins the protocol id and suite, defers token/KDF order to Noise HFS. Still open (called out in the doc):

1. the protocol id string
2. test vectors so go/js/rust match byte-for-byte
3. ML-KEM-768 only vs the 512/768/1024 family

Reference impl: libp2p/rust-libp2p#6481 (off-by-default `mlkem-hfs`). Would love go/js eyes early. cc @jxs @thomaseizinger @mxinden @MarcoPolo @achingbrain

## Comments

### paschal533 (2026-09-18T08:06:08Z)

I'm closing libp2p/specs#716 in favour of this one, so there's a single spec for the suite.

Some of what #716 carried maps onto your open issues, and it's yours to take or leave:

- **Test vectors (your open issue 2).** Five deterministic vectors with fixed keys and seeded KEM randomness, carrying all three handshake messages, the final handshake hash and both `split()` cipher keys. They're reproduced byte for byte by two independent implementations, TypeScript and Python, from separate generators: [fixture](https://github.com/paschal533/pq-noise-artifacts/blob/main/vectors/pqc-test-vectors.json). I haven't replayed them against snow, because its ML-KEM key generation doesn't take an injected RNG.
- **Interop evidence.** Every ordered listener/dialer pairing of TypeScript, Python, Nim and rust-libp2p#6481, each against itself included, three runs each: 48 of 48 passed, one encrypted message each way so both cipher states are exercised, with a negative control that fails the same matrix when one side uses the old suite name. [Results and logs](https://github.com/paschal533/pq-noise-artifacts/tree/main/interop/results/20260917T213457Z).
- **Wire sizes.** Messages are 1,216, 1,200 and 64 bytes with an empty payload, and message B measured 1,306 bytes with an Ed25519 identity payload, so nothing crosses a 1,500 byte MTU.
- **Security considerations.** An on-path attacker can suppress the hybrid protocol id during multistream negotiation and leave both peers on `/noise`, since negotiation is unauthenticated. #716 described that and a strict mode that refuses the classical fallback.

Say which of these you want and I'll open a PR against your branch, or just lift the text.

One factual note, not an argument: the four implementations above currently ship `/noise-mlkem768-hfs/0.2.0`, because renaming the suite changed the handshake hash. I'll follow whatever this spec settles on for your open issue 1.


### paschal533 (2026-09-21T17:37:44Z)

One thing I would like to propose for the draft, with a demonstration behind it rather than an argument.

**The downgrade is real and silent, and I can now show it rather than assert it.** Two js-libp2p nodes, both configured with the hybrid encrypter first and `/noise` second, negotiate over plaintext multistream-select. An on-path proxy that corrupts the hybrid protocol id makes the genuine listener answer `na`; both peers then complete a mutually authenticated classical `/noise` session and neither signals anything. Runnable harness and transcripts: [experiments/downgrade-demo](https://github.com/paschal533/pq-noise-artifacts/tree/main/experiments/downgrade-demo).

Nothing detects it afterwards, which is the part worth knowing. I checked four channels: `connection.encryption` is recorded locally on each side and never transmitted, so there is nothing to compare; the identify protobuf has no field for the connection encrypter, only the application-stream protocol set; the peer store records neither the encrypter nor the Noise static key; and the two encrypters generate separate static keys, but nothing ever compares them across connections.

**Suggested addition to the draft, in security considerations:** an implementation SHOULD provide a mode in which `/noise` is neither offered nor accepted, so that an operator who needs the post-quantum property can choose connection failure over silent downgrade. That mode is the only mitigation available today. It is worth stating normatively because it is a deployment choice the spec can make visible, and because implementations differ right now: it is reachable by configuration in the TypeScript, Python and Nim implementations, while `protocol_info()` in the Rust implementation returns `/noise` alongside the hybrid identifier unconditionally, so a Rust operator cannot opt out at all. That looks like a small addition if you think it is worth making.

Two things I am deliberately not proposing here. Binding the negotiation transcript into the Noise prologue does not work, because a successful downgrade runs classical `/noise` and never reaches the hybrid handshake code; I proposed that earlier and have withdrawn it. And the actual fix, having the identity signature cover the handshake hash plus the offered protocol set on the classical path too, is a change to `/noise` rather than to this suite, so it belongs in its own proposal rather than holding this one up.

Happy to write the security-considerations text if you want it.


### royzah (2026-09-23T16:57:06Z)

You're right, I checked. `protocol_info()` hands back `[hybrid, /noise]` and there's no way to drop the second one. Off gives classical only, on gives both, hybrid-only doesn't exist, and it's a build flag rather than something you pick at deploy. So a Rust operator genuinely can't opt out.

I'll put a runtime knob on `Config` in https://github.com/libp2p/rust-libp2p/pull/6481

Security considerations text: yes please, write it. The SHOULD reads right, and https://github.com/paschal533/pq-noise-artifacts/tree/main/experiments/downgrade-demo is why. Agree on dropping the prologue binding too, a downgrade never reaches that code.

On the id, I'm on 0.1.0 and you're on 0.2.0. I'll follow whatever the spec lands on.


### paschal533 (2026-09-25T13:20:06Z)

@royzah the security considerations text is up as a PR against your branch rather than pasted here, so it is a diff you can take or rewrite: royzah/specs#1. One section before Open issues plus one link definition.

It carries the SHOULD, says plainly that this cannot be fixed inside the handshake, and notes the general fix belongs to `/noise`. I left the rust-libp2p sentence describing only current `protocol_info()` behaviour rather than the runtime knob, since a spec that tracks an open PR goes stale when it merges; adjust that freely once it lands.


### royzah (2026-09-25T13:36:45Z)

Merged, thanks. Took it whole:
https://github.com/royzah/specs/pull/1

I only changed the rust-libp2p sentence, since the knob landed in between. It now says every implementation has the mode, with `Config::with_classical_fallback` pointing at the PR and not a release, so it does not claim something is shipped:
https://github.com/libp2p/rust-libp2p/pull/6481


### paschal533 (2026-10-25T07:45:39Z)

**On open issue 1.** We have both said we would follow whatever the spec lands on, which leaves nobody making the case. So here is one, from the history rather than from a preference.

The draft pins `/noise-mlkem768-hfs/0.1.0` alongside `Noise_XXhfs_25519+MLKEM768_ChaChaPoly_SHA256`. That pairing is new. `0.1.0` was already on the wire meaning something else:

- `b078d19` in #6481 shipped `0.1.0` with `Noise_XXhfs_25519+ML-KEM-768_ChaChaPoly_SHA256`.
- `e7a1286` renamed the suite to `MLKEM768` and left the protocol ID at `0.1.0`, which is still what #6481's head (`9b2a955`) offers.
- `c2e4e30`, ours, on top of your branch rather than in #6481, moved it to `0.2.0`.

So `0.1.0` designates two different key schedules within the reference implementation's own history, and the draft documents the second. The Suite section already says why that matters: "Mixed into the handshake hash, so it must match byte-for-byte." Exactly so, and that is the argument for moving the identifier with it, because the identifier is what decides whether two peers attempt the handshake at all.

**The failure is late and unhelpful.** Message A is byte-identical under both names, since `e, e1` is cleartext. Nothing diverges until the initiator decrypts message B. Two peers differing only in the suite name therefore negotiate `0.1.0` successfully, exchange 1,216 and 1,200 bytes, and then fail on a decrypt error naming neither the suite nor the version. Compare the case where the identifier did move: two peers on different versions simply find no common hybrid ID and, with fallback on, settle on `/noise`. That is visible in what was negotiated, and it is the same downgrade the security considerations already describe, rather than a crypto error with no cause attached.

**Suggestion: `0.2.0`.** The TypeScript, Python and Nim implementations ship it, and so does the rust-libp2p build in the interop matrix, which is #6481 with `c2e4e30` on top. #6481 itself would need the one-line change in `c2e4e30`. The cost of keeping `0.1.0` is that anyone who built #6481 at `b078d19` holds a binary that answers to it with the other suite name, and meets the late failure above.

**The more useful half: state the rule, so this cannot recur.** Whatever number lands, the draft could say that the two strings move together:

> The protocol ID and the suite name in this document are a matched pair. The suite name is hashed into `h`, so any change to it, including an editorial one, changes every derived key. A change to the suite name MUST therefore be accompanied by an increment of the protocol ID version, and an implementation MUST NOT offer or accept a protocol ID paired with any suite name other than the one given here.

That is the part I would most like in, more than the number itself. Without it the next suite-name correction repeats this, and the reason is not obvious to whoever makes it.

Two smaller notes. Open issue 1 says "the protocol ID string", which is broader than the version, and I am not proposing changing the shape, only the number. And if `1.0.0` comes up, I would keep `0.x` until the suite stops moving.

Happy to open this as a PR against your branch like the last one, if you would rather have the diff than the text.



## Reviews




---

## Spec text at PR head: spec-727-noise_pq-mlkem768-hfs.md

````
# Hybrid post-quantum Noise (X25519 + ML-KEM-768)

| Lifecycle Stage | Maturity      | Status | Latest Revision |
| --------------- | ------------- | ------ | --------------- |
| 1A              | Working Draft | Active | r0, 2026-07-06  |

Authors: [@royzah]. Interest Group: [@jxs], [@thomaseizinger], [@mxinden],
[@MarcoPolo], [@achingbrain].

## Why

[`/noise`][noise] is X25519 only, so recorded sessions are open to
harvest-now-decrypt-later. This specification adds a separate handshake that
mixes an ML-KEM-768 KEM into the same `XX` pattern via Noise [HFS][hfs]. It
stays secure if either primitive holds.

Authentication is unchanged and stays classical: in libp2p the identity key
signs the static key, so identity cannot be broken after the fact. Only secrecy
is at risk, so only the ephemeral key exchange is hybridized.

## Protocol ID

```text
/noise-mlkem768-hfs/0.1.0
```

An initiator supporting both SHOULD propose `/noise-mlkem768-hfs/0.1.0` before
`/noise`. A responder supporting this protocol MUST accept that protocol ID. If
the responder returns `na`, the initiator MAY subsequently propose `/noise`.

## Suite

Mixed into the handshake hash, so it must match byte-for-byte:

```text
Noise_XXhfs_25519+MLKEM768_ChaChaPoly_SHA256
```

## Handshake

`XX` with the `hfs` modifier. Token placement and KDF order are exactly as
specified by Noise HFS; this spec adds nothing to them.

```text
-> e, e1
<- e, ee, ekem1, s, es
-> s, se
```

- `e1`: initiator sends the ML-KEM-768 encapsulation key (1184 B).
- `ekem1`: responder encapsulates, returns the ciphertext (1088 B), mixes the
  shared secret.

The libp2p identity payload (signature over the static key) is carried and
verified as in [`/noise`][noise], unchanged.

## Security considerations

### Downgrade to classical `/noise`

The connection encrypter is chosen by multistream-select, which runs in
plaintext and is not authenticated. An on-path attacker can remove this
protocol from the exchange and leave both peers on `/noise`: altering the
proposal makes the responder answer `na`, and the initiator falls back. Both
peers then complete a valid, mutually authenticated classical session.

Neither peer can detect this afterwards. `connection.encryption` is recorded
locally and never transmitted, identify carries no field for the connection
encrypter, the peer store records neither the encrypter nor the Noise static
key, and the two encrypters use independent static keys that nothing compares.
A runnable demonstration against two libp2p nodes is in [downgrade-demo].

It cannot be mitigated inside this handshake. A successful downgrade runs
`/noise` and never reaches the code specified here, so binding the negotiation
into this suite's prologue or handshake hash has no effect on it.

Implementations SHOULD therefore provide a mode in which `/noise` is neither
offered nor accepted, so that an operator who requires the post-quantum
property can choose connection failure over silent downgrade. This is the only
mitigation available to a deployment today. Every current implementation offers
it: by configuration in the TypeScript, Python and Nim implementations, and as
`Config::with_classical_fallback` in [the Rust implementation][pr].

A general fix belongs to [`/noise`][noise] rather than to this suite. An
identity signature covering the handshake hash and the set of security
protocols a peer offered lets both peers detect a tampered negotiation on the
classical path too, and is out of scope here.

## Open issues

1. The protocol ID string.
2. Test vectors: fixed keys and KEM randomness with per-step handshake hash and
   transport keys, so go/js/rust match byte-for-byte.
3. ML-KEM-768 only, or the 512/768/1024 family with 768 as the baseline?

## Reference

- rust-libp2p: [#6481][pr], off-by-default `mlkem-hfs` feature; classical path
  untouched. Revives [#2168][old].
- KEM: ML-KEM-768 in `snow` ([mcginty/snow#210][snow]). Until it ships in a
  release, the implementation pins `snow` via `[patch]`; KATs land with it.

[noise]: https://github.com/libp2p/specs/blob/master/noise/README.md
[downgrade-demo]: https://github.com/paschal533/pq-noise-artifacts/tree/main/experiments/downgrade-demo
[hfs]: https://github.com/noiseprotocol/noise_wiki/wiki/Hybrid-Forward-Secrecy
[pr]: https://github.com/libp2p/rust-libp2p/pull/6481
[old]: https://github.com/libp2p/rust-libp2p/pull/2168
[snow]: https://github.com/mcginty/snow/pull/210
[@royzah]: https://github.com/royzah
[@jxs]: https://github.com/jxs
[@thomaseizinger]: https://github.com/thomaseizinger
[@mxinden]: https://github.com/mxinden
[@MarcoPolo]: https://github.com/MarcoPolo
[@achingbrain]: https://github.com/achingbrain
````
