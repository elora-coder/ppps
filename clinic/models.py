"""Сутності модуля: обладнання, клієнт, оренда."""
from dataclasses import dataclass
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

from clinic.errors import NotRentedError, ReturnBeforeIssueError

DEPOSIT_RATE = Decimal("0.20")
CENT = Decimal("0.01")


@dataclass(frozen=True)
class Equipment:
    serial: str
    name: str
    value: Decimal

    def deposit(self) -> Decimal:
        """Застава: 20 % вартості, округлена до копійок."""
        return (self.value * DEPOSIT_RATE).quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Client:
    name: str
    phone: str


@dataclass
class Rental:
    equipment: Equipment
    client: Client
    issued_at: datetime
    deposit: Decimal
    returned_at: datetime | None = None

    def is_active(self) -> bool:
        return self.returned_at is None

    def close(self, at: datetime) -> Decimal:
        """Закриває оренду й повертає заставу, яку треба віддати клієнту."""
        if not self.is_active():
            raise NotRentedError(f"Оренда {self.equipment.serial} уже закрита")
        if at < self.issued_at:
            raise ReturnBeforeIssueError(
                f"Повернення {at:%Y-%m-%d %H:%M} раніше за видачу {self.issued_at:%Y-%m-%d %H:%M}"
            )
        self.returned_at = at
        return self.deposit
