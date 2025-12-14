import random
from datetime import datetime, timedelta
from faker import Faker
from decimal import Decimal

# Instalar faker si no lo tienes: pip install Faker
fake = Faker('es_ES')

# --- CONFIGURACIÓN ---
NUM_CLIENTES = 50
NUM_VENTAS = 200
# IDs de tus productos (del 1 al 15)
PRODUCT_IDS = list(range(1, 16))
PRECIOS_BASE = {
    1: 45000.00, 2: 55000.00, 3: 75000.00, 4: 120000.00, 5: 60000.00,
    6: 250000.00, 7: 180000.00, 8: 95000.00, 9: 50000.00, 10: 220000.00,
    11: 130000.00, 12: 110000.00, 13: 105000.00, 14: 155000.00, 15: 190000.00
}
TIPOS_PIEL = ["Oily", "Dry", "Combination", "Sensitive", "Normal"]


def generate_sql():
    sql_statements = []

    # 1. Generar SQL para CLIENTES
    sql_statements.append("-- INSERTANDO CLIENTES --")
    client_ids = []
    for i in range(1, NUM_CLIENTES + 1):
        nombre = fake.name().replace("'", "")  # Evitar errores de comillas
        email = f"cliente_{i}_{random.randint(100, 999)}@email.com"
        tipo_piel = random.choice(TIPOS_PIEL)

        # OJO: Usamos INSERT IGNORE para evitar errores si ejecutas esto varias veces
        sql = f"INSERT IGNORE INTO clientes (id, nombre, email, tipo_piel) VALUES ({i}, '{nombre}', '{email}', '{tipo_piel}');"
        sql_statements.append(sql)
        client_ids.append(i)

    # 2. Generar SQL para VENTAS
    sql_statements.append("\n-- INSERTANDO VENTAS --")
    for i in range(1, NUM_VENTAS + 1):
        cliente_id = random.choice(client_ids)
        producto_id = random.choice(PRODUCT_IDS)
        precio = PRECIOS_BASE.get(producto_id, 50000.00)

        # Fecha aleatoria en los últimos 3 meses
        dias_atras = random.randint(0, 90)
        segundos = random.randint(0, 86400)
        fecha = (datetime.now() - timedelta(days=dias_atras, seconds=segundos)).strftime("%Y-%m-%d %H:%M:%S")

        sql = f"INSERT INTO ventas (cliente_id, producto_id, cantidad, precio_unitario, fecha_venta) VALUES ({cliente_id}, {producto_id}, 1, {precio}, '{fecha}');"
        sql_statements.append(sql)

    return "\n".join(sql_statements)


if __name__ == "__main__":
    print("-" * 50)
    print("COPIA TODO EL TEXTO DE ABAJO Y PÉGALO EN PHPMYADMIN (PESTAÑA SQL)")
    print("-" * 50)
    print(generate_sql())
    print("-" * 50)
