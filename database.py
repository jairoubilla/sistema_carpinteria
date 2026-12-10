import psycopg2

from datetime import datetime

def conectar_db():
    # Establecemos la conexion con el servidor postgreSQL
    conexion = psycopg2.connect(
        host= "localhost",
        database= "carpinteria_db",
        user= "postgres",
        password= "admin123"
    )
    return conexion

def guardar_en_postgres(presu):
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Consulta SQL para insertar datos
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
        getattr(presu, "empleado_asignado", None),  # Usamos getattr para manejar el caso donde empleado_asignado podría no existir
        getattr(presu, "descripcion_trabajo", ""),
    )
    
    cursor.execute(sql, valores)
    conexion.commit() # Guardamos los cambios en el servidor
    
    cursor.close()
    conexion.close()
    
def buscar_presupuestos(termino):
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

def actualizar_estado_en_postgres(presu):
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Consulta SQL para actualizar datos
    sql = "UPDATE presupuestos SET estado = %s WHERE id_orden = %s"
    cursor.execute(sql, (presu.estado, presu.id_orden))
    conexion.commit() # Guardamos los cambios en el servidor
    
    cursor.close()
    conexion.close()
    
def actualizar_pago_en_postgres(presu):
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Consulta SQL para actualizar datos
    sql = "UPDATE presupuestos SET saldo_pendiente = %s WHERE id_orden = %s"
    cursor.execute(sql, (presu.finanzas.saldo_pendiente, presu.id_orden))
    conexion.commit() # Guardamos los cambios en el servidor
    
    cursor.close()
    conexion.close()
    
def eliminar_en_postgres(presu):
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Consulta SQL para eliminar datos
    sql = "DELETE FROM presupuestos WHERE id_orden = %s"
    cursor.execute(sql, (presu.id_orden,))
    conexion.commit() # Guardamos los cambios en el servidor
    
    cursor.close()
    conexion.close()
    
def obtener_estadisticas():
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Consultas agregadas directamente a PostgreSQL
    cursor.execute("SELECT SUM(monto_total), SUM(saldo_pendiente), COUNT(*) FROM presupuestos")
    resultado = cursor.fetchone()
    
    cursor.close()
    conexion.close()
    
    # Si la tabla está vacía, PostgreSQL devuelve None. Lo manejamos con un operador or 0
    total_facturado = resultado[0] if resultado[0] is not None else 0.0
    total_deuda = resultado[1] if resultado[1] is not None else 0.0
    cantidad_trabajos = resultado[2] if resultado[2] is not None else 0
    
    return {
        "facturado": float(total_facturado),
        "deuda": float(total_deuda),
        "trabajos": int(cantidad_trabajos)
    }
    
def asignar_empleado_en_postgres(id_orden, empleado):
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    sql = "UPDATE presupuestos SET empleado_asignado = %s WHERE id_orden = %s"
    cursor.execute(sql, (empleado, id_orden))
    actualizadas = cursor.rowcount # Obtenemos la cantidad de filas afectadas
    conexion.commit()
    
    cursor.close()
    conexion.close()
    return actualizadas > 0 # Retornamos True si se actualizó al menos una fila

def obtener_estadisticas_avanzadas():
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Contamos cuántos hay por cada estado (Aprobados, Rechazados, etc.)
    cursor.execute("SELECT estado, COUNT(*) FROM presupuestos GROUP BY estado")
    por_estado = cursor.fetchall()
    
    # Consultamos los trabajos agrupados por empleado asignado
    cursor.execute("SELECT empleado_asignado, COUNT(*), string_agg(CAST(id_orden AS VARCHAR), ', ') FROM presupuestos WHERE empleado_asignado IS NOT NULL GROUP BY empleado_asignado")
    por_empleado = cursor.fetchall()
    
    cursor.close()
    conexion.close()
    
    return por_estado, por_empleado

def obtener_movimiento_del_dia():
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Obtenemos la fecha actual
    hoy_str =datetime.now().strftime("%d/%m/%Y")
    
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
    
    # Totales financieros del dia
    cursor.execute(
        """
        SELECT COUNT(*), COALESCE(SUM(monto_total), 0), COALESCE(SUM(saldo_pendiente), 0)
        FROM presupuestos
        WHERE fecha = %s
        """,
        (hoy_str,),
    )
    cant_hoy, facturado_hoy, saldo_hoy = cursor.fetchone()
    
    # Carga de trabajo por empleado (en general y activa/hoy)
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

def registrar_abono_parcial(id_orden, monto, medio_pago="Efectivo", nota=""):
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

def guardar_empleado_en_postgres(nombre, sector):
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
        
def actualizar_descripcion_en_postgres(id_orden, nueva_descripcion):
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
        
def obtener_cobros_del_dia():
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