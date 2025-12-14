import csv
import random
from datetime import datetime, timedelta
from faker import Faker
from typing import List, Dict, Any
import io

# Asegúrate de tener Faker instalado: pip install Faker
fake = Faker('es_ES')

# --- CONFIGURACIÓN Y DATOS BASE ---
NUM_REGISTROS: int = 200
NUM_CLIENTES_UNICOS: int = 50

# IDs de productos y precios base usados en la simulación
PRODUCTOS: List[Dict[str, Any]] = [
    {"id": 1, "nombre": "Limpiador Facial de Agua", "precio": 15.50},
    {"id": 2, "nombre": "Tónico de Rosas y Aloe", "precio": 18.00},
    {"id": 3, "nombre": "Serum de Vitamina C Pura", "precio": 45.99},
    {"id": 4, "nombre": "Crema Hidratante Nocturna", "precio": 32.75},
    {"id": 5, "nombre": "Protector Solar F50 Mineral", "precio": 28.00},
    {"id": 6, "nombre": "Mascarilla de Arcilla Detox", "precio": 20.25},
    {"id": 7, "nombre": "Bálsamo Labial de Miel", "precio": 8.50},
    {"id": 8, "nombre": "Esencia de Ácido Hialurónico", "precio": 38.40},
    {"id": 9, "nombre": "Base de Maquillaje Glow", "precio": 25.00},
    {"id": 10, "nombre": "Contorno de Ojos Anti-edad", "precio": 55.00},
]


def generate_and_print_csv():
    """Genera 200 registros y los imprime en la consola en formato CSV."""

    # 1. Simular clientes únicos
    clientes_simulados = []
    for i in range(1, NUM_CLIENTES_UNICOS + 1):
        clientes_simulados.append({
            "id": i,
            "nombre": fake.name().replace(",", ""),
            "email": f"cliente_{i}@{fake.domain_name()}"
        })

    # 2. Generar datos de venta
    sales_data = []
    for i in range(NUM_REGISTROS):
        venta_id = i + 1
        cliente = random.choice(clientes_simulados)
        producto = random.choice(PRODUCTOS)

        random_days = random.randint(1, 30)
        random_seconds = random.randint(0, 86400)
        fecha_venta = (datetime.now() - timedelta(days=random_days) + timedelta(seconds=random_seconds)).strftime(
            "%Y-%m-%d %H:%M:%S")

        sales_data.append({
            "VentaID": venta_id,
            "NombreCliente": cliente["nombre"],
            "EmailCliente": cliente["email"],
            "NombreProducto": producto["nombre"],
            "Cantidad": 1,
            "PrecioUnitario": f"{producto['precio']:.2f}",  # Formateado a 2 decimales
            "FechaVenta": fecha_venta
        })

    # 3. Escribir y Imprimir el CSV
    fieldnames = ["VentaID", "NombreCliente", "EmailCliente", "NombreProducto", "Cantidad", "PrecioUnitario",
                  "FechaVenta"]

    # Usamos StringIO para simular la escritura en un archivo
    output = io.StringIO(newline='')
    # El delimitador es la COMA (,)
    writer = csv.DictWriter(output, fieldnames=fieldnames, delimiter=',')

    writer.writeheader()
    writer.writerows(sales_data)

    # Imprimir el contenido del CSV
    print("\n" + "=" * 50)
    print("COPIA EL TEXTO A CONTINUACIÓN (INCLUYENDO EL ENCABEZADO)")
    print("=" * 50)
    print(output.getvalue())
    print("=" * 50)


if __name__ == '__main__':
    generate_and_print_csv()