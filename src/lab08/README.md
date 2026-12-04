# ЛР8 — Модель данных без классов: запись Student, валидация и сериализация

Все команды выполняются из корня `python_labs`.

## Структура записи Student

Студент представлен словарём с фиксированными ключами:

```python
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")
```

| Поле | Тип | Условия |
| --- | --- | --- |
| `fio` | `str` | Непустая строка после `strip()` |
| `birthdate` | `str` | Существующая дата `YYYY-MM-DD`, не в будущем |
| `group` | `str` | Непустая строка после `strip()` |
| `gpa` | `float` | От 0 до 5; `int` приводится к `float`, `bool` запрещён |

## Реализация models.py

### make_student(fio, birthdate, group, gpa)

Создаёт словарь и проверяет его через `validate_student`. Убирает крайние пробелы у ФИО и группы, приводит GPA к `float`.

### validate_student(rec)

Проверяет тип записи, точный набор ключей и значения полей. При корректных данных возвращает `None`, при ошибке вызывает `ValueError` с пояснением. Несуществующие даты, пустые строки и GPA вне диапазона отклоняются.

```bash
python3 -m src.lab08.check bad-date
```

![Проверка несуществующей даты](../../images/lab08/img02.png)

```bash
python3 -m src.lab08.check bad-gpa
```

![Проверка GPA вне диапазона](../../images/lab08/img03.png)

### student_age(rec, today=None)

Вычисляет полные годы: из разности годов вычитает единицу, если день рождения ещё не наступил. `today` задаётся объектом `date`, по умолчанию используется текущая дата. Для рождения `2007-09-20` возраст на `2026-09-19` равен 18, на `2026-09-20` — 19.

### format_student(rec)

Возвращает фамилию с инициалами, группу, возраст и GPA с двумя знаками после точки: `Иванов И.И. (БИВТ-26-6-2), 19 лет, GPA 4.30`.

### student_to_dict(rec)

Проверяет запись и возвращает её копию. Изменение полученного словаря не меняет исходную запись.

### student_from_dict(d)

Проверяет поля словаря и создаёт новую запись через `make_student`. Лишние и пропущенные ключи отклоняются, числовой GPA приводится к `float`.

### ★ update_student(rec, **fields)

Возвращает копию с обновлёнными полями. Исходная запись не меняется. Неизвестный ключ вызывает `KeyError`, неверное значение — `ValueError`.

```bash
python3 -m src.lab08.check update
```

## Реализация serialize.py

### students_to_json(students, path)

Проверяет записи через `student_to_dict` и сохраняет список в JSON-массив. Используются UTF-8, `ensure_ascii=False` и `indent=2`.

### students_from_json(path)

Читает JSON-массив и передаёт каждый элемент в `student_from_dict`. Сценарий `roundtrip` читает входной файл, сохраняет результат и повторно загружает его, проверяя совпадение данных.

```bash
python3 -m src.lab08.check roundtrip
```

![Импорт, экспорт и повторное чтение JSON](../../images/lab08/img01.png)

### JSON до и после

В [`students_input.json`](../../data/lab08/students_input.json) записи уже нормализованы. После преобразования [`students_output.json`](../../data/lab08/students_output.json) содержит те же данные:

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-09-20",
    "group": "БИВТ-26-6-2",
    "gpa": 4.3
  },
  {
    "fio": "Петрова Анна Сергеевна",
    "birthdate": "2006-04-15",
    "group": "БИВТ-26-6-2",
    "gpa": 4.8
  },
  {
    "fio": "Сидоров Павел Олегович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 3.9
  }
]
```

### Политика обработки битых записей

Выбрана политика **strict**: первая неверная запись останавливает импорт с `ValueError`. Сообщение содержит номер записи с 1 и причину. В [`students_bad.json`](../../data/lab08/students_bad.json) импорт останавливается на несуществующей дате во второй записи.

```bash
python3 -m src.lab08.check bad-json
```

![Ошибка во второй записи JSON](../../images/lab08/img04.png)

### ★ students_from_csv(path)

Читает CSV через `csv.DictReader`. Проверяет заголовки `fio,birthdate,group,gpa`. Строковый GPA преобразуется в `float` внутри `students_from_csv`, затем запись проверяется через `student_from_dict`. При ошибке применяется политика `strict`.

```bash
python3 -m src.lab08.check csv
```

## Проверка

```bash
python3 -m unittest discover -s tests -p test_lab08.py -q
```

![Результат автоматических тестов](../../images/lab08/img05.png)
