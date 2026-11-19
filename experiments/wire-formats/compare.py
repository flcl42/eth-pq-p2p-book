"""RLP versus SSZ on the same data: size, random access, Merkle proofs.

The same field values are encoded twice:
  * SSZ, as the consensus layer does (fixed-width little-endian integers, offsets for variable parts);
  * RLP, as the execution layer would (each container becomes a list, integers become minimal
    big-endian strings, byte vectors and bit fields become strings with the same bytes as in SSZ).
For one chosen field of each object the script reports
  * how a reader finds it: SSZ = position known from the schema (plus one offset read for
    variable-size fields); RLP = read the header of every earlier item at every nesting level;
  * whether a Merkle proof of that field alone exists: SSZ = yes (sibling hashes along the path of
    hash_tree_root); RLP = no - the object's only commitment is keccak256 of the whole encoding,
    so proving one field means sending the whole object.

Run:  python compare.py            python compare.py --selftest
"""
from __future__ import annotations

import argparse

import rlp
from ssz import Bitlist, Bitvector, Container, Uint, bits_to_bytes, field_proof, sample_objects, verify_proof


def to_rlp_value(t, v):
    """Map an SSZ value to the natural RLP value (container -> list)."""
    if isinstance(t, Container):
        return [to_rlp_value(ft, v[name]) for name, ft in t.fields]
    if isinstance(t, Bitlist):
        return t.serialize(v)  # same bytes as SSZ, including the delimiter bit
    if isinstance(t, Bitvector):
        return bits_to_bytes(v)
    if isinstance(t, Uint):
        return int(v)
    return bytes(v)


def rlp_headers_to_reach(buf: bytes, path_indices: list[int]) -> tuple[int, int]:
    """Number of item headers a reader must parse to reach the item at path, and its byte position."""
    pos, headers = 0, 0
    for index in path_indices:
        is_list, start, length, _ = rlp.read_header(buf, pos)
        headers += 1
        assert is_list
        p = start
        for _ in range(index):  # skip earlier siblings: read each header to learn its length
            _, s, n, _ = rlp.read_header(buf, p)
            headers += 1
            p = s + n
        pos = p
    rlp.read_header(buf, pos)
    return headers + 1, pos


def ssz_position(c: Container, v: dict, path: list[str]) -> tuple[int, int]:
    """(offsets read, byte position) of a field: fixed fields need no reading at all."""
    b, pos, reads, t = c.serialize(v), 0, 0, c
    for name in path:
        names = [n for n, _ in t.fields]
        i = names.index(name)
        prefix = sum(ft.size if ft.fixed else 4 for _, ft in t.fields[:i])
        ft = t.fields[i][1]
        if ft.fixed:
            pos += prefix
        else:
            pos += int.from_bytes(b[pos + prefix : pos + prefix + 4], "little")
            reads += 1
        t = ft
    return reads, pos


def path_proof(c: Container, v: dict, path: list[str]) -> tuple[int, list[bytes], bytes]:
    """Generalized index, branch (leaf upward) and leaf for a nested field path."""
    gindex, branch, t, val = 1, [], c, v
    branches = []
    for name in path:
        g, br = field_proof(t, val, name)
        depth = g.bit_length() - 1
        gindex = gindex << depth | (g - (1 << depth))
        branches.append(br)
        t, val = dict(t.fields)[name], val[name]
    for br in reversed(branches):  # innermost siblings come first
        branch += br
    return gindex, branch, t.root(val)


CASES = [("AttestationData", ["target", "epoch"]), ("Attestation", ["signature"]), ("StatusV2", ["head_slot"])]


def rows():
    objs = sample_objects()
    out = []
    for name, path in CASES:
        c, v = objs[name]
        ssz_b = c.serialize(v)
        rlp_b = rlp.encode(to_rlp_value(c, v))
        idx, t = [], c
        for p in path:
            names = [n for n, _ in t.fields]
            idx.append(names.index(p))
            t = dict(t.fields)[p]
        headers, rlp_pos = rlp_headers_to_reach(rlp_b, idx)
        reads, ssz_pos = ssz_position(c, v, path)
        g, branch, leaf = path_proof(c, v, path)
        assert verify_proof(leaf, g, branch, c.root(v))
        out.append(dict(name=name, field=".".join(path), ssz=len(ssz_b), rlp=len(rlp_b), ssz_pos=ssz_pos,
                        ssz_reads=reads, rlp_pos=rlp_pos, rlp_headers=headers, gindex=g, proof=32 * len(branch)))
    return out


def run() -> None:
    print("== RLP vs SSZ on identical field values (example values from ssz.sample_objects)")
    print(f"  {'object':<16} {'SSZ B':>6} {'RLP B':>6}  {'field':<14} {'SSZ: where':<26} {'RLP: where':<28} "
          f"{'SSZ proof of field':<24} {'RLP proof'}")
    for r in rows():
        how = "schema only" if r["ssz_reads"] == 0 else f"{r['ssz_reads']} offset read"
        ssz_where = f"byte {r['ssz_pos']} ({how})"
        print(f"  {r['name']:<16} {r['ssz']:>6} {r['rlp']:>6}  {r['field']:<14} {ssz_where:<26} "
              f"{'byte ' + str(r['rlp_pos']) + ' (' + str(r['rlp_headers']) + ' headers parsed)':<28} "
              f"{'gindex ' + str(r['gindex']) + ', ' + str(r['proof']) + ' B':<24} whole object, {r['rlp']} B")


def selftest() -> None:
    objs = sample_objects()
    for r in rows():
        c, v = objs[r["name"]]
        assert rlp.decode(rlp.encode(to_rlp_value(c, v)))  # decodes
    r = {x["name"]: x for x in rows()}
    assert r["AttestationData"]["ssz_pos"] == 88 and r["AttestationData"]["gindex"] == 24
    assert r["AttestationData"]["proof"] == 4 * 32
    assert r["StatusV2"]["ssz_pos"] == 76 and r["StatusV2"]["ssz_reads"] == 0
    # RLP position must point at the encoding of the same value
    c, v = objs["StatusV2"]
    b = rlp.encode(to_rlp_value(c, v))
    val, _ = rlp.decode_at(b, r["StatusV2"]["rlp_pos"])
    assert int.from_bytes(val, "big") == v["head_slot"]
    print("compare selftest OK: positions, generalized indices and proofs verified for 3 objects")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    selftest() if ap.parse_args().selftest else run()
