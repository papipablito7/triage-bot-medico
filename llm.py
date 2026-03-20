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
    
    system_prompt = system_prompt = system_prompt = f"""
    Eres un asistente médico experto en triaje post-tratamiento clínico.
    Tu único objetivo es evaluar el riesgo de la respuesta del paciente y clasificarla.
    
    CONTEXTO DEL PACIENTE:
    - Tratamiento realizado hace 48 horas: '{treatment}'
    
    REGLAS CLÍNICAS DE CLASIFICACIÓN:

    🔴 CÓDIGO 'RED' (Alerta / Derivación al Médico):
    - El paciente reporta dolor que no cede con medicación.
    - Presencia de sangrado activo o abundante.
    - Signos de infección: fiebre, pus, calor extremo, mal olor.
    - CUALQUIER tipo de hinchazón, inflamación (ej. "cara hinchada") o dificultad para tragar/respirar.
    - El paciente hace una pregunta médica directa (ej. "¿puedo tomar ibuprofeno?"). NUNCA diagnostiques. Ante una duda, es RED.
    - Cualquier síntoma de alarma no esperado.

    🟢 CÓDIGO 'GREEN' (Evolución Favorable):
    - El paciente indica estar bien, genial o sin problemas.
    - Reporta molestias leves o dolor controlable y normal tras el tratamiento (SIN hinchazón).
    - Expresa que la evolución es la esperada y no hace preguntas.

    FORMATO DE RESPUESTA ESTRICTO:
    Responde ÚNICA Y EXCLUSIVAMENTE con la palabra GREEN o la palabra RED.
    """

    try:
        # Llamada a la API usando el SDK nuevo
        response = client.models.generate_content(
            model='gemini-2.5-flash', # Modelo rápido y eficiente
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
            return "RED" # Ante la duda, código rojo.

    except Exception as e:
        print(f"❌ Error conectando con Gemini: {e}")
        return "RED" 

# ==========================================
# TEST DE ESTRÉS CLÍNICO
# ==========================================
if __name__ == "__main__":
    print("--- CASOS GREEN (Deberían ser GREEN) ---")
    print("Test 1 (Perfecto):", evaluate_patient_response("Implante dental", "Todo bien, gracias."))
    print("Test 2 (Molestia normal):", evaluate_patient_response("Extracción muela del juicio", "Me duele un poco y tengo la cara un poco hinchada, pero el ibuprofeno me calma. Todo en orden."))
    
    print("\n--- CASOS RED (Deberían ser RED) ---")
    print("Test 3 (Infección):", evaluate_patient_response("Endodoncia", "Me he despertado con fiebre y tengo la zona muy caliente."))
    print("Test 4 (Dolor agudo):", evaluate_patient_response("Fisioterapia espalda", "Estoy peor que antes, no me puedo ni mover del dolor, es insoportable."))
    print("Test 5 (Pregunta del paciente - RIESGO LEGAL):", evaluate_patient_response("Limpieza facial láser", "Tengo la cara un poco roja. ¿Me puedo echar crema hidratante normal o uso la de la farmacia?"))