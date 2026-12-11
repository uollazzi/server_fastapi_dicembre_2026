"""
Schemi Pydantic = forma dei dati JSON che entrano ed escono dalle API.

Attenzione a non confonderli con i modelli:
- models.py  -> come i dati sono salvati nel DATABASE
- schemas.py -> come i dati viaggiano nelle RICHIESTE/RISPOSTE HTTP
"""

from datetime import datetime
from pydantic import BaseModel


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
    token_totali: int
