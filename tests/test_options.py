"""Проверки параметров CLI."""

from pathlib import Path
from subprocess import run
import unittest

ROOT = Path(__file__).resolve().parents[1]


class OptionsTests(unittest.TestCase):
    def test_bad_arguments(self):
        cases = [
            ["--package", "Bad!"],
            ["--package", "express", "--registry", "ftp://example.com"],
            ["--package", "express", "--version", ""],
            ["--package", "express", "--max-depth", "-1"],
            ["--package", "A", "--test-mode", "maybe"],
            ["--package", "A", "--test-mode", "true"],
            ["--package", "A", "--test-mode", "--repo-file", "missing.json"],
        ]
        for args in cases:
            with self.subTest(args=args):
                result = run([ROOT / "run.sh", *args], capture_output=True)
                self.assertEqual(result.returncode, 2)
