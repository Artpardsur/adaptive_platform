import numpy as np
import random
import json
from typing import Dict, List, Tuple, Any, Optional
from .expression_evaluator import ExpressionEvaluator, FormulaParser

class TaskGenerator:
    """
    Универсальный генератор задач на основе текстовых формул
    Преподаватель вводит формулы как текст, программа их вычисляет
    """
    
    def __init__(self):
        self.evaluator = ExpressionEvaluator()
        self.parser = FormulaParser()
        self.templates = []
        self.current_template = None
    
    def load_templates(self, template_file: str) -> None:
        """Загрузка шаблонов из JSON"""
        with open(template_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.templates = data.get('templates', [])
    
    def add_template(self, template: Dict) -> None:
        """Добавление шаблона"""
        self.templates.append(template)
    
    def select_template(self, template_id: str) -> bool:
        """Выбор шаблона по ID"""
        for template in self.templates:
            if template.get('id') == template_id:
                self.current_template = template
                return True
        return False
    
    def generate_variant(self, difficulty: str = 'medium') -> Tuple[str, Dict, Any]:
        """
        Генерация варианта задачи
        
        Returns:
            (текст задачи, переменные, правильный ответ)
        """
        if not self.current_template:
            raise ValueError("Шаблон не выбран")
        
        # Получаем переменные и их диапазоны
        variables = {}
        var_specs = self.current_template['variables']
        
        # Если есть уровни сложности, используем их диапазоны
        if difficulty in self.current_template.get('difficulty_levels', {}):
            level_ranges = self.current_template['difficulty_levels'][difficulty]
        else:
            level_ranges = {}
        
        # Генерируем значения переменных
        for var_name, var_info in var_specs.items():
            # Если для этой переменной есть диапазон уровня сложности, используем его
            if var_name in level_ranges:
                min_val, max_val = level_ranges[var_name]
            else:
                min_val = var_info.get('min', -10)
                max_val = var_info.get('max', 10)
            
            var_type = var_info.get('type', 'float')
            
            if var_type == 'int':
                value = random.randint(int(min_val), int(max_val))
            else:  # float
                value = round(random.uniform(float(min_val), float(max_val)), 2)
            
            # Применяем шаг, если указан
            step = var_info.get('step', 1 if var_type == 'int' else 0.1)
            if step > 0:
                value = round(value / step) * step
            
            variables[var_name] = value
        
        # Выбираем случайный текст из вариаций
        text_variations = self.current_template['text_variations']
        task_text = random.choice(text_variations).format(**variables)
        
        # Вычисляем правильный ответ по формуле
        formula = self.current_template['formula']
        
        # Проверяем, есть ли условная формула
        if '|' in formula and ('if ' in formula or 'else:' in formula):
            # Это условная формула
            correct_answer = self.parser.parse_conditional_formula(formula, variables)
        else:
            # Обычная формула
            try:
                correct_answer = self.evaluator.evaluate(formula, variables)
            except:
                # Если не получается вычислить, пробуем как условную
                correct_answer = self.parser.parse_conditional_formula(formula, variables)
        
        return task_text, variables, correct_answer
    
    def get_solution_steps(self, variables: Dict) -> List[str]:
        """Получение пошагового решения"""
        if not self.current_template:
            return ["Шаблон не выбран"]
        
        solution_steps = []
        for step_template in self.current_template.get('solution_template', []):
            try:
                # Пробуем подставить значения в шаблон
                step = step_template.format(**variables)
                solution_steps.append(step)
            except:
                # Если не получается, оставляем как есть
                solution_steps.append(step_template)
        
        return solution_steps


class TemplateCreator:
    """
    Создание шаблонов преподавателем
    """
    
    @staticmethod
    def create_template_from_form():
        """Создание шаблона через форму (будет вызвано из интерфейса)"""
        template = {
            "id": "",
            "name": "",
            "subject": "",
            "topic": "",
            "description": "",
            "text_variations": [],
            "variables": {},
            "formula": "",
            "solution_template": [],
            "difficulty_levels": {
                "easy": {},
                "medium": {},
                "hard": {}
            }
        }
        return template
    
    @staticmethod
    def validate_template(template: Dict) -> Tuple[bool, str]:
        """Проверка шаблона"""
        # Проверяем обязательные поля
        required = ['id', 'name', 'subject', 'topic', 'text_variations', 'variables', 'formula']
        for field in required:
            if field not in template:
                return False, f"Отсутствует обязательное поле: {field}"
        
        # Проверяем, что есть хотя бы одна вариация текста
        if not template['text_variations']:
            return False, "Добавьте хотя бы один вариант текста задачи"
        
        # Проверяем, что есть хотя бы одна переменная
        if not template['variables']:
            return False, "Добавьте хотя бы одну переменную"
        
        # Проверяем формулу на простом примере
        try:
            evaluator = ExpressionEvaluator()
            # Создаем тестовые переменные
            test_vars = {}
            for var_name, var_info in template['variables'].items():
                test_vars[var_name] = var_info.get('min', 1)
            
            # Пробуем вычислить
            result = evaluator.evaluate(template['formula'], test_vars)
            return True, "Шаблон корректен"
        except Exception as e:
            return False, f"Ошибка в формуле: {e}"