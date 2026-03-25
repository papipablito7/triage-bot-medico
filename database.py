import os
import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean # <-- Añadido Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Conexión segura a Neon (PostgreSQL)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True, pool_recycle=300)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# El Modelo del Paciente (Actualizado y corregido)
class Patient(Base):
    __tablename__ = "patients_v2" # <-- TRUCO: Cambiamos el nombre para forzar una tabla limpia
    
    id = Column(Integer, primary_key=True, index=True)
    clinic_id = Column(String, index=True)
    name = Column(String)
    phone = Column(String, unique=True, index=True)
    treatment = Column(String)
    
    message_sent = Column(Boolean, default=False) # <-- LA ARTERIA RECUPERADA
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

# Crear las tablas en Neon si no existen
Base.metadata.create_all(bind=engine)