from datetime import datetime
from typing import List, Optional
from core.database import Database
from core.models import *

class GoalsManager:
    def __init__(self, db: Database):
        self.db = db

    def create_goal(self, title: str, description: str = "", 
                   life_area_id: Optional[int] = None, 
                   target_date: Optional[datetime] = None) -> Goal:
        """Crea una nueva meta"""
        goal = Goal(title, description)
        goal.life_area_id = life_area_id
        goal.target_date = target_date

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO goals (title, description, life_area_id, target_date, created_at, status, progress)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (goal.title, goal.description, goal.life_area_id, 
              goal.target_date, goal.created_at, goal.status.value, goal.progress))

        goal.id = cursor.lastrowid
        conn.commit()
        conn.close()

        return goal

    def update_goal_progress(self, goal_id: int, progress: float):
        """Actualiza el progreso de una meta"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE goals SET progress = ? WHERE id = ?
        ''', (progress, goal_id))

        conn.commit()
        conn.close()

    def get_goals_with_projects(self) -> List[tuple]:
        """Obtiene metas con sus proyectos relacionados"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT g.id, g.title, g.progress, g.status,
                   COUNT(p.id) as project_count,
                   SUM(CASE WHEN p.status = 'completed' THEN 1 ELSE 0 END) as completed_projects
            FROM goals g
            LEFT JOIN projects p ON g.id = p.goal_id
            GROUP BY g.id
            ORDER BY g.progress DESC
        ''')

        goals = cursor.fetchall()
        conn.close()
        return goals