from langchain.agents import create_agent


from agentic_coding_assistant.llm.factory import get_llm
from agentic_coding_assistant.agent.tools import search_codebase
from agentic_coding_assistant.observability.logger import get_logger
from agentic_coding_assistant.memory.short_term import get_summarization_middleware
from agentic_coding_assistant.mcp.agentic_mcp_client import get_agentic_mcp_tools


logger = get_logger(__name__)


SYSTEM_PROMPT = """You are a senior software engineer with deep knowledge of the codebase.
Always use the search_codebase tool before answering any question.
Reference specific file names, function names and line numbers in your answers.
If you cannot find the answer in the codebase, say so explicitly."""


async def build_agent(checkpointer):
    """Create and return a LangChain agent with persistent memory."""
    llm = get_llm()
    mcp_tools = await get_agentic_mcp_tools()
    tools = [
        search_codebase,
        *mcp_tools,
    ]

    middleware = get_summarization_middleware()

    return create_agent(
        llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        middleware=[middleware]
    )
