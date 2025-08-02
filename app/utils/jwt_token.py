# utils/jwt_token.py
from datetime import datetime, timedelta, timezone
import uuid
from jose import jwt, JWTError
import os

ALGORITHM = "RS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1
REFRESH_TOKEN_EXPIRE_DAYS = 1

with open(os.getenv("PRIVATE_KEY_PATH"), "r") as f:
    PRIVATE_KEY = f.read()

with open(os.getenv("PUBLIC_KEY_PATH"), "r") as f:
    PUBLIC_KEY = f.read()

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, PRIVATE_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({
        "exp": expire,
        "type": "refresh",
        "jti": str(uuid.uuid4()) # Benzersiz bir ID ekle
    })
    encoded_jwt = jwt.encode(to_encode, PRIVATE_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        return jwt.decode(token, PUBLIC_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None

def verify_access_token(token: str):
    payload = verify_token(token)
    if payload and payload.get("type") == "access":
        return payload
    return None

def verify_refresh_token(token: str):
    payload = verify_token(token)
    if payload and payload.get("type") == "refresh":
        return payload
    return None