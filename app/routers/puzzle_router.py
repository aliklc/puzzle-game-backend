# routers/puzzle_router.py
from app.models.user_model import User
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session, joinedload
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

# AuthMiddleware ile request.state.user içine user set ediliyor,
# bunu alacak fonksiyon:
def get_current_user(request: Request, db: Session = Depends(get_db)):
    if not request.state.user:
        # Uygun status_code ve mesaj ver
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication credentials were not provided"
        )
    user_id = request.state.user.id
    user = db.query(User).options(joinedload(User.roles)).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user

@router.post("/", response_model=PuzzleResponse)
def save_puzzle_route(
    puzzle: PuzzleCreate,
    current_user=Depends(get_current_user),
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    # admin kontrolü
    if 'admin' not in [role.name for role in current_user.roles]:
      raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")

    return controller.save_puzzle(puzzle)

@router.get("/", response_model=List[dict])
def list_puzzles_route(
    current_user=Depends(get_current_user),
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    try:
        return controller.list_puzzles()
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail="Internal Server Error")

@router.get("/{puzzle_id}", response_model=PuzzleResponse)
def get_puzzle_by_id_route(
    puzzle_id: int,
    current_user=Depends(get_current_user),
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    return controller.get_puzzle_by_id(puzzle_id)
