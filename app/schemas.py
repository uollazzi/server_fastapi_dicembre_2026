"""
Schemi Pydantic = forma dei dati JSON che entrano ed escono dalle API.

Attenzione a non confonderli con i modelli:
- models.py  -> come i dati sono salvati nel DATABASE
- schemas.py -> come i dati viaggiano nelle RICHIESTE/RISPOSTE HTTP
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class RichiestaLLMRequest(BaseModel):
    """Quello che il client invia nel body di POST /richieste"""

    prompt: str
    modello: str


class RichiestaLLMResponse(BaseModel):
    """Quello che il server restituisce: la richiesta salvata sul DB."""

    id: int
    data: datetime
    utente_id: int
    modello: str
    prompt: str
    risposta: str
    token_input: int
    token_output: int
    token_total: int


class RispostaAgente(BaseModel):
    """Quello che restituisce l'agente: il testo finale e i token usati in TUTTO il ciclo."""
    testo: str
    token_input: int
    token_output: int
    token_total: int



# ---------- Utenti e login ----------


class UtenteCreate(BaseModel):
    """Quello che il client invia con POST /register."""

    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)


class UtenteRead(BaseModel):
    """Quello che il server restituisce: MAI la password, nemmeno l'hash."""

    id: int
    username: str

    model_config = ConfigDict(from_attributes=True)


class Login(BaseModel):
    """Quello che il client invia con POST /login.
    Niente regole di lunghezza qui: al login controlliamo solo se username e password sono giusti.
    """

    username: str
    password: str


class Token(BaseModel):
    """Risposta di POST /login. Nomi dei campi presi dallo standard OAuth2."""

    access_token: str
    token_type: str
