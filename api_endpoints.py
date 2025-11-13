import asyncio
from datetime import datetime
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from config import Config
from quickbase_client import QuickbaseClient
from models import (
    CustomerSummaryResponse,
    LeadSummaryResponse,
    ActivitySummaryResponse,
    OpportunityPipelineResponse,
    RecordCreateRequest,
    RecordUpdateRequest,
    SearchRequest
)


# Initialize FastAPI app
app = FastAPI(
    title="Quickbase CRM Data Service",
    description="FastAPI endpoints for Quickbase CRM data access",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Quickbase client
qb_client = QuickbaseClient()


# ========================
# Lifecycle Events
# ========================

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    print("✓ Quickbase CRM Data Service started")
    print(f"  Realm: {Config.quickbase_realm}")
    print(f"  Tables configured: {len(Config.table_ids)}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await qb_client.close()
    print("✓ Quickbase client closed")


# ========================
# API Endpoints
# ========================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Quickbase CRM Data Service",
        "realm": Config.quickbase_realm,
        "version": "1.0.0"
    }


@app.get("/customers/summary", response_model=CustomerSummaryResponse)
async def get_customer_summary():
    """
    Get comprehensive customer summary from Quickbase CRM
    
    Returns:
    - Total customer count
    - Active customer count
    - Recent customers (last 30 days)
    - Top 10 customers by revenue
    """
    try:
        table_id = Config.table_ids["customers"]
        
        # Get all customers
        all_customers = await qb_client.query_records(
            table_id=table_id,
            select=[3, 6, 7, 8, 9]  # Adjust field IDs as needed
        )

        print("Example Records: ", all_customers)
        
        # Get active customers
        active_customers = await qb_client.query_records(
            table_id=table_id,
            where="{8.EX.'Active'}",  # Assuming field 8 is status
            select=[3, 6, 7, 8, 9]
        )
        
        # Get recent customers (last 30 days)
        recent_customers = await qb_client.query_records(
            table_id=table_id,
            where="{1.AFT.'today-30'}",  # Assuming field 1 is Date Created
            select=[3, 6, 7, 8, 9],
            sort_by=[{"fieldId": 1, "order": "DESC"}]
        )
        
        # Get top customers by revenue
        top_customers = await qb_client.query_records(
            table_id=table_id,
            select=[3, 6, 7, 9],  # Assuming field 9 is revenue
            sort_by=[{"fieldId": 9, "order": "DESC"}],
            options={"top": 10}
        )
        
        return CustomerSummaryResponse(
            total_customers=all_customers.get("metadata", {}).get("totalRecords", 0),
            active_customers=active_customers.get("metadata", {}).get("totalRecords", 0),
            recent_customers=recent_customers.get("data", []),
            top_customers_by_revenue=top_customers.get("data", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching customer summary: {str(e)}")


@app.get("/leads/summary", response_model=LeadSummaryResponse)
async def get_leads_summary():
    """
    Get leads summary including new leads and status breakdown
    
    Returns:
    - Total lead count
    - New leads today
    - New leads this week
    - Leads breakdown by status
    - Recent 20 leads
    """
    try:
        table_id = Config.table_ids["leads"]

        print("Table ID for leads: ", table_id)
        
        # Get all leads
        all_leads = await qb_client.query_records(
            table_id=table_id,
            select=[3, 6, 7, 8, 9, 10]
        )
        
        # Get today's new leads
        leads_today = await qb_client.query_records(
            table_id=table_id,
            where="{1.AFT.'today'}",
            select=[3, 6, 7, 8]
        )
        
        # Get this week's new leads
        leads_this_week = await qb_client.query_records(
            table_id=table_id,
            where="{1.AFT.'today-7'}",
            select=[3, 6, 7, 8]
        )
        
        # Get recent leads
        recent_leads = await qb_client.query_records(
            table_id=table_id,
            select=[3, 6, 7, 8, 9, 10],
            sort_by=[{"fieldId": 1, "order": "DESC"}],
            options={"top": 20}
        )
        
        # Calculate leads by status
        leads_by_status = {}
        for lead in all_leads.get("data", []):
            status = lead.get("8", {}).get("value", "Unknown")
            leads_by_status[status] = leads_by_status.get(status, 0) + 1
        
        return LeadSummaryResponse(
            total_leads=all_leads.get("metadata", {}).get("totalRecords", 0),
            new_leads_today=leads_today.get("metadata", {}).get("totalRecords", 0),
            new_leads_this_week=leads_this_week.get("metadata", {}).get("totalRecords", 0),
            leads_by_status=leads_by_status,
            recent_leads=recent_leads.get("data", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching leads summary: {str(e)}")


@app.get("/activities/summary", response_model=ActivitySummaryResponse)
async def get_activities_summary():
    """
    Get activities summary with upcoming and overdue items
    
    Returns:
    - Total activity count
    - Activities today
    - Activities breakdown by type
    - Upcoming activities (next 7 days)
    - Overdue activities
    """
    try:
        table_id = Config.table_ids["activities"]
        
        # Get all activities
        all_activities = await qb_client.query_records(
            table_id=table_id,
            select=[3, 6, 7, 8, 9, 10]
        )
        
        # Get today's activities
        activities_today = await qb_client.query_records(
            table_id=table_id,
            where="{9.IR.'today'}",  # Assuming field 9 is activity date
            select=[3, 6, 7, 8, 9, 10]
        )
        
        # Get upcoming activities (next 7 days)
        upcoming_activities = await qb_client.query_records(
            table_id=table_id,
            where="{9.AFT.'today'}AND{9.BF.'today+7'}",
            select=[3, 6, 7, 8, 9, 10],
            sort_by=[{"fieldId": 9, "order": "ASC"}]
        )
        
        # Get overdue activities
        overdue_activities = await qb_client.query_records(
            table_id=table_id,
            where="{9.BF.'today'}AND{8.EX.'Open'}",  # Assuming field 8 is status
            select=[3, 6, 7, 8, 9, 10],
            sort_by=[{"fieldId": 9, "order": "ASC"}]
        )
        
        # Calculate activities by type
        activities_by_type = {}
        for activity in all_activities.get("data", []):
            activity_type = activity.get("7", {}).get("value", "Unknown")
            activities_by_type[activity_type] = activities_by_type.get(activity_type, 0) + 1
        
        return ActivitySummaryResponse(
            total_activities=all_activities.get("metadata", {}).get("totalRecords", 0),
            activities_today=activities_today.get("metadata", {}).get("totalRecords", 0),
            activities_by_type=activities_by_type,
            upcoming_activities=upcoming_activities.get("data", []),
            overdue_activities=overdue_activities.get("data", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching activities summary: {str(e)}")


@app.get("/opportunities/pipeline", response_model=OpportunityPipelineResponse)
async def get_opportunities_pipeline():
    """
    Get opportunities pipeline summary
    
    Returns:
    - Total opportunity count
    - Total pipeline value
    - Opportunities by stage with counts and values
    - Recent 10 opportunities
    """
    try:
        table_id = Config.table_ids["opportunities"]
        
        # Get all opportunities
        all_opportunities = await qb_client.query_records(
            table_id=table_id,
            select=[3, 6, 7, 8, 9, 10, 11]  # Include amount, stage, etc.
        )
        
        # Calculate pipeline metrics
        total_value = 0
        opportunities_by_stage = {}
        
        for opp in all_opportunities.get("data", []):
            stage = opp.get("8", {}).get("value", "Unknown")
            amount = opp.get("10", {}).get("value", 0)
            
            if stage not in opportunities_by_stage:
                opportunities_by_stage[stage] = {
                    "count": 0,
                    "total_value": 0
                }
            
            opportunities_by_stage[stage]["count"] += 1
            opportunities_by_stage[stage]["total_value"] += amount
            total_value += amount
        
        return OpportunityPipelineResponse(
            total_opportunities=all_opportunities.get("metadata", {}).get("totalRecords", 0),
            total_pipeline_value=total_value,
            opportunities_by_stage=opportunities_by_stage,
            recent_opportunities=all_opportunities.get("data", [])[:10]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching opportunities: {str(e)}")


@app.get("/dashboard/metrics")
async def get_dashboard_metrics():
    """
    Get comprehensive dashboard metrics combining all data sources
    
    Returns combined metrics from customers, leads, and activities
    """
    try:
        # Fetch all summaries in parallel
        customers, leads, activities = await asyncio.gather(
            get_customer_summary(),
            get_leads_summary(),
            get_activities_summary()
        )
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "customers": customers.dict(),
            "leads": leads.dict(),
            "activities": activities.dict()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching dashboard metrics: {str(e)}")


@app.get("/search")
async def search_records(
    table: str,
    query: str,
    field_id: Optional[int] = None
):
    """
    Search records across Quickbase tables
    
    Args:
    - table: Table name (customers, leads, activities, opportunities)
    - query: Search query string
    - field_id: Optional specific field ID to search in
    """
    try:
        table_id = Config.table_ids.get(table)
        if not table_id:
            raise HTTPException(status_code=400, detail=f"Invalid table: {table}")
        
        # Build search query (field 6 is typically a name/title field)
        where_clause = f"{{{field_id or 6}.CT.'{query}'}}"
        
        results = await qb_client.query_records(
            table_id=table_id,
            where=where_clause,
            select=[3, 6, 7, 8, 9, 10]
        )
        
        return {
            "table": table,
            "query": query,
            "total_results": results.get("metadata", {}).get("totalRecords", 0),
            "records": results.get("data", [])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching records: {str(e)}")


@app.post("/records/create")
async def create_record_endpoint(request: RecordCreateRequest):
    """
    Create a new record in specified table
    
    Args:
    - table: Table name
    - fields: Dictionary of field IDs and values
    """
    try:
        table_id = Config.table_ids.get(request.table)
        if not table_id:
            raise HTTPException(status_code=400, detail=f"Invalid table: {request.table}")
        
        result = await qb_client.create_record(table_id, request.fields)
        return {"success": True, "result": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating record: {str(e)}")


@app.put("/records/update")
async def update_record_endpoint(request: RecordUpdateRequest):
    """
    Update an existing record
    
    Args:
    - table: Table name
    - record_id: Record ID to update
    - fields: Dictionary of field IDs and values to update
    """
    try:
        table_id = Config.table_ids.get(request.table)
        if not table_id:
            raise HTTPException(status_code=400, detail=f"Invalid table: {request.table}")
        
        result = await qb_client.update_record(table_id, request.record_id, request.fields)
        return {"success": True, "result": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating record: {str(e)}")


@app.delete("/records/delete")
async def delete_record_endpoint(table: str, record_id: int):
    """
    Delete a record
    
    Args:
    - table: Table name
    - record_id: Record ID to delete
    """
    try:
        table_id = Config.table_ids.get(table)
        if not table_id:
            raise HTTPException(status_code=400, detail=f"Invalid table: {table}")
        
        result = await qb_client.delete_record(table_id, record_id)
        return {"success": True, "result": result}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting record: {str(e)}")

