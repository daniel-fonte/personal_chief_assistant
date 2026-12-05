from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage

from app.core.state import RecipeState
from app.core.context import UserContext


def recipes_state_tools():

    @tool("update_recipes_state")
    def update_recipes_state(recipes: str, runtime: ToolRuntime[UserContext, RecipeState]):
        """Add a recipe to the conversation state."""

        return Command(
            update={
                "recipes": [recipes],
                "messages": [ToolMessage("Successfully updated recipes state", tool_call_id=runtime.tool_call_id)]
            }
        )

    return [ update_recipes_state ]



