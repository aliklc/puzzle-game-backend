from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.game_schema import GameCreate, GameResponse, GameInstanceCreate, GameInstanceResponse, GameInstanceFinish, GameInstanceUpdate
from app.controllers.game_controller import GameController
from app.database import get_db
from app.utils.security import get_current_user_id
from typing import List

router = APIRouter()

def get_game_controller(db: Session = Depends(get_db)):
    return GameController(db)

@router.post("/", response_model=GameResponse)
def create_game(
    game: GameCreate, 
    controller: GameController = Depends(get_game_controller),
    current_user_id: int = Depends(get_current_user_id)
):
    return controller.create_game(game)

@router.get("/", response_model=List[GameResponse])
def list_games(
    controller: GameController = Depends(get_game_controller),
    current_user_id: int = Depends(get_current_user_id)
):
    return controller.list_games()

@router.get("/{game_id}", response_model=GameResponse)
def get_game(
    game_id: int, 
    controller: GameController = Depends(get_game_controller),
    current_user_id: int = Depends(get_current_user_id)
):
    return controller.get_game(game_id)

@router.post("/instances/", response_model=GameInstanceResponse)
def create_game_instance(
    instance: GameInstanceCreate,
    controller: GameController = Depends(get_game_controller),
    user_id: int = Depends(get_current_user_id)
):
    return controller.create_game_instance(user_id, instance)

@router.post("/instances/{instance_id}/finish", response_model=GameInstanceResponse)
def finish_game_instance(
    instance_id: int,
    finish_data: GameInstanceFinish,
    controller: GameController = Depends(get_game_controller),
    current_user_id: int = Depends(get_current_user_id)
):
    return controller.finish_game_instance(instance_id, finish_data.user_solution, finish_data.time_spent)

@router.get("/instances/{instance_id}", response_model=GameInstanceResponse)
def get_game_instance(
    instance_id: int,
    controller: GameController = Depends(get_game_controller),
    current_user_id: int = Depends(get_current_user_id)
):
    return controller.get_game_instance(instance_id, current_user_id)

@router.put("/instances/{instance_id}/progress", response_model=GameInstanceResponse)
def update_game_progress(
    instance_id: int,
    progress_data: GameInstanceUpdate,
    controller: GameController = Depends(get_game_controller),
    current_user_id: int = Depends(get_current_user_id)
):
    return controller.update_game_progress(instance_id, current_user_id, progress_data.user_data, progress_data.time_spent)
