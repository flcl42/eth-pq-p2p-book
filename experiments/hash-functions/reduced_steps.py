"""Check published semi-free-start collisions of step-reduced SHA-256 with this folder's own SHA-256.

The attack papers of Section 45.13.3 work on SHA-256 with fewer than 64 steps. A semi-free-start collision is a
chaining value chosen by the attacker and two different blocks that the reduced compression function (with its
feed-forward) maps to the same output. The two pairs below were published by Tianhao Wang, Liyuan Tang and Xiaoyang
Dong (IACR ePrint 2026/3565, https://github.com/whycreeper/sha256-sfs-collisions, MIT licence). Only the data come
from there; the code that checks them is this folder's.

Run `python reduced_steps.py`: results/reduced_steps.txt.
"""
from __future__ import annotations

from dataclasses import replace

from common import Report, utf8_stdout
from sha2 import SHA256

# steps: (chaining value, first block, second block, common output)
PAIRS = {
    41: ("415683e1 4e91fd28 3641f942 f396b8d5 5fb366d5 573df7d0 ac3cf496 e7425f98",
         "af9f4f24 f0de7356 fb567569 a268b653 4c421bac 778426a1 e3ea6104 c67cb24d "
         "a63eb791 df6069df 5ec735d5 6c79f91f 23f1fcac a1ae9876 1d2c408e 48cd4886",
         "af9f4f24 f0de7356 fb567569 a268b653 46628922 866864fd a90d34c8 237bf12c "
         "d1bb36a2 ee57fafb dec6a5f7 2831f11b 03f1fc8c fa473eac d3020b97 9318125b",
         "2b987fa6 7633cfd1 4e023981 7d87939e 32abe028 3894bb59 7c2baadf b0f7e962"),
    42: ("1082082a 94dfd4d6 3ced2da5 58cc2697 53e99c97 5381d613 72d5ec10 819f81a1",
         "8e8fd953 cc882c0b 2827e05c f661a435 be58592a 0e21fc60 383d4833 5ae2fa23 "
         "7c69591d bad76362 cf20b75e d10a318e b8fa4b1b 9ef91474 37ad1dea 91b6fb42",
         "8e8fd953 cc882c0b 2827e05c f661a435 be58592a 2e449f8f caef791f a54ee57e "
         "2a402dc6 2d79c782 ac20d75c 730a719e b8fac31a 9efd1474 5275d4ea a1a92e28",
         "b1c7c550 a507494f 8f112902 bce76fb1 0b82e3ba 6ccf4205 edccfa12 00f641be"),
}


def reduced(steps: int):
    """SHA-256 with only the first `steps` of its 64 steps; everything else is unchanged."""
    return replace(SHA256, name=f"SHA-256, {steps} steps", rounds=steps)


def outputs(pair: int, steps: int) -> tuple[list[int], list[int]]:
    """Both blocks of the published pair through `steps` steps, from the published chaining value."""
    cv, m1, m2, _ = PAIRS[pair]
    H = [int(x, 16) for x in cv.split()]
    alg = reduced(steps)
    return alg.compress(H, bytes.fromhex(m1)), alg.compress(H, bytes.fromhex(m2))


def differing_bits(x: list[int], y: list[int]) -> int:
    return sum((a ^ b).bit_count() for a, b in zip(x, y))


def check() -> None:
    for steps, (cv, m1, m2, digest) in PAIRS.items():
        assert m1 != m2 and [int(x, 16) for x in cv.split()] != list(SHA256.H0)
        x, y = outputs(steps, steps)
        assert x == y == [int(v, 16) for v in digest.split()]
        assert outputs(steps, steps + 1)[0] != outputs(steps, steps + 1)[1]


def main() -> None:
    utf8_stdout()
    out = Report("reduced_steps")
    check()
    for steps, (cv, m1, m2, _) in PAIRS.items():
        a, b = m1.split(), m2.split()
        W1, W2 = (reduced(64).schedule(bytes.fromhex(m)) for m in (m1, m2))
        out(f"semi-free-start collision for {steps}-step SHA-256 (ePrint 2026/3565)")
        out(f"  chaining value       {cv}")
        out(f"  differing block words: {[i for i in range(16) if a[i] != b[i]]}, "
            f"{sum((int(x, 16) ^ int(y, 16)).bit_count() for x, y in zip(a, b))} of 512 bits")
        out(f"  differing schedule words W[16..{steps - 1}]: {[t for t in range(16, steps) if W1[t] != W2[t]]}")
        out(f"  first differing schedule word after that: W[{next(t for t in range(steps, 64) if W1[t] != W2[t])}]")
        for n in (steps, steps + 1, steps + 2, steps + 4, 64):
            x, y = outputs(steps, n)
            out(f"  after {n} steps: {differing_bits(x, y):3d} of 256 output bits differ")
        out(f"  common output after {steps} steps: {' '.join(f'{v:08x}' for v in outputs(steps, steps)[0])}")
        out()
    out.save()


if __name__ == "__main__":
    main()
