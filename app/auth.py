# Autenticazione JWT
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db

# Chiave segreta per FIRMARE i token: chi la conosce può creare token validi,
# quindi sta nel file .env e non nel codice.
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
DURATA_TOKEN_MINUTI = 30000000

# algoritmo hash della password
password_hash = PasswordHash.recommended()

# Dice a FastAPI: "il token arriva nell'header Authorization: Bearer ...".
# Se l'header manca, risponde da solo con errore 401.
# In /docs fa comparire il lucchetto e il pulsante "Authorize", dove si incolla il token.
bearer_scheme = HTTPBearer()


def calcola_hash(
    password: str,
) -> str:  # 7ed18a1212bf70f759a64c41cd26a0d83e7bc2889ae994748e7ead6cf00f10da
    return password_hash.hash(password)


def verifica_password(password: str, hash_salvato: str) -> bool:
    return password_hash.verify(password, hash_salvato)


# ---------- 2. Creazione del token ----------


def crea_token(username: str) -> str:
    scadenza = datetime.now(timezone.utc) + timedelta(minutes=DURATA_TOKEN_MINUTI)
    contenuto = {
        "sub": username,  # "subject": a chi appartiene il token
        "exp": scadenza,  # "expiration": dopo questa data il token non vale più
    }
    return jwt.encode(contenuto, SECRET_KEY, algorithm=ALGORITHM)


def get_utente_corrente(
    credenziali: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
):
    """Dipendenza da usare negli endpoint protetti: restituisce l'utente loggato o dà errore 401."""
    token = credenziali.credentials  # il testo dopo "Bearer "

    errore = HTTPException(
        status_code=401,
        detail="Token non valido o scaduto",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Controlla firma e scadenza: se il token è falso o vecchio, jwt solleva un errore
    try:
        contenuto = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise errore

    # Cerca sul DB l'utente scritto nel token
    query = select(models.Utente).where(models.Utente.username == contenuto.get("sub"))
    utente = db.scalars(query).first()
    if utente is None:
        raise errore
    return utente


# UTENTE DUMMY
USERNAME_DUMMY = "batman"
PASSWORD_DUMMY = "batman1234"


def get_utente_dummy(db: Session = Depends(get_db)):
    # SELECT * FROM utenti WHERE username = 'batman'
    query = select(models.Utente).where(models.Utente.username == USERNAME_DUMMY)

    return db.scalars(query).first()
