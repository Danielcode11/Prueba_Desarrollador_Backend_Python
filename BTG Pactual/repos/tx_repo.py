from repos.db import tx_table


def put(user_id: str, tx: dict) -> dict:
    """
    Espera tx con: txId, type (OPEN/CANCEL), fundId, amount, ts (ISO8601), opcionalmente más campos.
    La SK es ts: úsala con prefijo 'ts#' si quieres ordenar y filtrar por rango.
    """
    item = {"userId": user_id, "ts": tx["ts"], **tx}
    tx_table.put_item(Item=item)
    return item


def list(user_id: str, from_iso: str | None, to_iso: str | None) -> list[dict]:
    """
    Query por rango de sort-key (ts).
    Usa KeyConditionExpression para pedir de 'from' a 'to' (inclusive/exclusive).
    """
    from boto3.dynamodb.conditions import Key
    key_expr = Key("userId").eq(user_id)
    if from_iso and to_iso:
        key_expr = key_expr & Key("ts").between(from_iso, to_iso)
    elif from_iso:
        key_expr = key_expr & Key("ts").gte(from_iso)
    elif to_iso:
        key_expr = key_expr & Key("ts").lte(to_iso)
    res = tx_table.query(KeyConditionExpression=key_expr)
    items = res.get("Items", [])
    while "LastEvaluatedKey" in res:
        res = tx_table.query(
            KeyConditionExpression=key_expr,
            ExclusiveStartKey=res["LastEvaluatedKey"]
        )
        items.extend(res.get("Items", []))
    return items
