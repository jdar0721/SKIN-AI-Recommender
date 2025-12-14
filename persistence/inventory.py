import mysql.connector
from domain.entities import Product
from typing import List, Tuple
from decimal import Decimal
import io
import csv


class Inventory:
    """
    Gestiona la conexión con la base de datos MySQL (XAMPP)
    y toda la lógica de inventario, ventas, y CRUD.
    """

    def __init__(self):
        # 1. Conexión a la Base de Datos XAMPP
        try:
            # Usamos 'utf8mb4' para soporte completo de caracteres especiales
            self.db = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="skincare_db",
                charset='utf8mb4'
            )
            self.cursor = self.db.cursor(dictionary=True)
        except mysql.connector.Error as err:
            print(f"Error de conexión a MySQL: {err}")
            self.products = []
            self.db = None
            self.cursor = None
            return

        self.products = self._load_products_from_db()

    def get_all_sales_csv(self) -> bytes | None:
        """
        Consulta la tabla ventas y retorna los datos como CSV.
        """
        if not self.cursor:
            return None
        try:

            query = """
                SELECT 
                    v.id AS 'ID Venta',
                    c.nombre AS 'Cliente',
                    c.email AS 'Email',
                    i.nombre AS 'Producto',
                    v.cantidad AS 'Cant.',
                    v.precio_unitario AS 'Precio Unit.',
                    v.fecha_venta AS 'Fecha'
                FROM ventas v
                JOIN clientes c ON v.cliente_id = c.id
                JOIN inventario i ON v.producto_id = i.id
                ORDER BY v.fecha_venta DESC;
            """
            self.cursor.execute(query)
            data = self.cursor.fetchall()

            if not data:
                return None


            column_names = [i[0] for i in self.cursor.description]


            output = io.StringIO(newline='')
            writer = csv.writer(output, delimiter=';')  # Usamos punto y coma estándar


            writer.writerow(column_names)

            for row in data:
                processed_row = [str(val) for val in row.values()]
                writer.writerow(processed_row)

            return output.getvalue().encode('utf-8')

        except Exception as e:
            print(f"Error al exportar a CSV: {e}")
            return None


    def _load_products_from_db(self) -> List[Product]:

        if not self.cursor:
            return []

        query = "SELECT id, nombre, marca, categoria, stock, precio FROM inventario WHERE stock > 0"
        self.cursor.execute(query)
        db_data = self.cursor.fetchall()

        pydantic_products = []
        for row in db_data:
            pydantic_products.append(Product(
                id=row['id'],
                name=row['nombre'],
                brand=row['marca'],
                category=row['categoria'],
                stock=row['stock'],
                price=float(row['precio']),
                skin_type_match=["Oily", "Combination", "Normal", "Dry", "Sensitive"],
                main_ingredients=["Simulado desde DB"],
                description=f"{row['nombre']} - Cargado desde la DB"
            ))
        return pydantic_products

    def get_all_products_for_ai(self) -> str:
        """Devuelve el inventario como un string JSON formateado para el LLM."""
        if not self.products:
            return "[]"
        product_json_list = [p.model_dump_json() for p in self.products if p.stock > 0]
        return "\n---\n".join(product_json_list)

    def get_product_by_id(self, product_id: int) -> Product | None:
        return next((p for p in self.products if p.id == product_id), None)

    # --- MÉTODOS DE CLIENTE Y VENTA ---

    def get_last_sale_total(self, client_id: int) -> float:
        """Busca el total de la venta más reciente de un cliente."""
        if not self.cursor:
            return 0.0
        try:
            query = """
                SELECT SUM(precio_unitario) as last_total
                FROM ventas 
                WHERE cliente_id = %s
                ORDER BY fecha_venta DESC
                LIMIT 1
            """
            self.cursor.execute(query, (client_id,))
            result = self.cursor.fetchone()
            return float(result['last_total']) if result and result['last_total'] is not None else 0.0
        except Exception as e:
            print(f"Error al obtener última factura: {e}")
            return 0.0

    def register_client(self, name: str, email: str, skin_type: str) -> dict:
        """Registra un nuevo cliente, validando duplicados."""
        if not self.db:
            return {"error": "Conexión a la base de datos no disponible."}
        try:
            if self.login_client(email):
                return {"error": "Este correo electrónico ya está registrado. Por favor, inicie sesión."}

            query = "INSERT INTO clientes (nombre, email, tipo_piel) VALUES (%s, %s, %s)"
            self.cursor.execute(query, (name, email, skin_type))
            self.db.commit()
            client_id = self.cursor.lastrowid
            return {"id": client_id, "nombre": name}
        except mysql.connector.Error as err:
            if err.errno == 1062:
                return {"error": "Este correo electrónico ya está registrado."}
            self.db.rollback()
            return {"error": f"Error al registrar cliente: {err}"}
        except Exception as e:
            self.db.rollback()
            return {"error": f"Error inesperado al registrar: {e}"}

    def login_client(self, email: str) -> dict | None:
        """Busca un cliente por email."""
        if not self.cursor:
            return None
        try:
            query = "SELECT id, nombre FROM clientes WHERE email = %s"
            self.cursor.execute(query, (email,))
            client = self.cursor.fetchone()
            return client
        except Exception as e:
            print(f"Error en login_client: {e}")
            return None

    def process_sale(self, recommended_products: list[dict], client_id: int) -> Tuple[bool, int, float]:
        """Disminuye el stock en la base de datos y registra la venta."""
        if not self.db:
            return False, client_id, 0.0

        total_facturado = 0.0
        success = True

        try:
            for prod_data in recommended_products:
                product_id = prod_data.get('id')
                product_object = self.get_product_by_id(product_id)

                if not product_object or product_object.stock <= 0:
                    print(f"Advertencia: Producto ID {product_id} no encontrado o sin stock.")
                    success = False
                    continue

                precio_unitario = product_object.price
                # Manejo seguro de Decimales para MySQL
                precio_unitario_decimal = Decimal(str(precio_unitario)).quantize(Decimal('0.01'))

                # 1. Actualizar Stock
                update_query = "UPDATE inventario SET stock = stock - 1 WHERE id = %s AND stock > 0"
                self.cursor.execute(update_query, (product_id,))

                # 2. Registrar Venta
                sale_query = "INSERT INTO ventas (cliente_id, producto_id, cantidad, precio_unitario, fecha_venta) VALUES (%s, %s, 1, %s, NOW())"
                self.cursor.execute(sale_query, (client_id, product_id, precio_unitario_decimal))

                # 3. Sumar al total
                total_facturado += precio_unitario

            self.db.commit()
            self.products = self._load_products_from_db()
            return success, client_id, total_facturado

        except Exception as e:
            self.db.rollback()
            print(f"Error al procesar la venta en la DB: {e}")
            return False, client_id, 0.0

    @staticmethod
    def format_cop(value: float) -> str:
        """Formatea moneda estáticamente."""
        return f"${value:,.0f} COP"

    def crud_get_all_products(self) -> List[dict]:
        if not self.cursor: return []
        self.cursor.execute("SELECT id, nombre, marca, categoria, stock, precio FROM inventario")
        return self.cursor.fetchall()

    def crud_create_product(self, nombre, marca, categoria, stock, precio) -> bool:
        if not self.db: return False
        try:
            p_dec = Decimal(str(precio)).quantize(Decimal('0.01'))
            self.cursor.execute(
                "INSERT INTO inventario (nombre, marca, categoria, stock, precio) VALUES (%s, %s, %s, %s, %s)",
                (nombre, marca, categoria, stock, p_dec))
            self.db.commit()
            self.products = self._load_products_from_db()
            return True
        except:
            self.db.rollback(); return False

    def crud_update_product(self, pid, stock, precio) -> bool:
        if not self.db: return False
        try:
            p_dec = Decimal(str(precio)).quantize(Decimal('0.01'))
            self.cursor.execute("UPDATE inventario SET stock = %s, precio = %s WHERE id = %s", (stock, p_dec, pid))
            self.db.commit()
            self.products = self._load_products_from_db()
            return True
        except:
            self.db.rollback(); return False

    def crud_delete_product(self, pid) -> bool:
        if not self.db: return False
        try:
            self.cursor.execute("SELECT COUNT(*) as t FROM ventas WHERE producto_id = %s", (pid,))
            if self.cursor.fetchone()['t'] > 0: return False
            self.cursor.execute("DELETE FROM inventario WHERE id = %s", (pid,))
            self.db.commit()
            self.products = self._load_products_from_db()
            return True
        except:
            self.db.rollback(); return False