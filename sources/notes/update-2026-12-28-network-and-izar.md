# Update of 28 December 2026: network-specs, gossipsub, Izar

Sources read: ethereum/network-specs (`42ceb27` and all open pull requests), ethereum/consensus-specs (`b756863`,
v1.7.3), ethereum/EIPs (`7107043` and the open pull requests on Izar), informed-diffusion-spec (`70d5cea`).

## network-specs

- Merged since 23 December: nothing new (#342 of 23 December is the last).
- New and open: #345 Gossipsub-Plus (head `dba4b92`), #346 Gossipsub-PushPull (head `5cdeab2`), #344 ENR test vectors.
- #343 WOOF: unchanged since 22 December (`f83c980`), no comments.
- Results of #345 and #346: Table 20.4. Set-up: 1,000 nodes, six seeds, last three of four slots, one node in ten
  without pushes, W = 800 ms, R = 2, no peer scores, no attacker. Data: cskiraly/eth-networking-studies,
  `gossipsub-levels/RESULTS.md` (`e6b858c`).

## Consensus (Izar and EIP-8560)

- EIP-8560: own start per network. Mainnet epoch 501,248 = 7 January 2027 06:27:35 UTC, Sepolia 373,880, Hoodi 148,672
  (consensus-specs #6072, in the Fulu configuration; Last Call until 6 January).
- Izar lost EIP-8531 and the request for a new sweep threshold (#6069). It has five EIPs: 8148, 8390, 8530, 8558, 8561.
- Signature counts are checked against the number of attesters on gossip (#6076).
- EIP-8483 without a fee, with separate proof-of-possession domains (EIPs #12998, merged 26 December).
- Open: #6104 (no deposits after Izar, late registration), #6071 (old deposits), #6101 (`core_root`), #6102 (light client),
  #6109, #6111; EIPs #13044 (EIP-8588, closing the registry), #13024 (EIP-8581, key rotation), #13019, #12933.
- Closed without merging: #6039, #6040, #6054, #6055, #6074.

## Execution

- EIP-8141: a new account may deploy itself in the public pool (#13028, merged 24 December). EIP-8571 added as a Draft.

## Attacks on SHA-2 and SHA-3 (Table 45.13, checked on 28 December 2026)

ePrint abstract pages were read; the PDFs answer 403 to automated reading, so the 38-step pairs were not checked.

- SHA-256 collisions: 35 steps practical (2026/1080, CRYPTO 2026), 37 theoretical (2026/232, EUROCRYPT 2026), 38 practical
  at 2^54.8 (2026/2913, preprint), 39 theoretical at 2^108.8 (2026/2867, preprint) and 2^87.68, conditional
  (arXiv 2612.11613).
- SHA-512 collisions: 35 practical (2026/1080), 36 (2026/3005 and 2026/2991), 37 and 38 practical at 2^52.39 and 2^53.58,
  39 theoretical at 2^93.01 (2026/3595, preprint of 23 December).
- Semi-free-start: SHA-256 40 to 45 steps, SHA-512 41 to 44 (2026/3415, 3538, 3565, 3586, all December 2026). The 41- and
  42-step pairs of 2026/3565 were checked with `experiments/hash-functions/reduced_steps.py`: they hold.
- Preimages: SHA-256 47 and SHA-512 51 steps (2026/353, EUROCRYPT 2026); SHA3-224/256/384 5 rounds (2026/3635, preprint).
- Seen, not in Chapter 45: 2026/2635 (Strenzke), a multi-target second-preimage attack on message hashing in HSS/LMS and
  XMSS with SHA-256; SHAKE256 parameter sets are not affected.
