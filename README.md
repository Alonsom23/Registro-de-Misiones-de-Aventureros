# Registro de Misiones de Aventureros

Diseñar una base de datos relacional utilizando SQLite que permita registrar información clave sobre misiones, héroes participantes y monstruos enfrentados en un mundo de aventuras.

## Modelo de Base de Datos

El diseño de la base de datos incluye las siguientes entidades y relaciones:

### Entidades Principales:
* **`heroes`**: Información sobre cada héroe (id, nombre, clase, nivel_experiencia).
* **`misiones`**: Detalles de cada misión (id, nombre, nivel_dificultad, localizacion, recompensa_oro).
* **`monstruos`**: Información sobre cada monstruo (id, nombre, tipo, nivel_amenaza).

### Tablas de Relación (Muchos-a-Muchos):
* **`misiones_heroes`**: Relación entre misiones y los héroes que participaron en ellas (mision_id, heroe_id, fecha_participacion, rol).
* **`misiones_monstruos`**: Relación entre misiones y los monstruos enfrentados en ellas (mision_id, monstruo_id, cantidad).

## Consideraciones Técnicas:

* **SQLite**: Base de datos ligera y de archivo único.
* **Claves Primarias (`INTEGER PRIMARY KEY AUTOINCREMENT`)**: Identificadores únicos y auto-generados para cada entidad principal.
* **Claves Foráneas (`FOREIGN KEY (...) REFERENCES ... ON DELETE CASCADE`)**: Aseguran la integridad referencial. `ON DELETE CASCADE` elimina automáticamente los registros relacionados en las tablas de unión si se elimina un registro de la tabla principal (ej. si se elimina un héroe, sus participaciones en `misiones_heroes` también se eliminan).
* **Restricciones `NOT NULL`**: Aseguran que los campos obligatorios siempre contengan un valor.
* **Restricciones `CHECK`**: Validar que los valores en ciertos campos (ej. `clase`, `nivel_dificultad`, `nivel_experiencia`, `tipo`, `nivel_amenaza`, `recompensa_oro`, `cantidad`) cumplan con criterios específicos o estén dentro de un conjunto de valores permitidos.

## Archivos del Proyecto:

* `create_database.py`: Script Python que contiene las sentencias SQL para crear todas las tablas y opcionalmente inserta algunos datos de ejemplo para probar el esquema.
* `guild.db`: El archivo de la base de datos SQLite. Se generará automáticamente al ejecutar `create_database.py`.

## Cómo Usar:

1.  Clona este repositorio o descarga la carpeta `tar13`.
2.  Navega a la carpeta `tar13/` en tu terminal.
3.  Ejecuta el script de creación de la base de datos:
    ```bash
    python create_database.py
    ```
    Esto creará el archivo `guild.db` y las tablas dentro de él. También insertará datos de ejemplo y los verificará.

## Verificación:

Puedes usar una herramienta de navegador de SQLite (como DB Browser for SQLite) para abrir el archivo `guild.db` y examinar la estructura de las tablas y los datos insertados.