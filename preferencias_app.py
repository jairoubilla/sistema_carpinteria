<<<<<<< HEAD
# === INICIO: GUARDAR Y LEER PREFERENCIAS DE LA APP ===
# Usamos un archivo JSON local para recordar si quedó en oscuro o claro,
# sin depender de que PostgreSQL esté levantado al abrir la ventana.
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
import json
from pathlib import Path

RUTA_PREFERENCIAS = Path(__file__).resolve().parent / "preferencias_app.json"


<<<<<<< HEAD
# --- INICIO: CARGAR TEMA GUARDADO ---
=======
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
def cargar_modo_oscuro(por_defecto: bool = False) -> bool:
    if not RUTA_PREFERENCIAS.exists():
        return por_defecto
    try:
        data = json.loads(RUTA_PREFERENCIAS.read_text(encoding="utf-8"))
        return bool(data.get("modo_oscuro", por_defecto))
    except Exception:
<<<<<<< HEAD
        # Si el JSON se llega a corromper, volvemos al valor por defecto sin tirar error
        return por_defecto
# --- FIN: CARGAR TEMA GUARDADO ---


# --- INICIO: GUARDAR TEMA ACTUAL ---
=======
        return por_defecto


>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
def guardar_modo_oscuro(es_oscuro: bool) -> None:
    try:
        RUTA_PREFERENCIAS.write_text(
            json.dumps({"modo_oscuro": bool(es_oscuro)}, indent=2),
            encoding="utf-8",
        )
    except Exception:
<<<<<<< HEAD
        pass
# --- FIN: GUARDAR TEMA ACTUAL ---
# === FIN: GUARDAR Y LEER PREFERENCIAS DE LA APP ===
=======
        pass
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
