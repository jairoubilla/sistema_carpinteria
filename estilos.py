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