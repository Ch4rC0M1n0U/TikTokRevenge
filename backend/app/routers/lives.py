"""
Router pour la gestion des lives
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_
from typing import List, Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models import TikTokAccount, LiveSession, ChatMessage, LiveEvent
from app.services.monitor_manager import monitor_manager
from app.schemas import (
    TikTokAccountCreate, TikTokAccountResponse,
    LiveSessionResponse, LiveSessionDetail,
    MonitorStartRequest, MonitorStatusResponse
)

router = APIRouter()


@router.post("/accounts", response_model=TikTokAccountResponse)
async def create_account(
    account: TikTokAccountCreate,
    db: AsyncSession = Depends(get_db)
):
    """Ajoute un nouveau compte à surveiller"""
    # Vérifie si le compte existe déjà
    result = await db.execute(
        select(TikTokAccount).where(TikTokAccount.username == account.username)
    )
    existing = result.scalar_one_or_none()
    
    if existing:
        raise HTTPException(status_code=400, detail="Ce compte est déjà enregistré")
    
    db_account = TikTokAccount(**account.model_dump())
    db.add(db_account)
    await db.commit()
    await db.refresh(db_account)
    
    return db_account


@router.get("/accounts", response_model=List[TikTokAccountResponse])
async def list_accounts(
    is_monitored: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """Liste tous les comptes"""
    query = select(TikTokAccount).order_by(desc(TikTokAccount.created_at))
    
    if is_monitored is not None:
        query = query.where(TikTokAccount.is_monitored == is_monitored)
    
    result = await db.execute(query)
    accounts = result.scalars().all()
    
    return accounts


@router.post("/monitor/start")
async def start_monitoring(
    request: MonitorStartRequest,
    db: AsyncSession = Depends(get_db)
):
    """Démarre la surveillance d'un compte"""
    # Vérifie que le compte existe
    result = await db.execute(
        select(TikTokAccount).where(TikTokAccount.username == request.username)
    )
    account = result.scalar_one_or_none()
    
    if not account:
        raise HTTPException(status_code=404, detail="Compte non trouvé")
    
    # Démarre la surveillance
    success = await monitor_manager.start_monitor(request.username)
    
    if not success:
        raise HTTPException(
            status_code=400,
            detail="Impossible de démarrer la surveillance (déjà active ou limite atteinte)"
        )
    
    # Met à jour le statut
    account.is_monitored = True
    await db.commit()
    
    return {"message": f"Surveillance démarrée pour @{request.username}"}


@router.post("/monitor/stop/{username}")
async def stop_monitoring(
    username: str,
    db: AsyncSession = Depends(get_db)
):
    """Arrête la surveillance d'un compte"""
    success = await monitor_manager.stop_monitor(username)
    
    if not success:
        raise HTTPException(status_code=404, detail="Surveillance non trouvée")
    
    # Met à jour le statut
    result = await db.execute(
        select(TikTokAccount).where(TikTokAccount.username == username)
    )
    account = result.scalar_one_or_none()
    
    if account:
        account.is_monitored = False
        await db.commit()
    
    return {"message": f"Surveillance arrêtée pour @{username}"}


@router.get("/monitor/status", response_model=MonitorStatusResponse)
async def get_monitor_status():
    """Statut de tous les moniteurs actifs"""
    active_monitors = monitor_manager.get_active_monitors()
    
    return {
        "active_count": len(active_monitors),
        "max_concurrent": monitor_manager.monitors.__class__.__module__,
        "monitors": [
            {
                "username": username,
                "is_running": monitor_manager.monitors[username].is_running,
                "has_active_session": monitor_manager.monitors[username].current_session is not None
            }
            for username in active_monitors
        ]
    }


@router.get("/sessions", response_model=List[LiveSessionResponse])
async def list_sessions(
    username: Optional[str] = None,
    is_recording: Optional[bool] = None,
    limit: int = Query(50, le=500),
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """Liste les sessions de live"""
    query = select(LiveSession).order_by(desc(LiveSession.started_at))
    
    if username:
        query = query.join(TikTokAccount).where(TikTokAccount.username == username)
    
    if is_recording is not None:
        query = query.where(LiveSession.is_recording == is_recording)
    
    query = query.limit(limit).offset(offset)
    
    result = await db.execute(query)
    sessions = result.scalars().all()
    
    return sessions


@router.get("/sessions/{session_id}", response_model=LiveSessionDetail)
async def get_session_detail(
    session_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Détails d'une session avec messages et événements"""
    result = await db.execute(
        select(LiveSession).where(LiveSession.id == session_id)
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session non trouvée")
    
    # Récupère les messages récents
    messages_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.live_session_id == session_id)
        .order_by(ChatMessage.timestamp)
        .limit(100)
    )
    messages = messages_result.scalars().all()
    
    # Récupère les événements récents
    events_result = await db.execute(
        select(LiveEvent)
        .where(LiveEvent.live_session_id == session_id)
        .order_by(LiveEvent.timestamp)
        .limit(100)
    )
    events = events_result.scalars().all()
    
    return {
        "session": session,
        "recent_messages": messages,
        "recent_events": events
    }


@router.get("/sessions/{session_id}/messages")
async def get_session_messages(
    session_id: int,
    limit: int = Query(100, le=1000),
    offset: int = 0,
    search: Optional[str] = None,
    username: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Récupère les messages d'une session avec filtres"""
    query = select(ChatMessage).where(ChatMessage.live_session_id == session_id)
    
    if search:
        query = query.where(ChatMessage.message.ilike(f"%{search}%"))
    
    if username:
        query = query.where(ChatMessage.username.ilike(f"%{username}%"))
    
    query = query.order_by(ChatMessage.timestamp).limit(limit).offset(offset)
    
    result = await db.execute(query)
    messages = result.scalars().all()
    
    # Compte total
    count_query = select(ChatMessage).where(ChatMessage.live_session_id == session_id)
    if search:
        count_query = count_query.where(ChatMessage.message.ilike(f"%{search}%"))
    if username:
        count_query = count_query.where(ChatMessage.username.ilike(f"%{username}%"))
    
    from sqlalchemy import func
    count_result = await db.execute(select(func.count()).select_from(count_query.subquery()))
    total = count_result.scalar()
    
    return {
        "messages": messages,
        "total": total,
        "limit": limit,
        "offset": offset
    }
