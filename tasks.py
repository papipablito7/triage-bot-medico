from datetime import datetime, timedelta, timezone
import database
import whatsapp # <-- NUEVO: Importamos tu módulo de WhatsApp

def check_patients_and_send_messages():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] ⚙️ Motor de tiempo: Revisando pacientes...")
    db = database.SessionLocal()
    
    try:
        # Lo dejamos en 1 minuto para que puedas probarlo AHORA MISMO. 
        # Antes de entregarlo a una clínica, cambia 'minutes=1' por 'hours=48'.
        time_threshold = datetime.now(timezone.utc) - timedelta(minutes=1) 
        
        # Buscamos pacientes que ya pasaron la barrera de tiempo Y no han recibido el mensaje
        patients_to_contact = db.query(database.Patient).filter(
            database.Patient.created_at <= time_threshold,
            database.Patient.message_sent == False
        ).all()

        if not patients_to_contact:
            print("   -> No hay pacientes pendientes de contactar.")

        for patient in patients_to_contact:
            print(f"   🚀 [WHATSAPP REAL] Disparando mensaje de triaje a: {patient.name} ({patient.phone})")
            
            # 1. Redactamos el mensaje automático de seguimiento (Triaje)
            mensaje_seguimiento = f"Hola {patient.name}, soy el asistente virtual de la clínica. Han pasado un par de días desde tu {patient.treatment}. ¿Qué tal te encuentras hoy? ¿Todo bien o notas alguna molestia?"
            
            # 2. Enviamos el mensaje de verdad a través de la API de Meta
            whatsapp.send_text_message(patient.phone, mensaje_seguimiento)
            
            # 3. Marcamos como enviado para que el robot lo ignore en el futuro
            patient.message_sent = True
            db.commit()
            
    except Exception as e:
        print(f"❌ Error en el motor de tiempo: {e}")
        db.rollback() # Si hay un fallo, cancelamos la operación por seguridad
    finally:
        db.close()