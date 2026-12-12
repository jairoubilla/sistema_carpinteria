# === INICIO: VISTA PANEL PRINCIPAL (VISTA_INICIO.PY) ===
# Acá mostramos el resumen general del taller: facturación mensual,
# facturación histórica, saldo pendiente, órdenes y movimiento diario.
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
# === FIN: VISTA PANEL PRINCIPAL (VISTA_INICIO.PY) ===


# === INICIO: CLASE VISTA INICIO ===
class VistaInicio:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        self.app = app
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame

        # -- INICIO: ENCABEZADO --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 8))

        ctk.CTkLabel(
            header,
            text=" Panel Principal",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Facturación mensual, histórica, saldo pendiente y movimiento diario",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO --

        # -- INICIO: TARJETAS DE MÉTRICAS --
        cards_frame = ctk.CTkFrame(parent, fg_color="transparent")
        cards_frame.pack(fill="x", padx=20, pady=(0, 10))
        for col in range(4):
            cards_frame.grid_columnconfigure(col, weight=1, uniform="kpi")

        self.lbl_mensual = self._crear_tarjeta(cards_frame, 0, "Facturado Mensual", "$0.00")
        self.lbl_historico = self._crear_tarjeta(cards_frame, 1, "Total Histórico", "$0.00")
        self.lbl_saldo_pendiente = self._crear_tarjeta(cards_frame, 2, "Saldo Pendiente", "$0.00")
        self.lbl_trabajos = self._crear_tarjeta(cards_frame, 3, "Órdenes Cargadas", "0")
        # -- FIN: TARJETAS DE MÉTRICAS --

        # -- INICIO: MOVIMIENTO DEL DÍA --
        marco_mov = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_mov.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        cab_mov = ctk.CTkFrame(marco_mov, fg_color="transparent")
        cab_mov.pack(fill="x", padx=12, pady=(10, 4))

        self.lbl_fecha_mov = ctk.CTkLabel(
            cab_mov,
            text="Órdenes de hoy",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        )
        self.lbl_fecha_mov.pack(side="left")

        ctk.CTkButton(
            cab_mov,
            text="Actualizar",
            width=95,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._cargar_resumen,
        ).pack(side="right")

        cols = ("id_orden", "cliente", "total", "saldo", "estado", "empleado")
        self.tabla_hoy = ttk.Treeview(marco_mov, columns=cols, show="headings", height=9)
        titulos = {
            "id_orden": "Orden #",
            "cliente": "Cliente",
            "total": "Monto Total",
            "saldo": "Saldo Pendiente",
            "estado": "Estado",
            "empleado": "Empleado",
        }
        for c, t in titulos.items():
            self.tabla_hoy.heading(c, text=t)
            self.tabla_hoy.column(c, width=125, anchor="center")
        self.tabla_hoy.column("cliente", width=210, anchor="w")
        self.tabla_hoy.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        # -- FIN: MOVIMIENTO DEL DÍA --

        self._cargar_resumen()
    # --- FIN: RENDER PRINCIPAL ---

    # --- INICIO: HELPERS Y CARGA DE DATOS ---
    def _crear_tarjeta(self, parent, col, titulo, valor_inicial):
        card = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        card.grid(row=0, column=col, padx=5, sticky="nsew")

        ctk.CTkLabel(
            card,
            text=titulo,
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w", padx=12, pady=(10, 2))

        lbl_valor = ctk.CTkLabel(
            card,
            text=valor_inicial,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        )
        lbl_valor.pack(anchor="w", padx=12, pady=(0, 10))
        return lbl_valor

    def _cargar_resumen(self):
        try:
            stats = db.obtener_estadisticas()
            fact = db.obtener_resumen_facturacion()
            mov = db.obtener_movimiento_del_dia()
        except Exception as e:
            messagebox.showerror("Error al cargar panel", str(e))
            return

        self.lbl_mensual.configure(text=f"${fact['mensual']:,.2f}")
        self.lbl_historico.configure(text=f"${fact['historico']:,.2f}")
        self.lbl_saldo_pendiente.configure(text=f"${fact['saldo_pendiente']:,.2f}")
        self.lbl_trabajos.configure(text=str(stats["trabajos"]))
        self.lbl_fecha_mov.configure(text=f"Órdenes registradas hoy ({mov['fecha']})")

        for item in self.tabla_hoy.get_children():
            self.tabla_hoy.delete(item)

        for fila in mov["ordenes"]:
            self.tabla_hoy.insert(
                "",
                "end",
                values=(
                    fila[0],
                    fila[1] or "",
                    f"${float(fila[2] or 0):,.2f}",
                    f"${float(fila[3] or 0):,.2f}",
                    fila[4] or "",
                    fila[5] or "Sin asignar",
                ),
            )
    # --- FIN: HELPERS Y CARGA DE DATOS ---
# === FIN: CLASE VISTA INICIO ===
