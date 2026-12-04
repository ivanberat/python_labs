"""Проверки ЛР8 на стандартном unittest; запускаются без сторонних библиотек."""

import json
import math
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

from src.lab08.models import (
    STUDENT_FIELDS,
    format_student,
    make_student,
    student_age,
    student_from_dict,
    student_to_dict,
    update_student,
    validate_student,
)
from src.lab08.serialize import students_from_csv, students_from_json, students_to_json


class StudentTests(unittest.TestCase):
    def setUp(self):
        self.student = make_student(" Иванов Иван Иванович ", "2007-09-20", " БИВТ-26-6-2 ", 4)

    def test_fields(self):
        self.assertEqual(STUDENT_FIELDS, ("fio", "birthdate", "group", "gpa"))
        self.assertEqual(set(self.student), set(STUDENT_FIELDS))
        self.assertEqual(self.student["fio"], "Иванов Иван Иванович")
        self.assertEqual(self.student["group"], "БИВТ-26-6-2")
        self.assertIsInstance(self.student["gpa"], float)
        self.assertEqual(self.student["gpa"], 4.0)

    def test_gpa_boundaries(self):
        for gpa in [0, 0.0, 5, 5.0, 4.7]:
            with self.subTest(gpa=gpa):
                s = make_student("Иванов", "2007-09-20", "Группа", gpa)
                self.assertEqual(s["gpa"], float(gpa))

    def test_gpa_errors(self):
        for gpa in [-1, 5.01, 7, True, False, None, "4.5", math.nan, math.inf, -math.inf]:
            with self.subTest(gpa=gpa):
                with self.assertRaises(ValueError):
                    make_student("Иванов", "2007-09-20", "Группа", gpa)

    def test_empty_text_and_types(self):
        for fio, group in [(" ", "Группа"), ("Иванов", "  "), (None, "Группа"), ("Иванов", 5)]:
            with self.subTest(fio=fio, group=group):
                with self.assertRaises(ValueError):
                    make_student(fio, "2007-09-20", group, 4)

    def test_bad_dates(self):
        for birthdate in ["2003-02-30", "2025-02-29", "2007/09/20", "20070920", "2007-9-20", "9999-12-31", 20070920]:
            with self.subTest(birthdate=birthdate):
                with self.assertRaises(ValueError):
                    make_student("Иванов", birthdate, "Группа", 4)

    def test_leap_year(self):
        self.assertEqual(make_student("Иванов", "2004-02-29", "Группа", 4)["birthdate"], "2004-02-29")

    def test_missing_extra_fields_and_wrong_container(self):
        for invalid in [[], {}, {"fio": "Иванов"}, {**self.student, "extra": 1}]:
            with self.subTest(rec=invalid):
                with self.assertRaises(ValueError):
                    validate_student(invalid)

    def test_age(self):
        self.assertEqual(student_age(self.student, date(2026, 9, 19)), 18)
        self.assertEqual(student_age(self.student, date(2026, 9, 20)), 19)
        self.assertEqual(student_age(self.student, date(2027, 9, 20)), 20)
        with self.assertRaises(ValueError):
            student_age(self.student, date(2007, 9, 19))
        for today in ("2026-09-20", datetime(2026, 9, 20)):
            with self.subTest(today=today), self.assertRaises(ValueError):
                student_age(self.student, today)

    def test_format_student(self):
        self.assertIn("Иванов И.И.", format_student(self.student))
        self.assertIn("GPA 4.00", format_student(self.student))
        self.assertIn("БИВТ-26-6-2", format_student(self.student))

    def test_copy_and_from_dict(self):
        other = student_to_dict(self.student)
        self.assertIsNot(other, self.student)
        other["gpa"] = 2.0
        self.assertEqual(self.student["gpa"], 4.0)
        normalized = student_from_dict({**self.student, "gpa": 5})
        self.assertEqual(normalized["gpa"], 5.0)
        with self.assertRaises(ValueError):
            student_from_dict({**self.student, "gpa": "5"})
        with self.assertRaises(ValueError):
            student_from_dict({"fio": "Иванов"})

    def test_update(self):
        newer = update_student(self.student, gpa=4.8, group="БИВТ-26-6-1")
        self.assertIsNot(self.student, newer)
        self.assertEqual(self.student["gpa"], 4.0)
        self.assertEqual(newer["gpa"], 4.8)
        self.assertEqual(self.student["group"], "БИВТ-26-6-2")
        with self.assertRaises(KeyError):
            update_student(self.student, grade=5)
        with self.assertRaises(ValueError):
            update_student(self.student, gpa=7)


class SerializationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.student = make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-2", 4.3)

    def test_roundtrip(self):
        path = self.base / "new" / "students.json"
        students_to_json([self.student], path)
        self.assertEqual(students_from_json(path), [self.student])
        text = path.read_text(encoding="utf-8")
        self.assertIn("Иванов Иван Иванович", text)
        self.assertIn('  "fio"', text)

    def test_empty_list(self):
        path = self.base / "empty.json"
        students_to_json([], path)
        self.assertEqual(students_from_json(path), [])

    def test_strict_invalid_record(self):
        path = self.base / "bad.json"
        path.write_text(json.dumps([self.student, {**self.student, "gpa": 7}], ensure_ascii=False), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Запись №2: gpa"):
            students_from_json(path)

    def test_invalid_json_and_wrong_root(self):
        path = self.base / "bad.json"
        path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            students_from_json(path)
        path.write_text(json.dumps(self.student, ensure_ascii=False), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "массив"):
            students_from_json(path)

    def test_json_export_validates_before_write(self):
        path = self.base / "out.json"
        with self.assertRaises(ValueError):
            students_to_json([self.student, {**self.student, "gpa": 7}], path)
        self.assertFalse(path.exists())

    def test_csv_import(self):
        path = self.base / "students.csv"
        path.write_text("fio,birthdate,group,gpa\nИванов Иван Иванович,2007-09-20,БИВТ-26-6-2,4.3\n", encoding="utf-8")
        self.assertEqual(students_from_csv(path), [self.student])

    def test_csv_error_row_number(self):
        path = self.base / "students.csv"
        path.write_text("fio,birthdate,group,gpa\nИванов,2007-09-20,БИВТ-26-6-2,4.3\nИванов,2007-09-20,БИВТ-26-6-2,7\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Запись №2: gpa"):
            students_from_csv(path)

    def test_csv_headers_and_missing_gpa(self):
        path = self.base / "students.csv"
        path.write_text("fio,birthdate,gpa\nИванов,2007-09-20,4.3\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "заголовок"):
            students_from_csv(path)
        path.write_text("fio,birthdate,group,gpa\nИванов,2007-09-20,Группа\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            students_from_csv(path)


if __name__ == "__main__":
    unittest.main()
