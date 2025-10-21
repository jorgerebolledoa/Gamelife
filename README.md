productivity_system/
│
├── core/                    # Núcleo del sistema
│   ├── __init__.py
│   ├── models.py           # Modelos de datos
│   ├── database.py         # Gestión de base de datos
│   └── config.py           # Configuración
│
├── modules/                # Módulos específicos
│   ├── __init__.py
│   ├── dashboard.py        # Panel central
│   ├── goals.py           # Gestión de metas
│   ├── habits.py          # Seguimiento de hábitos
│   ├── projects.py        # Gestión de proyectos
│   ├── battle_mode.py     # Modo batalla
│   └── shop.py           # La Tiendita
│
├── ui/                    # Interfaz de usuario
│   ├── __init__.py
│   ├── console_ui.py     # Interfaz por consola
│   └── web_ui.py         # Interfaz web (opcional)
│
├── utils/                 # Utilidades
│   ├── __init__.py
│   ├── helpers.py
│   └── validators.py
│
├── data/                  # Datos de la aplicación
│   └── database.db       # Base de datos SQLite
│
├── main.py               # Punto de entrada
└── requirements.txt      # Dependencias