# === INICIO: VISTA PRESUPUESTOS Y VENTAS (VISTA_PRESUPUESTOS.PY) ===
# Acá registramos presupuestos/órdenes nuevas, hacemos seguimiento de aprobadas vs.
# rechazadas, filtramos órdenes, cambiamos estado, editamos descripción o eliminamos.
from datetime import datetime
from types import SimpleNamespace
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
# === FIN: VISTA PRESUPUESTOS Y VENTAS (VISTA_PRESUPUESTOS.PY) ===


# === INICIO: CLASE VISTA PRESUPUESTOS ===
class VistaPresupuestos:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        self.app = app
        self.orden_seleccionada = None
        self.filtro_rapido = "todas"  # "todas" | "aprobadas" | "rechazadas"
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame
        self.orden_seleccionada = None
        self.filtro_rapido = "todas"

        # -- INICIO: ENCABEZADO --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 6))

        fila_titulo = ctk.CTkFrame(header, fg_color="transparent")
        fila_titulo.pack(fill="x")

        ctk.CTkLabel(
            fila_titulo,
            text="1. Presupuestos y Ventas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            fila_titulo,
            text="+ Nuevo presupuesto",
            width=160,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._abrir_modal_nuevo,
        ).pack(side="right")

        ctk.CTkLabel(
            header,
            text="Cargá presupuestos, seguí aprobadas vs. rechazadas, buscá órdenes y actualizá estados",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO --

        # -- INICIO: COMPARATIVO APROBADAS VS RECHAZADAS --
        panel_comp = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        panel_comp.pack(fill="x", padx=20, pady=(0, 8))

        cab_comp = ctk.CTkFrame(panel_comp, fg_color="transparent")
        cab_comp.pack(fill="x", padx=12, pady=(8, 4))

        ctk.CTkLabel(
            cab_comp,
            text="Seguimiento: Aprobadas vs. Rechazadas",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            cab_comp,
            text="Ver rechazadas",
            width=115,
            fg_color="#8B2635",
            hover_color="#6E1D29",
            command=lambda: self._aplicar_filtro_rapido("rechazadas"),
        ).pack(side="right", padx=(6, 0))

        ctk.CTkButton(
            cab_comp,
            text="Ver aprobadas",
            width=115,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            command=lambda: self._aplicar_filtro_rapido("aprobadas"),
        ).pack(side="right", padx=(6, 0))

        ctk.CTkButton(
            cab_comp,
            text="Todas",
            width=75,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=lambda: self._aplicar_filtro_rapido("todas"),
        ).pack(side="right")

        grid_comp = ctk.CTkFrame(panel_comp, fg_color="transparent")
        grid_comp.pack(fill="x", padx=10, pady=(0, 8))
        for col in range(5):
            grid_comp.grid_columnconfigure(col, weight=1, uniform="comp")

        self.lbl_ap_cant = self._crear_tarjeta_comp(grid_comp, 0, "Aprobadas (Cant.)", "0", "#4CAF50")
        self.lbl_ap_monto = self._crear_tarjeta_comp(grid_comp, 1, "Aprobadas (Monto)", "$0.00", "#4CAF50")
        self.lbl_rech_cant = self._crear_tarjeta_comp(grid_comp, 2, "Rechazadas (Cant.)", "0", "#EF5350")
        self.lbl_rech_monto = self._crear_tarjeta_comp(grid_comp, 3, "Rechazadas (Monto)", "$0.00", "#EF5350")
        self.lbl_tasa_ap = self._crear_tarjeta_comp(grid_comp, 4, "Tasa Aprobación", "0.0%", estilos.ACCENT_BLUE)
        # -- FIN: COMPARATIVO APROBADAS VS RECHAZADAS --

        # -- INICIO: BARRA DE BÚSQUEDA Y ACCIONES --
        panel_acciones = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        panel_acciones.pack(fill="x", padx=20, pady=(0, 8))

        fila1 = ctk.CTkFrame(panel_acciones, fg_color="transparent")
        fila1.pack(fill="x", padx=12, pady=(8, 6))

        self.entry_buscar = ctk.CTkEntry(
            fila1,
            width=250,
            placeholder_text="Cliente, teléfono, empleado o trabajo...",
        )
        self.entry_buscar.pack(side="left", padx=(0, 8))
        self.entry_buscar.bind("<Return>", lambda _e: self._refrescar_vista())

        ctk.CTkButton(
            fila1,
            text="Buscar",
            width=90,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._refrescar_vista,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            fila1,
            text="Limpiar filtros",
            width=105,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._limpiar_y_cargar,
        ).pack(side="left")

        fila2 = ctk.CTkFrame(panel_acciones, fg_color="transparent")
        fila2.pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkLabel(fila2, text="Estado:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.combo_estado = ctk.CTkComboBox(
            fila2,
            width=155,
            values=["Presupuestado", "Aprobado", "En taller", "Terminado", "Entregado", "Rechazado"],
        )
        self.combo_estado.set("Aprobado")
        self.combo_estado.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila2,
            text="Guardar estado",
            width=120,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._cambiar_estado,
        ).pack(side="left", padx=(0, 14))

        ctk.CTkLabel(fila2, text="Descripción:", text_color=estilos.TEXT_PRIMARY).pack(side="left", padx=(0, 6))
        self.entry_desc = ctk.CTkEntry(fila2, width=220, placeholder_text="Detalle del mueble/trabajo")
        self.entry_desc.pack(side="left", padx=(0, 8), fill="x", expand=True)

        ctk.CTkButton(
            fila2,
            text="Guardar desc.",
            width=110,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._guardar_descripcion,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila2,
            text="Eliminar",
            width=90,
            fg_color="#8B2635",
            hover_color="#6E1D29",
            command=self._eliminar_orden,
        ).pack(side="left")
        # -- FIN: BARRA DE BÚSQUEDA Y ACCIONES --

        # -- INICIO: TABLA DE ÓRDENES --
        marco_tabla = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_tabla.pack(fill="both", expand=True, padx=20, pady=(0, 14))

        cols = ("id_orden", "cliente", "telefono", "total", "saldo", "estado", "empleado", "descripcion", "fecha")
        self.tabla = ttk.Treeview(marco_tabla, columns=cols, show="headings", height=10)
        encabezados = {
            "id_orden": "Orden #",
            "cliente": "Cliente",
            "telefono": "Teléfono",
            "total": "Total",
            "saldo": "Saldo",
            "estado": "Estado",
            "empleado": "Empleado",
            "descripcion": "Descripción",
            "fecha": "Fecha",
        }
        for c, t in encabezados.items():
            self.tabla.heading(c, text=t)
            self.tabla.column(c, width=110, anchor="center")
        self.tabla.column("cliente", width=170, anchor="w")
        self.tabla.column("descripcion", width=210, anchor="w")
        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        # -- FIN: TABLA DE ÓRDENES --

        self._refrescar_vista()
    # --- FIN: RENDER PRINCIPAL ---

    # --- INICIO: HELPERS DE COMPARATIVO ---
    def _crear_tarjeta_comp(self, parent, col, titulo, valor_inicial, color_valor):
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

    def _aplicar_filtro_rapido(self, modo):
        self.filtro_rapido = modo
        self._cargar_ordenes()

    def _cargar_comparativo(self):
        try:
            comp = db.obtener_comparativo_presupuestos()
        except Exception as e:
            messagebox.showerror("Error al cargar comparativo", str(e))
            return

        self.lbl_ap_cant.configure(text=str(comp["cant_aprobadas"]))
        self.lbl_ap_monto.configure(text=f"${comp['monto_aprobadas']:,.2f}")
        self.lbl_rech_cant.configure(text=str(comp["cant_rechazadas"]))
        self.lbl_rech_monto.configure(text=f"${comp['monto_rechazadas']:,.2f}")
        self.lbl_tasa_ap.configure(text=f"{comp['tasa_aprobacion']:.1f}%")

    def _refrescar_vista(self):
        self._cargar_comparativo()
        self._cargar_ordenes()
    # --- FIN: HELPERS DE COMPARATIVO ---

    # --- INICIO: ALTA DE NUEVO PRESUPUESTO ---
    def _abrir_modal_nuevo(self):
        modal = ctk.CTkToplevel(self.app)
        modal.title("Nuevo Presupuesto")
        modal.geometry("420x430")
        modal.grab_set()

        frame = ctk.CTkFrame(modal, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=18, pady=14)

        ctk.CTkLabel(frame, text="Nombre del cliente:").pack(anchor="w")
        e_cliente = ctk.CTkEntry(frame, placeholder_text="Ej: Juan Pérez")
        e_cliente.pack(fill="x", pady=(2, 8))

        ctk.CTkLabel(frame, text="Teléfono:").pack(anchor="w")
        e_tel = ctk.CTkEntry(frame, placeholder_text="Ej: 2604-123456")
        e_tel.pack(fill="x", pady=(2, 8))

        ctk.CTkLabel(frame, text="Monto total ($):").pack(anchor="w")
        e_total = ctk.CTkEntry(frame, placeholder_text="Ej: 150000")
        e_total.pack(fill="x", pady=(2, 8))

        ctk.CTkLabel(frame, text="Estado inicial:").pack(anchor="w")
        c_estado = ctk.CTkComboBox(
            frame,
            values=["Presupuestado", "Aprobado", "En taller", "Rechazado"],
        )
        c_estado.set("Presupuestado")
        c_estado.pack(fill="x", pady=(2, 8))

        ctk.CTkLabel(frame, text="Descripción del trabajo:").pack(anchor="w")
        e_desc = ctk.CTkEntry(frame, placeholder_text="Ej: Bajo mesada en melamina blanca")
        e_desc.pack(fill="x", pady=(2, 14))

        def guardar():
            cliente = e_cliente.get().strip()
            tel = e_tel.get().strip()
            desc = e_desc.get().strip()
            estado = c_estado.get().strip()

            if not cliente:
                messagebox.showwarning("Dato faltante", "Ingresá el nombre del cliente.", parent=modal)
                return

            try:
                total = float(e_total.get().strip().replace(",", "."))
                if total <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Monto inválido", "Ingresá un monto total mayor a cero.", parent=modal)
                return

            try:
                conexion = db.conectar_db()
                cursor = conexion.cursor()
                cursor.execute("SELECT COALESCE(MAX(id_orden), 0) + 1 FROM presupuestos")
                nuevo_id = int(cursor.fetchone()[0])
                cursor.close()
                conexion.close()

                presu = SimpleNamespace(
                    id_orden=nuevo_id,
                    cliente=SimpleNamespace(nombre=cliente, telefono=tel),
                    total=total,
                    estado=estado,
                    finanzas=SimpleNamespace(saldo_pendiente=total),
                    fecha=datetime.now().strftime("%d/%m/%Y"),
                    empleado_asignado=None,
                    descripcion_trabajo=desc,
                )
                db.guardar_en_postgres(presu)
                modal.destroy()
                self._refrescar_vista()
                messagebox.showinfo("Presupuesto guardado", f"Se registró la orden #{nuevo_id} para {cliente}.")
            except Exception as e:
                messagebox.showerror("Error al guardar presupuesto", str(e), parent=modal)

        ctk.CTkButton(
            frame,
            text="Guardar presupuesto",
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=guardar,
        ).pack(fill="x")
    # --- FIN: ALTA DE NUEVO PRESUPUESTO ---

    # --- INICIO: CONSULTAS Y ACCIONES SOBRE ÓRDENES ---
    def _limpiar_y_cargar(self):
        self.entry_buscar.delete(0, "end")
        self.filtro_rapido = "todas"
        self._refrescar_vista()

    def _coincide_filtro_rapido(self, estado_texto):
        est = (estado_texto or "").strip().lower()
        if self.filtro_rapido == "aprobadas":
            return est in {"aprobado", "aprobadas", "en taller", "terminado", "entregado"}
        if self.filtro_rapido == "rechazadas":
            return est in {"rechazado", "rechazadas"}
        return True

    def _cargar_ordenes(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        termino = self.entry_buscar.get().strip() if hasattr(self, "entry_buscar") else ""
        try:
            filas = db.buscar_presupuestos(termino)
        except Exception as e:
            messagebox.showerror("Error al cargar órdenes", str(e))
            return

        for fila in filas:
            estado_actual = fila[5] or ""
            if not self._coincide_filtro_rapido(estado_actual):
                continue

            self.tabla.insert(
                "",
                "end",
                iid=str(fila[0]),
                values=(
                    fila[0],
                    fila[1] or "",
                    fila[2] or "",
                    f"${float(fila[3] or 0):,.2f}",
                    f"${float(fila[4] or 0):,.2f}",
                    estado_actual,
                    fila[6] or "",
                    fila[7] or "",
                    fila[8] or "",
                ),
            )

    def _al_seleccionar(self, _evento=None):
        sel = self.tabla.selection()
        if not sel:
            return
        valores = self.tabla.item(sel[0], "values")
        self.orden_seleccionada = int(valores[0])
        if valores[5]:
            self.combo_estado.set(valores[5])
        self.entry_desc.delete(0, "end")
        self.entry_desc.insert(0, valores[7])

    def _cambiar_estado(self):
        if not self.orden_seleccionada:
            messagebox.showwarning("Sin selección", "Seleccioná una orden primero.")
            return
        nuevo_estado = self.combo_estado.get().strip()
        try:
            presu_stub = SimpleNamespace(id_orden=self.orden_seleccionada, estado=nuevo_estado)
            db.actualizar_estado_en_postgres(presu_stub)
            self._refrescar_vista()
            messagebox.showinfo("Estado actualizado", f"Orden #{self.orden_seleccionada} -> {nuevo_estado}")
        except Exception as e:
            messagebox.showerror("Error al actualizar estado", str(e))

    def _guardar_descripcion(self):
        if not self.orden_seleccionada:
            messagebox.showwarning("Sin selección", "Seleccioná una orden primero.")
            return
        nueva_desc = self.entry_desc.get().strip()
        try:
            db.actualizar_descripcion_en_postgres(self.orden_seleccionada, nueva_desc)
            self._cargar_ordenes()
            messagebox.showinfo("Descripción guardada", "Se actualizó la descripción del trabajo.")
        except Exception as e:
            messagebox.showerror("Error al guardar descripción", str(e))

    def _eliminar_orden(self):
        if not self.orden_seleccionada:
            messagebox.showwarning("Sin selección", "Seleccioná una orden primero.")
            return
        if not messagebox.askyesno("Confirmar eliminación", f"¿Eliminar la orden #{self.orden_seleccionada} y sus pagos?"):
            return
        try:
            db.eliminar_orden_en_postgres(self.orden_seleccionada)
            self.orden_seleccionada = None
            self._refrescar_vista()
            messagebox.showinfo("Orden eliminada", "El registro fue eliminado.")
        except Exception as e:
            messagebox.showerror("Error al eliminar orden", str(e))
    # --- FIN: CONSULTAS Y ACCIONES SOBRE ÓRDENES ---
# === FIN: CLASE VISTA PRESUPUESTOS ===