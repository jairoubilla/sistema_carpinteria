# === INICIO: VISTA REPORTES Y ESTADÍSTICAS (VISTA_REPORTES.PY) ===
# Acá mostramos el comparativo de entradas vs. salidas (mes e histórico),
# el detalle filtrable por fechas y tipo de movimiento, los estados de órdenes
# y la carga de trabajo por empleado.
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
# === FIN: VISTA REPORTES Y ESTADÍSTICAS (VISTA_REPORTES.PY) ===


# === INICIO: CLASE VISTA REPORTES ===
class VistaReportes:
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
        header.pack(fill="x", padx=20, pady=(10, 6))

        fila_titulo = ctk.CTkFrame(header, fg_color="transparent")
        fila_titulo.pack(fill="x")

        ctk.CTkLabel(
            fila_titulo,
            text=" Reportes y Estadísticas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            fila_titulo,
            text="Actualizar todo",
            width=130,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._cargar_reportes,
        ).pack(side="right")

        ctk.CTkLabel(
            header,
            text="Comparativo de entradas vs. salidas, detalle por fechas, estados y personal",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO --

        # -- INICIO: COMPARATIVO ENTRADAS VS SALIDAS --
        marco_vs = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_vs.pack(fill="x", padx=20, pady=(0, 8))

        self.lbl_titulo_vs = ctk.CTkLabel(
            marco_vs,
            text="Entradas vs. Salidas",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        )
        self.lbl_titulo_vs.pack(anchor="w", padx=12, pady=(6, 4))

        grid_vs = ctk.CTkFrame(marco_vs, fg_color="transparent")
        grid_vs.pack(fill="x", padx=10, pady=(0, 8))
        for col in range(6):
            grid_vs.grid_columnconfigure(col, weight=1, uniform="vs")

        self.lbl_ent_mes = self._crear_celda_vs(grid_vs, 0, "Entradas (Mes)", "$0.00", "#4CAF50")
        self.lbl_sal_mes = self._crear_celda_vs(grid_vs, 1, "Salidas (Mes)", "$0.00", "#EF5350")
        self.lbl_bal_mes = self._crear_celda_vs(grid_vs, 2, "Balance (Mes)", "$0.00", estilos.ACCENT_BLUE)

        self.lbl_ent_hist = self._crear_celda_vs(grid_vs, 3, "Entradas (Hist.)", "$0.00", "#4CAF50")
        self.lbl_sal_hist = self._crear_celda_vs(grid_vs, 4, "Salidas (Hist.)", "$0.00", "#EF5350")
        self.lbl_bal_hist = self._crear_celda_vs(grid_vs, 5, "Balance (Hist.)", "$0.00", estilos.ACCENT_BLUE)
        # -- FIN: COMPARATIVO ENTRADAS VS SALIDAS --

        # -- INICIO: DETALLE DE MOVIMIENTOS CON FILTRO POR FECHA Y TIPO --
        marco_mov = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_mov.pack(fill="both", expand=True, padx=20, pady=(0, 8))

        barra_filtro = ctk.CTkFrame(marco_mov, fg_color="transparent")
        barra_filtro.pack(fill="x", padx=12, pady=(8, 4))

        ctk.CTkLabel(
            barra_filtro,
            text="Detalle de Entradas y Salidas",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(side="left", padx=(0, 14))

        ctk.CTkLabel(barra_filtro, text="Desde:", text_color=estilos.TEXT_MUTED).pack(side="left", padx=(0, 4))
        self.entry_desde = ctk.CTkEntry(barra_filtro, width=105, placeholder_text="DD/MM/AAAA")
        self.entry_desde.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(barra_filtro, text="Hasta:", text_color=estilos.TEXT_MUTED).pack(side="left", padx=(0, 4))
        self.entry_hasta = ctk.CTkEntry(barra_filtro, width=105, placeholder_text="DD/MM/AAAA")
        self.entry_hasta.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(barra_filtro, text="Tipo:", text_color=estilos.TEXT_MUTED).pack(side="left", padx=(0, 4))
        self.combo_tipo = ctk.CTkComboBox(
            barra_filtro,
            width=115,
            values=["Todos", "Entradas", "Salidas"],
            command=lambda _v: self._cargar_detalle_movimientos(),
        )
        self.combo_tipo.set("Todos")
        self.combo_tipo.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            barra_filtro,
            text="Filtrar",
            width=80,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._cargar_detalle_movimientos,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            barra_filtro,
            text="Limpiar",
            width=80,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._limpiar_filtros_movimientos,
        ).pack(side="left")

        fila_subtotales = ctk.CTkFrame(marco_mov, fg_color="transparent")
        fila_subtotales.pack(fill="x", padx=12, pady=(0, 4))

        self.lbl_sub_ent = ctk.CTkLabel(fila_subtotales, text="Entradas filtro: $0.00", text_color="#4CAF50")
        self.lbl_sub_ent.pack(side="left", padx=(0, 16))

        self.lbl_sub_sal = ctk.CTkLabel(fila_subtotales, text="Salidas filtro: $0.00", text_color="#EF5350")
        self.lbl_sub_sal.pack(side="left", padx=(0, 16))

        self.lbl_sub_bal = ctk.CTkLabel(
            fila_subtotales,
            text="Neto filtro: $0.00",
            font=ctk.CTkFont(weight="bold"),
            text_color=estilos.ACCENT_BLUE,
        )
        self.lbl_sub_bal.pack(side="left")

        cols_mov = ("fecha", "tipo", "categoria", "detalle", "medio", "monto")
        self.tabla_mov = ttk.Treeview(marco_mov, columns=cols_mov, show="headings", height=6)
        encabezados_mov = {
            "fecha": "Fecha",
            "tipo": "Tipo",
            "categoria": "Categoría",
            "detalle": "Detalle",
            "medio": "Medio",
            "monto": "Monto",
        }
        for c, t in encabezados_mov.items():
            self.tabla_mov.heading(c, text=t)
            self.tabla_mov.column(c, width=110, anchor="center")
        self.tabla_mov.column("fecha", width=130, anchor="center")
        self.tabla_mov.column("detalle", width=260, anchor="w")
        self.tabla_mov.column("categoria", width=140, anchor="w")
        self.tabla_mov.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        # -- FIN: DETALLE DE MOVIMIENTOS CON FILTRO POR FECHA Y TIPO --

        # -- INICIO: TABLAS DE ESTADOS Y EMPLEADOS --
        grid_tablas = ctk.CTkFrame(parent, fg_color="transparent")
        grid_tablas.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        grid_tablas.grid_columnconfigure(0, weight=1)
        grid_tablas.grid_columnconfigure(1, weight=2)
        grid_tablas.grid_rowconfigure(0, weight=1)

        marco_estados = ctk.CTkFrame(
            grid_tablas,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_estados.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(
            marco_estados,
            text="Órdenes por estado",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=12, pady=(6, 2))

        self.tabla_estados = ttk.Treeview(
            marco_estados,
            columns=("estado", "cantidad"),
            show="headings",
            height=5,
        )
        self.tabla_estados.heading("estado", text="Estado")
        self.tabla_estados.heading("cantidad", text="Cantidad")
        self.tabla_estados.column("estado", width=150, anchor="w")
        self.tabla_estados.column("cantidad", width=80, anchor="center")
        self.tabla_estados.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        marco_emp = ctk.CTkFrame(
            grid_tablas,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_emp.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        ctk.CTkLabel(
            marco_emp,
            text="Carga de trabajo por empleado",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=12, pady=(6, 2))

        cols_emp = ("empleado", "ordenes", "monto", "ids")
        self.tabla_empleados = ttk.Treeview(marco_emp, columns=cols_emp, show="headings", height=5)
        self.tabla_empleados.heading("empleado", text="Empleado")
        self.tabla_empleados.heading("ordenes", text="Órdenes")
        self.tabla_empleados.heading("monto", text="Monto Asignado")
        self.tabla_empleados.heading("ids", text="N° de Órdenes")
        self.tabla_empleados.column("empleado", width=150, anchor="w")
        self.tabla_empleados.column("ordenes", width=75, anchor="center")
        self.tabla_empleados.column("monto", width=120, anchor="center")
        self.tabla_empleados.column("ids", width=150, anchor="w")
        self.tabla_empleados.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        # -- FIN: TABLAS DE ESTADOS Y EMPLEADOS --

        self._cargar_reportes()
    # --- FIN: RENDER PRINCIPAL ---

    # --- INICIO: CARGA DE DATOS ---
    def _crear_celda_vs(self, parent, col, titulo, valor_inicial, color_valor):
        celda = ctk.CTkFrame(
            parent,
            fg_color="#102438",
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=8,
        )
        celda.grid(row=0, column=col, padx=4, sticky="nsew")

        ctk.CTkLabel(
            celda,
            text=titulo,
            font=ctk.CTkFont(size=11),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w", padx=8, pady=(5, 1))

        lbl = ctk.CTkLabel(
            celda,
            text=valor_inicial,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=color_valor,
        )
        lbl.pack(anchor="w", padx=8, pady=(0, 5))
        return lbl

    def _limpiar_filtros_movimientos(self):
        self.entry_desde.delete(0, "end")
        self.entry_hasta.delete(0, "end")
        self.combo_tipo.set("Todos")
        self._cargar_detalle_movimientos()

    def _cargar_detalle_movimientos(self):
        desde = self.entry_desde.get().strip()
        hasta = self.entry_hasta.get().strip()
        tipo = self.combo_tipo.get().strip() or "Todos"

        try:
            res = db.obtener_movimientos_detallados(
                fecha_desde=desde,
                fecha_hasta=hasta,
                tipo_filtro=tipo,
            )
        except ValueError as e:
            messagebox.showwarning("Formato de fecha", str(e))
            return
        except Exception as e:
            messagebox.showerror("Error al cargar movimientos", str(e))
            return

        self.lbl_sub_ent.configure(text=f"Entradas filtro: ${res['total_entradas']:,.2f}")
        self.lbl_sub_sal.configure(text=f"Salidas filtro: ${res['total_salidas']:,.2f}")
        self.lbl_sub_bal.configure(
            text=f"Neto filtro: ${res['balance']:,.2f}",
            text_color="#4CAF50" if res["balance"] >= 0 else "#EF5350",
        )

        for item in self.tabla_mov.get_children():
            self.tabla_mov.delete(item)

        for m in res["movimientos"]:
            signo = "+" if m["tipo"] == "Entrada" else "-"
            self.tabla_mov.insert(
                "",
                "end",
                values=(
                    m["fecha"],
                    m["tipo"],
                    m["categoria"],
                    m["detalle"],
                    m["medio"],
                    f"{signo}${m['monto']:,.2f}",
                ),
            )

    def _cargar_reportes(self):
        try:
            vs = db.obtener_reporte_entradas_vs_salidas()
            por_estado, _ = db.obtener_estadisticas_avanzadas()
            mov = db.obtener_movimiento_del_dia()
        except Exception as e:
            messagebox.showerror("Error al cargar reportes", str(e))
            return

        self.lbl_titulo_vs.configure(text=f"Entradas vs. Salidas (Mes {vs['mes_anio']} e Histórico)")
        self.lbl_ent_mes.configure(text=f"${vs['entradas_mes']:,.2f}")
        self.lbl_sal_mes.configure(text=f"${vs['salidas_mes']:,.2f}")
        self.lbl_bal_mes.configure(
            text=f"${vs['balance_mes']:,.2f}",
            text_color="#4CAF50" if vs["balance_mes"] >= 0 else "#EF5350",
        )

        self.lbl_ent_hist.configure(text=f"${vs['entradas_hist']:,.2f}")
        self.lbl_sal_hist.configure(text=f"${vs['salidas_hist']:,.2f}")
        self.lbl_bal_hist.configure(
            text=f"${vs['balance_hist']:,.2f}",
            text_color="#4CAF50" if vs["balance_hist"] >= 0 else "#EF5350",
        )

        self._cargar_detalle_movimientos()

        for item in self.tabla_estados.get_children():
            self.tabla_estados.delete(item)
        for estado, cant in por_estado:
            self.tabla_estados.insert("", "end", values=(estado or "Sin estado", cant))

        for item in self.tabla_empleados.get_children():
            self.tabla_empleados.delete(item)
        for emp, total_ord, monto_asig, ids_ord in mov["carga_empleados"]:
            self.tabla_empleados.insert(
                "",
                "end",
                values=(emp, total_ord, f"${float(monto_asig or 0):,.2f}", ids_ord or ""),
            )
    # --- FIN: CARGA DE DATOS ---
# === FIN: CLASE VISTA REPORTES ===
