from datetime import datetime, timedelta, timezone
import database

def check_patients_and_send_messages():
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] ⚙️ Motor de tiempo: Revisando pacientes...")
    db = database.SessionLocal()
    
    try:
        # TRUCO DE CTO PARA PRUEBAS: 
        # En producción pondremos 'hours=48'. 
        # Para probarlo hoy sin esperar dos días, lo ponemos en 'minutes=1'.
        time_threshold = datetime.now(timezone.utc) - timedelta(minutes=1) 
        
        # Buscamos pacientes que ya pasaron la barrera de tiempo Y no han recibido el mensaje
        patients_to_contact = db.query(database.Patient).filter(
            database.Patient.created_at <= time_threshold,
            database.Patient.message_sent == False
        ).all()

        if not patients_to_contact:
            print("   -> No hay pacientes pendientes de contactar.")

        for patient in patients_to_contact:
            # Aquí es donde inyectaremos el Webhook de Meta (WhatsApp) en el futuro
            print(f"   🚀 [SIMULACIÓN WHATSAPP] Enviando mensaje a: {patient.name} (ID: {patient.id})")
            
            # Marcamos como enviado para no repetir en el siguiente ciclo
            patient.message_sent = True
            db.commit()
            
    finally:
        db.close()