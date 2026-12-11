# === INICIO: VISTA PRESUPUESTOS Y VENTAS (VISTA_PRESUPUESTOS.PY) ===
# Acá manejamos la carga de presupuestos/órdenes de trabajo, búsqueda,
# edición, eliminación y el paso a producción o caja.
from tkinter import messagebox, ttk
import customtkinter as ctk

import database as db
import estilos
# === FIN: VISTA PRESUPUESTOS Y VENTAS (VISTA_PRESUPUESTOS.PY) ===


# === INICIO: CLASE VISTA PRESUPUESTOS ===
class VistaPresupuestos:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, app):
        # Guardamos referencia a la ventana principal y dónde vamos a guardar la orden elegida
        self.app = app
        self.orden_seleccionada_id = None
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: RENDER PRINCIPAL DE LA PANTALLA ---
    def renderizar(self):
        self.app.limpiar_area()
        parent = self.app.main_frame
        self.orden_seleccionada_id = None

        # -- INICIO: ENCABEZADO Y FILTROS --
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(10, 8))

        ctk.CTkLabel(
            header,
            text="1. Presupuestos y Ventas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=estilos.TEXT_PRIMARY,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Cargá trabajos, buscá clientes, actualizá montos o revisá órdenes",
            font=ctk.CTkFont(size=12),
            text_color=estilos.TEXT_MUTED,
        ).pack(anchor="w")
        # -- FIN: ENCABEZADO Y FILTROS --

        # -- INICIO: FORMULARIO DE CARGA / EDICIÓN --
        # Acá van los campos del cliente, descripción del trabajo, monto, seña/saldo y sector
        form_frame = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        form_frame.pack(fill="x", padx=20, pady=(0, 10))
        # -- FIN: FORMULARIO DE CARGA / EDICIÓN --

        # -- INICIO: BOTONERA DE ACCIONES --
        # Guardar nuevo, actualizar seleccionada, limpiar campos o borrar orden
        acciones_frame = ctk.CTkFrame(parent, fg_color="transparent")
        acciones_frame.pack(fill="x", padx=20, pady=(0, 8))
        # -- FIN: BOTONERA DE ACCIONES --

        # -- INICIO: TABLA DE PRESUPUESTOS / ÓRDENES --
        # Muestra las órdenes cargadas y permite seleccionar una fila para editar o cobrar
        tabla_frame = ctk.CTkFrame(
            parent,
            fg_color=estilos.CARD_BG,
            border_width=1,
            border_color=estilos.CARD_BORDER,
            corner_radius=10,
        )
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        # -- FIN: TABLA DE PRESUPUESTOS / ÓRDENES --

        self._cargar_ordenes()
    # --- FIN: RENDER PRINCIPAL DE LA PANTALLA ---

    # --- INICIO: CONSULTA Y CARGA DE DATOS ---
    def _cargar_ordenes(self):
        # Traemos las órdenes desde la base y refrescamos la tabla sin duplicar filas
        pass
    # --- FIN: CONSULTA Y CARGA DE DATOS ---

    # --- INICIO: VALIDACIÓN, GUARDADO Y EDICIÓN ---
    def _guardar_orden(self):
        # Revisamos que haya cliente y un monto válido antes de tocar la base
        pass

    def _actualizar_orden(self):
        # Actualiza la orden seleccionada y avisa si todo salió bien
        pass

    def _eliminar_orden(self):
        # Pedimos confirmación antes de borrar para no mandar un trabajo a volar por accidente
        pass

    def _limpiar_formulario(self):
        # Deja los campos listos para cargar un presupuesto nuevo desde cero
        pass
    # --- FIN: VALIDACIÓN, GUARDADO Y EDICIÓN ---

    # --- INICIO: SELECCIÓN EN TABLA Y BÚSQUEDA ---
    def _al_seleccionar_fila(self, _event=None):
        # Pasa los datos de la fila elegida a los inputs para poder editarlos rápido
        pass

    def _filtrar_ordenes(self, _event=None):
        # Filtra lo que se ve en la tabla según el texto buscado o el estado
        pass
    # --- FIN: SELECCIÓN EN TABLA Y BÚSQUEDA ---
# === FIN: CLASE VISTA PRESUPUESTOS ===