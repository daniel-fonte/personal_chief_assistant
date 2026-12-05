from langchain_ollama import ChatOllama
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from app.prompts.nutrition_facts_prompt import SYSTEM_PROMPT


# Ollama
MODEL = "gpt-oss:20b"

# Groq
# MODEL = "openai/gpt-oss-120b"

def initialize_agent():     
    LLM = ChatOllama(
        model=MODEL,
        temperature=0.3,
        validate_model_on_init=True,
        num_ctx=16384,
    )

    AGENT = create_agent(
        model=LLM,
        tools=[],
        system_prompt=SYSTEM_PROMPT
    )

    return AGENT

NUTRITION_FACTS_AGENT = initialize_agent() 