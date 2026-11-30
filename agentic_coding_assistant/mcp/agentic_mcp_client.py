from langchain_mcp_adapters.client import MultiServerMCPClient
from agentic_coding_assistant.mcp.agentic_mcp_config import load_agentic_mcp_configs
from agentic_coding_assistant.observability.logger import get_logger


logger = get_logger(__name__)


async def get_agentic_mcp_tools() -> list:
  """Connect to all configured MCP servers and return their tools."""
  configs = load_agentic_mcp_configs()
  logger.info(f"Connecting to MCP servers: {list(configs.keys())}")
  client = MultiServerMCPClient(configs)
  tools = await client.get_tools()
  logger.info(f"Loaded {len(tools)} tools from MCP servers")
  return tools
