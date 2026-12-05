from langchain.messages import ToolMessage
from langchain.tools import tool, ToolRuntime
from langchain_core.messages import HumanMessage
from langchain_core.tools import BaseTool
from langgraph.types import Command
from langgraph.graph.state import CompiledStateGraph

from app.core.state import SupervisorState
from app.core.context import UserContext


def create_recipes_tool_wrapper(agent: CompiledStateGraph) -> BaseTool:

    @tool("recipes_agent")
    async def call_recipes_agent(
        query: str,
        runtime: ToolRuntime[UserContext, SupervisorState]
    ) -> Command:
        """Delegate recipe-related requests to the Recipes Agent."""

        result = await agent.ainvoke(
            {"messages": [HumanMessage(content=query)]},
            context=runtime.context
        )

        # The sub-agent saves recipes in its own state, which is discarded when
        # ainvoke returns, so they are forwarded to the supervisor's state here.
        return Command(
            update={
                "recipes": result.get("recipes", []),
                "messages": [
                    ToolMessage(
                        result["messages"][-1].text,
                        tool_call_id=runtime.tool_call_id,
                    )
                ],
            }
        )

    return call_recipes_agent
