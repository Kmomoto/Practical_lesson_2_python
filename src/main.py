"""Визуализатор зависимостей npm, вариант 25."""

from d2 import render
from graph import analyze, bfs, label, reverse_graph
from options import make_parser, parse_args
from repository import LocalRepository, NpmRepository


def load_graph(args):
    """Загрузить нужный реестр и построить граф."""
    if args.test_mode:
        repository = LocalRepository(args.repo_file)
        if args.reverse:
            graph = reverse_graph(repository.graph)
            if args.package not in graph:
                raise ValueError("пакет отсутствует в тестовом реестре")
            edges = bfs(args.package, graph.__getitem__, args.max_depth)
            return {(node, ""): [(child, "") for child in children]
                    for node, children in edges.items()}
        if args.package not in repository.graph:
            raise ValueError("корневой пакет отсутствует в тестовом реестре")
    else:
        if args.reverse:
            raise ValueError("--reverse поддерживается в тестовом режиме")
        repository = NpmRepository(args.registry)
    return analyze(repository, args.package, args.version, args.max_depth)


def main(argv=None):
    """Вывести найденные узлы и рёбра."""
    cli = make_parser()
    args = parse_args(cli, argv)
    try:
        graph = load_graph(args)
        if args.reverse:
            for node in list(graph)[1:]:
                print(label(node))
            return
        if args.d2:
            print(render(graph))
        else:
            for node, children in graph.items():
                print(f"{label(node)}: {', '.join(map(label, children))}")
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
