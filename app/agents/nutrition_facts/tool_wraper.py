from langchain.tools import tool
from langgraph.graph.state import CompiledStateGraph
from langchain_core.tools import BaseTool
from langchain.messages import HumanMessage, ToolMessage
from langchain.tools import ToolRuntime
from app.core.state import SupervisorState
from app.core.context import UserContext
from langgraph.types import Command

def create_nutrition_facts_tool_wrapper(agent: CompiledStateGraph) -> BaseTool:

    @tool("nutrition_facts_agent")
    async def call_nutrition_facts_agent(
        recipe: str, 
        runtime: ToolRuntime[UserContext, SupervisorState]
    ) -> Command:
        """Delegate recipe found from user request to the Nutrition Facts Agent."""

        result = await agent.ainvoke(
            { "messages": [HumanMessage(content=recipe)]},
            context=runtime.context
        )

        return Command(
            update={
                "nutritional_analysis": result.get("nutritional_analysis"),
                "messages": ToolMessage(
                    result["messages"][-1].text,
                    tool_call_id=runtime.tool_call_id,
                )
            }
        )
        

    return call_nutrition_facts_agent