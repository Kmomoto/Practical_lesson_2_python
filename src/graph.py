"""Итеративный обход зависимостей."""

from collections import deque


def bfs(root, neighbors, depth):
    """Посетить каждый узел один раз, сохраняя рёбра, в том числе циклы."""
    pending = deque([(root, 0)])
    seen = {root}
    graph = {}
    while pending:
        node, distance = pending.popleft()
        children = list(neighbors(node)) if distance < depth else []
        graph[node] = children
        for child in children:
            if child not in seen:
                pending.append((child, distance + 1))
                seen.add(child)
    return graph


def analyze(repository, package, version, depth):
    """Построить направленный граф с конкретными версиями пакетов."""
    root, dependencies = repository.resolve(package, version)
    manifests = {root: dependencies}

    def neighbors(node):
        """Разрешить версии прямых зависимостей текущего узла."""
        for name, selector in sorted(manifests[node].items()):
            child, direct = repository.resolve(name, selector)
            manifests[child] = direct
            yield child

    return bfs(root, neighbors, depth)


def label(node):
    """Отобразить узел графа с версией, если она известна."""
    name, version = node
    return f"{name}@{version}" if version else name


def reverse_graph(graph):
    """Развернуть рёбра графа, включая узлы без родителей."""
    reversed_edges = {node: [] for node in graph}
    for node, children in graph.items():
        for child in children:
            reversed_edges.setdefault(child, []).append(node)
    return reversed_edges
