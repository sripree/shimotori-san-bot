import sys
import asyncio
import uvicorn
from mcp.server.stdio import stdio_server

from api_endpoints import app
from mcp_server import server as mcp_server
from config import Config


async def run_mcp_server():
    """Run the MCP server using stdio transport"""
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options()
        )


def main():
    """Main entry point - supports both FastAPI and MCP modes"""
    
    if len(sys.argv) > 1 and sys.argv[1] == "--fastapi":
        # Run FastAPI server
        print("Starting FastAPI server...")
        print(f"Server will be available at http://{Config.fastapi_host}:{Config.fastapi_port}")
        print(f"API docs at http://{Config.fastapi_host}:{Config.fastapi_port}/docs")
        
        uvicorn.run(
            app,
            host=Config.fastapi_host,
            port=Config.fastapi_port,
            log_level="info"
        )
    else:
        # Run MCP server
        print("Starting MCP server...")
        asyncio.run(run_mcp_server())


if __name__ == "__main__":
    main()