import os

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.agents.middleware import wrap_tool_call
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import SecretStr
from langchain_tavily import TavilySearch

from app import models
from app import schemas

SYSTEM_PROMPT = (
    "Sei l'assistente di un negozio di abbigliamento e attrezzatura outdoor. "
    "Rispondi in italiano in modo breve."
    "Se ti servono informazioni aggiornate (sentieri, rifugi, attrezzatura) usa la ricerca web "
    "e alla fine indica i link delle fonti che hai usato."
)


@wrap_tool_call
def log_dei_tool(request, handler):
    """Stampa nel terminale ogni chiamata a un tool (qualsiasi tool: Tavily, meteo...).

    È un MIDDLEWARE: una funzione che LangChain chiama al posto del tool. Noi stampiamo,
    poi handler(request) esegue il tool vero, e alla fine restituiamo il suo risultato senza cambiarlo.
    Serve solo per vedere QUANDO il modello decide di usare un tool, con quali argomenti e cosa riceve.
    """
    print(
        f"\n[TOOL] il modello chiama {request.tool_call['name']} con {request.tool_call['args']}"
    )
    risultato = handler(request)  # qui viene eseguito il tool vero
    if isinstance(risultato, ToolMessage):
        # i risultati di Tavily sono lunghi: stampiamo solo l'inizio
        print(
            f"[TOOL] risposta di {request.tool_call['name']}:\n{risultato.text[:500]}"
        )

    return risultato


def crea_agente(modello: str):
    llm = ChatOpenAI(
        model=modello,
        base_url="https://ai-gateway.vercel.sh/v1",
        api_key=SecretStr(os.environ["AI_GATEWAY_API_KEY"]),
    )

    ricerca_web = TavilySearch(max_result=3)

    return create_agent(
        llm, tools=[ricerca_web], system_prompt=SYSTEM_PROMPT, middleware=[log_dei_tool]
    )


def chiedi_all_agente(
    domanda: str, modello: str, storia: list[models.RichiestaLLM]
) -> schemas.RispostaAgente:
    """Manda la domanda all'agente, insieme alla storia della conversazione."""
    messaggi = []

    for record_database in storia:
        messaggi.append(HumanMessage(record_database.prompt))
        messaggi.append(AIMessage(record_database.risposta))

    messaggi.append(HumanMessage(domanda))

    agente = crea_agente(modello)
    risultato = agente.invoke({"messages": messaggi})

    # risultato: contiene tutta la storia, ma io voglio ritornare solo l'ultimo messaggio della storia (che è la riposta)
    nuovi = risultato["messages"][len(messaggi) :]

    token_input = 0
    token_output = 0
    token_total = 0
    for messaggio in nuovi:
        if isinstance(messaggio, AIMessage) and messaggio.usage_metadata:
            token_input += messaggio.usage_metadata["input_tokens"]
            token_output += messaggio.usage_metadata["output_tokens"]
            token_total += messaggio.usage_metadata["total_tokens"]

    return schemas.RispostaAgente(
        testo=nuovi[-1].text,
        token_input=token_input,
        token_output=token_output,
        token_total=token_total,
    )
