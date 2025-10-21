from datetime import datetime, date
from typing import List, Dict, Optional
from enum import Enum
import json

class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Status(Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"

class LifeArea:
    def __init__(self, name: str, description: str = ""):
        self.id = None
        self.name = name
        self.description = description
        self.created_at = datetime.now()
        self.priority = Priority.MEDIUM

class Goal:
    def __init__(self, title: str, description: str = ""):
        self.id = None
        self.title = title
        self.description = description
        self.life_area_id = None
        self.target_date = None
        self.created_at = datetime.now()
        self.status = Status.NOT_STARTED
        self.progress = 0.0  # 0-100%
        self.projects = []  # Lista de proyectos relacionados

class Project:
    def __init__(self, title: str, description: str = ""):
        self.id = None
        self.title = title
        self.description = description
        self.goal_id = None
        self.created_at = datetime.now()
        self.deadline = None
        self.status = Status.NOT_STARTED
        self.tasks = []  # Lista de tareas

class Task:
    def __init__(self, title: str):
        self.id = None
        self.title = title
        self.description = ""
        self.project_id = None
        self.created_at = datetime.now()
        self.due_date = None
        self.status = Status.NOT_STARTED
        self.priority = Priority.MEDIUM
        self.completed_at = None

class Habit:
    def __init__(self, name: str, frequency: str = "daily"):
        self.id = None
        self.name = name
        self.description = ""
        self.frequency = frequency  # daily, weekly, monthly
        self.target_count = 1  # Veces por período
        self.streak = 0  # Racha actual
        self.max_streak = 0
        self.created_at = datetime.now()
        self.completions = []  # Fechas de completado

class ShopItem:
    def __init__(self, name: str, price: int):
        self.id = None
        self.name = name
        self.description = ""
        self.price = price
        self.category = ""
        self.in_stock = True
        self.created_at = datetime.now()

class BattleMode:
    def __init__(self):
        self.active = False
        self.focus_tasks = []  # Tareas de enfoque
        self.start_time = None
        self.end_time = None
        self.motto = "Enfócate y ejecuta"