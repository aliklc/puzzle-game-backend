# auth_middleware.py
import logging
from sqlalchemy.orm import joinedload
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import HTTPException, Request
from starlette.status import HTTP_401_UNAUTHORIZED
from app.utils.jwt_token import verify_access_token
from app.database import SessionLocal
from app.models.user_model import User

logger = logging.getLogger(__name__)

class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, exempt_paths=None):
        super().__init__(app)
        self.exempt_paths = exempt_paths or [
            "/auth/login",
            "/auth/signup", 
            "/auth/refresh-token",
            "/docs",
            "/openapi.json",
            "/redoc"
        ]
    
    async def dispatch(self, request: Request, call_next):
        if any(request.url.path.startswith(path) for path in self.exempt_paths):
            response = await call_next(request)
            return response

        auth_header = request.headers.get("Authorization", "")
        access_token = None
        
        if auth_header.startswith("Bearer "):
            access_token = auth_header.replace("Bearer ", "")
        else:
            access_token = request.cookies.get("access_token")
            
        logger.debug(f"[AuthMiddleware] Processing request to {request.url.path}")

        if access_token:
            try:
                payload = verify_access_token(access_token)
                if not payload:
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

                db = SessionLocal()
                try:
                    user = db.query(User).options(joinedload(User.roles)).filter(User.username == payload.get("sub")).first()
                finally:
                    db.close()

                if not user:
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="User not found")

                request.state.user = user
            except HTTPException as e:
                raise e
            except Exception as e:
                logger.error(f"AuthMiddleware Error: {e}")
                raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Authentication failed")
        else:
            request.state.user = None

        response = await call_next(request)
        return response