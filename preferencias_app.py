import json
from pathlib import Path

RUTA_PREFERENCIAS = Path(__file__).resolve().parent / "preferencias_app.json"


def cargar_modo_oscuro(por_defecto: bool = False) -> bool:
    if not RUTA_PREFERENCIAS.exists():
        return por_defecto
    try:
        data = json.loads(RUTA_PREFERENCIAS.read_text(encoding="utf-8"))
        return bool(data.get("modo_oscuro", por_defecto))
    except Exception:
        return por_defecto


def guardar_modo_oscuro(es_oscuro: bool) -> None:
    try:
        RUTA_PREFERENCIAS.write_text(
            json.dumps({"modo_oscuro": bool(es_oscuro)}, indent=2),
            encoding="utf-8",
        )
    except Exception:
        pass