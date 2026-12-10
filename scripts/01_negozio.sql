-- =====================================================================
-- Database di prova "negozio" per provare sqlacodegen
-- 3 tabelle collegate:  utenti  1 ── N  ordini  1 ── N  dettaglio_ordini
--
-- ATTENZIONE: usa un database SEPARATO ("negozio"), non "jarvis",
-- perché in "jarvis" esiste già la tabella "utenti" del server FastAPI.
-- Lo script CANCELLA e ricrea "negozio" ogni volta: si può rieseguire.
--
-- Eseguire come root (l'utente "jarvis" non può creare database).
-- Da PowerShell, nella cartella del progetto:
--   Get-Content scripts\01_negozio.sql | docker compose exec -T db mariadb -uroot -p1234
-- Da Linux / Mac (bash, zsh):
--   docker compose exec -T db mariadb -uroot -p1234 < scripts/01_negozio.sql
-- Oppure da Adminer (http://localhost:8080, utente root): "Comando SQL" → incollare → "Esegui".
-- =====================================================================

DROP DATABASE IF EXISTS negozio;
CREATE DATABASE negozio CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE negozio;


-- ---------------------------------------------------------------------
-- UTENTI: i clienti del negozio
-- ---------------------------------------------------------------------
CREATE TABLE utenti (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    email               VARCHAR(255) NOT NULL UNIQUE COMMENT 'Email di login, non può ripetersi',
    nome                VARCHAR(100) NOT NULL,
    cognome             VARCHAR(100) NOT NULL,
    data_registrazione  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    attivo              BOOLEAN      NOT NULL DEFAULT TRUE
) COMMENT = 'Clienti del negozio';


-- ---------------------------------------------------------------------
-- ORDINI: la "testata" di ogni acquisto (chi, quando, in che stato)
-- ---------------------------------------------------------------------
CREATE TABLE ordini (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    utente_id    INT      NOT NULL,
    data_ordine  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    stato        ENUM('in_attesa', 'spedito', 'consegnato', 'annullato') NOT NULL DEFAULT 'in_attesa',
    note         TEXT     NULL,

    -- Senza ON DELETE: non si può cancellare un utente che ha ordini
    CONSTRAINT fk_ordini_utente FOREIGN KEY (utente_id) REFERENCES utenti (id),
    INDEX idx_ordini_data (data_ordine)
) COMMENT = 'Testata degli ordini: uno per ogni acquisto';


-- ---------------------------------------------------------------------
-- DETTAGLIO_ORDINI: le righe di ogni ordine (un prodotto per riga)
-- ---------------------------------------------------------------------
CREATE TABLE dettaglio_ordini (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    ordine_id        INT            NOT NULL,
    prodotto         VARCHAR(200)   NOT NULL,
    quantita         INT            NOT NULL,
    prezzo_unitario  DECIMAL(10, 2) NOT NULL COMMENT 'Prezzo al momento dell''ordine',

    -- ON DELETE CASCADE: cancellando un ordine si cancellano anche le sue righe
    CONSTRAINT fk_dettaglio_ordine FOREIGN KEY (ordine_id) REFERENCES ordini (id) ON DELETE CASCADE,
    CONSTRAINT chk_quantita_positiva CHECK (quantita > 0),
    -- Lo stesso prodotto non può comparire due volte nello stesso ordine
    CONSTRAINT uq_ordine_prodotto UNIQUE (ordine_id, prodotto)
) COMMENT = 'Righe di ogni ordine: un prodotto per riga';


-- ---------------------------------------------------------------------
-- DATI DI PROVA
-- ---------------------------------------------------------------------
INSERT INTO utenti (email, nome, cognome) VALUES
    ('mario.rossi@example.com',   'Mario',    'Rossi'),
    ('lucia.bianchi@example.com', 'Lucia',    'Bianchi'),
    ('niccolo.verdi@example.com', 'Niccolò',  'Verdi');

INSERT INTO ordini (utente_id, data_ordine, stato, note) VALUES
    (1, '2026-11-02 10:15:00', 'consegnato', NULL),
    (1, '2026-12-01 18:40:00', 'spedito',    'Lasciare al portiere'),
    (2, '2026-12-05 09:05:00', 'in_attesa',  NULL),
    (3, '2026-12-07 21:30:00', 'annullato',  'Annullato dal cliente');

INSERT INTO dettaglio_ordini (ordine_id, prodotto, quantita, prezzo_unitario) VALUES
    (1, 'Tastiera meccanica', 1, 89.90),
    (1, 'Mouse wireless',     2, 24.50),
    (2, 'Monitor 27 pollici', 1, 229.00),
    (2, 'Cavo HDMI 2m',       2,   9.99),
    (3, 'Cuffie bluetooth',   1, 59.00),
    (3, 'Supporto per cuffie',1, 15.00),
    (3, 'Webcam HD',          1, 39.90),
    (4, 'Hub USB-C',          1, 34.00);
