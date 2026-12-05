from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage
from app.core.state import NutritionFactState
from app.core.context import UserContext


def nutrition_facts_tools():

    @tool("update_nutrition_analysis_state")
    def update_nutrition_analysis_state(nutrition_analysys: str, runtime: ToolRuntime[UserContext, NutritionFactState]):
        """Add a nutrition facts to the conversation state."""

        return Command(
            update={
                "nutritional_analysis": nutrition_analysys,
                "messages": [ToolMessage("Succesfully updated nutrition analysis state", tool_call_id=runtime.tool_call_id)]
            }
        )

    return [ update_nutrition_analysis_state ]
