import uuid, datetime as dt
from repos import users_repo, funds_repo, subs_repo, tx_repo
from notif.sender import notify


def _now(): return dt.datetime.utcnow().isoformat()


def subscribe_service(user_id: str, fund_id: str, amount: int):
    user = users_repo.get(user_id)
    fund = funds_repo.get(fund_id)
    if amount < fund["minAmount"]:
        raise ValueError(f"El monto mínimo es {fund['minAmount']}")
    if user["balance"] < amount:
        raise ValueError(f"No tiene saldo disponible para vincularse al fondo {fund['name']}")
    # upsert subscription
    subs_repo.put(user_id, fund_id, status="ACTIVE", amount=amount, createdAt=_now())
    # debit
    users_repo.update_balance(user_id, -amount)
    # tx
    tx = {"txId": str(uuid.uuid4()), "type": "OPEN", "fundId": fund_id, "amount": amount, "ts": _now()}
    tx_repo.put(user_id, tx)
    notify(user, f"Suscripción al fondo {fund['name']} por {amount} COP")
    return tx


def cancel_service(user_id: str, fund_id: str):
    sub = subs_repo.get(user_id, fund_id)
    if not sub or sub["status"] != "ACTIVE":
        raise ValueError("No existe suscripción activa a ese fondo")
    subs_repo.update_status(user_id, fund_id, "CANCELLED", cancelledAt=_now())
    users_repo.update_balance(user_id, +sub["amount"])
    tx = {"txId": str(uuid.uuid4()), "type": "CANCEL", "fundId": fund_id, "amount": sub["amount"], "ts": _now()}
    tx_repo.put(user_id, tx)
    user = users_repo.get(user_id)
    fund = funds_repo.get(fund_id)
    notify(user, f"Cancelaste la suscripción al fondo {fund['name']}. Reintegrados {sub['amount']} COP")
    return tx


def list_transactions(user_id: str, from_iso: str | None, to_iso: str | None):
    return tx_repo.list(user_id, from_iso, to_iso)


def list_funds():
    return list(funds_repo.list_all())
