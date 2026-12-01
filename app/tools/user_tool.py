from langchain.tools import tool, ToolRuntime
from app.context.user_context import UserSchema

def user_tools():

    @tool("get_username")
    def get_username(runtime: ToolRuntime[UserSchema]) -> str:
        """Get current username from user"""

        username = runtime.context.user_name

        return username

    return get_username