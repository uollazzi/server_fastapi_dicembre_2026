# Autenticazione JWT
from fastapi import Depends
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db

# algoritmo hash della password
password_hash = PasswordHash.recommended()


def calcola_hash(
    password: str,
) -> str:  # 7ed18a1212bf70f759a64c41cd26a0d83e7bc2889ae994748e7ead6cf00f10da
    return password_hash.hash(password)


# UTENTE DUMMY
USERNAME_DUMMY = "batman"
PASSWORD_DUMMY = "batman1234"


def get_utente_dummy(db: Session = Depends(get_db)):
    # SELECT * FROM utenti WHERE username = 'batman'
    query = select(models.Utente).where(models.Utente.username == USERNAME_DUMMY)

    return db.scalars(query).first()
