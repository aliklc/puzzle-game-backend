from pydantic import BaseModel, ConfigDict
from typing import Any, Optional
from datetime import datetime

class GameCreate(BaseModel):
    name: str
    type: str
    description: Optional[str] = None
    data: dict  # oyun verileri (puzzle_data, solution_data, vs.)
    game_hash: str

class GameResponse(GameCreate):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: Optional[datetime]

class GameInstanceCreate(BaseModel):
    game_id: int
    user_data: Optional[dict] = None

class GameInstanceUpdate(BaseModel):
    user_data: dict
    time_spent: int

class GameInstanceFinish(BaseModel):
    user_solution: dict  # Kullanıcının gönderdiği çözüm
    time_spent: int

class GameInstanceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    user_id: int
    game_id: int
    user_data: Optional[dict]
    status: Optional[str]
    score: int
    time_spent: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
