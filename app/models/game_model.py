from sqlalchemy import Column, Integer, Text, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base

class Game(Base):
    __tablename__ = 'games'
    id = Column(Integer, primary_key=True)
    name = Column(Text)
    type = Column(Text)
    description = Column(Text)
    data = Column(JSONB, nullable=False) # oyun verileri puzzle_data,solution_data,vs.
    game_hash = Column(Text, unique=True)
    created_at = Column(TIMESTAMP, server_default="now()")
    instances = relationship('GameInstance', back_populates='game')

class GameInstance(Base):
    __tablename__ = 'game_instances'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    game_id = Column(Integer, ForeignKey('games.id'))
    user_data = Column(JSONB)  # Kullanıcının oyun içi verisi (her oyun tipine göre esnek)
    status = Column(Text)
    score = Column(Integer, default=0)  # Kullanıcı puanı
    time_spent = Column(Integer, default=0)  # Saniye cinsinden toplam süre
    started_at = Column(TIMESTAMP, server_default="now()")
    completed_at = Column(TIMESTAMP)
    game = relationship('Game', back_populates='instances')
