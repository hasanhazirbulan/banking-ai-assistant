from typing import Annotated

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .balance import lookup_balance
from .tools import TOOL_NAME

server = FastMCP("Banking AI Assistant")


@server.tool(name=TOOL_NAME, annotations=ToolAnnotations(readOnlyHint=True))
def demo_balance(
    account_id: Annotated[str, Field(pattern=r"^DEMO-[0-9]{3}$")],
) -> dict[str, object]:
    """Read the balance of one synthetic demo account."""
    return lookup_balance(account_id).model_dump(mode="json")


if __name__ == "__main__":
    server.run(transport="stdio")
