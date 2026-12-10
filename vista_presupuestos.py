from datetime import datetime
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos

ESTADOS_PRESUPUESTO = [
    "Presupuesto",
    "En Proceso",
    "Terminado",
    "Entregado",
]


class _ClienteBase:
    def __init__(self, nombre, telefono=""):
        self.nombre = nombre
        self.telefono = telefono


class _FinanzasBase:
    def __init__(self, monto_total, saldo_pendiente=None):
        self.monto_total = float(monto_total)
        self.saldo_pendiente = float(monto_total if saldo_pendiente is None else saldo_pendiente)


class _PresupuestoBase:
    def __init__(
        self,
        id_orden,
        cliente,
        total,
        estado="Presupuesto",
        saldo_pendiente=None,
        fecha=None,
        empleado_asignado=None,
        descripcion_trabajo="",
    ):
        self.id_orden = id_orden
        self.cliente = cliente
        self.total = float(total)
        self.estado = estado
        self.finanzas = _FinanzasBase(
            total, total if saldo_pendiente is None else saldo_pendiente
        )
        self.fecha = fecha or datetime.now().strftime("%d/%m/%Y")
        self.empleado_asignado = empleado_asignado
        self.descripcion_trabajo = descripcion_trabajo


class VistaPresupuestos:
    def __init__(self, app):
        self.app = app
        self.orden_seleccionada_id = None

        self.entry_id_orden = None
        self.entry_cliente = None
        self.entry_telefono = None
        self.entry_trabajo = None
        self.entry_monto = None
        self.combo_estado = None
        self.entry_buscar = None
        self.tabla_presupuestos = None
        self.lbl_seleccion = None

    def _construir_presupuesto(
        self,
        id_orden,
        cliente_nombre,
        telefono,
        trabajo,
        monto,
        estado="Presupuesto",
        saldo_pendiente=None,
        fecha=None,
        empleado_asignado=None,
    ):
        cls_cliente = getattr(self.app, "Cliente", None) or globals().get("Cliente") or _ClienteBase
        cls_presu = getattr(self.app, "Presupuesto", None) or globals().get("Presupuesto")

        cliente_obj = cls_cliente(cliente_nombre, telefono)
        if cls_presu:
            try:
                p = cls_presu(
                    id_orden=id_orden,
                    cliente=cliente_obj,
                    total=monto,
                    estado=estado,
                    saldo_pendiente=monto if saldo_pendiente is None else saldo_pendiente,
                    fecha=fecha or datetime.now().strftime("%d/%m/%Y"),
                    empleado_asignado=empleado_asignado,
                    descripcion_trabajo=trabajo,
                )
                if not hasattr(p, "finanzas"):
                    p.finanzas = _FinanzasBase(
                        monto, monto if saldo_pendiente is None else saldo_pendiente
                    )
                if not hasattr(p, "descripcion_trabajo"):
                    p.descripcion_trabajo = trabajo
                return p
            except TypeError:
                pass

        return _PresupuestoBase(
            id_orden=id_orden,
            cliente=cliente_obj,
            total=monto,
            estado=estado,
            saldo_pendiente=saldo_pendiente,
            fecha=fecha,
            empleado_asignado=empleado_asignado,
            descripcion_trabajo=trabajo,
        )

    def renderizar(self):
        self.app.limpiar_area()
        self.app.main_frame.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self.app.main_frame)
        self.orden_seleccionada_id = None

        encabezado = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        encabezado.pack(fill="x", padx=15, pady=(10, 5))

        estilos.crear_label(
            encabezado,
            text="Presupuestos y Ventas",
            size=22,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        # --- Tarjeta de formulario de orden ---
        tarjeta_form = estilos.crear_tarjeta(
            self.app.main_frame,
            fg_color=estilos.CARD_BG,
            border_color=estilos.CARD_BORDER,
        )
        tarjeta_form.pack(fill="x", padx=15, pady=(0, 8))

        fila_1 = ctk.CTkFrame(tarjeta_form, fg_color="transparent")
        fila_1.pack(fill="x", padx=12, pady=(10, 6))

        estilo_entry = dict(
            fg_color=estilos.BG_MAIN,
            text_color=estilos.TEXT_PRIMARY,
            border_color=estilos.CARD_BORDER,
        )

        self.entry_id_orden = ctk.CTkEntry(
            fila_1,
            placeholder_text="N° Orden (ej. 101)",
            width=125,
            **estilo_entry,
        )
        self.entry_id_orden.pack(side="left", padx=(0, 8))

        self.entry_cliente = ctk.CTkEntry(
            fila_1,
            placeholder_text="Nombre del cliente",
            width=210,
            **estilo_entry,
        )
        self.entry_cliente.pack(side="left", padx=(0, 8))

        self.entry_telefono = ctk.CTkEntry(
            fila_1,
            placeholder_text="Teléfono",
            width=145,
            **estilo_entry,
        )
        self.entry_telefono.pack(side="left", padx=(0, 8))

        self.entry_monto = ctk.CTkEntry(
            fila_1,
            placeholder_text="Monto total ($)",
            width=140,
            **estilo_entry,
        )
        self.entry_monto.pack(side="left", padx=(0, 8))

        self.combo_estado = ctk.CTkComboBox(
            fila_1,
            values=ESTADOS_PRESUPUESTO,
            width=140,
            fg_color=estilos.BG_MAIN,
            text_color=estilos.TEXT_PRIMARY,
            button_color=estilos.CARD_BORDER,
            border_color=estilos.CARD_BORDER,
            dropdown_fg_color=estilos.CARD_BG,
            dropdown_text_color=estilos.TEXT_PRIMARY,
        )
        self.combo_estado.set("Presupuesto")
        self.combo_estado.pack(side="left")

        fila_2 = ctk.CTkFrame(tarjeta_form, fg_color="transparent")
        fila_2.pack(fill="x", padx=12, pady=(0, 10))

        self.entry_trabajo = ctk.CTkEntry(
            fila_2,
            placeholder_text="Descripción del trabajo (ej. Mueble bajo mesada, abertura aluminio)",
            **estilo_entry,
        )
        self.entry_trabajo.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            fila_2,
            text="Guardar Orden",
            width=125,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.guardar_orden,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            fila_2,
            text="Actualizar",
            width=105,
            fg_color=estilos.CARD_BORDER,
            hover_color=estilos.BG_MAIN,
            text_color=estilos.TEXT_PRIMARY,
            command=self.actualizar_orden,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            fila_2,
            text="Eliminar",
            width=95,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.eliminar_orden,
        ).pack(side="left")

        # --- Barra de búsqueda y orden seleccionada ---
        barra_busqueda = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        barra_busqueda.pack(fill="x", padx=15, pady=(0, 6))

        self.entry_buscar = ctk.CTkEntry(
            barra_busqueda,
            placeholder_text="Buscar por cliente, teléfono, trabajo o encargado...",
            width=320,
            fg_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            border_color=estilos.CARD_BORDER,
        )
        self.entry_buscar.pack(side="left", padx=(0, 8))
        self.entry_buscar.bind("<Return>", lambda _e: self.cargar_presupuestos())

        ctk.CTkButton(
            barra_busqueda,
            text="Buscar",
            width=95,
            fg_color=estilos.ACCENT_BLUE,
            hover_color=estilos.ACCENT_BLUE_HOVER,
            command=self.cargar_presupuestos,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            barra_busqueda,
            text="Limpiar",
            width=90,
            fg_color=estilos.CARD_BORDER,
            hover_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            command=self.limpiar_busqueda,
        ).pack(side="left")

        self.lbl_seleccion = estilos.crear_label(
            barra_busqueda,
            text="Selecciona una fila para editar o eliminar",
            size=12,
            weight="bold",
            color=estilos.TEXT_SECONDARY,
        )
        self.lbl_seleccion.pack(side="right")

        # --- Tabla de presupuestos y órdenes ---
        cols = ("id", "cliente", "telefono", "trabajo", "total", "saldo", "estado", "encargado", "fecha")
        self.tabla_presupuestos = ttk.Treeview(
            self.app.main_frame,
            columns=cols,
            show="headings",
            height=11,
            style="Carpinteria.Treeview",
        )
        headers = {
            "id": ("Orden #", 75),
            "cliente": ("Cliente", 150),
            "telefono": ("Teléfono", 110),
            "trabajo": ("Trabajo", 190),
            "total": ("Total", 100),
            "saldo": ("Saldo", 100),
            "estado": ("Estado", 100),
            "encargado": ("Encargado", 125),
            "fecha": ("Fecha", 95),
        }
        for col, (txt, w) in headers.items():
            self.tabla_presupuestos.heading(col, text=txt)
            self.tabla_presupuestos.column(
                col,
                width=w,
                anchor="center" if col in ("id", "total", "saldo", "estado", "fecha") else "w",
            )

        self.tabla_presupuestos.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        self.tabla_presupuestos.bind("<<TreeviewSelect>>", self.al_seleccionar_fila)

        self.cargar_presupuestos()

    def limpiar_busqueda(self):
        if self.entry_buscar:
            self.entry_buscar.delete(0, "end")
        self.cargar_presupuestos()

    def _limpiar_formulario(self):
        self.orden_seleccionada_id = None
        for entry in (
            self.entry_id_orden,
            self.entry_cliente,
            self.entry_telefono,
            self.entry_trabajo,
            self.entry_monto,
        ):
            if entry and entry.winfo_exists():
                entry.delete(0, "end")
        if self.combo_estado and self.combo_estado.winfo_exists():
            self.combo_estado.set("Presupuesto")
        if self.lbl_seleccion and self.lbl_seleccion.winfo_exists():
            self.lbl_seleccion.configure(text="Selecciona una fila para editar o eliminar")

    def _parsear_monto(self, texto):
        limpio = (
            str(texto or "")
            .replace("$", "")
            .replace(" ", "")
            .replace(",", ".")
            .strip()
        )
        valor = float(limpio)
        if valor <= 0:
            raise ValueError("Monto menor o igual a cero")
        return valor

    def cargar_presupuestos(self):
        if not self.tabla_presupuestos or not self.tabla_presupuestos.winfo_exists():
            return

        for item in self.tabla_presupuestos.get_children():
            self.tabla_presupuestos.delete(item)

        termino = self.entry_buscar.get().strip() if self.entry_buscar else ""
        try:
            # buscar_presupuestos devuelve:
            # (id_orden, cliente_nombre, cliente_telefono, monto_total, saldo_pendiente, estado, empleado_asignado, descripcion_trabajo, fecha)
            filas = db.buscar_presupuestos(termino)
            for fila in filas:
                id_ord = fila[0]
                cliente = fila[1] or ""
                telefono = fila[2] or ""
                total = float(fila[3] or 0)
                saldo = float(fila[4] or 0)
                estado = fila[5] or ""
                encargado = fila[6] or "Sin asignar"
                trabajo = fila[7] or ""
                fecha = fila[8] or ""

                self.tabla_presupuestos.insert(
                    "",
                    "end",
                    iid=str(id_ord),
                    values=(
                        f"#{id_ord}",
                        cliente,
                        telefono,
                        trabajo,
                        f"${total:,.2f}",
                        f"${saldo:,.2f}",
                        estado,
                        encargado,
                        fecha,
                    ),
                )
        except Exception as e:
            messagebox.showerror("Error al cargar presupuestos", str(e))

    def al_seleccionar_fila(self, _event=None):
        if not self.tabla_presupuestos or not self.tabla_presupuestos.winfo_exists():
            return

        seleccion = self.tabla_presupuestos.selection()
        if not seleccion:
            return

        iid = seleccion[0]
        valores = self.tabla_presupuestos.item(iid, "values")
        if not valores:
            return

        id_ord = int(iid) if str(iid).isdigit() else int(str(valores[0]).replace("#", "").strip())
        self.orden_seleccionada_id = id_ord

        cliente = valores[1] if len(valores) > 1 else ""
        telefono = valores[2] if len(valores) > 2 else ""
        trabajo = valores[3] if len(valores) > 3 else ""
        total_txt = valores[4] if len(valores) > 4 else ""
        estado = valores[6] if len(valores) > 6 else "Presupuesto"

        if self.entry_id_orden:
            self.entry_id_orden.delete(0, "end")
            self.entry_id_orden.insert(0, str(id_ord))
        if self.entry_cliente:
            self.entry_cliente.delete(0, "end")
            self.entry_cliente.insert(0, cliente)
        if self.entry_telefono:
            self.entry_telefono.delete(0, "end")
            self.entry_telefono.insert(0, telefono)
        if self.entry_trabajo:
            self.entry_trabajo.delete(0, "end")
            self.entry_trabajo.insert(0, trabajo)
        if self.entry_monto:
            self.entry_monto.delete(0, "end")
            self.entry_monto.insert(0, total_txt.replace("$", "").strip())
        if self.combo_estado and estado in ESTADOS_PRESUPUESTO:
            self.combo_estado.set(estado)
        if self.lbl_seleccion:
            self.lbl_seleccion.configure(text=f"Orden seleccionada: #{id_ord} — {cliente}")

    def guardar_orden(self):
        id_txt = (self.entry_id_orden.get() or "").replace("#", "").strip()
        cliente = (self.entry_cliente.get() or "").strip()
        telefono = (self.entry_telefono.get() or "").strip()
        trabajo = (self.entry_trabajo.get() or "").strip()
        estado = (self.combo_estado.get() or "Presupuesto").strip()

        if not id_txt.isdigit():
            messagebox.showwarning("N° de orden inválido", "Ingresa un número de orden numérico válido.")
            return
        if not cliente:
            messagebox.showwarning("Falta cliente", "Ingresa el nombre del cliente.")
            return

        try:
            monto = self._parsear_monto(self.entry_monto.get())
        except ValueError:
            messagebox.showwarning("Monto inválido", "Ingresa un monto total mayor a cero.")
            return

        presu = self._construir_presupuesto(
            id_orden=int(id_txt),
            cliente_nombre=cliente,
            telefono=telefono,
            trabajo=trabajo,
            monto=monto,
            estado=estado,
        )

        try:
            db.guardar_en_postgres(presu)
            self._limpiar_formulario()
            self.cargar_presupuestos()
            messagebox.showinfo("Guardado", f"La orden #{id_txt} se guardó correctamente.")
        except Exception as e:
            messagebox.showerror("Error al guardar orden", str(e))

    def actualizar_orden(self):
        id_ord = self.orden_seleccionada_id
        if not id_ord:
            id_txt = (self.entry_id_orden.get() or "").replace("#", "").strip()
            if id_txt.isdigit():
                id_ord = int(id_txt)

        if not id_ord:
            messagebox.showwarning("Sin selección", "Selecciona una orden en la tabla para actualizar.")
            return

        estado = (self.combo_estado.get() or "Presupuesto").strip()
        trabajo = (self.entry_trabajo.get() or "").strip()

        presu = self._construir_presupuesto(
            id_orden=id_ord,
            cliente_nombre=(self.entry_cliente.get() or "").strip(),
            telefono=(self.entry_telefono.get() or "").strip(),
            trabajo=trabajo,
            monto=1,
            estado=estado,
        )

        try:
            db.actualizar_estado_en_postgres(presu)
            db.actualizar_descripcion_en_postgres(id_ord, trabajo)
            self._limpiar_formulario()
            self.cargar_presupuestos()
            messagebox.showinfo("Actualizado", f"Se actualizaron los datos de la orden #{id_ord}.")
        except Exception as e:
            messagebox.showerror("Error al actualizar orden", str(e))

    def eliminar_orden(self):
        id_ord = self.orden_seleccionada_id
        if not id_ord:
            id_txt = (self.entry_id_orden.get() or "").replace("#", "").strip()
            if id_txt.isdigit():
                id_ord = int(id_txt)

        if not id_ord:
            messagebox.showwarning("Sin selección", "Selecciona una orden en la tabla para eliminar.")
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar la orden #{id_ord} y sus pagos asociados? Esta acción no se puede deshacer.",
        )
        if not confirmar:
            return

        try:
            db.eliminar_orden_en_postgres(id_ord)
            self._limpiar_formulario()
            self.cargar_presupuestos()
            messagebox.showinfo("Eliminada", f"La orden #{id_ord} fue eliminada.")
        except Exception as e:
            messagebox.showerror("Error al eliminar orden", str(e))