import os

from dotenv import load_dotenv
from pydantic_ai import Agent, UnexpectedModelBehavior
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openrouter import OpenRouterProvider

from src.module.dtos.llm_response import LlmResponse


def _create_agent():
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    model_name = os.getenv("DEFAULT_MODEL")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not configured")
    if not model_name:
        raise ValueError("DEFAULT_MODEL is not configured")

    provider = OpenRouterProvider(api_key=api_key)
    model = OpenAIChatModel(model_name, provider=provider)
    FEW_SHOT_PROMPT = """
        Clasifică mesajul într-una dintre categoriile `BUG`, `FEATURE` sau `OTHER`.
        - `BUG`: mesajul raportează o problemă.
        - `FEATURE`: mesajul solicită o funcționalitate nouă.
        - `OTHER`: mesajul nu se încadrează în celelalte categorii.

        Exemple:
        - Mesaj: „Aplicația se închide când apăs butonul Login.” → `BUG`
        - Mesaj: „Aș vrea să pot schimba limba aplicației.” → `FEATURE`
        - Mesaj: „Cand selectez limba engleza, aplicatia ramane scrisa in romana. Aș vrea să existe si optiunea pentru germana.” → `OTHER`

        Returnează category, un short summary si un confidence score, intre 0 si 1.
        """
    return Agent(
        model,
        instructions=FEW_SHOT_PROMPT,
        output_type=LlmResponse,
    )


agent = _create_agent()


def ask(message: str) -> LlmResponse:
    try:
        result = agent.run_sync(message)
        return result.output
    except UnexpectedModelBehavior as e:
        raise ValueError("The AI could not generate a valid response.") from e
