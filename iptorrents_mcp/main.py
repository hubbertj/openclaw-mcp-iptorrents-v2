"""Main entry point for MCP server."""

import asyncio
import sys
from mcp.server.stdio import stdio_server
from .server import server

async def main():
    """Run the MCP server."""
    async with stdio_server(server) as (read_stream, write_stream):
        await server.run(read_stream, write_stream, sys.argv, sys.platform)

if __name__ == "__main__":
    asyncio.run(main())
