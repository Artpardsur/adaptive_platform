import numpy as np
from sklearn.linear_model import LogisticRegression
from typing import List, Dict, Tuple, Optional
import pandas as pd
from collections import defaultdict

class StudentProfile:
    """Профиль ученика"""
    
    def __init__(self, user_id: str, name: str = ""):
        self.user_id = user_id
        self.name = name
        self.attempts = []  # История попыток
        self.topic_mastery = defaultdict(lambda: {'total': 0, 'correct': 0})
        
    def add_attempt(self, template_id: str, variables: Dict, 
                   was_correct: bool, response_time: float = None):
        """Добавление попытки"""
        self.attempts.append({
            'template_id': template_id,
            'variables': variables,
            'correct': was_correct,
            'time': response_time
        })
        
        # Обновляем статистику по теме
        self.topic_mastery[template_id]['total'] += 1
        if was_correct:
            self.topic_mastery[template_id]['correct'] += 1
    
    def get_mastery(self, template_id: str) -> float:
        """Уровень освоения темы (0-1)"""
        stats = self.topic_mastery.get(template_id, {'total': 0, 'correct': 0})
        if stats['total'] == 0:
            return 0.0
        return stats['correct'] / stats['total']
    
    def get_recommended_difficulty(self, template_id: str) -> str:
        """Рекомендуемый уровень сложности"""
        mastery = self.get_mastery(template_id)
        
        if mastery < 0.3:
            return 'easy'
        elif mastery < 0.7:
            return 'medium'
        else:
            return 'hard'


class SimpleAdaptiveEngine:
    """
    Простой адаптивный движок без ML (для начала)
    Позже можно добавить ML, когда наберется статистика
    """
    
    def __init__(self):
        self.student_profiles = {}  # user_id -> StudentProfile
        
    def get_or_create_profile(self, user_id: str, name: str = "") -> StudentProfile:
        """Получение или создание профиля ученика"""
        if user_id not in self.student_profiles:
            self.student_profiles[user_id] = StudentProfile(user_id, name)
        return self.student_profiles[user_id]
    
    def record_attempt(self, user_id: str, template_id: str, 
                      variables: Dict, was_correct: bool):
        """Запись попытки"""
        profile = self.get_or_create_profile(user_id)
        profile.add_attempt(template_id, variables, was_correct)
    
    def get_difficulty_for_user(self, user_id: str, template_id: str) -> str:
        """Получение рекомендуемой сложности для пользователя"""
        profile = self.get_or_create_profile(user_id)
        return profile.get_recommended_difficulty(template_id)
    
    def get_statistics(self, user_id: str) -> Dict:
        """Получение статистики пользователя"""
        profile = self.get_or_create_profile(user_id)
        
        total = len(profile.attempts)
        if total == 0:
            return {"total": 0, "accuracy": 0, "topics": {}}
        
        correct = sum(1 for a in profile.attempts if a['correct'])
        
        return {
            "total": total,
            "correct": correct,
            "accuracy": correct / total,
            "topics": dict(profile.topic_mastery)
        }