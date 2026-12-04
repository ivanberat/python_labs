

import argparse
from datetime import date
from pathlib import Path

from .models import format_student, make_student, student_age, update_student
from .serialize import students_from_csv, students_from_json, students_to_json


DATA = Path("data/lab08")


def main() -> None:
    parser = argparse.ArgumentParser(description="Проверочные запуски ЛР8")
    parser.add_argument(
        "case",
        choices=("roundtrip", "bad-date", "bad-gpa", "bad-json", "csv", "update"),
        help="Сценарий проверки",
    )
    args = parser.parse_args()

    if args.case == "roundtrip":
        print("ЛР8. JSON: импорт -> экспорт -> повторный импорт")
        students = students_from_json(DATA / "students_input.json")
        students_to_json(students, DATA / "students_output.json")
        restored = students_from_json(DATA / "students_output.json")
        if restored != students:
            raise AssertionError("Данные изменились после записи и повторного импорта")
        print(f"Загружено записей: {len(students)}")
        print(f"Сохранено в: {DATA / 'students_output.json'}")
        print(f"Проверка данных после импорта: {'OK' if restored == students else 'ОШИБКА'}")
        for student in restored:
            print("  " + format_student(student))
        print("Возраст первого студента на 2026-09-19:", student_age(students[0], date(2026, 9, 19)))

    elif args.case == "bad-date":
        print("ЛР8. Проверка несуществующей даты")
        print("Пытаемся создать запись: birthdate='2003-02-30'")
        try:
            make_student("Иванов Иван Иванович", "2003-02-30", "БИВТ-26-6-2", 4.5)
        except ValueError as exc:
            print(f"Ожидаемая ошибка ValueError: {exc}")
        else:
            raise AssertionError("Несуществующая дата была принята")

    elif args.case == "bad-gpa":
        print("ЛР8. Проверка недопустимого GPA")
        print("Пытаемся создать запись: gpa=7")
        try:
            make_student("Иванов Иван Иванович", "2007-09-20", "БИВТ-26-6-2", 7)
        except ValueError as exc:
            print(f"Ожидаемая ошибка ValueError: {exc}")
        else:
            raise AssertionError("GPA вне диапазона был принят")

    elif args.case == "bad-json":
        print("ЛР8. Политика strict при чтении students_bad.json")
        try:
            students_from_json(DATA / "students_bad.json")
        except ValueError as exc:
            print(f"Ожидаемая ошибка ValueError: {exc}")
        else:
            raise AssertionError("Некорректный JSON принят без ошибки")

    elif args.case == "csv":
        print("ЛР8. Дополнительное задание: импорт CSV")
        students = students_from_csv(DATA / "students.csv")
        print(f"Загружено записей: {len(students)}")
        for student in students:
            print("  " + format_student(student))
            print(f"  тип GPA: {type(student['gpa']).__name__}")

    elif args.case == "update":
        print("ЛР8. Дополнительное задание: обновление без изменения оригинала")
        old = make_student(" Иванов Иван Иванович ", "2007-09-20", "БИВТ-26-6-2", 4)
        new = update_student(old, gpa=4.8)
        print("Прежний GPA:", old["gpa"])
        print("Новый GPA:", new["gpa"])
        print("Объекты разные:", old is not new)


if __name__ == "__main__":
    main()
