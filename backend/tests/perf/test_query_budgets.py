"""SQL statement budgets per endpoint, and the N+1 detector — query budgets."""

from __future__ import annotations

import pytest

from tests.perf.conftest import PREFIX
from tests.perf.query_budgets_support import AUTH_FLOOR, BUDGETS, FLAT, MEASURE, _call, _fill  # noqa: F401

pytestmark = [pytest.mark.database]


@pytest.mark.parametrize(("method", "path", "body", "budget"), BUDGETS,
                         ids=[f"{m} {p.split('?')[0]}{' ' + b['resource_type'] if b else ''}" for m, p, b, _ in BUDGETS])
def test_statement_budget(client, as_persona, count_queries, sample_ids, method, path, body, budget):
    headers = as_persona("admin")
    target = _fill(path, sample_ids)
    if target is None:
        pytest.skip("no seeded row to address")
    _call(client, method, target, body, headers)  # warm: first-use lookups do not count
    with count_queries() as queries:
        response = _call(client, method, target, body, headers)
    assert response.status_code == 200, response.get_data(as_text=True)[:300]
    if MEASURE:
        print(f"\nMEASURE {queries.count:4d}  {method} {path}")
    assert queries.count <= budget, (
        f"{method} {path} sent {queries.count} statements (budget {budget}):\n{queries.report()}"
    )


def test_auth_overhead_is_constant(client, as_persona, count_queries):
    """The fixed cost of being signed in: no handler queries, just the principal."""
    headers = as_persona("user")
    client.get(f"{PREFIX}/favorites", headers=headers)
    with count_queries() as queries:
        client.get(f"{PREFIX}/favorites", headers=headers)
    # favorites itself is one SELECT
    assert queries.count - 1 <= AUTH_FLOOR, queries.report()


def test_a_request_does_not_write_the_users_row(client, as_persona, count_queries):
    """`last_login_at` is written at most once a minute, not on every call.

    Every request of a person used to UPDATE their `users` row; with many
    requests in flight for one account they queued on that row's lock, which
    is what stalled the 1000-user load test.
    """
    headers = as_persona("analyst")
    client.get(f"{PREFIX}/favorites", headers=headers)
    with count_queries() as queries:
        for _ in range(3):
            client.get(f"{PREFIX}/favorites", headers=headers)
    writes = [s for s in queries.statements if s.startswith("UPDATE users ")]
    assert writes == [], queries.report()


@pytest.mark.parametrize(("method", "path", "body"), FLAT,
                         ids=[f"{m} {p.split('?')[0]}{i}" for i, (m, p, _b) in enumerate(FLAT)])
def test_no_n_plus_one(client, as_persona, count_queries, method, path, body):
    headers = as_persona("admin")
    counts = {}
    for size in (2, 100):
        target = path.format(n=size)
        payload = body(size) if body else None
        _call(client, method, target, payload, headers)
        with count_queries() as queries:
            response = _call(client, method, target, payload, headers)
        assert response.status_code == 200, response.get_data(as_text=True)[:300]
        counts[size] = queries
    small, large = counts[2], counts[100]
    assert large.count <= small.count, (
        f"{method} {path}: {small.count} statements for 2 rows, {large.count} for 100 — a query per row\n"
        f"{large.report()}"
    )
