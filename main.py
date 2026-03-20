import os
from fastapi import FastAPI, Depends, Request, Response, Query
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv # NUEVO
import database
import schemas
import tasks

# Cargamos las variables del archivo .env
load_dotenv()
WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN")

# ... (Aquí mantienes intacto tu lifespan, tu get_db, tu GET / y tu POST /patients/) ...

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
async def receive_whatsapp_message(request: Request):
    # Capturamos el JSON crudo que nos envía WhatsApp
    body = await request.json()
    
    # Por ahora, solo lo imprimimos en la terminal para verlo
    print("\n📥 [NUEVO MENSAJE DE WHATSAPP]")
    print(body)
    
    # Siempre hay que devolver 200 OK rápido para que Meta sepa que lo recibimos
    return {"status": "ok"}