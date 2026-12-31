"""Full-domain Step-A guard-lifetime check for gA=2."""
from __future__ import annotations

import hashlib
from pathlib import Path
import json
import re
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
EXP386 = ROOT / "experiments/exp-386-invsqrt-structural-screen"
WORK = EXP386 / "out/work"
TABLE_NAME = "tab_28_19_8_1_sd_tc_a5_b_r63.npy"
TABLE_PATH = WORK / TABLE_NAME
CFG_PATH = ROOT / "experiments/exp-008/kaggle_output/exp008/config.json"
REPLAY_PATH = ROOT.parent / "exp210_kit/python/bltc/replay.py"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def qid(q):
    return int(re.findall(r"\d+", repr(q))[-1])


def qids(qs):
    return [qid(q) for q in qs]


def mask(bits):
    bits = np.asarray(bits, dtype=bool)
    return int.from_bytes(np.packbits(bits, bitorder="little").tobytes(), "little")


def add_to_span(target: int, features: list[tuple[str, int]]) -> tuple[bool, list[str]]:
    """Return an affine XOR representation of target, if one exists."""
    basis: dict[int, tuple[int, int]] = {}
    for index, (_, source) in enumerate(features):
        value, coeff = source, 1 << index
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot][0]
                coeff ^= basis[pivot][1]
            else:
                basis[pivot] = (value, coeff)
                break
    value, coeff = target, 0
    while value:
        pivot = value.bit_length() - 1
        if pivot not in basis:
            return False, []
        value ^= basis[pivot][0]
        coeff ^= basis[pivot][1]
    return True, [features[i][0] for i in range(len(features)) if (coeff >> i) & 1]


def main():
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(REPLAY_PATH.parent))
    missing = [str(path) for path in (TABLE_PATH, CFG_PATH, REPLAY_PATH) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Required local experiment inputs are missing: " + ", ".join(missing))
    from invsqrt import build as Bd, calib as Ca, generate, model as M  # noqa: PLC0415
    import replay  # type: ignore[import-not-found]  # noqa: PLC0415

    config = json.loads(CFG_PATH.read_text(encoding="utf-8"))
    prm = generate.params_from(config)
    tables = np.load(TABLE_PATH)
    lay = Ca.layout(tables, prm, config["LB"], config["S"])
    xs = np.arange(1, M.MAX_X + 1, dtype=np.int64)
    _, xn, p, shift = M.decompose(xs)
    address = (p << 7) | ((xn >> 14) & 127)
    C1, C2 = tables[address, 1], tables[address, 2]
    b = xn & 0x3FFF
    T_expected = M.eval_T(C1, C2, b, prm)

    w = M.window_ranges1(tables, prm, xn, p)
    bb = Bd.B()
    qx = bb.b.create_quantum_register(22, name="x")
    qC2 = bb.b.create_quantum_register(prm.F2 - 1, name="C2")
    qT = bb.b.create_quantum_register(prm.nT, name="T")
    qguard = bb.b.alloc_qubits(2)
    bb.label = "A"
    Bd.sd_step(bb, qx, prm.rowsA, qC2, qT, prm.eA, w["A"], qguard, True)
    circuit = bb.b.finish_circuit()
    ops = replay._ops_from_text(str(circuit))

    full = (1 << M.MAX_X) - 1
    values = [0] * int(circuit.num_qubits)
    x_ids, c2_ids, t_ids, guard_ids = map(qids, (qx, qC2, qT, qguard))
    for bit, q in enumerate(x_ids):
        values[q] = mask((xn >> bit) & 1)
    for bit, q in enumerate(c2_ids):
        values[q] = mask((C2 >> bit) & 1)
    for bit, q in enumerate(t_ids):
        values[q] = mask((C1 >> bit) & 1)

    for name, args, condition in ops:
        if condition is not None:
            continue
        if name == "X":
            values[args[0]] ^= full
        elif name == "CX":
            for source, target in zip(args[0::2], args[1::2]):
                values[target] ^= values[source]
        elif name == "CCX":
            for a, c, target in zip(args[0::3], args[1::3], args[2::3]):
                values[target] ^= values[a] & values[c]
        elif name == "SWAP":
            for a, c in zip(args[0::2], args[1::2]):
                values[a], values[c] = values[c], values[a]
        elif name == "CSWAP":
            for control, a, c in zip(args[0::3], args[1::3], args[2::3]):
                diff = values[control] & (values[a] ^ values[c])
                values[a] ^= diff
                values[c] ^= diff
        elif name in ("HMR", "R"):
            values[args[0]] = 0
        else:
            assert name in ("Z", "CZ", "CCZ", "PUSH_CONDITION", "POP_CONDITION"), name

    T_actual = np.zeros(M.MAX_X, dtype=np.int64)
    for bit, q in enumerate(t_ids):
        qmask = values[q]
        for block_start in range(0, M.MAX_X, 1 << 20):
            count = min(1 << 20, M.MAX_X - block_start)
            # Convert only this chunk of the exact truth-mask, keeping memory bounded.
            chunk = (qmask >> block_start) & ((1 << count) - 1)
            raw = chunk.to_bytes((count + 7) // 8, "little")
            bits = np.unpackbits(np.frombuffer(raw, dtype=np.uint8), bitorder="little")[:count]
            T_actual[block_start:block_start + count] |= bits.astype(np.int64) << bit

    assert np.array_equal(T_actual, T_expected), "Step-A output differs from model T on the full domain"
    guard_masks = [values[q] for q in guard_ids]
    guard_ones = [value.bit_count() for value in guard_masks]

    # A free CNOT-only erase/reconstruction is possible exactly when each guard
    # function is in the affine span of data that is unchanged across Step B.
    features: list[tuple[str, int]] = [("constant", full)]
    features += [(f"x[{i}]", values[q]) for i, q in enumerate(x_ids)]
    features += [(f"C2[{i}]", values[q]) for i, q in enumerate(c2_ids)]
    features += [(f"T[{i}]", values[q]) for i, q in enumerate(t_ids)]
    features += [(f"L0[{i}]", mask((lay.u[address] >> i) & 1)) for i in range(config["LB"])]
    features += [(f"mH[{i}]", mask((lay.H[address] >> i) & 1)) for i in range(lay.nH)]
    features += [(f"shift_flag[{i}]", mask((shift >> i) & 1)) for i in (1, 2, 3, 4)]
    representations = [add_to_span(value, features) for value in guard_masks]

    output = {
        "experiment": "exp-387-invsqrt-gA2-width-coSchedule",
        "status": "PASS_EXACT_FULL_DOMAIN_STEP_A_VALUE_CHECK",
        "domain_size": M.MAX_X,
        "gA2_guard_qubits": guard_ids,
        "gA2_guard_one_counts": guard_ones,
        "stepA_output_matches_model_T_for_all_inputs": True,
        "stepA_guard_register_is_not_cleared_by_forward_path": any(guard_ones),
        "available_stepB_data": [name for name, _ in features],
        "guard_in_affine_span_of_stepB_stable_data": [found for found, _ in representations],
        "guard_affine_reconstructions": [terms for _, terms in representations],
        "cnot_only_cleanup_possible": all(found for found, _ in representations),
        "lifetime_from_source": "build_hsplit allocates gA before Step A, passes it to A forward, leaves it allocated through B forward and B inverse, then passes the same wires to A inverse before freeing them. win_step has no guard parameter and does not operate on gA.",
        "scope": "The affine-span test uses x, C2, post-A T, initial L, persistent measured H bits, and active shift flags over every legal x. It rules out free Clifford XOR cleanup from these live data when false; nonlinear reconstruction is not excluded.",
        "inputs": {
            "table_path": TABLE_PATH.relative_to(ROOT).as_posix(),
            "table_sha256": sha256(TABLE_PATH),
            "config_path": CFG_PATH.relative_to(ROOT).as_posix(),
            "config_sha256": sha256(CFG_PATH),
            "replay_helper_path": Path("..", REPLAY_PATH.relative_to(ROOT.parent)).as_posix(),
            "replay_helper_sha256": sha256(REPLAY_PATH),
        },
    }
    (Path(__file__).resolve().parent / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
