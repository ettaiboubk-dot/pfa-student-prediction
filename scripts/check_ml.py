"""Run ML tests on generated data without touching deployed model files."""
from pathlib import Path
from random import Random
from shutil import copytree, ignore_patterns
import subprocess
import sys
from tempfile import TemporaryDirectory

from openpyxl import Workbook


def generate(folder):
    folder.mkdir(parents=True)
    rng = Random(2026)
    for stream in ("isic", "ccn", "gee", "civil", "industriel", "ite"):
        book = Workbook()
        sheet = book.active
        sheet.title = "1A"
        sheet.append(["Synthetic CI data"])
        sheet.append([])
        sheet.append([])
        sheet.append([f"column_{i}" for i in range(25)])
        for index in range(50):
            mean = rng.uniform(7, 18)
            marks = [round(min(20, max(0, rng.gauss(mean, 2))), 2) for _ in range(15)]
            first, second = marks[:7], marks[7:]
            sheet.append([f"TEST-{stream}-{index}", "Test", str(index), rng.randrange(9),
                          *first, sum(first)/7, rng.randrange(9), *second, sum(second)/8,
                          sum(marks)/15, sum(x < 10 for x in marks), rng.choice(["Oui", "Non"])])
        book.save(folder / (stream + ".xlsx"))


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as tmp:
        suite = Path(tmp)
        for name in ("src", "tests"):
            copytree(root / name, suite / name, ignore=ignore_patterns("__pycache__", ".env*", "*.db", "*.pyc"))
        generate(suite / "data/raw")
        subprocess.run([sys.executable, "-m", "pytest", "-q", "tests/test_ml.py",
                        "--junitxml=" + str(root / "results.xml")], cwd=suite, check=True)
