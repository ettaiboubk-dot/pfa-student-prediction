import runpy
import unittest
from pathlib import Path

gate = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/local_checks.py"))["local_gate"]


class LocalGateTest(unittest.TestCase):
    def test_policy(self):
        image = "pfa-examen-api"
        issue = {"Status": "affected", "Severity": "HIGH"}
        row = {"Type": "debian", "Vulnerabilities": [issue]}
        doc = {"ArtifactType": "container_image", "ArtifactName": image, "Results": [row]}
        self.assertEqual(gate(doc, image), 1)
        for change in [{"Severity": "CRITICAL"}, {"FixedVersion": "2"}, {"Status": "fixed"}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                gate(dict(doc, Results=[dict(row, Vulnerabilities=[dict(issue, **change)])]), image)
        for result in [dict(row, Secrets=[{"Severity": "LOW"}]), dict(row, Type="python-pkg")]:
            with self.assertRaises(ValueError):
                gate(dict(doc, Results=[result]), image)
        with self.assertRaises(ValueError):
            gate(dict(doc, Results=[]), image)


if __name__ == "__main__":
    unittest.main()
