from datetime import datetime
from decimal import Decimal

import pytest

from clinic.errors import EquipmentBusyError, NotRentedError, ReturnBeforeIssueError
from clinic.models import Client, Equipment
from clinic.rental import RentalDesk

T0 = datetime(2026, 12, 1, 10, 0)


@pytest.fixture
def pump():
    return Equipment("INV-001", "Інфузійний насос", Decimal("25000"))


@pytest.fixture
def concentrator():
    return Equipment("INV-002", "Кисневий концентратор", Decimal("40000"))


@pytest.fixture
def ivanenko():
    return Client("Іваненко О.", "+380 67 111 22 33")


@pytest.fixture
def petrenko():
    return Client("Петренко М.", "+380 50 444 55 66")


def test_issue_creates_active_rental_with_deposit(pump, ivanenko):
    desk = RentalDesk()

    rental = desk.issue(pump, ivanenko, T0)

    assert rental.equipment == pump
    assert rental.client == ivanenko
    assert rental.issued_at == T0
    assert rental.deposit == Decimal("5000.00")
    assert rental.is_active()


def test_accept_return_closes_rental_and_gives_back_deposit(pump, ivanenko):
    desk = RentalDesk()
    desk.issue(pump, ivanenko, T0)
    back = datetime(2026, 12, 4, 9, 15)

    refund = desk.accept_return(pump, back)

    assert refund == Decimal("5000.00")
    assert desk.active_rentals() == []
    assert desk.rentals[0].returned_at == back


def test_active_rentals_lists_only_equipment_in_rent(pump, concentrator, ivanenko, petrenko):
    desk = RentalDesk()
    desk.issue(pump, ivanenko, T0)
    second = desk.issue(concentrator, petrenko, T0)
    desk.accept_return(pump, datetime(2026, 12, 2, 10, 0))

    assert desk.active_rentals() == [second]


def test_unit_in_rent_cannot_be_issued_again(pump, ivanenko, petrenko):
    desk = RentalDesk()
    desk.issue(pump, ivanenko, T0)

    with pytest.raises(EquipmentBusyError, match="INV-001"):
        desk.issue(pump, petrenko, datetime(2026, 12, 1, 12, 0))


def test_return_of_unit_not_in_rent_is_rejected(pump):
    desk = RentalDesk()

    with pytest.raises(NotRentedError):
        desk.accept_return(pump, T0)


def test_return_before_issue_is_rejected(pump, ivanenko):
    desk = RentalDesk()
    desk.issue(pump, ivanenko, T0)

    with pytest.raises(ReturnBeforeIssueError):
        desk.accept_return(pump, datetime(2026, 12, 1, 9, 59))


def test_boundary_deposit_is_exactly_20_percent_of_value(ivanenko):
    desk = RentalDesk()
    exact = Equipment("INV-010", "Тонометр", Decimal("100.00"))
    rounded = Equipment("INV-011", "Пульсоксиметр", Decimal("33.33"))

    assert desk.issue(exact, ivanenko, T0).deposit == Decimal("20.00")
    assert desk.issue(rounded, ivanenko, T0).deposit == Decimal("6.67")


def test_boundary_unit_can_be_issued_at_the_very_moment_of_return(pump, ivanenko, petrenko):
    desk = RentalDesk()
    desk.issue(pump, ivanenko, T0)
    moment = datetime(2026, 12, 3, 15, 0)
    desk.accept_return(pump, moment)

    second = desk.issue(pump, petrenko, moment)

    assert second.is_active()
    assert desk.active_rentals() == [second]


def test_boundary_return_exactly_at_issue_time_is_allowed(pump, ivanenko):
    desk = RentalDesk()
    desk.issue(pump, ivanenko, T0)

    refund = desk.accept_return(pump, T0)

    assert refund == Decimal("5000.00")
    assert desk.active_rentals() == []
