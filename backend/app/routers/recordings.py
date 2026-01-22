"""
Router pour les enregistrements vidéo
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional
from pathlib import Path

from app.database import get_db
from app.models import Recording, LiveSession

router = APIRouter()


@router.get("/{session_id}")
async def list_session_recordings(
    session_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Liste les enregistrements d'une session"""
    result = await db.execute(
        select(Recording)
        .where(Recording.live_session_id == session_id)
        .order_by(Recording.started_at)
    )
    recordings = result.scalars().all()
    
    return {
        "session_id": session_id,
        "recordings": [
            {
                "id": rec.id,
                "filename": rec.filename,
                "file_size": rec.file_size,
                "duration": rec.duration,
                "started_at": rec.started_at,
                "ended_at": rec.ended_at,
                "status": rec.status,
                "format": rec.format,
                "resolution": rec.resolution
            }
            for rec in recordings
        ]
    }


@router.get("/{recording_id}/info")
async def get_recording_info(
    recording_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Informations détaillées sur un enregistrement"""
    result = await db.execute(
        select(Recording).where(Recording.id == recording_id)
    )
    recording = result.scalar_one_or_none()
    
    if not recording:
        raise HTTPException(status_code=404, detail="Enregistrement non trouvé")
    
    # Vérifie si le fichier existe
    file_exists = Path(recording.filepath).exists()
    
    return {
        "id": recording.id,
        "filename": recording.filename,
        "filepath": recording.filepath,
        "file_size": recording.file_size,
        "duration": recording.duration,
        "started_at": recording.started_at,
        "ended_at": recording.ended_at,
        "status": recording.status,
        "format": recording.format,
        "resolution": recording.resolution,
        "bitrate": recording.bitrate,
        "metadata": recording.metadata,
        "file_exists": file_exists
    }
