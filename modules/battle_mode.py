from datetime import datetime, timedelta
from typing import List
from core.database import Database
from core.models import *

class BattleMode:
    def __init__(self, db: Database):
        self.db = db
        self.active = False
        self.start_time = None
        self.focus_tasks = []
        self.motto = "Enfócate y ejecuta"

    def activate(self, duration_minutes: int = 90, task_ids: List[int] = None):
        """Activa el modo batalla"""
        self.active = True
        self.start_time = datetime.now()
        self.end_time = self.start_time + timedelta(minutes=duration_minutes)
        
        if task_ids:
            self.focus_tasks = self._get_tasks_by_ids(task_ids)
        else:
            self.focus_tasks = self._get_priority_tasks()

    def deactivate(self):
        """Desactiva el modo batalla"""
        self.active = False
        self.start_time = None
        self.end_time = None
        self.focus_tasks = []

    def get_status(self) -> Dict:
        """Obtiene el estado actual del modo batalla"""
        if not self.active:
            return {"active": False}

        time_elapsed = datetime.now() - self.start_time
        time_remaining = self.end_time - datetime.now()
        
        completed = len([t for t in self.focus_tasks if t[3] == 'completed'])
        total = len(self.focus_tasks)

        return {
            "active": True,
            "motto": self.motto,
            "time_elapsed_minutes": int(time_elapsed.total_seconds() / 60),
            "time_remaining_minutes": max(0, int(time_remaining.total_seconds() / 60)),
            "tasks_completed": completed,
            "tasks_total": total,
            "completion_rate": completed / total if total > 0 else 0
        }

    def _get_tasks_by_ids(self, task_ids: List[int]) -> List[tuple]:
        """Obtiene tareas específicas por sus IDs"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        placeholders = ','.join('?' * len(task_ids))
        cursor.execute(f'''
            SELECT id, title, priority, status FROM tasks 
            WHERE id IN ({placeholders})
        ''', task_ids)

        tasks = cursor.fetchall()
        conn.close()
        return tasks

    def _get_priority_tasks(self) -> List[tuple]:
        """Obtiene tareas prioritarias para el modo batalla"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, title, priority, status 
            FROM tasks 
            WHERE status != 'completed'
            AND priority IN ('critical', 'high')
            ORDER BY 
                CASE priority 
                    WHEN 'critical' THEN 1
                    WHEN 'high' THEN 2
                END
            LIMIT 3
        ''')

        tasks = cursor.fetchall()
        conn.close()
        return tasks