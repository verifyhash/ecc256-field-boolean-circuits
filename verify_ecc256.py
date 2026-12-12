#!/usr/bin/env python3
"""
Standalone, zero-dependency verifier for the 255/256-bit Elliptic-Curve Prime-Field
zero-NOT Boolean circuit suite (20 circuits over {AND, XOR, XNOR}):
  - Curve25519 / Ed25519: GF(2^255 - 19)         (add, sub, neg, sqr, mul; min_and & min_ad)
  - secp256k1:            GF(2^256 - 2^32 - 977) (add, sub, neg, sqr, mul; min_and & min_ad)
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
P_25519 = (1 << 255) - 19
P_SECP = (1 << 256) - (1 << 32) - 977
M255 = (1 << 255) - 1
M256 = (1 << 256) - 1


def parse_slp(path, n_in, n_out):
    inputs = None
    outputs = None
    gates = []
    defined = set()
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                assert inputs is None
                inputs = line.split()[1:]
                defined.update(inputs)
                continue
            if line.startswith("Outputs:"):
                assert outputs is None
                outputs = line.split()[1:]
                continue
            parts = line.split()
            assert len(parts) == 4, f"{path}:{lineno}: bad gate line"
            op, out, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path}:{lineno}: forbidden op {op}"
            assert a in defined and b in defined, f"{path}:{lineno}: undefined operand"
            assert out not in defined, f"{path}:{lineno}: duplicate output"
            defined.add(out)
            gates.append((op, out, a, b))
    assert inputs == [f"x{i}" for i in range(n_in)]
    assert outputs == [f"y{i}" for i in range(n_out)]
    for y in outputs:
        assert y in defined
    return inputs, outputs, gates


def compute_stats(inputs, outputs, gates):
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, out, a, b in gates:
        counts[op] += 1
        depth[out] = max(depth[a], depth[b]) + 1
        adepth[out] = max(adepth[a], adepth[b]) + (1 if op == "AND" else 0)
    live = set(outputs)
    for _, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    return {
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(depth[y] for y in outputs),
        "and_depth": max(adepth[y] for y in outputs),
        "dead_gates": dead,
    }


def eval_bitsliced(inputs, outputs, gates, vecs):
    n = len(vecs)
    mask = (1 << n) - 1
    env = {}
    for i, w in enumerate(inputs):
        v = 0
        for j, x in enumerate(vecs):
            if (x >> i) & 1:
                v |= 1 << j
        env[w] = v
    for op, out, a, b in gates:
        va, vb = env[a], env[b]
        if op == "AND":
            env[out] = va & vb
        elif op == "XOR":
            env[out] = va ^ vb
        else:
            env[out] = (va ^ vb) ^ mask
    res = [0] * n
    for k, y in enumerate(outputs):
        v = env[y]
        for j in range(n):
            if (v >> j) & 1:
                res[j] |= 1 << k
    return res


def make_field_vecs(P, W, rng):
    edges = [
        0, 1, 2, 3, 19, 977,
        (1 << 32) + 977, (1 << 128) - 1, 1 << 128,
        P - 1, P - 2, P - 19, P - 977, P // 2, (P + 1) // 2,
    ]
    edges = [x % P for x in edges]
    v1 = list(edges) + [rng.randrange(0, P) for _ in range(256)]
    v2 = [a | (b << W) for a in edges for b in edges] + [
        rng.randrange(0, P) | (rng.randrange(0, P) << W) for _ in range(256)
    ]
    return v1, v2


def main():
    index_path = os.path.join(HERE, "circuits", "index.json")
    with open(index_path, "r", encoding="utf-8") as f:
        index = json.load(f)
    assert len(index) == 20, f"Expected 20 circuits, found {len(index)}"

    rng = random.Random(20261212)
    v1_25519, v2_25519 = make_field_vecs(P_25519, 255, rng)
    v1_secp, v2_secp = make_field_vecs(P_SECP, 256, rng)

    suites = {
        "c25519_add": (v2_25519, [((v & M255) + ((v >> 255) & M255)) % P_25519 for v in v2_25519]),
        "c25519_sub": (v2_25519, [((v & M255) - ((v >> 255) & M255)) % P_25519 for v in v2_25519]),
        "c25519_neg": (v1_25519, [(-x) % P_25519 for x in v1_25519]),
        "c25519_sqr": (v1_25519, [(x * x) % P_25519 for x in v1_25519]),
        "c25519_mul": (v2_25519, [((v & M255) * ((v >> 255) & M255)) % P_25519 for v in v2_25519]),
        "secp256k1_add": (v2_secp, [((v & M256) + ((v >> 256) & M256)) % P_SECP for v in v2_secp]),
        "secp256k1_sub": (v2_secp, [((v & M256) - ((v >> 256) & M256)) % P_SECP for v in v2_secp]),
        "secp256k1_neg": (v1_secp, [(-x) % P_SECP for x in v1_secp]),
        "secp256k1_sqr": (v1_secp, [(x * x) % P_SECP for x in v1_secp]),
        "secp256k1_mul": (v2_secp, [((v & M256) * ((v >> 256) & M256)) % P_SECP for v in v2_secp]),
    }

    fname_re = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")
    for entry in index:
        rel = entry["file"]
        full = os.path.join(HERE, rel)
        inputs, outputs, gates = parse_slp(full, entry["inputs"], entry["outputs"])
        st = compute_stats(inputs, outputs, gates)
        assert st["dead_gates"] == 0 and st["not"] == 0
        for k in ("total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[k] == entry[k], f"{rel}: mismatch for {k}"
        fa, fad, fg, fgd = map(int, fname_re.search(os.path.basename(rel)).groups())
        assert (fa, fad, fg, fgd) == (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"])

        vecs, exps = suites[entry["primitive"]]
        got = eval_bitsliced(inputs, outputs, gates, vecs)
        assert got == exps, f"{entry['name']}: functional mismatch!"

        # Negative last-gate mutation control
        op, out, a, b = gates[-1]
        alt = "XOR" if op == "AND" else ("XNOR" if op == "XOR" else "XOR")
        mut = list(gates[:-1]) + [(alt, out, a, b)]
        assert eval_bitsliced(inputs, outputs, mut, vecs[:32]) != exps[:32], (
            f"{entry['name']}: negative control matched!"
        )
        print(
            f"[PASS] {entry['name']:22s} | {len(vecs):3d} vecs + neg-ctrl | "
            f"AND={st['and']:6d} AD={st['and_depth']:3d} G={st['total_gates']:6d} GD={st['gate_depth']:4d}",
            flush=True,
        )

    print(f"\nALL {len(index)} Curve25519 + secp256k1 FIELD CIRCUITS VERIFIED 100% EXACT.")


if __name__ == "__main__":
    main()
