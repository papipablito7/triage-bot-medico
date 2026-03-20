from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
import database
import schemas
import tasks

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