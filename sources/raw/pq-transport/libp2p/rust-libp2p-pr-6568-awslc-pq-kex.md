# feat: use AWS-LC crypto provider and support PQ key-exchange
by kamilsa 2026-07-27T12:23:35Z merged 2026-07-31T13:16:52Z

## Description

go-libp2p's tls implementation advertises hybrid X25519MLKEM768 key exchange in client hello enabling quantum resistance against "harvest now, decrypt later" attacks. This PR brings the same functionality to rust-libp2p by introducing the following changes:

* Use rustls's AWS-LC crypto provider instead of ring for TLS configurations to enable hybrid X25519MLKEM768 key-exchange while keeping interoperability with X25519.

## AI Assistance Disclosure

<!--
We ask every contributor to disclose AI assistance. This is not a filter — AI-assisted PRs
are accepted. We just need to know what was used and you need to vouch for what you submit.
We also ask contributors to be considerate of reviewer's time. Please keep AI-generated text brief and to the point.

Please do not delete this section.
-->

**Tools used** OpenCode

**Attestation** _(required)_:

- [x] I have read every line of this diff, understand what it does, and can explain it in review.

## Notes & open questions

Note, that `prefer-post-quantum` for rustls was enabled, to put X25519MLKEM768 in the first place of key exchanges advertised in client hello, which mimics go-libp2p's tls implementation and enable hybrid key exchange by default when both peers support it

## Change checklist

<!-- Please add a Changelog entry in the appropriate crates and bump the crate versions if needed. See <https://github.com/libp2p/rust-libp2p/blob/master/docs/release.md#development-between-releases>-->

- [x] I have performed a self-review of my own code
- [x] I have made corresponding changes to the documentation
- [x] I have added tests that prove my fix is effective or that my feature works
- [x] A changelog entry has been made in the appropriate crates


## Comments
### mergify 2026-07-31T13:16:39Z
<!---
DO NOT EDIT
-*- Mergify Payload -*-
{"version": 1, "state": "merged", "queue_rule_name": "default", "queued_at": "2026-07-31T13:16:31.876806+00:00", "estimated_time_of_merge": null, "speculative_check_pr": null, "required_conditions": []}
-*- Mergify Payload End -*-
-->

# Merge Queue Status

- ✅ **Entered queue** — `2026-07-31 13:16 UTC` · Rule: `default` · triggered by rule `Add send-it labeled PRs to merge queue`
- ✅ **Checks skipped** · PR is already up-to-date
- ✅ **Merged** — `2026-07-31 13:16 UTC` · at `4e960913afaad7d62585d55b28ff06a733757a85` · squash

This pull request spent **22 seconds** in the queue, including **4 seconds** running CI.

<details>
<summary>Required conditions to merge</summary>

- `#review-threads-unresolved = 0` [🛡 GitHub branch protection]
  - [X] #6568
- [`github-review-approved`](https://docs.mergify.com/configuration/conditions/#pull-request-attributes-github-review-approved) [🛡 GitHub branch protection]
  - [X] #6568
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Check rustdoc intra-doc links`
  - [ ] `check-neutral = Check rustdoc intra-doc links`
  - [ ] `check-skipped = Check rustdoc intra-doc links`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = rustfmt`
  - [ ] `check-neutral = rustfmt`
  - [ ] `check-skipped = rustfmt`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-metrics`
  - [ ] `check-neutral = Test libp2p-metrics`
  - [ ] `check-skipped = Test libp2p-metrics`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile on x86_64-apple-darwin`
  - [ ] `check-neutral = Compile on x86_64-apple-darwin`
  - [ ] `check-skipped = Compile on x86_64-apple-darwin`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile on x86_64-pc-windows-msvc`
  - [ ] `check-neutral = Compile on x86_64-pc-windows-msvc`
  - [ ] `check-skipped = Compile on x86_64-pc-windows-msvc`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-yamux`
  - [ ] `check-neutral = Test libp2p-yamux`
  - [ ] `check-skipped = Test libp2p-yamux`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-swarm`
  - [ ] `check-neutral = Test libp2p-swarm`
  - [ ] `check-skipped = Test libp2p-swarm`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-mdns`
  - [ ] `check-neutral = Test libp2p-mdns`
  - [ ] `check-skipped = Test libp2p-mdns`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-relay`
  - [ ] `check-neutral = Test libp2p-relay`
  - [ ] `check-skipped = Test libp2p-relay`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-uds`
  - [ ] `check-neutral = Test libp2p-uds`
  - [ ] `check-skipped = Test libp2p-uds`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-rendezvous`
  - [ ] `check-neutral = Test libp2p-rendezvous`
  - [ ] `check-skipped = Test libp2p-rendezvous`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p`
  - [ ] `check-neutral = Test libp2p`
  - [ ] `check-skipped = Test libp2p`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-noise`
  - [ ] `check-neutral = Test libp2p-noise`
  - [ ] `check-skipped = Test libp2p-noise`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-gossipsub`
  - [ ] `check-neutral = Test libp2p-gossipsub`
  - [ ] `check-skipped = Test libp2p-gossipsub`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test rw-stream-sink`
  - [ ] `check-neutral = Test rw-stream-sink`
  - [ ] `check-skipped = Test rw-stream-sink`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-dns`
  - [ ] `check-neutral = Test libp2p-dns`
  - [ ] `check-skipped = Test libp2p-dns`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-floodsub`
  - [ ] `check-neutral = Test libp2p-floodsub`
  - [ ] `check-skipped = Test libp2p-floodsub`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-swarm-derive`
  - [ ] `check-neutral = Test libp2p-swarm-derive`
  - [ ] `check-skipped = Test libp2p-swarm-derive`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-pnet`
  - [ ] `check-neutral = Test libp2p-pnet`
  - [ ] `check-skipped = Test libp2p-pnet`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-tls`
  - [ ] `check-neutral = Test libp2p-tls`
  - [ ] `check-skipped = Test libp2p-tls`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test multistream-select`
  - [ ] `check-neutral = Test multistream-select`
  - [ ] `check-skipped = Test multistream-select`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-kad`
  - [ ] `check-neutral = Test libp2p-kad`
  - [ ] `check-skipped = Test libp2p-kad`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-core`
  - [ ] `check-neutral = Test libp2p-core`
  - [ ] `check-skipped = Test libp2p-core`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-tcp`
  - [ ] `check-neutral = Test libp2p-tcp`
  - [ ] `check-skipped = Test libp2p-tcp`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-websocket`
  - [ ] `check-neutral = Test libp2p-websocket`
  - [ ] `check-skipped = Test libp2p-websocket`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = IPFS Integration tests`
  - [ ] `check-neutral = IPFS Integration tests`
  - [ ] `check-skipped = IPFS Integration tests`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-identify`
  - [ ] `check-neutral = Test libp2p-identify`
  - [ ] `check-skipped = Test libp2p-identify`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-dcutr`
  - [ ] `check-neutral = Test libp2p-dcutr`
  - [ ] `check-skipped = Test libp2p-dcutr`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile on wasm32-unknown-emscripten`
  - [ ] `check-neutral = Compile on wasm32-unknown-emscripten`
  - [ ] `check-skipped = Compile on wasm32-unknown-emscripten`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile with select features (mdns tcp dns tokio)`
  - [ ] `check-neutral = Compile with select features (mdns tcp dns tokio)`
  - [ ] `check-skipped = Compile with select features (mdns tcp dns tokio)`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-request-response`
  - [ ] `check-neutral = Test libp2p-request-response`
  - [ ] `check-skipped = Test libp2p-request-response`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile on wasm32-unknown-unknown`
  - [ ] `check-neutral = Compile on wasm32-unknown-unknown`
  - [ ] `check-skipped = Compile on wasm32-unknown-unknown`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-mplex`
  - [ ] `check-neutral = Test libp2p-mplex`
  - [ ] `check-skipped = Test libp2p-mplex`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-ping`
  - [ ] `check-neutral = Test libp2p-ping`
  - [ ] `check-skipped = Test libp2p-ping`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-plaintext`
  - [ ] `check-neutral = Test libp2p-plaintext`
  - [ ] `check-skipped = Test libp2p-plaintext`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-autonat`
  - [ ] `check-neutral = Test libp2p-autonat`
  - [ ] `check-skipped = Test libp2p-autonat`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-quic`
  - [ ] `check-neutral = Test libp2p-quic`
  - [ ] `check-skipped = Test libp2p-quic`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-webrtc`
  - [ ] `check-neutral = Test libp2p-webrtc`
  - [ ] `check-skipped = Test libp2p-webrtc`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-identity`
  - [ ] `check-neutral = Test libp2p-identity`
  - [ ] `check-skipped = Test libp2p-identity`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-allow-block-list`
  - [ ] `check-neutral = Test libp2p-allow-block-list`
  - [ ] `check-skipped = Test libp2p-allow-block-list`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-swarm-test`
  - [ ] `check-neutral = Test libp2p-swarm-test`
  - [ ] `check-skipped = Test libp2p-swarm-test`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Check for changes in proto files`
  - [ ] `check-neutral = Check for changes in proto files`
  - [ ] `check-skipped = Check for changes in proto files`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Ensure that `Cargo.lock` is up-to-date`
  - [ ] `check-neutral = Ensure that `Cargo.lock` is up-to-date`
  - [ ] `check-skipped = Ensure that `Cargo.lock` is up-to-date`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-connection-limits`
  - [ ] `check-neutral = Test libp2p-connection-limits`
  - [ ] `check-skipped = Test libp2p-connection-limits`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = examples`
  - [ ] `check-neutral = examples`
  - [ ] `check-skipped = examples`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Run all WASM tests`
  - [ ] `check-neutral = Run all WASM tests`
  - [ ] `check-skipped = Run all WASM tests`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-memory-connection-limits`
  - [ ] `check-neutral = Test libp2p-memory-connection-limits`
  - [ ] `check-skipped = Test libp2p-memory-connection-limits`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-webtransport-websys`
  - [ ] `check-neutral = Test libp2p-webtransport-websys`
  - [ ] `check-skipped = Test libp2p-webtransport-websys`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-perf`
  - [ ] `check-neutral = Test libp2p-perf`
  - [ ] `check-skipped = Test libp2p-perf`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile with MSRV`
  - [ ] `check-neutral = Compile with MSRV`
  - [ ] `check-skipped = Compile with MSRV`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = manifest_lint`
  - [ ] `check-neutral = manifest_lint`
  - [ ] `check-skipped = manifest_lint`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Test libp2p-server`
  - [ ] `check-neutral = Test libp2p-server`
  - [ ] `check-skipped = Test libp2p-server`
- [X] any of [🛡 GitHub branch protection]:
  - [X] `check-success = Compile on wasm32-wasip1`
  - [ ] `check-neutral = Compile on wasm32-wasip1`
  - [ ] `check-skipped = Compile on wasm32-wasip1`

</details>

