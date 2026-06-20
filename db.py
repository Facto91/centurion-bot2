"""
db.py
Módulo de persistencia para el chatbot de gestión de vacaciones
de Centurión Cerramientos.

Usa SQLite (incluido en la librería estándar de Python, no requiere
instalación adicional). Define dos tablas:

- empleados: datos y saldo de vacaciones de cada empleado.
- solicitudes: historial de pedidos de vacaciones con su estado final.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "centurion_vacaciones.db")


def conectar():
    """Devuelve una conexión a la base de datos SQLite."""
    conexion = sqlite3.connect(DB_PATH)
    conexion.row_factory = sqlite3.Row
    return conexion


def init_db(reiniciar=False):
    """
    Crea las tablas si no existen y carga empleados de prueba.
    Si reiniciar=True, borra el archivo de base de datos y arranca de cero
    (útil para pruebas de estrés repetidas).
    """
    if reiniciar and os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS empleados (
            legajo INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            antiguedad_anios INTEGER NOT NULL,
            saldo_dias INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS solicitudes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            legajo INTEGER NOT NULL,
            fecha_inicio TEXT NOT NULL,
            dias_solicitados INTEGER NOT NULL,
            requiere_aprobacion INTEGER NOT NULL,
            estado TEXT NOT NULL,
            fecha_registro TEXT NOT NULL,
            FOREIGN KEY (legajo) REFERENCES empleados (legajo)
        )
    """)

    # Datos de prueba: solo se insertan si la tabla está vacía,
    # para no duplicar registros en ejecuciones sucesivas.
    cursor.execute("SELECT COUNT(*) AS total FROM empleados")
    if cursor.fetchone()["total"] == 0:
        empleados_prueba = [
            (101, "Marcos Funes", 3, 14),
            (102, "Lucía Beltrán", 7, 21),
            (103, "Hugo Paredes", 12, 28),
            (104, "Romina Ibarra", 1, 14),
        ]
        cursor.executemany(
            "INSERT INTO empleados (legajo, nombre, antiguedad_anios, saldo_dias) "
            "VALUES (?, ?, ?, ?)",
            empleados_prueba,
        )

    conexion.commit()
    conexion.close()


def obtener_empleado(legajo):
    """Devuelve los datos del empleado o None si no existe."""
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM empleados WHERE legajo = ?", (legajo,))
    fila = cursor.fetchone()
    conexion.close()
    return dict(fila) if fila else None


def actualizar_saldo(legajo, nuevo_saldo):
    """Actualiza el saldo de días disponibles de un empleado."""
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute(
        "UPDATE empleados SET saldo_dias = ? WHERE legajo = ?",
        (nuevo_saldo, legajo),
    )
    conexion.commit()
    conexion.close()


def registrar_solicitud(legajo, fecha_inicio, dias_solicitados, requiere_aprobacion, estado):
    """Inserta una nueva solicitud de vacaciones en el historial."""
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute(
        """
        INSERT INTO solicitudes
            (legajo, fecha_inicio, dias_solicitados, requiere_aprobacion, estado, fecha_registro)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            legajo,
            fecha_inicio,
            dias_solicitados,
            1 if requiere_aprobacion else 0,
            estado,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )
    conexion.commit()
    conexion.close()


def obtener_solicitudes_por_legajo(legajo):
    """Devuelve el historial de solicitudes de un empleado (más recientes primero)."""
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT * FROM solicitudes WHERE legajo = ? ORDER BY id DESC",
        (legajo,),
    )
    filas = cursor.fetchall()
    conexion.close()
    return [dict(fila) for fila in filas]
