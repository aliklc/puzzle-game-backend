# app/schemas/user_schema.py

from pydantic import BaseModel, EmailStr, Field

class UserCreate(BaseModel):
    
    username: str = Field(
        ...,
        min_length=3, 
        max_length=50,
        description="Kullanıcı adı 3 ile 50 karakter arasında olmalıdır."
    )
    
    email: EmailStr
    
    password: str = Field(
        ..., 
        min_length=6,
        description="Şifre en az 6 karakter uzunluğunda olmalıdır."
    )

    class Config:
        from_attributes = True