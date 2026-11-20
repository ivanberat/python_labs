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


if __name__ == "__main__":
    main()
