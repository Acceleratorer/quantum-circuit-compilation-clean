import unittest

from src.tools.portfolio_receipt import project, SHOTS, REFERENCE


class PortfolioReceiptTests(unittest.TestCase):
    def setUp(self):
        self.hashes = {k: str(i) * 64 for i, k in enumerate(SHOTS)}
        self.reports = {k: dict(status='PASS', verified_shots=n, score=REFERENCE[k])
                        for k, n in SHOTS.items()}
        self.reports['dqi'].update(sha256=self.hashes['dqi'], phase_errors=0, value_errors=0)
        self.reports['dfthcsos']['submission_sha256'] = self.hashes['dfthcsos']
        self.reports['invsqrt']['circuit_sha256'] = self.hashes['invsqrt']

    def test_raw_dqi_report(self):
        report = self.reports['dqi']
        report['circuit_sha256'] = report.pop('sha256')
        self.assertEqual(project(self.reports, self.hashes, 2)['projected_gm'], 1)
        report['circuit_sha256'] = 'f' * 64
        with self.assertRaises(ValueError):
            project(self.reports, self.hashes, 2)

    def test_reference(self):
        result = project(self.reports, self.hashes, 2)
        self.assertEqual(result['projected_gm'], 1)
        self.assertEqual(result['required_product_drop'], 0.875)

    def test_reject_incomplete_or_wrong(self):
        for task, key, value in [('invsqrt', 'verified_shots', 3133452),
                                 ('dqi', 'phase_errors', 1), ('dqi', 'value_errors', 1),
                                 ('dfthcsos', 'status', 'FAIL'), ('invsqrt', 'score', float('nan'))]:
            with self.subTest(task=task, key=key), self.assertRaises(ValueError):
                reports = {**self.reports, task: {**self.reports[task], key: value}}
                project(reports, self.hashes, 2)

    def test_reject_replaced_component(self):
        for task in SHOTS:
            with self.subTest(task=task), self.assertRaises(ValueError):
                project(self.reports, {**self.hashes, task: 'f' * 64}, 2)
