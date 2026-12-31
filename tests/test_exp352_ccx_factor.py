from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location(
    "scan_factor", ROOT / "experiments/exp-352-ccx-factor/scan_factor.py"
)
scan_factor = module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(scan_factor)


class FactorScanTests(unittest.TestCase):
    def scan(self, text: str) -> dict:
        return scan_factor.scan_lines(text.splitlines())

    def test_adjacent_shared_control_pair(self) -> None:
        result = self.scan("CCX q0 q1 q4\nCCX q0 q2 q4\n")
        self.assertEqual(result["adjacent_factorable"], 1)
        self.assertEqual(result["factorable_after_disjoint_gates_any_distance"], 1)

    def test_disjoint_gate_can_be_crossed(self) -> None:
        result = self.scan("CCX q0 q1 q4\nX q7\nCCX q0 q2 q4\n")
        self.assertEqual(result["factorable_within_16_operations"], 1)
        self.assertEqual(result["max_intervening_operations"], 1)

    def test_touching_gate_blocks_pair(self) -> None:
        result = self.scan("CCX q0 q1 q4\nCX q1 q7\nCCX q0 q2 q4\n")
        self.assertEqual(result["factorable_after_disjoint_gates_any_distance"], 0)

    def test_two_shared_controls_are_not_a_factor_pair(self) -> None:
        result = self.scan("CCX q0 q1 q4\nCCX q1 q0 q4\n")
        self.assertEqual(result["factorable_after_disjoint_gates_any_distance"], 0)

    def test_condition_scope_boundary_blocks_pair(self) -> None:
        result = self.scan(
            "PUSH_CONDITION if b0\nCCX q0 q1 q4\nPOP_CONDITION\n"
            "PUSH_CONDITION if b1\nCCX q0 q2 q4\nPOP_CONDITION\n"
        )
        self.assertEqual(result["factorable_after_disjoint_gates_any_distance"], 0)

    def test_inline_conditioned_ccx_is_not_counted(self) -> None:
        result = self.scan("CCX q0 q1 q4 if b0\nCCX q0 q2 q4 if b0\n")
        self.assertEqual(result["inline_conditioned_ccx"], 2)
        self.assertEqual(result["factorable_after_disjoint_gates_any_distance"], 0)


if __name__ == "__main__":
    unittest.main()
