# Punto di ingresso (Entry Point) del server: il file che lanciamo
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy.orm import Session
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.llm import chiedi_al_modello
from app import schemas, models
from app.auth import (
    get_utente_dummy,
    calcola_hash,
    verifica_password,
    crea_token,
    get_utente_corrente,
)
from app.database import get_db
from app.utils import convert_richiesta_db_to_richiesta_json
from app.agente import chiedi_all_agente
from sqlalchemy import select

app = FastAPI(title="La mia bellissima applicazione Jarvis")

# CORS: permette a pagine web aperte su ALTRI indirizzi (es. un frontend su http://localhost:5173)
# di chiamare queste API dal browser. "*" = qualsiasi origine: comodo in classe, da restringere in produzione.
# allow_credentials resta False (default): il token viaggia nell'header Authorization, non nei cookie,
# e i browser non accettano "*" insieme ai cookie.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],  # serve anche per l'header Authorization del JWT
)

utente_attuale = get_utente_corrente


@app.get("/")  # GET /
def home():
    return {"messaggio": "Il server funziona!"}


@app.post("/register", response_model=schemas.UtenteRead, status_code=201)
def register(dati: schemas.UtenteCreate, db: Session = Depends(get_db)):
    # Lo username deve essere libero
    query = select(models.Utente).where(models.Utente.username == dati.username)
    if db.scalars(query).first() is not None:
        raise HTTPException(status_code=400, detail="Username già registrato")

    # Oggetto vuoto + colonne assegnate una per una: VS Code suggerisce i nomi delle colonne
    utente = models.Utente()
    utente.username = dati.username
    utente.password_hash = calcola_hash(
        dati.password
    )  # salviamo l'hash, non la password
    db.add(utente)
    db.commit()
    db.refresh(utente)
    return utente


@app.post("/login", response_model=schemas.Token)
def login(dati: schemas.Login, db: Session = Depends(get_db)):
    query = select(models.Utente).where(models.Utente.username == dati.username)
    utente = db.scalars(query).first()

    # Stesso messaggio in entrambi i casi: non diciamo se esiste lo username
    if utente is None or not verifica_password(dati.password, utente.password_hash):
        raise HTTPException(status_code=401, detail="Username o password errati")

    return schemas.Token(access_token=crea_token(utente.username), token_type="bearer")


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
    risposta_json_client = convert_richiesta_db_to_richiesta_json(richiesta)

    return risposta_json_client


@app.get("/richieste", response_model=list[schemas.RichiestaLLMResponse])
def elenco_richieste(
    db: Session = Depends(get_db), utente: models.Utente = Depends(utente_attuale)
):

    # SELECT * FROM richieste_llm WHERE utente_id = 1
    query = select(models.RichiestaLLM).where(
        models.RichiestaLLM.utente_id == utente.id
    )
    richieste = db.scalars(query).all()

    return [
        convert_richiesta_db_to_richiesta_json(r) for r in richieste
    ]  # list comprehension


@app.post("/agente", response_model=schemas.RichiestaLLMResponse)
def chiedi_agente(
    dati: schemas.RichiestaLLMRequest,
    db: Session = Depends(get_db),
    utente: models.Utente = Depends(utente_attuale),
):
    # recuperiamo la storia dal DB, gli ultimi 10 messagi in ordine cronologico
    query = (
        select(models.RichiestaLLM)
        .where(models.RichiestaLLM.utente_id == utente.id)
        .order_by(models.RichiestaLLM.data.desc())
        .limit(10)
    )
    ultimi = db.scalars(query).all()
    storia = list(reversed(ultimi))

    try:
        risposta = chiedi_all_agente(dati.prompt, dati.modello, storia)
    except Exception as errore:
        raise HTTPException(status_code=502, detail=f"Errore dall'LLM: {errore}")

    # salvataggio sul DB
    richiesta = models.RichiestaLLM()
    richiesta.utente_id = utente.id
    richiesta.modello = dati.modello
    richiesta.prompt = dati.prompt
    richiesta.risposta = risposta.testo
    richiesta.token_input = risposta.token_input
    richiesta.token_output = risposta.token_output
    richiesta.token_total = risposta.token_total

    db.add(richiesta)  # prepara l'INSERT
    db.commit()  # esegue INSERT sul DB
    db.refresh(richiesta)  # ricarica richisesta coi dati calcolati dal DB (id, data)

    return convert_richiesta_db_to_richiesta_json(richiesta)

