import os
from core.database import Database
from modules.dashboard import Dashboard
from modules.goals import GoalsManager
from modules.habits import HabitsManager
from modules.battle_mode import BattleMode
from modules.shop import ShopManager

class ProductivitySystem:
    def __init__(self):
        # Crear directorio de datos si no existe
        os.makedirs('data', exist_ok=True)
        
        self.db = Database()
        self.dashboard = Dashboard(self.db)
        self.goals_manager = GoalsManager(self.db)
        self.habits_manager = HabitsManager(self.db)
        self.battle_mode = BattleMode(self.db)
        self.shop_manager = ShopManager(self.db)
        
        self.running = True

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def wait_for_enter(self):
        input("\n↵ Presiona Enter para continuar...")

    def show_dashboard(self):
        """Muestra el panel principal"""
        self.clear_screen()
        print("🚀 TU TABLERO DE PRODUCTIVIDAD - MODO BATALLA")
        print("=" * 50)
        
        # Estadísticas
        stats = self.dashboard.get_overview_stats()
        print(f"\n📊 ESTADÍSTICAS:")
        print(f"   Tareas totales: {stats['total_tasks']}")
        print(f"   Completadas: {stats['completed_tasks']}")
        print(f"   En progreso: {stats['in_progress_tasks']}")
        print(f"   Completadas hoy: {stats['completed_today']}")
        print(f"   Progreso metas: {stats['avg_goal_progress']}%")
        print(f"   Racha hábitos: {stats['avg_habit_streak']} días")

        # Enfoque de hoy
        print(f"\n🎯 ENFOQUE DE HOY:")
        focus_tasks = self.dashboard.get_todays_focus()
        if focus_tasks:
            for task in focus_tasks:
                task_id, title, priority, project = task
                priority_icon = "🔴" if priority == "critical" else "🟡" if priority == "high" else "🔵"
                project_name = f" ({project})" if project else ""
                print(f"   {priority_icon} {title}{project_name}")
        else:
            print("   ¡No hay tareas prioritarias para hoy!")

        # Hábitos
        print(f"\n💪 HÁBITOS:")
        habits = self.dashboard.get_habit_streaks()
        if habits:
            for habit in habits[:5]:
                # Maneja tanto 4 como 5 valores por si acaso
                if len(habit) == 5:
                    habit_id, name, streak, max_streak, freq = habit
                else:
                    # Si solo hay 4 valores, asume que falta el ID
                    name, streak, max_streak, freq = habit
                    habit_id = None
                print(f"   🔥 {name}: {streak} días (máx: {max_streak})")
        else:
            print("   Aún no tienes hábitos configurados")

    def show_goals_menu(self):
        """Menú interactivo de metas"""
        while True:
            self.clear_screen()
            print("🎯 GESTIÓN DE METAS")
            print("=" * 30)
            
            goals = self.goals_manager.get_goals_with_projects()
            if goals:
                for goal in goals:
                    goal_id, title, progress, status, project_count, completed_projects = goal
                    progress_bar = "█" * int(progress / 10) + "░" * (10 - int(progress / 10))
                    print(f"\n{title}")
                    print(f"   [{progress_bar}] {progress}%")
                    print(f"   Proyectos: {completed_projects}/{project_count}")
            else:
                print("\n📝 Aún no tienes metas creadas")
            
            print("\n" + "=" * 30)
            print("1. Crear nueva meta")
            print("2. Actualizar progreso de meta")
            print("3. Volver al dashboard")
            
            choice = input("\nSelecciona una opción: ").strip()
            
            if choice == "1":
                self.create_goal_interactive()
            elif choice == "2":
                self.update_goal_progress_interactive()
            elif choice == "3":
                break
            else:
                print("❌ Opción no válida")
                self.wait_for_enter()

    def create_goal_interactive(self):
        """Crea una meta de forma interactiva"""
        self.clear_screen()
        print("🎯 CREAR NUEVA META")
        print("=" * 30)
        
        title = input("Nombre de la meta: ").strip()
        if not title:
            print("❌ El nombre es obligatorio")
            self.wait_for_enter()
            return
            
        description = input("Descripción (opcional): ").strip()
        target_date = input("Fecha objetivo (YYYY-MM-DD, opcional): ").strip()
        
        try:
            goal = self.goals_manager.create_goal(
                title=title,
                description=description,
                target_date=target_date if target_date else None
            )
            print(f"✅ Meta '{goal.title}' creada exitosamente!")
        except Exception as e:
            print(f"❌ Error al crear la meta: {e}")
        
        self.wait_for_enter()

    def update_goal_progress_interactive(self):
        """Actualiza progreso de meta de forma interactiva"""
        self.clear_screen()
        print("📈 ACTUALIZAR PROGRESO DE META")
        print("=" * 30)
        
        goals = self.goals_manager.get_goals_with_projects()
        if not goals:
            print("❌ No hay metas para actualizar")
            self.wait_for_enter()
            return
            
        for i, goal in enumerate(goals, 1):
            goal_id, title, progress, status, _, _ = goal
            print(f"{i}. {title} - {progress}%")
        
        try:
            choice = int(input("\nSelecciona el número de la meta: "))
            if 1 <= choice <= len(goals):
                goal_id = goals[choice-1][0]
                new_progress = float(input("Nuevo progreso (0-100): "))
                
                if 0 <= new_progress <= 100:
                    self.goals_manager.update_goal_progress(goal_id, new_progress)
                    print("✅ Progreso actualizado exitosamente!")
                else:
                    print("❌ El progreso debe estar entre 0 y 100")
            else:
                print("❌ Selección inválida")
        except ValueError:
            print("❌ Ingresa un número válido")
        
        self.wait_for_enter()

    def show_habits_menu(self):
        """Menú interactivo de hábitos"""
        while True:
            self.clear_screen()
            print("💪 GESTIÓN DE HÁBITOS")
            print("=" * 30)
            
            habits = self.dashboard.get_habit_streaks()
            if habits:
                print("\nTUS HÁBITOS:")
                for i, habit in enumerate(habits, 1):
                    habit_id, name, streak, max_streak, freq = habit  # CORREGIDO: agregado habit_id
                    print(f"{i}. {name} - 🔥 Racha: {streak} días (Máx: {max_streak})")
            else:
                print("\n📝 Aún no tienes hábitos configurados")
            
            print("\n" + "=" * 30)
            print("1. Crear nuevo hábito")
            print("2. Completar hábito para hoy")
            print("3. Ver estadísticas detalladas")
            print("4. Volver al dashboard")
            
            choice = input("\nSelecciona una opción: ").strip()
            
            if choice == "1":
                self.create_habit_interactive()
            elif choice == "2":
                self.complete_habit_interactive()
            elif choice == "3":
                self.show_habit_stats()
            elif choice == "4":
                break
            else:
                print("❌ Opción no válida")
                self.wait_for_enter()

    def create_habit_interactive(self):
        """Crea un hábito de forma interactiva"""
        self.clear_screen()
        print("💪 CREAR NUEVO HÁBITO")
        print("=" * 30)
        
        name = input("Nombre del hábito: ").strip()
        if not name:
            print("❌ El nombre es obligatorio")
            self.wait_for_enter()
            return
            
        description = input("Descripción (opcional): ").strip()
        frequency = input("Frecuencia (daily/weekly/monthly) [daily]: ").strip().lower()
        if not frequency:
            frequency = "daily"
        
        try:
            habit = self.habits_manager.create_habit(
                name=name,
                description=description,
                frequency=frequency
            )
            print(f"✅ Hábito '{habit.name}' creado exitosamente!")
        except Exception as e:
            print(f"❌ Error al crear el hábito: {e}")
        
        self.wait_for_enter()

    def complete_habit_interactive(self):  # CORREGIDO: indentación
        """Completa un hábito de forma interactiva"""
        self.clear_screen()
        print("✅ COMPLETAR HÁBITO")
        print("=" * 30)
        
        habits = self.dashboard.get_habit_streaks()
        if not habits:
            print("❌ No hay hábitos para completar")
            self.wait_for_enter()
            return  # CORREGIDO: return en la misma línea
            
        for i, habit in enumerate(habits, 1):
            habit_id, name, streak, max_streak, freq = habit
            print(f"{i}. {name} - Racha actual: {streak} días")
        
        try:
            choice = int(input("\nSelecciona el número del hábito: "))
            if 1 <= choice <= len(habits):
                habit_id = habits[choice-1][0]  # Ahora sí tenemos el ID correcto
                success = self.habits_manager.complete_habit(habit_id)
                if success:
                    # Obtener la nueva racha para mostrar
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute('SELECT streak FROM habits WHERE id = ?', (habit_id,))
                    new_streak = cursor.fetchone()[0]
                    conn.close()
                    
                    print(f"✅ ¡Hábito completado! Nueva racha: {new_streak} días 🎉")
                else:
                    print("ℹ️ Este hábito ya fue completado hoy")
            else:
                print("❌ Selección inválida")
        except ValueError:
            print("❌ Ingresa un número válido")
        
        self.wait_for_enter()

    def show_habit_stats(self):
        """Muestra estadísticas detalladas de hábitos"""
        self.clear_screen()
        print("📊 ESTADÍSTICAS DETALLADAS DE HÁBITOS")
        print("=" * 40)
        
        habits = self.dashboard.get_habit_streaks()
        if habits:
            total_streak = sum(habit[2] for habit in habits)  # CORREGIDO: índice 2 para streak
            avg_streak = total_streak / len(habits)
            max_streak = max(habit[3] for habit in habits)  # CORREGIDO: índice 3 para max_streak
            
            print(f"\n📈 ESTADÍSTICAS GENERALES:")
            print(f"   Total de hábitos: {len(habits)}")
            print(f"   Racha promedio: {avg_streak:.1f} días")
            print(f"   Racha máxima: {max_streak} días")
            
            print(f"\n🔥 HÁBITOS CON MEJOR RACHA:")
            sorted_habits = sorted(habits, key=lambda x: x[2], reverse=True)  # CORREGIDO: índice 2
            for habit in sorted_habits[:3]:
                habit_id, name, streak, max_streak, freq = habit
                print(f"   {name}: {streak} días (máx: {max_streak})")
        else:
            print("❌ No hay hábitos para mostrar estadísticas")
        
        self.wait_for_enter()

    def show_battle_mode_menu(self):
        """Menú interactivo del modo batalla"""
        while True:
            self.clear_screen()
            print("⚔️ MODO BATALLA")
            print("=" * 25)
            
            status = self.battle_mode.get_status()
            if status["active"]:
                print("🔴 MODO BATALLA ACTIVO")
                print(f"⏱️  Tiempo restante: {status['time_remaining_minutes']} min")
                print(f"📊 Progreso: {status['tasks_completed']}/{status['tasks_total']} tareas")
                print(f"🎯 {self.battle_mode.motto}")
                
                print("\nTAREAS DE ENFOQUE:")
                for task in self.battle_mode.focus_tasks:
                    task_id, title, priority, task_status = task
                    status_icon = "✅" if task_status == "completed" else "🟡"
                    print(f"   {status_icon} {title}")
            else:
                print("🟢 MODO BATALLA INACTIVO")
                print("Listo para activar el enfoque máximo")
            
            print("\n" + "=" * 25)
            if status["active"]:
                print("1. Desactivar modo batalla")
                print("2. Actualizar estado")
            else:
                print("1. Activar modo batalla (90 min)")
                print("2. Activar modo batalla personalizado")
            print("3. Volver al dashboard")
            
            choice = input("\nSelecciona una opción: ").strip()
            
            if choice == "1":
                if status["active"]:
                    self.battle_mode.deactivate()
                    print("✅ Modo batalla desactivado")
                else:
                    self.battle_mode.activate()
                    print("🔴 ¡MODO BATALLA ACTIVADO! Enfócate y ejecuta.")
                self.wait_for_enter()
            elif choice == "2":
                if status["active"]:
                    # Solo actualizar la vista
                    pass
                else:
                    duration = input("Duración en minutos: ").strip()
                    try:
                        self.battle_mode.activate(duration_minutes=int(duration))
                        print(f"🔴 ¡MODO BATALLA ACTIVADO por {duration} minutos!")
                    except ValueError:
                        print("❌ Ingresa un número válido")
                    self.wait_for_enter()
            elif choice == "3":
                break
            else:
                print("❌ Opción no válida")
                self.wait_for_enter()

    def show_shop_menu(self):  # CORREGIDO: indentación correcta
        """Menú interactivo de la tiendita"""
        while True:
            self.clear_screen()
            print("🛒 LA TIENDITA")
            print("=" * 35)
            print("Sistema de recompensas por productividad\n")
            
            # Mostrar categorías
            categories = self.shop_manager.get_categories()
            items = self.shop_manager.get_items_by_category()
            
            if items:
                current_category = None
                for item in items:
                    item_id, name, description, price, category = item
                    
                    # Mostrar categoría como título
                    if category != current_category:
                        print(f"\n📁 {category.upper()}:")
                        current_category = category
                    
                    print(f"   🏷️  {name}")
                    print(f"      💰 {price} puntos")
                    print(f"      📝 {description}")
                    print()
            else:
                print("🏪 La tienda está vacía por ahora")
                print("Agrega algunos items para comenzar!")
            
            print("=" * 35)
            print("1. Agregar nuevo item a la tienda")
            print("2. Comprar item (simulación)")
            print("3. Ver items por categoría")
            print("4. Volver al dashboard")
            
            choice = input("\nSelecciona una opción: ").strip()
            
            if choice == "1":
                self.add_shop_item_interactive()
            elif choice == "2":
                self.buy_item_interactive()
            elif choice == "3":
                self.show_shop_by_category()
            elif choice == "4":
                break
            else:
                print("❌ Opción no válida")
                self.wait_for_enter()

    def show_shop_by_category(self):  # CORREGIDO: indentación y método de clase
        """Muestra items filtrados por categoría"""
        self.clear_screen()
        print("🛒 TIENDA POR CATEGORÍAS")
        print("=" * 30)
        
        categories = self.shop_manager.get_categories()
        if not categories:
            print("❌ No hay categorías disponibles")
            self.wait_for_enter()
            return
        
        print("\n📂 CATEGORÍAS DISPONIBLES:")
        for i, category in enumerate(categories, 1):
            print(f"{i}. {category}")
        
        try:
            choice = int(input("\nSelecciona una categoría: "))
            if 1 <= choice <= len(categories):
                selected_category = categories[choice-1]
                items = self.shop_manager.get_items_by_category(selected_category)
                
                self.clear_screen()
                print(f"🛒 TIENDA - {selected_category.upper()}")
                print("=" * 30)
                
                if items:
                    for item in items:
                        item_id, name, description, price, category = item
                        print(f"\n🏷️  {name}")
                        print(f"   💰 {price} puntos")
                        print(f"   📝 {description}")
                else:
                    print(f"❌ No hay items en la categoría {selected_category}")
            else:
                print("❌ Selección inválida")
        except ValueError:
            print("❌ Ingresa un número válido")
        
        self.wait_for_enter()

    def add_shop_item_interactive(self):  # AGREGADO: faltaba este método
        """Agrega un item a la tienda de forma interactiva"""
        self.clear_screen()
        print("🛒 AGREGAR ITEM A LA TIENDA")
        print("=" * 30)
        
        name = input("Nombre del item: ").strip()
        if not name:
            print("❌ El nombre es obligatorio")
            self.wait_for_enter()
            return
            
        description = input("Descripción: ").strip()
        category = input("Categoría: ").strip()
        
        try:
            price = int(input("Precio en puntos: "))
            item = self.shop_manager.add_item(
                name=name,
                price=price,
                description=description,
                category=category
            )
            print(f"✅ Item '{item.name}' agregado a la tienda!")
        except ValueError:
            print("❌ El precio debe ser un número")
        except Exception as e:
            print(f"❌ Error al agregar el item: {e}")
        
        self.wait_for_enter()

    def buy_item_interactive(self):  # AGREGADO: faltaba este método
        """Simula la compra de un item"""
        self.clear_screen()
        print("🛒 COMPRAR ITEM (SIMULACIÓN)")
        print("=" * 30)
        print("Este es un sistema simulado. En una versión completa,")
        print("los puntos se ganarían completando tareas y hábitos.\n")
        
        items = self.shop_manager.get_items_by_category()
        if not items:
            print("❌ No hay items disponibles para comprar")
            self.wait_for_enter()
            return
            
        for i, item in enumerate(items, 1):
            item_id, name, description, price, category = item
            print(f"{i}. {name} - {price} puntos")
        
        try:
            choice = int(input("\nSelecciona el número del item: "))
            if 1 <= choice <= len(items):
                item_id = items[choice-1][0]
                points = int(input("Ingresa tus puntos disponibles: "))
                
                success = self.shop_manager.purchase_item(item_id, points)
                if success:
                    print("✅ ¡Compra exitosa! Item adquirido 🎉")
                else:
                    print("❌ Puntos insuficientes para comprar este item")
            else:
                print("❌ Selección inválida")
        except ValueError:
            print("❌ Ingresa un número válido")
        
        self.wait_for_enter()

    def main_menu(self):
        """Menú principal mejorado"""
        while self.running:
            self.show_dashboard()
            
            print("\n" + "=" * 50)
            print("OPCIONES PRINCIPALES:")
            print("1. 🎯 Gestión de Metas")
            print("2. 💪 Gestión de Hábitos")
            print("3. ⚔️ Modo Batalla")
            print("4. 🛒 La Tiendita")
            print("5. ❌ Salir del sistema")
            
            choice = input("\nSelecciona una opción: ").strip()
            
            if choice == "1":
                self.show_goals_menu()
            elif choice == "2":
                self.show_habits_menu()
            elif choice == "3":
                self.show_battle_mode_menu()
            elif choice == "4":
                self.show_shop_menu()
            elif choice == "5":
                print("\n👋 ¡Hasta la próxima! Sigue avanzando 💪")
                self.running = False
            else:
                print("❌ Opción no válida. Intenta de nuevo.")
                self.wait_for_enter()

if __name__ == "__main__":
    system = ProductivitySystem()
    system.main_menu()