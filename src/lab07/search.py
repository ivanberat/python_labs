def linear_search(nums: list[int], x: int) -> int:
    """Возвращает индекс первого вхождения x или -1."""
    for index, value in enumerate(nums):
        if value == x:
            return index
    return -1

100 1
200 2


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


def two_sum_brute(nums: list[int], target: int) -> tuple[int, int] | None:
    """Перебирает пары индексов i < j и ищет сумму target."""
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return i, j
    return None


def two_sum_fast(nums: list[int], target: int) -> tuple[int, int] | None:
    """Ищет пару индексов за один проход, запоминая пройденные числа."""
    indices: dict[int, int] = {}
    for j, value in enumerate(nums):
        complement = target - value
        if complement in indices:
            return indices[complement], j
        indices[value] = j
    return None
