"""Тесты выбора npm-манифеста."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from repository import NpmRepository


class RepositoryTests(unittest.TestCase):
    def test_exact_version_and_tag(self):
        metadata = {
            "dist-tags": {"latest": "2.0.0"},
            "versions": {"1.0.0": {"dependencies": {"other": "^1.0.0"}},
                         "2.0.0": {}},
        }
        with patch.object(NpmRepository, "metadata", return_value=metadata):
            repo = NpmRepository("https://example.test")
            self.assertEqual(repo.manifest("pkg", "1.0.0"),
                             ("1.0.0", {"other": "^1.0.0"}))
            self.assertEqual(repo.manifest("pkg", "latest"), ("2.0.0", {}))
            with self.assertRaises(ValueError):
                repo.manifest("pkg", "9.0.0")
