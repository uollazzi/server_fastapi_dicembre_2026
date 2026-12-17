from langchain.tools import tool
from app.costanti import NOMI_GIORNI
from app.openweather import get_forecast


@tool(parse_docstring=True)
def meteo(localita: str) -> str:
    """Previsioni del tempo per i prossimi 5 giorni in una località, giorno per giorno.

    Usalo quando l'utente chiede che tempo farà, oppure per consigliare l'abbigliamento
    e l'attrezzatura per un'uscita in montagna.

    Args:
        localita: nome di un paese o di una città, per esempio "Cortina d'Ampezzo".
            Non il nome di un rifugio o di una cima: in quel caso usa il paese più vicino.
    """

    # 1. Le previsioni le chiede get_forecast (app/openweather.py, la stessa funzione dell'esercizio
    #    sui servizi esterni). Il tool è solo un "involucro" che la rende utilizzabile dall'agente.
    _, previsioni = get_forecast(localita)

    # 2. Se qualcosa va storto (località sconosciuta, chiave mancante...) get_forecast restituisce None.
    #    Invece di dare errore, lo diciamo al modello con una frase: la legge e può riprovare con un altro nome.
    if previsioni is None:
        return f"Previsioni non disponibili per '{localita}'. Forse la località non esiste: riprova con il nome del paese più vicino."

    # 3. OpenWeather dà una previsione ogni 3 ore. Per semplicità teniamo solo quella di MEZZOGIORNO
    #    di ogni giorno: è un'approssimazione, ma per decidere cosa mettersi basta.
    #    Il testo è una riga per giorno (costa molti meno token del JSON intero). Mettiamo anche il NOME
    #    del giorno: se l'utente dice "sabato", il modello capisce la data senza sapere che giorno è oggi.
    righe = [
        f"Previsioni per {previsioni.city.name} ({previsioni.city.country}), a mezzogiorno:"
    ]
    for item in previsioni.items:
        if item.dt_txt.endswith("12:00:00"):  # dt_txt è tipo "2026-12-19 12:00:00"
            nome_giorno = NOMI_GIORNI[item.dt.weekday()]
            righe.append(
                f"- {nome_giorno} {item.dt_txt[:10]}: {item.weather[0].description}, "
                f"{round(item.main.temp)}°C, probabilità di precipitazioni {round(item.pop * 100)}%"
            )

    return "\n".join(righe)
