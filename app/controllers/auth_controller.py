from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user_model import User, RefreshToken
from app.utils.security import hash_password, verify_password
from app.utils.jwt_token import (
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

        return {
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email
        }

    def login(self, form_data: OAuth2PasswordRequestForm):
        user = self.db.query(User).filter(User.username == form_data.username).first()
        if not user or not verify_password(form_data.password, user.password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

        self.db.query(RefreshToken).filter(
            RefreshToken.user_id == user.id,
            RefreshToken.revoked == False
        ).update({RefreshToken.revoked: True})

        access_token = create_access_token(data={"sub": user.username})
        refresh_token = create_refresh_token(data={"sub": user.username})

        self.db.add(RefreshToken(token=refresh_token, user_id=user.id))
        self.db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    def refresh_access_token(self, refresh_token: str):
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

        token_in_db.revoked = True
        self.db.add(token_in_db)

        new_refresh_token = create_refresh_token(data={"sub": user.username})
        self.db.add(RefreshToken(token=new_refresh_token, user_id=user.id))

        new_access_token = create_access_token(data={"sub": user.username})
        self.db.commit()

        return {
            "access_token": new_access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }
