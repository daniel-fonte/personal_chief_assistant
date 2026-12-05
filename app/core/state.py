import asyncio
import operator

from dataclasses import dataclass, field
from typing import Annotated
from langchain.agents import AgentState

@dataclass
class SearchState:
    count: int = 0
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

class SupervisorState(AgentState):
    user_request: str
    recipes: Annotated[list[str], operator.add]
    nutritional_analysis: list[dict]
    food_research: list[dict]

class NutritionFactState(AgentState):
    nutritional_analysis: list[dict]

class RecipeState(AgentState):
    recipes: Annotated[list[str], operator.add]

class FoodResearchState(AgentState):
    food_research: list[dict]

