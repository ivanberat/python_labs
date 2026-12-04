import argparse
import sys
from collections.abc import Sequence

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    Student,
    add_student,
    ensure_storage,
    find_students,
    list_students,
    remove_student,
    update_student,
)

DEFAULT_DB = "data/lab09/students.csv"


def build_parser() -> argparse.ArgumentParser:
    """Настроить подкоманды; --db разрешён до и после имени подкоманды."""
    parser = argparse.ArgumentParser(description="База студентов на CSV (ЛР9)")
    parser.add_argument("--db", default=DEFAULT_DB, help="путь к CSV-хранилищу")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-хранилищу")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", parents=[common], help="добавить студента")
    add.add_argument("--fio", required=True)
    add.add_argument("--birthdate", required=True, help="YYYY-MM-DD")
    add.add_argument("--group", required=True)
    add.add_argument("--gpa", required=True, help="число от 0 до 5")

    listing = commands.add_parser("list", parents=[common], help="показать студентов")
    listing.add_argument("--sort", choices=("fio", "gpa"))
    find = commands.add_parser("find", parents=[common], help="найти подстроку в ФИО")
    find.add_argument("--q", required=True)
    remove = commands.add_parser(
        "remove", parents=[common], help="удалить по полному ФИО"
    )
    remove.add_argument("--fio", required=True)
    update = commands.add_parser("update", parents=[common], help="изменить студента")
    update.add_argument("--fio", required=True)
    update.add_argument("--gpa")
    update.add_argument("--group")
    update.add_argument("--birthdate", help="YYYY-MM-DD")
    return parser


def print_students(students: list[Student]) -> None:
    """Напечатать записи через format_student из ЛР8 или сообщение о пустом списке."""
    if not students:
        print("Студенты не найдены.")
    for student in students:
        print(format_student(student))


def parse_gpa(value: str) -> float:
    """Преобразовать текстовый GPA; некорректное число вызывает ValueError."""
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError("gpa: требуется число от 0 до 5") from exc


def main(argv: Sequence[str] | None = None) -> int:
    """Выполнить команду: успех — 0, ошибка данных/файла — 1, argparse — 2."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "update" and all(
        getattr(args, field) is None for field in ("gpa", "group", "birthdate")
    ):
        parser.error("update: укажите --gpa, --group или --birthdate")

    try:
        if args.command == "add":
            student = make_student(
                args.fio, args.birthdate, args.group, parse_gpa(args.gpa)
            )
            ensure_storage(args.db)
            add_student(args.db, student)
            print(f"Добавлен: {format_student(student)}")
        else:
            ensure_storage(args.db)
            if args.command == "list":
                print_students(list_students(args.db, args.sort))
            elif args.command == "find":
                print_students(find_students(args.db, args.q))
            elif args.command == "remove":
                print(f"Удалено записей: {remove_student(args.db, args.fio)}")
            elif args.command == "update":
                fields = {
                    field: getattr(args, field)
                    for field in ("gpa", "group", "birthdate")
                    if getattr(args, field) is not None
                }
                if "gpa" in fields:
                    fields["gpa"] = parse_gpa(fields["gpa"])
                if not update_student(args.db, args.fio, **fields):
                    raise ValueError(f"Студент не найден: {args.fio}")
                print(f"Обновлён: {args.fio}")
    except KeyError as exc:
        print(f"Ошибка: {exc.args[0]}", file=sys.stderr)
        return 1
    except (ValueError, OSError, UnicodeError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
