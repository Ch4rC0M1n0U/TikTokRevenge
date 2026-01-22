"""
Router pour la recherche avancée
"""
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, desc, func
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import ChatMessage, LiveEvent, LiveSession, TikTokAccount
from app.schemas import SearchRequest, SearchResponse, SearchResult

router = APIRouter()


@router.post("/", response_model=SearchResponse)
async def search(
    request: SearchRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """Recherche avancée dans les messages, événements et sessions"""
    results = []
    
    # Recherche dans les messages
    if "messages" in request.search_in:
        message_query = select(ChatMessage).join(LiveSession)
        
        # Filtre par texte
        message_query = message_query.where(
            ChatMessage.message.ilike(f"%{request.query}%")
        )
        
        # Filtre par dates
        if request.date_from:
            message_query = message_query.where(ChatMessage.timestamp >= request.date_from)
        if request.date_to:
            message_query = message_query.where(ChatMessage.timestamp <= request.date_to)
        
        # Filtre par username
        if request.username:
            message_query = message_query.join(TikTokAccount).where(
                TikTokAccount.username == request.username
            )
        
        message_query = message_query.order_by(desc(ChatMessage.timestamp)).limit(request.limit)
        
        message_result = await db.execute(message_query)
        messages = message_result.scalars().all()
        
        for msg in messages:
            results.append(SearchResult(
                type="message",
                session_id=msg.live_session_id,
                timestamp=msg.timestamp,
                content={
                    "id": msg.id,
                    "username": msg.username,
                    "message": msg.message,
                    "metadata": msg.metadata
                }
            ))
    
    # Recherche dans les usernames
    if "usernames" in request.search_in:
        username_query = select(ChatMessage).join(LiveSession)
        
        # Filtre par username
        username_query = username_query.where(
            ChatMessage.username.ilike(f"%{request.query}%")
        )
        
        # Filtre par dates
        if request.date_from:
            username_query = username_query.where(ChatMessage.timestamp >= request.date_from)
        if request.date_to:
            username_query = username_query.where(ChatMessage.timestamp <= request.date_to)
        
        username_query = username_query.order_by(desc(ChatMessage.timestamp)).limit(request.limit)
        
        username_result = await db.execute(username_query)
        username_messages = username_result.scalars().all()
        
        for msg in username_messages:
            if not any(r.content.get("id") == msg.id for r in results):
                results.append(SearchResult(
                    type="message",
                    session_id=msg.live_session_id,
                    timestamp=msg.timestamp,
                    content={
                        "id": msg.id,
                        "username": msg.username,
                        "message": msg.message,
                        "metadata": msg.metadata
                    }
                ))
    
    # Tri par timestamp
    results.sort(key=lambda x: x.timestamp, reverse=True)
    
    # Applique la pagination
    paginated_results = results[request.offset:request.offset + request.limit]
    
    return SearchResponse(
        results=paginated_results,
        total=len(results),
        query=request.query
    )


@router.get("/stats/{session_id}")
async def get_session_stats(
    session_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Statistiques détaillées d'une session"""
    # Session info
    session_result = await db.execute(
        select(LiveSession).where(LiveSession.id == session_id)
    )
    session = session_result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session non trouvée")
    
    # Comptage des messages
    message_count_result = await db.execute(
        select(func.count(ChatMessage.id)).where(ChatMessage.live_session_id == session_id)
    )
    message_count = message_count_result.scalar()
    
    # Top utilisateurs par nombre de messages
    top_users_result = await db.execute(
        select(
            ChatMessage.username,
            func.count(ChatMessage.id).label("message_count")
        )
        .where(ChatMessage.live_session_id == session_id)
        .group_by(ChatMessage.username)
        .order_by(desc("message_count"))
        .limit(10)
    )
    top_users = [
        {"username": row[0], "message_count": row[1]}
        for row in top_users_result.all()
    ]
    
    # Comptage des événements par type
    events_count_result = await db.execute(
        select(
            LiveEvent.event_type,
            func.count(LiveEvent.id).label("count")
        )
        .where(LiveEvent.live_session_id == session_id)
        .group_by(LiveEvent.event_type)
    )
    events_by_type = {
        row[0]: row[1]
        for row in events_count_result.all()
    }
    
    # Activité par heure
    # (Nécessiterait une fonction SQL spécifique selon le SGBD)
    
    return {
        "session_id": session_id,
        "total_messages": message_count,
        "total_likes": session.like_count,
        "viewer_count_peak": session.viewer_count_peak,
        "top_chatters": top_users,
        "events_by_type": events_by_type,
        "duration_seconds": (
            (session.ended_at - session.started_at).seconds
            if session.ended_at else None
        )
    }


@router.get("/users/{username}/activity")
async def get_user_activity(
    username: str,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Activité d'un utilisateur à travers toutes les sessions"""
    # Messages de l'utilisateur
    messages_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.username.ilike(username))
        .order_by(desc(ChatMessage.timestamp))
        .limit(limit)
    )
    messages = messages_result.scalars().all()
    
    # Événements de l'utilisateur
    events_result = await db.execute(
        select(LiveEvent)
        .where(LiveEvent.username.ilike(username))
        .order_by(desc(LiveEvent.timestamp))
        .limit(limit)
    )
    events = events_result.scalars().all()
    
    # Statistiques
    message_count_result = await db.execute(
        select(func.count(ChatMessage.id)).where(ChatMessage.username.ilike(username))
    )
    total_messages = message_count_result.scalar()
    
    # Sessions où l'utilisateur a participé
    sessions_result = await db.execute(
        select(LiveSession.id)
        .join(ChatMessage)
        .where(ChatMessage.username.ilike(username))
        .distinct()
    )
    session_ids = [row[0] for row in sessions_result.all()]
    
    return {
        "username": username,
        "total_messages": total_messages,
        "total_events": len(events),
        "sessions_count": len(session_ids),
        "recent_messages": [
            {
                "id": msg.id,
                "session_id": msg.live_session_id,
                "message": msg.message,
                "timestamp": msg.timestamp
            }
            for msg in messages
        ],
        "recent_events": [
            {
                "id": evt.id,
                "session_id": evt.live_session_id,
                "type": evt.event_type,
                "timestamp": evt.timestamp,
                "data": evt.data
            }
            for evt in events
        ]
    }
