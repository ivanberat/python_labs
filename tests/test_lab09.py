"""Проверки CSV, CRUD и реальных запусков CLI в отдельных процессах."""

import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    HEADER,
    add_student,
    ensure_storage,
    find_students,
    list_students,
    load_students,
    remove_student,
    save_students,
    update_student,
)

ROOT = Path(__file__).resolve().parents[1]


class StorageTests(unittest.TestCase):
    """Проверки функций на временных файлах, не затрагивающие учебную базу."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "nested" / "students.csv"
        self.first = make_student(
            "Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-2", 4.3
        )
        self.second = make_student(
            "Петрова Анна Сергеевна", "2006-04-15", "БИВТ-26-6-1", 4.8
        )
        ensure_storage(self.path)

    def test_create_and_preserve_existing(self) -> None:
        self.assertEqual(self.path.read_text(), ",".join(HEADER) + "\n")
        self.path.write_text("повреждённый файл", encoding="utf-8")
        ensure_storage(str(self.path))
        self.assertEqual(self.path.read_text(), "повреждённый файл")

    def test_missing_file_and_directory(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_students(self.path.with_name("absent.csv"))
        with self.assertRaises(IsADirectoryError):
            load_students(self.path.parent)

    def test_roundtrip_special_characters(self) -> None:
        student = {**self.first, "fio": 'Иванов, Иван "Иванович"', "group": "Группа\n2"}
        save_students(self.path, [student])
        self.assertEqual(load_students(self.path), [student])
        self.assertIsInstance(load_students(self.path)[0]["gpa"], float)

    def test_header_reorder_and_bom(self) -> None:
        self.path.write_text(
            "\ufeffgpa,group,birthdate,fio\n4.3,БИВТ-26-6-2,2007-09-20,Иванов Иван Иванович\n",
            encoding="utf-8",
        )
        self.assertEqual(load_students(self.path), [self.first])

    def test_invalid_headers(self) -> None:
        for header in (
            "",
            "fio,gpa",
            "fio,birthdate,group,gpa,extra",
            "fio,birthdate,gpa,gpa",
            "fio,birthdate,group,gpa,gpa",
        ):
            with self.subTest(header=header):
                self.path.write_text(header, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "заголовок"):
                    load_students(self.path)

    def test_invalid_rows(self) -> None:
        rows = (
            "Иванов,2007-09-20,Группа,4,extra",
            "Иванов,2007-09-20,Группа",
            "Иванов,2007-09-20,Группа,",
            "Иванов,2007-09-20,Группа,abc",
            "Иванов,2007-09-20,Группа,nan",
            "Иванов,2007-09-20,Группа,inf",
            "Иванов,2007-09-20,Группа,-0.01",
            "Иванов,2007-09-20,Группа,5.01",
            "Иванов,2003-02-30,Группа,4",
            "Иванов,9999-12-31,Группа,4",
            " ,2007-09-20,Группа,4",
            "Иванов,2007-09-20, ,4",
            '"незакрытая кавычка',
        )
        for row in rows:
            with self.subTest(row=row):
                self.path.write_text(
                    ",".join(HEADER) + "\n" + row + "\n", encoding="utf-8"
                )
                before = self.path.read_bytes()
                with self.assertRaisesRegex(ValueError, "строка 2"):
                    load_students(self.path)
                self.assertEqual(self.path.read_bytes(), before)

    def test_strict_error_after_valid_record(self) -> None:
        save_students(self.path, [self.first])
        with self.path.open("a", encoding="utf-8") as file:
            file.write("Петров,2000-01-01,Группа,7\n")
        with self.assertRaisesRegex(ValueError, "строка 3"):
            load_students(self.path)

    def test_invalid_export_preserves_original(self) -> None:
        save_students(self.path, [self.first])
        before = self.path.read_bytes()
        for bad in (7, True, "4.5", math.nan, math.inf, None):
            with self.subTest(gpa=bad), self.assertRaises(ValueError):
                save_students(self.path, [self.second, {**self.first, "gpa": bad}])
            self.assertEqual(self.path.read_bytes(), before)

    def test_invalid_export_does_not_create_file(self) -> None:
        new = self.path.parent / "new" / "bad.csv"
        with self.assertRaises(ValueError):
            save_students(new, [{**self.first, "gpa": 7}])
        self.assertFalse(new.parent.exists())
        with self.assertRaises(ValueError):
            save_students(new, None)

    def test_write_failure_preserves_original_and_cleans_temp(self) -> None:
        save_students(self.path, [self.first])
        before = self.path.read_bytes()
        with patch("src.lab09.group.os.replace", side_effect=OSError("ошибка записи")):
            with self.assertRaises(OSError):
                save_students(self.path, [self.second])
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_add_allows_same_fio(self) -> None:
        original = {**self.first, "fio": "  " + self.first["fio"] + "  ", "gpa": 4}
        add_student(self.path, original)
        self.assertEqual(original["gpa"], 4)
        self.assertEqual(load_students(self.path)[0]["fio"], self.first["fio"])
        add_student(self.path, self.first)
        records = load_students(self.path)
        self.assertEqual(len(records), 2)
        self.assertEqual([s["fio"] for s in records], [self.first["fio"]] * 2)
        self.assertEqual([s["gpa"] for s in records], [4.0, 4.3])

    def test_list_sort_and_no_write(self) -> None:
        save_students(self.path, [self.second, self.first])
        before = self.path.read_bytes()
        self.assertEqual(list_students(self.path), [self.second, self.first])
        for sort_by in ("fio", "gpa"):
            self.assertEqual(
                list_students(self.path, sort_by), [self.first, self.second]
            )
        with self.assertRaises(ValueError):
            list_students(self.path, "birthdate")
        self.assertEqual(self.path.read_bytes(), before)

    def test_find_case_empty_and_absent(self) -> None:
        save_students(self.path, [self.first, self.second])
        before = self.path.read_bytes()
        self.assertEqual(find_students(self.path, "иВаНоВ"), [self.first])
        self.assertEqual(find_students(self.path, ""), [self.first, self.second])
        self.assertEqual(find_students(self.path, "Сидоров"), [])
        self.assertEqual(self.path.read_bytes(), before)

    def test_remove_all_duplicate_records(self) -> None:
        save_students(self.path, [self.first, self.second, self.first])
        self.assertEqual(remove_student(self.path, self.first["fio"]), 2)
        self.assertEqual(load_students(self.path), [self.second])
        before = self.path.read_bytes()
        self.assertEqual(remove_student(self.path, "Никого"), 0)
        self.assertEqual(self.path.read_bytes(), before)

    def test_exact_fio_matching(self) -> None:
        save_students(self.path, [self.first])
        self.assertEqual(remove_student(self.path, "Иванов"), 0)
        self.assertFalse(update_student(self.path, self.first["fio"].lower(), gpa=5))

    def test_update_first_and_validate(self) -> None:
        save_students(self.path, [self.first, self.first])
        self.assertTrue(
            update_student(
                self.path,
                self.first["fio"],
                gpa=5,
                group=" Другая ",
                birthdate="2004-02-29",
            )
        )
        records = load_students(self.path)
        self.assertEqual(
            records[0],
            {**self.first, "gpa": 5.0, "group": "Другая", "birthdate": "2004-02-29"},
        )
        self.assertEqual(records[1], self.first)

    def test_update_errors_preserve_file(self) -> None:
        save_students(self.path, [self.first])
        before = self.path.read_bytes()
        for fields in (
            {"gpa": 7},
            {"gpa": True},
            {"birthdate": "2000-02-30"},
            {"group": " "},
        ):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                update_student(self.path, self.first["fio"], **fields)
            self.assertEqual(self.path.read_bytes(), before)
        with self.assertRaises(KeyError):
            update_student(self.path, "Никого", grade=5)
        self.assertFalse(update_student(self.path, "Никого", gpa=4))
        self.assertTrue(update_student(self.path, self.first["fio"]))
        self.assertEqual(self.path.read_bytes(), before)

    def test_empty_storage(self) -> None:
        self.assertEqual(load_students(self.path), [])
        self.assertEqual(list_students(self.path, "gpa"), [])
        self.assertEqual(find_students(self.path, "Иванов"), [])
        self.assertEqual(remove_student(self.path, "Иванов"), 0)
        self.assertFalse(update_student(self.path, "Иванов", gpa=0))


class CliTests(unittest.TestCase):
    """Вызовы python -m из корня проекта с проверкой stdout, stderr и exit code."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="lab09 test ")
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "база студентов.csv"

    def cli(
        self, *args: str, db_first: bool = True
    ) -> subprocess.CompletedProcess[str]:
        """Запустить отдельный процесс, используя тот же Python, что и у тестов."""
        db = ["--db", str(self.path)]
        argv = [*db, *args] if db_first else [*args, *db]
        return subprocess.run(
            [sys.executable, "-m", "src.lab09.cli_students", *argv],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def add(
        self, gpa: str = "4.3", birthdate: str = "2007-09-20"
    ) -> subprocess.CompletedProcess[str]:
        """Добавить студента через CLI."""
        return self.cli(
            "add",
            "--fio",
            "Иванов Иван Иванович",
            "--birthdate",
            birthdate,
            "--group",
            "БИВТ-26-6-2",
            "--gpa",
            gpa,
        )

    def test_full_crud_flow(self) -> None:
        self.assertEqual(self.add().returncode, 0)
        student = load_students(self.path)[0]
        for args in (
            ("list",),
            ("list", "--sort", "gpa"),
            ("list", "--sort", "fio"),
            ("find", "--q", "ИВАНОВ"),
        ):
            result = self.cli(*args, db_first=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), format_student(student))
            self.assertEqual(result.stderr, "")
        updated = self.cli(
            "update",
            "--fio",
            student["fio"],
            "--gpa",
            "0",
            "--group",
            "Другая",
            "--birthdate",
            "2004-02-29",
        )
        self.assertEqual(updated.returncode, 0, updated.stderr)
        self.assertEqual(load_students(self.path)[0]["gpa"], 0)
        result = self.cli("remove", "--fio", student["fio"])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "Удалено записей: 1")

    def test_empty_cli_and_both_db_positions(self) -> None:
        for first in (True, False):
            result = self.cli("list", db_first=first)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("не найдены", result.stdout)

    def test_validation_exit_one_and_no_file_creation(self) -> None:
        for gpa in ("7", "-1", "nan", "inf", "abc", ""):
            with self.subTest(gpa=gpa):
                result = self.add(gpa)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("gpa", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(self.path.exists())
        result = self.add(birthdate="2003-02-30")
        self.assertEqual(result.returncode, 1)
        self.assertFalse(self.path.exists())

    def test_same_fio_and_invalid_update_preserve_file(self) -> None:
        self.assertEqual(self.add().returncode, 0)
        duplicate = self.add()
        self.assertEqual(duplicate.returncode, 0, duplicate.stderr)
        self.assertEqual(len(load_students(self.path)), 2)
        before = self.path.read_bytes()
        result = self.cli("update", "--fio", "Иванов Иван Иванович", "--gpa", "7")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.path.read_bytes(), before)

    def test_cli_missing_student(self) -> None:
        result = self.cli("update", "--fio", "Никого", "--gpa", "4")
        self.assertEqual(result.returncode, 1)
        self.assertIn("не найден", result.stderr)
        removed = self.cli("remove", "--fio", "Никого")
        self.assertEqual(removed.returncode, 0)
        self.assertIn("0", removed.stdout)
        self.assertIn("не найдены", self.cli("find", "--q", "Никого").stdout)

    def test_argparse_errors_and_help(self) -> None:
        for args in (
            (),
            ("list", "--sort", "age"),
            ("update", "--fio", "Иванов"),
            ("add",),
        ):
            with self.subTest(args=args):
                self.assertEqual(self.cli(*args).returncode, 2)
        self.assertFalse(self.path.exists())
        for command in (
            (),
            ("add",),
            ("list",),
            ("find",),
            ("update",),
            ("remove",),
        ):
            result = self.cli(*command, "--help")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stderr, "")

    def test_file_errors_without_traceback(self) -> None:
        for content in (b"", b"wrong,header\n", b"\xff\xfe"):
            with self.subTest(content=content):
                self.path.write_bytes(content)
                result = self.cli("list")
                self.assertEqual(result.returncode, 1)
                self.assertIn("Ошибка:", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
        self.path.unlink()
        self.path.mkdir()
        self.assertEqual(self.cli("list").returncode, 1)


if __name__ == "__main__":
    unittest.main()
