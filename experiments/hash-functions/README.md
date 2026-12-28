# hash-functions: SHA-2, Keccak, SHA-3 and SHAKE from first principles

## Question

Can the hash functions of Chapter 45 be rebuilt from their definitions alone, with every constant derived rather
than copied, and what do their intermediate values, padding edge cases and call counts look like? The answers give
the worked examples of Chapter 45 (`book/45-hash-functions-in-full.md`).

## Model

Standard-library Python 3, no dependencies. The code is a teaching tool: slow, and not resistant to side channels.

- `common.py`: rotations, primes, the exact integer k-th root, hex helpers, the report writer.
- `constants.py`: derives the SHA-2 round constants (cube roots of the first 64 or 80 primes), the initial values
  (square roots of primes; SHA-512/t by FIPS 180-4 Section 5.3.6), the Keccak round constants (the LFSR
  x^8 + x^6 + x^5 + x^4 + 1, FIPS 202 Algorithm 5) and the rho offsets (the walk (x, y) -> (y, 2x + 3y)), and
  asserts that each equals the published table.
- `sha2.py`: SHA-224, SHA-256, SHA-384, SHA-512, SHA-512/224 and SHA-512/256 with a round-by-round trace.
- `keccak.py`: Keccak-p[b, n_r] for all seven widths, the sponge, pad10*1 with domain suffixes, Keccak-224 to
  Keccak-512 (Ethereum's padding), SHA3-224 to SHA3-512, SHAKE128/256, cSHAKE128/256, the function selector, and a
  naive bit-level reference permutation.
- `hmac_hkdf.py`: HMAC (RFC 2104) and HKDF (RFC 5869) over the SHA-2 functions.
- `length_extension.py`: the length-extension forgery against SHA-256(k || m), and a table of constructions.
- `reduced_steps.py`: two published semi-free-start collisions of SHA-256 with 41 and 42 of its 64 steps (data from
  ePrint 2026/3565), checked with `sha2.py` cut to that many steps.
- `call_counts.py`: compressions and permutations per input size, the SHAKE256 reads of the secrets, the leanXMSS and
  leanSPHINCS verification counts (160 bits, state of 22 December 2026), Merkle trees.
- `speed.py`: pure-Python and `hashlib` timings on the local machine.
- `selftest.py`: every check in one run.

## How to run

From this folder (times measured on 10 December 2026 on one AMD desktop):

```text
python selftest.py           # all checks, about 6 s; ends with "all selftests: OK"
python constants.py          # derivations, 0.1 s
python sha2.py               # SHA-256 and SHA-512 traces, padding, 0.1 s
python keccak.py             # Keccak-256 traces, padding, widths, 0.1 s
python hmac_hkdf.py          # HMAC trace, RFC 5869 test case 1, 0.1 s
python length_extension.py   # the forgery, 0.1 s
python reduced_steps.py      # two published collisions of reduced SHA-256, 0.1 s
python call_counts.py        # call-count tables, 0.2 s
python speed.py              # timings, about 2 s; machine-dependent
```

Each script prints its output and saves it under `results/`.

## Results

- `selftest.txt`: SHA-2 matches `hashlib` in 2,046 comparisons, SHA-3 and SHAKE in 2,466; Keccak-256("") =
  `c5d24601...5d85a470`, Keccak-256("abc") = `4e03657a...a12d6c45`, selector of `transfer(address,uint256)` =
  `a9059cbb`; all seven Keccak-p widths equal the bit-level reference; HMAC equals Python's `hmac`; HKDF equals
  RFC 5869 test case 1; the forgery works; the call-count formulas equal counted calls; and the batched Keccak of
  `../hash-sigs/lean160.py` equals this folder's Keccak-256 and SHAKE256, and verifies the official leanXMSS and
  leanSPHINCS signatures with 126 and 920 permutations.
- `constants.txt`: every derived constant equals the tables of FIPS 180-4 and FIPS 202.
- `sha256_abc.txt`: SHA-256("abc") = `ba7816bf...f20015ad`, with round 0 in detail (T1 = `54da50e8`, T2 =
  `08909ae5`) and W[16..18] = `61626380 000f0000 7da86405`.
- `sha256_two_blocks.txt`, `sha512_abc.txt`, `padding.txt`: the chain, SHA-512, the 55/56/63/64-byte edge cases.
- `keccak256_empty.txt`, `keccak256_abc.txt`: the state after each step of round 0, after round 1 and after round 23,
  and the squeeze.
- `keccak_padding.txt`: suffix bytes 0x01, 0x06, 0x1F, 0x04 and the single-byte cases 0x81, 0x86, 0x9F, 0x84.
- `keccak_widths.txt`: the seven widths b = 25 to 1600 with their rounds, round constants and rho offsets, and
  Keccak-f[200] and Keccak-f[1600] on the zero state.
- `hmac.txt`, `length_extension.txt`: the HMAC trace; the forged tag `e131036e...` accepted by Bob.
- `reduced_steps.txt`: both pairs collide after 41 and 42 steps and differ one step later; after 64 steps 132 and 124
  of 256 output bits differ.
- `call_counts.txt`: e.g. 64 bytes take 2 SHA-256 compressions and 1 Keccak permutation; a leanXMSS verification
  takes 126 permutations in 114 Keccak-256 calls (253 compressions with SHA-256), a leanSPHINCS verification 920
  permutations in 900 calls (1,842 compressions); one-time keys read 1,600 bytes (leanXMSS, 12 permutations) or 800
  bytes (leanSPHINCS, 6) of SHAKE256, a FORS tree 20,480 bytes (151).
- `speed.txt`: one machine, one OpenSSL build; quote only with its date and machine.

## What to try next

- Change the suffix of `sha3_256` in `keccak.py` to `0x01` and watch the `hashlib` comparison fail.
- Trace `sha2.SHA256` on your own message: `sha2.trace_report(sha2.SHA256, b"...", "mine")`.
- Run Keccak-f[200] (`keccak.KeccakP(200, 18)`) on small states and compare with `keccak_p_bits`.
- Add TurboSHAKE (Keccak-p[1600, 12], domain byte D) once test vectors from RFC 9861 are at hand.

## Limits

- No TurboSHAKE or KangarooTwelve: no test vectors were retrieved to check them against.
- No KMAC, TupleHash or ParallelHash; cSHAKE is implemented, but checked only for empty N and S (where it must equal
  SHAKE).
- Timings in `speed.txt` depend on the machine, the Python build and OpenSSL; the pure-Python figures say nothing
  about real implementations.
- Not constant-time; never use this code for secrets.
