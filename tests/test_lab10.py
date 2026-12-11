"""Проверки структур, граничных случаев, бенчмарков и экспорта через ЛР4."""

import csv
import io
import itertools
import random
import subprocess
import sys
import tempfile
import unittest
from collections import deque
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from src.lab10 import bench
from src.lab10.linked_list import (
    Node,
    ll_append,
    ll_from_list,
    ll_insert,
    ll_length,
    ll_prepend,
    ll_remove,
    ll_repr,
    ll_reverse,
    ll_to_list,
)
from src.lab10.structures import (
    is_balanced,
    queue_dequeue,
    queue_enqueue,
    queue_is_empty,
    queue_peek,
    stack_is_empty,
    stack_peek,
    stack_pop,
    stack_push,
)

ROOT = Path(__file__).resolve().parents[1]


class StructureTests(unittest.TestCase):
    """Стек LIFO, очередь FIFO и скобки."""

    def test_stack_order_mutation_and_peek(self) -> None:
        st = []
        self.assertTrue(stack_is_empty(st))
        for value in (10, 20, 30):
            self.assertIsNone(stack_push(st, value))
        self.assertEqual(stack_peek(st), 30)
        self.assertEqual(st, [10, 20, 30])
        self.assertEqual([stack_pop(st) for _ in range(3)], [30, 20, 10])
        self.assertTrue(stack_is_empty(st))

    def test_queue_order_mutation_and_peek(self) -> None:
        q = deque()
        self.assertTrue(queue_is_empty(q))
        for value in (10, 20, 30):
            self.assertIsNone(queue_enqueue(q, value))
        self.assertEqual(queue_peek(q), 10)
        self.assertEqual(list(q), [10, 20, 30])
        self.assertEqual([queue_dequeue(q) for _ in range(3)], [10, 20, 30])
        self.assertTrue(queue_is_empty(q))

    def test_empty_structures(self) -> None:
        self.assertIsNone(stack_peek([]))
        self.assertIsNone(queue_peek(deque()))
        with self.assertRaisesRegex(IndexError, "стек пуст"):
            stack_pop([])
        with self.assertRaisesRegex(IndexError, "очередь пуста"):
            queue_dequeue(deque())

    def test_none_and_mutable_values_preserve_identity(self) -> None:
        value = {"x": [1]}
        st = []
        q = deque()
        for item in (None, value):
            stack_push(st, item)
            queue_enqueue(q, item)
        self.assertIs(stack_pop(st), value)
        self.assertIsNone(stack_pop(st))
        self.assertIsNone(queue_dequeue(q))
        self.assertIs(queue_dequeue(q), value)

    def test_balanced_required_and_text_cases(self) -> None:
        cases = {
            "([]{})": True,
            "([)]": False,
            "((": False,
            "": True,
            "abc": True,
            "a[1] + (b * {c})": True,
            ")": False,
            "()[]{}": True,
            "{[()]}": True,
            "(()))": False,
            "((())": False,
            "[}": False,
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(is_balanced(value), expected)

    def test_balanced_exhaustive_against_reduction_oracle(self) -> None:
        for length in range(6):
            for symbols in itertools.product("()[]", repeat=length):
                text = "".join(symbols)
                reduced = text
                while True:
                    newer = reduced.replace("()", "").replace("[]", "")
                    if newer == reduced:
                        break
                    reduced = newer
                self.assertEqual(is_balanced(text), reduced == "", text)

    def test_balanced_deep_without_recursion(self) -> None:
        self.assertTrue(is_balanced("(" * 10_000 + ")" * 10_000))
        self.assertFalse(is_balanced("(" * 10_000))

    def test_balanced_rejects_non_text(self) -> None:
        for value in (None, 42, ["(", ")"]):
            with self.subTest(value=value), self.assertRaises(TypeError):
                is_balanced(value)


class LinkedListTests(unittest.TestCase):
    """Содержимое цепочки, её голова, идентичность узлов и ошибки."""

    def test_node_is_only_a_record(self) -> None:
        tail = Node("B")
        head = Node("A", tail)
        self.assertEqual(vars(head), {"value": "A", "next": tail})
        self.assertIsNone(tail.next)
        methods = [name for name, value in vars(Node).items() if callable(value)]
        self.assertEqual(methods, ["__init__"])

    def test_empty_list(self) -> None:
        self.assertIsNone(ll_from_list([]))
        self.assertEqual(ll_to_list(None), [])
        self.assertEqual(ll_length(None), 0)
        self.assertEqual(ll_repr(None), "None")
        self.assertIsNone(ll_reverse(None))

    def test_roundtrip_order_and_independent_container(self) -> None:
        values = [1, "два", None, {"x": 3}]
        head = ll_from_list(values)
        self.assertEqual(ll_to_list(head), values)
        self.assertEqual(ll_length(head), 4)
        values.append(5)
        result = ll_to_list(head)
        result.append(6)
        self.assertEqual(ll_length(head), 4)

    def test_prepend_and_append_head_rules(self) -> None:
        head = ll_prepend(None, 2)
        old = head
        head = ll_prepend(head, 1)
        self.assertIs(head.next, old)
        self.assertIs(ll_append(head, 3), head)
        self.assertEqual(ll_to_list(head), [1, 2, 3])
        self.assertEqual(ll_to_list(ll_append(None, 0)), [0])

    def test_insert_every_valid_index(self) -> None:
        for initial in ([], [1], [1, 2, 3]):
            for index in range(len(initial) + 1):
                with self.subTest(initial=initial, index=index):
                    expected = initial.copy()
                    expected.insert(index, 9)
                    head = ll_insert(ll_from_list(initial), index, 9)
                    self.assertEqual(ll_to_list(head), expected)

    def test_invalid_insert_preserves_links(self) -> None:
        for values in ([], [1], [1, 2, 3]):
            for index in (-1, len(values) + 1, 100):
                head = ll_from_list(values)
                with (
                    self.subTest(values=values, index=index),
                    self.assertRaises(IndexError),
                ):
                    ll_insert(head, index, 9)
                self.assertEqual(ll_to_list(head), values)
        for index in (True, False, 1.5, "1", None):
            with self.subTest(index=index), self.assertRaises(TypeError):
                ll_insert(ll_from_list([1, 2]), index, 9)

    def test_remove_head_middle_tail_and_first_duplicate(self) -> None:
        for values, target, expected in (
            ([1], 1, []),
            ([1, 2, 3], 1, [2, 3]),
            ([1, 2, 3], 2, [1, 3]),
            ([1, 2, 3], 3, [1, 2]),
            ([1, 2, 1], 1, [2, 1]),
            ([None, 1], None, [1]),
        ):
            with self.subTest(values=values, target=target):
                self.assertEqual(
                    ll_to_list(ll_remove(ll_from_list(values), target)), expected
                )

    def test_missing_remove_preserves_list(self) -> None:
        for values in ([], [1, 2, 3]):
            head = ll_from_list(values)
            with self.assertRaisesRegex(ValueError, "Значение не найдено"):
                ll_remove(head, 99)
            self.assertEqual(ll_to_list(head), values)

    def test_reverse_preserves_node_identity_and_values(self) -> None:
        head = ll_from_list([1, 2, 3, 4])
        nodes = []
        current = head
        while current is not None:
            nodes.append(current)
            current = current.next
        reversed_head = ll_reverse(head)
        current = reversed_head
        for node in reversed(nodes):
            self.assertIs(current, node)
            current = current.next
        self.assertIsNone(current)
        self.assertEqual(ll_to_list(reversed_head), [4, 3, 2, 1])
        self.assertIs(ll_reverse(reversed_head), head)
        self.assertEqual([node.value for node in nodes], [1, 2, 3, 4])

    def test_singleton_reverse(self) -> None:
        head = Node(1)
        self.assertIs(ll_reverse(head), head)
        self.assertIsNone(head.next)

    def test_long_list_without_recursion(self) -> None:
        values = list(range(5_000))
        head = ll_from_list(values)
        self.assertEqual(ll_length(head), len(values))
        self.assertEqual(ll_to_list(ll_reverse(head)), values[::-1])

    def test_repr(self) -> None:
        self.assertEqual(ll_repr(ll_from_list([1, 2, 3])), "[1] -> [2] -> [3] -> None")
        self.assertEqual(ll_repr(ll_from_list(["А"])), "[А] -> None")

    def test_random_operations_match_builtin_list(self) -> None:
        rng = random.Random(1010)
        expected = []
        head = None
        for _ in range(400):
            operation = rng.choice(("prepend", "append", "insert", "remove", "reverse"))
            value = rng.randrange(10)
            if operation == "prepend":
                expected.insert(0, value)
                head = ll_prepend(head, value)
            elif operation == "append":
                expected.append(value)
                head = ll_append(head, value)
            elif operation == "insert":
                index = rng.randrange(len(expected) + 1)
                expected.insert(index, value)
                head = ll_insert(head, index, value)
            elif operation == "remove":
                if value in expected:
                    expected.remove(value)
                    head = ll_remove(head, value)
                else:
                    with self.assertRaises(ValueError):
                        ll_remove(head, value)
            else:
                expected.reverse()
                head = ll_reverse(head)
            self.assertEqual(ll_to_list(head), expected)
            self.assertEqual(ll_length(head), len(expected))


class BenchmarkTests(unittest.TestCase):
    """Малые реальные измерения, параметры CLI и совместимость CSV с ЛР4."""

    def test_repeated_measurements_recreate_structures(self) -> None:
        for measure in (bench.bench_queue, bench.bench_insert):
            result = measure(30, repeat=4)
            self.assertEqual(len(result), 2)
            self.assertTrue(
                all(isinstance(value, float) and value > 0 for value in result)
            )

    def test_invalid_sizes_and_repeat(self) -> None:
        for measure in (bench.bench_queue, bench.bench_insert):
            for value in (0, -1, True, 1.5, "10", None):
                with (
                    self.subTest(measure=measure.__name__, n=value),
                    self.assertRaises(ValueError),
                ):
                    measure(value)
                with (
                    self.subTest(measure=measure.__name__, repeat=value),
                    self.assertRaises(ValueError),
                ):
                    measure(10, value)
        with self.assertRaises(ValueError):
            bench.run_benchmarks([])

    def test_result_rows_and_ratio(self) -> None:
        rows = bench.run_benchmarks((10, 20), repeat=2)
        self.assertEqual(
            [(r[0], r[1]) for r in rows],
            [("queue", 10), ("prepend", 10), ("queue", 20), ("prepend", 20)],
        )
        for _, _, list_time, other_time, ratio in rows:
            self.assertAlmostEqual(ratio, list_time / other_time)

    def test_nonpositive_timer_result_is_rejected(self) -> None:
        with patch.object(bench, "bench_queue", return_value=(1.0, 0.0)):
            with self.assertRaisesRegex(ValueError, "равен нулю"):
                bench.run_benchmarks((10,))

    def test_cli_writes_csv_via_lab04(self) -> None:
        with tempfile.TemporaryDirectory(prefix="lab10 test ") as temp:
            path = Path(temp) / "результаты" / "bench.csv"
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.lab10.bench",
                    "--sizes",
                    "10",
                    "20",
                    "--repeat",
                    "2",
                    "--out",
                    str(path),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertIn("deque/ll, с", result.stdout)
            self.assertIn(str(path), result.stdout)
            with path.open(encoding="utf-8", newline="") as file:
                reader = csv.DictReader(file)
                self.assertEqual(reader.fieldnames, list(bench.HEADER))
                rows = list(reader)
            self.assertEqual(len(rows), 4)
            for row in rows:
                self.assertAlmostEqual(
                    float(row["speedup"]),
                    float(row["list_seconds"]) / float(row["deque_or_ll_seconds"]),
                )
            self.assertEqual(bench.write_csv.__module__, "src.lab04.io_txt_csv")

    def test_cli_invalid_arguments_and_help(self) -> None:
        for args in (("--sizes", "0"), ("--repeat", "0"), ("--sizes", "text")):
            result = subprocess.run(
                [sys.executable, "-m", "src.lab10.bench", *args],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(result.returncode, 2)
        result = subprocess.run(
            [sys.executable, "-m", "src.lab10.bench", "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, 0)

    def test_cli_directory_output_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "src.lab10.bench",
                    "--sizes",
                    "10",
                    "--repeat",
                    "1",
                    "--out",
                    temp,
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Ошибка:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_imports_are_silent(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertIs(bench.ll_prepend, ll_prepend)
        result = subprocess.run(
            [
                sys.executable,
                "-c",
                "import src.lab10.structures, src.lab10.linked_list, src.lab10.bench",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=20,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
