# Prepare il DB: genera tabelle (e tutto il resto) e popola le tabelle con eventuali dati di partenza
from dotenv import load_dotenv

load_dotenv()

from sqlalchemy import select

from app import (
    models,
)  # serve: registra le tabelle su Base, altrimenti create_all non crea niente
from app.auth import PASSWORD_DUMMY, USERNAME_DUMMY, calcola_hash, get_utente_dummy
from app.database import Base, SessionLocal, engine


def inizializza_database():
    # crea le tabelle nel db se non esistono
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        if get_utente_dummy(db) is None:
            # alternativa 1
            # db.add(
            #     models.Utente(
            #         username=USERNAME_DUMMY, password_hash=calcola_hash(PASSWORD_DUMMY)
            #     )
            # )

            # alternativa 2
            nuovo_utente = models.Utente()
            nuovo_utente.username = USERNAME_DUMMY
            nuovo_utente.password_hash = calcola_hash(PASSWORD_DUMMY)
            db.add(nuovo_utente)

            db.commit()


if __name__ == "__main__":
    inizializza_database()
    print("Database pronto.")
