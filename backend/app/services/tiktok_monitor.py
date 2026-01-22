"""
Service de surveillance TikTok
"""
from TikTokLive import TikTokLiveClient
from TikTokLive.events import ConnectEvent, DisconnectEvent, CommentEvent, GiftEvent, JoinEvent, LikeEvent, ShareEvent, FollowEvent
import asyncio
import logging
from datetime import datetime
from typing import Optional, Dict, Any
import aiofiles
import json
from pathlib import Path

from app.models import LiveSession, ChatMessage, LiveEvent, Recording, TikTokAccount
from app.services.websocket_manager import manager
from app.config import settings
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class TikTokMonitor:
    """Moniteur pour un compte TikTok"""
    
    def __init__(self, username: str, db_session: AsyncSession):
        self.username = username
        self.db = db_session
        self.client: Optional[TikTokLiveClient] = None
        self.is_running = False
        self.current_session: Optional[LiveSession] = None
        self.recording_task: Optional[asyncio.Task] = None
        self.message_buffer = []
        self.buffer_size = 50
        
    async def start(self):
        """Démarre la surveillance"""
        try:
            logger.info(f"🎬 Démarrage de la surveillance pour @{self.username}")
            
            self.client = TikTokLiveClient(unique_id=self.username)
            self.is_running = True
            
            # Enregistrement des event handlers
            self.client.on(ConnectEvent, self.on_connect)
            self.client.on(DisconnectEvent, self.on_disconnect)
            self.client.on(CommentEvent, self.on_comment)
            self.client.on(GiftEvent, self.on_gift)
            self.client.on(JoinEvent, self.on_join)
            self.client.on(LikeEvent, self.on_like)
            self.client.on(ShareEvent, self.on_share)
            self.client.on(FollowEvent, self.on_follow)
            
            # Connexion au live
            await self.client.start()
            
        except Exception as e:
            logger.error(f"❌ Erreur lors du démarrage de la surveillance pour @{self.username}: {e}")
            self.is_running = False
            raise
    
    async def stop(self):
        """Arrête la surveillance"""
        logger.info(f"🛑 Arrêt de la surveillance pour @{self.username}")
        self.is_running = False
        
        if self.recording_task:
            self.recording_task.cancel()
        
        if self.client:
            try:
                await self.client.disconnect()
            except:
                pass
        
        # Sauvegarde les messages en attente
        await self.flush_message_buffer()
        
        # Ferme la session
        if self.current_session:
            await self.end_session()
    
    async def on_connect(self, event: ConnectEvent):
        """Connexion au live établie"""
        logger.info(f"✅ Connecté au live de @{self.username}")
        
        # Crée une nouvelle session
        account = await self.get_or_create_account()
        
        self.current_session = LiveSession(
            account_id=account.id,
            room_id=str(event.room_id) if hasattr(event, 'room_id') else None,
            title=getattr(event, 'title', None),
            started_at=datetime.utcnow(),
            is_recording=True,
            recording_status="recording"
        )
        
        self.db.add(self.current_session)
        await self.db.commit()
        await self.db.refresh(self.current_session)
        
        # Notifie via WebSocket
        await manager.broadcast_live_start({
            "username": self.username,
            "session_id": self.current_session.id,
            "started_at": self.current_session.started_at.isoformat()
        })
        
        logger.info(f"📝 Session {self.current_session.id} créée pour @{self.username}")
    
    async def on_disconnect(self, event: DisconnectEvent):
        """Déconnexion du live"""
        logger.info(f"❌ Déconnecté du live de @{self.username}")
        await self.end_session()
    
    async def on_comment(self, event: CommentEvent):
        """Nouveau message de chat"""
        if not self.current_session:
            return
        
        message = ChatMessage(
            live_session_id=self.current_session.id,
            message_id=str(event.id) if hasattr(event, 'id') else None,
            username=event.user.username,
            user_id=str(event.user.user_id),
            message=event.comment,
            timestamp=datetime.utcnow(),
            metadata={
                "nickname": event.user.nickname,
                "avatar": str(event.user.avatar.urls[0]) if event.user.avatar and event.user.avatar.urls else None,
                "badges": [badge.name for badge in event.user.badges] if hasattr(event.user, 'badges') else []
            }
        )
        
        self.message_buffer.append(message)
        self.current_session.total_messages += 1
        
        # Flush si le buffer est plein
        if len(self.message_buffer) >= self.buffer_size:
            await self.flush_message_buffer()
        
        # Notifie via WebSocket
        await manager.broadcast_chat_message({
            "session_id": self.current_session.id,
            "username": message.username,
            "message": message.message,
            "timestamp": message.timestamp.isoformat()
        })
    
    async def on_gift(self, event: GiftEvent):
        """Gift reçu"""
        if not self.current_session:
            return
        
        live_event = LiveEvent(
            live_session_id=self.current_session.id,
            event_type="gift",
            username=event.user.username,
            user_id=str(event.user.user_id),
            timestamp=datetime.utcnow(),
            data={
                "gift_id": event.gift.id,
                "gift_name": event.gift.name,
                "count": event.count,
                "coins": event.gift.diamond_count,
                "streakable": event.gift.streakable if hasattr(event.gift, 'streakable') else False,
                "is_streak_end": event.is_streak_end if hasattr(event, 'is_streak_end') else False
            }
        )
        
        self.db.add(live_event)
        await self.db.commit()
        
        await manager.broadcast_live_event({
            "session_id": self.current_session.id,
            "type": "gift",
            "username": event.user.username,
            "gift": live_event.data
        })
    
    async def on_join(self, event: JoinEvent):
        """Utilisateur rejoint le live"""
        if not self.current_session:
            return
        
        live_event = LiveEvent(
            live_session_id=self.current_session.id,
            event_type="join",
            username=event.user.username,
            user_id=str(event.user.user_id),
            timestamp=datetime.utcnow(),
            data={
                "nickname": event.user.nickname
            }
        )
        
        self.db.add(live_event)
        await self.db.commit()
    
    async def on_like(self, event: LikeEvent):
        """Likes reçus"""
        if not self.current_session:
            return
        
        self.current_session.like_count += event.count
        await self.db.commit()
    
    async def on_share(self, event: ShareEvent):
        """Live partagé"""
        if not self.current_session:
            return
        
        live_event = LiveEvent(
            live_session_id=self.current_session.id,
            event_type="share",
            username=event.user.username,
            user_id=str(event.user.user_id),
            timestamp=datetime.utcnow(),
            data={}
        )
        
        self.db.add(live_event)
        await self.db.commit()
    
    async def on_follow(self, event: FollowEvent):
        """Nouvel abonné"""
        if not self.current_session:
            return
        
        live_event = LiveEvent(
            live_session_id=self.current_session.id,
            event_type="follow",
            username=event.user.username,
            user_id=str(event.user.user_id),
            timestamp=datetime.utcnow(),
            data={}
        )
        
        self.db.add(live_event)
        await self.db.commit()
        
        await manager.broadcast_live_event({
            "session_id": self.current_session.id,
            "type": "follow",
            "username": event.user.username
        })
    
    async def flush_message_buffer(self):
        """Sauvegarde les messages en buffer"""
        if not self.message_buffer:
            return
        
        try:
            self.db.add_all(self.message_buffer)
            await self.db.commit()
            logger.debug(f"💾 {len(self.message_buffer)} messages sauvegardés pour @{self.username}")
            self.message_buffer = []
        except Exception as e:
            logger.error(f"❌ Erreur lors de la sauvegarde des messages: {e}")
            await self.db.rollback()
    
    async def get_or_create_account(self) -> TikTokAccount:
        """Récupère ou crée un compte TikTok"""
        from sqlalchemy import select
        
        result = await self.db.execute(
            select(TikTokAccount).where(TikTokAccount.username == self.username)
        )
        account = result.scalar_one_or_none()
        
        if not account:
            account = TikTokAccount(
                username=self.username,
                is_monitored=True
            )
            self.db.add(account)
            await self.db.commit()
            await self.db.refresh(account)
        
        return account
    
    async def end_session(self):
        """Termine la session en cours"""
        if not self.current_session:
            return
        
        await self.flush_message_buffer()
        
        self.current_session.ended_at = datetime.utcnow()
        self.current_session.is_recording = False
        self.current_session.recording_status = "completed"
        
        await self.db.commit()
        
        # Notifie via WebSocket
        await manager.broadcast_live_end({
            "username": self.username,
            "session_id": self.current_session.id,
            "ended_at": self.current_session.ended_at.isoformat(),
            "duration": (self.current_session.ended_at - self.current_session.started_at).seconds,
            "total_messages": self.current_session.total_messages,
            "like_count": self.current_session.like_count
        })
        
        logger.info(f"✅ Session {self.current_session.id} terminée pour @{self.username}")
        self.current_session = None
