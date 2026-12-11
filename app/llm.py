"""
Collegamento all'LLM.

Usiamo la libreria "openai" ma puntata al Vercel AI Gateway:
così con lo stesso codice possiamo usare modelli di aziende diverse
(Google, Anthropic, OpenAI...) cambiando solo il nome del modello.
"""

import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("AI_GATEWAY_API_KEY"), base_url="https://ai-gateway.vercel.sh/v1"
)

SYSTEM_PROMPT = "Sei un assistente simpatico. Rispondi in italiano in modo breve, altrimenti passo ad Anthropic"


def chiedi_al_modello(prompt: str, modello: str):
    """
    Manda il prompt all'LLM e restituisce la risposta completa.
    Risposta completa (response) = testo + token
    """
    response = client.chat.completions.create(
        model=modello,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )

    return response
