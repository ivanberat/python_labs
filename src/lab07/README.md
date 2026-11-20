# Лабораторная работа №7

### Зотин Иван Дмитриевич

### БИВТ-26-6-2

---

## Задание A. Поиск (`search.py`)

### `linear_search`

Проверяет элементы по порядку и останавливается при первом совпадении. Если число отсутствует, возвращает `-1`.

*Сложность — `O(n)` в худшем случае.*

```python
def linear_search(nums: list[int], x: int) -> int:
    """Возвращает индекс первого вхождения x или -1."""
    for index, value in enumerate(nums):
        if value == x:
            return index
    return -1
```

### `binary_search`

Сравнивает `x` с серединой текущего диапазона. Порядок элементов позволяет отбросить половину диапазона на каждом шаге. Возвращает индекс любого вхождения или `-1`, когда диапазон закончился.

*Сложность — `O(log n)` в худшем случае.*

```python
def binary_search(sorted_nums: list[int], x: int) -> int:
    """Возвращает индекс любого вхождения x или -1.

    Список должен быть отсортирован по возрастанию.
    На неотсортированном списке результат не определён.
    """
    lo = 0
    hi = len(sorted_nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_nums[mid] == x:
            return mid
        if sorted_nums[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

### `two_sum_brute`

Проверяет пары индексов `i < j` и возвращает первую пару с суммой `target`. Если такой пары нет, возвращает `None`.

*Сложность — `O(n²)` в худшем случае.*

```python
def two_sum_brute(nums: list[int], target: int) -> tuple[int, int] | None:
    """Перебирает пары индексов i < j и ищет сумму target."""
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return i, j
    return None
```

### `two_sum_fast`

Хранит в словаре числа, которые уже встретились, и их индексы. Для текущего числа ищет `target - value`. Добавляет текущий индекс после проверки, поэтому в ответе всегда два разных индекса.

*Сложность — `O(n)` в среднем.*

```python
def two_sum_fast(nums: list[int], target: int) -> tuple[int, int] | None:
    """Ищет пару индексов за один проход, запоминая пройденные числа."""
    indices: dict[int, int] = {}
    for j, value in enumerate(nums):
        complement = target - value
        if complement in indices:
            return indices[complement], j
        indices[value] = j
    return None
```

---

## Задание B. Сортировки (`sorting.py`)

Все три функции сортируют копию списка по возрастанию. Для пустого списка и списка из одного элемента возвращается такая же копия.

### `bubble_sort`

За один проход сравнивает соседние элементы и переносит наибольший из оставшихся в конец. Граница следующего прохода сдвигается влево.

*Сложность — `O(n²)`.*

```python
def bubble_sort(nums: list[int]) -> list[int]:
    """Сортирует копию списка обменами соседних элементов."""
    result = nums.copy()
    for end in range(len(result) - 1, 0, -1):
        for i in range(end):
            if result[i] > result[i + 1]:
                result[i], result[i + 1] = result[i + 1], result[i]
    return result
```

### `insertion_sort`

Берёт очередной элемент, сдвигает вправо все большие числа в отсортированной части списка и вставляет элемент на освободившееся место.

*Сложность — `O(n²)` в худшем случае, `O(n)` для отсортированного списка.*

```python
def insertion_sort(nums: list[int]) -> list[int]:
    """Сортирует копию списка вставками в отсортированную часть."""
    result = nums.copy()
    for i in range(1, len(result)):
        value = result[i]
        j = i - 1
        while j >= 0 and result[j] > value:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = value
    return result
```

### `selection_sort`

Для каждой позиции ищет минимум в оставшейся части списка и меняет его местами с элементом на этой позиции.

*Сложность — `O(n²)`.*

```python
def selection_sort(nums: list[int]) -> list[int]:
    """Сортирует копию списка, выбирая минимум оставшейся части."""
    result = nums.copy()
    for i in range(len(result) - 1):
        smallest = i
        for j in range(i + 1, len(result)):
            if result[j] < result[smallest]:
                smallest = j
        result[i], result[smallest] = result[smallest], result[i]
    return result
```

---

## Задание C. Проверка против эталона (`check.py`)

### Импорты и тестовые данные

`random` генерирует входные данные, а `combinations` перебирает пары для проверки, существует ли решение Two Sum. В константах перечислены отдельные случаи с пустыми списками, повторами и отсутствующими ответами.

```python
import random
from collections.abc import Callable
from itertools import combinations

from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort

TRIALS = 100
SORT_CASES = ([], [7], [-2, 0, 3], [3, 1, -2], [2, -1, 2, 0])
SEARCH_CASES = ([], [7], [4, -2], [4, -2, 4, 1])
TWO_SUM_CASES = (
    ([], 0),
    ([2], 4),
    ([2, 2], 4),
    ([2, 7, 11, 15], 9),
    ([-3, -2, 1], -5),
    ([1, 2, 3, 4], 5),
    ([1, 2], 10),
)


def _random_list() -> list[int]:
    """Генерирует список длиной до 50 с числами от -100 до 100."""
    return [random.randint(-100, 100) for _ in range(random.randint(0, 50))]
```

### `check_sorting`

Проверяет каждую сортировку на 100 случайных списках и 5 отдельных примерах. Сравнивает ответ со `sorted` и проверяет, что функция вернула копию, сохранив исходный список.

```python
def check_sorting(fn: Callable[[list[int]], list[int]], trials: int = TRIALS) -> None:
    """Сравнивает сортировку с sorted и проверяет исходный список."""
    cases = [nums.copy() for nums in SORT_CASES]
    cases.extend(_random_list() for _ in range(trials))
    for nums in cases:
        original = nums.copy()
        result = fn(nums)
        assert nums == original, f"{fn.__name__} изменила список {original}: {nums}"
        assert result is not nums, f"{fn.__name__} вернула исходный список {original}"
        expected = sorted(original)
        assert result == expected, f"{fn.__name__} на {original}: {result}, ожидалось {expected}"
```

### `check_search`

Сверяет линейный поиск с `list.index`. Для бинарного поиска проверяет, что найденный индекс указывает на нужное число в отсортированном списке, или что при отсутствии числа вернулось `-1`.

```python
def check_search() -> None:
    """Сверяет оба поиска с list.index, учитывая повторяющиеся значения."""
    cases = list(SEARCH_CASES)
    cases.extend(_random_list() for _ in range(TRIALS))
    for nums in cases:
        sorted_nums = sorted(nums)
        targets = [random.randint(-100, 100), 101]
        if sorted_nums:
            targets.extend((sorted_nums[0], sorted_nums[-1], random.choice(nums)))

        for x in targets:
            try:
                expected = nums.index(x)
            except ValueError:
                expected = -1

            linear_index = linear_search(nums, x)
            binary_index = binary_search(sorted_nums, x)
            assert linear_index == expected, (
                f"linear_search({nums}, {x}): {linear_index}, ожидалось {expected}"
            )
            message = f"binary_search({sorted_nums}, {x}): {binary_index}"
            if expected == -1:
                assert binary_index == -1, message
            else:
                assert 0 <= binary_index < len(sorted_nums), message
                assert sorted_nums[binary_index] == x, message
```

### `check_two_sum`

Сверяет обе реализации с перебором пар. Если решение есть, проверяет порядок индексов и сумму чисел по этим индексам.

```python
def check_two_sum(trials: int = TRIALS) -> None:
    """Проверяет существование решения и корректность индексов обеих пар."""
    cases = list(TWO_SUM_CASES)
    for _ in range(trials):
        cases.append((_random_list(), random.randint(-200, 200)))

    for nums, target in cases:
        brute = two_sum_brute(nums, target)
        fast = two_sum_fast(nums, target)
        case = f"nums={nums}, target={target}"
        exists = any(a + b == target for a, b in combinations(nums, 2))
        assert (brute is not None) == (fast is not None) == exists, (
            f"{case}: brute={brute}, fast={fast}, есть решение: {exists}"
        )
        for pair in (brute, fast):
            if pair is not None:
                i, j = pair
                assert 0 <= i < j < len(nums), f"{case}: неверные индексы {pair}"
                assert nums[i] + nums[j] == target, f"{case}: неверная сумма для {pair}"
```

### `main`

Запускает проверки с фиксированным `random.seed(42)` и выводит количество проверенных наборов данных.

```python
def main() -> None:
    """Запускает все проверки и печатает число проверенных наборов."""
    random.seed(42)
    sorting_functions = (bubble_sort, insertion_sort, selection_sort)
    for fn in sorting_functions:
        check_sorting(fn, trials=TRIALS)
    check_search()
    check_two_sum(trials=TRIALS)

    total = len(sorting_functions) * (TRIALS + len(SORT_CASES))
    total += TRIALS + len(SEARCH_CASES)
    total += TRIALS + len(TWO_SUM_CASES)
    print(f"OK: {total} проверок")
```

*Запуск из корня репозитория*

```bash
python3 -m src.lab07.check
```

*Результат проверки*

![Результат check.py в терминале](../../images/lab07/img01.png)

---

## Задание D. Бенчмарк (`bench.py`)

### Импорты и настройки

`timeit` измеряет время выполнения. `write_csv` из ЛР4 сохраняет результаты. `multiprocessing` позволяет остановить ручную сортировку на 100 000 элементов по истечении 60 секунд.

```python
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
```

### Замер одной сортировки

Для больших списков замер ручной сортировки выполняется в отдельном процессе. Если время вышло, в таблицу попадает `> 60`.

```python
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
```

### `bench_sorts`

Сравнивает три ручные сортировки со встроенной `sorted` на одинаковых списках из 1 000, 10 000 и 100 000 чисел.

```python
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
```

### `bench_search`

Запускает оба поиска на одних и тех же 10 000 запросах к списку из 100 000 чисел. Подготовка отсортированного списка для бинарного поиска замеряется отдельно.

```python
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
```

### `bench_two_sum`

Сравнивает два решения на списках из 1 000 и 10 000 элементов. Нужную сумму образуют только два последних числа, поэтому перебор доходит до последней пары.

```python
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
```

### `main`

Собирает все замеры, печатает их в терминале и записывает в CSV.

```python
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
```

*Запуск из корня репозитория*

```bash
python3 -m src.lab07.bench
```

*Вывод в терминал*

![Результат bench.py в терминале](../../images/lab07/img02.png)

*Результаты в файле [`bench.csv`](../../data/lab07/bench.csv)*

Время приведено в секундах с округлением до шести знаков.

```csv
task,n,impl,seconds
sort,1000,sorted,0.000057
sort,1000,bubble_sort,0.030183
sort,1000,insertion_sort,0.017759
sort,1000,selection_sort,0.052531
sort,10000,sorted,0.000912
sort,10000,bubble_sort,3.529849
sort,10000,insertion_sort,1.851804
sort,10000,selection_sort,1.501216
sort,100000,sorted,0.011090
sort,100000,bubble_sort,> 60
sort,100000,insertion_sort,> 60
sort,100000,selection_sort,> 60
search,100000,sorted,0.011062
search,100000,linear_search,24.195993
search,100000,binary_search,0.021857
two_sum,1000,two_sum_brute,0.020167
two_sum,1000,two_sum_fast,0.000084
two_sum,10000,two_sum_brute,2.001341
two_sum,10000,two_sum_fast,0.000992
```

---

## Выводы

### 1. Пузырьковая сортировка и `sorted`

На случайных данных пузырёк выполняет порядка `n²` операций. Увеличение списка в 10 раз даёт примерно в 100 раз больше работы. В замере от 1 000 до 10 000 элементов время выросло в 116,9 раза. Для `sorted` оценка `O(n log n)` даёт рост примерно в 12–13 раз при таком увеличении списка. В замерах вышло 16,1 и 12,2 раза.

### 2. Окупаемость бинарного поиска

Бинарный поиск использует порядок элементов. Сравнение с серединой позволяет исключить половину диапазона, если список заранее отсортирован. На 10 000 запросах линейный поиск занял 24,196 с, бинарный — 0,022 с, а сортировка для него — 0,011 с. По среднему времени этих запросов сортировка окупилась бы примерно с 5 запросов к одному списку.

### 3. Результат `check.py`

Программа вывела `OK: 526 проверок`. Это 315 наборов для сортировок, 104 списка для поиска и 107 наборов для Two Sum. Расхождений с эталоном не обнаружено.
