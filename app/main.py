# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.models import OAuth2 as OAuth2Model, OAuthFlows as OAuthFlowsModel, SecuritySchemeType
from fastapi.openapi.utils import get_openapi
from app.routers import auth_router, puzzle_router, role_router
from app.auth_middleware import AuthMiddleware  # senin middleware'in

app = FastAPI(
    title="Puzzle API",
    version="1.0.0",
)

origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(AuthMiddleware)
app.include_router(auth_router.router, prefix="/auth", tags=["auth"])
app.include_router(puzzle_router.router, prefix="/puzzles", tags=["puzzles"])
app.include_router(role_router.router, tags=["Roles"])

# OpenAPI (Swagger) dokümantasyonuna security scheme ekleme
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description="Puzzle API with JWT Authentication",
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT"
        }
    }
    # Tüm endpoint'lerde security zorunlu olsun istiyorsan bunu ekle, istemiyorsan sadece ilgili router'da ekle
    for path in openapi_schema["paths"].values():
        for method in path.values():
            method.setdefault("security", [{"BearerAuth": []}])
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
