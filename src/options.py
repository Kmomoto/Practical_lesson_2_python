"""Параметры командной строки анализатора зависимостей."""

import argparse
from pathlib import Path
import re
from urllib.parse import urlsplit


PUBLIC_REGISTRY = "https://registry.npmjs.org"
PACKAGE = re.compile(r"(?:@[a-z0-9._~-]+/)?[a-z0-9_~-][a-z0-9._~-]*")
LOCAL_PACKAGE = re.compile(r"[A-Z]+")


def boolean(value):
    """Преобразовать true или false в логическое значение."""
    if value not in {"true", "false"}:
        raise argparse.ArgumentTypeError("ожидается true или false")
    return value == "true"


def depth(value):
    """Проверить глубину обхода."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("глубина должна быть целой") from error
    if number < 0:
        raise argparse.ArgumentTypeError("глубина должна быть неотрицательной")
    return number


def registry_url(value):
    """Проверить базовый HTTP(S)-адрес npm-реестра."""
    try:
        url = urlsplit(value)
        valid = url.scheme in {"http", "https"} and url.hostname
        if valid and not (url.query or url.fragment or url.username):
            return value.rstrip("/")
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("ожидается URL реестра (HTTP или HTTPS)")


def make_parser():
    """Описать параметры анализа."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--package", required=True)
    cli.add_argument("--registry", type=registry_url, default=PUBLIC_REGISTRY)
    cli.add_argument("--test-mode", type=boolean, nargs="?", const=True,
                     default=False)
    cli.add_argument("--repo-file", type=Path)
    cli.add_argument("--version", default="latest")
    cli.add_argument("--max-depth", type=depth, default=3)
    cli.add_argument("--reverse", type=boolean, nargs="?", const=True,
                     default=False)
    cli.add_argument("--d2", type=boolean, nargs="?", const=True, default=True)
    return cli


def parse_args(cli, argv):
    """Проверить комбинацию онлайн- и тестовых параметров."""
    args = cli.parse_args(argv)
    pattern = LOCAL_PACKAGE if args.test_mode else PACKAGE
    if not pattern.fullmatch(args.package):
        cli.error("некорректное имя пакета")
    if args.test_mode != bool(args.repo_file):
        cli.error("--repo-file требуется только в режиме --test-mode")
    if args.repo_file and not args.repo_file.is_file():
        cli.error("файл тестового репозитория не найден")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.+-]*", args.version):
        cli.error("некорректная версия или тег")
    return args
