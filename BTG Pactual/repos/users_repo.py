from decimal import Decimal
from botocore.exceptions import ClientError
from repos.db import users_table


def get(user_id: str) -> dict:
    res = users_table.get_item(Key={"userId": user_id})
    return res.get("Item")


def create_if_absent(user_id: str, name: str, email: str | None, phone: str | None,
                     notif_preference: str = "email", initial_balance: int = 500_000) -> dict:
    try:
        users_table.put_item(
            Item={
                "userId": user_id,
                "name": name,
                "email": email,
                "phone": phone,
                "notifPreference": notif_preference,
                "balance": Decimal(initial_balance),
            },
            ConditionExpression="attribute_not_exists(userId)"
        )
        return get(user_id)
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return get(user_id)
        raise


def update_balance(user_id: str, delta: int) -> dict:
    """
    Suma/resta al balance de forma ATÓMICA (usa Number/Decimal).
    Falla si el balance resultante sería negativo.
    """
    from decimal import Decimal
    try:
        res = users_table.update_item(
            Key={"userId": user_id},
            UpdateExpression="SET balance = balance + :d",
            ConditionExpression="balance + :d >= :zero",
            ExpressionAttributeValues={
                ":d": Decimal(delta),
                ":zero": Decimal(0),
            },
            ReturnValues="ALL_NEW",
        )
        return res["Attributes"]
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            raise ValueError("Saldo insuficiente")  # mensaje que la capa de servicio puede formatear
        raise
