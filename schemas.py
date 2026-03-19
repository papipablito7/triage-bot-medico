from pydantic import BaseModel

# Esto define la estructura exacta del JSON que esperamos recibir de la clínica
class PatientCreate(BaseModel):
    clinic_id: str
    name: str
    phone: str
    treatment: str