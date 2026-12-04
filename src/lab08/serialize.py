

import csv
import json
from pathlib import Path

from .models import STUDENT_FIELDS, student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    """Проверить записи и записать JSON-массив в кодировке UTF-8."""
    if not isinstance(students, list):
        raise ValueError("students: ожидается список записей")
    data = [student_to_dict(rec) for rec in students]
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def students_from_json(path: str | Path) -> list[dict]:
    """Прочитать JSON. При первой битой записи остановиться с ValueError (strict)."""
    with Path(path).open("r", encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Некорректный JSON: {exc.msg}, строка {exc.lineno}") from exc

    if not isinstance(data, list):
        raise ValueError("JSON должен содержать массив записей студентов")

    students = []
    for number, rec in enumerate(data, start=1):
        try:
            students.append(student_from_dict(rec))
        except ValueError as exc:
            raise ValueError(f"Запись №{number}: {exc}") from exc
    return students


def students_from_csv(path: str | Path) -> list[dict]:
    """Прочитать CSV; преобразовать GPA из строки. Ошибки обрабатываются строго."""
    students = []
    with Path(path).open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames
        if (
            headers is None
            or len(headers) != len(STUDENT_FIELDS)
            or set(headers) != set(STUDENT_FIELDS)
        ):
            raise ValueError("CSV: заголовок должен содержать fio,birthdate,group,gpa")

        for number, rec in enumerate(reader, start=1):
            try:
                gpa_text = rec["gpa"]
                if not isinstance(gpa_text, str) or not gpa_text.strip():
                    raise ValueError("gpa: отсутствует значение")
                rec["gpa"] = float(gpa_text)
                students.append(student_from_dict(rec))
            except (ValueError, TypeError, KeyError) as exc:
                raise ValueError(f"Запись №{number}: {exc}") from exc
    return students
