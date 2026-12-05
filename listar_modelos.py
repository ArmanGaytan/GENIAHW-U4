import os
from dotenv import load_dotenv
from google import genai

# Cargar las variables de entorno
load_dotenv()

# Obtener la credencial de Gemini
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("No se encontro GOOGLE_API_KEY")

# Inicializar el cliente de Google Gemini
client = genai.Client(api_key=api_key)

print("=" * 60)
print("GENIAHW-U4 - Modelos Gemini disponibles")
print("=" * 60)

contador = 0

for model in client.models.list():
    acciones = model.supported_actions or []

    if "generateContent" in acciones:
        print(model.name)
        contador += 1

print("=" * 60)
print(f"Total de modelos disponibles: {contador}")
print("Consulta finalizada correctamente")
