"""
Property-based tests for the Banking System REST API (task 5.2).

These tests exercise the real API + database, so PostgreSQL must be
running first (see ./setup.sh). If it isn't reachable, the tests are
skipped automatically (see tests/conftest.py).

Run with: pytest tests/test_api.py -v
"""
from decimal import Decimal

from hypothesis import HealthCheck, given, settings, strategies as st

api_settings = settings(
    max_examples=10,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)

names = st.text(min_size=1, max_size=100).filter(lambda s: "\x00" not in s)
balances = st.decimals(
    min_value=Decimal("0"),
    max_value=Decimal("999999999999.99"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)


def account_payload(name, email, balance):
    return {"name": name, "email": email, "balance": str(balance)}


# --- Property 3: Create-Read Round Trip ---

@given(name=names, email=st.emails(), balance=balances)
@api_settings
def test_create_read_round_trip(client, name, email, balance):
    created = client.post("/api/v1/accounts", json=account_payload(name, email, balance))
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == name
    assert Decimal(str(body["balance"])) == balance

    fetched = client.get(f"/api/v1/accounts/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == body

    client.delete(f"/api/v1/accounts/{body['id']}")


# --- Property 4: Update Round Trip ---

@given(name=names, email=st.emails(), balance=balances, new_name=names, new_balance=balances)
@api_settings
def test_update_round_trip(client, name, email, balance, new_name, new_balance):
    created = client.post("/api/v1/accounts", json=account_payload(name, email, balance)).json()

    updated = client.put(
        f"/api/v1/accounts/{created['id']}",
        json=account_payload(new_name, email, new_balance),
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == new_name

    fetched = client.get(f"/api/v1/accounts/{created['id']}").json()
    assert fetched["name"] == new_name
    assert Decimal(str(fetched["balance"])) == new_balance

    client.delete(f"/api/v1/accounts/{created['id']}")


# --- Property 5: Delete Removes Account ---

@given(name=names, email=st.emails(), balance=balances)
@api_settings
def test_delete_removes_account(client, name, email, balance):
    created = client.post("/api/v1/accounts", json=account_payload(name, email, balance)).json()

    delete_resp = client.delete(f"/api/v1/accounts/{created['id']}")
    assert delete_resp.status_code == 204

    fetched = client.get(f"/api/v1/accounts/{created['id']}")
    assert fetched.status_code == 404


# --- Property 6: Non-Existent ID Returns 404 ---

@given(account_id=st.integers(min_value=1_000_000, max_value=2_000_000))
@api_settings
def test_nonexistent_id_returns_404(client, account_id):
    payload = account_payload("Nobody", "nobody@example.com", Decimal("1.00"))
    assert client.get(f"/api/v1/accounts/{account_id}").status_code == 404
    assert client.put(f"/api/v1/accounts/{account_id}", json=payload).status_code == 404
    assert client.patch(f"/api/v1/accounts/{account_id}", json={"name": "X"}).status_code == 404
    assert client.delete(f"/api/v1/accounts/{account_id}").status_code == 404


# --- Property 7: List Returns All Accounts ---

@given(
    accounts=st.lists(
        st.tuples(names, st.emails(), balances),
        min_size=1,
        max_size=5,
        unique_by=lambda t: t[1],
    )
)
@api_settings
def test_list_returns_all_accounts(client, accounts):
    created_ids = []
    for name, email, balance in accounts:
        resp = client.post("/api/v1/accounts", json=account_payload(name, email, balance))
        assert resp.status_code == 201
        created_ids.append(resp.json()["id"])

    listed_ids = {a["id"] for a in client.get("/api/v1/accounts").json()}
    assert set(created_ids) <= listed_ids

    for account_id in created_ids:
        client.delete(f"/api/v1/accounts/{account_id}")


# --- Property 8: Teardown Clears All Data ---

def test_teardown_clears_all_data(client):
    client.post(
        "/api/v1/accounts",
        json=account_payload("Teardown Test", "teardown@example.com", Decimal("50.00")),
    )
    assert client.get("/api/v1/accounts").json()

    resp = client.delete("/api/v1/admin/teardown")
    assert resp.status_code == 204
    assert client.get("/api/v1/accounts").json() == []
