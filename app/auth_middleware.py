# auth_middleware.py
from sqlalchemy.orm import joinedload
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import HTTPException, Request # Request'i ekledik!
from starlette.status import HTTP_401_UNAUTHORIZED
from app.utils.jwt_token import verify_access_token
from app.database import SessionLocal
from app.models.user_model import User

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next): # Request tipini belirttik
        # Login ve signup yollarını middleware'dan muaf tut
        if request.url.path.startswith("/auth/login") or \
           request.url.path.startswith("/auth/signup") or \
           request.url.path.startswith("/auth/refresh-token"):
            response = await call_next(request)
            return response

        access_token = request.cookies.get("access_token") or request.headers.get("Authorization", "").replace("Bearer ", "")
        print(f"[AuthMiddleware] access_token: {access_token}")

        if access_token: # Access token varsa
            try:
                payload = verify_access_token(access_token)
                if not payload:
                    # Token geçersiz veya süresi dolmuşsa HTTP 401 döndür
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

                db = SessionLocal()
                user = db.query(User).options(joinedload(User.roles)).filter(User.username == payload.get("sub")).first()
                db.close()

                if not user:
                    raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="User not found")

                request.state.user = user # request.state ile kullanıcıyı depola
            except HTTPException as e:
                # FastAPI HTTPException'ı doğrudan döndür
                raise e
            except Exception as e:
                # Diğer beklenmeyen hatalar için
                print(f"AuthMiddleware Error: {e}") # Loglama
                raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Authentication failed")
        else:
            # Token yoksa ve korunan bir rotaya erişmeye çalışılıyorsa
            # Bu durum AuthMiddleware'ın yetkisiz kullanıcılar için 401 döndürmesini sağlar.
            # API endpoint'lerinizde `Depends(get_current_user)` gibi bağımlılıklar kullanarak
            # belirli rotaların yetkilendirme gerektirmesini sağlayın.
            request.state.user = None
            # Tüm rotaları korumak istiyorsanız burada bir HTTPException yükseltin
            # Örneğin: raise HTTPException(status_code=HTTP_401_UNAUTHORIZED, detail="Authentication required")


        response = await call_next(request)
        return response