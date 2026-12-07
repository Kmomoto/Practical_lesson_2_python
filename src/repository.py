"""Чтение npm-метаданных непосредственно из HTTP-реестра."""

from functools import lru_cache
import json
from urllib.parse import quote
from urllib.request import urlopen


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
            raise ValueError(f"{name}: версия {selector!r} не найдена")
        return version, versions[version].get("dependencies", {})
