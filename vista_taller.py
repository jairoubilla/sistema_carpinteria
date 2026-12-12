<<<<<<< HEAD
# === INICIO: VISTA TALLER Y PERSONAL (VISTA_TALLER.PY) ===
# Acá gestionamos el alta de empleados por sector, asignamos personal a órdenes
# y revisamos la carga de trabajo acumulada por integrante del taller.
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
<<<<<<< HEAD
# === FIN: VISTA TALLER Y PERSONAL (VISTA_TALLER.PY) ===


# === INICIO: CLASE VISTA TALLER ===
class VistaTaller:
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
            text=" Taller y Personal",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Cargá operarios, asigná órdenes y controlá la carga por sector",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO --

        # -- INICIO: ALTA DE EMPLEADO Y ASIGNACIÓN DE ORDEN --
        panel_top = ctk.CTkFrame(parent, fg_color="transparent")
        panel_top.pack(fill="x", padx=20, pady=(0, 10))
        panel_top.grid_columnconfigure(0, weight=1)
        panel_top.grid_columnconfigure(1, weight=1)

        # Card izquierda: nuevo empleado
        card_emp = ctk.CTkFrame(
            panel_top,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        card_emp.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        ctk.CTkLabel(
            card_emp,
            text="Nuevo empleado",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=12, pady=(10, 6))

        fila_emp = ctk.CTkFrame(card_emp, fg_color="transparent")
        fila_emp.pack(fill="x", padx=12, pady=(0, 10))

        self.entry_nombre_emp = ctk.CTkEntry(fila_emp, width=150, placeholder_text="Nombre y apellido")
        self.entry_nombre_emp.pack(side="left", padx=(0, 6), fill="x", expand=True)

        self.combo_sector = ctk.CTkComboBox(
            fila_emp,
            width=130,
            values=["Corte", "Armado", "Lustre", "Instalación", "Administración"],
        )
        self.combo_sector.set("Armado")
        self.combo_sector.pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            fila_emp,
            text="Agregar",
            width=85,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self._guardar_empleado,
        ).pack(side="left")

        # Card derecha: asignar empleado a orden
        card_asig = ctk.CTkFrame(
            panel_top,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        card_asig.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        ctk.CTkLabel(
            card_asig,
            text="Asignar orden a empleado",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=12, pady=(10, 6))

        fila_asig = ctk.CTkFrame(card_asig, fg_color="transparent")
        fila_asig.pack(fill="x", padx=12, pady=(0, 10))

        self.entry_id_orden = ctk.CTkEntry(fila_asig, width=90, placeholder_text="ID Orden")
        self.entry_id_orden.pack(side="left", padx=(0, 6))

        self.combo_empleado = ctk.CTkComboBox(fila_asig, width=170, values=[])
        self.combo_empleado.pack(side="left", padx=(0, 6), fill="x", expand=True)

        ctk.CTkButton(
            fila_asig,
            text="Asignar",
            width=85,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            command=self._asignar_orden,
        ).pack(side="left")
        # -- FIN: ALTA DE EMPLEADO Y ASIGNACIÓN DE ORDEN --

        # -- INICIO: TABLAS DE PERSONAL Y CARGA --
        panel_tablas = ctk.CTkFrame(parent, fg_color="transparent")
        panel_tablas.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        marco_emp = ctk.CTkFrame(
            panel_tablas,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_emp.pack(fill="both", expand=True, pady=(0, 8))

        ctk.CTkLabel(
            marco_emp,
            text="Personal activo",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=10, pady=(6, 0))

        self.tabla_empleados = ttk.Treeview(
            marco_emp,
            columns=("id", "nombre", "sector", "activo"),
            show="headings",
            height=5,
        )
        for col, txt, w in [("id", "ID", 70), ("nombre", "Nombre", 220), ("sector", "Sector", 150), ("activo", "Estado", 100)]:
            self.tabla_empleados.heading(col, text=txt)
            self.tabla_empleados.column(col, width=w, anchor="center" if col != "nombre" else "w")
        self.tabla_empleados.pack(fill="both", expand=True, padx=8, pady=(4, 8))

        marco_carga = ctk.CTkFrame(
            panel_tablas,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco_carga.pack(fill="both", expand=True)

        ctk.CTkLabel(
            marco_carga,
            text="Carga de órdenes por empleado",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=10, pady=(6, 0))

        self.tabla_carga = ttk.Treeview(
            marco_carga,
            columns=("empleado", "cantidad", "monto", "ordenes"),
            show="headings",
            height=5,
        )
        for col, txt, w in [
            ("empleado", "Empleado", 180),
            ("cantidad", "Órdenes", 90),
            ("monto", "Monto Asignado", 140),
            ("ordenes", "Números de Orden", 250),
        ]:
            self.tabla_carga.heading(col, text=txt)
            self.tabla_carga.column(col, width=w, anchor="center" if col in ("cantidad", "monto") else "w")
        self.tabla_carga.pack(fill="both", expand=True, padx=8, pady=(4, 8))
        # -- FIN: TABLAS DE PERSONAL Y CARGA --

        self._refrescar_todo()
    # --- FIN: RENDER PRINCIPAL ---

    # --- INICIO: OPERACIONES DE TALLER ---
    def _refrescar_todo(self):
        for item in self.tabla_empleados.get_children():
            self.tabla_empleados.delete(item)
        for item in self.tabla_carga.get_children():
            self.tabla_carga.delete(item)

        try:
            empleados = db.obtener_empleados(solo_activos=True)
            mov = db.obtener_movimiento_del_dia()
        except Exception as e:
            messagebox.showerror("Error al cargar taller", str(e))
            return

        nombres = []
        for emp in empleados:
            nombres.append(emp[1])
            self.tabla_empleados.insert(
                "",
                "end",
                values=(emp[0], emp[1], emp[2] or "", "Activo" if emp[3] else "Inactivo"),
            )

        self.combo_empleado.configure(values=nombres)
        if nombres and not self.combo_empleado.get():
            self.combo_empleado.set(nombres[0])

        for fila in mov["carga_empleados"]:
            self.tabla_carga.insert(
                "",
                "end",
                values=(
                    fila[0],
                    fila[1],
                    f"${float(fila[2] or 0):,.2f}",
                    fila[3] or "",
                ),
            )

    def _guardar_empleado(self):
        nombre = self.entry_nombre_emp.get().strip()
        sector = self.combo_sector.get().strip()
        if not nombre:
            messagebox.showwarning("Dato faltante", "Ingresá el nombre del empleado.")
            return
        try:
            db.guardar_empleado_en_postgres(nombre, sector)
            self.entry_nombre_emp.delete(0, "end")
            self._refrescar_todo()
            messagebox.showinfo("Empleado guardado", f"Se agregó a {nombre}.")
        except Exception as e:
            messagebox.showerror("Error al guardar empleado", str(e))

    def _asignar_orden(self):
        raw_id = self.entry_id_orden.get().strip()
        empleado = self.combo_empleado.get().strip()
        if not raw_id.isdigit():
            messagebox.showwarning("ID inválido", "Ingresá un número de orden válido.")
            return
        if not empleado:
            messagebox.showwarning("Sin empleado", "Seleccioná un empleado.")
            return
        try:
            ok = db.asignar_empleado_en_postgres(int(raw_id), empleado)
            if ok:
                self._refrescar_todo()
                messagebox.showinfo("Asignación guardada", f"Orden #{raw_id} asignada a {empleado}.")
            else:
                messagebox.showwarning("Orden no encontrada", f"No existe la orden #{raw_id}.")
        except Exception as e:
            messagebox.showerror("Error al asignar orden", str(e))
    # --- FIN: OPERACIONES DE TALLER ---
# === FIN: CLASE VISTA TALLER ===
=======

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
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
