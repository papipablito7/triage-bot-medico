from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, timezone

# 1. Conexión a SQLite (MVP). 
# El día de mañana, cambiaremos esta string por "postgresql://usuario:password@host/db" y listo.
SQLALCHEMY_DATABASE_URL = "sqlite:///./triage.db"

# connect_args={"check_same_thread": False} es necesario solo para SQLite en FastAPI
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Sesión de la base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. Definición de la Tabla de Pacientes
class Patient(Base):
    __tablename__ = "patients"

    # ID Interno Seudonimizado: Este número es lo ÚNICO que identificará al paciente ante el LLM.
    id = Column(Integer, primary_key=True, index=True)
    
    # Arquitectura Multi-tenant: Para separar los pacientes del "Dentista A" de los del "Fisio B"
    clinic_id = Column(String, index=True) 
    
    # Datos Sensibles (RGPD): NUNCA se enviarán a OpenAI. Se usan solo para enviar el WhatsApp inicial.
    name = Column(String)
    phone = Column(String)
    
    # Contexto Médico
    treatment = Column(String)
    
    # Control de Ciclo de Vida: Vital para la función que borrará los datos a los 7 días.
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    #Control para no hacer Spam
    message_sent = Column(Boolean, default=False)

# 3. Instrucción para crear las tablas si no existen
Base.metadata.create_all(bind=engine)