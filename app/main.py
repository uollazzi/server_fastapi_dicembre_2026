# Punto di ingresso (Entry Point) del server: il file che lanciamo
from fastapi import FastAPI

app = FastAPI(title="La mia bellissima applicazione Jarvis")


@app.get("/")  # GET /
def home():
    return {"messaggio": "Il server funziona!"}
