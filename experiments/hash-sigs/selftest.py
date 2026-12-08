"""Run every self-test: round trips, tampered signatures rejected, forgeries succeed only where expected."""
import compare
import lamport
import sphincs
import target_sum
import wots
import xmss

if __name__ == "__main__":
    for module in (lamport, wots, target_sum, xmss, sphincs):
        module.selftest()
    sizes = {name: (sig, pk) for name, sig, pk, *_ in compare.REFERENCE}
    assert sizes["ML-DSA-44"] == (2420, 1312) and sizes["SLH-DSA-128s"] == (7856, 32)
    # the quoted SLH-DSA-128s size must be the one the size calculator of sphincs.py derives from the parameters
    assert sizes["SLH-DSA-128s"] == (sphincs.FIPS205[0].sig, 2 * sphincs.FIPS205[0].n)
    # leanSig gen-1 size breakdown from the notes must add up: path + rho + chains + SSZ offsets
    assert 32 * 8 * 4 + 7 * 4 + 46 * 8 * 4 + 12 == compare.LEANSIG[0][6]
    # registry-post breakdown sums to 3,100 (the '~3,100' of the minutes); 3,112 = that + 12 B, presumably
    # the same 3 SSZ offsets as gen-1 (our inference, not stated in the notes)
    assert 1024 + 28 + 64 * 32 + 12 == compare.LEANSIG[1][6]
    # leanXMSS, two-layer draft of November 2026: 4 + 2 x 1,200 B; 93 permutations per layer
    assert 4 + 2 * 16 * (1 + 58 + 16) == compare.LEANSIG[2][6] == 2404
    assert compare.leanxmss_costs(*compare.LEANXMSS_SHAPES[2]) == (2404, 186)
    # leanXMSS, one tree of height 32 (leanVM 2af6d8f4, 2026-12-05): idx + 16-byte rho, 64 chain values, 32 path nodes;
    # verification = 1 digest + (3 x 64 - 133) chain steps + 8 for the leaf + 32 for the path
    assert 4 + 16 * (1 + 64 + 32) == compare.LEANSIG[3][6] == 1556
    assert 1 + (3 * 64 - 133) + 8 + 32 == 100
    assert compare.leanxmss_costs(*compare.LEANXMSS_SHAPES[3]) == (1556, 100)
    for k, (v, T, _h, _layers) in compare.LEANXMSS_SHAPES.items():
        assert compare.LEANSIG[k][2:5:2] == (v, T)
    # its specification states about 2^17.1 randomiser trials per signature (64 uniform digits of base 4, sum 133)
    assert 2 ** 17.0 < 1 / target_sum.p_target(64, 2, 133) < 2 ** 17.2
    print("all selftests: OK")
