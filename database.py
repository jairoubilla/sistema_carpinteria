# === INICIO: BASE DE DATOS Y CONSULTAS DEL TALLER (DATABASE.PY) ===
# Acá manejamos la conexión a PostgreSQL y todas las operaciones de lectura
# y escritura para presupuestos/órdenes, abonos (pagos_orden) y empleados.
import os
from datetime import datetime
import psycopg2
# === FIN: BASE DE DATOS Y CONSULTAS DEL TALLER (DATABASE.PY) ===


# === INICIO: PARÁMETROS Y FUNCIÓN DE CONEXIÓN ===
# Leemos los datos de conexión desde variables de entorno (o .env si lo cargás al arrancar)
# para no dejar claves fijas en el código.
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "carpinteria_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")


def conectar_db():
    # Establecemos la conexión con el servidor PostgreSQL
    conexion = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )
    return conexion
# === FIN: PARÁMETROS Y FUNCIÓN DE CONEXIÓN ===


# === INICIO: PRESUPUESTOS Y ÓRDENES DE TRABAJO ===
# --- INICIO: ALTA Y BÚSQUEDA DE ÓRDENES ---
def guardar_en_postgres(presu):
    # Inserta una orden/presupuesto nuevo en la tabla presupuestos
    conexion = conectar_db()
    cursor = conexion.cursor()

    sql = """
        INSERT INTO presupuestos (
            id_orden, cliente_nombre, cliente_telefono, monto_total,
            estado, saldo_pendiente, fecha, empleado_asignado, descripcion_trabajo
            )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    valores = (
        presu.id_orden,
        presu.cliente.nombre,
        presu.cliente.telefono,
        presu.total,
        presu.estado,
        presu.finanzas.saldo_pendiente,
        presu.fecha,
        getattr(presu, "empleado_asignado", None),  # Evita error si todavía no tiene atributo empleado_asignado
        getattr(presu, "descripcion_trabajo", ""),
    )

    cursor.execute(sql, valores)
    conexion.commit()  # Guardamos los cambios en el servidor

    cursor.close()
    conexion.close()


def buscar_presupuestos(termino):
    # Busca coincidencias por cliente, teléfono, empleado o descripción (sin importar mayúsculas)
    conexion = conectar_db()
    cursor = conexion.cursor()

    patron = f"%{termino.strip()}%"
    sql = """
        SELECT id_orden, cliente_nombre, cliente_telefono, monto_total, saldo_pendiente, estado, empleado_asignado, descripcion_trabajo, fecha
        FROM presupuestos
        WHERE cliente_nombre ILIKE %s
            OR COALESCE(cliente_telefono, '') ILIKE %s
            OR COALESCE(empleado_asignado, '') ILIKE %s
            OR COALESCE(descripcion_trabajo, '') ILIKE %s

        ORDER BY id_orden DESC
    """
    cursor.execute(sql, (patron, patron, patron, patron))
    resultados = cursor.fetchall()

    cursor.close()
    conexion.close()

    return resultados
# --- FIN: ALTA Y BÚSQUEDA DE ÓRDENES ---

# --- INICIO: ACTUALIZACIÓN Y BAJA DE ÓRDENES ---
def actualizar_estado_en_postgres(presu):
    # Cambia el estado de la orden (ej. Pendiente, En proceso, Terminado, etc.)
    conexion = conectar_db()
    cursor = conexion.cursor()

    sql = "UPDATE presupuestos SET estado = %s WHERE id_orden = %s"
    cursor.execute(sql, (presu.estado, presu.id_orden))
    conexion.commit()

    cursor.close()
    conexion.close()


def actualizar_pago_en_postgres(presu):
    # Actualiza directamente el saldo pendiente de la orden
    conexion = conectar_db()
    cursor = conexion.cursor()

    sql = "UPDATE presupuestos SET saldo_pendiente = %s WHERE id_orden = %s"
    cursor.execute(sql, (presu.finanzas.saldo_pendiente, presu.id_orden))
    conexion.commit()

    cursor.close()
    conexion.close()


def eliminar_en_postgres(presu):
    # Borra una orden usando el objeto presupuesto (si tiene pagos asociados, usar eliminar_orden_en_postgres)
    conexion = conectar_db()
    cursor = conexion.cursor()

    sql = "DELETE FROM presupuestos WHERE id_orden = %s"
    cursor.execute(sql, (presu.id_orden,))
    conexion.commit()

    cursor.close()
    conexion.close()


def asignar_empleado_en_postgres(id_orden, empleado):
    # Asigna o cambia el empleado/encargado de una orden y devuelve si afectó alguna fila
    conexion = conectar_db()
    cursor = conexion.cursor()

    sql = "UPDATE presupuestos SET empleado_asignado = %s WHERE id_orden = %s"
    cursor.execute(sql, (empleado, id_orden))
    actualizadas = cursor.rowcount
    conexion.commit()

    cursor.close()
    conexion.close()
    return actualizadas > 0


def actualizar_descripcion_en_postgres(id_orden, nueva_descripcion):
    # Actualiza el texto de descripción del trabajo con rollback ante cualquier fallo
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            UPDATE presupuestos
            SET descripcion_trabajo = %s
            WHERE id_orden = %s
            """,
            (nueva_descripcion.strip(), int(id_orden)),
        )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def eliminar_orden_en_postgres(id_orden):
    # Primero borra los pagos ligados a la orden y después la orden en sí
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute("DELETE FROM pagos_orden WHERE id_orden = %s", (int(id_orden),))
        cursor.execute("DELETE FROM presupuestos WHERE id_orden = %s", (int(id_orden),))
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()
# --- FIN: ACTUALIZACIÓN Y BAJA DE ÓRDENES ---
# === FIN: PRESUPUESTOS Y ÓRDENES DE TRABAJO ===


# === INICIO: ESTADÍSTICAS Y MOVIMIENTO DIARIO ===
# --- INICIO: TOTALES GENERALES Y AVANZADOS ---
def obtener_estadisticas():
    # Trae totales generales de facturación, deuda pendiente y cantidad de órdenes
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute("SELECT SUM(monto_total), SUM(saldo_pendiente), COUNT(*) FROM presupuestos")
    resultado = cursor.fetchone()

    cursor.close()
    conexion.close()

    # Si la tabla está vacía, PostgreSQL devuelve None; lo pasamos a 0
    total_facturado = resultado[0] if resultado[0] is not None else 0.0
    total_deuda = resultado[1] if resultado[1] is not None else 0.0
    cantidad_trabajos = resultado[2] if resultado[2] is not None else 0

    return {
        "facturado": float(total_facturado),
        "deuda": float(total_deuda),
        "trabajos": int(cantidad_trabajos),
    }


def obtener_estadisticas_avanzadas():
    # Agrupa órdenes por estado y por empleado asignado
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute("SELECT estado, COUNT(*) FROM presupuestos GROUP BY estado")
    por_estado = cursor.fetchall()

    cursor.execute(
        """
        SELECT empleado_asignado, COUNT(*), string_agg(CAST(id_orden AS VARCHAR), ', ')
        FROM presupuestos
        WHERE empleado_asignado IS NOT NULL
        GROUP BY empleado_asignado
        """
    )
    por_empleado = cursor.fetchall()

    cursor.close()
    conexion.close()

    return por_estado, por_empleado
# --- FIN: TOTALES GENERALES Y AVANZADOS ---

# --- INICIO: MOVIMIENTO DEL DÍA ---
def obtener_movimiento_del_dia():
    # Resume órdenes creadas hoy y la carga acumulada por empleado
    conexion = conectar_db()
    cursor = conexion.cursor()

    hoy_str = datetime.now().strftime("%d/%m/%Y")

    # Órdenes con fecha de hoy
    cursor.execute(
        """
        SELECT id_orden, cliente_nombre, monto_total, saldo_pendiente, estado, empleado_asignado
        FROM presupuestos
        WHERE fecha = %s
        ORDER BY id_orden DESC
        """,
        (hoy_str,),
    )
    ordenes_hoy = cursor.fetchall()

    # Totales financieros del día
    cursor.execute(
        """
        SELECT COUNT(*), COALESCE(SUM(monto_total), 0), COALESCE(SUM(saldo_pendiente), 0)
        FROM presupuestos
        WHERE fecha = %s
        """,
        (hoy_str,),
    )
    cant_hoy, facturado_hoy, saldo_hoy = cursor.fetchone()

    # Carga de trabajo por empleado
    cursor.execute(
        """
        SELECT
            empleado_asignado,
            COUNT(*) AS total_ordenes,
            COALESCE(SUM(monto_total), 0) AS monto_asignado,
            string_agg(CAST(id_orden AS VARCHAR), ', ' ORDER BY id_orden) AS ordenes
        FROM presupuestos
        WHERE empleado_asignado IS NOT NULL AND TRIM(empleado_asignado) != ''
        GROUP BY empleado_asignado
        ORDER BY total_ordenes DESC, empleado_asignado ASC
        """
    )
    carga_empleados = cursor.fetchall()

    cursor.close()
    conexion.close()

    return {
        "fecha": hoy_str,
        "cantidad": int(cant_hoy or 0),
        "facturado": float(facturado_hoy or 0.0),
        "saldo_pendiente": float(saldo_hoy or 0.0),
        "ordenes": ordenes_hoy,
        "carga_empleados": carga_empleados,
    }
# --- FIN: MOVIMIENTO DEL DÍA ---
# === FIN: ESTADÍSTICAS Y MOVIMIENTO DIARIO ===


# === INICIO: CAJA, ABONOS Y COBROS ===
def registrar_abono_parcial(id_orden, monto, medio_pago="Efectivo", nota=""):
    # Registra el pago en pagos_orden y descuenta el saldo pendiente sin bajar de 0
    conexion = conectar_db()
    cursor = conexion.cursor()

    fecha_hoy = datetime.now().strftime("%d/%m/%Y %H:%M")

    # 1. Insertar el abono individual
    cursor.execute(
        """
        INSERT INTO pagos_orden (id_orden, monto, fecha_pago, medio_pago, nota)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (id_orden, monto, fecha_hoy, medio_pago, nota),
    )

    # 2. Descontar del saldo pendiente de la orden
    cursor.execute(
        """
        UPDATE presupuestos
        SET saldo_pendiente = GREATEST(saldo_pendiente - %s, 0)
        WHERE id_orden = %s
        RETURNING saldo_pendiente
        """,
        (monto, id_orden),
    )
    nuevo_saldo = cursor.fetchone()[0]

    conexion.commit()
    cursor.close()
    conexion.close()
    return float(nuevo_saldo)


def obtener_pagos_orden(id_orden):
    # Devuelve todos los pagos registrados para una orden en orden cronológico de carga
    conexion = conectar_db()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT id_pago, monto, fecha_pago, medio_pago, nota
        FROM pagos_orden
        WHERE id_orden = %s
        ORDER BY id_pago ASC
        """,
        (id_orden,),
    )
    pagos = cursor.fetchall()

    cursor.close()
    conexion.close()
    return pagos


def obtener_cobros_del_dia():
    # Suma lo cobrado en pagos_orden para la fecha actual del servidor PostgreSQL
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            SELECT COALESCE(SUM(monto), 0), COUNT(*)
            FROM pagos_orden
            WHERE SPLIT_PART(fecha_pago, ' ', 1) = TO_CHAR(CURRENT_DATE, 'DD/MM/YYYY')
            """
        )
        total_cobrado, cantidad_pagos = cursor.fetchone()
        return float(total_cobrado or 0), int(cantidad_pagos or 0)
    finally:
        cursor.close()
        conexion.close()
# === FIN: CAJA, ABONOS Y COBROS ===


# === INICIO: EMPLEADOS DEL TALLER ===
def guardar_empleado_en_postgres(nombre, sector):
    # Crea un empleado activo y devuelve su id_empleado generado
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO empleados (nombre, sector, activo)
            VALUES (%s, %s, TRUE)
            RETURNING id_empleado
            """,
            (nombre.strip(), sector.strip()),
        )
        nuevo_id = cursor.fetchone()[0]
        conexion.commit()
        return nuevo_id
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def obtener_empleados(solo_activos=True):
    # Lista empleados ordenados por sector y nombre; por defecto filtra solo activos
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        sql = """
            SELECT id_empleado, nombre, sector, activo
            FROM empleados
        """
        if solo_activos:
            sql += " WHERE activo = TRUE"
        sql += " ORDER BY sector ASC, nombre ASC"

        cursor.execute(sql)
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()
# === FIN: EMPLEADOS DEL TALLER ===