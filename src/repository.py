"""Чтение npm-метаданных непосредственно из HTTP-реестра."""

from functools import lru_cache
import json
from urllib.parse import quote
from urllib.request import urlopen

from options import LOCAL_PACKAGE
from versions import select_version


class NpmRepository:
    """Реестр пакетов, из которого читаются манифесты заданных версий."""

    def __init__(self, base_url):
        self.base_url = base_url

    @lru_cache(maxsize=256)
    def metadata(self, name):
        """Получить документ со всеми версиями одного пакета."""
        url = f"{self.base_url}/{quote(name, safe='')}"
        with urlopen(url, timeout=15) as response:
            metadata = json.load(response)
        if not isinstance(metadata, dict):
            raise ValueError(f"{name}: некорректные метаданные")
        return metadata

    def manifest(self, name, selector):
        """Найти манифест по точной версии или тегу."""
        metadata = self.metadata(name)
        versions = metadata.get("versions", {})
        version = metadata.get("dist-tags", {}).get(selector, selector)
        if version not in versions:
            try:
                version = select_version(versions, selector)
            except ValueError as error:
                raise ValueError(f"{name}: {error}") from error
        return version, versions[version].get("dependencies", {})


    def resolve(self, name, selector):
        """Вернуть узел с конкретной версией и его прямые зависимости."""
        version, dependencies = self.manifest(name, selector)
        return (name, version), dependencies


class LocalRepository:
    """Тестовый реестр из JSON-описания графа."""

    def __init__(self, path):
        graph = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(graph, dict) or not all(
            valid_local_entry(name, children)
            for name, children in graph.items()
        ):
            raise ValueError("ожидается JSON-граф с именами из букв A–Z")
        self.graph = graph

    def resolve(self, name, selector):
        """Вернуть локальные рёбра, оставив неописанные узлы листьями."""
        return (name, ""), dict.fromkeys(self.graph.get(name, []), "")


def valid_local_entry(name, children):
    """Проверить имя узла и список имён его зависимостей."""
    return bool(LOCAL_PACKAGE.fullmatch(name) and isinstance(children, list)
                and all(isinstance(item, str) and LOCAL_PACKAGE.fullmatch(item)
                        for item in children))
