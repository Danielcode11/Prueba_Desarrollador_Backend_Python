import boto3, os

ses = boto3.client("ses")
sns = boto3.client("sns")


def notify(user, message: str):
    pref = user.get("notifPreference", "email")
    if pref == "sms" and user.get("phone"):
        sns.publish(PhoneNumber=user["phone"], Message=message)
    elif user.get("email"):
        ses.send_email(
            Source=os.environ["SES_SENDER"],
            Destination={"ToAddresses": [user["email"]]},
            Message={"Subject": {"Data": "BTG Notificación"},
                     "Body": {"Text": {"Data": message}}}
        )
