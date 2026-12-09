# Punto di ingresso (Entry Point) del server: il file che lanciamo
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="La mia bellissima applicazione Jarvis")


@app.get("/")  # GET /
def home():
    return {"messaggio": "Il server funziona!"}
