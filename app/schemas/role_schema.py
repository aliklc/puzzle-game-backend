# schemas/role_schema.py
from pydantic import BaseModel

class AssignRoleRequest(BaseModel):
    user_id: int
    role_name: str
