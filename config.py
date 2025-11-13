import os
from typing import Optional
from pydantic_settings import BaseSettings

class ServerConfig(BaseSettings):
    """MCP Server Configuration"""
    
    # Database/API Configuration
    quickbase_baseurl: str = "https://api.quickbase.com/v1"
    quickbase_realm: str = "builderprogram-btheetharappan.quickbase.com"
    quickbase_user_token: str = "ca42pv_ru9p_0_k4ixffbixwvprctcjjyqbkknsrg"
    quickbase_customer_table_id: str = "bvjxbczp2"
    quickbase_activity_table_id: str = "bvjxca4ha"
    quickbase_leads_table_id: str = "bvjxennwr"
    quickbase_opportunity_table_id: str = "bvjxduqc8"
    quickbase_contact_table_id: str = "bvjxc3vmk"

    # Server settings
    server_name: str = "business-analytics-mcp"
    server_version: str = "1.0.0"
    
    # FastAPI server settings
    fastapi_host: str = "0.0.0.0"
    fastapi_port: int = 8000
    
    # Table ID mapping for easy access
    @property
    def table_ids(self) -> dict:
        return {
            "customers": self.quickbase_customer_table_id,
            "activities": self.quickbase_activity_table_id,
            "leads": self.quickbase_leads_table_id,
            "opportunities": self.quickbase_opportunity_table_id,
            "contacts": self.quickbase_contact_table_id
        }
    
    class Config:
        env_file = ".env"

Config = ServerConfig()