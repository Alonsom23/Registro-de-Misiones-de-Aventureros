import sqlite3
import os

DB_NAME = 'guild.db'

def get_db_connection():
    """
    Establece y devuelve una conexión a la base de datos SQLite.
    Habilita la integridad de claves foráneas.
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Para acceder a las columnas por nombre
    conn.execute("PRAGMA foreign_keys = ON;") # Habilitar soporte de claves foráneas
    return conn

def create_tables():
    """
    Crea las tablas para la base de datos del gremio de aventureros:
    heroes, misiones, monstruos, misiones_heroes, misiones_monstruos.
    Incluye claves primarias, foráneas y restricciones CHECK.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Tabla heroes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS heroes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            clase TEXT NOT NULL CHECK (clase IN ('Guerrero', 'Mago', 'Arquero', 'Pícaro', 'Clérigo')),
            nivel_experiencia INTEGER NOT NULL CHECK (nivel_experiencia >= 1)
        )
    ''')
    print("Tabla 'heroes' creada o ya existe.")

    # Tabla misiones
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS misiones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            nivel_dificultad TEXT NOT NULL CHECK (nivel_dificultad IN ('Fácil', 'Normal', 'Difícil', 'Épico', 'Legendario')),
            localizacion TEXT NOT NULL,
            recompensa_oro INTEGER NOT NULL CHECK (recompensa_oro >= 0)
        )
    ''')
    print("Tabla 'misiones' creada o ya existe.")

    # Tabla monstruos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS monstruos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            tipo TEXT NOT NULL CHECK (tipo IN ('Dragón', 'Goblin', 'Orco', 'No-muerto', 'Bestia', 'Demonio', 'Elemental')),
            nivel_amenaza TEXT NOT NULL CHECK (nivel_amenaza IN ('Bajo', 'Medio', 'Alto', 'Mortal', 'Apocalíptico'))
        )
    ''')
    print("Tabla 'monstruos' creada o ya existe.")

    # Tabla misiones_heroes (relación muchos-a-muchos)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS misiones_heroes (
            mision_id INTEGER NOT NULL,
            heroe_id INTEGER NOT NULL,
            fecha_participacion TEXT, -- Opcional: formato YYYY-MM-DD
            rol TEXT,                -- Opcional: ej. 'Líder', 'Apoyo'
            PRIMARY KEY (mision_id, heroe_id),
            FOREIGN KEY (mision_id) REFERENCES misiones(id) ON DELETE CASCADE,
            FOREIGN KEY (heroe_id) REFERENCES heroes(id) ON DELETE CASCADE
        )
    ''')
    print("Tabla 'misiones_heroes' creada o ya existe.")

    # Tabla misiones_monstruos (relación muchos-a-muchos)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS misiones_monstruos (
            mision_id INTEGER NOT NULL,
            monstruo_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL CHECK (cantidad >= 1),
            PRIMARY KEY (mision_id, monstruo_id),
            FOREIGN KEY (mision_id) REFERENCES misiones(id) ON DELETE CASCADE,
            FOREIGN KEY (monstruo_id) REFERENCES monstruos(id) ON DELETE CASCADE
        )
    ''')
    print("Tabla 'misiones_monstruos' creada o ya existe.")

    conn.commit()
    conn.close()
    print(f"\nBase de datos '{DB_NAME}' y todas sus tablas creadas/verificadas exitosamente.")

def insert_sample_data():
    """
    Inserta algunos datos de ejemplo en las tablas para probar la estructura.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    print("\nInsertando datos de ejemplo...")

    # Insertar héroes
    heroes_data = [
        ("Arthur", "Guerrero", 10),
        ("Lyra", "Arquero", 8),
        ("Gandalf", "Mago", 12),
        ("Elara", "Clérigo", 9)
    ]
    cursor.executemany("INSERT OR IGNORE INTO heroes (nombre, clase, nivel_experiencia) VALUES (?, ?, ?)", heroes_data)
    print("Héroes insertados.")

    # Insertar misiones
    misiones_data = [
        ("Rescate en la Cueva del Eco", "Normal", "Montañas Nubladas", 500),
        ("Asalto al Nido del Dragón", "Épico", "Volcán Ardiente", 2500),
        ("Limpieza del Bosque Maldito", "Fácil", "Bosque Susurrante", 100),
        ("Defensa de la Ciudadela", "Difícil", "Ciudadela de Hierro", 1200)
    ]
    cursor.executemany("INSERT OR IGNORE INTO misiones (nombre, nivel_dificultad, localizacion, recompensa_oro) VALUES (?, ?, ?, ?)", misiones_data)
    print("Misiones insertadas.")

    # Insertar monstruos
    monstruos_data = [
        ("Goblin Rastreador", "Goblin", "Bajo"),
        ("Ogro de las Rocas", "Bestia", "Medio"),
        ("Wyvern del Fuego", "Dragón", "Alto"),
        ("Lich Ancestral", "No-muerto", "Mortal"),
        ("Elemental de Tierra", "Elemental", "Medio")
    ]
    cursor.executemany("INSERT OR IGNORE INTO monstruos (nombre, tipo, nivel_amenaza) VALUES (?, ?, ?)", monstruos_data)
    print("Monstruos insertados.")

    conn.commit()

    # Obtener IDs para las tablas de unión
    heroes_ids = {row['nombre']: row['id'] for row in cursor.execute("SELECT id, nombre FROM heroes").fetchall()}
    misiones_ids = {row['nombre']: row['id'] for row in cursor.execute("SELECT id, nombre FROM misiones").fetchall()}
    monstruos_ids = {row['nombre']: row['id'] for row in cursor.execute("SELECT id, nombre FROM monstruos").fetchall()}

    # Insertar misiones_heroes
    misiones_heroes_data = [
        (misiones_ids["Rescate en la Cueva del Eco"], heroes_ids["Arthur"], "2024-07-20", "Líder"),
        (misiones_ids["Rescate en la Cueva del Eco"], heroes_ids["Lyra"], "2024-07-20", "Apoyo"),
        (misiones_ids["Asalto al Nido del Dragón"], heroes_ids["Arthur"], "2024-07-22", "Líder"),
        (misiones_ids["Asalto al Nido del Dragón"], heroes_ids["Gandalf"], "2024-07-22", "Mago Principal"),
        (misiones_ids["Asalto al Nido del Dragón"], heroes_ids["Elara"], "2024-07-22", "Sanador"),
        (misiones_ids["Limpieza del Bosque Maldito"], heroes_ids["Lyra"], "2024-07-21", None)
    ]
    # Usamos REPLACE INTO para evitar duplicados si se ejecuta varias veces
    cursor.executemany("REPLACE INTO misiones_heroes (mision_id, heroe_id, fecha_participacion, rol) VALUES (?, ?, ?, ?)", misiones_heroes_data)
    print("Relaciones Misiones-Héroes insertadas.")

    # Insertar misiones_monstruos
    misiones_monstruos_data = [
        (misiones_ids["Rescate en la Cueva del Eco"], monstruos_ids["Goblin Rastreador"], 15),
        (misiones_ids["Rescate en la Cueva del Eco"], monstruos_ids["Ogro de las Rocas"], 2),
        (misiones_ids["Asalto al Nido del Dragón"], monstruos_ids["Wyvern del Fuego"], 1),
        (misiones_ids["Asalto al Nido del Dragón"], monstruos_ids["Lich Ancestral"], 1),
        (misiones_ids["Limpieza del Bosque Maldito"], monstruos_ids["Goblin Rastreador"], 8),
        (misiones_ids["Defensa de la Ciudadela"], monstruos_ids["Ogro de las Rocas"], 5)
    ]
    cursor.executemany("REPLACE INTO misiones_monstruos (mision_id, monstruo_id, cantidad) VALUES (?, ?, ?)", misiones_monstruos_data)
    print("Relaciones Misiones-Monstruos insertadas.")

    conn.commit()
    conn.close()
    print("Datos de ejemplo insertados exitosamente.")

def verify_data():
    """
    Verifica que los datos y las relaciones se hayan insertado correctamente.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    print("\n--- Verificación de Datos ---")
    print("Héroes:")
    for row in cursor.execute("SELECT * FROM heroes").fetchall():
        print(dict(row))

    print("\nMisiones:")
    for row in cursor.execute("SELECT * FROM misiones").fetchall():
        print(dict(row))

    print("\nMonstruos:")
    for row in cursor.execute("SELECT * FROM monstruos").fetchall():
        print(dict(row))

    print("\nMisiones y Héroes (Participaciones):")
    # Unir tablas para una vista más clara
    query = """
    SELECT
        m.nombre AS Mision,
        h.nombre AS Heroe,
        mh.fecha_participacion,
        mh.rol
    FROM misiones_heroes mh
    JOIN misiones m ON mh.mision_id = m.id
    JOIN heroes h ON mh.heroe_id = h.id;
    """
    for row in cursor.execute(query).fetchall():
        print(dict(row))

    print("\nMisiones y Monstruos (Enfrentamientos):")
    query = """
    SELECT
        m.nombre AS Mision,
        mo.nombre AS Monstruo,
        mo.tipo AS Tipo_Monstruo,
        momo.cantidad AS Cantidad_Enfrentada
    FROM misiones_monstruos momo
    JOIN misiones m ON momo.mision_id = m.id
    JOIN monstruos mo ON momo.monstruo_id = mo.id;
    """
    for row in cursor.execute(query).fetchall():
        print(dict(row))

    conn.close()


if __name__ == "__main__":
    # Opcional: Eliminar la base de datos existente para empezar de cero
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print(f"Base de datos '{DB_NAME}' existente eliminada.")

    create_tables()
    insert_sample_data()
    verify_data()