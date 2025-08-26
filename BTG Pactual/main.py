from fastapi import FastAPI, Depends, HTTPException
from mangum import Mangum
from models.dto import SubscribeIn, TxOut, FundOut
from services.core import subscribe_service, cancel_service, list_transactions, list_funds
from deps.auth import get_current_user
from fastapi import Body
from deps.auth import create_token

app = FastAPI(title="BTG Funds API")


@app.get("/funds", response_model=list[FundOut])
def get_funds(_: dict = Depends(get_current_user)):
    return list_funds()


@app.post("/funds/{fund_id}/subscribe", response_model=TxOut, status_code=201)
def subscribe(fund_id: str, body: SubscribeIn, user=Depends(get_current_user)):
    try:
        return subscribe_service(user["userId"], fund_id, body.amount)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/funds/{fund_id}/cancel", response_model=TxOut)
def cancel(fund_id: str, user=Depends(get_current_user)):
    return cancel_service(user["userId"], fund_id)


@app.get("/transactions", response_model=list[TxOut])
def transactions(from_: str | None = None, to: str | None = None, user=Depends(get_current_user)):
    return list_transactions(user["userId"], from_, to)



@app.post("/auth/login")
def login(userId: str = Body(..., embed=True), role: str = Body("CLIENT", embed=True)):
    """
    Devuelve un JWT para pruebas. En real usarías Cognito o validarías credenciales.
    """
    token = create_token(userId, role)
    return {"access_token": token, "token_type": "bearer"}


handler = Mangum(app)  # para Lambda
