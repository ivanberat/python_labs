from __future__ import annotations

from typing import Any


class Node:
    """Узел со значением value и ссылкой next; единственный метод — конструктор."""

    def __init__(self, value: Any, next: Node | None = None) -> None:
        """Создать узел, связанный с next или завершающий цепочку."""
        self.value: Any = value
        self.next: Node | None = next


def ll_from_list(values: list[Any]) -> Node | None:
    """Собрать цепочку за O(n), сохранив порядок; пустой list даёт None."""
    head: Node | None = None
    tail: Node | None = None
    for value in values:
        node = Node(value)
        if tail is None:
            head = node
        else:
            tail.next = node
        tail = node
    return head


def ll_to_list(head: Node | None) -> list[Any]:
    """Собрать новый list из значений узлов за O(n), не меняя цепочку."""
    values: list[Any] = []
    current = head
    while current is not None:
        values.append(current.value)
        current = current.next
    return values


def ll_length(head: Node | None) -> int:
    """Посчитать узлы проходом от головы за O(n)."""
    length = 0
    current = head
    while current is not None:
        length += 1
        current = current.next
    return length


def ll_prepend(head: Node | None, value: Any) -> Node:
    """Добавить новый первый узел за O(1) и вернуть новую голову."""
    return Node(value, head)


def ll_append(head: Node | None, value: Any) -> Node:
    """Добавить узел в конец за O(n); для пустой цепочки вернуть новый узел."""
    node = Node(value)
    if head is None:
        return node
    tail = head
    while tail.next is not None:
        tail = tail.next
    tail.next = node
    return head


def ll_insert(head: Node | None, idx: int, value: Any) -> Node:
    """Вставить узел по индексу 0..length; вне диапазона вызвать IndexError.

    Нецелый индекс, включая bool, вызывает TypeError. При ошибке цепочка
    сохраняется. Вставка в начало O(1), в остальные позиции — O(n).
    """
    if isinstance(idx, bool) or not isinstance(idx, int):
        raise TypeError("Индекс должен быть целым числом, не bool")
    if idx < 0:
        raise IndexError("Индекс вставки вне диапазона 0..length")
    if idx == 0:
        return ll_prepend(head, value)
    if head is None:
        raise IndexError("Индекс вставки вне диапазона 0..length")
    previous: Node | None = head
    for _ in range(idx - 1):
        if previous is None:
            raise IndexError("Индекс вставки вне диапазона 0..length")
        previous = previous.next
    if previous is None:
        raise IndexError("Индекс вставки вне диапазона 0..length")
    previous.next = Node(value, previous.next)
    return head


def ll_remove(head: Node | None, value: Any) -> Node | None:
    """Удалить первое совпадение за O(n); если значения нет — ValueError."""
    if head is None:
        raise ValueError(f"Значение не найдено: {value!r}")
    if head.value == value:
        return head.next
    previous = head
    while previous.next is not None:
        if previous.next.value == value:
            previous.next = previous.next.next
            return head
        previous = previous.next
    raise ValueError(f"Значение не найдено: {value!r}")


def ll_reverse(head: Node | None) -> Node | None:
    """Развернуть ссылки на месте: O(n) времени, O(1) дополнительной памяти."""
    prev: Node | None = None
    cur = head
    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def ll_repr(head: Node | None) -> str:
    """Вернуть [1] -> [2] -> None или None для пустого списка; O(n) узлов."""
    parts: list[str] = []
    current = head
    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next
    parts.append("None")
    return " -> ".join(parts)
