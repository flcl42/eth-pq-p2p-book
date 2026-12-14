# discv5: packets byte by byte, and topic discovery (TopDisc) in a model

## Question

Can the discv5 packets, the handshake and its key derivation be rebuilt from the specification alone so that the
specification's own test vectors come out byte for byte? And for topic discovery: what waiting times does the
registrar's formula produce, how does a registrar behave when a Sybil attacker with few IP addresses competes with
honest advertisers, and what do registration and search cost in messages and time over a few thousand nodes? The
answers give the worked examples of Chapter 46 (`book/46-discv5-and-topic-discovery.md`).

## Model

Standard-library Python 3, no dependencies. Teaching code: slow, not constant-time, never for secrets.

- `aes.py`: AES-128 encryption (FIPS 197) with the S-box derived from GF(2^8), CTR mode, and GCM (NIST SP 800-38D)
  with every intermediate value (H, J0, S, tag).
- `ec.py`: secp256k1 in affine coordinates: compression, ECDH in the compressed form discv5 uses, ECDSA verification,
  and ECDSA signing with RFC 6979 nonces and low s.
- `util.py`: imports SHA-256, Keccak-256, HMAC and HKDF from `../hash-functions/` and RLP from `../wire-formats/`;
  the report writer (lines kept within 78 columns).
- `packets.py`: decodes, decrypts, verifies and re-encodes the four packet vectors and the four primitive vectors of
  `discovery/discv5/discv5-wire-test-vectors.md` (ethereum/network-specs, commit 9a2eb4d, 11 December 2026). The hex
  is copied into the file; nothing is fetched at run time.
- `topdisc_core.py`: the registrar: both waiting-time functions, the IP similarity tree in two forms, lower bounds,
  HMAC-sealed tickets, the ad cache. Variant `merged` follows the text merged by PR #270 (15 June 2026);
  variant `pr338` follows open draft PR #338 (13 December 2026), which is a proposal, not the specification.
- `topdisc.py`: the worked waiting times, the IP-tree scores, the single-registrar simulation, the network run, and
  the decoding of PR #338's TopDisc message vectors.
- `selftest.py`: every check in one run.

Choices the model makes where a text is silent (also in `topdisc_core.MODEL_CHOICES`):

- merged: the registration window δ is "TBD" in the text; the model uses 5 s, the value PR #338 proposes.
- merged: the quoted wait is min(E, remaining), from "a single waiting interval SHOULD NOT exceed E" and the DISC-NG
  paper's `twait = MIN(E, tremaining)`; advertisers never give up.
- merged: the lower bounds are raised whenever a ticket is issued and decay one second per second, as PR #338
  states; the merged text does not say when they are raised.
- merged: the IP score counts the levels k = 1..32 whose counter exceeds N/2^k, divided by 32, and every insertion
  updates all 32 levels (the DISC-NG paper's construction). An advertisement is admitted when the remaining wait is
  at most 0.
- both: a duplicate request for an advertisement already cached is answered "admitted" without changing the cache.

Simplifications of the simulations:

- Single registrar (`registrar`): a closed population. Each of 800 honest advertisers (60 topics, Zipf) and of
  800 attacker identities (one spam topic) keeps trying to hold one advertisement at this registrar and starts a new
  attempt when its advertisement expires. Retries arrive 0 to 1 s after the quoted wait. No network delay. The
  attacker follows the same rules as honest advertisers, except in the row `slash24p`, where it never abandons.
- Network (`network`): "ideal" node tables (bucket d of node x holds up to 16 random nodes at log distance d); no
  churn, no loss, no NAT; every node is a TopDisc registrar; sessions already exist (handshake packets not counted);
  one-way delay uniform 10 to 100 ms; one service per advertiser; services Zipf(1). Search under `merged`: buckets
  from farthest to closest, up to 5 queries per bucket, one query at a time, stop at 30 advertisers. Search under
  `pr338`: a simplified adaptive search (the yield rule with F = 8, F_return = 16, window 4, at least 2 samples,
  jump at most 4; up to 5 passes of 32 queries; no result mixer, no /24 limits since all nodes have distinct /24s);
  the caller stops at 30 advertisers. Auxiliary ENRs: at most 8 per reply, one per requested distance, from the
  registrar's node table, 3 ENRs per packet in both variants.

## How to run

From this folder (times measured on 14 December 2026 on one desktop machine):

```text
python selftest.py            # all checks, under 1 s; ends with "all selftests: OK"
python packets.py             # packet and crypto breakdowns, 0.3 s
python topdisc.py waiting     # waiting-time examples, 0.1 s
python topdisc.py iptree      # IP similarity scores, 0.1 s
python topdisc.py vectors     # PR #338 message vectors, 0.1 s
python topdisc.py registrar   # one registrar, 7 runs of 6 h, about 6 s
python topdisc.py network     # 5,000 nodes, both variants, about 70 s
python topdisc.py network --quick   # 2,000 nodes, about 18 s
python topdisc.py all         # everything of topdisc.py, about 75 s
```

Each script prints its output and saves it under `results/`. Use `--seed N` for another seed.

## Results

- `packet_ping.txt`: the 95-byte PING packet: masking-iv, the unmasked static header (`discv5`, version 1, flag 0,
  nonce `ff..ff`, authdata-size 32), src-id, and the 24-byte message that decrypts to `01 c6 84 00000001 02`
  (PING, req-id 1, enr-seq 2). Re-encoding gives the vector byte for byte.
- `packet_whoareyou.txt`: the 63-byte WHOAREYOU; its unmasked header equals the vector's challenge-data.
- `packet_handshake.txt`, `packet_handshake_enr.txt`: the 194-byte and 321-byte handshake packets. Node B's view:
  ECDH secret, PRK, key-data, initiator-key equal to the vector's read-key (`4f9fac6d...` and `53b1c075...`), the
  record (127 bytes, seq 1, `id`, `ip`, `secp256k1`) and its signature, the 155-byte id-signature-input, the
  signature check, the decrypted PING. Node A's view: the same secret, and an RFC 6979 signature equal to the one
  in the packet, so the whole packet re-encodes byte for byte.
- `crypto.txt`: the ECDH, key-derivation (`dccc82d8...`, `ac74bb87...`), ID-signature (`94852a1e...`, reproduced
  bit for bit) and AES-GCM vectors (H, J0, S and the tag `94b8ccb3...`).
- `sizes.txt`: 95 / 63 / 194 / 321 bytes; fixed overhead of an ordinary packet 87 bytes; at most 3 maximal
  (300-byte) records in one NODES packet, so 16 maximal records take 6 packets.
- `eavesdropper.txt`: what anyone who knows the destination's node ID reads from the masked headers (flag, nonce,
  src-id, enr-seq, the record in a handshake).
- `waiting_time.txt`: five worked waiting times for both variants, e.g. c = 100 ads, 10 of this service, score 0:
  258.118 s (merged) and 25.556 s (PR #338); an occupancy table; the occupancy at which the safety term alone
  reaches 1 s, E and 1.5 E (60.6 %, 80.0 %, 80.8 % merged; 68.7 %, 84.2 %, 84.8 % PR #338).
- `ip_tree.txt`: with 500 cached addresses, 150 of them in one /24, PR #338's tree scores only the first 8 bits
  (2^k <= N), so an address in the attacker's /8 scores 1.0 like the attacker; a fresh random address scores 0.375
  under PR #338 and 0.094 under the 32-level tree, because shallow prefixes exceed the even share by chance. With
  honest random addresses only (N = 100, 500, 1,000), a fresh address scores 0.22 to 0.37 under PR #338 and 0.12 to
  0.18 under the 32-level tree; an address already cached scores 0.31 to 0.46 and 0.88 to 0.92. The `merged` variant
  is the 32-level construction of the DISC-NG paper; the merged parameter study's own simulator scores only prefix
  levels whose balanced occupancy is at least one, the rule that PR #338 writes down, so its results correspond more
  closely to our `pr338` tree.
- `registrar.txt`: one registrar, 6 hours. Mean occupancy stays at 215 to 286 of 1,000. A /24 attacker reaches
  16.3 % of the cache under `merged` (advertisers never give up there) and 1.7 % under `pr338`; a spread attacker
  reaches 23.7 % and 20.9 %; a /24 attacker that ignores PR #338's budget reaches 27.3 %. Under `pr338` honest
  advertisers abandon thousands of attempts (3,544 without attack, against 5,355 honest admissions), because heavy
  demand at one registrar gives quotes above 1.5 E. The column `adm.` counts honest admissions. The honest delay
  counts from the first request of the successful attempt: abandoned attempts, and the time E for which an
  advertiser stays away from the registrar after abandoning, are not included, so PR #338's shorter delays partly
  reflect the attempts it gave up.
- `network.txt`: 5,000 nodes, 500 advertisers, 20 services. `merged`: 278 REGTOPIC per advertiser in 1,800 s,
  advertisement held by a median of 35 registrars, median admission 115 s; lookups take a median of 46 TOPICQUERY
  and 5.04 s. `pr338`: 567 REGTOPIC per advertiser, median 96 registrars, median admission 49 s; lookups take a
  median of 11 TOPICQUERY and 1.20 s (p95 73 queries, 17.97 s); all 63 lookups for services with fewer than 30
  providers found every provider (57 of 63 under `merged`).
- `pr338_vectors.txt`: the eight TopDisc message encodings of PR #338 decode and re-encode; the 138-byte ENR is
  node A's (seq 1, `td` = 1, udp 30303) and re-signs to the same bytes; topic = SHA-256("example-service").
- `selftest.txt`: the output of `python selftest.py`.

These are outputs of a model. None of them is a measurement of the Ethereum network or of any client.

## What to try next

- In `topdisc_core.py`, set `Pocc = 5` in `PR338` and rerun `registrar`: occupancy rises and honest delays fall.
- Give the attacker many topics instead of one (`spam` in `registrar_run`): the service term stops penalising it.
- Rerun `network` with `--seed 2`: the numbers move by a few percent; quote ranges, not single values.
- Change `ENRsPerPacket` (`packets_for`) to 1 and watch the NODES packet count triple.

## Limits

- The packet code covers the "v4" identity scheme only and the four packet kinds of v5.1; no v5.2 session packets.
- The registrar model has no ENR validation, no LAN exemption, IPv4 only, no rate limits, no used-ticket overflow.
- The search under `pr338` is a simplification of PR #338's procedure: no mixer, no result filter across passes,
  no spare re-asks, a simplified next-pass rule. Its numbers show the direction of the change, not the values of
  PR #338's own simulations, which are cited in the chapter with their conditions.
- One seed per row. The single-registrar load is heavy on purpose; real registrars see a fraction of it.
