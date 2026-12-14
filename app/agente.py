import os

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import SecretStr

from app import models

SYSTEM_PROMPT = (
    "Sei l'assistente di un negozio di abbigliamento e attrezzatura outdoor. "
    "Rispondi in italiano in modo breve."
)


def crea_agente(modello: str):
    llm = ChatOpenAI(
        model=modello,
        base_url="https://ai-gateway.vercel.sh/v1",
        api_key=SecretStr(os.environ["AI_GATEWAY_API_KEY"]),
    )

    return create_agent(llm, tools=[], system_prompt=SYSTEM_PROMPT)


def chiedi_all_agente(domanda: str, modello: str, storia: list[models.RichiestaLLM]):
    messaggi = []

    for record_database in storia:
        messaggi.append(HumanMessage(record_database.prompt))
        messaggi.append(AIMessage(record_database.risposta))

    messaggi.append(HumanMessage(domanda))

    agente = crea_agente(modello)
    risultato = agente.invoke({"messages": messaggi})

    print(risultato)
