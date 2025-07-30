# controller/puzzle_controller.py
import logging
import traceback
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.puzzle_model import Puzzle
from app.schemas.puzzle_schema import PuzzleCreate

class PuzzleController:
    def __init__(self, db: Session):
        self.db = db

    def save_puzzle(self, puzzle: PuzzleCreate) -> Puzzle:
        try:
            db_puzzle = Puzzle(**puzzle.model_dump())
            self.db.add(db_puzzle)
            self.db.commit()
            self.db.refresh(db_puzzle)
            return db_puzzle
        except Exception as e:
            self.db.rollback()
            logging.error("ERROR: %s", e)
            logging.error(traceback.format_exc())
            raise HTTPException(status_code=400, detail=f"Puzzle could not be saved: {str(e)}")

    def list_puzzles(self) -> list[dict]:
        puzzles = self.db.query(Puzzle.id, Puzzle.title).all()
        return [{"id": p.id, "title": p.title} for p in puzzles]

    def get_puzzle_by_id(self, puzzle_id: int) -> Puzzle:
        puzzle = self.db.query(Puzzle).filter(Puzzle.id == puzzle_id).first()
        if puzzle is None:
            raise HTTPException(status_code=404, detail="Puzzle not found")
        return puzzle