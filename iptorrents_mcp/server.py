"""MCP server implementation for iptorrents."""

import json
import os
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent, ToolResult
from .models import AuthConfig
from .search import search

# Create MCP server
server = Server("iptorrents-mcp")

@server.call_tool()
async def handle_search_iptorrents(query: str, limit: int = 10, sort: str = None) -> ToolResult:
    """Search for torrents on iptorrents."""
    try:
        # Get auth from environment
        uid = os.getenv("IPTORRENTS_UID", "")
        pass_cookie = os.getenv("IPTORRENTS_PASS", "")
        cf_clearance = os.getenv("IPTORRENTS_CF_CLEARANCE", "")
        
        if not uid or not pass_cookie:
            return ToolResult(
                content=[TextContent(
                    type="text",
                    text="Error: Missing IPTORRENTS_UID and IPTORRENTS_PASS environment variables"
                )],
                is_error=True
            )
        
        auth = AuthConfig(uid=uid, pass_cookie=pass_cookie, cf_clearance=cf_clearance)
        results = search(auth, query, limit=limit, sort=sort)
        
        output = f"Found {len(results)} torrents for '{query}':\n\n"
        for torrent in results:
            output += f"📁 {torrent.name}\n"
            output += f"   Category: {torrent.category}\n"
            output += f"   Size: {torrent.size}\n"
            output += f"   Seeders: {torrent.seeders} | Leechers: {torrent.leechers}\n"
            output += f"   Downloads: {torrent.downloads}\n"
            output += f"   Added: {torrent.added}\n"
            output += f"   Freeleech: {'Yes' if torrent.freeleech else 'No'}\n"
            output += f"   Download: {torrent.download_url}\n\n"
        
        return ToolResult(content=[TextContent(type="text", text=output)])
    except Exception as e:
        return ToolResult(
            content=[TextContent(type="text", text=f"Error: {str(e)}")],
            is_error=True
        )

@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="search_iptorrents",
            description="Search for torrents on iptorrents.com",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (movie or TV show name)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of results",
                        "default": 10
                    },
                    "sort": {
                        "type": "string",
                        "enum": ["seeders", "leechers", "size", "downloads", "name", "age"],
                        "description": "Sort by field"
                    }
                },
                "required": ["query"]
            }
        )
    ]

async def main():
    """Run the MCP server."""
    async with server:
        pass

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
