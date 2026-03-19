from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import database
import schemas

app = FastAPI(title="Bot Médico de Triaje B2B")

# Dependencia: Esto abre la base de datos cuando llega una petición y la cierra al terminar.
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"status": "Hola Mundo, Bot Médico encendido"}

# NUEVO ENDPOINT: Para registrar pacientes
@app.post("/patients/")
def create_patient(patient: schemas.PatientCreate, db: Session = Depends(get_db)):
    
    # 1. Transformamos los datos validados al formato de la Base de Datos
    db_patient = database.Patient(
        clinic_id=patient.clinic_id,
        name=patient.name,
        phone=patient.phone,
        treatment=patient.treatment
    )
    
    # 2. Guardamos en la base de datos
    db.add(db_patient)
    db.commit()
    db.refresh(db_patient) # Refrescamos para obtener el ID generado
    
    # 3. Devolvemos el ID interno (el que usaremos con el LLM para seudonimizar)
    return {"message": "Paciente registrado con éxito", "internal_id": db_patient.id}