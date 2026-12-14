"""All self-tests of the discv5 experiment.

1. AES-128 equals FIPS 197 Appendix C.1 with an S-box derived from GF(2^8); GCM equals test cases 3
   and 4 of the GCM specification; a flipped tag bit is rejected; CTR round-trips.
2. secp256k1: 2G, compression round trips, symmetric ECDH, ECDSA sign/verify.
3. The discv5 wire test vectors (network-specs commit 9a2eb4d): the node IDs of node-a-key and
   node-b-key; the four packets (95, 63, 194 and 321 bytes) unmask, decrypt, verify and re-encode
   byte for byte; the ECDH, key-derivation, ID-signature (reproduced bit for bit with RFC 6979
   nonces) and AES-GCM vectors match; a tampered header fails authentication.
4. TopDisc: worked waiting times, IP-tree insert/remove, ticket windows and single use, and the
   TopDisc message encodings of open PR #338 (decoded, re-encoded, ENR re-signed to the same bytes).

Run `python selftest.py` (a few seconds); output also in results/selftest.txt.
"""
from __future__ import annotations

import aes
import ec
import packets
import topdisc
from util import Report, utf8_stdout


def main() -> None:
    utf8_stdout()
    out = Report("selftest")
    for name, fn in (("aes", aes.selftest), ("secp256k1", ec.selftest), ("packets", packets.selftest),
                     ("topdisc", topdisc.selftest)):
        out(f"[{name}]")
        for line in fn():
            out(f"  {line}")
    out("all selftests: OK")
    out.save()


if __name__ == "__main__":
    main()
