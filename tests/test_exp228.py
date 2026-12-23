"""Exhaustive local change-of-basis checks and archive regression."""
from importlib import import_module
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parents[1] / "experiments/exp-f228"


class TestMaskedBasis(unittest.TestCase):
    def test_all_parities_and_operands(self):
        change = import_module("experiments.exp-f228.build").change_basis
        products = [(i, 1 << i, 32, 0) for i in range(5)]
        outputs = [i << 124 for i in range(32)]
        uses = [(i, x, outputs[31-i], 0) for i, x in enumerate(outputs)]
        for mask in range(1, 32):
            active = [i for i in range(5) if mask >> i & 1]
            gates, converted = change([None]*77 + products + uses, outputs, active)
            self.assertEqual([u for _, u, _, _ in gates[82:]], converted)
            self.assertEqual([v for _, _, v, _ in gates[82:]], converted[::-1])
            for value in range(64):
                before = (value & 31) if value & 32 else 0
                after = sum((((u & value).bit_count() & (v & value).bit_count()) & 1) << i
                            for i, (_, u, v, _) in enumerate(gates[77:82]))
                self.assertEqual([(i & before).bit_count() % 2 for i in range(32)],
                                 [((x >> 124) & after).bit_count() % 2 for x in converted])

    def test_single_replacement(self):
        def members(folder):
            return json.loads((folder / "package.json").read_text())["members"]

        old = members(HERE.parent / "exp-f227")
        new = members(HERE)
        self.assertEqual(old.keys(), new.keys())
        self.assertEqual([k for k in old if old[k]["expected_sha256"] != new[k]["expected_sha256"]],
                         ["dfthcsos/angle_k_4.kmb"])
        checks = json.loads((HERE / "checks.json").read_text())
        self.assertEqual(sum(x["ccx"] for x in checks), 3458)
        self.assertFalse(any(x["disagreements"] for x in checks))
