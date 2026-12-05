"""Seed data for business: build."""

from __future__ import annotations

import zlib

from src.seed import catalog
from src.seed.business.calendar import _calendar
from src.seed.business.projects import _projects
from src.seed.business.tasks import _tasks
from src.seed.business.tickets import _customers, _tickets
from src.seed.support import reference
from src.seed.world import World
from src.seed.business.devices import _devices


def build(world: World) -> None:
    _customers(world)
    _projects(world)
    _tasks(world)
    _tickets(world)
    _orders(world)
    _devices(world)
    _calendar(world)


def _orders(world: World) -> None:
    from src.models.business import Order

    rng = world.rng.derive("orders")
    regions_by_code = {region.code: region for region in world.regions}
    customers_by_org: dict = {}
    for customer in world.customers:
        customers_by_org.setdefault(customer.organization_id, []).append(customer)
    departments_by_org: dict = {}
    for department in world.departments:
        departments_by_org.setdefault(department.organization_id, []).append(department)

    for index in range(world.scale.orders):
        organization = rng.pick(world.organizations)
        members = world.users_by_org.get(organization.id, [])
        customers = customers_by_org.get(organization.id, [])
        departments = departments_by_org.get(organization.id, [])
        status = rng.weighted(catalog.ORDER_STATUSES)

        placed = rng.recent(days=400)
        shipped = rng.between(placed, world.anchor) if status in ("SHIPPED", "DELIVERED") else None
        delivered = rng.between(shipped, world.anchor) if shipped and status == "DELIVERED" else None

        lines = []
        subtotal = 0.0
        for _ in range(rng.integer(1, 6)):
            name, unit_price, unit = rng.pick(catalog.PRODUCTS)
            quantity = rng.integer(1, 25)
            line_total = round(unit_price * quantity, 2)
            subtotal += line_total
            lines.append(
                {
                    "sku": _sku(name),
                    "name": name,
                    "unit": unit,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "total": line_total,
                }
            )

        discount = round(subtotal * rng.decimal(0, 0.15), 2) if rng.chance(0.3) else 0.0
        tax = round((subtotal - discount) * 0.21, 2)
        shipping = rng.money(0, 400, step=25) if rng.chance(0.5) else 0.0

        world.orders.append(
            Order(
                id=rng.uuid(),
                reference=reference("ORD", index + 1),
                status=status,
                payment_status=(
                    "REFUNDED" if status == "REFUNDED" else rng.weighted(catalog.PAYMENT_STATUSES)
                ),
                fulfilment_status={
                    "DELIVERED": "DELIVERED", "SHIPPED": "SHIPPED",
                    "CANCELLED": "CANCELLED", "REFUNDED": "RETURNED",
                }.get(status, "PENDING"),
                channel=rng.pick(catalog.ORDER_CHANNELS),
                customer_id=rng.pick(customers).id if customers else None,
                organization_id=organization.id,
                owner_id=rng.pick(members).id if members else None,
                region_id=regions_by_code[rng.pick(catalog.LOCATIONS)[2]].id,
                department_id=rng.pick(departments).id if departments else None,
                placed_at=placed,
                shipped_at=shipped,
                delivered_at=delivered,
                subtotal=round(subtotal, 2),
                tax=tax,
                shipping=shipping,
                discount=discount,
                total=round(subtotal - discount + tax + shipping, 2),
                currency=rng.pick(catalog.ORDER_CURRENCIES),
                item_count=sum(line["quantity"] for line in lines),
                items=lines,
                notes=rng.maybe("Customer asked for consolidated invoicing.", 0.2),
                created_at=placed,
            )
        )


def _sku(name: str) -> str:
    """A product's SKU, the same in every process.

    `hash()` of a string is salted per interpreter (PYTHONHASHSEED), so it gave
    every seed run different SKUs for the same product.
    """
    return f"SKU-{zlib.crc32(name.encode()) % 90000 + 10000}"
