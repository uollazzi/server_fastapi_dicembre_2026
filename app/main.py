# Punto di ingresso (Entry Point) del server: il file che lanciamo
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy.orm import Session
from fastapi import FastAPI, HTTPException, Depends
from app.llm import chiedi_al_modello
from app import schemas, models
from app.auth import get_utente_dummy
from app.database import get_db

app = FastAPI(title="La mia bellissima applicazione Jarvis")

utente_attuale = get_utente_dummy


@app.get("/")  # GET /
def home():
    return {"messaggio": "Il server funziona!"}


@app.post("/richieste", response_model=schemas.RichiestaLLMResponse)
def crea_richiesta(
    dati: schemas.RichiestaLLMRequest,
    db: Session = Depends(get_db),
    utente: models.Utente = Depends(utente_attuale),
):
    # chiamo AI Gateway
    try:
        response = chiedi_al_modello(dati.prompt, dati.modello)
    except Exception as errore:
        raise HTTPException(status_code=502, detail=f"Errore dall'LLM: {errore}")

    usage = response.usage

    # salvataggio su DB
    richiesta = models.RichiestaLLM()
    richiesta.utente_id = utente.id
    richiesta.modello = dati.modello
    richiesta.prompt = dati.prompt
    richiesta.risposta = response.choices[0].message.content or ""
    richiesta.token_input = usage.prompt_tokens if usage else 0
    richiesta.token_output = usage.completion_tokens if usage else 0
    richiesta.token_total = usage.total_tokens if usage else 0

    db.add(richiesta)  # prepara l'INSERT
    db.commit()  # esegue INSERT sul DB
    db.refresh(richiesta)  # ricarica richisesta coi dati calcolati dal DB (id, data)

    # prepare risposta per il client
    risposta_json_client = schemas.RichiestaLLMResponse(
        id=richiesta.id,
        data=richiesta.data,
        utente_id=richiesta.utente_id,
        modello=richiesta.modello,
        prompt=richiesta.prompt,
        risposta=richiesta.risposta,
        token_input=richiesta.token_input,
        token_output=richiesta.token_output,
        token_totali=richiesta.token_total,
    )

    return risposta_json_client
