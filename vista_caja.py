<<<<<<< HEAD
# === INICIO: VISTA CAJA Y PAGOS (VISTA_CAJA.PY) ===
# Acá gestionamos la apertura/cierre de caja diaria, los cobros/abonos de órdenes,
# los gastos o salidas del día con su historial mensual y la exportación a PDF.
from datetime import datetime
=======
import os
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
from tkinter import messagebox, ttk
import customtkinter as ctk

from comprobante_pdf import generar_comprobante_pdf
import database as db
import estilos
<<<<<<< HEAD
# === FIN: VISTA CAJA Y PAGOS (VISTA_CAJA.PY) ===


# === INICIO: CLASE VISTA CAJA ===
class VistaCaja:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        self.app = app
        self.orden_seleccionada_id = None
        self.ordenes_cache = {}
        self.caja_abierta = None
        self.mes_gastos_activo = None  # None = gastos de hoy; "MM/YYYY" = gastos de ese mes
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL DE LA PANTALLA ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame
        self.orden_seleccionada_id = None
        self.ordenes_cache = {}
        self.mes_gastos_activo = None

        # -- INICIO: ENCABEZADO DE CAJA --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 6))

        ctk.CTkLabel(
            header,
            text="2. Caja y Pagos",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Abrí y cerrá la caja del día, registrá cobros a órdenes y controlá gastos o salidas por mes",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO DE CAJA --

        # -- INICIO: PANEL DE APERTURA, CIERRE Y RESUMEN DEL DÍA --
        panel_estado = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        panel_estado.pack(fill="x", padx=20, pady=(0, 8))

        fila_estado = ctk.CTkFrame(panel_estado, fg_color="transparent")
        fila_estado.pack(fill="x", padx=14, pady=(8, 4))

        self.lbl_estado_caja = ctk.CTkLabel(
            fila_estado,
            text="Estado de caja: Cerrada",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        )
        self.lbl_estado_caja.pack(side="left")

        self.btn_abrir_caja = ctk.CTkButton(
            fila_estado,
            text="Abrir caja",
            width=110,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            command=self._abrir_modal_apertura,
        )
        self.btn_abrir_caja.pack(side="right", padx=(6, 0))

        self.btn_cerrar_caja = ctk.CTkButton(
            fila_estado,
            text="Cerrar caja",
            width=110,
            fg_color="#8B2635",
            hover_color="#6E1D29",
            command=self._abrir_modal_cierre,
        )
        self.btn_cerrar_caja.pack(side="right")

        fila_kpi = ctk.CTkFrame(panel_estado, fg_color="transparent")
        fila_kpi.pack(fill="x", padx=14, pady=(0, 8))

        self.lbl_kpi_inicial = ctk.CTkLabel(fila_kpi, text="Inicial: $0.00", text_color=estilos.TEXT_MUTED)
        self.lbl_kpi_inicial.pack(side="left", padx=(0, 18))

        self.lbl_kpi_ingresos = ctk.CTkLabel(fila_kpi, text="Ingresos hoy: $0.00", text_color="#4CAF50")
        self.lbl_kpi_ingresos.pack(side="left", padx=(0, 18))

        self.lbl_kpi_gastos = ctk.CTkLabel(fila_kpi, text="Gastos hoy: $0.00", text_color="#EF5350")
        self.lbl_kpi_gastos.pack(side="left", padx=(0, 18))

        self.lbl_kpi_saldo = ctk.CTkLabel(
            fila_kpi,
            text="Saldo estimado en caja: $0.00",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.ACCENT_BLUE,
        )
        self.lbl_kpi_saldo.pack(side="right")
        # -- FIN: PANEL DE APERTURA, CIERRE Y RESUMEN DEL DÍA --

        # -- INICIO: PESTAÑAS DE COBROS Y GASTOS --
        self.tabs = ctk.CTkTabview(parent)
        self.tabs.pack(fill="both", expand=True, padx=20, pady=(0, 14))

        tab_cobros = self.tabs.add("Cobros a Órdenes")
        tab_gastos = self.tabs.add("Gastos y Salidas del Día")

        self._construir_tab_cobros(tab_cobros)
        self._construir_tab_gastos(tab_gastos)
        # -- FIN: PESTAÑAS DE COBROS Y GASTOS --

        self._refrescar_resumen_caja()
        self._cargar_ordenes_caja()
        self._cargar_gastos_y_historial()
    # --- FIN: RENDER PRINCIPAL DE LA PANTALLA ---

    # --- INICIO: CONSTRUCCIÓN DE PESTAÑA COBROS ---
    def _construir_tab_cobros(self, parent):
        panel_cobro = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        panel_cobro.pack(fill="x", padx=6, pady=(4, 8))

        fila_info = ctk.CTkFrame(panel_cobro, fg_color="transparent")
        fila_info.pack(fill="x", padx=12, pady=(8, 4))

        self.lbl_orden_activa = ctk.CTkLabel(
            fila_info,
            text="Orden seleccionada: Ninguna",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        )
        self.lbl_orden_activa.pack(side="left")

        self.lbl_saldo_orden = ctk.CTkLabel(
            fila_info,
            text="Saldo pendiente: $0.00",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.ACCENT_BLUE,
        )
        self.lbl_saldo_orden.pack(side="right")

        fila_controles = ctk.CTkFrame(panel_cobro, fg_color="transparent")
        fila_controles.pack(fill="x", padx=12, pady=(0, 10))

        ctk.CTkLabel(fila_controles, text="Monto ($):", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.entry_monto = ctk.CTkEntry(fila_controles, width=110, placeholder_text="0.00")
        self.entry_monto.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(fila_controles, text="Medio:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.combo_medio = ctk.CTkComboBox(
            fila_controles,
            width=135,
            values=["Efectivo", "Transferencia", "Débito", "Crédito", "Cheque"],
        )
        self.combo_medio.set("Efectivo")
        self.combo_medio.pack(side="left", padx=(0, 10))

        ctk.CTkLabel(fila_controles, text="Nota:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.entry_nota = ctk.CTkEntry(fila_controles, width=160, placeholder_text="Seña / cuota / detalle")
        self.entry_nota.pack(side="left", padx=(0, 10), fill="x", expand=True)

        ctk.CTkButton(
            fila_controles,
            text="Registrar abono",
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._registrar_pago,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            fila_controles,
            text="Exportar PDF",
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self.exportar_pdf,
        ).pack(side="left")

        barra_filtro = ctk.CTkFrame(parent, fg_color="transparent")
        barra_filtro.pack(fill="x", padx=6, pady=(0, 6))

        self.entry_buscar = ctk.CTkEntry(
            barra_filtro,
            width=260,
            placeholder_text="Buscar por cliente, orden o trabajo...",
        )
        self.entry_buscar.pack(side="left", padx=(0, 8))
        self.entry_buscar.bind("<Return>", lambda _e: self._cargar_ordenes_caja())

        ctk.CTkButton(
            barra_filtro,
            text="Buscar",
            width=85,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._cargar_ordenes_caja,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            barra_filtro,
            text="Actualizar",
            width=90,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._limpiar_filtro_y_cargar,
        ).pack(side="left")

        marco_ordenes = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_ordenes.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        cols_ordenes = ("id_orden", "cliente", "total", "saldo", "estado", "fecha")
        self.tabla_ordenes = ttk.Treeview(marco_ordenes, columns=cols_ordenes, show="headings", height=6)
        encabezados_ordenes = {
            "id_orden": "Orden #",
            "cliente": "Cliente",
            "total": "Monto Total",
            "saldo": "Saldo Pendiente",
            "estado": "Estado",
            "fecha": "Fecha",
        }
        for col, texto in encabezados_ordenes.items():
            self.tabla_ordenes.heading(col, text=texto)
            self.tabla_ordenes.column(col, width=120, anchor="center")
        self.tabla_ordenes.column("cliente", width=200, anchor="w")
        self.tabla_ordenes.pack(fill="both", expand=True, padx=8, pady=6)
        self.tabla_ordenes.bind("<<TreeviewSelect>>", self._al_seleccionar_orden)

        marco_pagos = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_pagos.pack(fill="both", expand=True, padx=6, pady=(0, 4))

        ctk.CTkLabel(
            marco_pagos,
            text="Historial de abonos de la orden",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=10, pady=(4, 0))

        cols_pagos = ("id_pago", "monto", "fecha_pago", "medio_pago", "nota")
        self.tabla_pagos = ttk.Treeview(marco_pagos, columns=cols_pagos, show="headings", height=4)
        encabezados_pagos = {
            "id_pago": "Pago #",
            "monto": "Monto Abonado",
            "fecha_pago": "Fecha y Hora",
            "medio_pago": "Medio de Pago",
            "nota": "Nota",
        }
        for col, texto in encabezados_pagos.items():
            self.tabla_pagos.heading(col, text=texto)
            self.tabla_pagos.column(col, width=125, anchor="center")
        self.tabla_pagos.column("nota", width=220, anchor="w")
        self.tabla_pagos.pack(fill="both", expand=True, padx=8, pady=(4, 6))
    # --- FIN: CONSTRUCCIÓN DE PESTAÑA COBROS ---

    # --- INICIO: CONSTRUCCIÓN DE PESTAÑA GASTOS E HISTORIAL MENSUAL ---
    def _construir_tab_gastos(self, parent):
        panel_gasto = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        panel_gasto.pack(fill="x", padx=6, pady=(4, 8))

        fila1 = ctk.CTkFrame(panel_gasto, fg_color="transparent")
        fila1.pack(fill="x", padx=12, pady=(8, 6))

        ctk.CTkLabel(fila1, text="Concepto:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.entry_gasto_concepto = ctk.CTkEntry(fila1, width=220, placeholder_text="Ej: Tornillos, flete, cola vinílica")
        self.entry_gasto_concepto.pack(side="left", padx=(0, 12), fill="x", expand=True)

        ctk.CTkLabel(fila1, text="Categoría:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.combo_gasto_cat = ctk.CTkComboBox(
            fila1,
            width=140,
            values=["Insumos", "Herrajes", "Flete", "Herramientas", "Servicios", "Viáticos", "Otro"],
        )
        self.combo_gasto_cat.set("Insumos")
        self.combo_gasto_cat.pack(side="left")

        fila2 = ctk.CTkFrame(panel_gasto, fg_color="transparent")
        fila2.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(fila2, text="Monto ($):", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.entry_gasto_monto = ctk.CTkEntry(fila2, width=110, placeholder_text="0.00")
        self.entry_gasto_monto.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(fila2, text="Medio:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.combo_gasto_medio = ctk.CTkComboBox(
            fila2,
            width=135,
            values=["Efectivo", "Transferencia", "Débito", "Crédito"],
        )
        self.combo_gasto_medio.set("Efectivo")
        self.combo_gasto_medio.pack(side="left", padx=(0, 12))

        ctk.CTkLabel(fila2, text="Nota:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.entry_gasto_nota = ctk.CTkEntry(fila2, width=160, placeholder_text="Comprobante / proveedor")
        self.entry_gasto_nota.pack(side="left", padx=(0, 10), fill="x", expand=True)

        ctk.CTkButton(
            fila2,
            text="Registrar gasto",
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._registrar_gasto,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            fila2,
            text="Eliminar seleccionado",
            fg_color="#8B2635",
            hover_color="#6E1D29",
            command=self._eliminar_gasto,
        ).pack(side="left")

        grid_gastos = ctk.CTkFrame(parent, fg_color="transparent")
        grid_gastos.pack(fill="both", expand=True, padx=6, pady=(0, 4))
        grid_gastos.grid_columnconfigure(0, weight=2)
        grid_gastos.grid_columnconfigure(1, weight=3)
        grid_gastos.grid_rowconfigure(0, weight=1)

        # Columna izquierda: Historial mensual de gastos
        marco_hist = ctk.CTkFrame(
            grid_gastos,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_hist.grid(row=0, column=0, padx=(0, 5), sticky="nsew")

        cab_hist = ctk.CTkFrame(marco_hist, fg_color="transparent")
        cab_hist.pack(fill="x", padx=10, pady=(8, 4))

        ctk.CTkLabel(
            cab_hist,
            text="Historial mensual (clic para ver mes)",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            cab_hist,
            text="Ver hoy",
            width=70,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._volver_a_gastos_hoy,
        ).pack(side="right")

        cols_hist = ("mes", "cant", "total_mes")
        self.tabla_hist_gastos = ttk.Treeview(marco_hist, columns=cols_hist, show="headings", height=7)
        self.tabla_hist_gastos.heading("mes", text="Mes")
        self.tabla_hist_gastos.heading("cant", text="Salidas")
        self.tabla_hist_gastos.heading("total_mes", text="Total del Mes")
        self.tabla_hist_gastos.column("mes", width=90, anchor="center")
        self.tabla_hist_gastos.column("cant", width=70, anchor="center")
        self.tabla_hist_gastos.column("total_mes", width=120, anchor="e")
        self.tabla_hist_gastos.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.tabla_hist_gastos.bind("<<TreeviewSelect>>", self._al_seleccionar_mes_gasto)

        # Columna derecha: Detalle de gastos del día o mes seleccionado
        marco_gastos = ctk.CTkFrame(
            grid_gastos,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_gastos.grid(row=0, column=1, padx=(5, 0), sticky="nsew")

        cab_det = ctk.CTkFrame(marco_gastos, fg_color="transparent")
        cab_det.pack(fill="x", padx=10, pady=(8, 4))

        self.lbl_titulo_gastos = ctk.CTkLabel(
            cab_det,
            text="Salidas y gastos de hoy",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        )
        self.lbl_titulo_gastos.pack(side="left")

        self.lbl_subtotal_gastos = ctk.CTkLabel(
            cab_det,
            text="Total: $0.00",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#EF5350",
        )
        self.lbl_subtotal_gastos.pack(side="right")

        cols_g = ("id_gasto", "fecha", "concepto", "categoria", "monto", "medio")
        self.tabla_gastos = ttk.Treeview(marco_gastos, columns=cols_g, show="headings", height=7)
        encabezados_g = {
            "id_gasto": "ID",
            "fecha": "Fecha",
            "concepto": "Concepto",
            "categoria": "Categoría",
            "monto": "Monto",
            "medio": "Medio",
        }
        for col, texto in encabezados_g.items():
            self.tabla_gastos.heading(col, text=texto)
            self.tabla_gastos.column(col, width=95, anchor="center")
        self.tabla_gastos.column("id_gasto", width=50, anchor="center")
        self.tabla_gastos.column("fecha", width=115, anchor="center")
        self.tabla_gastos.column("concepto", width=170, anchor="w")
        self.tabla_gastos.pack(fill="both", expand=True, padx=8, pady=(0, 8))
    # --- FIN: CONSTRUCCIÓN DE PESTAÑA GASTOS E HISTORIAL MENSUAL ---

    # --- INICIO: APERTURA, CIERRE Y RESUMEN ---
    def _refrescar_resumen_caja(self):
        try:
            self.caja_abierta = db.obtener_caja_abierta_hoy()
            ingresos_hoy, _ = db.obtener_cobros_del_dia()
            gastos_hoy, _ = db.obtener_total_gastos_del_dia()
        except Exception as e:
            messagebox.showerror("Error al consultar caja", str(e))
            return

        if self.caja_abierta:
            monto_inicial = float(self.caja_abierta[2] or 0.0)
            hora_ap = self.caja_abierta[7] or ""
            self.lbl_estado_caja.configure(
                text=f"Estado de caja: ABIERTA (desde {hora_ap})",
                text_color="#4CAF50",
            )
            self.btn_abrir_caja.configure(state="disabled")
            self.btn_cerrar_caja.configure(state="normal")
        else:
            monto_inicial = 0.0
            self.lbl_estado_caja.configure(
                text="Estado de caja: CERRADA",
                text_color="#EF5350",
            )
            self.btn_abrir_caja.configure(state="normal")
            self.btn_cerrar_caja.configure(state="disabled")

        saldo_estimado = monto_inicial + ingresos_hoy - gastos_hoy
        self.lbl_kpi_inicial.configure(text=f"Inicial: ${monto_inicial:,.2f}")
        self.lbl_kpi_ingresos.configure(text=f"Ingresos hoy: ${ingresos_hoy:,.2f}")
        self.lbl_kpi_gastos.configure(text=f"Gastos hoy: ${gastos_hoy:,.2f}")
        self.lbl_kpi_saldo.configure(text=f"Saldo estimado en caja: ${saldo_estimado:,.2f}")

    def _abrir_modal_apertura(self):
        modal = ctk.CTkToplevel(self.app)
        modal.title("Abrir Caja del Día")
        modal.geometry("360x240")
        modal.grab_set()

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=18, pady=16)

        ctk.CTkLabel(frame, text="Monto inicial en efectivo ($):").pack(anchor="w")
        e_inicial = ctk.CTkEntry(frame, placeholder_text="Ej: 10000")
        e_inicial.pack(fill="x", pady=(2, 10))

        ctk.CTkLabel(frame, text="Observaciones:").pack(anchor="w")
        e_obs = ctk.CTkEntry(frame, placeholder_text="Opcional")
        e_obs.pack(fill="x", pady=(2, 14))

        def confirmar():
            raw = e_inicial.get().strip().replace(",", ".") or "0"
            try:
                monto = float(raw)
                if monto < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Monto inválido", "Ingresá un monto inicial válido (>= 0).", parent=modal)
                return

            try:
                db.abrir_caja_diaria(monto, e_obs.get().strip())
                modal.destroy()
                self._refrescar_resumen_caja()
                messagebox.showinfo("Caja abierta", f"Se abrió la caja con ${monto:,.2f}.")
            except Exception as e:
                messagebox.showerror("Error al abrir caja", str(e), parent=modal)

        ctk.CTkButton(
            frame,
            text="Confirmar apertura",
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            command=confirmar,
        ).pack(fill="x")

    def _abrir_modal_cierre(self):
        if not self.caja_abierta:
            return

        ingresos_hoy, _ = db.obtener_cobros_del_dia()
        gastos_hoy, _ = db.obtener_total_gastos_del_dia()
        monto_inicial = float(self.caja_abierta[2] or 0.0)
        esperado = monto_inicial + ingresos_hoy - gastos_hoy

        modal = ctk.CTkToplevel(self.app)
        modal.title("Cerrar Caja del Día")
        modal.geometry("380x290")
        modal.grab_set()

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=18, pady=16)

        ctk.CTkLabel(
            frame,
            text=f"Saldo esperado (Inicial + Ingresos - Gastos): ${esperado:,.2f}",
            font=ctk.CTkFont(weight="bold"),
        ).pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(frame, text="Monto real contado al cierre ($):").pack(anchor="w")
        e_real = ctk.CTkEntry(frame)
        e_real.insert(0, f"{esperado:.2f}")
        e_real.pack(fill="x", pady=(2, 10))

        ctk.CTkLabel(frame, text="Observaciones de cierre:").pack(anchor="w")
        e_obs = ctk.CTkEntry(frame, placeholder_text="Ej: Diferencia por cambio")
        e_obs.pack(fill="x", pady=(2, 14))

        def confirmar():
            raw = e_real.get().strip().replace(",", ".")
            try:
                monto_real = float(raw)
                if monto_real < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Monto inválido", "Ingresá un monto de cierre válido.", parent=modal)
                return

            try:
                db.cerrar_caja_diaria(self.caja_abierta[0], monto_real, e_obs.get().strip())
                diff = monto_real - esperado
                modal.destroy()
                self._refrescar_resumen_caja()
                messagebox.showinfo(
                    "Caja cerrada",
                    f"Caja cerrada correctamente.\nEsperado: ${esperado:,.2f}\nReal: ${monto_real:,.2f}\nDiferencia: ${diff:,.2f}",
                )
            except Exception as e:
                messagebox.showerror("Error al cerrar caja", str(e), parent=modal)

        ctk.CTkButton(
            frame,
            text="Confirmar cierre",
            fg_color="#8B2635",
            hover_color="#6E1D29",
            command=confirmar,
        ).pack(fill="x")
    # --- FIN: APERTURA, CIERRE Y RESUMEN ---

    # --- INICIO: CARGA DE ÓRDENES Y PAGOS ---
    def _limpiar_filtro_y_cargar(self):
        self.entry_buscar.delete(0, "end")
        self._cargar_ordenes_caja()

    def _cargar_ordenes_caja(self):
        for item in self.tabla_ordenes.get_children():
            self.tabla_ordenes.delete(item)
        self.ordenes_cache.clear()

        termino = self.entry_buscar.get().strip() if hasattr(self, "entry_buscar") else ""
        try:
            filas = db.buscar_presupuestos(termino)
        except Exception as e:
            messagebox.showerror("Error al cargar órdenes", str(e))
            return

        for fila in filas:
            id_orden = fila[0]
            cliente = fila[1] or ""
            total = float(fila[3] or 0.0)
            saldo = float(fila[4] or 0.0)
            estado = fila[5] or ""
            fecha = fila[8] or ""

            self.ordenes_cache[id_orden] = {
                "id_orden": id_orden,
                "cliente": cliente,
                "telefono": fila[2] or "",
                "total": total,
                "saldo": saldo,
                "estado": estado,
                "empleado": fila[6] or "",
                "descripcion": fila[7] or "",
                "fecha": fecha,
            }

            self.tabla_ordenes.insert(
                "",
                "end",
                iid=str(id_orden),
                values=(id_orden, cliente, f"${total:,.2f}", f"${saldo:,.2f}", estado, fecha),
            )

        if self.orden_seleccionada_id in self.ordenes_cache:
            self._actualizar_cabecera_orden(self.ordenes_cache[self.orden_seleccionada_id])
            self._cargar_historial_pagos(self.orden_seleccionada_id)

    def _al_seleccionar_orden(self, _evento=None):
        seleccion = self.tabla_ordenes.selection()
        if not seleccion:
            return
        id_orden = int(seleccion[0])
        self.orden_seleccionada_id = id_orden
        datos = self.ordenes_cache.get(id_orden)
        if datos:
            self._actualizar_cabecera_orden(datos)
        self._cargar_historial_pagos(id_orden)

    def _actualizar_cabecera_orden(self, datos):
        self.lbl_orden_activa.configure(
            text=f"Orden seleccionada: #{datos['id_orden']} - {datos['cliente']}"
        )
        self.lbl_saldo_orden.configure(text=f"Saldo pendiente: ${datos['saldo']:,.2f}")

    def _cargar_historial_pagos(self, id_orden):
=======


class VistaCaja:
    def __init__(self, app):
        self.app = app
        self.orden_seleccionada = None
        self.solo_pendientes_var = ctk.BooleanVar(value=True)

        self.tabla_caja = None
        self.tabla_pagos = None
        self.lbl_orden_activa = None
        self.entry_monto_abono = None
        self.combo_medio_pago = None
        self.entry_nota_abono = None

    def renderizar(self):
        self.app.limpiar_area()
        self.app.main_frame.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self.app.main_frame)

        self.orden_seleccionada = None
        self.app.orden_caja_seleccionada = None

        encabezado = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        encabezado.pack(fill="x", padx=15, pady=(10, 5))

        estilos.crear_label(
            encabezado,
            text="Caja y Pagos",
            size=22,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            encabezado,
            text="Actualizar lista",
            width=120,
            fg_color=estilos.CARD_BORDER,
            hover_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            command=self.cargar_ordenes,
        ).pack(side="right")

        ctk.CTkButton(
            encabezado,
            text="Generar PDF",
            width=125,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.exportar_pdf,
        ).pack(side="right", padx=(0, 8))

        barra_filtro = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        barra_filtro.pack(fill="x", padx=15, pady=(0, 6))

        ctk.CTkCheckBox(
            barra_filtro,
            text="Mostrar solo órdenes con saldo pendiente",
            variable=self.solo_pendientes_var,
            text_color=estilos.TEXT_PRIMARY,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            border_color=estilos.CARD_BORDER,
            command=self.cargar_ordenes,
        ).pack(side="left")

        cols_ordenes = ("id", "cliente", "trabajo", "total", "saldo", "estado")
        self.tabla_caja = ttk.Treeview(
            self.app.main_frame,
            columns=cols_ordenes,
            show="headings",
            height=7,
            style="Carpinteria.Treeview",
        )
        headers_ordenes = {
            "id": ("Orden #", 75),
            "cliente": ("Cliente", 170),
            "trabajo": ("Trabajo", 220),
            "total": ("Total", 100),
            "saldo": ("Saldo Pendiente", 120),
            "estado": ("Estado", 110),
        }
        for col, (txt, w) in headers_ordenes.items():
            self.tabla_caja.heading(col, text=txt)
            self.tabla_caja.column(
                col, width=w, anchor="center" if col in ("id", "total", "saldo") else "w"
            )

        self.tabla_caja.pack(fill="x", padx=15, pady=(0, 8))
        self.tabla_caja.bind("<<TreeviewSelect>>", self.al_seleccionar_orden)

        panel_abono = estilos.crear_tarjeta(
            self.app.main_frame,
            fg_color=estilos.CARD_BG,
            border_color=estilos.CARD_BORDER,
        )
        panel_abono.pack(fill="x", padx=15, pady=6)

        self.lbl_orden_activa = estilos.crear_label(
            panel_abono,
            text="Selecciona una orden en la tabla para registrar un abono",
            size=13,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        )
        self.lbl_orden_activa.pack(anchor="w", padx=12, pady=(8, 4))

        fila_inputs = ctk.CTkFrame(panel_abono, fg_color="transparent")
        fila_inputs.pack(fill="x", padx=12, pady=(0, 10))

        estilo_entry = dict(
            fg_color=estilos.BG_MAIN,
            text_color=estilos.TEXT_PRIMARY,
            border_color=estilos.CARD_BORDER,
        )

        self.entry_monto_abono = ctk.CTkEntry(
            fila_inputs,
            placeholder_text="Monto abono ($)",
            width=130,
            **estilo_entry,
        )
        self.entry_monto_abono.pack(side="left", padx=(0, 8))

        self.combo_medio_pago = ctk.CTkComboBox(
            fila_inputs,
            values=["Efectivo", "Transferencia", "Tarjeta"],
            width=145,
            fg_color=estilos.BG_MAIN,
            text_color=estilos.TEXT_PRIMARY,
            button_color=estilos.CARD_BORDER,
            border_color=estilos.CARD_BORDER,
            dropdown_fg_color=estilos.CARD_BG,
            dropdown_text_color=estilos.TEXT_PRIMARY,
        )
        self.combo_medio_pago.set("Efectivo")
        self.combo_medio_pago.pack(side="left", padx=(0, 8))

        self.entry_nota_abono = ctk.CTkEntry(
            fila_inputs,
            placeholder_text="Nota opcional (ej. Seña, cuota 1)",
            **estilo_entry,
        )
        self.entry_nota_abono.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            fila_inputs,
            text="Registrar Abono",
            width=130,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.registrar_abono,
        ).pack(side="left")

        estilos.crear_label(
            self.app.main_frame,
            text="Historial de abonos de la orden seleccionada",
            size=15,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        ).pack(anchor="w", padx=15, pady=(6, 2))

        cols_pagos = ("id_pago", "fecha", "monto", "medio", "nota")
        self.tabla_pagos = ttk.Treeview(
            self.app.main_frame,
            columns=cols_pagos,
            show="headings",
            height=6,
            style="Carpinteria.Treeview",
        )
        headers_pagos = {
            "id_pago": ("Pago #", 75),
            "fecha": ("Fecha y Hora", 150),
            "monto": ("Monto", 110),
            "medio": ("Medio de Pago", 130),
            "nota": ("Nota", 300),
        }
        for col, (txt, w) in headers_pagos.items():
            self.tabla_pagos.heading(col, text=txt)
            self.tabla_pagos.column(
                col, width=w, anchor="center" if col in ("id_pago", "monto") else "w"
            )

        self.tabla_pagos.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.cargar_ordenes()

    def _obtener_id_orden_actual(self):
        if self.orden_seleccionada and self.orden_seleccionada.get("id_orden"):
            return int(self.orden_seleccionada["id_orden"])

        if self.tabla_caja and self.tabla_caja.winfo_exists():
            seleccion = self.tabla_caja.selection()
            if seleccion:
                iid = seleccion[0]
                if str(iid).isdigit():
                    return int(iid)
                valores = self.tabla_caja.item(iid, "values")
                if valores:
                    limpio = str(valores[0]).replace("#", "").strip()
                    if limpio.isdigit():
                        return int(limpio)
        return None

    def cargar_ordenes(self):
        if not self.tabla_caja or not self.tabla_caja.winfo_exists():
            return

        for item in self.tabla_caja.get_children():
            self.tabla_caja.delete(item)

        solo_pendientes = bool(self.solo_pendientes_var.get())
        try:
            filas = db.buscar_presupuestos("")
            for fila in filas:
                id_ord = fila[0]
                cliente = fila[1] or ""
                total = float(fila[3] or 0)
                saldo = float(fila[4] or 0)
                estado = fila[5] or ""
                trabajo = fila[7] or ""

                if solo_pendientes and saldo <= 0:
                    continue

                self.tabla_caja.insert(
                    "",
                    "end",
                    iid=str(id_ord),
                    values=(
                        f"#{id_ord}",
                        cliente,
                        trabajo,
                        f"${total:,.2f}",
                        f"${saldo:,.2f}",
                        estado,
                    ),
                )
        except Exception as e:
            messagebox.showerror("Error al cargar órdenes", str(e))

    def al_seleccionar_orden(self, _event=None):
        if not self.tabla_caja or not self.tabla_caja.winfo_exists():
            return

        seleccion = self.tabla_caja.selection()
        if not seleccion:
            return

        iid = seleccion[0]
        valores = self.tabla_caja.item(iid, "values")
        if not valores:
            return

        id_ord = int(iid) if str(iid).isdigit() else int(str(valores[0]).replace("#", "").strip())
        self.orden_seleccionada = {
            "id_orden": id_ord,
            "cliente": valores[1] if len(valores) > 1 else "",
            "trabajo": valores[2] if len(valores) > 2 else "",
            "saldo": valores[4] if len(valores) > 4 else "$0.00",
        }
        self.app.orden_caja_seleccionada = self.orden_seleccionada

        if self.lbl_orden_activa and self.lbl_orden_activa.winfo_exists():
            self.lbl_orden_activa.configure(
                text=(
                    f"Orden #{id_ord} — {self.orden_seleccionada['cliente']} "
                    f"({self.orden_seleccionada['trabajo']}) | Saldo: {self.orden_seleccionada['saldo']}"
                )
            )

        self.cargar_historial_pagos(id_ord)

    def cargar_historial_pagos(self, id_orden):
        if not self.tabla_pagos or not self.tabla_pagos.winfo_exists():
            return

>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        for item in self.tabla_pagos.get_children():
            self.tabla_pagos.delete(item)

        try:
<<<<<<< HEAD
            pagos = db.obtener_pagos_orden(id_orden)
        except Exception as e:
            messagebox.showerror("Error al cargar pagos", str(e))
            return

        for pago in pagos:
            monto_val = float(pago[1] or 0.0)
            self.tabla_pagos.insert(
                "",
                "end",
                values=(pago[0], f"${monto_val:,.2f}", pago[2] or "", pago[3] or "", pago[4] or ""),
            )
    # --- FIN: CARGA DE ÓRDENES Y PAGOS ---

    # --- INICIO: REGISTRO DE ABONOS ---
    def _registrar_pago(self):
        if self.orden_seleccionada_id is None:
            messagebox.showwarning("Sin selección", "Seleccioná una orden de la tabla primero.")
            return

        texto_monto = self.entry_monto.get().strip().replace(",", ".")
        try:
            monto = float(texto_monto)
        except ValueError:
            messagebox.showwarning("Monto inválido", "Ingresá un número válido para el abono.")
            return

        if monto <= 0:
            messagebox.showwarning("Monto inválido", "El monto a abonar debe ser mayor a cero.")
            return

        medio = self.combo_medio.get().strip() or "Efectivo"
        nota = self.entry_nota.get().strip()

        try:
            nuevo_saldo = db.registrar_abono_parcial(
                self.orden_seleccionada_id,
                monto,
                medio_pago=medio,
                nota=nota,
            )
        except Exception as e:
            messagebox.showerror("Error al registrar abono", str(e))
            return

        self.entry_monto.delete(0, "end")
        self.entry_nota.delete(0, "end")
        self._cargar_ordenes_caja()
        self._cargar_historial_pagos(self.orden_seleccionada_id)
        self._refrescar_resumen_caja()
        messagebox.showinfo(
            "Abono registrado",
            f"Se registró el abono de ${monto:,.2f}. Saldo pendiente: ${nuevo_saldo:,.2f}",
        )
    # --- FIN: REGISTRO DE ABONOS ---

    # --- INICIO: GASTOS, SALIDAS E HISTORIAL MENSUAL ---
    def _volver_a_gastos_hoy(self):
        self.mes_gastos_activo = None
        self.tabla_hist_gastos.selection_remove(self.tabla_hist_gastos.selection())
        self._cargar_detalle_gastos()

    def _al_seleccionar_mes_gasto(self, _evento=None):
        sel = self.tabla_hist_gastos.selection()
        if not sel:
            return
        self.mes_gastos_activo = sel[0]  # iid = "MM/YYYY"
        self._cargar_detalle_gastos()

    def _cargar_historial_mensual_gastos(self):
        for item in self.tabla_hist_gastos.get_children():
            self.tabla_hist_gastos.delete(item)

        try:
            meses = db.obtener_historial_gastos_mensual()
        except Exception as e:
            messagebox.showerror("Error al cargar historial mensual", str(e))
            return

        for m in meses:
            self.tabla_hist_gastos.insert(
                "",
                "end",
                iid=m["mes_anio"],
                values=(m["mes_anio"], m["cantidad"], f"${m['total']:,.2f}"),
            )

    def _cargar_detalle_gastos(self):
        for item in self.tabla_gastos.get_children():
            self.tabla_gastos.delete(item)

        try:
            if self.mes_gastos_activo:
                # Filtra gastos de gastos_caja que pertenezcan al mes MM/YYYY seleccionado
                desde = f"01/{self.mes_gastos_activo}"
                res = db.obtener_movimientos_detallados(
                    fecha_desde=desde,
                    fecha_hasta="",
                    tipo_filtro="Salidas",
                )
                # Filtramos exactamente por MM/YYYY
                gastos_filtrados = [
                    m for m in res["movimientos"]
                    if len(m["fecha"]) >= 10 and m["fecha"][3:10] == self.mes_gastos_activo
                ]
                filas = [
                    (
                        "",
                        m["fecha"],
                        m["detalle"],
                        m["categoria"],
                        m["monto"],
                        m["medio"],
                    )
                    for m in gastos_filtrados
                ]
                total_vista = sum(f[4] for f in filas)
                self.lbl_titulo_gastos.configure(text=f"Salidas y gastos del mes {self.mes_gastos_activo}")
            else:
                hoy_str = datetime.now().strftime("%d/%m/%Y")
                gastos_hoy = db.obtener_gastos_del_dia()
                filas = [(g[0], g[1] or "", g[2] or "", g[3] or "", float(g[4] or 0), g[5] or "") for g in gastos_hoy]
                total_vista = sum(f[4] for f in filas)
                self.lbl_titulo_gastos.configure(text=f"Salidas y gastos de hoy ({hoy_str})")
        except Exception as e:
            messagebox.showerror("Error al cargar gastos", str(e))
            return

        self.lbl_subtotal_gastos.configure(text=f"Total: ${total_vista:,.2f}")

        for idx, f in enumerate(filas):
            iid_val = str(f[0]) if f[0] != "" else f"mes_{idx}"
            self.tabla_gastos.insert(
                "",
                "end",
                iid=iid_val,
                values=(
                    f[0],
                    f[1],
                    f[2],
                    f[3],
                    f"${f[4]:,.2f}",
                    f[5],
                ),
            )

    def _cargar_gastos_y_historial(self):
        self._cargar_historial_mensual_gastos()
        self._cargar_detalle_gastos()

    def _registrar_gasto(self):
        concepto = self.entry_gasto_concepto.get().strip()
        if not concepto:
            messagebox.showwarning("Dato faltante", "Ingresá el concepto del gasto.")
            return

        try:
            monto = float(self.entry_gasto_monto.get().strip().replace(",", "."))
            if monto <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Monto inválido", "Ingresá un monto de gasto mayor a cero.")
            return

        categoria = self.combo_gasto_cat.get().strip() or "General"
        medio = self.combo_gasto_medio.get().strip() or "Efectivo"
        nota = self.entry_gasto_nota.get().strip()

        try:
            db.registrar_gasto_caja(concepto, monto, categoria=categoria, medio_pago=medio, nota=nota)
        except Exception as e:
            messagebox.showerror("Error al registrar gasto", str(e))
            return

        self.entry_gasto_concepto.delete(0, "end")
        self.entry_gasto_monto.delete(0, "end")
        self.entry_gasto_nota.delete(0, "end")
        self._cargar_gastos_y_historial()
        self._refrescar_resumen_caja()
        messagebox.showinfo("Gasto registrado", f"Se registró la salida de ${monto:,.2f} por '{concepto}'.")

    def _eliminar_gasto(self):
        sel = self.tabla_gastos.selection()
        if not sel or not sel[0].isdigit():
            messagebox.showwarning("Sin selección", "Seleccioná un gasto de la tabla de hoy para eliminarlo.")
            return

        id_gasto = int(sel[0])
        if not messagebox.askyesno("Confirmar eliminación", f"¿Eliminar el gasto #{id_gasto}?"):
            return

        try:
            db.eliminar_gasto_caja(id_gasto)
            self._cargar_gastos_y_historial()
            self._refrescar_resumen_caja()
        except Exception as e:
            messagebox.showerror("Error al eliminar gasto", str(e))
    # --- FIN: GASTOS, SALIDAS E HISTORIAL MENSUAL ---

    # --- INICIO: EXPORTACIÓN A PDF ---
    def exportar_pdf(self):
        if self.orden_seleccionada_id is None:
            messagebox.showwarning("Sin selección", "Seleccioná una orden para exportar su comprobante.")
            return

        datos = self.ordenes_cache.get(self.orden_seleccionada_id)
        if not datos:
            messagebox.showwarning("Orden no encontrada", "Actualizá la lista e intentá nuevamente.")
            return

        try:
            pagos = db.obtener_pagos_orden(self.orden_seleccionada_id)
            ruta_pdf = generar_comprobante_pdf(datos, pagos)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))
            return

        messagebox.showinfo(
            "Comprobante generado",
            f"El comprobante PDF se guardó en:\n{ruta_pdf}",
        )
    # --- FIN: EXPORTACIÓN A PDF ---
# === FIN: CLASE VISTA CAJA ===
=======
            pagos = db.obtener_pagos_orden(int(id_orden))
            for pago in pagos:
                id_pago = pago[0] if len(pago) > 0 else "-"
                raw_monto = pago[1] if len(pago) > 1 else 0
                fecha_p = pago[2] if len(pago) > 2 else "-"
                medio_p = pago[3] if len(pago) > 3 else "-"
                nota_p = pago[4] if len(pago) > 4 else ""

                monto_limpio = (
                    str(raw_monto)
                    .replace("$", "")
                    .replace(" ", "")
                    .replace(",", "")
                )
                monto_val = float(monto_limpio or 0)

                self.tabla_pagos.insert(
                    "",
                    "end",
                    values=(
                        f"#{id_pago}",
                        str(fecha_p),
                        f"${monto_val:,.2f}",
                        str(medio_p),
                        str(nota_p),
                    ),
                )
        except Exception as e:
            messagebox.showerror("Error al cargar abonos", str(e))

    def registrar_abono(self):
        id_ord = self._obtener_id_orden_actual()
        if not id_ord:
            messagebox.showwarning("Sin selección", "Selecciona una orden para registrar el abono.")
            return

        texto_monto = (
            self.entry_monto_abono.get()
            .replace("$", "")
            .replace(" ", "")
            .replace(",", ".")
            .strip()
        )
        try:
            monto = float(texto_monto)
            if monto <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Monto inválido", "Ingresa un monto mayor a cero.")
            return

        medio = self.combo_medio_pago.get().strip() or "Efectivo"
        nota = self.entry_nota_abono.get().strip()

        try:
            db.registrar_abono_parcial(id_ord, monto, medio, nota)
            self.entry_monto_abono.delete(0, "end")
            self.entry_nota_abono.delete(0, "end")
            self.cargar_ordenes()
            self.cargar_historial_pagos(id_ord)
            messagebox.showinfo(
                "Abono registrado",
                f"Se registró el abono de ${monto:,.2f} a la orden #{id_ord}.",
            )
        except Exception as e:
            messagebox.showerror("Error al registrar abono", str(e))

    def exportar_pdf(self):
        id_ord = self._obtener_id_orden_actual()
        if not id_ord:
            messagebox.showwarning(
                "Sin selección",
                "Selecciona una orden en la tabla de Caja y Pagos para generar su PDF.",
            )
            return

        try:
            ruta_pdf = generar_comprobante_pdf(int(id_ord))
            abrir = messagebox.askyesno(
                "PDF generado",
                f"Comprobante guardado en:\n{ruta_pdf}\n\n¿Deseas abrirlo ahora?",
            )
            if abrir and os.path.exists(ruta_pdf):
                os.startfile(ruta_pdf)
        except Exception as e:
            messagebox.showerror("Error al generar PDF", str(e))
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
