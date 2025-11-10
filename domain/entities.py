# Definición de modelos de datos para SKIN AI
from pydantic import BaseModel, Field
from typing import List, Literal


Category = Literal["Cleanser", "Toner", "Serum", "Moisturizer", "Sunscreen", "Makeup Base"]
SkinType = Literal["Oily", "Dry", "Combination", "Sensitive", "Normal"]
Concern = Literal["Acne", "Anti-Aging", "Hydration", "Brightening", "Redness"]

class Product(BaseModel):
    id: int
    name: str = Field(description="Nombre comercial del producto.")
    brand: str
    category: Category = Field(description="Categoría del producto (ej. Serum, Cleanser).")
    stock: int = Field(description="Cantidad de unidades en inventario.")
    price: float = Field(description="Precio unitario del producto.")
    skin_type_match: List[SkinType] = Field(description="Tipos de piel para los que está recomendado.")
    main_ingredients: List[str] = Field(description="Ingredientes activos principales del producto.")
    description: str

class RoutineRecommendation(BaseModel):
    skin_type: SkinType
    primary_concern: Concern
    morning_routine: List[Product] = Field(description="Lista de productos del inventario recomendados para la mañana.")
    night_routine: List[Product] = Field(description="Lista de productos del inventario recomendados para la noche.")
    justification: str = Field(description="Explicación de por qué se eligió esta rutina para el usuario.")