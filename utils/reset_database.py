import mysql.connector
import random
from datetime import datetime, timedelta
from faker import Faker
from decimal import Decimal

fake = Faker('es_ES')

# --- CONFIGURACIÓN DE CONEXIÓN ---
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "skincare_db",
    "charset": "utf8mb4"
}

# --- DATOS FIJOS DEL INVENTARIO (IDs 1-15 Forzados) ---
PRODUCTOS_FIJOS = [
    (1, 'Limpiador Suave de Ácido Salicílico', 'CeraVe', 'Cleanser', 40, 45000.00),
    (2, 'Leche Limpiadora Hidratante', 'La Roche-Posay', 'Cleanser', 35, 55000.00),
    (3, 'Tónico de Agua de Rosas', 'Mario Badescu', 'Toner', 50, 75000.00),
    (4, 'Tónico Exfoliante de AHA/BHA', 'Paula\'s Choice', 'Toner', 20, 120000.00),
    (5, 'Sérum de Ácido Hialurónico Puro', 'The Ordinary', 'Serum', 25, 60000.00),
    (6, 'Sérum C-Firma Anti-Envejecimiento', 'Drunk Elephant', 'Serum', 15, 250000.00),
    (7, 'Sérum Calmante de Centella Asiática', 'Kiehl\'s', 'Serum', 30, 180000.00),
    (8, 'Crema Hidratante Ligera de Avena', 'First Aid Beauty', 'Moisturizer', 60, 95000.00),
    (9, 'Bálsamo Reparador Cicaplast B5', 'La Roche-Posay', 'Moisturizer', 65, 50000.00),
    (10, 'Crema Retinoide Antiarrugas', 'Verso', 'Moisturizer', 10, 220000.00),
    (11, 'Protector Solar Facial con Color FPS 50', 'ISDIN', 'Sunscreen', 75, 130000.00),
    (12, 'Gel Protector Oil-Free FPS 30', 'Heliocare', 'Sunscreen', 55, 110000.00),
    (13, 'Mascarilla de Arcilla Purificante', 'Origins', 'Toner', 22, 105000.00),
    (14, 'Exfoliante Enzimático de Calabaza', 'Peter Thomas Roth', 'Serum', 18, 155000.00),
    (15, 'Crema Iluminadora de Vitamina C', 'Dermalogica', 'Moisturizer', 28, 190000.00)
]


def reset_and_fill_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("1. 🧹 Limpiando base de datos...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        cursor.execute("TRUNCATE TABLE ventas;")
        cursor.execute("TRUNCATE TABLE clientes;")
        cursor.execute("TRUNCATE TABLE inventario;")  # ¡Esto reinicia los IDs de productos a 1!
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

        print("2. 🧴 Insertando Inventario (IDs 1-15 garantizados)...")
        sql_inv = "INSERT INTO inventario (id, nombre, marca, categoria, stock, precio) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.executemany(sql_inv, PRODUCTOS_FIJOS)

        print("3. 👤 Insertando 50 Clientes...")
        clientes_data = []
        for i in range(1, 51):
            nombre = fake.name()
            email = f"cliente_{i}_{random.randint(100, 999)}@email.com"
            tipo = random.choice(["Oily", "Dry", "Combination", "Sensitive", "Normal"])
            clientes_data.append((i, nombre, email, tipo))

        sql_cli = "INSERT INTO clientes (id, nombre, email, tipo_piel) VALUES (%s, %s, %s, %s)"
        cursor.executemany(sql_cli, clientes_data)

        print("4. 💸 Insertando 200 Ventas vinculadas correctamente...")
        ventas_data = []
        for _ in range(200):
            cliente_id = random.randint(1, 50)  # Coincide con los clientes creados

            # Elegimos un producto de la lista fija para sacar su precio real
            prod_info = random.choice(PRODUCTOS_FIJOS)
            prod_id = prod_info[0]  # El ID fijo (1-15)
            precio = prod_info[5]  # El precio real

            dias = random.randint(0, 60)
            fecha = (datetime.now() - timedelta(days=dias)).strftime("%Y-%m-%d %H:%M:%S")

            ventas_data.append((cliente_id, prod_id, 1, precio, fecha))

        sql_ven = "INSERT INTO ventas (cliente_id, producto_id, cantidad, precio_unitario, fecha_venta) VALUES (%s, %s, %s, %s, %s)"
        cursor.executemany(sql_ven, ventas_data)

        conn.commit()
        print("✅ ¡ÉXITO! Base de datos reiniciada y sincronizada.")
        print(f"- {cursor.rowcount} ventas insertadas.")
        print("- Ahora el CSV descargará todo correctamente.")

    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if conn.is_connected():
            cursor.close()
            conn.close()


if __name__ == "__main__":
    reset_and_fill_db()