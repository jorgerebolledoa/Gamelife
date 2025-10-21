import sqlite3
import json
from datetime import datetime, date
from typing import List, Optional
from .models import *

class Database:
    def __init__(self, db_path: str = "data/productivity.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """Inicializa la base de datos con las tablas necesarias"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Tabla de áreas de vida
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS life_areas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                priority TEXT,
                created_at TIMESTAMP
            )
        ''')

        # Tabla de metas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                life_area_id INTEGER,
                target_date TIMESTAMP,
                created_at TIMESTAMP,
                status TEXT,
                progress REAL,
                FOREIGN KEY (life_area_id) REFERENCES life_areas (id)
            )
        ''')

        # Tabla de proyectos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                goal_id INTEGER,
                created_at TIMESTAMP,
                deadline TIMESTAMP,
                status TEXT,
                FOREIGN KEY (goal_id) REFERENCES goals (id)
            )
        ''')

        # Tabla de tareas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                project_id INTEGER,
                created_at TIMESTAMP,
                due_date TIMESTAMP,
                status TEXT,
                priority TEXT,
                completed_at TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        ''')

        # Tabla de hábitos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                frequency TEXT,
                target_count INTEGER,
                streak INTEGER,
                max_streak INTEGER,
                created_at TIMESTAMP
            )
        ''')

        # Tabla de completados de hábitos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS habit_completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_id INTEGER,
                completion_date DATE,
                FOREIGN KEY (habit_id) REFERENCES habits (id)
            )
        ''')

        # Tabla de la tiendita
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shop_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                price INTEGER,
                category TEXT,
                in_stock BOOLEAN,
                created_at TIMESTAMP
            )
        ''')

        conn.commit()
        conn.close()

    def get_connection(self):
        return sqlite3.connect(self.db_path)