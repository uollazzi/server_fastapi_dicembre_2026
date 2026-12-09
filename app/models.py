# Modelli SQLAlchemy ORM
# Code First

from datetime import datetime
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Utente(Base):
    __tablename__ = "utenti"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(String(225))


class RichiestaLLM(Base):
    __tablename__ = "richieste_llm"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    data: Mapped[datetime] = mapped_column(default=datetime.now)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id"))
    modello: Mapped[str] = mapped_column(String(100))
    prompt: Mapped[str] = mapped_column(Text)
    risposta: Mapped[str] = mapped_column(Text)
    token_input: Mapped[int]
    token_output: Mapped[int]
    token_total: Mapped[int]
