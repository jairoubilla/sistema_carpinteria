from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos


class VistaReportes:
    def __init__(self, app):
        self.app = app

        self.lbl_totales_generales = None
        self.lbl_resumen_dia = None
        self.lbl_cobros_dia = None
        self.tabla_ordenes_dia = None
        self.tabla_empleados = None

    def renderizar(self):
        self.app.limpiar_area()
        self.app.main_frame.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self.app.main_frame)

        encabezado = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        encabezado.pack(fill="x", padx=15, pady=(10, 5))

        estilos.crear_label(
            encabezado,
            text="Reportes y Estadísticas",
            size=22,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            encabezado,
            text="Actualizar Reportes",
            width=145,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.actualizar_reportes,
        ).pack(side="right")

        # --- Tarjeta de resumen general ---
        bloque_general = estilos.crear_tarjeta(self.app.main_frame)
        bloque_general.pack(fill="x", padx=15, pady=(0, 6))

        self.lbl_totales_generales = estilos.crear_label(
            bloque_general,
            text="Cargando estadísticas generales...",
            size=13,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
            wraplength=780,
            justify="left",
        )
        self.lbl_totales_generales.pack(anchor="w", padx=12, pady=8)

        # --- Bloque de movimiento y cobros del día ---
        bloque_dia = estilos.crear_tarjeta(self.app.main_frame)
        bloque_dia.pack(fill="x", padx=15, pady=(0, 8))

        self.lbl_resumen_dia = estilos.crear_label(
            bloque_dia,
            text="Cargando movimiento del día...",
            size=13,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
            wraplength=780,
            justify="left",
        )
        self.lbl_resumen_dia.pack(anchor="w", padx=12, pady=(8, 2))

        self.lbl_cobros_dia = estilos.crear_label(
            bloque_dia,
            text="Abonos cobrados hoy: $0.00 (0 abono/s en caja)",
            size=12,
            weight="bold",
            color=estilos.ACCENT_BLUE,
        )
        self.lbl_cobros_dia.pack(anchor="w", padx=12, pady=(0, 8))

        # --- Órdenes creadas hoy ---
        estilos.crear_label(
            self.app.main_frame,
            text="Órdenes de hoy",
            size=15,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        ).pack(anchor="w", padx=15, pady=(2, 2))

        cols_dia = ("id", "cliente", "total", "saldo", "estado", "encargado")
        self.tabla_ordenes_dia = ttk.Treeview(
            self.app.main_frame,
            columns=cols_dia,
            show="headings",
            height=5,
            style="Carpinteria.Treeview",
        )
        headers_dia = {
            "id": ("Orden #", 75),
            "cliente": ("Cliente", 170),
            "total": ("Total", 110),
            "saldo": ("Saldo", 110),
            "estado": ("Estado", 110),
            "encargado": ("Encargado", 160),
        }
        for col, (txt, w) in headers_dia.items():
            self.tabla_ordenes_dia.heading(col, text=txt)
            self.tabla_ordenes_dia.column(
                col, width=w, anchor="center" if col in ("id", "total", "saldo", "estado") else "w"
            )

        self.tabla_ordenes_dia.pack(fill="x", padx=15, pady=(0, 8))

        # --- Carga de trabajo por empleado ---
        estilos.crear_label(
            self.app.main_frame,
            text="Carga de trabajo por empleado",
            size=15,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        ).pack(anchor="w", padx=15, pady=(2, 2))

        cols_emp = ("empleado", "cantidad", "monto", "ordenes")
        self.tabla_empleados = ttk.Treeview(
            self.app.main_frame,
            columns=cols_emp,
            show="headings",
            height=5,
            style="Carpinteria.Treeview",
        )
        headers_emp = {
            "empleado": ("Empleado", 180),
            "cantidad": ("Órdenes", 85),
            "monto": ("Monto Asignado", 130),
            "ordenes": ("N° de Órdenes", 260),
        }
        for col, (txt, w) in headers_emp.items():
            self.tabla_empleados.heading(col, text=txt)
            self.tabla_empleados.column(
                col, width=w, anchor="center" if col in ("cantidad", "monto") else "w"
            )

        self.tabla_empleados.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.actualizar_reportes()

    def actualizar_reportes(self):
        try:
            stats = db.obtener_estadisticas()
            if self.lbl_totales_generales and self.lbl_totales_generales.winfo_exists():
                self.lbl_totales_generales.configure(
                    text=(
                        f"Total General — Trabajos: {stats['trabajos']}  |  "
                        f"Facturado: ${stats['facturado']:,.2f}  |  "
                        f"Saldo Pendiente Total: ${stats['deuda']:,.2f}"
                    )
                )
        except Exception as e:
            if self.lbl_totales_generales and self.lbl_totales_generales.winfo_exists():
                self.lbl_totales_generales.configure(text=f"Total General (Error: {e})")

        try:
            datos_dia = db.obtener_movimiento_del_dia()
            cobrado_hoy, cant_abonos_hoy = db.obtener_cobros_del_dia()

            if self.lbl_resumen_dia and self.lbl_resumen_dia.winfo_exists():
                self.lbl_resumen_dia.configure(
                    text=(
                        f"Movimiento del día ({datos_dia['fecha']}) — "
                        f"Órdenes hoy: {datos_dia['cantidad']}  |  "
                        f"Facturado hoy: ${datos_dia['facturado']:,.2f}  |  "
                        f"Saldo hoy: ${datos_dia['saldo_pendiente']:,.2f}"
                    )
                )

            if self.lbl_cobros_dia and self.lbl_cobros_dia.winfo_exists():
                self.lbl_cobros_dia.configure(
                    text=f"Abonos cobrados hoy: ${cobrado_hoy:,.2f} ({cant_abonos_hoy} abono/s en caja)"
                )

            if self.tabla_ordenes_dia and self.tabla_ordenes_dia.winfo_exists():
                for item in self.tabla_ordenes_dia.get_children():
                    self.tabla_ordenes_dia.delete(item)

                for fila in datos_dia.get("ordenes", []):
                    id_ord = fila[0]
                    cliente = fila[1] or ""
                    total = float(fila[2] or 0)
                    saldo = float(fila[3] or 0)
                    estado = fila[4] or ""
                    encargado = fila[5] or "Sin asignar"

                    self.tabla_ordenes_dia.insert(
                        "",
                        "end",
                        values=(
                            f"#{id_ord}",
                            cliente,
                            f"${total:,.2f}",
                            f"${saldo:,.2f}",
                            estado,
                            encargado,
                        ),
                    )

            if self.tabla_empleados and self.tabla_empleados.winfo_exists():
                for item in self.tabla_empleados.get_children():
                    self.tabla_empleados.delete(item)

                for emp in datos_dia.get("carga_empleados", []):
                    nombre_emp = emp[0] or ""
                    cant_ord = emp[1] or 0
                    monto_asig = float(emp[2] or 0)
                    lista_ord = emp[3] or ""

                    self.tabla_empleados.insert(
                        "",
                        "end",
                        values=(
                            nombre_emp,
                            cant_ord,
                            f"${monto_asig:,.2f}",
                            lista_ord,
                        ),
                    )
        except Exception as e:
            messagebox.showerror("Error al actualizar reportes", str(e))