"""Разрешение распространённых диапазонов версий из npm-манифестов."""

import re

VERSION = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
TERM = re.compile(r"(\^|~|>=|<=|>|<|=)?v?(\d+|[xX*])"
                  r"(?:\.(\d+|[xX*]))?(?:\.(\d+|[xX*]))?")


def upper_bound(version, position):
    """Увеличить компонент версии, обнулив компоненты справа."""
    return version[:position] + (version[position] + 1,) + (0,) * (
        2 - position
    )


def parse_term(term):
    """Преобразовать одно ограничение в интервал сравнения."""
    parsed = TERM.fullmatch(term)
    if not parsed:
        raise ValueError(f"неподдерживаемое ограничение версии {term!r}")
    operator, *parts = parsed.groups()
    count = next((i for i, part in enumerate(parts)
                  if not part or not part.isdigit()), 3)
    version = tuple(int(part) for part in parts[:count]) + (0,) * (3 - count)
    if count == 0:
        return lambda _: True
    if operator == "^":
        first = next((i for i, number in enumerate(version) if number),
                     count - 1)
        high = upper_bound(version, min(first, count - 1))
        return lambda item: version <= item < high
    if operator == "~":
        high = upper_bound(version, min(count - 1, 1))
        return lambda item: version <= item < high
    if operator in {">", ">="}:
        if operator == ">=":
            return lambda item: item >= version
        if count == 3:
            return lambda item: item > version
        low = upper_bound(version, count - 1)
        return lambda item: item >= low
    if operator in {"<", "<="}:
        if operator == "<":
            return lambda item: item < version
        if count == 3:
            return lambda item: item <= version
        high = upper_bound(version, count - 1)
        return lambda item: item < high
    if count == 3:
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
