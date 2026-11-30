"""Пункт прокату: видача, повернення, перелік обладнання в оренді."""
from datetime import datetime
from decimal import Decimal

from clinic.errors import EquipmentBusyError, NotRentedError
from clinic.models import Client, Equipment, Rental


class RentalDesk:
    def __init__(self) -> None:
        self.rentals: list[Rental] = []

    def issue(self, equipment: Equipment, client: Client, at: datetime) -> Rental:
        """Видає обладнання в оренду із заставою 20 % вартості."""
        busy = self._active_for(equipment)
        if busy is not None:
            raise EquipmentBusyError(
                f"Одиниця {equipment.serial} уже в оренді у клієнта {busy.client.name}"
            )
        rental = Rental(equipment, client, at, equipment.deposit())
        self.rentals.append(rental)
        return rental

    def accept_return(self, equipment: Equipment, at: datetime) -> Decimal:
        """Приймає повернення і повертає заставу, яку треба віддати клієнту."""
        rental = self._active_for(equipment)
        if rental is None:
            raise NotRentedError(f"Одиниця {equipment.serial} не в оренді")
        return rental.close(at)

    def active_rentals(self) -> list[Rental]:
        return [rental for rental in self.rentals if rental.is_active()]

    def _active_for(self, equipment: Equipment) -> Rental | None:
        for rental in self.rentals:
            if rental.is_active() and rental.equipment == equipment:
                return rental
        return None
