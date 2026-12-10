import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

import database as db
import estilos


class VistaInicio:
    def __init__(self, app):
        self.app = app

    def _parsear_monto(self, valor):
        limpio = (
            str(valor or 0)
            .replace("$", "")
            .replace(" ", "")
            .replace(",", "")
            .strip()
        )
        try:
            return float(limpio or 0)
        except ValueError:
            return 0.0

    def _obtener_datos(self):
        datos = {
            "total": 0,
            "en_proceso": 0,
            "presupuesto": 0,
            "terminado": 0,
            "entregado": 0,
            "facturado": 0.0,
            "saldo": 0.0,
            "por_estado": [],
            "por_encargado": [],
        }
        conteo_encargado = {}

        try:
            filas = db.buscar_presupuestos("")
            for fila in filas:
                total = self._parsear_monto(fila[3])
                saldo = self._parsear_monto(fila[4])
                estado = (fila[5] or "Sin estado").strip()
                encargado = (fila[6] or "Sin asignar").strip() or "Sin asignar"

                datos["total"] += 1
                datos["facturado"] += total
                datos["saldo"] += saldo

                if estado == "En Proceso":
                    datos["en_proceso"] += 1
                elif estado == "Presupuesto":
                    datos["presupuesto"] += 1
                elif estado == "Terminado":
                    datos["terminado"] += 1
                elif estado == "Entregado":
                    datos["entregado"] += 1

                conteo_encargado[encargado] = conteo_encargado.get(encargado, 0) + 1

            datos["por_estado"] = [
                ("Presupuesto", datos["presupuesto"], "#0284C7", "entero"),
                ("En Proceso", datos["en_proceso"], "#F59E0B", "entero"),
                ("Terminado", datos["terminado"], "#16A34A", "entero"),
                ("Entregado", datos["entregado"], "#64748B", "entero"),
            ]

            top_emp = sorted(conteo_encargado.items(), key=lambda x: x[1], reverse=True)[:5]
            datos["por_encargado"] = [
                (nombre, cantidad, estilos.ACCENT_BLUE, "entero")
                for nombre, cantidad in top_emp
            ]
        except Exception as e:
            messagebox.showerror("Error al cargar panel", str(e))

        return datos

    def _grafico_barras_horizontales(self, parent, titulo, items, lado="left"):
        bg_card = estilos.CARD_BG
        fg_texto = estilos.TEXT_PRIMARY
        fg_sub = estilos.TEXT_SECONDARY

        pad_x = (0, 6) if lado == "left" else (6, 0)

        card = ctk.CTkFrame(
            parent,
            fg_color=bg_card,
            corner_radius=10,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            height=215,
        )
        card.pack(side="left", fill="both", expand=True, padx=pad_x)
        card.pack_propagate(False)

        estilos.crear_label(
            card, text=titulo, size=14, weight="bold", color=fg_texto
        ).pack(anchor="w", padx=14, pady=(10, 4))

        canvas = tk.Canvas(card, height=160, bg=bg_card, highlightthickness=0)
        canvas.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        def _dibujar(_event=None):
            if not canvas.winfo_exists():
                return
            canvas.delete("all")
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            if w <= 20:
                w = 360
            if h <= 20:
                h = 155

            if not items:
                canvas.create_text(
                    w / 2,
                    h / 2,
                    text="Sin datos para mostrar",
                    fill=fg_sub,
                    font=("Segoe UI", 10),
                )
                return

            max_val = max((float(v) for _, v, *_ in items), default=0.0)
            n = len(items)
            alto_fila = max(h / max(n, 1), 24)
            x_etiqueta = 110
            x_fin = max(w - 95, x_etiqueta + 50)
            ancho_max = max(x_fin - x_etiqueta, 20)

            for idx, item in enumerate(items):
                etiqueta = str(item[0])
                valor = float(item[1])
                color = item[2] if len(item) > 2 else estilos.ACCENT_BLUE
                formato = item[3] if len(item) > 3 else "entero"

                y_centro = idx * alto_fila + alto_fila / 2
                y0 = y_centro - 7
                y1 = y_centro + 7

                canvas.create_text(
                    6,
                    y_centro,
                    text=etiqueta[:16],
                    anchor="w",
                    fill=fg_sub,
                    font=("Segoe UI", 9, "bold"),
                )

                canvas.create_rectangle(
                    x_etiqueta, y0, x_fin, y1, fill=estilos.BG_MAIN, outline=""
                )

                if max_val > 0 and valor > 0:
                    largo = (valor / max_val) * ancho_max
                    canvas.create_rectangle(
                        x_etiqueta, y0, x_etiqueta + largo, y1, fill=color, outline=""
                    )

                texto_val = f"${valor:,.0f}" if formato == "moneda" else f"{int(valor)}"
                canvas.create_text(
                    x_fin + 8,
                    y_centro,
                    text=texto_val,
                    anchor="w",
                    fill=fg_texto,
                    font=("Segoe UI", 9, "bold"),
                )

        canvas.bind("<Configure>", _dibujar)
        card.after(60, _dibujar)

    def renderizar(self):
        self.app.limpiar_area()
        self.app.main_frame.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self.app.main_frame)

        datos = self._obtener_datos()

        encabezado = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        encabezado.pack(fill="x", padx=15, pady=(8, 6))

        estilos.crear_label(
            encabezado,
            text="Panel Principal",
            size=22,
            weight="bold",
            color=estilos.TEXT_PRIMARY,
        ).pack(side="left")

        ctk.CTkButton(
            encabezado,
            text="Actualizar",
            width=105,
            fg_color=estilos.CARD_BORDER,
            hover_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            command=self.renderizar,
        ).pack(side="right")

        fila_kpis = ctk.CTkFrame(self.app.main_frame, fg_color="transparent")
        fila_kpis.pack(fill="x", padx=15, pady=(0, 8))

        kpis = [
            ("Total órdenes", str(datos["total"]), estilos.ACCENT_BLUE),
            ("En proceso", str(datos["en_proceso"]), "#D97706"),
            ("Terminados", str(datos["terminado"]), "#16A34A"),
            ("Saldo pendiente", f"${datos['saldo']:,.0f}", "#D97706"),
        ]

        for titulo, valor, color_val in kpis:
            tarjeta = estilos.crear_tarjeta(fila_kpis)
            tarjeta.pack(side="left", fill="both", expand=True, padx=4)
            estilos.crear_label(tarjeta, text=titulo, size=11, color=estilos.TEXT_SECONDARY).pack(
                anchor="w", padx=12, pady=(8, 2)
            )
            estilos.crear_label(
                tarjeta, text=valor, size=18, weight="bold", color=color_val
            ).pack(anchor="w", padx=12, pady=(0, 8))

        fila_graficos = ctk.CTkFrame(self.app.main_frame, fg_color="transparent", height=220)
        fila_graficos.pack(fill="x", padx=15, pady=(0, 10))
        fila_graficos.pack_propagate(False)

        self._grafico_barras_horizontales(
            fila_graficos,
            "Órdenes por estado",
            datos["por_estado"],
            lado="left",
        )

        self._grafico_barras_horizontales(
            fila_graficos,
            "Órdenes por encargado",
            datos["por_encargado"],
            lado="right",
        )