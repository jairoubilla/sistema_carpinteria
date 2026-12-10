from clientes import Cliente
from presupuestos import Presupuesto
from database import (
    conectar_db,
    guardar_en_postgres,
    actualizar_estado_en_postgres,
    actualizar_pago_en_postgres,
    eliminar_en_postgres,
    obtener_estadisticas,
    asignar_empleado_en_postgres,
    obtener_estadisticas_avanzadas,
    obtener_movimiento_del_dia,
    buscar_presupuestos,
    obtener_pagos_orden,
    registrar_abono_parcial,
)

def menu_presupuestos(clientes_registrados, presupuestos_registrados, limpiar_pantalla):
    while True:
        limpiar_pantalla()
        print("\n--- SECTOR: PRESUPUESTOS Y VENTAS ---")
        print("1. Registrar nuevo presupuesto")
        print("2. Ver presupuestos (Todos / Activos)")
        print("3. Ver historial completo (PostgreSQL)")
        print("4. Buscar orden por cliente, trabajo o empleado")
        print("0. Volver al menú principal")

        sub = input("Seleccione una opción: ").strip()

        if sub == "1":
            nuevo_nombre = input("Ingrese el nombre del cliente: ").strip()
            nuevo_telefono = input("Ingrese el teléfono del cliente: ").strip()
            descripcion = input("Ingrese la descripción del trabajo (ej. Mesa de roble, placard): ").strip()

            while True:
                try:
                    monto_nuevo = float(input("Ingrese el monto del presupuesto: "))
                    if monto_nuevo <= 0:
                        print("ERROR: El monto debe ser mayor a 0.")
                        continue
                    break
                except ValueError:
                    print("ERROR: Por favor, ingrese un número válido para el monto.")

            nuevo_cliente = Cliente(nuevo_nombre, nuevo_telefono)
            nuevo_presupuesto = Presupuesto(nuevo_cliente, monto_nuevo)
            nuevo_presupuesto.descripcion_trabajo = descripcion

            clientes_registrados.append(nuevo_cliente)
            presupuestos_registrados.append(nuevo_presupuesto)

            guardar_en_postgres(nuevo_presupuesto)
            print("¡Presupuesto guardado exitosamente en PostgreSQL!")
            input("\nPresione ENTER para continuar...")

        elif sub == "2":
            print("\nA. Ver TODOS los presupuestos")
            print("B. Ver trabajos ACTIVOS")
            filtro = input("Seleccione un filtro (A/B): ").strip().upper()

            print("\n--- LISTADO DE PRESUPUESTOS ---")
            for presu in presupuestos_registrados:
                estado_limpio = presu.estado.strip().lower()
                if filtro == "B" and estado_limpio in ["entregado", "terminado", "completado", "rechazado"]:
                    continue
                encargado = presu.empleado_asignado if getattr(presu, "empleado_asignado", None) else "Sin asignar"
                detalle = getattr(presu, "descripcion_trabajo", "") or "Sin descripción"
                print(
                    f"[Orden #{presu.id_orden}] {presu.fecha} | Cliente: {presu.cliente.nombre} "
                    f"| Trabajo: {detalle} | Total: ${presu.total} | Estado: {presu.estado} | Encargado: {encargado}"
                )
            input("\nPresione ENTER para continuar...")

        elif sub == "3":
            print("\n--- HISTORIAL COMPLETO (PostgreSQL) ---")
            try:
                conexion = conectar_db()
                cursor = conexion.cursor()
                cursor.execute(
                    """
                    SELECT id_orden, cliente_nombre, monto_total, estado, saldo_pendiente, fecha, empleado_asignado, descripcion_trabajo
                    FROM presupuestos
                    ORDER BY id_orden DESC
                    """
                )
                filas = cursor.fetchall()
                if not filas:
                    print("No hay registros en la base de datos.")
                else:
                    for id_ord, nombre, monto, estado, saldo, fecha, empleado, desc in filas:
                        encargado = empleado if empleado else "Sin asignar"
                        detalle = desc if desc else "Sin descripción"
                        print(
                            f"[Orden #{id_ord}] {fecha} | Cliente: {nombre} | Trabajo: {detalle} "
                            f"| Total: ${monto} | Saldo: ${saldo} | Estado: {estado} | Encargado: {encargado}"
                        )
                cursor.close()
                conexion.close()
            except Exception as e:
                print(f"Error al consultar la base de datos: {e}")
            input("\nPresione ENTER para continuar...")

        elif sub == "4":
            print("\n--- BUSCAR ÓRDENES ---")
            termino = input("Ingrese nombre, teléfono, trabajo o empleado: ").strip()

            if not termino:
                print("ERROR: Debe ingresar un texto para buscar.")
            else:
                try:
                    filas = buscar_presupuestos(termino)
                    if not filas:
                        print(f"No se encontraron órdenes que coincidan con '{termino}'.")
                    else:
                        print(f"\nSe encontraron {len(filas)} coincidencia(s) para '{termino}':")
                        for id_ord, cli, tel, tot, sal, est, emp, desc, fec in filas:
                            telefono = tel if tel else "Sin teléfono"
                            encargado = emp if emp else "Sin asignar"
                            detalle = desc if desc else "Sin descripción"
                            print(
                                f"[Orden #{id_ord}] {fec} | Cliente: {cli} | Teléfono: {telefono} | Trabajo: {detalle} "
                                f"| Encargado: {encargado} | Estado: {est} | Total: ${tot} | Saldo: ${sal}"
                            )
                except Exception as e:
                    print(f"Error al buscar órdenes: {e}")

            input("\nPresione ENTER para continuar...")

        elif sub == "0":
            break
        else:
            print("Opción no válida.")
            input("\nPresione ENTER para continuar...")


def menu_caja(presupuestos_registrados, limpiar_pantalla):
    while True:
        limpiar_pantalla()
        print("\n--- SECTOR: CAJA Y PAGOS ---")
        print("1. Registrar pago a una orden")
        print("2. Ver órdenes con saldo pendiente")
        print("3. Ver historial de abonos de una orden")
        print("0. Volver al menú principal")

        sub = input("Seleccione una opción: ").strip()

        if sub == "1":
            try:
                id_buscado = int(input("Ingrese el NÚMERO DE ORDEN para registrar un pago: "))
            except ValueError:
                print("ERROR: Debe ingresar un número válido.")
                input("\nPresione ENTER para continuar...")
                continue

            orden_encontrada = False
            for presu in presupuestos_registrados:
                if str(presu.id_orden).strip() == str(id_buscado).strip():
                    orden_encontrada = True
                    saldo_actual = presu.finanzas.saldo_pendiente
                    print(f"Cliente: {presu.cliente.nombre} | Saldo actual: ${saldo_actual}")

                    if saldo_actual <= 0:
                        print("Esta orden ya está saldada.")
                        break

                    while True:
                        try:
                            monto_pago = float(input("Ingrese el monto del pago: "))
                            if monto_pago <= 0:
                                print("ERROR: El monto debe ser mayor a $0.")
                            elif monto_pago > saldo_actual:
                                print(f"ERROR: Supera el saldo pendiente (${saldo_actual}).")
                            else:
                                break
                        except ValueError:
                            print("ERROR: Ingrese un número válido.")

                    medio_pago = input("Medio de pago (Efectivo / Transferencia / Tarjeta) [Efectivo]: ").strip() or "Efectivo"
                    nota = input("Nota opcional (ej. Seña, cuota 1): ").strip()

                    nuevo_saldo_db = registrar_abono_parcial(presu.id_orden, monto_pago, medio_pago, nota)
                    presu.finanzas.saldo_pendiente = nuevo_saldo_db
                    print(f"Abono registrado ({medio_pago}). Nuevo saldo pendiente: ${nuevo_saldo_db}")
                    break

            if not orden_encontrada:
                print(f"No se encontró ninguna orden con el número #{id_buscado}.")
            input("\nPresione ENTER para continuar...")

        elif sub == "2":
            print("\n--- ÓRDENES CON SALDO PENDIENTE ---")
            pendientes = [p for p in presupuestos_registrados if p.finanzas.saldo_pendiente > 0]
            if not pendientes:
                print("No hay saldos pendientes.")
            else:
                for p in pendientes:
                    print(
                        f"[Orden #{p.id_orden}] Cliente: {p.cliente.nombre} "
                        f"| Total: ${p.total} | Saldo pendiente: ${p.finanzas.saldo_pendiente}"
                    )
            input("\nPresione ENTER para continuar...")

        elif sub == "3":
            try:
                id_buscado = int(input("Ingrese el NÚMERO DE ORDEN para ver sus abonos: "))
                pagos = obtener_pagos_orden(id_buscado)

                if not pagos:
                    print(f"No hay abonos registrados para la Orden #{id_buscado}.")
                else:
                    total_abonado = 0.0
                    print(f"\n--- ABONOS DE LA ORDEN #{id_buscado} ---")
                    for id_pago, monto, fecha_pago, medio, nota in pagos:
                        total_abonado += float(monto)
                        detalle_nota = f" | Nota: {nota}" if nota else ""
                        print(f"- Pago #{id_pago} | {fecha_pago} | ${monto} | {medio}{detalle_nota}")
                    print(f"Total abonado acumulado: ${total_abonado}")
            except ValueError:
                print("ERROR: Debe ingresar un número válido.")
            except Exception as e:
                print(f"Error al consultar abonos: {e}")
            input("\nPresione ENTER para continuar...")

        elif sub == "0":
            break
        else:
            print("Opción no válida.")
            input("\nPresione ENTER para continuar...")
            
def menu_taller(presupuestos_registrados, limpiar_pantalla):
    while True:
        limpiar_pantalla()
        print("\n--- SECTOR: TALLER Y PERSONAL ---")
        print("1. Actualizar estado de un trabajo")
        print("2. Asignar empleado a un trabajo")
        print("3. Eliminar presupuesto")
        print("0. Volver al menú principal")

        sub = input("Seleccione una opción: ").strip()

        if sub == "1":
            try:
                id_buscado = int(input("Ingrese el NÚMERO DE ORDEN: "))
            except ValueError:
                print("ERROR: Debe ingresar un número válido.")
                input("\nPresione ENTER para continuar...")
                continue

            orden_encontrada = False
            for presu in presupuestos_registrados:
                if str(presu.id_orden).strip() == str(id_buscado).strip():
                    orden_encontrada = True
                    print(f"Trabajo de: {presu.cliente.nombre} | Estado actual: {presu.estado}")
                    nuevo_estado = input("Ingrese el nuevo estado: ").strip().title()
                    if not nuevo_estado:
                        print("ERROR: El estado no puede quedar vacío.")
                        break
                    presu.actualizar_estado(nuevo_estado)
                    actualizar_estado_en_postgres(presu)
                    print(f"Estado actualizado a: {presu.estado}")
                    break

            if not orden_encontrada:
                print(f"No se encontró la orden #{id_buscado}.")
            input("\nPresione ENTER para continuar...")

        elif sub == "2":
            try:
                id_buscado = int(input("Ingrese el ID de la orden a asignar: "))
                empleado = input("Ingrese el nombre del empleado encargado: ").strip()
                if not empleado:
                    print("ERROR: El nombre no puede estar vacío.")
                else:
                    orden_encontrada = False
                    for presu in presupuestos_registrados:
                        if str(presu.id_orden).strip() == str(id_buscado).strip():
                            orden_encontrada = True
                            presu.empleado_asignado = empleado
                            break
                    if not orden_encontrada:
                        print(f"No se encontró la orden #{id_buscado}.")
                    else:
                        asignar_empleado_en_postgres(id_buscado, empleado)
                        print(f"¡Empleado '{empleado}' asignado a la Orden #{id_buscado}!")
            except ValueError:
                print("ERROR: Ingrese un número entero válido.")
            except Exception as e:
                print(f"Error al asignar empleado: {e}")
            input("\nPresione ENTER para continuar...")

        elif sub == "3":
            try:
                id_buscado = int(input("Ingrese el NÚMERO DE ORDEN a eliminar: "))
            except ValueError:
                print("ERROR: Debe ingresar un número válido.")
                input("\nPresione ENTER para continuar...")
                continue

            orden_encontrada = False
            for presu in presupuestos_registrados:
                if str(presu.id_orden).strip() == str(id_buscado).strip():
                    orden_encontrada = True
                    confirmar = input(
                        f"¿Eliminar Orden #{id_buscado} de {presu.cliente.nombre}? (S/N): "
                    ).strip().upper()
                    if confirmar == "S":
                        presupuestos_registrados.remove(presu)
                        eliminar_en_postgres(presu)
                        print(f"¡Orden #{id_buscado} eliminada!")
                    else:
                        print("Operación cancelada.")
                    break

            if not orden_encontrada:
                print(f"No se encontró la orden #{id_buscado}.")
            input("\nPresione ENTER para continuar...")

        elif sub == "0":
            break
        else:
            print("Opción no válida.")
            input("\nPresione ENTER para continuar...")


def menu_reportes(limpiar_pantalla):
    while True:
        limpiar_pantalla()
        print("\n--- SECTOR: REPORTES Y ESTADÍSTICAS ---")
        print("1. Estadísticas generales, estados y personal")
        print("2. Movimiento del día y carga por empleado")
        print("0. Volver al menú principal")

        sub = input("Seleccione una opción: ").strip()

        if sub == "1":
            try:
                stats = obtener_estadisticas()
                por_estado, por_empleado = obtener_estadisticas_avanzadas()

                print("\n[MÉTRICAS GENERALES]")
                print(f"Total de trabajos: {stats['trabajos']}")
                print(f"Monto total facturado: ${stats['facturado']}")
                print(f"Dinero pendiente de cobro: ${stats['deuda']}")

                print("\n[ESTADOS DE PRESUPUESTOS]")
                if not por_estado:
                    print("No hay datos de estados.")
                else:
                    for estado, cantidad in por_estado:
                        print(f"- {estado}: {cantidad}")

                print("\n[ASIGNACIÓN DE PERSONAL]")
                if not por_empleado:
                    print("No hay empleados asignados todavía.")
                else:
                    for emp, cant_trabajos, lista_ordenes in por_empleado:
                        print(f"- {emp}: {cant_trabajos} trabajo(s) [Órdenes: #{lista_ordenes}]")
            except Exception as e:
                print(f"Error al cargar estadísticas: {e}")
            input("\nPresione ENTER para continuar...")

        elif sub == "2":
            try:
                datos_dia = obtener_movimiento_del_dia()
                print(f"\nFecha: {datos_dia['fecha']}")
                print(
                    f"Órdenes hoy: {datos_dia['cantidad']} | Facturado hoy: ${datos_dia['facturado']} "
                    f"| Saldo pendiente hoy: ${datos_dia['saldo_pendiente']}"
                )

                print("\n[MOVIMIENTOS DE HOY]")
                if not datos_dia["ordenes"]:
                    print("No hay órdenes registradas hoy.")
                else:
                    for id_ord, cli, tot, sal, est, emp in datos_dia["ordenes"]:
                        encargado = emp if emp else "Sin asignar"
                        print(
                            f"- Orden #{id_ord} | {cli} | Total: ${tot} | Saldo: ${sal} "
                            f"| Estado: {est} | Encargado: {encargado}"
                        )

                print("\n[CARGA DE TRABAJO POR EMPLEADO]")
                if not datos_dia["carga_empleados"]:
                    print("No hay empleados asignados.")
                else:
                    for emp, cant_ord, monto_emp, lista_ord in datos_dia["carga_empleados"]:
                        nivel = (
                            "Carga alta"
                            if cant_ord >= 4
                            else ("Carga media" if cant_ord >= 2 else "Disponible / Carga baja")
                        )
                        print(f"- {emp}: {cant_ord} orden(es) [{nivel}] | Monto: ${monto_emp} | Órdenes: #{lista_ord}")
            except Exception as e:
                print(f"Error al obtener movimiento del día: {e}")
            input("\nPresione ENTER para continuar...")

        elif sub == "0":
            break
        else:
            print("Opción no válida.")
            input("\nPresione ENTER para continuar...")


def mostrar_menu_principal(clientes_registrados, presupuestos_registrados, limpiar_pantalla):
    while True:
        limpiar_pantalla()
        print("\n=== SISTEMA DE GESTIÓN DE CARPINTERÍA ===")
        print("1. Presupuestos y Ventas")
        print("2. Caja y Pagos")
        print("3. Taller y Personal")
        print("4. Reportes y Estadísticas")
        print("0. Salir")

        opcion = input("Seleccione un sector: ").strip()

        if opcion == "1":
            menu_presupuestos(clientes_registrados, presupuestos_registrados, limpiar_pantalla)
        elif opcion == "2":
            menu_caja(presupuestos_registrados, limpiar_pantalla)
        elif opcion == "3":
            menu_taller(presupuestos_registrados, limpiar_pantalla)
        elif opcion == "4":
            menu_reportes(limpiar_pantalla)
        elif opcion == "0":
            print("Cerrando el sistema. ¡Hasta luego!")
            break
        else:
            print("Opción no válida.")
            input("\nPresione ENTER para continuar...")