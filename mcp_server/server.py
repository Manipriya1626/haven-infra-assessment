import json
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from scripts.cost_tag_check import missing_addresses

DEFAULT_DIR = Path(__file__).resolve().parents[1] / "fixtures"
PLAN_DIR = Path(os.environ.get("HAVEN_PLAN_DIR", DEFAULT_DIR)).resolve(strict=True)
MAX_BYTES = 10 * 1024 * 1024

mcp = FastMCP("Haven cost tags")


@mcp.tool()
def check_plan(plan_path: str) -> dict[str, list[str]]:
    """List addresses missing landlord_account_id in an allowed Terraform JSON file."""
    try:
        path = Path(plan_path).resolve(strict=True)
        if not path.is_relative_to(PLAN_DIR) or path.suffix != ".json" or not path.is_file():
            raise ValueError("Invalid plan path")
        with path.open("rb") as source:
            data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Plan too large")
        addresses = missing_addresses(json.loads(data))
    except (OSError, ValueError, RuntimeError):
        raise ValueError(
            "Provide a valid Terraform JSON plan in the allowed directory (10 MiB maximum)."
        ) from None
    return {"missing_addresses": addresses}
