# PR #737: Gossipsub: make partial message part forwarding normative

- URL: https://github.com/libp2p/specs/pull/737
- Author: MavenRain
- State: OPEN
- Created: 2026-08-31T14:35:20Z
- Merged: -
- Closed: -
- Updated: 2026-09-08T23:54:08Z
- Files: pubsub/gossipsub/partial-messages.md

## Body

## Summary

The partial-messages spec mentions forwarding parts before full receipt only as a motivation-level possibility ("partial messages could also be forwarded").  This PR promotes that behavior to normative requirements and bumps the revision to r1.

The new **Forwarding Message Parts** section specifies:

- A part that the application can validate on its own is individually verifiable.
- Applications SHOULD validate individually verifiable parts on receipt and SHOULD forward validated parts to mesh peers that requested partial messages, without waiting for the full message.
- Applications MUST NOT forward a part that failed validation.
- Implementations MUST accept a partial publish for a group before the full message is known, MUST accept repeated publishes for the same group as more parts arrive, and SHOULD deduplicate per peer so repeated publishes only send what a peer lacks.
- Parts that are not individually verifiable MUST NOT be forwarded before the full message validates.

The Motivation bullet now points at the new section instead of the "could" phrasing.

## Why normative, and why now

This codifies behavior that is already deployed rather than proposing new behavior:

- The rust-libp2p implementation of this extension (libp2p/rust-libp2p#6275) places no completeness requirement on `publish_partial`: it caches the application's partial, supports incremental re-publish of a growing group, and skips sends whose metadata adds nothing.
- Lighthouse's cell dissemination (sigp/lighthouse#8314, merged 2026-04-23) uses exactly this path in production code: every merge that adds KZG-verified cells to a still-incomplete column immediately republishes the incomplete column to the network (`PartialDataColumnAssembler::merge_partials` returns `updated_partials`, which `gossip_methods` publishes via `publish_partial`).

Making the forwarding rule normative gives other implementations and applications a clear interop target for the store-and-forward latency win that motivated the extension, and pins down the safety condition (individual verifiability plus validation before forwarding) that the deployed code already honors.

## Relationship to the v1.4 work

Complementary to #654 / #720: those define fragmentation and pipelined relay for opaque payloads at the protocol layer, while this change covers applications with application-defined verifiable parts on the shipped v1.3 partial-messages extension.


## Comments



## Reviews

### gmelodie APPROVED (2026-09-03T16:32:04Z)

<img width="496" height="360" alt="image" src="https://github.com/user-attachments/assets/81218478-14e7-434e-a3b1-2bb291f2f8e6" />

