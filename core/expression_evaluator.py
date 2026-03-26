"""
Универсальный вычислитель математических выражений
Позволяет вычислять любые формулы, введенные преподавателем как текст
"""
import numpy as np
import math
import re

class ExpressionEvaluator:
    """
    Безопасный вычислитель математических выражений из строки
    Поддерживает: +, -, *, /, **, sqrt(), sin(), cos(), log(), exp(), pi, e
    """
    
    def __init__(self):
        # Доступные математические функции и константы
        self.safe_dict = {
            # Числа
            'pi': np.pi,
            'e': np.e,
            
            # Тригонометрические функции
            'sin': np.sin,
            'cos': np.cos,
            'tan': np.tan,
            'arcsin': np.arcsin,
            'arccos': np.arccos,
            'arctan': np.arctan,
            
            # Степени и корни
            'sqrt': np.sqrt,
            'exp': np.exp,
            'log': np.log,      # натуральный логарифм
            'log10': np.log10,  # десятичный логарифм
            'log2': np.log2,    # логарифм по основанию 2
            
            # Прочее
            'abs': abs,
            'round': round,
            'floor': math.floor,
            'ceil': math.ceil
        }
        
    def evaluate(self, expression: str, variables: dict) -> float:
        """
        Вычисление математического выражения
        
        Args:
            expression: строка с формулой, например "a * b + c" или "sqrt(D) / (2*a)"
            variables: словарь значений переменных, например {"a": 2, "b": 3, "c": 1}
        
        Returns:
            Числовой результат
        """
        # Создаем копию safe_dict и добавляем переменные
        eval_dict = self.safe_dict.copy()
        eval_dict.update(variables)
        
        # Заменяем ^ на ** для удобства (пользователи могут писать x^2)
        expression = expression.replace('^', '**')
        
        # Удаляем все небезопасные конструкции
        if any(word in expression for word in ['__', 'import', 'exec', 'eval', 'open']):
            raise ValueError("Обнаружены небезопасные конструкции в выражении")
        
        try:
            # Вычисляем выражение
            result = eval(expression, {"__builtins__": {}}, eval_dict)
            return float(result)
        except Exception as e:
            raise ValueError(f"Ошибка вычисления выражения '{expression}': {e}")
    
    def validate_expression(self, expression: str, sample_variables: dict) -> bool:
        """
        Проверка, что выражение можно вычислить
        """
        try:
            self.evaluate(expression, sample_variables)
            return True
        except:
            return False


class FormulaParser:
    """
    Парсер для разбора формул с условиями
    Позволяет записывать формулы с вариантами в зависимости от условий
    """
    
    @staticmethod
    def parse_conditional_formula(formula_text: str, variables: dict) -> float:
        """
        Разбор формулы с условиями вида:
        "if D > 0: (-b + sqrt(D))/(2*a), (-b - sqrt(D))/(2*a) | if D == 0: -b/(2*a) | else: 'нет корней'"
        
        Args:
            formula_text: текст с условиями
            variables: значения переменных
        
        Returns:
            Результат или строка с сообщением
        """
        # Разделяем на части по |
        parts = formula_text.split('|')
        
        for part in parts:
            part = part.strip()
            if part.startswith('if '):
                # Извлекаем условие и выражение
                condition_part = part[3:].split(':', 1)
                if len(condition_part) != 2:
                    continue
                
                condition = condition_part[0].strip()
                expression = condition_part[1].strip()
                
                # Вычисляем условие
                try:
                    # Безопасно вычисляем условие
                    if FormulaParser._evaluate_condition(condition, variables):
                        return FormulaParser._evaluate_expression(expression, variables)
                except:
                    continue
                    
            elif part.startswith('else:'):
                expression = part[5:].strip()
                return FormulaParser._evaluate_expression(expression, variables)
        
        return "не удалось вычислить"
    
    @staticmethod
    def _evaluate_condition(condition: str, variables: dict) -> bool:
        """Вычисление условия"""
        # Заменяем переменные на их значения
        expr = condition
        for var, val in variables.items():
            expr = expr.replace(var, str(val))
        
        # Безопасно вычисляем
        try:
            return eval(expr, {"__builtins__": {}})
        except:
            return False
    
    @staticmethod
    def _evaluate_expression(expression: str, variables: dict):
        """Вычисление выражения"""
        evaluator = ExpressionEvaluator()
        
        # Если выражение в кавычках - это текст
        if expression.startswith("'") and expression.endswith("'"):
            return expression[1:-1]
        if expression.startswith('"') and expression.endswith('"'):
            return expression[1:-1]
        
        # Иначе вычисляем как число
        try:
            return evaluator.evaluate(expression, variables)
        except:
            return expression