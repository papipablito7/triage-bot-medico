from fastapi import FastAPI

# Inicializamos la aplicación
app = FastAPI(title="Bot Médico de Triaje B2B")

# Creamos nuestro primer endpoint (la ruta raíz)
@app.get("/")
def read_root():
    return {"status": "Hola Mundo, Bot Médico encendido"}