from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos

SECTORES_TALLER = [
    "administracion",
    "ventas",
    "muebles",
    "aberturas",
    "pintura",
    "aluminio",
    "aserradero",
    "colocacion",
    "varios",
]

ESTADOS_ORDEN = [
    "Presupuesto",
    "En Proceso",
    "Terminado",
    "Entregado",
]


class VistaTaller:
    def __init__(self, app):
        self.app = app
        self.orden_seleccionada_id = None

        self.tabla_ordenes_taller = None
        self.tabla_personal = None
        self.combo_empleado = None
        self.combo_estado = None
        self.entry_nombre_emp = None
        self.combo_sector_emp = None
        self.lbl_orden_taller = None

    def renderizar(self):
        self.app.limpiar_area()
        self.app.main_frame.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self.app.main_frame)

        self.orden_seleccionada_id = None

        encabezado = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        encabezado.pack(fill="x", padx=15, pady=(10, 5))

        estilos.crear_label(
            encabezado,
            text="Taller y Personal",
            size=22,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            encabezado,
            text="Refrescar",
            width=105,
            fg_color=estilos.CARD_BORDER,
            hover_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            command=self.refrescar_todo,
        ).pack(side="right")

        # --- Sección 1: Órdenes en taller y asignación ---
        panel_asignacion = estilos.crear_tarjeta(
            self.app.main_frame,
            fg_color=estilos.CARD_BG,
            border_color=estilos.CARD_BORDER,
        )
        panel_asignacion.pack(fill="x", padx=15, pady=(0, 8))

        self.lbl_orden_taller = estilos.crear_label(
            panel_asignacion,
            text="Selecciona una orden para asignar encargado o cambiar estado",
            size=13,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        )
        self.lbl_orden_taller.pack(anchor="w", padx=12, pady=(8, 4))

        fila_controles = ctk.CTkFrame(panel_asignacion, fg_color="transparent")
        fila_controles.pack(fill="x", padx=12, pady=(0, 10))

        estilo_combo = dict(
            fg_color=estilos.BG_MAIN,
            text_color=estilos.TEXT_PRIMARY,
            button_color=estilos.CARD_BORDER,
            border_color=estilos.CARD_BORDER,
            dropdown_fg_color=estilos.CARD_BG,
            dropdown_text_color=estilos.TEXT_PRIMARY,
        )

        estilos.crear_label(
            fila_controles,
            text="Encargado:",
            size=12,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        ).pack(side="left", padx=(0, 4))

        self.combo_empleado = ctk.CTkComboBox(
            fila_controles,
            values=[""],
            width=190,
            **estilo_combo,
        )
        self.combo_empleado.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila_controles,
            text="Asignar Encargado",
            width=140,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.asignar_encargado,
        ).pack(side="left", padx=(0, 14))

        estilos.crear_label(
            fila_controles,
            text="Estado:",
            size=12,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        ).pack(side="left", padx=(0, 4))

        self.combo_estado = ctk.CTkComboBox(
            fila_controles,
            values=ESTADOS_ORDEN,
            width=140,
            **estilo_combo,
        )
        self.combo_estado.set("En Proceso")
        self.combo_estado.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila_controles,
            text="Actualizar Estado",
            width=140,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.actualizar_estado,
        ).pack(side="left")

        # --- Tabla de órdenes ---
        cols_ordenes = ("id", "cliente", "trabajo", "encargado", "estado", "fecha")
        self.tabla_ordenes_taller = ttk.Treeview(
            self.app.main_frame,
            columns=cols_ordenes,
            show="headings",
            height=6,
            style="Carpinteria.Treeview",
        )
        headers_ordenes = {
            "id": ("Orden #", 75),
            "cliente": ("Cliente", 160),
            "trabajo": ("Trabajo", 220),
            "encargado": ("Encargado Asignado", 160),
            "estado": ("Estado", 110),
            "fecha": ("Fecha", 105),
        }
        for col, (txt, w) in headers_ordenes.items():
            self.tabla_ordenes_taller.heading(col, text=txt)
            self.tabla_ordenes_taller.column(
                col, width=w, anchor="center" if col in ("id", "estado", "fecha") else "w"
            )

        self.tabla_ordenes_taller.pack(fill="x", padx=15, pady=(0, 8))
        self.tabla_ordenes_taller.bind("<<TreeviewSelect>>", self.al_seleccionar_orden)

        # --- Sección 2: Alta de personal y tabla de empleados ---
        estilos.crear_label(
            self.app.main_frame,
            text="Personal y Sectores",
            size=16,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        ).pack(anchor="w", padx=15, pady=(4, 2))

        fila_alta = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        fila_alta.pack(fill="x", padx=15, pady=(0, 6))

        self.entry_nombre_emp = ctk.CTkEntry(
            fila_alta,
            placeholder_text="Nombre y apellido del empleado",
            width=250,
            fg_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            border_color=estilos.CARD_BORDER,
        )
        self.entry_nombre_emp.pack(side="left", padx=(0, 8))

        self.combo_sector_emp = ctk.CTkComboBox(
            fila_alta,
            values=SECTORES_TALLER,
            width=170,
            **estilo_combo,
        )
        self.combo_sector_emp.set("muebles")
        self.combo_sector_emp.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            fila_alta,
            text="Agregar Empleado",
            width=145,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.agregar_empleado,
        ).pack(side="left")

        cols_personal = ("id_emp", "nombre", "sector", "activo")
        self.tabla_personal = ttk.Treeview(
            self.app.main_frame,
            columns=cols_personal,
            show="headings",
            height=5,
            style="Carpinteria.Treeview",
        )
        headers_personal = {
            "id_emp": ("ID", 65),
            "nombre": ("Nombre", 260),
            "sector": ("Sector", 160),
            "activo": ("Estado", 100),
        }
        for col, (txt, w) in headers_personal.items():
            self.tabla_personal.heading(col, text=txt)
            self.tabla_personal.column(
                col, width=w, anchor="center" if col in ("id_emp", "activo") else "w"
            )

        self.tabla_personal.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.refrescar_todo()

    def refrescar_todo(self):
        self.cargar_personal()
        self.cargar_ordenes()

    def cargar_personal(self):
        if not self.tabla_personal or not self.tabla_personal.winfo_exists():
            return

        for item in self.tabla_personal.get_children():
            self.tabla_personal.delete(item)

        nombres_activos = []
        try:
            empleados = db.obtener_empleados(solo_activos=False)
            for emp in empleados:
                id_emp = emp[0]
                nombre = emp[1] or ""
                sector = emp[2] or ""
                activo = bool(emp[3]) if len(emp) > 3 else True

                if activo and nombre:
                    nombres_activos.append(nombre)

                self.tabla_personal.insert(
                    "",
                    "end",
                    iid=str(id_emp),
                    values=(
                        id_emp,
                        nombre,
                        sector,
                        "Activo" if activo else "Inactivo",
                    ),
                )

            if self.combo_empleado and self.combo_empleado.winfo_exists():
                opciones = nombres_activos if nombres_activos else [""]
                actual = self.combo_empleado.get()
                self.combo_empleado.configure(values=opciones)
                if actual in opciones:
                    self.combo_empleado.set(actual)
                else:
                    self.combo_empleado.set(opciones[0])
        except Exception as e:
            messagebox.showerror("Error al cargar personal", str(e))

    def cargar_ordenes(self):
        if not self.tabla_ordenes_taller or not self.tabla_ordenes_taller.winfo_exists():
            return

        for item in self.tabla_ordenes_taller.get_children():
            self.tabla_ordenes_taller.delete(item)

        try:
            filas = db.buscar_presupuestos("")
            for fila in filas:
                id_ord = fila[0]
                cliente = fila[1] or ""
                estado = fila[5] or ""
                encargado = fila[6] or "Sin asignar"
                trabajo = fila[7] or ""
                fecha = fila[8] or ""

                self.tabla_ordenes_taller.insert(
                    "",
                    "end",
                    iid=str(id_ord),
                    values=(f"#{id_ord}", cliente, trabajo, encargado, estado, fecha),
                )
        except Exception as e:
            messagebox.showerror("Error al cargar órdenes de taller", str(e))

    def al_seleccionar_orden(self, _event=None):
        if not self.tabla_ordenes_taller or not self.tabla_ordenes_taller.winfo_exists():
            return

        seleccion = self.tabla_ordenes_taller.selection()
        if not seleccion:
            return

        iid = seleccion[0]
        valores = self.tabla_ordenes_taller.item(iid, "values")
        if not valores:
            return

        id_ord = int(iid) if str(iid).isdigit() else int(str(valores[0]).replace("#", "").strip())
        self.orden_seleccionada_id = id_ord

        cliente = valores[1] if len(valores) > 1 else ""
        trabajo = valores[2] if len(valores) > 2 else ""
        encargado = valores[3] if len(valores) > 3 else ""
        estado = valores[4] if len(valores) > 4 else ""

        if self.lbl_orden_taller and self.lbl_orden_taller.winfo_exists():
            self.lbl_orden_taller.configure(
                text=f"Orden #{id_ord} — {cliente} ({trabajo}) | Estado: {estado} | Encargado: {encargado}"
            )

        if self.combo_empleado and encargado and encargado != "Sin asignar":
            vals = list(self.combo_empleado.cget("values"))
            if encargado not in vals:
                vals.append(encargado)
                self.combo_empleado.configure(values=vals)
            self.combo_empleado.set(encargado)

        if self.combo_estado and estado in ESTADOS_ORDEN:
            self.combo_estado.set(estado)

    def _obtener_id_orden(self):
        if self.orden_seleccionada_id:
            return int(self.orden_seleccionada_id)
        if self.tabla_ordenes_taller and self.tabla_ordenes_taller.winfo_exists():
            seleccion = self.tabla_ordenes_taller.selection()
            if seleccion:
                iid = seleccion[0]
                if str(iid).isdigit():
                    return int(iid)
                valores = self.tabla_ordenes_taller.item(iid, "values")
                if valores:
                    limpio = str(valores[0]).replace("#", "").strip()
                    if limpio.isdigit():
                        return int(limpio)
        return None

    def asignar_encargado(self):
        id_ord = self._obtener_id_orden()
        if not id_ord:
            messagebox.showwarning("Sin selección", "Selecciona una orden en la tabla.")
            return

        empleado = (self.combo_empleado.get() or "").strip()
        if not empleado:
            messagebox.showwarning("Sin encargado", "Selecciona un empleado para asignar.")
            return

        try:
            ok = db.asignar_empleado_en_postgres(id_ord, empleado)
            if ok:
                self.cargar_ordenes()
                messagebox.showinfo("Asignado", f"Se asignó a {empleado} a la orden #{id_ord}.")
            else:
                messagebox.showwarning("Sin cambios", "No se encontró la orden para actualizar.")
        except Exception as e:
            messagebox.showerror("Error al asignar encargado", str(e))

    def actualizar_estado(self):
        id_ord = self._obtener_id_orden()
        if not id_ord:
            messagebox.showwarning("Sin selección", "Selecciona una orden en la tabla.")
            return

        nuevo_estado = (self.combo_estado.get() or "").strip()
        if not nuevo_estado:
            messagebox.showwarning("Sin estado", "Selecciona un estado válido.")
            return

        try:
            if hasattr(db, "actualizar_estado_orden_en_postgres"):
                db.actualizar_estado_orden_en_postgres(id_ord, nuevo_estado)
            else:
                class _OrdenEstado:
                    pass

                orden_tmp = _OrdenEstado()
                orden_tmp.id_orden = id_ord
                orden_tmp.estado = nuevo_estado
                db.actualizar_estado_en_postgres(orden_tmp)

            self.cargar_ordenes()
            messagebox.showinfo("Estado actualizado", f"La orden #{id_ord} ahora está en '{nuevo_estado}'.")
        except Exception as e:
            messagebox.showerror("Error al actualizar estado", str(e))

    def agregar_empleado(self):
        nombre = (self.entry_nombre_emp.get() or "").strip()
        sector = (self.combo_sector_emp.get() or "").strip()

        if not nombre:
            messagebox.showwarning("Campo vacío", "Ingresa el nombre del empleado.")
            return

        try:
            db.guardar_empleado_en_postgres(nombre, sector)
            self.entry_nombre_emp.delete(0, "end")
            self.cargar_personal()
            messagebox.showinfo("Empleado agregado", f"Se guardó a {nombre} en el sector '{sector}'.")
        except Exception as e:
            messagebox.showerror("Error al guardar empleado", str(e))