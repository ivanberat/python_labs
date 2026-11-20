import random
import timeit
from collections.abc import Callable
from multiprocessing import TimeoutError, get_context
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort

BenchRow = tuple[str, int, str, float | str]
HEADER = ("task", "n", "impl", "seconds")
SORT_LIMIT = 60
OUTPUT = Path("data/lab07/bench.csv")


def _time_sort(fn: Callable[[list[int]], list[int]], nums: list[int]) -> float:
    """Измеряет один запуск сортировки."""
    return timeit.timeit(lambda: fn(nums), number=1)


def _time_sort_with_limit(
    fn: Callable[[list[int]], list[int]], nums: list[int]
) -> float | str:
    """Останавливает долгую сортировку по истечении лимита."""
    with get_context("spawn").Pool(1) as pool:
        result = pool.apply_async(_time_sort, (fn, nums))
        try:
            return result.get(timeout=SORT_LIMIT)
        except TimeoutError:
            return f"> {SORT_LIMIT}"


def bench_sorts(n: int) -> list[BenchRow]:
    """Замеряет четыре сортировки на одном случайном списке."""
    nums = [random.randrange(-n, n) for _ in range(n)]
    seconds = timeit.timeit(lambda: sorted(nums), number=10) / 10
    rows: list[BenchRow] = [("sort", n, "sorted", seconds)]
    for fn in (bubble_sort, insertion_sort, selection_sort):
        if n >= 100_000:
            seconds = _time_sort_with_limit(fn, nums)
        else:
            seconds = _time_sort(fn, nums)
        rows.append(("sort", n, fn.__name__, seconds))
    return rows


def bench_search() -> list[BenchRow]:
    """Замеряет сортировку и два поиска на одних и тех же 10 000 запросах."""
    n = 100_000
    nums = [random.randrange(2 * n) for _ in range(n)]
    queries = [random.randrange(2 * n) for _ in range(10_000)]
    sort_seconds = timeit.timeit(lambda: sorted(nums), number=10) / 10
    sorted_nums = sorted(nums)

    def run_queries(fn: Callable[[list[int], int], int], data: list[int]) -> None:
        for x in queries:
            fn(data, x)

    linear_seconds = timeit.timeit(lambda: run_queries(linear_search, nums), number=1)
    binary_seconds = timeit.timeit(
        lambda: run_queries(binary_search, sorted_nums), number=10
    ) / 10
    return [
        ("search", n, "sorted", sort_seconds),
        ("search", n, "linear_search", linear_seconds),
        ("search", n, "binary_search", binary_seconds),
    ]


def bench_two_sum(n: int) -> list[BenchRow]:
    """Сравнивает два решения Two Sum, когда нужная пара в конце списка."""
    nums = [random.randint(-n, n) for _ in range(n - 2)]
    nums.extend((n + 1, n + 2))
    target = 2 * n + 3

    brute_seconds = timeit.timeit(lambda: two_sum_brute(nums, target), number=1)
    fast_seconds = timeit.timeit(lambda: two_sum_fast(nums, target), number=10) / 10
    return [
        ("two_sum", n, "two_sum_brute", brute_seconds),
        ("two_sum", n, "two_sum_fast", fast_seconds),
    ]


def main() -> None:
    """Печатает замеры и записывает те же строки в CSV."""
    random.seed(42)
    rows: list[BenchRow] = []
    for n in (1_000, 10_000, 100_000):
        rows.extend(bench_sorts(n))
    rows.extend(bench_search())
    for n in (1_000, 10_000):
        rows.extend(bench_two_sum(n))

    print(f"{'task':<8} {'n':>7}  {'impl':<15} {'seconds':>10}")
    for task, n, impl, seconds in rows:
        value = f"{seconds:.6f}" if isinstance(seconds, float) else seconds
        print(f"{task:<8} {n:>7}  {impl:<15} {value:>10}")
    write_csv(rows, OUTPUT, header=HEADER)
    print(f"CSV: {OUTPUT}")


if __name__ == "__main__":
    main()
