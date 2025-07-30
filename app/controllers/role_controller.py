# controllers/role_controller.py
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.user_model import User, Role

class RoleController:
    def __init__(self, db: Session):
        self.db = db

    def assign_role_to_user(self, user_id: int, role_name: str):
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        role = self.db.query(Role).filter(Role.name == role_name).first()
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")

        if role in user.roles:
            raise HTTPException(status_code=400, detail="Role already assigned")

        user.roles.append(role)
        self.db.commit()

        return {
            "message": f"Role '{role.name}' assigned to user '{user.email}' successfully"
        }
