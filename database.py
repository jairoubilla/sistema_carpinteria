# === INICIO: BASE DE DATOS Y CONSULTAS DEL TALLER (DATABASE.PY) ===
# Acá manejamos la conexión a PostgreSQL y todas las operaciones de lectura
# y escritura para presupuestos/órdenes, abonos (pagos_orden) y empleados.
from datetime import datetime
import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg2
# === FIN: BASE DE DATOS Y CONSULTAS DEL TALLER (DATABASE.PY) ===


# === INICIO: PARÁMETROS Y FUNCIÓN DE CONEXIÓN ===
# Cargamos el archivo .env ubicado en la misma carpeta que database.py
# para no dejar claves fijas en el código.
RUTA_ENV = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=RUTA_ENV)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "carpinteria_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")


from datetime import datetime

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

# === INICIO: APERTURA, CIERRE DE CAJA Y GASTOS DIARIOS ===
def asegurar_tablas_caja():
    # Crea las tablas de sesiones de caja y gastos si todavía no existen
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS cajas_diarias (
                id_caja SERIAL PRIMARY KEY,
                fecha VARCHAR(10) NOT NULL,
                monto_inicial NUMERIC(12, 2) NOT NULL DEFAULT 0,
                monto_cierre NUMERIC(12, 2),
                total_ingresos NUMERIC(12, 2) NOT NULL DEFAULT 0,
                total_gastos NUMERIC(12, 2) NOT NULL DEFAULT 0,
                estado VARCHAR(20) NOT NULL DEFAULT 'Abierta',
                hora_apertura VARCHAR(20),
                hora_cierre VARCHAR(20),
                observaciones TEXT DEFAULT ''
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS gastos_caja (
                id_gasto SERIAL PRIMARY KEY,
                id_caja INTEGER REFERENCES cajas_diarias(id_caja) ON DELETE SET NULL,
                fecha VARCHAR(20) NOT NULL,
                concepto VARCHAR(200) NOT NULL,
                categoria VARCHAR(80) DEFAULT 'General',
                monto NUMERIC(12, 2) NOT NULL,
                medio_pago VARCHAR(50) DEFAULT 'Efectivo',
                nota TEXT DEFAULT ''
            )
            """
        )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def obtener_caja_abierta_hoy():
    # Devuelve la caja abierta de hoy (o None si todavía no se abrió o ya se cerró)
    asegurar_tablas_caja()
    conexion = conectar_db()
    cursor = conexion.cursor()
    hoy_str = datetime.now().strftime("%d/%m/%Y")
    try:
        cursor.execute(
            """
            SELECT id_caja, fecha, monto_inicial, monto_cierre, total_ingresos,
                total_gastos, estado, hora_apertura, hora_cierre, observaciones
            FROM cajas_diarias
            WHERE fecha = %s AND estado = 'Abierta'
            ORDER BY id_caja DESC
            LIMIT 1
            """,
            (hoy_str,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


def abrir_caja_diaria(monto_inicial, observaciones=""):
    # Abre una nueva caja para el día actual
    asegurar_tablas_caja()
    if obtener_caja_abierta_hoy():
        raise ValueError("Ya existe una caja abierta para el día de hoy.")

    conexion = conectar_db()
    cursor = conexion.cursor()
    ahora = datetime.now()
    fecha_str = ahora.strftime("%d/%m/%Y")
    hora_str = ahora.strftime("%H:%M")
    try:
        cursor.execute(
            """
            INSERT INTO cajas_diarias (fecha, monto_inicial, estado, hora_apertura, observaciones)
            VALUES (%s, %s, 'Abierta', %s, %s)
            RETURNING id_caja
            """,
            (fecha_str, float(monto_inicial), hora_str, observaciones.strip()),
        )
        id_caja = cursor.fetchone()[0]
        conexion.commit()
        return id_caja
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def cerrar_caja_diaria(id_caja, monto_cierre_real, observaciones=""):
    # Calcula ingresos y gastos del día y cierra la caja
    asegurar_tablas_caja()
    ingresos_hoy, _ = obtener_cobros_del_dia()
    gastos_hoy, _ = obtener_total_gastos_del_dia()

    conexion = conectar_db()
    cursor = conexion.cursor()
    hora_str = datetime.now().strftime("%H:%M")
    try:
        cursor.execute(
            """
            UPDATE cajas_diarias
            SET monto_cierre = %s,
                total_ingresos = %s,
                total_gastos = %s,
                estado = 'Cerrada',
                hora_cierre = %s,
                observaciones = %s
            WHERE id_caja = %s
            """,
            (
                float(monto_cierre_real),
                float(ingresos_hoy),
                float(gastos_hoy),
                hora_str,
                observaciones.strip(),
                int(id_caja),
            ),
        )
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def registrar_gasto_caja(concepto, monto, categoria="Insumos", medio_pago="Efectivo", nota=""):
    # Registra una salida o gasto en la caja del día
    asegurar_tablas_caja()
    caja = obtener_caja_abierta_hoy()
    id_caja = caja[0] if caja else None

    conexion = conectar_db()
    cursor = conexion.cursor()
    fecha_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
    try:
        cursor.execute(
            """
            INSERT INTO gastos_caja (id_caja, fecha, concepto, categoria, monto, medio_pago, nota)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id_gasto
            """,
            (id_caja, fecha_hora, concepto.strip(), categoria.strip(), float(monto), medio_pago.strip(), nota.strip()),
        )
        id_gasto = cursor.fetchone()[0]
        conexion.commit()
        return id_gasto
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()


def obtener_gastos_del_dia():
    # Lista los gastos registrados en la fecha actual
    asegurar_tablas_caja()
    conexion = conectar_db()
    cursor = conexion.cursor()
    hoy_str = datetime.now().strftime("%d/%m/%Y")
    try:
        cursor.execute(
            """
            SELECT id_gasto, fecha, concepto, categoria, monto, medio_pago, nota
            FROM gastos_caja
            WHERE SPLIT_PART(fecha, ' ', 1) = %s
            ORDER BY id_gasto DESC
            """,
            (hoy_str,),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


def obtener_total_gastos_del_dia():
    # Suma el total de gastos registrados hoy
    asegurar_tablas_caja()
    conexion = conectar_db()
    cursor = conexion.cursor()
    hoy_str = datetime.now().strftime("%d/%m/%Y")
    try:
        cursor.execute(
            """
            SELECT COALESCE(SUM(monto), 0), COUNT(*)
            FROM gastos_caja
            WHERE SPLIT_PART(fecha, ' ', 1) = %s
            """,
            (hoy_str,),
        )
        total, cantidad = cursor.fetchone()
        return float(total or 0), int(cantidad or 0)
    finally:
        cursor.close()
        conexion.close()


def eliminar_gasto_caja(id_gasto):
    # Elimina un gasto puntual si se cargó por error
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute("DELETE FROM gastos_caja WHERE id_gasto = %s", (int(id_gasto),))
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        cursor.close()
        conexion.close()
# === FIN: APERTURA, CIERRE DE CAJA Y GASTOS DIARIOS ===

# === INICIO: FACTURACIÓN MENSUAL E HISTÓRICA ===
def obtener_resumen_facturacion():
    # Devuelve facturación mensual, histórico acumulado y saldo pendiente total
    conexion = conectar_db()
    cursor = conexion.cursor()
    mes_anio_actual = datetime.now().strftime("%m/%Y")
    try:
        # 1. Facturado/cobrado en el mes actual (por fecha de pago o fecha de orden)
        cursor.execute(
            """
            SELECT COALESCE(SUM(monto), 0)
            FROM pagos_orden
            WHERE SUBSTRING(SPLIT_PART(fecha_pago, ' ', 1), 4, 7) = %s
            """,
            (mes_anio_actual,),
        )
        pagos_mes = float(cursor.fetchone()[0] or 0.0)

        cursor.execute(
            """
            SELECT COALESCE(SUM(monto_total), 0)
            FROM presupuestos p
            WHERE SUBSTRING(fecha, 4, 7) = %s
            AND NOT EXISTS (SELECT 1 FROM pagos_orden po WHERE po.id_orden = p.id_orden)
            """,
            (mes_anio_actual,),
        )
        ordenes_mes_sin_pago = float(cursor.fetchone()[0] or 0.0)
        facturado_mensual = pagos_mes + ordenes_mes_sin_pago

        # 2. Histórico total: suma de pagos registrados + órdenes sin pagos en pagos_orden
        cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM pagos_orden")
        total_pagos_hist = float(cursor.fetchone()[0] or 0.0)

        cursor.execute(
            """
            SELECT COALESCE(SUM(monto_total), 0)
            FROM presupuestos p
            WHERE NOT EXISTS (SELECT 1 FROM pagos_orden po WHERE po.id_orden = p.id_orden)
            """
        )
        total_ordenes_sin_pago = float(cursor.fetchone()[0] or 0.0)
        facturado_historico = total_pagos_hist + total_ordenes_sin_pago

        # 3. Saldo pendiente total
        cursor.execute("SELECT COALESCE(SUM(saldo_pendiente), 0) FROM presupuestos")
        saldo_pendiente = float(cursor.fetchone()[0] or 0.0)

        return {
            "mensual": facturado_mensual,
            "historico": facturado_historico,
            "saldo_pendiente": saldo_pendiente,
            "mes_anio": mes_anio_actual,
        }
    finally:
        cursor.close()
        conexion.close()
# === FIN: FACTURACIÓN MENSUAL E HISTÓRICA ===

# === INICIO: REPORTE ENTRADAS VS SALIDAS ===
def obtener_reporte_entradas_vs_salidas():
    # Compara lo que entra (cobros/abonos) vs lo que sale (gastos_caja) en el mes y en el histórico
    asegurar_tablas_caja()
    conexion = conectar_db()
    cursor = conexion.cursor()
    mes_anio_actual = datetime.now().strftime("%m/%Y")
    try:
        # -- ENTRADAS DEL MES --
        cursor.execute(
            """
            SELECT COALESCE(SUM(monto), 0)
            FROM pagos_orden
            WHERE SUBSTRING(SPLIT_PART(fecha_pago, ' ', 1), 4, 7) = %s
            """,
            (mes_anio_actual,),
        )
        pagos_mes = float(cursor.fetchone()[0] or 0.0)

        cursor.execute(
            """
            SELECT COALESCE(SUM(monto_total), 0)
            FROM presupuestos p
            WHERE SUBSTRING(fecha, 4, 7) = %s
            AND NOT EXISTS (SELECT 1 FROM pagos_orden po WHERE po.id_orden = p.id_orden)
            """,
            (mes_anio_actual,),
        )
        ordenes_mes_sin_pago = float(cursor.fetchone()[0] or 0.0)
        entradas_mes = pagos_mes + ordenes_mes_sin_pago

        # -- SALIDAS DEL MES --
        cursor.execute(
            """
            SELECT COALESCE(SUM(monto), 0)
            FROM gastos_caja
            WHERE SUBSTRING(SPLIT_PART(fecha, ' ', 1), 4, 7) = %s
            """,
            (mes_anio_actual,),
        )
        salidas_mes = float(cursor.fetchone()[0] or 0.0)

        # -- ENTRADAS HISTÓRICAS --
        cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM pagos_orden")
        total_pagos_hist = float(cursor.fetchone()[0] or 0.0)

        cursor.execute(
            """
            SELECT COALESCE(SUM(monto_total), 0)
            FROM presupuestos p
            WHERE NOT EXISTS (SELECT 1 FROM pagos_orden po WHERE po.id_orden = p.id_orden)
            """
        )
        total_ordenes_sin_pago = float(cursor.fetchone()[0] or 0.0)
        entradas_hist = total_pagos_hist + total_ordenes_sin_pago

        # -- SALIDAS HISTÓRICAS --
        cursor.execute("SELECT COALESCE(SUM(monto), 0) FROM gastos_caja")
        salidas_hist = float(cursor.fetchone()[0] or 0.0)

        return {
            "mes_anio": mes_anio_actual,
            "entradas_mes": entradas_mes,
            "salidas_mes": salidas_mes,
            "balance_mes": entradas_mes - salidas_mes,
            "entradas_hist": entradas_hist,
            "salidas_hist": salidas_hist,
            "balance_hist": entradas_hist - salidas_hist,
        }
    finally:
        cursor.close()
        conexion.close()
# === FIN: REPORTE ENTRADAS VS SALIDAS ===

# === INICIO: DETALLE DE MOVIMIENTOS (ENTRADAS Y SALIDAS) CON FILTRO ===
def _parsear_fecha_ddmmaaaa(texto_fecha):
    # Extrae la parte DD/MM/YYYY de 'DD/MM/YYYY' o 'DD/MM/YYYY HH:MM' y devuelve un date
    if not texto_fecha:
        return None
    parte_fecha = str(texto_fecha).strip().split(" ")[0]
    try:
        return datetime.strptime(parte_fecha, "%d/%m/%Y").date()
    except ValueError:
        return None


def obtener_movimientos_detallados(fecha_desde="", fecha_hasta="", tipo_filtro="Todos"):
    # Devuelve entradas y salidas filtradas por rango de fechas (DD/MM/YYYY) y tipo
    asegurar_tablas_caja()
    conexion = conectar_db()
    cursor = conexion.cursor()

    d_desde = _parsear_fecha_ddmmaaaa(fecha_desde) if fecha_desde.strip() else None
    d_hasta = _parsear_fecha_ddmmaaaa(fecha_hasta) if fecha_hasta.strip() else None

    if fecha_desde.strip() and d_desde is None:
        raise ValueError("La fecha 'Desde' debe tener formato DD/MM/YYYY.")
    if fecha_hasta.strip() and d_hasta is None:
        raise ValueError("La fecha 'Hasta' debe tener formato DD/MM/YYYY.")

    movimientos = []
    try:
        # 1. Entradas desde pagos_orden
        if tipo_filtro in ("Todos", "Entradas"):
            cursor.execute(
                """
                SELECT po.id_pago, po.id_orden, p.cliente_nombre, po.monto,
                    po.fecha_pago, po.medio_pago, po.nota
                FROM pagos_orden po
                LEFT JOIN presupuestos p ON p.id_orden = po.id_orden
                ORDER BY po.id_pago DESC
                """
            )
            for id_pago, id_orden, cliente, monto, fecha_pago, medio, nota in cursor.fetchall():
                f_obj = _parsear_fecha_ddmmaaaa(fecha_pago)
                if d_desde and (not f_obj or f_obj < d_desde):
                    continue
                if d_hasta and (not f_obj or f_obj > d_hasta):
                    continue

                detalle = f"Orden #{id_orden}" + (f" - {cliente}" if cliente else "")
                if nota:
                    detalle += f" ({nota})"

                movimientos.append(
                    {
                        "orden_sort": (f_obj or datetime.min.date(), str(fecha_pago or "")),
                        "fecha": fecha_pago or "",
                        "tipo": "Entrada",
                        "categoria": "Cobro / Abono",
                        "detalle": detalle,
                        "medio": medio or "Efectivo",
                        "monto": float(monto or 0.0),
                    }
                )

            # Órdenes que no tienen abonos en pagos_orden
            cursor.execute(
                """
                SELECT p.id_orden, p.cliente_nombre, p.monto_total, p.fecha, p.descripcion_trabajo
                FROM presupuestos p
                WHERE NOT EXISTS (SELECT 1 FROM pagos_orden po WHERE po.id_orden = p.id_orden)
                ORDER BY p.id_orden DESC
                """
            )
            for id_orden, cliente, monto_total, fecha_ord, desc in cursor.fetchall():
                f_obj = _parsear_fecha_ddmmaaaa(fecha_ord)
                if d_desde and (not f_obj or f_obj < d_desde):
                    continue
                if d_hasta and (not f_obj or f_obj > d_hasta):
                    continue

                detalle = f"Orden #{id_orden}" + (f" - {cliente}" if cliente else "")
                if desc:
                    detalle += f" ({desc})"

                movimientos.append(
                    {
                        "orden_sort": (f_obj or datetime.min.date(), str(fecha_ord or "")),
                        "fecha": fecha_ord or "",
                        "tipo": "Entrada",
                        "categoria": "Orden sin abono reg.",
                        "detalle": detalle,
                        "medio": "-",
                        "monto": float(monto_total or 0.0),
                    }
                )

        # 2. Salidas desde gastos_caja
        if tipo_filtro in ("Todos", "Salidas"):
            cursor.execute(
                """
                SELECT id_gasto, fecha, concepto, categoria, monto, medio_pago, nota
                FROM gastos_caja
                ORDER BY id_gasto DESC
                """
            )
            for id_gasto, fecha_g, concepto, categoria, monto, medio, nota in cursor.fetchall():
                f_obj = _parsear_fecha_ddmmaaaa(fecha_g)
                if d_desde and (not f_obj or f_obj < d_desde):
                    continue
                if d_hasta and (not f_obj or f_obj > d_hasta):
                    continue

                detalle = concepto or f"Gasto #{id_gasto}"
                if nota:
                    detalle += f" ({nota})"

                movimientos.append(
                    {
                        "orden_sort": (f_obj or datetime.min.date(), str(fecha_g or "")),
                        "fecha": fecha_g or "",
                        "tipo": "Salida",
                        "categoria": categoria or "General",
                        "detalle": detalle,
                        "medio": medio or "Efectivo",
                        "monto": float(monto or 0.0),
                    }
                )

        movimientos.sort(key=lambda m: m["orden_sort"], reverse=True)

        total_entradas = sum(m["monto"] for m in movimientos if m["tipo"] == "Entrada")
        total_salidas = sum(m["monto"] for m in movimientos if m["tipo"] == "Salida")

        return {
            "movimientos": movimientos,
            "total_entradas": total_entradas,
            "total_salidas": total_salidas,
            "balance": total_entradas - total_salidas,
        }
    finally:
        cursor.close()
        conexion.close()
# === FIN: DETALLE DE MOVIMIENTOS (ENTRADAS Y SALIDAS) CON FILTRO ===

# === INICIO: COMPARATIVO ÓRDENES APROBADAS VS RECHAZADAS ===
def obtener_comparativo_presupuestos():
    # Devuelve cantidad, monto y tasa de aprobación entre órdenes aprobadas y rechazadas
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            SELECT
                COUNT(*) FILTER (
                    WHERE LOWER(TRIM(COALESCE(estado, ''))) IN (
                        'aprobado', 'aprobadas', 'en taller', 'terminado', 'entregado'
                    )
                ) AS cant_aprobadas,
                COALESCE(SUM(monto_total) FILTER (
                    WHERE LOWER(TRIM(COALESCE(estado, ''))) IN (
                        'aprobado', 'aprobadas', 'en taller', 'terminado', 'entregado'
                    )
                ), 0) AS monto_aprobadas,
                COUNT(*) FILTER (
                    WHERE LOWER(TRIM(COALESCE(estado, ''))) IN ('rechazado', 'rechazadas')
                ) AS cant_rechazadas,
                COALESCE(SUM(monto_total) FILTER (
                    WHERE LOWER(TRIM(COALESCE(estado, ''))) IN ('rechazado', 'rechazadas')
                ), 0) AS monto_rechazadas,
                COUNT(*) AS total_ordenes
            FROM presupuestos
            """
        )
        cant_ap, monto_ap, cant_rech, monto_rech, total_ord = cursor.fetchone()
        cant_ap = int(cant_ap or 0)
        monto_ap = float(monto_ap or 0.0)
        cant_rech = int(cant_rech or 0)
        monto_rech = float(monto_rech or 0.0)
        total_ord = int(total_ord or 0)

        evaluadas = cant_ap + cant_rech
        tasa_aprobacion = (cant_ap / evaluadas * 100.0) if evaluadas > 0 else 0.0

        return {
            "cant_aprobadas": cant_ap,
            "monto_aprobadas": monto_ap,
            "cant_rechazadas": cant_rech,
            "monto_rechazadas": monto_rech,
            "total_ordenes": total_ord,
            "tasa_aprobacion": tasa_aprobacion,
        }
    finally:
        cursor.close()
        conexion.close()
# === FIN: COMPARATIVO ÓRDENES APROBADAS VS RECHAZADAS ===

# === INICIO: HISTORIAL MENSUAL DE GASTOS Y SALIDAS ===
def obtener_historial_gastos_mensual():
    # Devuelve resumen mensual de gastos: [{"mes_anio": "12/2026", "cantidad": 2, "total": 15000.0}, ...]
    asegurar_tablas_caja()
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            SELECT
                mes_anio,
                COUNT(*) AS cantidad_gastos,
                COALESCE(SUM(monto), 0) AS total_mes
            FROM (
                SELECT
                    SUBSTRING(SPLIT_PART(fecha, ' ', 1), 4, 7) AS mes_anio,
                    monto
                FROM gastos_caja
                WHERE LENGTH(SPLIT_PART(fecha, ' ', 1)) >= 10
            ) sub
            GROUP BY mes_anio
            ORDER BY
                SUBSTRING(mes_anio, 4, 4) DESC,
                SUBSTRING(mes_anio, 1, 2) DESC
            """
        )
        filas = cursor.fetchall()
        return [
            {
                "mes_anio": f[0],
                "cantidad": int(f[1] or 0),
                "total": float(f[2] or 0.0),
            }
            for f in filas
        ]
    finally:
        cursor.close()
        conexion.close()
# === FIN: HISTORIAL MENSUAL DE GASTOS Y SALIDAS ===
