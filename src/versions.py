"""Разрешение распространённых диапазонов версий из npm-манифестов."""

import operator
import re

VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
TERM = re.compile(r"(\^|~|>=|<=|>|<|=)?v?(\d+|[xX*])"
                  r"(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?")
VERSION_COMPONENTS = 3
MINOR_POSITION = 1
COMPARISONS = {
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}


def upper_bound(version, position):
    """Увеличить компонент версии, обнулив компоненты справа."""
    remaining = VERSION_COMPONENTS - position - 1
    return version[:position] + (version[position] + 1,) + (0,) * remaining


def comparison_term(symbol, version, count):
    """Учесть границы строгих и нестрогих сравнений неполных версий."""
    if count < VERSION_COMPONENTS:
        if symbol == ">":
            low = upper_bound(version, count - 1)
            return lambda item: item >= low
        if symbol == "<=":
            high = upper_bound(version, count - 1)
            return lambda item: item < high
    compare = COMPARISONS[symbol]
    return lambda item: compare(item, version)


def parse_version_parts(parts):
    """Вернуть числовой префикс версии и количество заданных компонентов."""
    numbers = []
    for part in parts:
        if not part or not part.isdigit():
            break
        numbers.append(int(part))
    count = len(numbers)
    return tuple(numbers) + (0,) * (VERSION_COMPONENTS - count), count


def parse_term(term):
    """Преобразовать одно ограничение в интервал сравнения."""
    parsed = TERM.fullmatch(term)
    if not parsed:
        raise ValueError(f"неподдерживаемое ограничение версии {term!r}")
    symbol, *parts = parsed.groups()
    version, count = parse_version_parts(parts)
    if not count:
        return lambda _: True
    if symbol == "^":
        first = next((i for i, number in enumerate(version) if number),
                     count - 1)
        high = upper_bound(version, min(first, count - 1))
        return lambda item: version <= item < high
    if symbol == "~":
        high = upper_bound(version, min(count - 1, MINOR_POSITION))
        return lambda item: version <= item < high
    if symbol in COMPARISONS:
        return comparison_term(symbol, version, count)
    if count == VERSION_COMPONENTS:
        return lambda item: item == version
    high = upper_bound(version, count - 1)
    return lambda item: version <= item < high


def parse_range(selector):
    """Сгруппировать условия с учётом альтернатив через ||."""
    groups = []
    for group in selector.split("||"):
        group = re.sub(r"(<=|>=|<|>|=|\^|~)\s+", r"\1", group.strip())
        hyphen = re.fullmatch(r"(\S+)\s+-\s+(\S+)", group)
        if hyphen:
            terms = [">=" + hyphen[1], "<=" + hyphen[2]]
        else:
            terms = group.split()
        groups.append([parse_term(item) for item in terms])
    return groups


def select_version(versions, selector):
    """Выбрать старшую стабильную версию, удовлетворяющую диапазону."""
    groups = parse_range(selector)
    candidates = []
    for name in versions:
        match = VERSION.fullmatch(name)
        if match:
            version = tuple(map(int, match.groups()))
            if any(all(term(version) for term in group) for group in groups):
                candidates.append((version, name))
    if not candidates:
        raise ValueError(f"нет версии, подходящей под {selector!r}")
    return max(candidates)[1]
