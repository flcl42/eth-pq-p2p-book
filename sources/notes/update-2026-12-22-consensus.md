# Update note, part 2: the consensus layer (state on 22 December 2026)

Part 1 (the signatures) is `update-2026-12-22-signatures.md`. Clones: tag `upd-new` = 7 December (the book's state), tag
`upd-1222` = 22 December. Call transcripts are machine-made; their `tldr.json` summaries are leads only.

## 1. Two paths to a post-quantum consensus layer

| | PQ Gasper | PQ Orbit |
|---|---|---|
| Text | EIP-8530, branch `pq` of consensus-specs | EIP-8558 (created 11 December), builds on EIP-8530 |
| Who attests in an epoch | every active validator | at most 8,192: a core of 6,144 and an orbit of 2,048 |
| How votes get into a block | STARK proofs made by aggregators and merged by the proposer (leanVM) | the leanXMSS signatures themselves |
| New cryptography needed | leanXMSS and leanVM | leanXMSS |
| Finality time | unchanged, about 12.8 minutes | unchanged, about 12.8 minutes |
| Stake behind finality | as today | the core only |
| Meant as | the target | an interim step until aggregation is ready |

A third path, "PQ-DC" (a new decoupled consensus), was set aside for now on 10 December: "This probably remains, like, the
long-term solution, but, like, definitely does not seem like the path that we should be going down now" (Francesco D'Amato, ACDC #193, 01:05:58).

Proposal text and discussion: https://ethereum-magicians.org/t/the-fastest-path-to-pqai-consensus-pq-orbit/30718 (10 December;
authors Francesco, Barnabé and Caspar of Ethlabs), saved as `sources/raw/update-2026-12-22/forum/m30718.md`.

## 2. PQ Orbit (EIP-8558) in detail

Read `git -C sources/_clones/EIPs show upd-1222:EIPS/eip-8558.md` in full. All values are "provisional".

- `CORE_SIZE` 6,144; `ORBIT_SIZE` 2,048; `MAX_ATTESTATIONS_PQ` 16; `MAX_ATTESTATION_SIGNATURES_PER_BLOCK` 1,024;
  `MAX_ATTESTER_SLASHING_SIGNATURES_PER_BLOCK` 128; `MAX_ATTESTER_SLASHINGS_PQ` 64; `MAX_EFFECTIVE_BALANCE_PQ` 8,192 ETH;
  `ATTESTATION_SUBNET_COUNT_PQ` 1.
- **Core**: the candidates with the largest effective balance; ties are broken by a hash of the seed and the index; a member keeps
  its seat; entry is limited by a budget (half of the consolidation churn limit per epoch plus what left the core).
- **Orbit**: 2,048 candidates outside the core, drawn anew every epoch, uniformly, without regard to balance. (The forum post
  of 10 December used an example of 7,168 + 1,024; the EIP has 6,144 + 2,048.)
- **Counting**: justification, finality, fork choice and fast confirmation count the core only. Orbit votes are included and paid.
- **Rewards**: an orbit validator's flag rewards and penalties are multiplied by candidates / orbit size, so the average is equal.
  With 200,000 candidates outside the core a validator is drawn about once every 98 epochs, about every ten hours.
- **Proposers** are drawn from all active, unslashed validators, as today. The PTC is sampled from the slot's committees.
- **Slots**: 8,192 / 32 = 256 attesters a slot. A block has room for four slots of signatures.
- **Network**: one attestation subnet; every node subscribes to it; no aggregate topic, no aggregators.
- **Bytes.** The EIP still counts with the 144-bit signature: 256 × 1,894 = 484,864 B ≈ 0.48 MB a slot, 1,024 × 1,894 ≈ 1.94 MB a
  block. With today's 2,264 bytes (our arithmetic): 256 × 2,264 = 579,584 B ≈ 0.58 MB a slot; whole votes 256 × 2,408 =
  616,448 B ≈ 0.62 MB; a full block 1,024 × 2,264 = 2,318,336 B ≈ 2.32 MB of signatures. Compare 55.7 MB of signatures a slot if all
  786,795 validators attested without aggregation.
- **Security price**: with 2,048 ETH a seat the core holds at most 6,144 × 2,048 = 12,582,912 ETH ≈ 12.6 million; with 8,192 ETH a seat at most
  50,331,648 ETH ≈ 50 million. The post's scenarios: core stake about 60 %, 70 % or 96 % of 44.4 million ETH, and "reverting finality would cost
  about 8.8M ETH, down from about 14.3M ETH today" in the low scenario.
- **Objections in the thread**: finality rests on about 7,000 seats; voting is more concentrated (10 % of all stake becomes 16.6 % of
  the attesting stake in the low scenario); a path once taken is hard to leave ("a timing trap"); a consolidation or a move must not restart the leaf counter of a key.
  Reply on censorship: "say the core had 80% of the stake. Then, getting a majority would now require controlling 40% of the stake instead of 50%".
- **Timeline claims of the authors** (estimates, not decisions): Orbit "~Q1 2027", PQ Gasper "~Q2 2027", PQ-DC "~Q4 2027".

## 3. What was decided, and what is open

| Date, call | Decision | Record |
|---|---|---|
| 10 Dec, ACDC #193 | The fork after Hegotá is called **Izar** | "There's a minimal change from Izar to ISAR, and I like that" (Ben Edgington, 01:03:47) |
| 10 Dec, ACDC #193 | Both paths stay open: "we're not making a decision on this today" | Ben Edgington, 01:22:39 and 01:26:44 |
| 10 Dec, ACDC #193 | Hegotá: EIP-7805 (FOCIL) declined, its champions withdrew; EIP-8334, 8383 and 8411 declined; EIP-8015, 8365 and 8483 scheduled | transcript 00:33:32 and after; tldr.json |
| 17 Dec, ACDE #251 | Hegotá: EIP-7851, 8151 and 8163 scheduled; EIP-8148, 8455, 8456 and about 20 more declined; further signature verifiers wait for benchmarks; specification freeze aimed at 29 December | tldr.json; check each status in the transcript before quoting it |
| 18 Dec, PQ-CL #11 | Attester slashings are switched off from Glamsterdam until the post-quantum signatures arrive; proposer slashings stay: "we will completely disable our tester slashings" | Ben Edgington, 00:26:15; EIP-8560 |
| 21 Dec, ACDT #108 | EIP-8565 (VOUCH) and EIP-4758 join Hegotá devnet 1 | tldr.json |
| 22 Dec, ACDC #194, 14:00 UTC | **Agenda**: EIP-8560 to be confirmed; fee of EIP-8483; EIP-8558 in depth with a "potential decision on the PQ design for Izar" | https://github.com/ethereum/pm/issues/2346 |

**Outcome of ACDC #194: NOT YET KNOWN.** (To be filled in by the coordinator from the record of the call. Until then write: "On 22 December the choice
between PQ Orbit and PQ Gasper was on the agenda of ACDC #194".)

Glamsterdam: mainnet on 26 January 2027, 14:40 UTC, epoch 505,600; Hoodi forked on 15 December. The meta EIP-8081 for Hegotá is not updated
(https://github.com/ethereum/EIPs/pull/12989 is open), so the calls are ahead of it.

What that pull request lists for Hegotá: EIP-7851, 8151 and 8163 scheduled; EIP-4758 and 8116 still proposed; declined among others EIP-7709, 7907, 8077
(announcing transactions with their nonce, relevant to Chapter 11), 8131, 8148, 8250, 8272, 8279, 8298, 8372, 8455, 8456.

**Why attester slashings are switched off** (EIP-8560, `git -C sources/_clones/EIPs show upd-1222:EIPS/eip-8560.md`, 16 December, Draft; a soft fork from Gloas until Izar).
An attester slashing is checked against the *aggregate* of the listed validators' public keys. An attacker who puts the same list into both attestations
needs one private key, the one behind that aggregate, and can then slash the whole list: "The effort needed to forge such a proof does not grow with
the number of validators it slashes", up to 131,072 validators (EIP-7549 lets one attestation cover all 64 committees). So one expensive key recovery would be
enough to stop finality. A proposer slashing names one validator, so it has no such leverage and stays.
- Rule: a block with an attester slashing is invalid; on the `attester_slashing` topic the result is IGNORE, checked first; a node does not run
  `on_attester_slashing` and does not broadcast one. On by default, with a switch.
- A limit of one validator per slashing was considered and dropped: easy to avoid, and it would need new slashing databases.
- Price: conflicting votes have no automatic penalty until Izar. They stay attributable, because votes are on chain, but punishing them needs an
  irregular state change. The weak subjectivity period rests on that penalty as well.

## 4. The `pq` branch (PQ Gasper) since 7 December

`git -C sources/_clones/cs-pq diff upd-new upd-1222 -- specs/_features/pq presets/mainnet/pq.yaml configs/mainnet.yaml`

- `PTC_SIZE_PQ` 128 → **32** (commit `b530f07`, 7 December). A PTC vote is 50 + 2,264 = 2,314 B; 32 of them 74,048 B a slot.
- `SUBNETS_PER_NODE_PQ` = **1** new (commit `780d3d1`, 7 December): each node subscribes to one of the 16 attestation subnets. The book says two.
- `XMSS_SIGNATURE_SIZE` 2264, `XMSSPubkey` 40 bytes, `VRFRoot` 40 bytes, a VRF proof 33 × 40 = 1,320 B (commit `4aa9b2e`, 15 December).
- The VRF tree is hashed with SHAKE256 to 40 bytes; the secrets are cut in batches of 1,024 from one SHAKE256 stream.
- A deposit's `pubkey` is 8 zero bytes and the 40-byte key; its `signature` field holds the VRF root and 56 zero bytes.
- `XMSS_KEY_LEAVES` 2^32: "Once all `XMSS_KEY_LEAVES` leaves are used, the validator must rotate its key"; the counter stops there.
- The type-specific size limits (`MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` and two more) are removed; `attester_slashing` has its own checks, the cheapest first.
- EIP numbers instead of placeholders: EIP-8390 (removal of sync committees), EIP-8531 (voluntary exits as execution requests).

## 5. Measurements: the first devnets with aggregate proofs

Report "Devnets 2-4 networking report" by Kamil Salakhiev, https://notes.ethereum.org/@kamilsa/rJc7jEKxQg, saved as
`sources/raw/update-2026-12-22/kamilsa-pq-devnets.md`; presented in P2P networking call #13, 16 December. **Read it in full before quoting.**

- 65,536 validators on 182 nodes (127 supernodes, 30 large, 25 small with 50 / 15 Mbit/s), three devnets on 8 to 12 December, 1 to 16 committees a slot,
  proofs of 175 to 213 KB. Transport: gossipsub; WOOF with a push phase; WOOF with announce and pull.
- At 16 committees, 95th percentile until a node held a committee's aggregate, supernode / large / small: gossipsub 0.5 / 1.9 / 12.3 s; WOOF 6.2 / 8.1 / more than 24 s;
  WOOF with announce and pull 2.9 / 4.3 / 6.9 s.
- Conclusion of the report: announce and pull "is the safest for the network as a whole"; gossipsub "is the fastest among supernodes"; WOOF without it "is the least safe".
- Limits: three client implementations differ strongly from the rest; the worst case, all four aggregators of every committee broadcasting, was not reached.
- Appendix B: erasure coding keeps small nodes at a 95th percentile of about 4.4 s with 0 to 10 % withholding peers, against 5.0 to 5.4 s without coding.
- Next: PQ devnet 5 "might just stick with WOOF" (Kamil, 00:17); for Orbit devnets "pq-orbit will be fine without it [Pollinate] and that's the point of the
  system, minimal possible changes. If orb-devnet-1 shows issues then we can use pollinate" (Bosul Mun, chat 01:01:40). Another participant objected that nodes need it to fetch attestations missing from a block.

## 6. Networking rules

- QUIC support is mandatory from Glamsterdam; the retirement of TCP with Noise and mplex is planned for the fork after it (P2P call #13, 01:20:27; tldr.json, check).
- https://github.com/ethereum/network-specs/pull/340: first draft of a node-to-node transport on QUIC with the node record exchanged in the TLS handshake.
  https://github.com/ethereum/network-specs/pull/341: snap/3. Pull request #338 (discv5 topic discovery) was updated on 15 December and is open.

## 7. Chapters this touches

31 (the choice of paths, main work), 36, 28, 16 (PTC, subnets, Orbit slot), 41 (fork plan, registration, slashings off), 43, B, C, D, 25 (dates), 27 (does aggregation still have to come first?),
34, 35, 37 (devnet results), 14 and 15 (who votes under Orbit, one paragraph each), 20 and 30 (transport), 39 (Hegotá scope of execution EIPs), 00 and 01 (one sentence each).
