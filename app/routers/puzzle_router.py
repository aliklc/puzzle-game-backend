from fastapi import APIRouter, Depends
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

@router.post("/puzzles", response_model=PuzzleResponse)
def save_puzzle_route(
    puzzle: PuzzleCreate,
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    return controller.save_puzzle(puzzle)

@router.get("/puzzles", response_model=List[dict])
def list_puzzles_route(
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    return controller.list_puzzles()

@router.get("/puzzles/{puzzle_id}", response_model=PuzzleResponse)
def get_puzzle_by_id_route(
    puzzle_id: int,
    controller: PuzzleController = Depends(get_puzzle_controller)
):
    return controller.get_puzzle_by_id(puzzle_id)