# routers/puzzle_router.py
from app.models.user_model import User
from fastapi import APIRouter, Depends, HTTPException, status, Request
import logging
logger = logging.getLogger(__name__)
from sqlalchemy.orm import Session
from typing import List
from app.database import SessionLocal
from app.schemas.puzzle_schema import PuzzleCreate, PuzzleResponse
from app.controllers.puzzle_controller import PuzzleController

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_puzzle_controller(db: Session = Depends(get_db)) -> PuzzleController:
    return PuzzleController(db)

def require_admin(request: Request):
    user = request.state.user
    if not user:
        logger.warning("[require_admin] No user in request.state.user")
    if not user or not getattr(user, "roles", None) or not any(role.name == "admin" for role in user.roles):
        logger.warning(f"[require_admin] User is not admin or roles missing: {getattr(user, 'username', None)}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user

# AuthMiddleware ile request.state.user içine user set ediliyor,
# bunu alacak fonksiyon:
def get_current_user(request: Request):
    user = request.state.user
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided"
        )
    return user

@router.post("/", response_model=PuzzleResponse, dependencies=[Depends(require_admin)])
def save_puzzle_route(
    puzzle: PuzzleCreate,
    controller: PuzzleController = Depends(get_puzzle_controller)
):

    return controller.save_puzzle(puzzle)

@router.get("/", response_model=List[dict], dependencies=[Depends(get_current_user)])
def list_puzzles_route(
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    return controller.list_puzzles()

@router.get("/{puzzle_id}", response_model=PuzzleResponse, dependencies=[Depends(get_current_user)])
def get_puzzle_by_id_route(
    puzzle_id: int,
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    return controller.get_puzzle_by_id(puzzle_id)
