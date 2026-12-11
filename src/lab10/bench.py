import argparse
import statistics
import sys
import timeit
from collections import deque
from collections.abc import Sequence
from pathlib import Path
from typing import Any, TypeAlias

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend

BenchmarkRow: TypeAlias = tuple[str, int, float, float, float]
DEFAULT_SIZES = (10_000, 100_000)
OUTPUT_PATH = Path("data/lab10/bench.csv")
HEADER = ("operation", "n", "list_seconds", "deque_or_ll_seconds", "speedup")


def _positive_integer(value: int) -> None:
    """Проверить положительное целое, запретив bool; иначе вызвать ValueError."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError("n и число повторов должны быть положительными целыми")


def bench_queue(n: int, repeat: int = 3) -> tuple[float, float]:
    """Измерить n удалений list.pop(0)/deque.popleft, вернуть медианы в секундах.

    Каждая попытка создаёт полную очередь в setup, до запуска таймера.
    Создание и освобождение контейнеров не входят в измеряемый интервал.
    """
    _positive_integer(n)
    _positive_integer(repeat)
    list_timer = timeit.Timer(
        "values.pop(0)", setup="values = list(range(n))", globals={"n": n}
    )
    deque_timer = timeit.Timer(
        "values.popleft()",
        setup="values = deque(range(n))",
        globals={"n": n, "deque": deque},
    )
    return (
        statistics.median(list_timer.repeat(repeat=repeat, number=n)),
        statistics.median(deque_timer.repeat(repeat=repeat, number=n)),
    )


def bench_insert(n: int, repeat: int = 3) -> tuple[float, float]:
    """Измерить n вставок в начало list/цепочки, вернуть медианы в секундах.

    Каждая попытка начинается с пустой структуры. Включено создание новых
    узлов, но не удаление готовой цепочки после завершения таймера.
    """
    _positive_integer(n)
    _positive_integer(repeat)
    list_timer = timeit.Timer("values.insert(0, 0)", setup="values = []")
    linked_timer = timeit.Timer(
        "head = ll_prepend(head, 0)",
        setup="head = None",
        globals={"ll_prepend": ll_prepend},
    )
    return (
        statistics.median(list_timer.repeat(repeat=repeat, number=n)),
        statistics.median(linked_timer.repeat(repeat=repeat, number=n)),
    )


def run_benchmarks(
    sizes: Sequence[int] = DEFAULT_SIZES, repeat: int = 3
) -> list[BenchmarkRow]:
    """Собрать queue/prepend для каждого n; speedup = list / deque_or_ll."""
    _positive_integer(repeat)
    if not sizes:
        raise ValueError("Нужен хотя бы один размер n")
    for n in sizes:
        _positive_integer(n)
    rows: list[BenchmarkRow] = []
    for n in sizes:
        for operation, measure in (("queue", bench_queue), ("prepend", bench_insert)):
            list_time, other_time = measure(n, repeat)
            if other_time <= 0:
                raise ValueError("Измеренный интервал равен нулю; увеличьте n")
            rows.append((operation, n, list_time, other_time, list_time / other_time))
    return rows


def main(argv: Sequence[str] | None = None) -> int:
    """Вывести таблицу и сохранить CSV; ошибки аргументов — 2, записи — 1."""
    parser = argparse.ArgumentParser(description="Бенчмарки структур данных ЛР10")
    parser.add_argument("--sizes", nargs="+", type=int, default=DEFAULT_SIZES)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--out", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args(argv)
    if args.repeat <= 0 or any(n <= 0 for n in args.sizes):
        parser.error("--sizes и --repeat должны быть положительными")
    try:
        rows = run_benchmarks(args.sizes, args.repeat)
        csv_rows: list[tuple[Any, ...] | list[Any]] = [tuple(row) for row in rows]
        write_csv(csv_rows, args.out, header=HEADER)
    except (OSError, ValueError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    print(
        f"{'Операция':<12} {'n':>8} {'list, с':>12} {'deque/ll, с':>12} {'list / другая':>14}"
    )
    for operation, n, list_time, other_time, ratio in rows:
        print(
            f"{operation:<12} {n:>8} {list_time:>12.6f} {other_time:>12.6f} {ratio:>13.2f}x"
        )
    print(f"CSV: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
