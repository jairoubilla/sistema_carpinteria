<<<<<<< HEAD
# === INICIO: IMPORTS Y ARRANQUE ===
# Acá traemos CustomTkinter, las vistas de cada pantalla y los módulos propios.
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
import threading
from tkinter import messagebox
import customtkinter as ctk

try:
    from PIL import Image
except ImportError:
    Image = None

from config_negocio import NOMBRE_NEGOCIO, RUTA_LOGO_NEGOCIO, SUBTITULO_NEGOCIO
import estilos
from preferencias_app import cargar_modo_oscuro, guardar_modo_oscuro
from respaldo_bd import crear_respaldo_sql
from vista_caja import VistaCaja
from vista_inicio import VistaInicio
from vista_presupuestos import VistaPresupuestos
from vista_reportes import VistaReportes
from vista_taller import VistaTaller
<<<<<<< HEAD
# === FIN: IMPORTS Y ARRANQUE ===


# === INICIO: LOGO DEL NEGOCIO ===
# Carga el logo si existe el archivo y si está Pillow instalado.
# Si no está o falla algo, devuelve None y la app sigue andando igual.
=======


>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
def _cargar_logo_negocio(ruta_logo, size=(42, 42)):
    if Image is None or ruta_logo is None:
        return None
    try:
        if not ruta_logo.exists():
            return None
        imagen = Image.open(ruta_logo).convert("RGBA")
        return ctk.CTkImage(light_image=imagen, dark_image=imagen, size=size)
    except Exception:
        return None
<<<<<<< HEAD
# === FIN: LOGO DEL NEGOCIO ===


# === INICIO: VENTANA PRINCIPAL DE LA APP ===
class AppCarpinteria(ctk.CTk):
    # --- INICIO: ARMADO INICIAL DE LA VENTANA ---
    def __init__(self):
        # Leemos primero si quedó en oscuro o claro para que no pegue el fogonazo al abrir
=======


class AppCarpinteria(ctk.CTk):
    def __init__(self):
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.modo_oscuro = cargar_modo_oscuro(False)
        estilos.configurar_modo_apariencia(self.modo_oscuro)

        super().__init__()
        self.title(f"Sistema de Gestión - {NOMBRE_NEGOCIO}")
        self.geometry("1150x670")
        self.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self)

        self.menu_visible = True
        self.seccion_actual = ("inicio", self.vista_inicio)
        self.logo_sidebar = _cargar_logo_negocio(RUTA_LOGO_NEGOCIO, size=(42, 42))

<<<<<<< HEAD
        # --- INICIO: ZONA DERECHA (DONDE CARGAN LAS VISTAS) ---
=======
        # --- ÁREA PRINCIPAL ---
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=estilos.BG_MAIN,
        )
        self.main_frame.pack(side="right", fill="both", expand=True)
<<<<<<< HEAD
        # --- FIN: ZONA DERECHA (DONDE CARGAN LAS VISTAS) ---

        # --- INICIO: MENÚ LATERAL IZQUIERDO ---
=======

        # --- BARRA LATERAL (SECTORES) ---
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.sidebar_frame = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color=estilos.SIDEBAR_BG,
        )
        self.sidebar_frame.pack(side="left", fill="y", before=self.main_frame)
        self.sidebar_frame.pack_propagate(False)

<<<<<<< HEAD
        # -- INICIO: LOGO Y NOMBRE DEL TALLER --
=======
        # Encabezado con logo + nombre del negocio
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        bloque_marca = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        bloque_marca.pack(fill="x", padx=12, pady=(20, 16))

        if self.logo_sidebar is not None:
            ctk.CTkLabel(
                bloque_marca,
                image=self.logo_sidebar,
                text="",
            ).pack(side="left", padx=(0, 8))

        bloque_texto_marca = ctk.CTkFrame(bloque_marca, fg_color="transparent")
        bloque_texto_marca.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            bloque_texto_marca,
            text=NOMBRE_NEGOCIO,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FFFFFF",
            anchor="w",
            wraplength=155,
            justify="left",
        ).pack(anchor="w")

        if SUBTITULO_NEGOCIO:
            ctk.CTkLabel(
                bloque_texto_marca,
                text=SUBTITULO_NEGOCIO,
                font=ctk.CTkFont(size=11),
                text_color=estilos.SIDEBAR_MUTED,
                anchor="w",
                wraplength=155,
                justify="left",
            ).pack(anchor="w")
<<<<<<< HEAD
        # -- FIN: LOGO Y NOMBRE DEL TALLER --

        # -- INICIO: INSTANCIAS DE CADA PANTALLA --
        # Se crean una vez acá para no andar armándolas de cero a cada rato
=======

        # Controladores de vistas
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.vista_inicio_ctrl = VistaInicio(self)
        self.vista_presupuestos_ctrl = VistaPresupuestos(self)
        self.vista_caja_ctrl = VistaCaja(self)
        self.vista_taller_ctrl = VistaTaller(self)
        self.vista_reportes_ctrl = VistaReportes(self)
<<<<<<< HEAD
        # -- FIN: INSTANCIAS DE CADA PANTALLA --

        # -- INICIO: BOTONES FIJOS ABAJO (RESPALDO Y TEMA) --
=======

        # Botones inferiores (respaldo y tema)
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.btn_respaldo = ctk.CTkButton(
            self.sidebar_frame,
            text="Respaldar BD (.sql)",
            anchor="w",
            height=36,
            corner_radius=8,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            text_color="#FFFFFF",
            command=self.hacer_respaldo_bd,
        )
        self.btn_respaldo.pack(side="bottom", fill="x", padx=12, pady=(0, 16))

        self.btn_tema = ctk.CTkButton(
            self.sidebar_frame,
            text="☀️ Modo Claro" if self.modo_oscuro else "🌙 Modo Oscuro",
            anchor="w",
            height=36,
            corner_radius=8,
            fg_color="#1A3B5C",
            hover_color=estilos.SIDEBAR_HOVER,
            text_color="#FFFFFF",
            command=self.alternar_tema,
        )
        self.btn_tema.pack(side="bottom", fill="x", padx=12, pady=(0, 8))
<<<<<<< HEAD
        # -- FIN: BOTONES FIJOS ABAJO (RESPALDO Y TEMA) --

        # -- INICIO: BOTONES DE SECCIONES --
        self.botones_menu = {}
        secciones = [
            ("inicio", " Panel Principal", self.vista_inicio),
            ("presupuestos", " Presupuestos y Ventas", self.vista_presupuestos),
            ("caja", " Caja y Pagos", self.vista_caja),
            ("taller", " Taller y Personal", self.vista_taller),
            ("reportes", " Reportes y Estadísticas", self.vista_reportes),
=======

        # Botones de navegación
        self.botones_menu = {}
        secciones = [
            ("inicio", "0. Panel Principal", self.vista_inicio),
            ("presupuestos", "1. Presupuestos y Ventas", self.vista_presupuestos),
            ("caja", "2. Caja y Pagos", self.vista_caja),
            ("taller", "3. Taller y Personal", self.vista_taller),
            ("reportes", "4. Reportes y Estadísticas", self.vista_reportes),
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        ]

        for clave, texto, comando in secciones:
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=texto,
                anchor="w",
                height=38,
                corner_radius=8,
                fg_color="transparent",
                hover_color=estilos.SIDEBAR_HOVER,
                text_color=estilos.SIDEBAR_TEXT,
                command=lambda c=clave, fn=comando: self._seleccionar_seccion(c, fn),
            )
            btn.pack(fill="x", padx=12, pady=4)
            self.botones_menu[clave] = btn
<<<<<<< HEAD
        # -- FIN: BOTONES DE SECCIONES --
        # --- FIN: MENÚ LATERAL IZQUIERDO ---

        # Arrancamos directo en el Panel Principal y guardamos el tema al cerrar con la X
        self._seleccionar_seccion("inicio", self.vista_inicio)
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)
    # --- FIN: ARMADO INICIAL DE LA VENTANA ---

    # --- INICIO: CAMBIO DE PANTALLA Y OCULTAR MENÚ ---
    def _seleccionar_seccion(self, clave, comando):
        # Marca en azul el botón activo y apaga el resto antes de dibujar la vista
=======

        # Abrir vista inicial resaltada
        self._seleccionar_seccion("inicio", self.vista_inicio)

        # Guardar preferencia al cerrar ventana
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

    def _seleccionar_seccion(self, clave, comando):
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.seccion_actual = (clave, comando)
        for k, btn in self.botones_menu.items():
            if k == clave:
                btn.configure(
                    fg_color=estilos.ACCENT_BLUE,
                    hover_color=estilos.ACCENT_BLUE_HOVER,
                    text_color="#FFFFFF",
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=estilos.SIDEBAR_HOVER,
                    text_color=estilos.SIDEBAR_TEXT,
                )
        comando()

    def limpiar_area(self):
<<<<<<< HEAD
        # Borra lo que había en pantalla y deja arriba el botón para esconder/mostrar el menú
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        self.main_frame.configure(fg_color=estilos.BG_MAIN)
        for widget in self.main_frame.winfo_children():
            widget.destroy()

        self.btn_toggle_menu = ctk.CTkButton(
            self.main_frame,
            text="☰ Menú" if self.menu_visible else "☰ Mostrar menú",
            width=110 if not self.menu_visible else 80,
            height=28,
            fg_color=estilos.CARD_BORDER,
            hover_color=estilos.CARD_BG,
            text_color=estilos.TEXT_PRIMARY,
            command=self.toggle_menu,
        )
        self.btn_toggle_menu.pack(anchor="nw", padx=15, pady=(8, 0))

<<<<<<< HEAD
    def toggle_menu(self):
        if self.menu_visible:
            self.sidebar_frame.pack_forget()
            self.menu_visible = False
            self.btn_toggle_menu.configure(text="☰ Mostrar menú")
        else:
            self.sidebar_frame.pack(side="left", fill="y", before=self.main_frame)
            self.menu_visible = True
            self.btn_toggle_menu.configure(text="☰ Menú")
    # --- FIN: CAMBIO DE PANTALLA Y OCULTAR MENÚ ---

    # --- INICIO: RESPALDO DE LA BASE DE DATOS ---
    # Se manda a un hilo aparte para que la ventana no se tilde mientras genera el .sql
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    def hacer_respaldo_bd(self):
        self.btn_respaldo.configure(state="disabled", text="Respaldando...")

        def _tarea():
            try:
                ruta = crear_respaldo_sql()
                self.after(0, lambda: self._fin_respaldo(True, ruta))
            except Exception as e:
                msg = str(e)
                self.after(0, lambda: self._fin_respaldo(False, msg))

        threading.Thread(target=_tarea, daemon=True).start()

    def _fin_respaldo(self, ok, detalle):
        self.btn_respaldo.configure(state="normal", text="Respaldar BD (.sql)")
        if ok:
            messagebox.showinfo(
                "Respaldo completado",
                f"Se creó el respaldo de la base de datos en:\n{detalle}",
            )
        else:
            messagebox.showerror("Error al respaldar BD", detalle)
<<<<<<< HEAD
    # --- FIN: RESPALDO DE LA BASE DE DATOS ---

    # --- INICIO: MODO CLARO / OSCURO Y CIERRE ---
=======

    def toggle_menu(self):
        if self.menu_visible:
            self.sidebar_frame.pack_forget()
            self.menu_visible = False
            self.btn_toggle_menu.configure(text="☰ Mostrar menú")
        else:
            self.sidebar_frame.pack(side="left", fill="y", before=self.main_frame)
            self.menu_visible = True
            self.btn_toggle_menu.configure(text="☰ Menú")

>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    def alternar_tema(self):
        self.modo_oscuro = not self.modo_oscuro
        guardar_modo_oscuro(self.modo_oscuro)
        estilos.configurar_modo_apariencia(self.modo_oscuro)

        self.configure(fg_color=estilos.BG_MAIN)
        self.sidebar_frame.configure(fg_color=estilos.SIDEBAR_BG)
        self.main_frame.configure(fg_color=estilos.BG_MAIN)
        estilos.configurar_estilo_tablas(self)

        if self.modo_oscuro:
            self.btn_tema.configure(text="☀️ Modo Claro", hover_color=estilos.SIDEBAR_HOVER)
        else:
            self.btn_tema.configure(text="🌙 Modo Oscuro", hover_color=estilos.SIDEBAR_HOVER)

        self.btn_respaldo.configure(hover_color=estilos.SIDEBAR_HOVER)

<<<<<<< HEAD
        # Volvemos a pintar la sección actual para que tome los colores nuevos
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
        clave_act, cmd_act = self.seccion_actual
        self._seleccionar_seccion(clave_act, cmd_act)

    def _al_cerrar(self):
        guardar_modo_oscuro(self.modo_oscuro)
        self.destroy()
<<<<<<< HEAD
    # --- FIN: MODO CLARO / OSCURO Y CIERRE ---

    # --- INICIO: LLAMADOS A CADA VISTA ---
=======

    # ==========================================================
    # VISTAS
    # ==========================================================
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
    def vista_inicio(self):
        self.vista_inicio_ctrl.renderizar()

    def vista_presupuestos(self):
        self.vista_presupuestos_ctrl.renderizar()

    def vista_caja(self):
        self.vista_caja_ctrl.renderizar()

    def exportar_comprobante_pdf_gui(self):
        self.vista_caja_ctrl.exportar_pdf()

    def vista_taller(self):
        self.vista_taller_ctrl.renderizar()

    def vista_reportes(self):
        self.vista_reportes_ctrl.renderizar()
<<<<<<< HEAD
    # --- FIN: LLAMADOS A CADA VISTA ---
# === FIN: VENTANA PRINCIPAL DE LA APP ===


# === INICIO: EJECUCIÓN ===
if __name__ == "__main__":
    app = AppCarpinteria()
    app.mainloop()
# === FIN: EJECUCIÓN ===
=======


if __name__ == "__main__":
    app = AppCarpinteria()
    app.mainloop()
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
