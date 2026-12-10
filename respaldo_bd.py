from datetime import datetime
import os
from pathlib import Path
import shutil
import subprocess

import database as db


def _buscar_pg_dump():
    en_path = shutil.which("pg_dump")
    if en_path:
        return en_path

    rutas_comunes = []
    base_pg = Path(r"C:\Program Files\PostgreSQL")
    if base_pg.exists():
        for exe in sorted(base_pg.glob(r"*\bin\pg_dump.exe"), reverse=True):
            rutas_comunes.append(exe)

    for ruta in rutas_comunes:
        if ruta.exists():
            return str(ruta)

    return None


def _obtener_datos_conexion():
    host = os.getenv("PGHOST", "localhost")
    puerto = str(os.getenv("PGPORT", "5432"))
    bd = os.getenv("PGDATABASE", "carpinteria")
    usuario = os.getenv("PGUSER", "postgres")
    clave = os.getenv("PGPASSWORD", "")

    # 1) Intentar leer la conexión real desde database.conectar_db()
    if hasattr(db, "conectar_db"):
        conn = None
        try:
            conn = db.conectar_db()
            info = getattr(conn, "info", None)
            if info:
                host = info.host or host
                puerto = str(info.port or puerto)
                bd = info.dbname or bd
                usuario = info.user or usuario
                clave = info.password or clave
        except Exception:
            pass
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass

    # 2) Sobrescribir si hay constantes explícitas en database.py
    for attr_host in ("DB_HOST", "HOST"):
        if hasattr(db, attr_host) and getattr(db, attr_host):
            host = str(getattr(db, attr_host))
            break
    for attr_port in ("DB_PORT", "PORT"):
        if hasattr(db, attr_port) and getattr(db, attr_port):
            puerto = str(getattr(db, attr_port))
            break
    for attr_db in ("DB_NAME", "DATABASE"):
        if hasattr(db, attr_db) and getattr(db, attr_db):
            bd = str(getattr(db, attr_db))
            break
    for attr_user in ("DB_USER", "USER"):
        if hasattr(db, attr_user) and getattr(db, attr_user):
            usuario = str(getattr(db, attr_user))
            break
    for attr_pass in ("DB_PASSWORD", "PASSWORD"):
        if hasattr(db, attr_pass) and getattr(db, attr_pass) is not None:
            clave = str(getattr(db, attr_pass))
            break

    return host, puerto, bd, usuario, clave


def crear_respaldo_sql(carpeta_destino=None):
    pg_dump_exe = _buscar_pg_dump()
    if not pg_dump_exe:
        raise FileNotFoundError(
            "No se encontró pg_dump.exe en C:\\Program Files\\PostgreSQL\\...\\bin."
        )

    base_dir = Path(__file__).resolve().parent
    destino = Path(carpeta_destino) if carpeta_destino else (base_dir / "respaldos")
    destino.mkdir(parents=True, exist_ok=True)

    host, puerto, bd, usuario, clave = _obtener_datos_conexion()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archivo_salida = destino / f"respaldo_{bd}_{timestamp}.sql"

    comando = [
        pg_dump_exe,
        "-h", host,
        "-p", puerto,
        "-U", usuario,
        "-w",  # Nunca quedarse esperando contraseña interactiva
        "-F", "p",
        "--encoding=UTF8",
        "-f", str(archivo_salida),
        bd,
    ]

    env = os.environ.copy()
    if clave:
        env["PGPASSWORD"] = clave

    try:
        resultado = subprocess.run(
            comando,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
    except subprocess.TimeoutExpired:
        if archivo_salida.exists():
            archivo_salida.unlink(missing_ok=True)
        raise TimeoutError(
            f"pg_dump tardó más de 15 segundos conectando a {host}:{puerto} (BD '{bd}'). Revisa red o firewall."
        )

    if resultado.returncode != 0:
        if archivo_salida.exists():
            archivo_salida.unlink(missing_ok=True)
        mensaje_err = (resultado.stderr or resultado.stdout or "Error desconocido en pg_dump").strip()
        raise RuntimeError(f"pg_dump falló ({host}:{puerto} / BD '{bd}'):\n{mensaje_err}")

    return str(archivo_salida)