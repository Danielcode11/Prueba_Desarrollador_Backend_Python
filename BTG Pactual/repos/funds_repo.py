from repos.db import funds_table


def get(fund_id: str) -> dict:
    res = funds_table.get_item(Key={"fundId": fund_id})
    item = res.get("Item")
    if not item:
        raise ValueError("Fondo no existe")
    return item


def list_all() -> list[dict]:
    # Si el catálogo es pequeño, scan es aceptable en la prueba.
    # En producción, podrías cachearlo en memoria o SSM Parameter Store.
    items = []
    res = funds_table.scan()
    items.extend(res.get("Items", []))
    while "LastEvaluatedKey" in res:
        res = funds_table.scan(ExclusiveStartKey=res["LastEvaluatedKey"])
        items.extend(res.get("Items", []))
    return items


def seed_if_empty(seed: list[dict]) -> None:
    # Semilla idempotente básica: inserta solo si no existe.
    from botocore.exceptions import ClientError
    with funds_table.meta.client.batch_writer(TableName=funds_table.name) as bw:
        for f in seed:
            try:
                funds_table.put_item(Item=f, ConditionExpression="attribute_not_exists(fundId)")
            except ClientError as e:
                if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                    raise
