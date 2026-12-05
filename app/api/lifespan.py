from contextlib import asynccontextmanager

from fastapi import FastAPI
from langchain.mcp import MCPAdapter

from app.agents.personal_chief_agent import initialize_agent
from app.mcp.connections import MCP_GROUP
from app.api.models.user_model import User
from app.api.providers.database_provider import DatabaseProvider
from app.tools.tavily_tool import create_controlled_tavily_tool
from app.tools.tinyfish_tool import create_controlled_tinifish
from app.tools.user_tool import user_tools

@asynccontextmanager
async def lifespan(app: FastAPI):
    DatabaseProvider().initialize()
    app.state.database = DatabaseProvider()

    try:
        DatabaseProvider().create_db_and_tables()

        async with MCPAdapter(MCP_GROUP) as adapter:
            mcp_tools = await adapter.list_tools()
            tavily_tool = next(
                (tool for tool in mcp_tools if tool.name == "tavily_tavily_search"), None
            )
            tinyfish_tool = next(
                (tool for tool in mcp_tools if tool.name == "tinyFish_fetch_content"), None
            )
            if tavily_tool is None or tinyfish_tool is None:
                raise RuntimeError(
                    "Uma ou mais ferramentas MCP necessárias não estão disponíveis."
                )

            tools = [
                create_controlled_tavily_tool(tavily_tool, max_calls=5),
                create_controlled_tinifish(tinyfish_tool),
                user_tools()
            ]
            app.state.agent = await initialize_agent(tools)
            try:
                yield
            finally:
                del app.state.agent
    finally:
        DatabaseProvider().close()
        del app.state.database
