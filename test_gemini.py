import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langsmith import traceable, Client

# Cargar configuracion
load_dotenv()

@traceable(
    name="GENIAHW-U4 - Primera prueba Gemini",
    tags=["GENIAHW-U4", "E02", "conexion"]
)
def probar_modelo():

    modelo = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL"),
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.2,
        max_retries=0
    )

    pregunta = (
        "Explica brevemente que es un sistema de "
        "control tipo 1 y proporciona un ejemplo "
        "de una funcion de transferencia."
    )

    respuesta = modelo.invoke(pregunta)

    return respuesta.content


print("=" * 60)
print("GENIAHW-U4 - Prueba de Gemini y LangSmith")
print("=" * 60)

print("Modelo:", os.getenv("GEMINI_MODEL"))
print("Proyecto:", os.getenv("LANGSMITH_PROJECT"))

print("\nRespuesta del modelo:\n")

resultado = probar_modelo()

print(resultado)

# Esperar el envio de las trazas pendientes
Client().flush()

print("\n" + "=" * 60)
print("Prueba finalizada correctamente")
print("=" * 60)