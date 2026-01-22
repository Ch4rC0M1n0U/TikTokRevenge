"""
Router pour l'export de données
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Body
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
from typing import List
import json
import aiofiles
from pathlib import Path
from datetime import datetime
import uuid

from app.database import get_db
from app.models import Export, LiveSession, ChatMessage, LiveEvent, TikTokAccount, Recording
from app.schemas import ExportRequest, ExportResponse
from app.config import settings

router = APIRouter()


async def generate_export(
    export_id: int,
    request: ExportRequest,
    db: AsyncSession
):
    """Génère un export en arrière-plan"""
    try:
        # Récupère l'export
        result = await db.execute(
            select(Export).where(Export.id == export_id)
        )
        export = result.scalar_one_or_none()
        
        if not export:
            return
        
        export.status = "processing"
        await db.commit()
        
        # Collecte les données
        data = {
            "export_info": {
                "type": request.export_type,
                "generated_at": datetime.utcnow().isoformat(),
                "format": request.format
            },
            "sessions": []
        }
        
        # Construit la requête selon le type d'export
        query = select(LiveSession)
        
        if request.export_type == "session" and request.session_ids:
            query = query.where(LiveSession.id.in_(request.session_ids))
        elif request.export_type == "account" and request.account_ids:
            query = query.where(LiveSession.account_id.in_(request.account_ids))
        elif request.export_type == "date_range":
            if request.date_from:
                query = query.where(LiveSession.started_at >= request.date_from)
            if request.date_to:
                query = query.where(LiveSession.started_at <= request.date_to)
        
        query = query.order_by(desc(LiveSession.started_at))
        
        sessions_result = await db.execute(query)
        sessions = sessions_result.scalars().all()
        
        # Pour chaque session, collecte les données complètes
        for session in sessions:
            # Récupère le compte
            account_result = await db.execute(
                select(TikTokAccount).where(TikTokAccount.id == session.account_id)
            )
            account = account_result.scalar_one_or_none()
            
            # Récupère les messages
            messages_result = await db.execute(
                select(ChatMessage)
                .where(ChatMessage.live_session_id == session.id)
                .order_by(ChatMessage.timestamp)
            )
            messages = messages_result.scalars().all()
            
            # Récupère les événements
            events_result = await db.execute(
                select(LiveEvent)
                .where(LiveEvent.live_session_id == session.id)
                .order_by(LiveEvent.timestamp)
            )
            events = events_result.scalars().all()
            
            # Récupère les enregistrements
            recordings_result = await db.execute(
                select(Recording)
                .where(Recording.live_session_id == session.id)
                .order_by(Recording.started_at)
            )
            recordings = recordings_result.scalars().all()
            
            session_data = {
                "session_info": {
                    "id": session.id,
                    "room_id": session.room_id,
                    "title": session.title,
                    "started_at": session.started_at.isoformat(),
                    "ended_at": session.ended_at.isoformat() if session.ended_at else None,
                    "duration_seconds": (
                        (session.ended_at - session.started_at).seconds
                        if session.ended_at else None
                    ),
                    "viewer_count_peak": session.viewer_count_peak,
                    "like_count": session.like_count,
                    "total_messages": session.total_messages,
                    "recording_status": session.recording_status
                },
                "account": {
                    "username": account.username if account else None,
                    "display_name": account.display_name if account else None,
                    "user_id": account.user_id if account else None
                },
                "messages": [
                    {
                        "id": msg.id,
                        "username": msg.username,
                        "user_id": msg.user_id,
                        "message": msg.message,
                        "timestamp": msg.timestamp.isoformat(),
                        "metadata": msg.metadata
                    }
                    for msg in messages
                ],
                "events": [
                    {
                        "id": evt.id,
                        "type": evt.event_type,
                        "username": evt.username,
                        "user_id": evt.user_id,
                        "timestamp": evt.timestamp.isoformat(),
                        "data": evt.data
                    }
                    for evt in events
                ],
                "recordings": [
                    {
                        "id": rec.id,
                        "filename": rec.filename,
                        "filepath": rec.filepath,
                        "file_size": rec.file_size,
                        "duration": rec.duration,
                        "started_at": rec.started_at.isoformat(),
                        "ended_at": rec.ended_at.isoformat() if rec.ended_at else None,
                        "status": rec.status,
                        "format": rec.format,
                        "resolution": rec.resolution
                    }
                    for rec in recordings
                ]
            }
            
            data["sessions"].append(session_data)
        
        # Écrit le fichier
        filepath = Path(settings.EXPORTS_PATH) / export.filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(data, indent=2, ensure_ascii=False))
        
        # Met à jour l'export
        export.file_size = filepath.stat().st_size
        export.status = "completed"
        export.completed_at = datetime.utcnow()
        await db.commit()
        
    except Exception as e:
        if export:
            export.status = "error"
            await db.commit()
        raise


@router.post("/", response_model=ExportResponse)
async def create_export(
    request: ExportRequest = Body(...),
    background_tasks: BackgroundTasks = None,
    db: AsyncSession = Depends(get_db)
):
    """Crée un nouvel export"""
    # Génère un nom de fichier unique
    filename = f"export_{uuid.uuid4().hex[:8]}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.{request.format}"
    filepath = str(Path(settings.EXPORTS_PATH) / filename)
    
    # Crée l'enregistrement d'export
    export = Export(
        export_type=request.export_type,
        filename=filename,
        filepath=filepath,
        format=request.format,
        parameters=request.model_dump(),
        status="pending"
    )
    
    db.add(export)
    await db.commit()
    await db.refresh(export)
    
    # Lance la génération en arrière-plan
    if background_tasks:
        background_tasks.add_task(generate_export, export.id, request, db)
    
    return export


@router.get("/", response_model=List[ExportResponse])
async def list_exports(
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Liste tous les exports"""
    result = await db.execute(
        select(Export)
        .order_by(desc(Export.created_at))
        .limit(limit)
    )
    exports = result.scalars().all()
    
    return exports


@router.get("/{export_id}", response_model=ExportResponse)
async def get_export(
    export_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Détails d'un export"""
    result = await db.execute(
        select(Export).where(Export.id == export_id)
    )
    export = result.scalar_one_or_none()
    
    if not export:
        raise HTTPException(status_code=404, detail="Export non trouvé")
    
    return export


@router.get("/{export_id}/download")
async def download_export(
    export_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Télécharge un export"""
    result = await db.execute(
        select(Export).where(Export.id == export_id)
    )
    export = result.scalar_one_or_none()
    
    if not export:
        raise HTTPException(status_code=404, detail="Export non trouvé")
    
    if export.status != "completed":
        raise HTTPException(status_code=400, detail="Export non terminé")
    
    filepath = Path(export.filepath)
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Fichier non trouvé")
    
    return FileResponse(
        path=filepath,
        filename=export.filename,
        media_type="application/json"
    )


@router.delete("/{export_id}")
async def delete_export(
    export_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Supprime un export"""
    result = await db.execute(
        select(Export).where(Export.id == export_id)
    )
    export = result.scalar_one_or_none()
    
    if not export:
        raise HTTPException(status_code=404, detail="Export non trouvé")
    
    # Supprime le fichier
    filepath = Path(export.filepath)
    if filepath.exists():
        filepath.unlink()
    
    # Supprime l'enregistrement
    await db.delete(export)
    await db.commit()
    
    return {"message": "Export supprimé"}
