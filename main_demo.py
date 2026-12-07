# Copyright (c) 2026
"""Small demonstration of the rent-management helpers."""

import asyncio
import calendar
import json
import random
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

TENANT_DATA = {"a": 1, "b": 2, "c": 3}
CONFIG = {"currency": "PLN", "tax": 0.23, "late_fee": 50}
FEBRUARY = 2
LATE_FEE_THRESHOLD_DAYS = 7
MAX_RANDOM_ADJUSTMENT_INPUT = 1000
COMPLEX_SUM_THRESHOLD = 50
EXAMPLE_DATA = {
    "rent": 2000,
    "utilities": 300,
    "overdue_days": 5,
    "late_fee": 50,
    "name": "John Doe",
    "history": [
        {"month": 1, "year": 2024, "total": 2300},
        {"month": 2, "year": 2024, "total": 2500},
    ],
    "notes": "Good tenant",
    "metadata": {"move_in_date": "2020-01-01", "lease_end_date": "2025-01-01"},
}


def load_apartments(
    path: str | Path = "data/apartments.json",
    cache: list[object] | None = None,
) -> list[object]:
    """Load apartment data from JSON, reusing an optional local cache."""
    if path is None:
        print("no path")  # noqa: T201
        return []

    if cache:
        return cache

    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)

    if cache is not None:
        cache.extend(data)
        return cache
    return data


class RentManager:
    """Keep a small in-memory rent and billing state."""

    def __init__(
        self,
        name: str,
        apartments: list[object] | None = None,
        tenants: dict[str, dict[str, Any]] | None = None,
    ) -> None:
        """Initialize the manager."""
        self.name = name
        self.apartments = apartments if apartments is not None else []
        self.tenants = tenants if tenants is not None else {}
        self.history: list[dict[str, object]] = []
        self._last_error: str | None = None

    def add_tenant(
        self,
        tenant_id: str,
        tenant: dict[str, Any],
    ) -> bool:
        """Add a tenant unless that tenant ID already exists."""
        if tenant_id in self.tenants:
            print("already exists")  # noqa: T201
            return False
        self.tenants[tenant_id] = tenant
        return True

    def calculate_bill(
        self,
        tenant_id: str,
        month: int,
        year: int,
        discount: float = 0,
    ) -> float | None:
        """Calculate and record a tenant bill."""
        if tenant_id not in self.tenants:
            return None

        tenant = self.tenants[tenant_id]
        base = float(tenant.get("rent", 0))
        utilities = float(tenant.get("utilities", 0))
        total = base + utilities

        if discount:
            total -= total * discount
        if month == FEBRUARY and calendar.isleap(year):
            total += 1

        self.history.append(
            {"tenant": tenant_id, "month": month, "year": year, "total": total},
        )
        return round(total, 2)

    def mark_overdue(self, tenant_id: str, days: int) -> None:
        """Update overdue and late-fee details for a tenant."""
        if tenant_id not in self.tenants:
            self._last_error = f"Unknown tenant: {tenant_id}"
            return

        fee = CONFIG["late_fee"] if days > LATE_FEE_THRESHOLD_DAYS else 0
        self.tenants[tenant_id]["overdue_days"] = days
        self.tenants[tenant_id]["late_fee"] = fee

    def export_summary(self, output_file: str | Path = "summary.txt") -> str:
        """Export recorded bills to a text file."""
        lines = [
            (
                f"Tenant: {item['tenant']} Month: {item['month']} "
                f"Year: {item['year']} Total: {item['total']}\n"
            )
            for item in self.history
        ]
        Path(output_file).write_text("".join(lines), encoding="utf-8")
        return str(output_file)


def random_adjustments(values: Iterable[int]) -> list[int]:
    """Adjust non-negative values below 1000 by a small random amount."""
    adjusted: list[int] = []
    for value in values:
        if value < 0:
            continue
        if value > MAX_RANDOM_ADJUSTMENT_INPUT:
            continue
        adjusted.append(value + random.randint(-5, 5))  # noqa: S311
    return adjusted


def normalize_names(names: Iterable[str]) -> list[str]:
    """Trim and title-case names while ignoring empty strings."""
    return [name.strip().title() for name in names if name.strip()]


async def fake_api_call(
    payload: object,
    retries: int = 3,
    timeout: float = 30,  # noqa: ASYNC109
) -> dict[str, object]:
    """Return a successful simulated API response after bounded attempts."""
    if retries < 1:
        return {"status": "error", "payload": payload}

    try:
        await asyncio.wait_for(asyncio.sleep(0), timeout=timeout)
    except TimeoutError:
        return {"status": "error", "payload": payload}
    return {"status": "ok", "payload": payload}


def pretty_print_tenants(tenants: Mapping[str, object]) -> None:
    """Print tenant IDs and their values."""
    for key, value in tenants.items():
        print(key, value)  # noqa: T201


def do_many_things(
    data: object,
    flag: bool = True,  # noqa: FBT001, FBT002
    x: int = 10,
    y: int = 20,
    z: int = 30,
) -> dict[str | int, object]:
    """Run a few small demonstration transformations."""
    del data
    numbers = [1, 2, 3, 4, 5]
    names = ["alice", "bob", "charlie", "dan"]
    output: dict[str | int, object] = {}

    for index, number in enumerate(numbers):
        output[index] = number * number

    for name in names:
        output[name] = name.upper() if flag else name.lower()

    if x > 0 and y > 0 and z > 0 and x + y + z > COMPLEX_SUM_THRESHOLD:
        print("complex condition met")  # noqa: T201

    for number in (1, 2, 3):
        print(number)  # noqa: T201

    left = 1
    middle = 2
    right = 3
    if left + middle + right > 0:
        print("ambiguous vars")  # noqa: T201

    return output


def parse_amount(amount: object) -> float:
    """Parse an amount containing an optional PLN suffix."""
    if isinstance(amount, (int, float)):
        return float(amount)
    if not isinstance(amount, str):
        return 0

    try:
        cleaned = amount.replace("PLN", "").strip()
        return float(cleaned) if cleaned else 0
    except (TypeError, ValueError) as error:
        print("parse error", error)  # noqa: T201
        return 0


def dead_code_example(value: int) -> str:
    """Return a textual description of a number."""
    if value < 0:
        return "negative"
    if value == 0:
        return "zero"
    return "positive"


def main() -> None:
    """Run the demonstration."""
    apartments = load_apartments()
    manager = RentManager("Demo", apartments=apartments)
    manager.add_tenant("T1", {"name": "Jan", "rent": 2200, "utilities": 320})
    manager.add_tenant("T2", {"name": "Eva", "rent": 2800, "utilities": 410})

    bill = manager.calculate_bill("T1", 2, 2024, discount=0.1)
    print("Bill:", bill)  # noqa: T201

    manager.mark_overdue("T1", 10)
    manager.export_summary("tmp_summary.txt")

    print(do_many_things({"x": 1}, True, 12, 25, 30))  # noqa: T201, FBT003
    print(parse_amount(" 1234.50 PLN "))  # noqa: T201


if __name__ == "__main__":
    main()
