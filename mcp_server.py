import json
from typing import List
from mcp.server import Server
from mcp.types import Tool, TextContent

from api_endpoints import (
    get_customer_summary,
    get_leads_summary,
    get_activities_summary,
    get_opportunities_pipeline,
    search_records
)


# Initialize MCP server
server = Server("quickbase-crm-service")


@server.list_tools()
async def list_tools() -> List[Tool]:
    """List available MCP tools"""
    return [
        Tool(
            name="get_customer_summary",
            description="Get comprehensive customer summary from Quickbase CRM including total count, active customers, recent additions, and top customers by revenue",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_leads_summary",
            description="Get leads summary including total leads, new leads today and this week, status breakdown, and recent leads",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_activities_summary",
            description="Get activities summary with total count, today's activities, breakdown by type, upcoming activities, and overdue items",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_opportunities_pipeline",
            description="Get opportunities pipeline summary with total value, opportunities by stage, and recent opportunities",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="search_records",
            description="Search for records across Quickbase tables (customers, leads, activities, opportunities)",
            inputSchema={
                "type": "object",
                "properties": {
                    "table": {
                        "type": "string",
                        "description": "Table name (customers, leads, activities, opportunities)",
                        "enum": ["customers", "leads", "activities", "opportunities"]
                    },
                    "query": {
                        "type": "string",
                        "description": "Search query string"
                    },
                    "field_id": {
                        "type": "integer",
                        "description": "Optional specific field ID to search in"
                    }
                },
                "required": ["table", "query"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> List[TextContent]:
    """Handle MCP tool calls by delegating to FastAPI endpoint functions"""
    try:
        if name == "get_customer_summary":
            result = await get_customer_summary()
            return [TextContent(type="text", text=json.dumps(result.dict()))]
        
        elif name == "get_leads_summary":
            result = await get_leads_summary()
            return [TextContent(type="text", text=json.dumps(result.dict()))]
        
        elif name == "get_activities_summary":
            result = await get_activities_summary()
            return [TextContent(type="text", text=json.dumps(result.dict()))]
        
        elif name == "get_opportunities_pipeline":
            result = await get_opportunities_pipeline()
            return [TextContent(type="text", text=json.dumps(result.dict()))]
        
        elif name == "search_records":
            result = await search_records(
                table=arguments["table"],
                query=arguments["query"],
                field_id=arguments.get("field_id")
            )
            return [TextContent(type="text", text=json.dumps(result))]
        
        else:
            raise ValueError(f"Unknown tool: {name}")
            
    except Exception as e:
        return [TextContent(type="text", text=f"Error: {str(e)}")]