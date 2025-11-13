"""
===============================================================================
FILE: models.py
===============================================================================
"""
from typing import List, Dict, Any
from pydantic import BaseModel


class CustomerSummaryResponse(BaseModel):
    """Customer summary data model"""
    total_customers: int
    active_customers: int
    recent_customers: List[Dict[str, Any]]
    top_customers_by_revenue: List[Dict[str, Any]]


class LeadSummaryResponse(BaseModel):
    """Lead summary data model"""
    total_leads: int
    new_leads_today: int
    new_leads_this_week: int
    leads_by_status: Dict[str, int]
    recent_leads: List[Dict[str, Any]]


class ActivitySummaryResponse(BaseModel):
    """Activity summary data model"""
    total_activities: int
    activities_today: int
    activities_by_type: Dict[str, int]
    upcoming_activities: List[Dict[str, Any]]
    overdue_activities: List[Dict[str, Any]]


class OpportunityPipelineResponse(BaseModel):
    """Opportunity pipeline data model"""
    total_opportunities: int
    total_pipeline_value: float
    opportunities_by_stage: Dict[str, Dict[str, Any]]
    recent_opportunities: List[Dict[str, Any]]


class RecordCreateRequest(BaseModel):
    """Request model for creating records"""
    table: str
    fields: Dict[str, Any]


class RecordUpdateRequest(BaseModel):
    """Request model for updating records"""
    table: str
    record_id: int
    fields: Dict[str, Any]


class SearchRequest(BaseModel):
    """Request model for searching records"""
    table: str
    query: str
    field_id: int = None
