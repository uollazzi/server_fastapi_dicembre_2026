from app import models, schemas


def convert_richiesta_db_to_richiesta_json(
    richiesta: models.RichiestaLLM,
) -> schemas.RichiestaLLMResponse:
    return schemas.RichiestaLLMResponse(
        id=richiesta.id,
        data=richiesta.data,
        utente_id=richiesta.utente_id,
        modello=richiesta.modello,
        prompt=richiesta.prompt,
        risposta=richiesta.risposta,
        token_input=richiesta.token_input,
        token_output=richiesta.token_output,
        token_total=richiesta.token_total,
    )
