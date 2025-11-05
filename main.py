from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import re

app = FastAPI(title="FastAPI Калькулятор", version="1.0")

# Хранилище для "текущего выражения" (в реальном проекте — БД или сессия)
current_expression = ""

class SimpleOperation(BaseModel):
    a: float
    b: float
    op: str  # '+', '-', '*', '/'

class ExpressionInput(BaseModel):
    expression: str

@app.get("/")
def root():
    return {"message": "Добро пожаловать в FastAPI-калькулятор!"}

# 1. Простые операции
@app.post("/calculate/simple")
def simple_calc(operation: SimpleOperation):
    a, b, op = operation.a, operation.b, operation.op
    if op == '+':
        result = a + b
    elif op == '-':
        result = a - b
    elif op == '*':
        result = a * b
    elif op == '/':
        if b == 0:
            raise HTTPException(status_code=400, detail="Деление на ноль запрещено")
        result = a / b
    else:
        raise HTTPException(status_code=400, detail="Неподдерживаемая операция. Используйте: +, -, *, /")
    return {"a": a, "b": b, "operation": op, "result": result}

# 2. Установка сложного выражения
@app.post("/expression/set")
def set_expression(expr: ExpressionInput):
    global current_expression
    expression = expr.expression.strip()
    
    # Базовая валидация: только цифры, скобки, операторы, точки и пробелы
    if not re.fullmatch(r'[\d+\-*/().\s]+', expression):
        raise HTTPException(status_code=400, detail="Выражение содержит недопустимые символы")
    
    # Проверка сбалансированности скобок
    if expression.count('(') != expression.count(')'):
        raise HTTPException(status_code=400, detail="Несбалансированные скобки")
    
    current_expression = expression
    return {"status": "success", "current_expression": current_expression}

# 3. Просмотр текущего выражения
@app.get("/expression/current")
def get_current_expression():
    return {"current_expression": current_expression if current_expression else "Выражение не задано"}

# 4. Выполнение выражения
@app.post("/expression/evaluate")
def evaluate_expression():
    global current_expression
    if not current_expression:
        raise HTTPException(status_code=400, detail="Нет выражения для вычисления")
    
    try:
        # ⚠️ ВНИМАНИЕ: eval() опасен в продакшене!
        # В учебных целях допустим, но в реальном API — использовать парсер (например, `asteval` или `simpleeval`)
        result = eval(current_expression)
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Деление на ноль в выражении")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка при вычислении: {str(e)}")
    
    return {"expression": current_expression, "result": result}

# Дополнительно: сброс выражения
@app.post("/expression/clear")
def clear_expression():
    global current_expression
    current_expression = ""
    return {"status": "cleared"}
