# ЛР9 — «База данных» на CSV: CRUD-функции и CLI

**Зотин Иван Дмитриевич — БИВТ-26-6-2**

Все команды выполняются из корня `python_labs`. Используется модель студента из [ЛР8](../lab08/models.py). Сторонние библиотеки для запуска не нужны.

## Задание А. group.py

| Функция | Назначение |
| --- | --- |
| `ensure_storage(path)` | Создаёт каталоги и CSV с заголовком, если файла нет. |
| `load_students(path)` | Читает CSV, преобразует GPA в `float` и проверяет записи через `student_from_dict` из ЛР8. |
| `save_students(path, students)` | Проверяет записи и сохраняет CSV через `DictWriter`. |
| `add_student(path, student)` | Добавляет проверенного студента в конец. Одинаковые ФИО допустимы. |
| `list_students(path, sort_by=None)` | Возвращает записи в порядке файла или по возрастанию `fio`/`gpa`. |
| `find_students(path, substr)` | Ищет подстроку в ФИО без учёта регистра. |
| `remove_student(path, fio)` | Удаляет все точные совпадения полного ФИО и возвращает их количество. |
| `update_student(path, fio, **fields)` | Обновляет первую запись с указанным ФИО. Возвращает `True`, если запись найдена, иначе `False`. |

Путь передаётся первым аргументом каждой функции. CSV сохраняется в UTF-8 с `newline=""` и заголовком `fio,birthdate,group,gpa`. При чтении применяется политика **strict**: первая неверная запись останавливает импорт с `ValueError` и номером строки. Перед сохранением проверяется весь список.

## Задание Б. cli_students.py

| Подкоманда | Аргументы |
| --- | --- |
| `add` | Обязательные `--fio`, `--birthdate`, `--group`, `--gpa` |
| `list` | Необязательный `--sort fio` или `--sort gpa` |
| `find` | `--q` — подстрока в ФИО |
| `remove` | `--fio` — полное ФИО |
| `update` | `--fio` и хотя бы один из `--gpa`, `--group`, `--birthdate` |

Общий параметр `--db` задаёт путь к базе, по умолчанию — `data/lab09/students.csv`. Список выводится через `format_student` из ЛР8.

```bash
python3 -m src.lab09.cli_students --help
```

## Сценарий работы

Шесть команд выполнены на новой базе. Чтобы повторить сценарий отдельно от итогового CSV:

```bash
DEMO_DIR="$(mktemp -d)"
DB="$DEMO_DIR/students.csv"
```

```bash
python3 -m src.lab09.cli_students --db "$DB" add --fio "Иванов Иван Иванович" --birthdate 2007-09-20 --group БИВТ-26-6-2 --gpa 4.3
python3 -m src.lab09.cli_students --db "$DB" add --fio "Петрова Анна Сергеевна" --birthdate 2006-04-15 --group БИВТ-26-6-1 --gpa 4.8
python3 -m src.lab09.cli_students --db "$DB" list --sort gpa
python3 -m src.lab09.cli_students --db "$DB" find --q иВаНоВ
python3 -m src.lab09.cli_students --db "$DB" update --fio "Иванов Иван Иванович" --gpa 4.6
python3 -m src.lab09.cli_students --db "$DB" remove --fio "Петрова Анна Сергеевна"
```

Вывод при запуске 3 декабря 2026 года:

```text
Добавлен: Иванов И.И. (БИВТ-26-6-2), 19 лет, GPA 4.30
Добавлен: Петрова А.С. (БИВТ-26-6-1), 20 лет, GPA 4.80
Иванов И.И. (БИВТ-26-6-2), 19 лет, GPA 4.30
Петрова А.С. (БИВТ-26-6-1), 20 лет, GPA 4.80
Иванов И.И. (БИВТ-26-6-2), 19 лет, GPA 4.30
Обновлён: Иванов Иван Иванович
Удалено записей: 1
```

![Добавление, сортировка, поиск, обновление и удаление](../../images/lab09/img01.png)

### Итоговый students.csv

Файл: [data/lab09/students.csv](../../data/lab09/students.csv).

```csv
fio,birthdate,group,gpa
Иванов Иван Иванович,2007-09-20,БИВТ-26-6-2,4.6
```

```bash
python3 -m src.lab09.cli_students list
python3 -m src.lab09.cli_students list --sort fio
cat data/lab09/students.csv
```

![Список, сортировка по ФИО и содержимое CSV](../../images/lab09/img02.png)

## Обработка ошибок

- Неверный GPA, дата, структура CSV или отсутствие студента при обновлении — сообщение в `stderr`, код возврата `1`.
- Ошибки аргументов argparse — код `2`.
- Успешная команда, в том числе пустой поиск или удаление нуля записей, — код `0`.

```bash
python3 -m src.lab09.cli_students add --fio "Сидоров Павел" --birthdate 2007-05-14 --group БИВТ-26-6-2 --gpa 7
python3 -m src.lab09.cli_students add --fio "Сидоров Павел" --birthdate 2003-02-30 --group БИВТ-26-6-2 --gpa 4
python3 -m src.lab09.cli_students update --fio "Несуществующий студент" --gpa 4
```

![Ошибки GPA, даты и обновления отсутствующей записи](../../images/lab09/img03.png)

## Проверка

```bash
python3 -m unittest discover -s tests -p test_lab09.py -q
```

Пройдены 25 тестов ЛР9: CSV, CRUD, валидация, граничные случаи, сохранность файла при ошибках и запуск CLI.

![Результат автоматических тестов](../../images/lab09/img04.png)

## Источники

- [Официальное задание](https://github.com/outtathe/python_bivt/tree/main/src/lab09).
- [Пример ЛР9](https://github.com/Margaritats8/python_labsMT/tree/main/src/lab9).
