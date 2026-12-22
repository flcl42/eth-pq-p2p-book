"""Run every self-test: round trips, tampered signatures rejected, forgeries succeed only where expected, and our
implementation of leanXMSS and leanSPHINCS (lean160.py) against the official vectors.  About one minute."""
import compare
import lamport
import lean160
import sphincs
import target_sum
import wots
import xmss

if __name__ == "__main__":
    for module in (lamport, wots, target_sum, xmss, sphincs):
        module.selftest()
    lean160.selftest()          # its groups run side by side in separate processes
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
    for k, (v, T, *_rest) in compare.LEANXMSS_SHAPES.items():
        assert compare.LEANSIG[k][2:5:2] == (v, T)
    # its specification states about 2^17.1 randomiser trials per signature (64 uniform digits of base 4, sum 133)
    assert 2 ** 17.0 < 1 / target_sum.p_target(64, 2, 133) < 2 ** 17.2
    # leanXMSS at 160 bits (lean-xmss d0c79c5): 4 + 20 + 80 x 20 + 32 x 20 = 2,264 B, 126 permutations; the cost
    # function of compare.py, our implementation and the proved numbers agree
    assert 4 + 20 * (1 + 80 + 32) == compare.LEANSIG[4][6] == lean160.LeanXMSS.SIG == 2264
    assert compare.leanxmss_costs(*compare.LEANXMSS_SHAPES[4]) == (2264, 126)
    assert compare.LEANSIG[4][2:5:2] == (80, 160) and compare.LEANSIG[4][5] == 40
    assert 2 ** 16.3 < 1 / target_sum.p_target(80, 2, 160) < 2 ** 16.4          # 84,352 tries: the note's 2^-16.36
    # leanSPHINCS: the 7 December draft (7,740 B) and the 160-bit scheme (6,772 B, 920 permutations)
    assert 16 + 24 * 11 * 16 + 3 * (4 + 64 * 16) + 26 * 16 == compare.LEANSIG[5][6] == 7740
    assert compare.leansphincs_costs(*compare.LEANSPHINCS_SHAPES[6]) == (6772, 920) and compare.LEANSIG[6][6] == 6772
    assert lean160.LeanSPHINCS.SIG == 6772 and compare.LEANSIG[6][2:6] == (40, 16, 375, 40)
    assert 2000 < 1 / target_sum.p_target(40, 4, 375) < 2030                      # about 2,017 counters per layer
    print("all selftests: OK")
