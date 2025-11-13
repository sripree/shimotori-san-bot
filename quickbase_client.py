from typing import Optional, List, Dict, Any
import httpx
from config import Config


class QuickbaseClient:
    """Direct Quickbase API client for CRM operations"""
    
    def __init__(self, realm: str = None, user_token: str = None):
        self.realm = realm or Config.quickbase_realm
        self.user_token = user_token or Config.quickbase_user_token
        self.api_base = Config.quickbase_baseurl
        
        self.headers = {
            "QB-Realm-Hostname": self.realm,
            "Authorization": f"QB-USER-TOKEN {self.user_token}",
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def query_records(
        self,
        table_id: str,
        where: Optional[str] = None,
        select: Optional[List[int]] = None,
        sort_by: Optional[List[Dict]] = None,
        group_by: Optional[List[Dict]] = None,
        options: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Query records from a Quickbase table"""
        url = f"{self.api_base}/records/query"
        
        payload = {"from": table_id}
        
        if where:
            payload["where"] = where
        if select:
            payload["select"] = select
        if sort_by:
            payload["sortBy"] = sort_by
        if group_by:
            payload["groupBy"] = group_by
        if options:
            payload["options"] = options
        
        response = await self.client.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    async def create_record(self, table_id: str, fields: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new record in Quickbase"""
        url = f"{self.api_base}/records"
        
        payload = {
            "to": table_id,
            "data": [fields]
        }
        
        response = await self.client.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    async def update_record(
        self,
        table_id: str,
        record_id: int,
        fields: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an existing record in Quickbase"""
        url = f"{self.api_base}/records"
        
        # Field 3 is typically the Record ID field
        fields_with_id = {"3": {"value": record_id}, **fields}
        
        payload = {
            "to": table_id,
            "data": [fields_with_id]
        }
        
        response = await self.client.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    async def delete_record(self, table_id: str, record_id: int) -> Dict[str, Any]:
        """Delete a record from Quickbase"""
        url = f"{self.api_base}/records"
        
        payload = {
            "from": table_id,
            "where": f"{{3.EX.{record_id}}}"
        }
        
        response = await self.client.delete(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json()
    
    async def get_table_fields(self, table_id: str) -> Dict[str, Any]:
        """Get field metadata for a table"""
        url = f"{self.api_base}/fields?tableId={table_id}"
        
        response = await self.client.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    async def close(self):
        """Close the HTTP client"""
        await self.client.aclose()