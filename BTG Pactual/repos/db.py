import os, boto3

REGION = os.getenv("AWS_REGION", "us-east-1")
dynamodb = boto3.resource("dynamodb", region_name=REGION)

TBL_USERS = os.getenv("TABLE_USERS", "users")
TBL_FUNDS = os.getenv("TABLE_FUNDS", "funds")
TBL_SUBS = os.getenv("TABLE_SUBS", "subscriptions")
TBL_TX = os.getenv("TABLE_TX", "transactions")

users_table = dynamodb.Table(TBL_USERS)
funds_table = dynamodb.Table(TBL_FUNDS)
subs_table = dynamodb.Table(TBL_SUBS)
tx_table = dynamodb.Table(TBL_TX)
