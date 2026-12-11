from collections import deque
from typing import TypeVar

T = TypeVar("T")


def stack_push(st: list[T], item: T) -> None:
    """Добавить item на вершину стека; O(1) амортизированно."""
    st.append(item)


def stack_pop(st: list[T]) -> T:
    """Снять вершину; при пустом стеке вызвать IndexError. O(1)."""
    if not st:
        raise IndexError("Нельзя извлечь элемент: стек пуст")
    return st.pop()


def stack_peek(st: list[T]) -> T | None:
    """Посмотреть вершину без удаления; для пустого стека вернуть None. O(1)."""
    return st[-1] if st else None


def stack_is_empty(st: list[T]) -> bool:
    """Проверить пустоту стека за O(1)."""
    return not st


def queue_enqueue(q: deque[T], item: T) -> None:
    """Добавить item в правый конец очереди за O(1)."""
    q.append(item)


def queue_dequeue(q: deque[T]) -> T:
    """Извлечь элемент слева; пустая очередь вызывает IndexError. O(1)."""
    if not q:
        raise IndexError("Нельзя извлечь элемент: очередь пуста")
    return q.popleft()


def queue_peek(q: deque[T]) -> T | None:
    """Посмотреть первый элемент без удаления; для пустой очереди — None. O(1)."""
    return q[0] if q else None


def queue_is_empty(q: deque[T]) -> bool:
    """Проверить пустоту очереди за O(1)."""
    return not q


def is_balanced(s: str) -> bool:
    """Проверить (), [] и {} одним проходом со стеком, игнорируя прочий текст.

    Пустая строка корректна. Время O(len(s)), память O(len(s)) в худшем случае.
    """
    if not isinstance(s, str):
        raise TypeError("Скобочная последовательность должна быть строкой")
    opening: list[str] = []
    pairs = {")": "(", "]": "[", "}": "{"}
    for symbol in s:
        if symbol in "([{":
            stack_push(opening, symbol)
        elif symbol in pairs:
            if stack_is_empty(opening) or stack_pop(opening) != pairs[symbol]:
                return False
    return stack_is_empty(opening)
