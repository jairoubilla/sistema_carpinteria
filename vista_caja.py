import os
from tkinter import messagebox, ttk
import customtkinter as ctk

from comprobante_pdf import generar_comprobante_pdf
import database as db
import estilos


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

        for item in self.tabla_pagos.get_children():
            self.tabla_pagos.delete(item)

        try:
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