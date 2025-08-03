# routers/auth_router.py
from fastapi import APIRouter, Depends, HTTPException, Request, status, Response # Response'u ekledik
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.controllers.auth_controller import AuthController
from app.models.user_model import User
from app.schemas.user_schema import UserCreate

router = APIRouter()


@router.post("/signup", status_code=status.HTTP_201_CREATED, tags=["auth"])
def signup(user_create: UserCreate, db: Session = Depends(get_db)):
    controller = AuthController(db)
    return controller.signup(user_create)

@router.post("/login", tags=["auth"])
# response: Response = Depends() yerine response: Response olarak değiştirdik
def login(response: Response, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)): # FastAPI otomatik enjekte edecektir
    controller = AuthController(db)
    return controller.login(form_data, response) # controller'a response'u geçirin

@router.get("/me", tags=["auth"])
def get_me(request: Request):
    user: User = request.state.user
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    return {
        "id": user.id,
        "username": user.username,
        "roles": [role.name for role in user.roles]
    }

@router.post("/refresh-token", tags=["auth"])
def refresh_access_token(request: Request, response: Response, db: Session = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    print("🍪 Refresh token:", refresh_token)
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")

    controller = AuthController(db)
    return controller.refresh_access_token(refresh_token, response)


@router.post("/logout", tags=["auth"])
def logout(response: Response): # FastAPI otomatik enjekte edecektir
    # Frontend'den token almamıza gerek yok, sadece cookie'leri temizle
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")
    return {"message": "Successfully logged out"}