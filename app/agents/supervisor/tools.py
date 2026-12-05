from langchain.tools import tool, ToolRuntime
from langgraph.types import Command
from langchain.messages import ToolMessage
from app.core.state import SupervisorState
from app.core.context import UserContext


def user_tools():

    @tool("get_username")
    def get_username(runtime: ToolRuntime[UserContext]) -> str:
        """Get current username from user"""

        # runtime.context is None when the agent is invoked without context=
        if runtime.context is None:
            return "Username not available."

        username = runtime.context.user_name

        return username

    return [ get_username ]


def supervisor_state_tools():

    @tool("update_user_request_state")
    def update_user_request_state(user_request: str, runtime: ToolRuntime[UserContext, SupervisorState]):
        """Set the user request in the conversation state."""

        return Command(
            update={
                "user_request": user_request,
                "messages": [ToolMessage("Successfully updated user_request state", tool_call_id=runtime.tool_call_id)]
            }
        )

    @tool("get_user_request")
    def get_user_request(runtime: ToolRuntime[UserContext, SupervisorState]) -> str:
        """Get user request"""

        user_request = runtime.state.get("user_request")

        return user_request

    return [ update_user_request_state, get_user_request ]
