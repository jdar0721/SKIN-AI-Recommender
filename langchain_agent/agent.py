import os
from dotenv import load_dotenv


from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


from domain.entities import RoutineRecommendation, SkinType, Concern
from persistence.inventory import Inventory


load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


class RecommenderAgent:


    def __init__(self):
        gemini_llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.1, temperature=0.1, # Baja temperatura para respuestas precisas
            api_key=GEMINI_API_KEY
        )
        self.llm = gemini_llm

        self.inventory = Inventory()
        self.inventory_data = self.inventory.get_all_products_for_ai()

        pydantic_schema = RoutineRecommendation
        self.parser = PydanticOutputParser(pydantic_object=pydantic_schema)

        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system",
                 "Eres un experto en skincare y un agente de inventario. Tu tarea es analizar los productos disponibles y el tipo de piel del usuario para generar una rutina recomendada estructurada en formato JSON. El inventario es extenso y está en español. Solo debes recomendar productos que estén **literalmente** en el inventario proporcionado. DEBES incluir obligatoriamente un `Cleanser` y un `Moisturizer` en ambas rutinas, y un `Sunscreen` en la rutina de mañana. El inventario disponible es el siguiente:\n\n{inventory_data}"),
                ("human",
                 "Genera una rutina de mañana y noche para una persona con tipo de piel: **{skin_type}** y su preocupación principal es: **{primary_concern}**. El formato de salida debe ser JSON y seguir rigurosamente el esquema: {format_instructions}"),
            ]
        )

        self.chain = self.prompt_template | self.llm | self.parser

    def recommend_routine(self, skin_type: str, concern: str) -> dict:
        """Ejecuta la cadena LangChain para obtener una recomendación de rutina."""
        try:
            recommendation = self.chain.invoke({
                "inventory_data": self.inventory_data,
                "skin_type": skin_type,
                "primary_concern": concern,
                "format_instructions": self.parser.get_format_instructions(),
            })
            return recommendation
        except Exception as e:
            return {"error": f"Error al generar la recomendación. Revisa la clave API de Gemini: {e}"}