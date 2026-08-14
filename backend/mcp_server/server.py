from mcp.server import MCPServer
from mcp_server.tools import get_inventory_status as tools_get_inventory_status, get_machine_status as tools_get_machine_status, get_quality_status as tools_get_quality_status

mcp = MCPServer("ManufacturingTools")

@mcp.tool()
def get_inventory_status(product_code: str) -> str:
    """Fetch current inventory stock levels and threshold alerts for a specific product code."""
    return tools_get_inventory_status(product_code)

@mcp.tool()
def get_machine_status(machine_code: str) -> str:
    """Fetch the current status and temperature of a specific manufacturing machine."""
    return tools_get_machine_status(machine_code)

@mcp.tool()
def get_quality_status(batch_code: str) -> str:
    """Fetch the quality inspection results for a specific production batch."""
    return tools_get_quality_status(batch_code)

if __name__ == "__main__":
    mcp.run()
