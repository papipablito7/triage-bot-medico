import os
from fastapi import FastAPI, Depends, Request, Response, Query, Body
from fastapi.middleware.cors import CORSMiddleware # NUEVO: Importamos el portero CORS
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv 
import database
import schemas
import tasks
import llm
import whatsapp
from datetime import datetime, timedelta

# Cargamos las variables del archivo .env
load_dotenv()
WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")

# 1. Configuramos el Motor de Tiempo (APScheduler)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Esto se ejecuta AL ENCENDER el servidor
    scheduler = BackgroundScheduler()
    # Le decimos que ejecute la tarea CADA MINUTO
    scheduler.add_job(tasks.check_patients_and_send_messages, 'interval', minutes=1)
    scheduler.start()
    print("⏰ Motor de tiempo APScheduler INICIADO.")
    
    yield # Aquí la aplicación se queda funcionando recibiendo peticiones
    
    # Esto se ejecuta AL APAGAR el servidor
    scheduler.shutdown()
    print("⏰ Motor de tiempo APScheduler APAGADO.")

# Pasamos el lifespan a FastAPI
app = FastAPI(title="Bot Médico de Triaje B2B", lifespan=lifespan)

# ==========================================
# NUEVO: ABRIMOS LAS PUERTAS (CORS) AL DASHBOARD
# ==========================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite que cualquier web (Localhost o Vercel) envíe datos
    allow_credentials=True,
    allow_methods=["*"], # Permite métodos POST, GET, etc.
    allow_headers=["*"],
)
# ==========================================

# ==========================================
# ROBOT BARREDOR (CUMPLIMIENTO RGPD - 7 DÍAS)
# ==========================================
def delete_old_patients():
    """Busca y destruye pacientes con más de 7 días de antigüedad"""
    db = database.SessionLocal()
    try:
        limit_date = datetime.utcnow() - timedelta(days=7)
        # Ejecuta el borrado en PostgreSQL
        deleted_count = db.query(database.Patient).filter(database.Patient.created_at < limit_date).delete()
        db.commit()
        print(f"🧹 [RGPD] Limpieza completada: {deleted_count} expedientes antiguos eliminados permanentemente.")
    except Exception as e:
        print(f"❌ Error en limpieza RGPD: {e}")
    finally:
        db.close()

# Al encender el servidor, arranca el reloj del robot
@app.on_event("startup")
def start_scheduler():
    scheduler = BackgroundScheduler()
    # Se ejecuta todos los días a las 03:00 AM (hora de poca carga en servidores)
    scheduler.add_job(delete_old_patients, 'cron', hour=3, minute=0)
    scheduler.start()
    print("🛡️ Escudo RGPD activado: Borrado automático a las 03:00 AM.")
# ==========================================

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"status": "Hola Mundo, Bot Médico encendido"}

@app.post("/patients/")
def create_patient(patient: schemas.PatientCreate, db: Session = Depends(get_db)):
    db_patient = database.Patient(
        clinic_id=patient.clinic_id,
        name=patient.name,
        phone=patient.phone,
        treatment=patient.treatment
    )
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient)
    return {"message": "Paciente registrado con éxito", "internal_id": db_patient.id}

# ==========================================
# WEBHOOK DE WHATSAPP
# ==========================================

# 1. Endpoint de Verificación (Meta lo llama una vez al configurar)
@app.get("/webhook")
def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token")
):
    if hub_mode == "subscribe" and hub_verify_token == WHATSAPP_VERIFY_TOKEN:
        print("✅ Webhook verificado por Meta correctamente.")
        # Meta exige que devolvamos el challenge en texto plano
        return Response(content=hub_challenge, media_type="text/plain")
    return {"error": "Token de verificación inválido"}

# 2. Endpoint de Recepción (Meta lo llama cada vez que un paciente escribe)
@app.post("/webhook")
async def receive_whatsapp_message(payload: dict = Body(...), db: Session = Depends(get_db)):
    body = payload # Capturamos el JSON directamente del Body
    
    try:
        # Navegamos por el JSON infernal de Meta para sacar el mensaje de texto
        if body.get("entry") and body["entry"][0].get("changes") and body["entry"][0]["changes"][0].get("value"):
            value = body["entry"][0]["changes"][0]["value"]
            
            if "messages" in value:
                msg = value["messages"][0]
                
                if msg.get("type") == "text":
                    patient_phone = msg["from"]
                    patient_text = msg["text"]["body"]
                    
                    print(f"\n📥 [WHATSAPP RECIBIDO] Teléfono: {patient_phone} | Mensaje: {patient_text}")
                    
                    # Buscamos al paciente en la BD usando su teléfono
                    patient = db.query(database.Patient).filter(database.Patient.phone == patient_phone).first()
                    
                    if patient:
                        print(f"🧠 Evaluando con Gemini. Tratamiento: {patient.treatment}...")
                        triage_result = llm.evaluate_patient_response(patient.treatment, patient_text)
                        
                        print(f"📊 RESULTADO DEL TRIAJE: {triage_result}")
                        
                        if triage_result == "GREEN":
                            print("🟢 ACCIÓN: Código Verde. Pidiendo reseña...")
                            mensaje_verde = "¡Nos alegra mucho saber que estás bien! 😊 Si tienes un minuto, nos ayudaría muchísimo que dejaras una reseña sobre tu experiencia en la clínica: https://g.page/r/tu-link-de-google"
                            whatsapp.send_text_message(patient_phone, mensaje_verde)
                            
                        else:
                            print("🔴 ACCIÓN: Código Rojo. Avisando al paciente y simulando alerta al médico...")
                            mensaje_rojo = "Entiendo lo que me comentas. 👩‍⚕️ Acabo de derivar tu mensaje al equipo médico para que lo revisen inmediatamente. Se pondrán en contacto contigo lo antes posible."
                            whatsapp.send_text_message(patient_phone, mensaje_rojo)
                            
                            # Aquí, en el futuro, pondremos el teléfono del MÉDICO para que le llegue la alerta a él.
                            # Ej: whatsapp.send_text_message("34600X_TELEFONO_MEDICO", f"🚨 ALERTA ROJA: El paciente {patient.name} reporta complicaciones tras {patient.treatment}.")
                            
                    else:
                        print("⚠️ Paciente no encontrado en la base de datos.")
        return {"status": "ok"} # Siempre devolver 200 OK rápido a Meta

    except Exception as e:
        print(f"❌ Error procesando webhook: {e}")
        return {"status": "error"}
