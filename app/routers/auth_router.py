from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.controllers.auth_controller import AuthController
from app.schemas.user_schema import UserCreate

router = APIRouter()

class TokenRefreshRequest(BaseModel):
    refresh_token: str

@router.post("/signup", status_code=status.HTTP_201_CREATED, tags=["auth"])
def signup(user_create: UserCreate, db: Session = Depends(get_db)):
    controller = AuthController(db)
    return controller.signup(user_create)

@router.post("/login", tags=["auth"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    controller = AuthController(db)
    return controller.login(form_data)

@router.post("/refresh-token", tags=["auth"])
def refresh_access_token(data: TokenRefreshRequest, db: Session = Depends(get_db)):
    controller = AuthController(db)
    return controller.refresh_access_token(data.refresh_token)
