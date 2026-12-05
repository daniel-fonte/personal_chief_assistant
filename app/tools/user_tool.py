from langchain.tools import tool, ToolRuntime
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
