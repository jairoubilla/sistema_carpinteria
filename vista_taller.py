# === INICIO: VISTA TALLER Y PERSONAL (VISTA_TALLER.PY) ===
# Acá manejamos el seguimiento de trabajos en el taller, cambio de estado
# (pendiente, en proceso, terminado, entregado) y asignación a encargados/empleados.
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
# === FIN: VISTA TALLER Y PERSONAL (VISTA_TALLER.PY) ===


# === INICIO: CLASE VISTA TALLER ===
class VistaTaller:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        # Guardamos referencia a la app y el ID de la orden seleccionada en el taller
        self.app = app
        self.orden_seleccionada_id = None
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL DE LA PANTALLA ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame
        self.orden_seleccionada_id = None

        # -- INICIO: ENCABEZADO DEL TALLER --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 8))

        ctk.CTkLabel(
            header,
            text="3. Taller y Personal",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Controlá el avance de las órdenes y asigná responsables del taller",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO DEL TALLER --

        # -- INICIO: CONTROLES DE ESTADO Y ASIGNACIÓN --
        # Acá van los selectores de estado/encargado, filtros y botones de actualizar
        controles_frame = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        controles_frame.pack(fill="x", padx=20, pady=(0, 10))
        # -- FIN: CONTROLES DE ESTADO Y ASIGNACIÓN --

        # -- INICIO: TABLA DE ÓRDENES EN TALLER --
        # Lista las órdenes con cliente, trabajo, encargado y estado actual
        tabla_frame = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        # -- FIN: TABLA DE ÓRDENES EN TALLER --

        self._cargar_ordenes_taller()
    # --- FIN: RENDER PRINCIPAL DE LA PANTALLA ---

    # --- INICIO: CARGA Y FILTRADO DE ÓRDENES ---
    def _cargar_ordenes_taller(self):
        # Trae las órdenes y refresca la tabla respetando los filtros activos
        pass

    def _aplicar_filtros(self, _event=None):
        # Filtra por estado, encargado o texto buscado para ubicar rápido un trabajo
        pass
    # --- FIN: CARGA Y FILTRADO DE ÓRDENES ---

    # --- INICIO: ACTUALIZACIÓN DE ESTADO Y ENCARGADO ---
    def _al_seleccionar_orden(self, _event=None):
        # Toma la fila elegida y carga su estado y empleado actuales en los controles
        pass

    def _guardar_cambios_taller(self):
        # Verifica que haya una orden seleccionada y guarda el nuevo estado/encargado
        pass
    # --- FIN: ACTUALIZACIÓN DE ESTADO Y ENCARGADO ---
# === FIN: CLASE VISTA TALLER ===