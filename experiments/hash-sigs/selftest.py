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
    assert 4 + 2 * 16 * (1 + 58 + 16) == compare.LEANSIG[2][6]
    print("all selftests: OK")
