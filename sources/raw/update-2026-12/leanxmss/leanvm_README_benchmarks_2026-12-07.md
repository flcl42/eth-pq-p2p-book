## benchmarks

**machine**: M4 Max MacBook Pro (12 performance cores, 4 efficiency cores, 48GB RAM, CPU only, i.e. no metal GPU)

### leanXMSS aggregation

The leanXMSS parameters are specified in [leanXMSS.pdf](https://github.com/leanEthereum/leanVM/releases/download/doc-latest/leanXMSS.pdf), with a [security proof in Lean 4](formal/Statement/LeanXmss.lean). **This is not the definitive parameter set.**

```bash
cargo leanvm-bench --prover experimental aggregate --xmss 1300 --log-inv-rate 2 --repeat 3
```

```
aggregation, 1,300 leanXMSS signatures
  cycles (VM steps)           : 693,523 = 2^19.404
    details                   : SET 2^17.427 (25.4%)  XOR 2^17.192 (21.6%)  KECCAK 2^16.995 (18.8%)  DEREF 2^16.667 (15.0%)  MUL 2^16.597 (14.3%)  JUMP 2^15.041 (4.9%)  MEMORY 2^20.121  BYTECODE 2^18.435  TOTAL_COMMITTED 2^24.768
  proof size                  : 204.4 KiB
  proving time                : 0.382 s ± 0.9%      peak memory 2.715 GiB
  per signature               : 3,399.74 signatures/s
  verifying                   : 5.163 ms
```

### leanSPHINCS aggregation

The leanSPHINCS parameters are specified in [leanSPHINCS.pdf](https://github.com/leanEthereum/leanVM/releases/download/doc-latest/leanSPHINCS.pdf), with a [security proof in Lean 4](formal/Statement/LeanSphincs.lean). **This is not the definitive parameter set.**

```bash
cargo leanvm-bench --prover experimental aggregate --sphincs 500 --log-inv-rate 1 --repeat 3
```

```
aggregation, 500 leanSPHINCS signatures
  cycles (VM steps)           : 2,749,129 = 2^21.391
    details                   : XOR 2^19.752 (32.1%)  MUL 2^19.42 (25.5%)  SET 2^19.383 (24.9%)  KECCAK 2^17.976 (9.4%)  DEREF 2^17.24 (5.6%)  JUMP 2^16.058 (2.5%)  MEMORY 2^21.801  BYTECODE 2^18.435  TOTAL_COMMITTED 2^26.205
  proof size                  : 282.9 KiB
  proving time                : 0.723 s ± 2.1%      peak memory 5.437 GiB
  per signature               : 691.462 signatures/s
  verifying                   : 6.173 ms
```

### data availability

```bash
cargo leanvm-bench --prover experimental aggregate --blobs 32 --log-inv-rate 1 --repeat 3
```

```
aggregation, 32 blobs
  cycles (VM steps)           : 2,567,358 = 2^21.292
    details                   : XOR 2^20.063 (42.7%)  DEREF 2^19.323 (25.5%)  MUL 2^19.248 (24.2%)  SET 2^16.705 (4.2%)  KECCAK 2^16.088 (2.7%)  JUMP 2^14.096 (0.7%)  MEMORY 2^21.867  BYTECODE 2^18.435  TOTAL_COMMITTED 2^26.291
  proof size                  : 288.6 KiB
  proving time                : 0.56 s ± 4.4%      peak memory 4.229 GiB
  blob throughput             : 57.137 blobs/s, 7.142 MiB/s
  verifying                   : 6.03 ms
```

### recursion

```bash
cargo leanvm-bench --prover experimental recursion --n 2 --xmss-per-leaf 1300 --leaf-log-inv-rate 2 --log-inv-rate 1 --repeat 3
```

```
recursion 2→1, over leaves of 1,300 leanXMSS signatures, leaf rate = 1/4, recursion rate = 1/2
  cycles (VM steps)           : 392,178 = 2^18.581
    details                   : MUL 2^16.861 (30.3%)  DEREF 2^16.732 (27.7%)  XOR 2^16.627 (25.8%)  SET 2^15.194 (9.6%)  KECCAK 2^13.684 (3.4%)  JUMP 2^13.608 (3.2%)  MEMORY 2^18.997  BYTECODE 2^18.435  TOTAL_COMMITTED 2^23.185
  proof size                  : 247.0 KiB
  proving time                : 0.118 s ± 0.6%      peak memory 0.685 GiB
  verifying                   : 7.913 ms
```

### Proving KECCAK

```bash
KECCAK_N_LOG=20 BENCH_REPEAT=3 cargo bench -p experimental_keccak_gkr --bench hash_batch
```

```
Keccak GKR batch proving, 1,048,576 permutations, a state committed every 12 rounds
  witness                         :     61.2 ms ± 41.5%    5.2%
  commit                          :    125.8 ms ± 17.8%   10.7%
  output claim                    :     12.7 ms ± 4.3%    1.1%
  layers and openings             :    870.6 ms ± 2.6%   74.0%
  pcs opening                     :    106.9 ms ± 2.2%    9.1%
  ------------------------------------------
  prove TOTAL (witness included)  :   1177.2 ms ± 3.2%
  verify                          :      2.7 ms
  throughput                      :        890,745 permutations/s ± 3.2%
  proof size                      :       279.9 KiB
```

### Fibonacci

