"""Демонстрація трьох юз-кейсів модуля прокату медичного обладнання."""
from datetime import datetime
from decimal import Decimal

from clinic.errors import RentalError
from clinic.models import Client, Equipment
from clinic.rental import RentalDesk


def money(amount: Decimal) -> str:
    return f"{amount:.2f} грн"


def show_active(desk: RentalDesk) -> None:
    active = desk.active_rentals()
    if not active:
        print("  Обладнання в оренді відсутнє")
    for rental in active:
        print(
            f"  {rental.equipment.serial} {rental.equipment.name}, "
            f"клієнт {rental.client.name}, з {rental.issued_at:%d.%m.%Y %H:%M}, "
            f"застава {money(rental.deposit)}"
        )


def main() -> None:
    desk = RentalDesk()
    pump = Equipment("INV-001", "Інфузійний насос", Decimal("25000"))
    concentrator = Equipment("INV-002", "Кисневий концентратор", Decimal("40000"))
    ivanenko = Client("Іваненко О.", "+380 67 111 22 33")
    petrenko = Client("Петренко М.", "+380 50 444 55 66")

    print("Юз-кейс 1. Видати обладнання в оренду")
    for equipment, client, at in (
        (pump, ivanenko, datetime(2026, 12, 1, 10, 0)),
        (concentrator, petrenko, datetime(2026, 12, 1, 11, 30)),
    ):
        rental = desk.issue(equipment, client, at)
        print(
            f"  Видано {equipment.name} {equipment.serial} клієнту {client.name}, "
            f"застава {money(rental.deposit)} від вартості {money(equipment.value)}"
        )
    try:
        desk.issue(pump, petrenko, datetime(2026, 12, 1, 12, 0))
    except RentalError as error:
        print(f"  Порушення правила: {error}")

    print("Юз-кейс 2. Прийняти повернення")
    refund = desk.accept_return(pump, datetime(2026, 12, 4, 9, 15))
    print(f"  Повернено {pump.name} {pump.serial}, клієнту віддано заставу {money(refund)}")

    print("Юз-кейс 3. Показати обладнання в оренді")
    show_active(desk)


if __name__ == "__main__":
    main()
