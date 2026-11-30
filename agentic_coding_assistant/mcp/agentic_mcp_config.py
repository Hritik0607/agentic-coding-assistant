import os
import re
import json
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


_CONFIG_PATH = Path(__file__).parent.parent / "agentic_mcp_servers.json"
_PLACEHOLDER = re.compile(r"\$\{(\w+)\}")


def _resolve(value):
    """Replace ${VAR} inside every string, walking through dicts and lists."""
    if isinstance(value, str):
        return _PLACEHOLDER.sub(lambda m: os.getenv(m.group(1), ""), value)
    if isinstance(value, dict):
        return {key: _resolve(val) for key, val in value.items()}
    if isinstance(value, list):
        return [_resolve(item) for item in value]
    return value


def load_agentic_mcp_configs() -> dict:
    """Return mcp_servers dict from agentic_mcp_servers.json with env vars resolved.

    CWD is injected at load time so ${CWD} in the config always resolves to the
    directory where agentic claude was launched — not the package install location.
    """
    os.environ.setdefault("CWD", str(Path.cwd()))
    raw = json.loads(_CONFIG_PATH.read_text(encoding="utf-8"))
    return _resolve(raw).get("mcp_servers", {})
    