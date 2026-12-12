<<<<<<< HEAD
# === INICIO: DATOS CENTRALIZADOS DEL NEGOCIO ===
# Acá ponemos una sola vez el nombre, subtítulo y logo del taller
# para que la ventana principal y los PDFs salgan iguales.
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# --- INICIO: MARCA Y RUTA DEL LOGO ---
NOMBRE_NEGOCIO = "MI CARPINTERÍA"
SUBTITULO_NEGOCIO = "Carpintería y amoblamientos"
# Si no ponés imagen todavía o cambia de nombre, el código igual sigue sin romperse
RUTA_LOGO_NEGOCIO = BASE_DIR / "assets" / "logo_negocio.png"
# --- FIN: MARCA Y RUTA DEL LOGO ---
# === FIN: DATOS CENTRALIZADOS DEL NEGOCIO ===
=======
from pathlib import Path

NOMBRE_NEGOCIO = "MI CARPINTERÍA"
SUBTITULO_NEGOCIO = "Carpintería y amoblamientos"
BASE_DIR = Path(__file__).resolve().parent
RUTA_LOGO_NEGOCIO = BASE_DIR / "assets" / "logo_negocio.png"
>>>>>>> d1fa3e23796a4948daa7a07b0d35914213413188
