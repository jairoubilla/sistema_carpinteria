# === INICIO: MODELO CLIENTE ===
# Representa a un cliente del taller con sus datos básicos y cuántas veces
# nos pidió presupuesto para tener un registro rápido.
class Cliente:
    # --- INICIO: CONSTRUCTOR ---
    def __init__(self, nombre_ingresado, telefono_ingresado):
        # Guardamos nombre y teléfono tal como entran; el contador arranca en 0
        self.nombre = nombre_ingresado
        self.telefono = telefono_ingresado
        self.presupuestos_pedidos = 0
    # --- FIN: CONSTRUCTOR ---

    # --- INICIO: CONTADOR DE PRESUPUESTOS ---
    def registrar_presupuesto(self):
        # Suma uno cada vez que el cliente pide un presupuesto nuevo
        self.presupuestos_pedidos += 1
    # --- FIN: CONTADOR DE PRESUPUESTOS ---
# === FIN: MODELO CLIENTE ===