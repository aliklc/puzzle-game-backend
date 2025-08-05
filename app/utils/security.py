from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.utils.jwt_token import verify_access_token, verify_token
from app.models.user_model import User
from app.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)

def get_current_user_id(request: Request, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> int:
    # Önce cookie'den token almaya çalış
    access_token = request.cookies.get("access_token")
    
    # Cookie'de yoksa Authorization header'ından al
    if not access_token:
        access_token = token
    
    if not access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Access token missing",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    payload = verify_access_token(access_token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    user_id = payload.get("user_id")
    username = payload.get("sub")
    
    # Eğer payload'da user_id varsa direkt döndür
    if user_id:
        return user_id
    
    # user_id yoksa username'den user_id'yi bul
    if username:
        user = db.query(User).filter(User.username == username).first()
        if user:
            return user.id
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        detail="Invalid authentication credentials"
    )
# utils/security.py
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)