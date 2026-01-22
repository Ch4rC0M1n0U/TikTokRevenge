"""
Schémas Pydantic pour validation et sérialisation
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any


# TikTok Accounts
class TikTokAccountCreate(BaseModel):
    username: str = Field(..., min_length=1, max_length=255)
    display_name: Optional[str] = None
    user_id: Optional[str] = None
    avatar_url: Optional[str] = None
    is_monitored: bool = True


class TikTokAccountResponse(BaseModel):
    id: int
    username: str
    display_name: Optional[str]
    user_id: Optional[str]
    avatar_url: Optional[str]
    is_monitored: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Live Sessions
class LiveSessionResponse(BaseModel):
    id: int
    account_id: int
    room_id: Optional[str]
    title: Optional[str]
    started_at: datetime
    ended_at: Optional[datetime]
    is_recording: bool
    viewer_count_peak: int
    viewer_count_current: int
    like_count: int
    total_messages: int
    recording_status: str
    
    class Config:
        from_attributes = True


class ChatMessageResponse(BaseModel):
    id: int
    live_session_id: int
    message_id: Optional[str]
    username: str
    user_id: str
    message: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


class LiveEventResponse(BaseModel):
    id: int
    live_session_id: int
    event_type: str
    username: Optional[str]
    user_id: Optional[str]
    timestamp: datetime
    data: Optional[Dict[str, Any]]
    
    class Config:
        from_attributes = True


class LiveSessionDetail(BaseModel):
    session: LiveSessionResponse
    recent_messages: List[ChatMessageResponse]
    recent_events: List[LiveEventResponse]


# Monitor
class MonitorStartRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=255)


class MonitorInfo(BaseModel):
    username: str
    is_running: bool
    has_active_session: bool


class MonitorStatusResponse(BaseModel):
    active_count: int
    max_concurrent: str
    monitors: List[MonitorInfo]


# Search
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    search_in: List[str] = Field(default=["messages", "usernames"])
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    username: Optional[str] = None
    limit: int = Field(default=50, le=500)
    offset: int = 0


class SearchResult(BaseModel):
    type: str  # message, event, session
    session_id: int
    timestamp: datetime
    content: Dict[str, Any]


class SearchResponse(BaseModel):
    results: List[SearchResult]
    total: int
    query: str


# Export
class ExportRequest(BaseModel):
    export_type: str = Field(..., pattern="^(full|session|account|date_range)$")
    format: str = Field(default="json", pattern="^(json|csv)$")
    session_ids: Optional[List[int]] = None
    account_ids: Optional[List[int]] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None


class ExportResponse(BaseModel):
    id: int
    export_type: str
    filename: str
    file_size: Optional[int]
    format: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True
