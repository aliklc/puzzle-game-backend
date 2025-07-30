# models/puzzle_model.py
from sqlalchemy import Column, Integer, String, JSON, Text, TIMESTAMP
from sqlalchemy.sql import func
from app.database import Base

class Puzzle(Base):
    __tablename__ = "puzzles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(Text)
    puzzle_data = Column(JSON, nullable=False)
    solution_data = Column(JSON, nullable=False)
    constraints = Column(JSON)
    puzzle_hash = Column(String, unique=True, index=True)
    created_at = Column(TIMESTAMP, server_default=func.now())