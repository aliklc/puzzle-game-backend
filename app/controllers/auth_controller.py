# controller/auth_controller.py

from fastapi import HTTPException, status, Response # Response'u ekledik!
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user_model import Role, User, RefreshToken
from app.utils.security import hash_password, verify_password
from app.utils.jwt_token import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    create_access_token,
    create_refresh_token,
    verify_refresh_token
)
from app.schemas.user_schema import UserCreate

class AuthController:
    def __init__(self, db: Session):
        self.db = db

    def signup(self, user_create: UserCreate):
        existing_user = self.db.query(User).filter(
            (User.username == user_create.username) |
            (User.email == user_create.email)
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Username or email already registered")

        new_user = User(
            username=user_create.username,
            email=user_create.email,
            password=hash_password(user_create.password)
        )
        self.db.add(new_user)
        self.db.commit()
        self.db.refresh(new_user)
        
        # 👇 Burada user rolünü ata
        user_role = self.db.query(Role).filter(Role.name == "user").first()
        if not user_role:
            # Rol yoksa oluştur
            user_role = Role(name="user")
            self.db.add(user_role)
            self.db.commit()
            self.db.refresh(user_role)

        new_user.roles.append(user_role)
        self.db.commit()

        return {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email
        }

    # 'response: Response' parametresini ekliyoruz
    def login(self, form_data: OAuth2PasswordRequestForm, response: Response):
        user = self.db.query(User).filter(User.username == form_data.username).first()
        if not user or not verify_password(form_data.password, user.password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        # Mevcut tüm refresh token'ları iptal et (güvenlik için iyi bir uygulama)
        self.db.query(RefreshToken).filter(
            RefreshToken.user_id == user.id,
            RefreshToken.revoked == False
        ).update({RefreshToken.revoked: True})
        self.db.commit() # Güncelleme sonrası commit yapın

        access_token = create_access_token(data={"sub": user.username, "user_id": user.id})
        refresh_token = create_refresh_token(data={"sub": user.username, "user_id": user.id})

        self.db.add(RefreshToken(token=refresh_token, user_id=user.id))
        self.db.commit()

        # Access token'ı HTTP-Only cookie olarak ayarla
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=False,  # Üretimde HTTPS kullanıyorsanız True olmalı
            samesite="Lax", # CORS istekleri için None gerekebilir
            max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/" # Cookie'nin geçerli olacağı yol
        )
        # Refresh token'ı HTTP-Only cookie olarak ayarla
        # Refresh token'ı HTTP-Only cookie olarak ayarla
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=False, # Üretimde HTTPS kullanıyorsanız True olmalı
            samesite="Lax",
            max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60, # 1 gün (REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60 saniye)
            path="/"
        )

        # Yanıt body'sinde token'ları göndermeye gerek kalmaz.
        # Bu, token'ların tarayıcının JS tarafından erişilememesini sağlar.
        return {"message": "Login successful"}

    def refresh_access_token(self, refresh_token: str, response: Response):
        payload = verify_refresh_token(refresh_token)
        if not payload:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

        token_in_db = self.db.query(RefreshToken).filter(
            RefreshToken.token == refresh_token,
            RefreshToken.revoked == False
        ).first()
        if not token_in_db:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked or not found")

        user = self.db.query(User).filter(User.username == payload.get("sub")).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        # Eski token iptal et
        token_in_db.revoked = True

        # Yeni token oluştur
        new_access_token = create_access_token(data={"sub": user.username, "user_id": user.id})
        new_refresh_token = create_refresh_token(data={"sub": user.username, "user_id": user.id})

        # Yeni refresh token DB'ye ekle
        self.db.add(RefreshToken(token=new_refresh_token, user_id=user.id))

        # Tüm değişiklikleri tek commit ile kaydet
        self.db.commit()

        # Cookie ayarla
        response.set_cookie(
            key="access_token",
            value=new_access_token,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/"
        )
        response.set_cookie(
            key="refresh_token",
            value=new_refresh_token,
            httponly=True,
            secure=False,
            samesite="Lax",
            max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            path="/"
        )

        return {"message": "Tokens refreshed successfully", "access_token": new_access_token}

