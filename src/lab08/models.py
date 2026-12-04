

from datetime import date, datetime
from math import isfinite


STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def validate_student(rec: dict) -> None:
    """Проверить поля студента. При ошибке вызвать ValueError."""
    if not isinstance(rec, dict):
        raise ValueError("Запись студента должна быть словарём")

    if set(rec) != set(STUDENT_FIELDS):
        missing = [field for field in STUDENT_FIELDS if field not in rec]
        extra = [field for field in rec if field not in STUDENT_FIELDS]
        raise ValueError(f"Неверный набор полей: отсутствуют {missing}, лишние {extra}")

    for field in ("fio", "group"):
        value = rec[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field}: нужна непустая строка")

    birthdate = rec["birthdate"]
    if not isinstance(birthdate, str):
        raise ValueError("birthdate: нужна строка в формате YYYY-MM-DD")
    try:
        birthday = date.fromisoformat(birthdate)
    except ValueError as exc:
        raise ValueError("birthdate: дата неверна или не существует") from exc
    if birthday.isoformat() != birthdate:
        raise ValueError("birthdate: используйте формат YYYY-MM-DD")
    if birthday > date.today():
        raise ValueError("birthdate: дата рождения не может быть в будущем")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa: нужно число int или float, но не bool")
    if isinstance(gpa, float) and not isfinite(gpa):
        raise ValueError("gpa: число должно быть конечным")
    if not 0 <= gpa <= 5:
        raise ValueError("gpa: средний балл должен быть от 0 до 5")


def make_student(
    fio: str, birthdate: str, group: str, gpa: int | float
) -> dict:
    """Создать проверенную запись, убрать крайние пробелы и привести GPA к float."""
    rec = {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    validate_student(rec)
    return {
        "fio": fio.strip(),
        "birthdate": birthdate,
        "group": group.strip(),
        "gpa": float(gpa),
    }


def student_age(rec: dict, today: date | None = None) -> int:
    """Вычислить число полных лет на дату today или на текущую дату."""
    validate_student(rec)
    if today is None:
        today = date.today()
    if not isinstance(today, date) or isinstance(today, datetime):
        raise ValueError("today: требуется объект datetime.date")

    birthday = date.fromisoformat(rec["birthdate"])
    if today < birthday:
        raise ValueError("today: дата расчёта раньше даты рождения")

    before_birthday = (today.month, today.day) < (birthday.month, birthday.day)
    return today.year - birthday.year - before_birthday


def format_student(rec: dict) -> str:
    """Вывести фамилию с инициалами, группу, возраст и GPA."""
    age = student_age(rec)
    surname, *names = rec["fio"].split()
    initials = "".join(name[0].upper() + "." for name in names)
    short_name = f"{surname} {initials}".strip()
    years_word = "лет"
    if age % 100 not in (11, 12, 13, 14):
        if age % 10 == 1:
            years_word = "год"
        elif age % 10 in (2, 3, 4):
            years_word = "года"
    return f"{short_name} ({rec['group']}), {age} {years_word}, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    """Вернуть независимую копию записи с проверенными полями."""
    validate_student(rec)
    return {field: rec[field] for field in STUDENT_FIELDS}


def student_from_dict(d: dict) -> dict:
    """Собрать новую проверенную запись из словаря."""
    validate_student(d)
    return make_student(d["fio"], d["birthdate"], d["group"], d["gpa"])


def update_student(rec: dict, **fields) -> dict:
    """Создать новую запись с обновлёнными полями; исходную не менять."""
    updated = student_to_dict(rec)
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(f"Неизвестное поле: {field}")
    updated.update(fields)
    return student_from_dict(updated)
