import os
import subprocess
from clientes import Cliente
from presupuestos import Presupuesto
from database import conectar_db
from menu import mostrar_menu_principal


def limpiar_pantalla():
    if os.name == "nt":
        subprocess.run(
            ["cmd", "/c", "cls"],
            shell=False,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        subprocess.run(
            ["clear"],
            shell=False,
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


def cargar_datos_iniciales():
    clientes_registrados = []
    presupuestos_registrados = []

    try:
        conexion = conectar_db()
        cursor = conexion.cursor()

        cursor.execute(
            """
            SELECT id_orden, cliente_nombre, cliente_telefono, monto_total,
                estado, saldo_pendiente, fecha, empleado_asignado, descripcion_trabajo
            FROM presupuestos
            """
        )
        filas = cursor.fetchall()

        for fila in filas:
            (
                id_orden_db,
                nombre_db,
                telefono_db,
                monto_db,
                estado_db,
                saldo_db,
                fecha_db,
                empleado_db,
                desc_db,
            ) = fila

            cliente_recuperado = Cliente(nombre_db, telefono_db)
            presu_recuperado = Presupuesto(cliente_recuperado, float(monto_db), id_orden_db)

            presu_recuperado.estado = estado_db
            presu_recuperado.finanzas.saldo_pendiente = float(saldo_db)
            presu_recuperado.fecha = fecha_db
            presu_recuperado.empleado_asignado = empleado_db
            presu_recuperado.descripcion_trabajo = desc_db or ""

            clientes_registrados.append(cliente_recuperado)
            presupuestos_registrados.append(presu_recuperado)

        cursor.close()
        conexion.close()
        print(f"SISTEMA INICIADO: Se recuperaron {len(presupuestos_registrados)} presupuestos desde PostgreSQL.")
    except Exception as e:
        print(f"SISTEMA INICIADO: Error al conectar con la base de datos o tabla vacía. ({e})")

    return clientes_registrados, presupuestos_registrados


if __name__ == "__main__":
    clientes, presupuestos = cargar_datos_iniciales()
    mostrar_menu_principal(clientes, presupuestos, limpiar_pantalla)