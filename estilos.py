<<<<<<< HEAD
# === INICIO: ESTILOS Y TEMAS DEL TALLER (ESTILOS.PY) ===
# Acá centralizamos los colores de fondo, tarjetas, textos, barra lateral y tablas
# para que toda la app cambie limpia entre modo claro y modo oscuro.
from tkinter import ttk
import customtkinter as ctk
# === FIN: ESTILOS Y TEMAS DEL TALLER (ESTILOS.PY) ===


# === INICIO: PALETA DE COLORES ===
# --- INICIO: COLORES MODO CLARO (POR DEFECTO) ---
BG_MAIN = "#F1F5F9"
SIDEBAR_BG = "#0F2942"
SIDEBAR_TEXT = "#CBD5E1"
SIDEBAR_MUTED = "#94A3B8"
SIDEBAR_HOVER = "#1E3A5F"
ACCENT_BLUE = "#2563EB"
ACCENT_BLUE_HOVER = "#1D4ED8"

CARD_BG = "#FFFFFF"
CARD_BORDER = "#CBD5E1"
TEXT_PRIMARY = "#0F172A"
TEXT_MUTED = "#475569"
# --- FIN: COLORES MODO CLARO (POR DEFECTO) ---

# --- INICIO: COLORES MODO OSCURO ---
DARK_BG_MAIN = "#0F172A"
DARK_SIDEBAR_BG = "#091726"
DARK_SIDEBAR_TEXT = "#CBD5E1"
DARK_SIDEBAR_MUTED = "#94A3B8"
DARK_SIDEBAR_HOVER = "#162A42"
DARK_ACCENT_BLUE = "#3B82F6"
DARK_ACCENT_BLUE_HOVER = "#2563EB"

DARK_CARD_BG = "#1E293B"
DARK_CARD_BORDER = "#334155"
DARK_TEXT_PRIMARY = "#F8FAFC"
DARK_TEXT_MUTED = "#94A3B8"
# --- FIN: COLORES MODO OSCURO ---
# === FIN: PALETA DE COLORES ===


# === INICIO: MODO CLARO / OSCURO ===
def configurar_modo_apariencia(modo_oscuro: bool) -> None:
    # Actualizamos CustomTkinter y pisamos las variables de módulo para que
    # las vistas tomen el tema activo al renderizarse o alternarse.
    global BG_MAIN, SIDEBAR_BG, SIDEBAR_TEXT, SIDEBAR_MUTED, SIDEBAR_HOVER
    global ACCENT_BLUE, ACCENT_BLUE_HOVER, CARD_BG, CARD_BORDER
    global TEXT_PRIMARY, TEXT_MUTED

    if modo_oscuro:
        ctk.set_appearance_mode("dark")
        BG_MAIN = DARK_BG_MAIN
        SIDEBAR_BG = DARK_SIDEBAR_BG
        SIDEBAR_TEXT = DARK_SIDEBAR_TEXT
        SIDEBAR_MUTED = DARK_SIDEBAR_MUTED
        SIDEBAR_HOVER = DARK_SIDEBAR_HOVER
        ACCENT_BLUE = DARK_ACCENT_BLUE
        ACCENT_BLUE_HOVER = DARK_ACCENT_BLUE_HOVER
        CARD_BG = DARK_CARD_BG
        CARD_BORDER = DARK_CARD_BORDER
        TEXT_PRIMARY = DARK_TEXT_PRIMARY
        TEXT_MUTED = DARK_TEXT_MUTED
    else:
        ctk.set_appearance_mode("light")
        BG_MAIN = "#F1F5F9"
        SIDEBAR_BG = "#0F2942"
        SIDEBAR_TEXT = "#CBD5E1"
        SIDEBAR_MUTED = "#94A3B8"
        SIDEBAR_HOVER = "#1E3A5F"
        ACCENT_BLUE = "#2563EB"
        ACCENT_BLUE_HOVER = "#1D4ED8"
        CARD_BG = "#FFFFFF"
        CARD_BORDER = "#CBD5E1"
        TEXT_PRIMARY = "#0F172A"
        TEXT_MUTED = "#475569"
# === FIN: MODO CLARO / OSCURO ===


# === INICIO: ESTILO DE TABLAS (TREEVIEW) ===
def configurar_estilo_tablas(widget=None) -> None:
    # ttk.Treeview no sigue automáticamente el tema de CustomTkinter,
    # así que ajustamos filas, encabezados y selección acá.
    estilo = ttk.Style()
    try:
        estilo.theme_use("clam")
    except Exception:
        pass

    estilo.configure(
        "Treeview",
        background=CARD_BG,
        foreground=TEXT_PRIMARY,
        fieldbackground=CARD_BG,
        bordercolor=CARD_BORDER,
        rowheight=28,
    )
    estilo.configure(
        "Treeview.Heading",
        background=SIDEBAR_BG,
        foreground="#FFFFFF",
        relief="flat",
    )
    estilo.map(
        "Treeview",
        background=[("selected", ACCENT_BLUE)],
        foreground=[("selected", "#FFFFFF")],
    )
# === FIN: ESTILO DE TABLAS (TREEVIEW) ===
=======
from tkinter import ttk
import customtkinter as ctk

# Paleta Claro (por defecto)
SIDEBAR_BG = "#0F2942"
SIDEBAR_HOVER = "#1A3B5C"
SIDEBAR_TEXT = "#E2E8F0"
SIDEBAR_MUTED = "#94A3B8"

BG_MAIN = "#F4F6F9"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#CBD5E1"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"

ACCENT_BLUE = "#2563EB"
ACCENT_BLUE_HOVER = "#1D4ED8"


def aplicar_tema_base():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


def configurar_modo_apariencia(es_oscuro: bool):
    global SIDEBAR_BG, SIDEBAR_HOVER, SIDEBAR_TEXT, SIDEBAR_MUTED
    global BG_MAIN, CARD_BG, CARD_BORDER, TEXT_PRIMARY, TEXT_SECONDARY

    if es_oscuro:
        ctk.set_appearance_mode("dark")
        SIDEBAR_BG = "#0B192C"
        SIDEBAR_HOVER = "#162C49"
        SIDEBAR_TEXT = "#F1F5F9"
        SIDEBAR_MUTED = "#94A3B8"

        BG_MAIN = "#0F172A"
        CARD_BG = "#1E293B"
        CARD_BORDER = "#334155"
        TEXT_PRIMARY = "#F8FAFC"
        TEXT_SECONDARY = "#CBD5E1"
    else:
        ctk.set_appearance_mode("light")
        SIDEBAR_BG = "#0F2942"
        SIDEBAR_HOVER = "#1A3B5C"
        SIDEBAR_TEXT = "#E2E8F0"
        SIDEBAR_MUTED = "#94A3B8"

        BG_MAIN = "#F4F6F9"
        CARD_BG = "#FFFFFF"
        CARD_BORDER = "#CBD5E1"
        TEXT_PRIMARY = "#0F172A"
        TEXT_SECONDARY = "#475569"


def crear_tarjeta(parent, fg_color=None, border_color=None):
    return ctk.CTkFrame(
        parent,
        fg_color=fg_color or CARD_BG,
        border_width=1,
        border_color=border_color or CARD_BORDER,
        corner_radius=10,
    )


def crear_label(
    parent,
    text="",
    size=13,
    weight="normal",
    color=None,
    wraplength=None,
    justify="left",
):
    kwargs = {
        "text": text,
        "font": ctk.CTkFont(size=size, weight=weight),
        "text_color": color or TEXT_PRIMARY,
    }
    if wraplength is not None:
        kwargs["wraplength"] = wraplength
        kwargs["justify"] = justify
    return ctk.CTkLabel(parent, **kwargs)


def configurar_estilo_tablas(parent=None):
    style = ttk.Style(parent) if parent is not None else ttk.Style()
    style.theme_use("default")

    es_oscuro = ctk.get_appearance_mode().lower() == "dark"
    bg_tabla = "#1E293B" if es_oscuro else "#FFFFFF"
    fg_tabla = "#F8FAFC" if es_oscuro else "#0F172A"
    bg_header = "#0F172A" if es_oscuro else "#E2E8F0"
    fg_header = "#F8FAFC" if es_oscuro else "#0F172A"
    borde = "#334155" if es_oscuro else "#CBD5E1"

    style.configure(
        "Carpinteria.Treeview",
        background=bg_tabla,
        foreground=fg_tabla,
        fieldbackground=bg_tabla,
        bordercolor=borde,
        rowheight=28,
        font=("Segoe UI", 10),
    )
    style.map(
        "Carpinteria.Treeview",
        background=[("selected", ACCENT_BLUE)],
        foreground=[("selected", "#FFFFFF")],
    )
    style.configure(
        "Carpinteria.Treeview.Heading",
        background=bg_header,
        foreground=fg_header,
        relief="flat",
        font=("Segoe UI", 10, "bold"),
    )
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
