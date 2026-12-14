"""Визуализатор зависимостей npm, вариант 25."""

from options import make_parser, parse_args


def main(argv=None):
    """Вывести проверенную пользовательскую конфигурацию."""
    args = parse_args(make_parser(), argv)
    options = vars(args).copy()
    options.pop("registry" if args.test_mode else "repo_file")
    for key, value in options.items():
        print(f"{key}={value}")


if __name__ == "__main__":
    main()
