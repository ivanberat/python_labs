import csv
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, TypeAlias

from src.lab08.models import STUDENT_FIELDS, student_from_dict

Student: TypeAlias = dict[str, Any]
StoragePath: TypeAlias = str | Path
HEADER = STUDENT_FIELDS


def ensure_storage(path: StoragePath) -> None:
    """Создать каталоги и CSV с заголовком; существующий файл не менять."""
    if not Path(path).exists():
        save_students(path, [])


def load_students(path: StoragePath) -> list[Student]:
    """Прочитать CSV строго: неверный заголовок или запись вызывают ValueError.

    Отсутствующий файл вызывает FileNotFoundError. GPA преобразуется из строки
    до вызова student_from_dict; дубликаты в ранее созданном файле допустимы.
    """
    students: list[Student] = []
    with Path(path).open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        try:
            fields = reader.fieldnames
            if (
                fields is None
                or len(fields) != len(HEADER)
                or set(fields) != set(HEADER)
            ):
                raise ValueError(
                    "CSV: нужен заголовок fio,birthdate,group,gpa без повторов"
                )
            for row in reader:
                try:
                    if None in row:
                        raise ValueError("лишние колонки")
                    if any(value is None for value in row.values()):
                        raise ValueError("не хватает колонок")
                    data: Student = dict(row)
                    try:
                        data["gpa"] = float(row["gpa"])
                    except ValueError as exc:
                        raise ValueError("gpa: требуется число от 0 до 5") from exc
                    students.append(student_from_dict(data))
                except ValueError as exc:
                    raise ValueError(f"CSV, строка {reader.line_num}: {exc}") from exc
        except csv.Error as exc:
            raise ValueError(f"CSV, строка {reader.reader.line_num}: {exc}") from exc
    return students


def save_students(path: StoragePath, students: list[Student]) -> None:
    """Проверить все записи и атомарно заменить CSV в UTF-8 с заголовком.

    При ошибке проверки или записи существующий файл сохраняется. Временный
    файл создаётся рядом с целевым, чтобы os.replace работал на одном диске.
    """
    if not isinstance(students, list):
        raise ValueError("students: ожидается список записей")
    data = [student_from_dict(student) for student in students]
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=HEADER)
            writer.writeheader()
            writer.writerows(data)
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def add_student(path: StoragePath, student: Student) -> None:
    """Добавить проверенную запись в конец; одинаковые ФИО допустимы."""
    record = student_from_dict(student)
    students = load_students(path)
    students.append(record)
    save_students(path, students)


def list_students(path: StoragePath, sort_by: str | None = None) -> list[Student]:
    """Вернуть записи в порядке файла или по возрастанию fio/gpa через sorted."""
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError(f"Неизвестное поле сортировки: {sort_by}")
    students = load_students(path)
    if sort_by == "fio":
        return sorted(students, key=lambda student: student["fio"])
    if sort_by == "gpa":
        return sorted(students, key=lambda student: student["gpa"])
    return students


def find_students(path: StoragePath, substr: str) -> list[Student]:
    """Найти подстроку в ФИО без учёта регистра; пустая строка находит всех."""
    needle = substr.casefold()
    return [s for s in load_students(path) if needle in s["fio"].casefold()]


def remove_student(path: StoragePath, fio: str) -> int:
    """Удалить все точные совпадения полного ФИО и вернуть их количество."""
    students = load_students(path)
    kept = [student for student in students if student["fio"] != fio]
    removed = len(students) - len(kept)
    if removed:
        save_students(path, kept)
    return removed


def update_student(path: StoragePath, fio: str, **fields: Any) -> bool:
    """Обновить первое точное совпадение; вернуть False, если ФИО не найдено.

    Неизвестный ключ вызывает KeyError, неверный результат — ValueError.
    Пустой набор полей только проверяет наличие записи. Параметр fio служит
    ключом поиска; изменяются birthdate, group и gpa.
    """
    for field in fields:
        if field not in HEADER:
            raise KeyError(f"Неизвестное поле: {field}")
    students = load_students(path)
    for index, student in enumerate(students):
        if student["fio"] == fio:
            updated = student_from_dict({**student, **fields})
            if fields:
                students[index] = updated
                save_students(path, students)
            return True
    return False
