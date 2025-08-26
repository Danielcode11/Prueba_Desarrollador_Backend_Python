import os, jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from datetime import datetime, timedelta

SECRET = os.getenv("JWT_SECRET", "supersecret")
ALGO = "HS256"
security = HTTPBearer()


def create_token(user_id: str, role: str = "CLIENT") -> str:
    payload = {
        "sub": user_id,
        "role": role,
        "exp": datetime.utcnow() + timedelta(hours=1),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET, algorithms=[ALGO])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")


def get_current_user(credentials=Depends(security)):
    token = credentials.credentials
    payload = decode_token(token)
    return {"userId": payload["sub"], "role": payload.get("role", "CLIENT")}
