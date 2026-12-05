from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from app.agents.nutrition_facts.prompts import SYSTEM_PROMPT
from app.core.context import UserContext
from app.core.state import NutritionFactState


# Ollama
# MODEL = "gpt-oss:20b"

# Groq
MODEL = "openai/gpt-oss-120b"


async def initialize_agent(tools):     
    # LLM = ChatOllama(
    #     model=MODEL,
    #     temperature=0.3,
    #     validate_model_on_init=True,
    #     num_ctx=16384,
    # )

    LLM = ChatGroq(
        model=MODEL,
        temperature=0.2,
        reasoning_effort='medium'
    )

    AGENT = create_agent(
        model=LLM,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        state_schema=NutritionFactState,
        context_schema=UserContext
    )

    return AGENT
