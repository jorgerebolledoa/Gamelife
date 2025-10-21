from datetime import datetime, date, timedelta
from typing import List, Dict
from core.database import Database
from core.models import *

class HabitsManager:
    def __init__(self, db: Database):
        self.db = db
        self._check_and_reset_streaks()

    def _check_and_reset_streaks(self):
        """Verifica y resetea rachas si se rompieron"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Obtener todos los hábitos
        cursor.execute('SELECT id, frequency FROM habits')
        habits = cursor.fetchall()
        
        for habit_id, frequency in habits:
            # Obtener última fecha de completado
            cursor.execute('''
                SELECT completion_date FROM habit_completions 
                WHERE habit_id = ? 
                ORDER BY completion_date DESC 
                LIMIT 1
            ''', (habit_id,))
            
            last_completion = cursor.fetchone()
            
            if last_completion:
                last_date = datetime.strptime(last_completion[0], '%Y-%m-%d').date()
                today = date.today()
                
                # Verificar si se rompió la racha según la frecuencia
                broken = False
                if frequency == 'daily' and (today - last_date).days > 1:
                    broken = True
                elif frequency == 'weekly' and (today - last_date).days > 7:
                    broken = True
                elif frequency == 'monthly' and (today - last_date).days > 30:
                    broken = True
                
                if broken:
                    # Resetear racha
                    cursor.execute('UPDATE habits SET streak = 0 WHERE id = ?', (habit_id,))
        
        conn.commit()
        conn.close()

    def create_habit(self, name: str, frequency: str = "daily", 
                    target_count: int = 1, description: str = "") -> Habit:
        """Crea un nuevo hábito"""
        habit = Habit(name, frequency)
        habit.description = description
        habit.target_count = target_count

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO habits (name, description, frequency, target_count, streak, max_streak, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (habit.name, habit.description, habit.frequency, 
              habit.target_count, habit.streak, habit.max_streak, habit.created_at))

        habit.id = cursor.lastrowid
        conn.commit()
        conn.close()

        return habit

    def complete_habit(self, habit_id: int) -> bool:
        """Marca un hábito como completado para hoy"""
        today = date.today()
        
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Verificar si ya fue completado hoy
        cursor.execute('''
            SELECT id FROM habit_completions 
            WHERE habit_id = ? AND completion_date = ?
        ''', (habit_id, today))

        if cursor.fetchone():
            conn.close()
            return False  # Ya estaba completado

        # Registrar completado
        cursor.execute('''
            INSERT INTO habit_completions (habit_id, completion_date)
            VALUES (?, ?)
        ''', (habit_id, today))

        # Actualizar racha
        cursor.execute('''
            UPDATE habits 
            SET streak = streak + 1,
                max_streak = MAX(max_streak, streak + 1)
            WHERE id = ?
        ''', (habit_id,))

        conn.commit()
        conn.close()
        return True

    def get_habit_details(self, habit_id: int) -> Dict:
        """Obtiene detalles completos de un hábito"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT name, description, frequency, streak, max_streak, target_count
            FROM habits WHERE id = ?
        ''', (habit_id,))
        
        habit_data = cursor.fetchone()
        
        # Obtener completados de la última semana
        week_ago = date.today() - timedelta(days=7)
        cursor.execute('''
            SELECT COUNT(*) FROM habit_completions
            WHERE habit_id = ? AND completion_date >= ?
        ''', (habit_id, week_ago))

        weekly_completions = cursor.fetchone()[0]
        conn.close()

        if habit_data:
            name, description, frequency, streak, max_streak, target_count = habit_data
            return {
                'name': name,
                'description': description,
                'frequency': frequency,
                'streak': streak,
                'max_streak': max_streak,
                'target_count': target_count,
                'weekly_completions': weekly_completions,
                'weekly_rate': weekly_completions / 7.0
            }
        
        return {}

    def get_weekly_completion_rate(self, habit_id: int) -> float:
        """Calcula la tasa de completado semanal de un hábito"""
        week_ago = date.today() - timedelta(days=7)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT COUNT(*) FROM habit_completions
            WHERE habit_id = ? AND completion_date >= ?
        ''', (habit_id, week_ago))

        completions = cursor.fetchone()[0]
        conn.close()

        return completions / 7.0  # Completados vs días en la semana