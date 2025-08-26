ENDPOINT=http://localhost:8001

aws dynamodb create-table --table-name users \
  --attribute-definitions AttributeName=userId,AttributeType=S \
  --key-schema AttributeName=userId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --endpoint-url $ENDPOINT

aws dynamodb create-table --table-name funds \
  --attribute-definitions AttributeName=fundId,AttributeType=S \
  --key-schema AttributeName=fundId,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST --endpoint-url $ENDPOINT

aws dynamodb create-table --table-name subscriptions \
  --attribute-definitions AttributeName=userId,AttributeType=S AttributeName=fundId,AttributeType=S \
  --key-schema AttributeName=userId,KeyType=HASH AttributeName=fundId,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST --endpoint-url $ENDPOINT

aws dynamodb create-table --table-name transactions \
  --attribute-definitions AttributeName=userId,AttributeType=S AttributeName=ts,AttributeType=S \
  --key-schema AttributeName=userId,KeyType=HASH AttributeName=ts,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST --endpoint-url $ENDPOINT

# seed
aws dynamodb put-item --table-name users --item \
  '{"userId":{"S":"u1"},"name":{"S":"Jose"},"email":{"S":"u1@test.com"},"notifPreference":{"S":"email"},"balance":{"N":"500000"}}' \
  --endpoint-url $ENDPOINT

aws dynamodb put-item --table-name funds --item \
  '{"fundId":{"S":"1"},"name":{"S":"FDO-ACCIONES"},"category":{"S":"FIC"},"minAmount":{"N":"250000"}}' \
  --endpoint-url $ENDPOINT

aws dynamodb put-item --table-name funds --item \
  '{"fundId":{"S":"2"},"name":{"S":"FPV_ECOPETROL"},"category":{"S":"FPV"},"minAmount":{"N":"125000"}}' \
  --endpoint-url $ENDPOINT

