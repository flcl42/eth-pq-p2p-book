Source: https://github.com/theQRL/qrllib (README via GitHub API) and https://github.com/MehdiAbri/PORS-FP (README via GitHub API)
Title: QRL qrllib README excerpt; PORS+FP tool README excerpt
Fetched: 2026-12-02


> [!NOTE]
> This code relates to version 1.x of QRL, the world's first open-source PQ
> blockchain, which has been securing digital assets since December 2016.
> The next generation of QRL, version 2.0, is in development and has its own
> repositories. See [this discussion page](https://github.com/orgs/theQRL/discussions/2).

> This project is under active development. Interfaces and serialized formats
> may change without backward compatibility.

qrllib contains the cryptographic code used by QRL and interfaces for C++,
Python, Rust, Go, and JavaScript/WebAssembly. It includes:

- QRL's stateful XMSS and `XmssFast` implementations using WOTS+;
- SHA2-256, SHAKE128, and SHAKE256 hashing;
- seed, address, mnemonic, and hash-chain helpers;
- historical Dilithium and Kyber implementations retained for QRL
  compatibility.

## Cryptographic standards status

The XMSS parameters selected for QRL predate NIST's standardization in
[SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final). The formats and
parameter choices implemented here are QRL-specific.

The Kyber and Dilithium APIs use pre-standard candidate-era implementations
retained for QRL v1 compatibility. They do not implement ML-KEM (FIPS 203) or
ML-DSA (FIPS 204).

The XMSS references below explain state-management risks. Citing them does not
imply standards compliance.

## XMSS signing state

==========
# PORS+FP



## Installation

###  Option 1 — Directly from GitHub 

```bash
pip install git+https://github.com/MehdiAbri/PORS-FP.git
```
### Option 2 — From local source
```bash
git clone https://github.com/MehdiAbri/PORS-FP.git
cd PORS-FP
pip install -e .
```
After installation, the command-line tool spx-fp becomes available.



## Usage Options
### 1️⃣ report
Compute all metrics (signing, verification, signature size, security) for a specific `m_max` value.

**Example:**
```bash
spx-fp report --n 16 --w 16 --h 12 --d 2 --t 512 --k 17 --q 1024 --m-max 118
```
**Output:**
```yaml
{
  "m_max": 118,
  "log2_Ework": 10.620663707309621,
  "expected_trials": 1574.4843556188698,
  "spx_fp_signing_calls": 99621.48435561887,
  "signing_delta_pct": 1.6213933772838172,
  "spx_fp_verification_calls": 728.0,
  "verification_delta_pct": -2.4128686327077746,
  "spx_fp_signature_size_bytes": 3492,
  "signature_size_delta_pct": -13.735177865612648,
  "spx_fp_security_bits": 131.3980649189629
}
```

