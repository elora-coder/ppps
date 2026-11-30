"""Винятки модуля прокату медичного обладнання."""


class RentalError(Exception):
    """Базовий виняток модуля."""


class EquipmentBusyError(RentalError):
    """Одиниця обладнання вже в оренді."""


class NotRentedError(RentalError):
    """Одиниця обладнання не в оренді, приймати повернення нічого."""


class ReturnBeforeIssueError(RentalError):
    """Час повернення раніше за час видачі."""
