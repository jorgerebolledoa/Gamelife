from datetime import datetime, date, timedelta
from typing import Dict, List, Tuple
from core.database import Database
from core.models import *

class Dashboard:
    def __init__(self, db: Database):
        self.db = db

    def get_overview_stats(self) -> Dict:
        """Obtiene estadísticas generales del sistema"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Contar tareas por estado
        cursor.execute('''
            SELECT status, COUNT(*) FROM tasks GROUP BY status
        ''')
        task_stats = dict(cursor.fetchall())

        # Contar hábitos y racha promedio
        cursor.execute('SELECT AVG(streak), AVG(max_streak) FROM habits')
        habit_avg = cursor.fetchone()

        # Progreso de metas
        cursor.execute('SELECT AVG(progress) FROM goals')
        avg_progress = cursor.fetchone()[0] or 0

        # Tareas completadas hoy
        today = date.today()
        cursor.execute('''
            SELECT COUNT(*) FROM tasks 
            WHERE DATE(completed_at) = ? AND status = 'completed'
        ''', (today,))
        completed_today = cursor.fetchone()[0]

        conn.close()

        return {
            'total_tasks': sum(task_stats.values()),
            'completed_tasks': task_stats.get('completed', 0),
            'in_progress_tasks': task_stats.get('in_progress', 0),
            'avg_habit_streak': round(habit_avg[0] or 0, 1),
            'avg_goal_progress': round(avg_progress, 1),
            'completed_today': completed_today
        }

    def get_todays_focus(self) -> List[Tuple]:
        """Obtiene las tareas prioritarias para hoy"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT t.id, t.title, t.priority, p.title as project_name
            FROM tasks t
            LEFT JOIN projects p ON t.project_id = p.id
            WHERE t.status != 'completed'
            AND (t.due_date IS NULL OR t.due_date <= date('now', '+1 day'))
            ORDER BY 
                CASE t.priority 
                    WHEN 'critical' THEN 1
                    WHEN 'high' THEN 2
                    WHEN 'medium' THEN 3
                    ELSE 4
                END,
                t.due_date ASC
            LIMIT 5
        ''')

        focus_tasks = cursor.fetchall()
        conn.close()
        return focus_tasks

    def get_habit_streaks(self) -> List[Tuple]:  # CORREGIDO: misma indentación
        """Obtiene los hábitos con sus rachas actuales"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, name, streak, max_streak, frequency
            FROM habits
            ORDER BY streak DESC
        ''')

        habits = cursor.fetchall()
        conn.close()
        return habits