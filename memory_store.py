import sqlite3

from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent

CARPETA_MEMORIA = BASE_DIR / "memoria"

CARPETA_MEMORIA.mkdir(exist_ok=True)

BASE_DATOS = (
    CARPETA_MEMORIA / "historial_academico.sqlite"
)


# ==========================================================
# INICIALIZAR MEMORIA DE LARGO PLAZO
# ==========================================================

def inicializar_memoria():

    with closing(sqlite3.connect(BASE_DATOS)) as conexion:

        conexion.execute("""
            CREATE TABLE IF NOT EXISTS historial_ejercicios (
                thread_id TEXT PRIMARY KEY,
                fecha_creacion TEXT NOT NULL,
                fecha_actualizacion TEXT NOT NULL,
                tipo_sistema INTEGER NOT NULL,
                funcion_transferencia TEXT NOT NULL,
                estado TEXT NOT NULL,
                aprobado INTEGER NOT NULL,
                enviado INTEGER NOT NULL,
                message_id INTEGER
            )
        """)

        conexion.commit()


# ==========================================================
# REGISTRAR O ACTUALIZAR EJERCICIO
# ==========================================================

def registrar_ejercicio(thread_id, estado):

    resultados = estado.get(
        "resultados_matematicos", {}
    )

    if not resultados.get("funcion_transferencia"):
        return False

    if not estado.get("borrador"):
        return False

    inicializar_memoria()

    fecha = datetime.now(timezone.utc).isoformat()

    with closing(sqlite3.connect(BASE_DATOS)) as conexion:

        conexion.execute("""
            INSERT INTO historial_ejercicios (
                thread_id,
                fecha_creacion,
                fecha_actualizacion,
                tipo_sistema,
                funcion_transferencia,
                estado,
                aprobado,
                enviado,
                message_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(thread_id) DO UPDATE SET
                fecha_actualizacion =
                    excluded.fecha_actualizacion,
                estado = excluded.estado,
                aprobado = excluded.aprobado,
                enviado = excluded.enviado,
                message_id = excluded.message_id
        """, (
            thread_id,
            fecha,
            fecha,
            resultados["tipo_sistema"],
            resultados["funcion_transferencia"],
            estado.get("estado", "DESCONOCIDO"),
            int(estado.get("aprobado") is True),
            int(estado.get("enviado") is True),
            estado.get("message_id")
        ))

        conexion.commit()

    return True


# ==========================================================
# RECUPERAR ANTECEDENTES ACADEMICOS
# ==========================================================

def consultar_antecedentes(tipo_sistema, limite=5):

    inicializar_memoria()

    with closing(sqlite3.connect(BASE_DATOS)) as conexion:

        conexion.row_factory = sqlite3.Row

        filas = conexion.execute("""
            SELECT
                tipo_sistema,
                funcion_transferencia,
                estado
            FROM historial_ejercicios
            WHERE tipo_sistema = ?
            ORDER BY fecha_actualizacion DESC
            LIMIT ?
        """, (
            tipo_sistema,
            limite
        )).fetchall()

    return [dict(fila) for fila in filas]


# ==========================================================
# CONSULTAR HISTORIAL GENERAL
# ==========================================================

def consultar_historial(limite=20):

    inicializar_memoria()

    with closing(sqlite3.connect(BASE_DATOS)) as conexion:

        conexion.row_factory = sqlite3.Row

        filas = conexion.execute("""
            SELECT *
            FROM historial_ejercicios
            ORDER BY fecha_actualizacion DESC
            LIMIT ?
        """, (limite,)).fetchall()

    return [dict(fila) for fila in filas]