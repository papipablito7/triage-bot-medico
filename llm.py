import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Cargamos las variables de entorno
load_dotenv()

# Inicializamos el cliente moderno de Gemini
# Automáticamente buscará la variable GEMINI_API_KEY en tu archivo .env
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def evaluate_patient_response(treatment: str, patient_message: str) -> str:
    """
    Envía la respuesta del paciente a Gemini y devuelve 'GREEN' o 'RED'.
    Cumplimiento RGPD: Seudonimización total.
    """
    
    system_prompt = f"""
    Eres un asistente médico experto en triaje post-tratamiento clínico.
    Tu único objetivo es evaluar el estado de recuperación del paciente 48 horas después de su intervención y clasificar su respuesta.
    
    CONTEXTO DEL PACIENTE:
    - Tratamiento realizado: '{treatment}'
    
    REGLAS CLÍNICAS DE CLASIFICACIÓN:

    🔴 CÓDIGO 'RED' (Alerta / Derivación al Médico):
    - El paciente reporta dolor intenso que NO cede o empeora a pesar de la medicación.
    - Presencia de sangrado activo, abundante o que no se detiene.
    - Signos claros de infección: fiebre, pus, calor extremo en la zona, mal olor.
    - Hinchazón o inflamación DESPROPORCIONADA, repentina, o que dificulte la respiración/deglución.
    - El paciente hace una consulta médica directa (ej. "¿puedo tomar ibuprofeno?", "¿qué me pongo?"). NUNCA diagnostiques ni recetes; ante una duda médica del paciente, clasifícalo como RED para que lo lea un humano.
    - Cualquier síntoma grave no esperado para el tratamiento '{treatment}'.

    🟢 CÓDIGO 'GREEN' (Evolución Favorable y Esperada):
    - El paciente indica estar bien, genial o sin problemas.
    - Reporta molestias leves o dolor controlable que es NORMAL tras el tratamiento '{treatment}' y cede con la medicación.
    - Reporta hinchazón, inflamación o hematomas LEVES que son completamente NORMALES y esperables para el tratamiento '{treatment}' (ej. cara un poco hinchada tras extraer una muela, rojez leve tras láser).
    - Expresa que la evolución es la esperada sin hacer preguntas médicas.

    FORMATO DE RESPUESTA ESTRICTO:
    Responde ÚNICA Y EXCLUSIVAMENTE con la palabra GREEN o la palabra RED. Sin signos de puntuación adicionales.
    """

    try:
        # Llamada a la API
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=patient_message,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.0, # Cero creatividad, 100% precisión
            )
        )
        
        result = response.text.strip().upper()
        
        # Filtro de seguridad
        if "GREEN" in result:
            return "GREEN"
        elif "RED" in result:
            return "RED"
        else:
            print(f"⚠️ Alerta: Respuesta inesperada de Gemini: {result}")
            return "RED" # Ante la duda, código rojo.

    except Exception as e:
        print(f"❌ Error conectando con Gemini: {e}")
        return "RED"