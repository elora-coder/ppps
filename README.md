# Прокат медичного обладнання

Практикум 04 з дисципліни «Принципи побудови програмних систем», варіант 17.
Модуль медичної системи, який видає обладнання в оренду клієнтам, приймає його назад і показує, що зараз в оренді.

## Правило модуля

- Застава дорівнює 20 % вартості обладнання, округлена до копійок.
- Одна одиниця обладнання одночасно входить не більше ніж в одну оренду.

## Юз-кейси

| № | Юз-кейс | Метод |
|---|---------|-------|
| 1 | Видати обладнання в оренду | `RentalDesk.issue` |
| 2 | Прийняти повернення | `RentalDesk.accept_return` |
| 3 | Показати обладнання в оренді | `RentalDesk.active_rentals` |

Порушення правила: спроба видати одиницю, яка вже в оренді, дає `EquipmentBusyError`.

## Діаграма класів

```mermaid
classDiagram
    class Equipment {
        +serial: str
        +name: str
        +value: Decimal
        +deposit() Decimal
    }
    class Client {
        +name: str
        +phone: str
    }
    class Rental {
        +issued_at: datetime
        +deposit: Decimal
        +returned_at: datetime
        +is_active() bool
        +close(at: datetime) Decimal
    }
    class RentalDesk {
        +rentals: list~Rental~
        +issue(equipment, client, at) Rental
        +accept_return(equipment, at) Decimal
        +active_rentals() list~Rental~
    }
    RentalDesk "1" *-- "0..*" Rental : rentals
    Rental "0..*" --> "1" Equipment : equipment
    Rental "0..*" --> "1" Client : client
    RentalDesk ..> Equipment : параметр
    RentalDesk ..> Client : параметр
    note for Rental "Одна одиниця обладнання має не більше однієї активної оренди"
```

*Рисунок 1 — Діаграма класів модуля прокату медичного обладнання*

Те саме зображенням: [docs/class-diagram.png](docs/class-diagram.png).

### Класи

| Клас | Призначення |
|------|-------------|
| `Equipment` | Одиниця обладнання з інвентарним номером, назвою і вартістю. Обчислює заставу. |
| `Client` | Клієнт, який бере обладнання. |
| `Rental` | Одна оренда: хто, що, коли взяв, яка застава, коли повернув. Закривається методом `close`. |
| `RentalDesk` | Пункт прокату. Зберігає оренди, видає обладнання, приймає повернення, показує активні оренди. |

### Зв'язки

| Зв'язок | Вид | Кратність | Пояснення |
|---------|-----|-----------|-----------|
| `RentalDesk` — `Rental` | композиція | 1 до 0..* | Оренди створює і зберігає пункт прокату. Без нього вони не існують. |
| `Rental` — `Equipment` | асоціація | 0..* до 1 | За весь час обладнання може мати багато оренд, але активна лише одна. |
| `Rental` — `Client` | асоціація | 0..* до 1 | Клієнт може брати обладнання багато разів. |
| `RentalDesk` — `Equipment`, `Client` | залежність | немає | Передаються параметрами методів `issue` і `accept_return`. |

Винятки `RentalError`, `EquipmentBusyError`, `NotRentedError`, `ReturnBeforeIssueError` лежать у `clinic/errors.py` і на діаграмі не показані.

## Прийняті рішення

- Класи нічого не друкують і не читають з клавіатури. Це робить лише `main.py`.
- Час приходить параметром `at`. Класи не викликають `datetime.now()`.
- Гроші зберігаються як `Decimal`. Округлення до копійок за правилом half up.
- Повернення віддає клієнту заставу повністю. Пошкодження обладнання модуль не розглядає.
- Оренду можна закрити в той самий момент, коли її відкрито. Видати одиницю знову можна в момент її повернення.

## Структура репозиторію

```text
medical-equipment-rental/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .dockerignore
├── Dockerfile
├── README.md
├── main.py
├── pytest.ini
├── requirements-dev.txt
├── clinic/
│   ├── errors.py
│   ├── models.py
│   └── rental.py
├── docs/
│   ├── class-diagram.mmd
│   └── class-diagram.png
└── tests/
    └── test_rental.py
```

## Запуск

Для модуля сторонні бібліотеки не потрібні. Потрібен Python 3.10 або новіший.

```bash
python main.py
```

Приклад виводу:

```text
Юз-кейс 1. Видати обладнання в оренду
  Видано Інфузійний насос INV-001 клієнту Іваненко О., застава 5000.00 грн від вартості 25000.00 грн
  Видано Кисневий концентратор INV-002 клієнту Петренко М., застава 8000.00 грн від вартості 40000.00 грн
  Порушення правила: Одиниця INV-001 уже в оренді у клієнта Іваненко О.
Юз-кейс 2. Прийняти повернення
  Повернено Інфузійний насос INV-001, клієнту віддано заставу 5000.00 грн
Юз-кейс 3. Показати обладнання в оренді
  INV-002 Кисневий концентратор, клієнт Петренко М., з 01.12.2026 11:30, застава 8000.00 грн
```

## Тести

```bash
pip install -r requirements-dev.txt
pytest
```

| Тест | Що перевіряє |
|------|--------------|
| `test_issue_creates_active_rental_with_deposit` | Юз-кейс 1 |
| `test_accept_return_closes_rental_and_gives_back_deposit` | Юз-кейс 2 |
| `test_active_rentals_lists_only_equipment_in_rent` | Юз-кейс 3 |
| `test_unit_in_rent_cannot_be_issued_again` | Порушення правила, `EquipmentBusyError` |
| `test_return_of_unit_not_in_rent_is_rejected` | Порушення, `NotRentedError` |
| `test_return_before_issue_is_rejected` | Порушення, `ReturnBeforeIssueError` |
| `test_boundary_deposit_is_exactly_20_percent_of_value` | Межа: застава рівно 20 % і округлення |
| `test_boundary_unit_can_be_issued_at_the_very_moment_of_return` | Межа: видача рівно в момент повернення |
| `test_boundary_return_exactly_at_issue_time_is_allowed` | Межа: повернення рівно в момент видачі |

Тести викликають класи модуля напряму, без `main.py`.

## CI

Конвеєр описано в `.github/workflows/ci.yml` (GitHub Actions). Він запускається
на кожен push у `main` і на кожен pull request у `main`.

| Стадія | Що робить |
|--------|-----------|
| `test` | ставить залежності з `requirements-dev.txt` і запускає `pytest` |
| `build` | збирає Docker-образ із `Dockerfile` і запускає його один раз; виконується лише після успішної стадії `test` |

Локальна перевірка образу:

```bash
docker build -t clinic-rental .
docker run --rm clinic-rental
```

Вивід `docker run` збігається з виводом `python main.py`. Тести та файли
розробки в образ не потрапляють (див. `.dockerignore`).