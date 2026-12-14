# Практическая работа № 2

Вариант 25. Python 3.10 или новее.

## Этапы сдачи

- Этап 1 — [параметры запуска][stage1].
- Этап 2 — [прямые зависимости из npm][stage2].
- Этап 3 — [построение графа и ограничение глубины][stage3].
- Этап 4 — [обратные зависимости][stage4].
- Этап 5 — [вывод D2 и сравнение с npm][stage5].

[stage1]: https://github.com/Kmomoto/Practical_lesson_2_python/commit/f25f571
[stage2]: https://github.com/Kmomoto/Practical_lesson_2_python/commit/6021150
[stage3]: https://github.com/Kmomoto/Practical_lesson_2_python/commit/cc0a8c7
[stage4]: https://github.com/Kmomoto/Practical_lesson_2_python/commit/6bc0f6f
[stage5]: https://github.com/Kmomoto/Practical_lesson_2_python/commit/8c0afc3

## Интерфейс

- `--package` — имя пакета. В тестовом режиме только буквы A–Z.
- `--registry` — URL реестра, по умолчанию публичный реестр npm.
- `--version` — точная версия или тег, по умолчанию `latest`.
- `--test-mode true` и `--repo-file` — локальный JSON-репозиторий.
- `--max-depth` — глубина BFS, по умолчанию 3, 0 оставляет корень.

```sh
./run.sh --package express --version 4.21.2 --max-depth 2
make test
```

Структура соответствует практической № 1: `src/`, `tests/`,
`run.sh`, `Makefile` и `README.md`. Сборка не требуется.

## Обход

Используется BFS с очередью. Нумерация глубины начинается с нуля.
Узел определяется именем и версией, посещается один раз. Обратные
рёбра циклов сохраняются, но очередь повторно узел не обходит.

```sh
./run.sh --package A --test-mode --repo-file examples/graph-cycle.json
```

Локальный файл задаёт отображение вроде `{"A":["B"], "B":["A"]}`.
В HTTP-режиме прямые зависимости берутся из поля `dependencies`
конкретного манифеста. Поддерживаются точные версии, теги и обычные
диапазоны стабильных версий. Сложные спецификации (Git, алиасы и
диапазоны prerelease) требуют дополнительной поддержки.

## Обратные зависимости

Флаг `--reverse` в тестовом режиме разворачивает рёбра всего локального
реестра и обходит их тем же BFS. Сам корень не включается в список.
Публичный npm-реестр не предоставляет индекс обратных рёбер.

```sh
./run.sh --package D --test-mode --repo-file examples/graph-diamond.json \
  --max-depth 2 --reverse
```

## Диаграммы D2

По умолчанию программа выводит D2 в stdout. `--d2 false` показывает
список смежности, а `--reverse` выводит имена обратных зависимостей.

```sh
mkdir -p build
./run.sh --package is-odd --version 3.0.1 > build/is-odd.d2
./run.sh --package once --version 1.4.0 > build/once.d2
./run.sh --package strip-ansi --version 6.0.1 > build/strip-ansi.d2
d2 build/is-odd.d2 build/is-odd.svg
d2 build/once.d2 build/once.svg
d2 build/strip-ansi.d2 build/strip-ansi.svg
```

D2 нужен только для отрисовки. Для сбора метаданных достаточно Python.

## Сравнение с npm

Для каждого примера пакет указан точной версией. Выполнены
`npm install --ignore-scripts --save-exact ИМЯ@ВЕРСИЯ`
в отдельном временном проекте и `npm ls --all --json`.
Ребро и версии полностью совпали во всех трёх примерах:

| Пакет | Зависимость |
| --- | --- |
| is-odd@3.0.1 | is-number@6.0.0 |
| once@1.4.0 | wrappy@1.0.2 |
| strip-ansi@6.0.1 | ansi-regex@5.0.1 |

Для более сложных деревьев npm учитывает lock-файл, размещение
узлов, optionalDependencies и peerDependencies. Здесь граф
показывает зависимости из реестра без имитации установки npm.
