from sqlalchemy.orm import Session
from app.models.game_model import Game, GameInstance
from app.schemas.game_schema import GameCreate, GameInstanceCreate
from fastapi import HTTPException
from datetime import datetime

class GameController:
    def __init__(self, db: Session):
        self.db = db

    def create_game(self, game_data: GameCreate):
        game = Game(
            name=game_data.name,
            type=game_data.type,
            description=game_data.description,
            data=game_data.data,
            game_hash=game_data.game_hash
        )
        self.db.add(game)
        self.db.commit()
        self.db.refresh(game)
        return game

    def list_games(self):
        return self.db.query(Game).all()

    def get_game(self, game_id: int):
        game = self.db.query(Game).filter(Game.id == game_id).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        return game

    def create_game_instance(self, user_id: int, instance_data: GameInstanceCreate):
        instance = GameInstance(
            user_id=user_id,
            game_id=instance_data.game_id,
            user_data=instance_data.user_data or {},
            status="in_progress",
            started_at=datetime.utcnow()
        )
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def finish_game_instance(self, instance_id: int, user_solution: dict, time_spent: int):
        instance = self.db.query(GameInstance).filter(GameInstance.id == instance_id).first()
        if not instance:
            raise HTTPException(status_code=404, detail="GameInstance not found")
        
        # Oyun verisini al
        game = self.db.query(Game).filter(Game.id == instance.game_id).first()
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")
        
        # Çözümü kontrol et
        is_correct = self.validate_solution(game.data, user_solution)
        
        if is_correct:
            # Puan hesapla (user_data'dan attempts bilgisini al)
            user_data = instance.user_data or {}
            attempts = user_data.get('attempts', 1)
            
            calculated_score = self.calculate_score(time_spent, attempts)
            
            instance.status = "completed"
            instance.score = calculated_score
            instance.user_data = user_solution  # Son çözümü kaydet
        else:
            instance.status = "failed"
            instance.score = 0
            instance.user_data = user_solution  # Yanlış çözümü de kaydet
        
        instance.time_spent = time_spent
        instance.completed_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def validate_solution(self, game_data: dict, user_solution: dict) -> bool:
        """Kullanıcı çözümünü oyunun doğru çözümü ile karşılaştır"""
        try:
            # game_data içinden solution_data'yı al
            correct_solution = game_data.get('solution_data')
            
            print(f"🔍 Game data keys: {list(game_data.keys())}")
            print(f"🔍 Correct solution: {correct_solution}")
            print(f"🔍 User solution: {user_solution}")
            
            if not correct_solution:
                print("❌ No solution_data found in game_data")
                return False
            
            # User solution'dan gerçek çözümü çıkar
            # Frontend {'solution_data': [...]} formatında gönderiyor
            user_actual_solution = user_solution.get('solution_data', user_solution)
            
            print(f"🔍 User actual solution: {user_actual_solution}")
            
            # Puzzle tipine göre validasyon (şimdilik basit karşılaştırma)
            is_equal = user_actual_solution == correct_solution
            print(f"🔍 Solutions equal: {is_equal}")
            return is_equal
            
        except Exception as e:
            print(f"❌ Solution validation error: {e}")
            return False

    def get_game_instance(self, instance_id: int, user_id: int):
        instance = self.db.query(GameInstance).filter(
            GameInstance.id == instance_id,
            GameInstance.user_id == user_id
        ).first()
        if not instance:
            raise HTTPException(status_code=404, detail="GameInstance not found")
        return instance

    def update_game_progress(self, instance_id: int, user_id: int, user_data: dict, time_spent: int):
        instance = self.db.query(GameInstance).filter(
            GameInstance.id == instance_id,
            GameInstance.user_id == user_id
        ).first()
        if not instance:
            raise HTTPException(status_code=404, detail="GameInstance not found")
        
        instance.user_data = user_data
        instance.time_spent = time_spent
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def calculate_score(self, time_spent: int, attempts: int = 1) -> int:

        base_score = 1000
        
        # Zaman cezası - dakika bazında hesapla (daha makul)
        minutes = time_spent // 30
        time_penalty = min(minutes * 100, 400)  # Maksimum 400 puan ceza

        # Deneme cezası - progresif artış
        if attempts == 1:
            attempt_bonus = 100  # İlk denemede bonus
        elif attempts == 2:
            attempt_bonus = 0    # İkinci denemede bonus yok
        else:
            attempt_bonus = -(attempts - 2) * 150  # 3. deneme -150, 4. deneme -300, vs.

        # Final puan hesaplama
        final_score = base_score - time_penalty + attempt_bonus
        
        # Minimum 100 puan garanti et
        final_score = max(final_score, 100)
        
        print(f"🎯 Puan Hesabı: Base={base_score}, Zaman Cezası={time_penalty}, Deneme Bonus/Ceza={attempt_bonus}, Final={final_score}")
        
        return final_score
