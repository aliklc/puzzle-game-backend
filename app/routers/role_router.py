# routers/role_router.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.role_schema import AssignRoleRequest
from app.controllers.role_controller import RoleController

router = APIRouter()

@router.post("/assign-role")
def assign_role(data: AssignRoleRequest, db: Session = Depends(get_db)):
    controller = RoleController(db)
    return controller.assign_role_to_user(user_id=data.user_id, role_name=data.role_name)
