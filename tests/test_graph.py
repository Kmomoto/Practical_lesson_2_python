"""Обход графа с циклами и ограничением глубины."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from graph import bfs, reverse_graph
from versions import select_version


class GraphTests(unittest.TestCase):
    def test_cycle_and_depth(self):
        edges = {"A": ["B"], "B": ["C"], "C": ["A"]}
        self.assertEqual(bfs("A", edges.get, 0), {"A": []})
        self.assertEqual(bfs("A", edges.get, 1), {"A": ["B"], "B": []})
        self.assertEqual(bfs("A", edges.get, 4), edges)

    def test_shortest_distance_expands_shared_node(self):
        edges = {"A": ["B", "C"], "B": ["D"], "C": ["E"], "D": ["E"],
                 "E": ["F"]}
        self.assertEqual(list(bfs("A", edges.get, 3)),
                         ["A", "B", "C", "D", "E", "F"])

    def test_version_selection(self):
        versions = ["0.2.0", "0.2.7", "0.3.0", "1.2.0", "1.2.5", "1.3.0"]
        self.assertEqual(select_version(versions, "^0.2.0"), "0.2.7")
        self.assertEqual(select_version(versions, "~1.2"), "1.2.5")
        self.assertEqual(select_version(versions, ">=1.2 <1.3"), "1.2.5")

    def test_reverse_traversal_from_a_shared_dependency(self):
        graph = reverse_graph({"A": ["B", "C"], "B": ["D"], "C": ["D"]})
        self.assertEqual(list(bfs("D", graph.__getitem__, 1)), ["D", "B", "C"])
        self.assertEqual(list(bfs("D", graph.__getitem__, 2)),
                         ["D", "B", "C", "A"])

    def test_d2_uses_stable_safe_ids(self):
        from d2 import render

        parent, child = ("@scope/pkg", "1.0.0"), ("child", "2.0.0")
        text = render({parent: [child], child: []})
        self.assertEqual(text.splitlines(), [
            "direction: right",
            'n0: "@scope/pkg@1.0.0"',
            'n1: "child@2.0.0"',
            "n0 -> n1",
        ])
