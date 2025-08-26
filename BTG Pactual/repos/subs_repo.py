from repos.db import subs_table


def key(user_id: str, fund_id: str) -> dict:
    return {"userId": user_id, "fundId": fund_id}


def get(user_id: str, fund_id: str) -> dict | None:
    res = subs_table.get_item(Key=key(user_id, fund_id))
    return res.get("Item")


def put(user_id: str, fund_id: str, **attrs) -> dict:
    """
    Upsert de suscripción (por ejemplo al suscribir OPEN):
      status="ACTIVE", amount, createdAt=...
    """
    item = {"userId": user_id, "fundId": fund_id, **attrs}
    subs_table.put_item(Item=item)
    return item


def update_status(user_id: str, fund_id: str, new_status: str, **extra) -> dict:
    """
    Cambia solo estado y campos de auditoría, no pisa amount.
    """
    expr = ["#st = :st"]
    names = {"#st": "status"}
    values = {":st": new_status}
    for k, v in extra.items():
        expr.append(f"{k} = :{k}")
        values[f":{k}"] = v
    res = subs_table.update_item(
        Key=key(user_id, fund_id),
        UpdateExpression="SET " + ", ".join(expr),
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
        ReturnValues="ALL_NEW",
    )
    return res["Attributes"]
