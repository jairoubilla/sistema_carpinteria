# === INICIO: VISTA CAJA Y PAGOS (VISTA_CAJA.PY) ===
# Acá gestionamos los abonos/pagos de las órdenes, revisamos el saldo pendiente,
# miramos los movimientos del día y exportamos el comprobante en PDF.
from tkinter import messagebox, ttk
import customtkinter as ctk

from comprobante_pdf import generar_comprobante_pdf
import database as db
import estilos
# === FIN: VISTA CAJA Y PAGOS (VISTA_CAJA.PY) ===


# === INICIO: CLASE VISTA CAJA ===
class VistaCaja:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        # Guardamos referencia a la app y el ID de la orden seleccionada para cobrar o imprimir
        self.app = app
        self.orden_seleccionada_id = None
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL DE LA PANTALLA ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame
        self.orden_seleccionada_id = None

        # -- INICIO: ENCABEZADO DE CAJA --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 8))

        ctk.CTkLabel(
            header,
            text="2. Caja y Pagos",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Registrá abonos, controlá saldos y generá comprobantes PDF",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO DE CAJA --

        # -- INICIO: PANEL DE COBRO Y ACCIONES --
        # Acá van el monto a abonar, medio de pago, nota y botones de registrar/PDF
        panel_cobro = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        panel_cobro.pack(fill="x", padx=20, pady=(0, 10))
        # -- FIN: PANEL DE COBRO Y ACCIONES --

        # -- INICIO: TABLAS DE ÓRDENES E HISTORIAL DE PAGOS --
        # Arriba/izquierda las órdenes con saldo y abajo/derecha los pagos registrados
        tablas_frame = ctk.CTkFrame(parent, fg_color="transparent")
        tablas_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        # -- FIN: TABLAS DE ÓRDENES E HISTORIAL DE PAGOS --

        self._cargar_ordenes_caja()
    # --- FIN: RENDER PRINCIPAL DE LA PANTALLA ---

    # --- INICIO: CARGA DE ÓRDENES Y PAGOS ---
    def _cargar_ordenes_caja(self):
        # Refresca el listado de órdenes con su total, abonado y saldo pendiente
        pass

    def _cargar_historial_pagos(self, id_orden):
        # Muestra los abonos cargados para la orden elegida
        pass
    # --- FIN: CARGA DE ÓRDENES Y PAGOS ---

    # --- INICIO: REGISTRO DE ABONOS ---
    def _registrar_pago(self):
        # Valida el monto y el medio de pago, guarda el abono y actualiza el saldo
        pass
    # --- FIN: REGISTRO DE ABONOS ---

    # --- INICIO: EXPORTACIÓN A PDF ---
    def exportar_pdf(self):
        # Genera el comprobante en PDF usando comprobante_pdf.py y avisa dónde quedó
        pass
    # --- FIN: EXPORTACIÓN A PDF ---
# === FIN: CLASE VISTA CAJA ===