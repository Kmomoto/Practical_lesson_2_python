"""Визуализатор зависимостей npm, вариант 25."""

from options import make_parser, parse_args
from repository import NpmRepository


def main(argv=None):
    """Вывести прямые зависимости из манифеста выбранной версии."""
    cli = make_parser()
    args = parse_args(cli, argv)
    if args.test_mode:
        cli.error("на этом этапе используется только HTTP-реестр")
    try:
        repository = NpmRepository(args.registry)
        _, dependencies = repository.manifest(args.package, args.version)
        for name, version in sorted(dependencies.items()):
            print(f"{name} {version}")
    except (OSError, ValueError) as error:
        cli.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
