<<<<<<< HEAD
# === INICIO: GENERADOR DE COMPROBANTES PDF ===
# Arma el comprobante en PDF de una orden con sus abonos y saldo pendiente,
# usando el mismo nombre y logo del negocio que la app.
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
from datetime import datetime
from pathlib import Path
from fpdf import FPDF

from config_negocio import NOMBRE_NEGOCIO, RUTA_LOGO_NEGOCIO, SUBTITULO_NEGOCIO
from database import conectar_db, obtener_pagos_orden


<<<<<<< HEAD
# --- INICIO: CONSULTA DE ORDEN Y PAGOS ---
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
def obtener_detalle_orden_para_pdf(id_orden):
    conexion = conectar_db()
    cursor = conexion.cursor()
    try:
        cursor.execute(
            """
            SELECT id_orden, fecha, cliente_nombre, cliente_telefono,
                   descripcion_trabajo, monto_total, saldo_pendiente,
                   estado, empleado_asignado
            FROM presupuestos
            WHERE id_orden = %s
            """,
            (int(id_orden),),
        )
        fila = cursor.fetchone()
        if not fila:
            raise ValueError(f"No se encontró la Orden #{id_orden}.")

        orden = {
            "id_orden": fila[0],
            "fecha": fila[1],
            "cliente": fila[2] or "Sin nombre",
            "telefono": fila[3] or "-",
            "descripcion": fila[4] or "Sin descripción",
            "total": float(fila[5] or 0),
            "saldo": float(fila[6] or 0),
            "estado": fila[7] or "Pendiente",
            "empleado": fila[8] or "Sin asignar",
        }
        pagos = obtener_pagos_orden(int(id_orden))
        return orden, pagos
    finally:
        cursor.close()
        conexion.close()
<<<<<<< HEAD
# --- FIN: CONSULTA DE ORDEN Y PAGOS ---


# --- INICIO: DIBUJO DEL PDF ---
=======


>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
def generar_comprobante_pdf(id_orden, carpeta_salida="comprobantes"):
    orden, pagos = obtener_detalle_orden_para_pdf(id_orden)

    salida = Path(carpeta_salida)
    salida.mkdir(parents=True, exist_ok=True)
<<<<<<< HEAD
=======

>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    nombre_archivo = salida / f"comprobante_orden_{orden['id_orden']}.pdf"

    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

<<<<<<< HEAD
    # -- INICIO: CABECERA CON LOGO Y NOMBRE --
    y_top = pdf.get_y()
    x_texto = 10

    logo_path = Path(RUTA_LOGO_NEGOCIO) if RUTA_LOGO_NEGOCIO else None
    if logo_path and logo_path.exists():
=======
    # Encabezado del negocio con logo + nombre
    y_top = pdf.get_y()
    x_texto = 10

    logo_path = Path(RUTA_LOGO_NEGOCIO)
    if logo_path.exists():
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        try:
            pdf.image(str(logo_path), x=10, y=y_top, w=20)
            x_texto = 34
        except Exception:
            x_texto = 10

    pdf.set_xy(x_texto, y_top)
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 7, f"{NOMBRE_NEGOCIO} - COMPROBANTE DE ORDEN Y ABONOS", ln=True)

    if SUBTITULO_NEGOCIO:
        pdf.set_x(x_texto)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(90, 100, 115)
        pdf.cell(0, 5, SUBTITULO_NEGOCIO, ln=True)
        pdf.set_text_color(0, 0, 0)

    pdf.set_xy(x_texto, pdf.get_y())
    pdf.set_font("Helvetica", "", 9.5)
    pdf.cell(
        0,
        5.5,
        f"Comprobante N°: #{orden['id_orden']:05d}   |   Emitido: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        ln=True,
    )

<<<<<<< HEAD
    # Bajamos el cursor por debajo del logo para que no se pisen los textos
    if pdf.get_y() < y_top + 22:
        pdf.set_y(y_top + 22)
    pdf.ln(3)
    # -- FIN: CABECERA CON LOGO Y NOMBRE --

    # -- INICIO: DATOS DEL CLIENTE Y TRABAJO --
=======
    # Asegurar que el cursor baje por debajo del logo
    if pdf.get_y() < y_top + 22:
        pdf.set_y(y_top + 22)
    pdf.ln(3)

    # Datos de la orden y cliente
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Datos del Cliente y Trabajo", fill=True, ln=True)

    pdf.set_font("Helvetica", "", 10)
    pdf.ln(1)
    pdf.cell(95, 6, f"Cliente: {orden['cliente']}")
    pdf.cell(95, 6, f"Teléfono: {orden['telefono']}", ln=True)
    pdf.cell(95, 6, f"Fecha de orden: {orden['fecha']}")
    pdf.cell(95, 6, f"Estado: {orden['estado']}   |   Encargado: {orden['empleado']}", ln=True)

    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Descripción del trabajo:", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5.5, orden["descripcion"])
    pdf.ln(4)
<<<<<<< HEAD
    # -- FIN: DATOS DEL CLIENTE Y TRABAJO --

    # -- INICIO: RESUMEN DE CUENTA --
=======

    # Resumen económico
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    total_abonado = max(0.0, orden["total"] - orden["saldo"])
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Resumen de Cuenta", fill=True, ln=True)

    pdf.set_font("Helvetica", "", 10)
    pdf.ln(1)
    pdf.cell(63, 7, f"Total Presupuesto: ${orden['total']:,.2f}")
    pdf.cell(63, 7, f"Total Abonado: ${total_abonado:,.2f}")
    pdf.cell(64, 7, f"Saldo Pendiente: ${orden['saldo']:,.2f}", ln=True)
    pdf.ln(4)
<<<<<<< HEAD
    # -- FIN: RESUMEN DE CUENTA --

    # -- INICIO: HISTORIAL DE ABONOS --
=======

    # Detalle de abonos
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Historial de Abonos / Pagos", fill=True, ln=True)
    pdf.ln(1)

    if not pagos:
        pdf.set_font("Helvetica", "I", 10)
        pdf.cell(0, 7, "No hay abonos registrados para esta orden.", ln=True)
    else:
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.cell(18, 7, "Pago #", border=1, align="C")
        pdf.cell(36, 7, "Fecha", border=1, align="C")
        pdf.cell(30, 7, "Monto", border=1, align="R")
        pdf.cell(34, 7, "Medio", border=1)
        pdf.cell(72, 7, "Detalle / Nota", border=1, ln=True)

        pdf.set_font("Helvetica", "", 9)
        for pago in pagos:
<<<<<<< HEAD
            # Viene de obtener_pagos_orden: (id_pago, monto, fecha, medio, nota)
=======
            # Orden devuelto por obtener_pagos_orden: (id_pago, monto, fecha, medio, nota)
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
            id_pago = str(pago[0]) if len(pago) > 0 else "-"
            raw_monto = pago[1] if len(pago) > 1 else 0
            fecha_p = str(pago[2] or "-") if len(pago) > 2 else "-"
            medio_p = str(pago[3] or "-") if len(pago) > 3 else "-"
            nota_p = str(pago[4] or "") if len(pago) > 4 else ""

<<<<<<< HEAD
            # Limpiamos símbolos o comas por si el monto viene formateado como texto
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
            monto_limpio = (
                str(raw_monto)
                .replace("$", "")
                .replace(" ", "")
                .replace(",", "")
            )
            try:
                monto_p = float(monto_limpio or 0)
            except ValueError:
                monto_p = 0.0

            pdf.cell(18, 6.5, f"#{id_pago}", border=1, align="C")
            pdf.cell(36, 6.5, fecha_p[:16], border=1, align="C")
            pdf.cell(30, 6.5, f"${monto_p:,.2f}", border=1, align="R")
            pdf.cell(34, 6.5, medio_p[:18], border=1)
            pdf.cell(72, 6.5, nota_p[:40], border=1, ln=True)
<<<<<<< HEAD
    # -- FIN: HISTORIAL DE ABONOS --

    pdf.output(str(nombre_archivo))
    return str(nombre_archivo.resolve())
# --- FIN: DIBUJO DEL PDF ---
# === FIN: GENERADOR DE COMPROBANTES PDF ===
=======

    pdf.output(str(nombre_archivo))
    return str(nombre_archivo.resolve())
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
