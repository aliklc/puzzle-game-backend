# schemas/puzzle_schema.py
import datetime
from pydantic import BaseModel
from typing import Any

class PuzzleCreate(BaseModel):
    title: Any
    puzzle_data: Any
    solution_data: Any
    constraints: Any
    puzzle_hash: str

class PuzzleResponse(PuzzleCreate):
    id: int
    created_at: datetime.datetime

    model_config = {
        "from_attributes": True,
        "arbitrary_types_allowed": True,
    }