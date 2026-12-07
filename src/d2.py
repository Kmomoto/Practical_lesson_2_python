"""Экспорт направленного графа на языке диаграмм D2."""

import json

from graph import label


def render(graph):
    """Объявить узлы отдельно и использовать безопасные ID для рёбер."""
    identifiers = {node: f"n{i}" for i, node in enumerate(graph)}
    lines = ["direction: right"]
    for node, name in identifiers.items():
        lines.append(f"{name}: {json.dumps(label(node), ensure_ascii=False)}")
    for node, children in graph.items():
        for child in children:
            lines.append(f"{identifiers[node]} -> {identifiers[child]}")
    return "\n".join(lines)
