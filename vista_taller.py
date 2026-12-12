# === INICIO: VISTA TALLER Y PERSONAL (VISTA_TALLER.PY) ===
# Acá gestionamos el alta de empleados por sector, asignamos personal a órdenes
# y revisamos la carga de trabajo acumulada por integrante del taller.
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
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
