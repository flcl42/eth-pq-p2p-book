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
