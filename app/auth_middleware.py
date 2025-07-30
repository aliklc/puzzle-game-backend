# auth_middleware.py
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import HTTPException
from starlette.status import HTTP_401_UNAUTHORIZED
from app.utils.jwt_token import verify_access_token
from app.database import SessionLocal
from app.models.user_model import User

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        authorization: str = request.headers.get("Authorization")

        if authorization:
            try:
                scheme, token = authorization.split()
                if scheme.lower() != "bearer":
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid auth scheme")

                payload = verify_access_token(token)
                if not payload:
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

                db = SessionLocal()
                user = db.query(User).filter(User.username == payload.get("sub")).first()
                db.close()

                if not user:
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="User not found")

                request.state.user = user
            except Exception:
                raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
        else:
            request.state.user = None

        response = await call_next(request)
        return response
