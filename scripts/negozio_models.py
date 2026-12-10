from typing import Optional
import datetime
import decimal
import enum

from sqlalchemy import CheckConstraint, DECIMAL, DateTime, Enum, ForeignKeyConstraint, Index, String, Text, text
from sqlalchemy.dialects.mysql import INTEGER, TINYINT
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass


class OrdiniStato(str, enum.Enum):
    IN_ATTESA = 'in_attesa'
    SPEDITO = 'spedito'
    CONSEGNATO = 'consegnato'
    ANNULLATO = 'annullato'


class Utenti(Base):
    __tablename__ = 'utenti'
    __table_args__ = (
        Index('email', 'email', unique=True),
        {'comment': 'Clienti del negozio'}
    )

    id: Mapped[int] = mapped_column(INTEGER(11), primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, comment='Email di login, non può ripetersi')
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    cognome: Mapped[str] = mapped_column(String(100), nullable=False)
    data_registrazione: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('current_timestamp()'))
    attivo: Mapped[int] = mapped_column(TINYINT(1), nullable=False, server_default=text('1'))

    ordini: Mapped[list['Ordini']] = relationship('Ordini', back_populates='utente')


class Ordini(Base):
    __tablename__ = 'ordini'
    __table_args__ = (
        ForeignKeyConstraint(['utente_id'], ['utenti.id'], name='fk_ordini_utente'),
        Index('fk_ordini_utente', 'utente_id'),
        Index('idx_ordini_data', 'data_ordine'),
        {'comment': 'Testata degli ordini: uno per ogni acquisto'}
    )

    id: Mapped[int] = mapped_column(INTEGER(11), primary_key=True, autoincrement=True)
    utente_id: Mapped[int] = mapped_column(INTEGER(11), nullable=False)
    data_ordine: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False, server_default=text('current_timestamp()'))
    stato: Mapped[OrdiniStato] = mapped_column(Enum(OrdiniStato, values_callable=lambda cls: [member.value for member in cls]), nullable=False, server_default=text("'in_attesa'"))
    note: Mapped[Optional[str]] = mapped_column(Text)

    utente: Mapped['Utenti'] = relationship('Utenti', back_populates='ordini')
    dettaglio_ordini: Mapped[list['DettaglioOrdini']] = relationship('DettaglioOrdini', back_populates='ordine')


class DettaglioOrdini(Base):
    __tablename__ = 'dettaglio_ordini'
    __table_args__ = (
        CheckConstraint('`quantita` > 0', name='chk_quantita_positiva'),
        ForeignKeyConstraint(['ordine_id'], ['ordini.id'], ondelete='CASCADE', name='fk_dettaglio_ordine'),
        Index('uq_ordine_prodotto', 'ordine_id', 'prodotto', unique=True),
        {'comment': 'Righe di ogni ordine: un prodotto per riga'}
    )

    id: Mapped[int] = mapped_column(INTEGER(11), primary_key=True, autoincrement=True)
    ordine_id: Mapped[int] = mapped_column(INTEGER(11), nullable=False)
    prodotto: Mapped[str] = mapped_column(String(200), nullable=False)
    quantita: Mapped[int] = mapped_column(INTEGER(11), nullable=False)
    prezzo_unitario: Mapped[decimal.Decimal] = mapped_column(DECIMAL(10, 2), nullable=False, comment="Prezzo al momento dell'ordine")

    ordine: Mapped['Ordini'] = relationship('Ordini', back_populates='dettaglio_ordini')
