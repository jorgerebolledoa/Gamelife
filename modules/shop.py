from typing import List, Optional
from core.database import Database
from core.models import *

class ShopManager:
    def __init__(self, db: Database):
        self.db = db
        self._initialize_default_items()

    def _initialize_default_items(self):
        """Inicializa la tienda con items por defecto"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Verificar si ya hay items
        cursor.execute('SELECT COUNT(*) FROM shop_items')
        count = cursor.fetchone()[0]

        if count == 0:
            # Agregar items por defecto
            default_items = [
                ("Café Premium", "Una taza de café especial para tu sesión de trabajo", 50, "recompensa"),
                ("Sesión de Lectura", "30 minutos de lectura recreativa", 100, "experiencia"),
                ("Pausa Creativa", "15 minutos para caminar o meditar", 30, "salud"),
                ("Streaming Time", "1 hora de tu serie favorita", 150, "entretenimiento"),
                ("Comida Especial", "Un gusto culinario que te mereces", 200, "recompensa"),
                ("Curso Online", "Acceso a un curso de tu interés", 500, "desarrollo"),
                ("Libro Nuevo", "Un libro para tu colección", 300, "conocimiento"),
                ("Juego Relax", "Juego relajante para desconectar", 250, "entretenimiento")
            ]

            for name, description, price, category in default_items:
                cursor.execute('''
                    INSERT INTO shop_items (name, description, price, category, in_stock, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (name, description, price, category, True, datetime.now()))

            conn.commit()
            print("🛍️ Tienda inicializada con items por defecto!")
        
        conn.close()

    def add_item(self, name: str, price: int, description: str = "", 
                category: str = "general") -> ShopItem:
        """Añade un item a la tienda"""
        item = ShopItem(name, price)
        item.description = description
        item.category = category

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO shop_items (name, description, price, category, in_stock, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (item.name, item.description, item.price, 
              item.category, item.in_stock, item.created_at))

        item.id = cursor.lastrowid
        conn.commit()
        conn.close()

        return item

    def get_items_by_category(self, category: str = None) -> List[tuple]:
        """Obtiene items de la tienda, opcionalmente filtrados por categoría"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        if category:
            cursor.execute('''
                SELECT id, name, description, price, category 
                FROM shop_items 
                WHERE category = ? AND in_stock = 1
                ORDER BY price ASC
            ''', (category,))
        else:
            cursor.execute('''
                SELECT id, name, description, price, category 
                FROM shop_items 
                WHERE in_stock = 1
                ORDER BY category, price ASC
            ''')

        items = cursor.fetchall()
        conn.close()
        return items

    def purchase_item(self, item_id: int, points: int) -> bool:
        """Compra un item si hay puntos suficientes"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Obtener precio del item
        cursor.execute('SELECT price FROM shop_items WHERE id = ? AND in_stock = 1', (item_id,))
        result = cursor.fetchone()

        if not result:
            conn.close()
            return False

        price = result[0]

        if points >= price:
            # Marcar como comprado (aquí podrías moverlo a otra tabla de inventario)
            cursor.execute('UPDATE shop_items SET in_stock = 0 WHERE id = ?', (item_id,))
            conn.commit()
            conn.close()
            return True

        conn.close()
        return False

    def get_categories(self) -> List[str]:
        """Obtiene las categorías únicas de la tienda"""
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT DISTINCT category FROM shop_items WHERE in_stock = 1')
        categories = [row[0] for row in cursor.fetchall()]
        conn.close()

        return categories