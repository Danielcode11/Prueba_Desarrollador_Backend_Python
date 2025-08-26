import pytest
from services.core import subscribe_service, cancel_service


class FakeUsers:
    def __init__(self):
        self.data = {"u1": {"userId": "u1", "balance": 500_000, "email": "a@b.c"}}

    def get(self, uid): return self.data[uid]

    def update_balance(self, uid, delta):
        new = self.data[uid]["balance"] + delta
        if new < 0: raise ValueError("Saldo insuficiente")
        self.data[uid]["balance"] = new
        return self.data[uid]


class FakeFunds:
    def get(self, fid): return {"fundId": fid, "name": "FDO-ACCIONES", "minAmount": 250_000}

    def list_all(self): return [self.get("1")]


class FakeSubs:
    def __init__(self): self.db = {}

    def get(self, u, f): return self.db.get((u, f))

    def put(self, u, f, **a): self.db[(u, f)] = {"userId": u, "fundId": f, **a}; return self.db[(u, f)]

    def update_status(self, u, f, st, **a): self.db[(u, f)]["status"] = st; return self.db[(u, f)]


class FakeTx:
    def __init__(self): self.data = []

    def put(self, u, tx): self.data.append(tx); return tx

    def list(self, u, f, t): return self.data


class FakeNotif:
    def __init__(self): self.sent = []

    def __call__(self, u, msg): self.sent.append((u["userId"], msg))


def make_context():
    return {
        "users_repo": FakeUsers(),
        "funds_repo": FakeFunds(),
        "subs_repo": FakeSubs(),
        "tx_repo": FakeTx(),
        "notify": FakeNotif()
    }


def test_subscribe_ok(monkeypatch):
    ctx = make_context()
    monkeypatch.setitem(globals(), "users_repo", ctx["users_repo"])
    monkeypatch.setitem(globals(), "funds_repo", ctx["funds_repo"])
    monkeypatch.setitem(globals(), "subs_repo", ctx["subs_repo"])
    monkeypatch.setitem(globals(), "tx_repo", ctx["tx_repo"])
    monkeypatch.setitem(globals(), "notify", ctx["notify"])
    tx = subscribe_service("u1", "1", 300_000)
    assert tx["type"] == "OPEN"
    assert ctx["users_repo"].get("u1")["balance"] == 200_000


def test_subscribe_insufficient_balance(monkeypatch):
    ctx = make_context()
    ctx["users_repo"].data["u1"]["balance"] = 100_000
    monkeypatch.setitem(globals(), "users_repo", ctx["users_repo"])
    monkeypatch.setitem(globals(), "funds_repo", ctx["funds_repo"])
    with pytest.raises(ValueError) as e:
        subscribe_service("u1", "1", 250_000)
    assert "No tiene saldo disponible" in str(e.value)


def test_cancel(monkeypatch):
    ctx = make_context()
    monkeypatch.setitem(globals(), "users_repo", ctx["users_repo"])
    monkeypatch.setitem(globals(), "funds_repo", ctx["funds_repo"])
    monkeypatch.setitem(globals(), "subs_repo", ctx["subs_repo"])
    monkeypatch.setitem(globals(), "tx_repo", ctx["tx_repo"])
    monkeypatch.setitem(globals(), "notify", ctx["notify"])
    # Suscribir primero
    subscribe_service("u1", "1", 250_000)
    tx = cancel_service("u1", "1")
    assert tx["type"] == "CANCEL"
    assert ctx["users_repo"].get("u1")["balance"] == 500_000
