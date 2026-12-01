import os
import re
from google import genai
from google.genai import types


def generar_resumen_articulo(titulo: str, contenido_html: str) -> str:
    """
    Recibe el título y el contenido HTML de un post y genera un resumen TL; DR
    usando Gemini.
    """
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        raise ValueError("No se encontró la variable de entorno GEMINI_API_KEY.")

    # Inicializamos el cliente oficial de Google GenAI
    client = genai.Client(api_key=api_key)

    # Limpiamos etiquetas HTML de CKEditor para enviar texto limpio y ahorrar tokens
    texto_limpio = re.sub(r'<[^>]*>', ' ', contenido_html)
    texto_limpio = re.sub(r'\s+', ' ', texto_limpio).strip()

    prompt = (
        f"Lee el siguiente artículo de mi blog sobre Inteligencia Artificial titulado '{titulo}'.\n"
        "Genera un resumen ejecutivo tipo 'TL;DR' (máximo 3 o 4 puntos clave en viñetas o un párrafo corto) "
        "en español, con un tono técnico pero claro y directo para desarrolladores.\n\n"
        f"Contenido del artículo:\n{texto_limpio[:15000]}"
    )

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.4,  # Temperatura baja para mantener precisión técnica y evitar inventos
        )
    )

    return response.text.strip()
