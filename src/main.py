"""Визуализатор зависимостей npm, вариант 25."""

from graph import analyze, label
from options import make_parser, parse_args
from repository import LocalRepository, NpmRepository


def load_graph(args):
    """Загрузить нужный реестр и построить граф."""
    if args.test_mode:
        repository = LocalRepository(args.repo_file)
        if args.package not in repository.graph:
            raise ValueError("корневой пакет отсутствует в тестовом реестре")
    else:
        repository = NpmRepository(args.registry)
    return analyze(repository, args.package, args.version, args.max_depth)


def main(argv=None):
    """Вывести найденные узлы и рёбра."""
    cli = make_parser()
    args = parse_args(cli, argv)
    try:
        for node, children in load_graph(args).items():
            print(f"{label(node)}: {', '.join(map(label, children))}")
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
