import os
import datetime
from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# 1. Conexión segura a Neon (PostgreSQL)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

# Eliminamos la restricción 'check_same_thread' que era solo para SQLite
engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. El Modelo del Paciente (Actualizado para RGPD)
class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    clinic_id = Column(String, index=True)
    name = Column(String)
    phone = Column(String, unique=True, index=True)
    treatment = Column(String)
    
    # NUEVO: Fecha de registro automática para saber cuándo borrarlos
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

# 3. Crear las tablas en Neon si no existen
Base.metadata.create_all(bind=engine)