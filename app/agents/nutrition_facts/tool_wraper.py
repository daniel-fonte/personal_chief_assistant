from langchain.tools import tool
from app.agents.nutrition_facts.agent import NUTRITION_FACTS_AGENT

@tool("nutrition_facts_agent")
def call_nutrition_facts_agent(query: str):
    """"""

    NUTRITION_FACTS_AGENT.ainvoke()