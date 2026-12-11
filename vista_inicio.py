# === INICIO: VISTA PANEL PRINCIPAL (VISTA_INICIO.PY) ===
# Acá armamos la pantalla de inicio con los números rápidos (KPIs) y los
# dos gráficos de barras horizontales (estados de órdenes y carga por encargado).
# Todo toma colores de estilos.py para que se adapte al modo claro u oscuro.
import tkinter as tk
import customtkinter as ctk

import database as db
import estilos
# === FIN: VISTA PANEL PRINCIPAL (VISTA_INICIO.PY) ===


# === INICIO: CLASE VISTA INICIO ===
class VistaInicio:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        # Guardamos la referencia a la ventana principal para limpiar el área y leer el tema
        self.app = app
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL DE LA PANTALLA ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame

        # -- INICIO: ENCABEZADO DEL PANEL --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 12))

        ctk.CTkLabel(
            header,
            text="Panel Principal",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Resumen general de órdenes, cobros y trabajo en el taller",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO DEL PANEL --

        # -- INICIO: TARJETAS KPI --
        # Acá van las tarjetas superiores con los totales clave
        fila_kpi = ctk.CTkFrame(parent, fg_color="transparent")
        fila_kpi.pack(fill="x", padx=20, pady=(0, 14))
        # -- FIN: TARJETAS KPI --

        # -- INICIO: GRÁFICOS DE BARRAS HORIZONTALES --
        # Dos columnas con tk.Canvas: estados de órdenes y carga por encargado
        fila_graficos = ctk.CTkFrame(parent, fg_color="transparent")
        fila_graficos.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        # -- FIN: GRÁFICOS DE BARRAS HORIZONTALES --
    # --- FIN: RENDER PRINCIPAL DE LA PANTALLA ---

    # --- INICIO: TARJETAS RESUMEN ---
    def _crear_tarjeta_kpi(self, contenedor, titulo, valor, detalle=""):
        # Cada tarjeta usa BG_CARD / CARD_BORDER para cambiar limpia entre claro y oscuro
        tarjeta = ctk.CTkFrame(
            contenedor,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        ctk.CTkLabel(
            tarjeta,
            text=titulo,
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w", padx=14, pady=(10, 2))

        ctk.CTkLabel(
            tarjeta,
            text=str(valor),
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=14, pady=(0, 4))

        if detalle:
            ctk.CTkLabel(
                tarjeta,
                text=detalle,
                font=ctk.CTkFont(size=11),
                text_color=estilos.TEXT_MUTED,
            ).pack(anchor="w", padx=14, pady=(0, 10))
        return tarjeta
    # --- FIN: TARJETAS RESUMEN ---

    # --- INICIO: DIBUJO DE BARRAS HORIZONTALES ---
    def _dibujar_barras_horizontales(self, contenedor, titulo, datos):
        # Usamos tk.Canvas porque nos da control exacto del ancho, textos y colores
        # datos: lista de tuplas (etiqueta, cantidad, color_barra)
        marco = ctk.CTkFrame(
            contenedor,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        marco.pack(side="left", fill="both", expand=True, padx=6)

        ctk.CTkLabel(
            marco,
            text=titulo,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w", padx=14, pady=(12, 8))

        canvas = tk.Canvas(
            marco,
            bg=estilos.CARD_BG,
            highlightthickness=0,
            height=220,
        )
        canvas.pack(fill="both", expand=True, padx=14, pady=(0, 12))

        def _pintar(_event=None):
            # Redibujamos al cambiar el tamaño de la ventana para que las barras no se corten
            canvas.delete("all")
            ancho = max(canvas.winfo_width(), 220)
            if not datos:
                canvas.create_text(
                    ancho // 2,
                    90,
                    text="Sin datos para mostrar todavía",
                    fill=estilos.TEXT_MUTED,
                    font=("Segoe UI", 10),
                )
                return

            max_val = max((v for _, v, _ in datos), default=1) or 1
            y = 14
            alto_barra = 20
            separacion = 16
            ancho_etiqueta = 120
            margen_derecho = 45
            ancho_util = max(ancho - ancho_etiqueta - margen_derecho, 40)

            for etiqueta, valor, color in datos:
                largo = int((valor / max_val) * ancho_util) if max_val > 0 else 0
                canvas.create_text(
                    4,
                    y + alto_barra // 2,
                    text=str(etiqueta),
                    anchor="w",
                    fill=estilos.TEXT_PRIMARY,
                    font=("Segoe UI", 9, "bold"),
                )
                # Fondo suave de la barra para notar el tope máximo
                canvas.create_rectangle(
                    ancho_etiqueta,
                    y,
                    ancho_etiqueta + ancho_util,
                    y + alto_barra,
                    fill=estilos.CARD_BORDER,
                    outline="",
                )
                if largo > 0:
                    canvas.create_rectangle(
                        ancho_etiqueta,
                        y,
                        ancho_etiqueta + largo,
                        y + alto_barra,
                        fill=color,
                        outline="",
                    )
                canvas.create_text(
                    ancho_etiqueta + ancho_util + 8,
                    y + alto_barra // 2,
                    text=str(valor),
                    anchor="w",
                    fill=estilos.TEXT_PRIMARY,
                    font=("Segoe UI", 9, "bold"),
                )
                y += alto_barra + separacion

        canvas.bind("<Configure>", _pintar)
        return marco
    # --- FIN: DIBUJO DE BARRAS HORIZONTALES ---
# === FIN: CLASE VISTA INICIO ===